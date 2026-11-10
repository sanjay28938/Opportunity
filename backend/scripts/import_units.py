"""Import curriculum units from Markdown into the curriculum_units table.

Supports BCA/MCA multi-semester curriculum engine with tier normalization
(core -> essential, extended -> standard, advanced -> deep).
Refuses execution if ENVIRONMENT=production.
"""

import argparse
import os
import re
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.config import settings
from app.database import SessionLocal
from app.models.curriculum_engine import CurriculumUnit
from app.models.domain import Domain
from sqlalchemy import select

# Refuse execution in production environment
if (
    getattr(settings, "ENVIRONMENT", "").lower() == "production"
    or os.getenv("ENVIRONMENT", "").lower() == "production"
):
    print("ERROR: Seed/import scripts are strictly prohibited when ENVIRONMENT=production.")
    sys.exit(1)

TIER_MAP = {
    "core": "essential",
    "essential": "essential",
    "extended": "standard",
    "standard": "standard",
    "advanced": "deep",
    "deep": "deep",
}

DOMAIN_KEY_MAP = {
    "full_stack": "Full Stack Web Developer",
    "fullstack": "Full Stack Web Developer",
    "full_stack_web_developer": "Full Stack Web Developer",
    "python": "Python Developer",
    "python_developer": "Python Developer",
    "java": "Java Developer",
    "java_developer": "Java Developer",
    "data_analyst": "Data Analyst",
    "data_analytics": "Data Analyst",
}


def parse_markdown_units(file_path: Path) -> list[dict]:
    """Parse markdown table rows into unit dictionaries."""
    if not file_path.exists():
        raise FileNotFoundError(f"Unit file not found: {file_path}")

    content = file_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    units = []
    header_found = False
    headers = []

    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue

        parts = [p.strip() for p in stripped.split("|")[1:-1]]
        if not parts:
            continue

        # Look for the header line
        if not header_found:
            lower_parts = [p.lower() for p in parts]
            if "code" in lower_parts and "title" in lower_parts:
                headers = lower_parts
                header_found = True
            continue

        # Skip separator line (e.g., | :--- | :--- |)
        if all(re.match(r"^:?-+:?$", p) for p in parts):
            continue

        # Map row values to headers
        row_dict = {}
        for h, v in zip(headers, parts):
            row_dict[h] = v

        code = row_dict.get("code", "").strip()
        title = row_dict.get("title", "").strip()
        if not code or not title:
            continue

        raw_tier = row_dict.get("tier", "essential").strip().lower()
        tier = TIER_MAP.get(raw_tier, "essential")

        try:
            hours = float(row_dict.get("hours", "10.0").strip())
        except ValueError:
            hours = 10.0

        is_project_raw = row_dict.get("is_project", "false").strip().lower()
        is_project = is_project_raw in ("true", "1", "yes")

        summary = row_dict.get("summary", "").strip()
        visuals = row_dict.get("visuals", "").strip() or None

        units.append(
            {
                "code": code,
                "title": title,
                "tier": tier,
                "hours": hours,
                "is_project": is_project,
                "summary": summary,
                "visuals": visuals,
            }
        )

    return units


def resolve_domain(db, domain_arg: str) -> Domain | None:
    """Resolve domain argument to a Domain model instance."""
    normalized_key = domain_arg.strip().lower()
    target_name = DOMAIN_KEY_MAP.get(normalized_key)

    if target_name:
        dom = db.execute(select(Domain).where(Domain.name == target_name)).scalar_one_or_none()
        if dom:
            return dom

    # Try exact match or case-insensitive match
    dom = db.execute(
        select(Domain).where(Domain.name.ilike(f"%{domain_arg.replace('_', ' ')}%"))
    ).scalars().first()
    return dom


def import_units_for_domain(db, domain: Domain, units: list[dict]) -> tuple[int, int]:
    """Upsert units into curriculum_units table for the specified domain."""
    created_count = 0
    updated_count = 0

    for idx, u in enumerate(units):
        existing = db.execute(
            select(CurriculumUnit).where(
                CurriculumUnit.domain_id == domain.id,
                CurriculumUnit.code == u["code"],
            )
        ).scalar_one_or_none()

        if existing:
            existing.title = u["title"]
            existing.tier = u["tier"]
            existing.hours = u["hours"]
            existing.order_index = idx
            existing.summary = u["summary"]
            existing.visuals = u["visuals"]
            existing.is_project = u["is_project"]
            updated_count += 1
        else:
            new_unit = CurriculumUnit(
                domain_id=domain.id,
                code=u["code"],
                title=u["title"],
                tier=u["tier"],
                hours=u["hours"],
                order_index=idx,
                summary=u["summary"],
                visuals=u["visuals"],
                is_project=u["is_project"],
            )
            db.add(new_unit)
            created_count += 1

    db.commit()
    return created_count, updated_count


def main():
    parser = argparse.ArgumentParser(description="Import curriculum units from markdown.")
    parser.add_argument(
        "--domain",
        type=str,
        default="full_stack",
        help="Domain slug (e.g. full_stack, python, java, data_analyst)",
    )
    parser.add_argument(
        "--file",
        type=str,
        default=None,
        help="Optional path to custom markdown units file",
    )
    args = parser.parse_args()

    # Determine file path
    if args.file:
        file_path = Path(args.file)
    else:
        file_path = backend_dir / "data" / "curriculum" / f"{args.domain.lower()}_units.md"

    if not file_path.exists():
        print(f"ERROR: Units file not found at: {file_path}")
        sys.exit(1)

    print(f"Parsing units from: {file_path}")
    units = parse_markdown_units(file_path)
    print(f"Found {len(units)} units in markdown.")

    db = SessionLocal()
    try:
        domain = resolve_domain(db, args.domain)
        if not domain:
            all_domains = db.execute(select(Domain.name)).scalars().all()
            print(f"ERROR: Domain '{args.domain}' could not be matched. Available domains: {all_domains}")
            sys.exit(1)

        print(f"Target Domain: {domain.name} (ID: {domain.id})")
        created, updated = import_units_for_domain(db, domain, units)
        print(f"Success: {created} units created, {updated} units updated for '{domain.name}'.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
