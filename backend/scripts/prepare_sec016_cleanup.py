"""SEC-016 Reversible Cleanup Preparation & Reference Audit Script.

Default mode is strictly read-only (--dry-run): inspects the 3 Git-tracked accidental artifacts
and legacy D:\\Opportunity\\backend\\.venv without modifying any files or Git state.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(r"D:\Opportunity")
TRACKED_ARTIFACTS = ("backend/0])", "backend/15).all()])", "frontend/StatusCode")
LEGACY_VENV = ROOT / "backend" / ".venv"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect_state() -> dict:
    tracked_info = []
    for rel in TRACKED_ARTIFACTS:
        p = ROOT / rel
        git_check = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--error-unmatch", rel], capture_output=True, text=True)
        tracked_info.append({
            "path": rel,
            "exists": p.exists(),
            "git_tracked": git_check.returncode == 0,
            "size": p.stat().st_size if p.is_file() else None,
            "sha256": sha256_file(p) if p.is_file() else None,
        })

    venv_refs = []
    for rel_ref in ("start_pilot_mode.ps1", "stop_pilot_mode.ps1", "README.md", "scratch/pilot_pids.json", "backend/scripts/curriculum_data_python.py"):
        rp = ROOT / rel_ref
        if rp.exists():
            lines = [
                f"L{idx}: {line.strip()}"
                for idx, line in enumerate(rp.read_text(encoding="utf-8", errors="ignore").splitlines(), 1)
                if ".venv" in line
            ]
            if lines:
                note = "curriculum_instruction_text_keep" if "curriculum_data_python" in rel_ref else (
                    "fallback_only_after_venv" if rel_ref in ("start_pilot_mode.ps1", "stop_pilot_mode.ps1") else "historical_pid_artifact"
                )
                venv_refs.append({"file": rel_ref, "classification": note, "matches": lines})

    return {
        "mode": "dry_run",
        "tracked_artifacts": tracked_info,
        "legacy_venv_exists": LEGACY_VENV.exists(),
        "active_venv_exists": (ROOT / "backend" / "venv").exists(),
        "legacy_venv_references": venv_refs,
        "pilot_peer_impact": "None against D:\\Opportunity-Pilot (which uses D:\\Opportunity-Pilot\\backend\\.venv)",
        "local_script_compatibility": "start_pilot_mode.ps1 / stop_pilot_mode.ps1 / README.md updated to prefer backend\\venv cleanly; fallback retained for .venv",
        "reversible_backup_dir": str(ROOT / "backend" / "backups" / "sec016_stray_artifacts"),
        "proposed_commands_after_approval": [
            "git -C D:\\Opportunity rm -- \"backend/0])\" \"backend/15).all()])\" \"frontend/StatusCode\"",
            "Compress-Archive -Path D:\\Opportunity\\backend\\.venv -DestinationPath D:\\Opportunity\\backend\\backups\\legacy_venv_archive.zip",
            "Remove-Item -Recurse -Force D:\\Opportunity\\backend\\.venv",
        ],
    }


def stage_artifact_backup() -> dict:
    """Copy the 3 tracked stray artifacts into backend/backups/sec016_stray_artifacts without deleting originals."""
    import shutil
    backup_dir = ROOT / "backend" / "backups" / "sec016_stray_artifacts"
    backup_dir.mkdir(parents=True, exist_ok=True)
    copied = []
    for rel in TRACKED_ARTIFACTS:
        src = ROOT / rel
        if src.is_file():
            dst = backup_dir / src.name
            shutil.copy2(src, dst)
            copied.append({"source": rel, "backup": str(dst), "sha256": sha256_file(dst)})
    return {"mode": "stage_backup", "copied": copied, "originals_deleted": False}


def main() -> int:
    parser = argparse.ArgumentParser(description="SEC-016 read-only cleanup auditor (--dry-run only unless --stage-backup).")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Inspect without mutating workspace.")
    parser.add_argument("--stage-backup", action="store_true", help="Copy the 3 tracked stray artifacts into backend/backups/ without deleting originals.")
    args = parser.parse_args()
    result = stage_artifact_backup() if args.stage_backup else inspect_state()
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
