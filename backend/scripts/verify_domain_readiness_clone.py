"""Domain-readiness verification against the ISOLATED clone DB only.

Checks (no live DB access; clone opened read-only for DB assertions and via
DATABASE_URL pinning for API grading runs):
 A. DB integrity + FK baseline (only the 6 pre-existing task_hints orphans).
 B. Curriculum relationships for all 10 domains (weeks/days/concepts chains).
 C. Diagnostic contracts for all 10 domains (composition, positions,
    question<->skill/domain consistency, correct answer present in options).
 D. Data Engineer seeded concepts completeness (182, chains, content).
 E. Template domain mapping for all 10 roles + unknown role.
 F. Answer evaluation: for domains 5-10, all-correct and all-wrong runs must
    grade server-side to advanced/100% and beginner/0% respectively, with
    TestAnswer.is_correct rows matching.

Writes .runtime/readiness_verify_results.json. Exits non-zero on any failure.
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
from collections import Counter
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
RUNTIME = BACKEND_DIR / ".runtime"
CLONE_PATH = RUNTIME / "audit_clone.db"
assert "audit_clone" in str(CLONE_PATH)

os.environ["DATABASE_URL"] = "sqlite:///./.runtime/audit_clone.db"
os.environ["AUTH_THROTTLE_DB_PATH"] = str(RUNTIME / "audit_throttle.db")
os.environ["AI_MOCK_MODE"] = "true"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

FAILURES: list[str] = []
CHECKS: dict[str, bool] = {}


def check(name: str, ok: bool, detail: str = "") -> None:
    CHECKS[name] = bool(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    if not ok:
        FAILURES.append(f"{name}: {detail}")


db = sqlite3.connect(f"file:{CLONE_PATH}?mode=ro", uri=True)
db.row_factory = sqlite3.Row

# --- A. integrity / FK baseline -------------------------------------------
integrity = db.execute("PRAGMA integrity_check").fetchall()
check("A1 integrity_check ok", len(integrity) == 1 and integrity[0][0] == "ok", str([tuple(r) for r in integrity]))
fk = [tuple(r) for r in db.execute("PRAGMA foreign_key_check")]
fk_tables = Counter(r[0] for r in fk)
check("A2 no new FK violations beyond 6 pre-existing task_hints",
      fk_tables == {"task_hints": 6}, str(dict(fk_tables)))

# --- B. curriculum relationships, all domains ------------------------------
for d in range(1, 11):
    weeks_pub = db.execute(
        "SELECT COUNT(*) FROM curriculum_weeks WHERE domain_id=? AND status='published'", (d,)
    ).fetchone()[0]
    days = db.execute(
        "SELECT COUNT(*) FROM curriculum_days dd JOIN curriculum_weeks w ON dd.week_id=w.id WHERE w.domain_id=?", (d,)
    ).fetchone()[0]
    concepts_pub = db.execute(
        """SELECT COUNT(*) FROM concepts ct JOIN curriculum_days dd ON ct.day_id=dd.id
           JOIN curriculum_weeks w ON dd.week_id=w.id WHERE w.domain_id=? AND ct.status='published'""", (d,)
    ).fetchone()[0]
    orphan_concepts = db.execute(
        "SELECT COUNT(*) FROM concepts ct LEFT JOIN curriculum_days dd ON ct.day_id=dd.id WHERE dd.id IS NULL"
    ).fetchone()[0]
    orphan_days = db.execute(
        "SELECT COUNT(*) FROM curriculum_days dd LEFT JOIN curriculum_weeks w ON dd.week_id=w.id WHERE w.id IS NULL"
    ).fetchone()[0]
    check(f"B domain{d} curriculum chain", weeks_pub == 26 and days == 182 and concepts_pub > 0,
          f"weeks_pub={weeks_pub} days={days} concepts_pub={concepts_pub}")
    if d == 1:
        check("B global orphans zero", orphan_concepts == 0 and orphan_days == 0,
              f"orphan_concepts={orphan_concepts} orphan_days={orphan_days}")

# --- C. diagnostic contracts, all domains ----------------------------------
from app.services.diagnostic_service import REQUIRED_COMPOSITION  # noqa: E402

expected = {(lvl, pat): n for lvl, pats in REQUIRED_COMPOSITION.items() for pat, n in pats.items()}
for d in range(1, 11):
    ts = db.execute(
        "SELECT id FROM test_sets WHERE domain_id=? AND status='active'", (d,)
    ).fetchall()
    if len(ts) != 1:
        check(f"C domain{d} one active test set", False, f"found={len(ts)}")
        continue
    tsid = ts[0][0]
    rows = db.execute(
        """SELECT q.id,q.difficulty,q.pattern,q.domain_id,q.correct_answer,q.options,q.status,
                  s.domain_id AS skill_domain, tsq.position
           FROM test_set_questions tsq JOIN questions q ON q.id=tsq.question_id
           JOIN skills s ON s.id=q.skill_id
           WHERE tsq.test_set_id=? ORDER BY tsq.position""", (tsid,)
        ).fetchall()
    counts = Counter((r["difficulty"], r["pattern"]) for r in rows)
    positions = [r["position"] for r in rows]
    composed_ok = dict(counts) == expected and len(rows) == 30
    chain_ok = all(r["domain_id"] == d and r["skill_domain"] == d and r["status"] == "approved" for r in rows)
    answers_ok = True
    for r in rows:
        opts = json.loads(r["options"]) if isinstance(r["options"], str) else r["options"]
        if r["correct_answer"] not in opts or len(opts) != 4 or len(set(opts)) != 4:
            answers_ok = False
    pos_ok = positions == list(range(1, 31))
    check(f"C domain{d} diagnostic contract", composed_ok and chain_ok and answers_ok and pos_ok,
          f"n={len(rows)} composed={composed_ok} chain={chain_ok} answers={answers_ok} positions={pos_ok}")

# --- D. Data Engineer concepts ---------------------------------------------
de = db.execute(
    """SELECT ct.id, ct.status, ct.difficulty, ct.content_blocks, w.week_number, dd.day_number
       FROM concepts ct JOIN curriculum_days dd ON ct.day_id=dd.id
       JOIN curriculum_weeks w ON dd.week_id=w.id
       WHERE w.domain_id=9 AND ct.id LIKE 'roadmap_data_engineer_%'"""
).fetchall()
de_ids_expected = {f"roadmap_data_engineer_w{w}d{day}" for w in range(1, 27) for day in range(1, 8)}
de_ok = (
    len(de) == 182
    and {r["id"] for r in de} == de_ids_expected
    and all(r["status"] == "published" for r in de)
    and all(r["content_blocks"] and r["content_blocks"] not in ("[]", "") for r in de)
)
dist = Counter(r["difficulty"] for r in de)
check("D Data Engineer 182 concepts complete", de_ok and dist == {"basic": 28, "intermediate": 84, "advanced": 70},
      f"n={len(de)} dist={dict(dist)}")

# --- E. template mapping ----------------------------------------------------
from app.ai.template_generator import generate_template_plan, resolve_domain_key  # noqa: E402

ROLES = {
    1: ("Java Developer", "java"), 2: ("Python Developer", "python"),
    3: ("Full Stack Web Developer", "full_stack"), 4: ("Data Analyst", "data_analyst"),
    5: ("Forward Deployed Engineer", "fde"), 6: ("Backend Developer", "backend"),
    7: ("Data Scientist", "data_scientist"), 8: ("AI / Machine Learning Engineer", "ai_ml"),
    9: ("Data Engineer", "data_engineer"), 10: ("UI/UX Designer", "ui_ux"),
}
for d, (role, key) in ROLES.items():
    if resolve_domain_key(role) != key:
        check(f"E domain{d} resolve", False, role)
        continue
    plan = generate_template_plan({"target_role": role, "duration_months": 6,
                                   "starting_level": "beginner", "skills": ["Python"]})
    text = " ".join([p.name for p in plan.roadmap.phases] +
                    [s.title for p in plan.roadmap.phases for s in p.steps]).lower()
    contaminated = d != 3 and "html5" in text
    check(f"E domain{d} template faithful", not contaminated and bool(plan.checkpoint_schedule),
          f"phase1={plan.roadmap.phases[0].name}")
unknown = generate_template_plan({"target_role": "Underwater Basket Weaver", "duration_months": 6,
                                  "starting_level": "beginner"})
utext = " ".join([p.name for p in unknown.roadmap.phases]).lower()
check("E unknown role gets no web curriculum", "html5" not in utext and "underwater basket weaver" in utext,
      unknown.roadmap.phases[0].name)

db.close()

# --- F. answer evaluation (domains 5-10, all-correct vs all-wrong) ----------
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.services.domain_registry import list_all_registry_domains  # noqa: E402

REGISTRY = {e.id: e for e in list_all_registry_domains()}
ro = sqlite3.connect(f"file:{CLONE_PATH}?mode=ro", uri=True)
Q_CORRECT = {r[0]: r[1] for r in ro.execute("SELECT id, correct_answer FROM questions")}
ro.close()


def signup_login(client, email: str) -> dict:
    r = client.post("/auth/signup", json={
        "email": email, "password": "SecurePassword123!", "full_name": "Readiness Student",
        "college_code": "CAMPUS-2026", "consent_given": True})
    assert r.status_code in (200, 201), (email, r.status_code, r.text[:200])
    r = client.post("/auth/login", json={"email": email, "password": "SecurePassword123!"})
    assert r.status_code == 200, (email, r.status_code, r.text[:200])
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def run_full(client, headers, mode: str) -> dict:
    r = client.post("/diagnostic/start", headers=headers)
    assert r.status_code == 200, (r.status_code, r.text[:300])
    body = r.json()
    test_id, question = body["test_id"], body["question"]
    while question:
        qid = question["id"]
        correct = Q_CORRECT[qid]
        answer = correct if mode == "correct" else next(o for o in question["options"] if o != correct)
        r = client.post(f"/diagnostic/{test_id}/answer", headers=headers,
                        json={"question_id": qid, "selected_answer": answer, "time_spent_seconds": 5})
        assert r.status_code == 200, (r.status_code, r.text[:300])
        body = r.json()
        question = None if body.get("completed") else body.get("question")
    r = client.get(f"/diagnostic/{test_id}/result", headers=headers)
    assert r.status_code == 200, (r.status_code, r.text[:300])
    return {"test_id": test_id, "result": r.json()}


with TestClient(app) as client:
    for d in range(5, 11):
        entry = REGISTRY[d]
        for mode, want_level, want_correct in (("correct", "advanced", 30), ("wrong", "beginner", 0)):
            email = f"readiness_d{d}_{mode}@example.com"
            headers = signup_login(client, email)
            payload = {
                "college_name": "Readiness University", "course": "BCA",
                "year_of_study": 2, "skills": list(entry.suggested_competencies[:3]),
                "interests": ["Career Growth"], "target_role": entry.name,
                "domain_id": d, "current_semester": 3, "degree_duration_years": 3,
                "hours_per_week": 15, "short_goal": "Readiness grading verification",
            }
            r = client.put("/profile", json=payload, headers=headers)
            assert r.status_code == 200, (d, mode, r.status_code, r.text[:300])
            out = run_full(client, headers, mode)
            level = out["result"].get("starting_level")
            rw = sqlite3.connect(f"file:{CLONE_PATH}?mode=ro", uri=True)
            graded = rw.execute(
                "SELECT COUNT(*), COALESCE(SUM(is_correct),0) FROM test_answers WHERE test_id=?",
                (out["test_id"],)).fetchone()
            rw.close()
            ok = level == want_level and graded[0] == 30 and graded[1] == want_correct
            check(f"F domain{d} all-{mode} graded", ok,
                  f"level={level} answers={graded[0]} is_correct_sum={graded[1]}")

results = {"checks": CHECKS, "failures": FAILURES, "passed": sum(CHECKS.values()), "total": len(CHECKS)}
(RUNTIME / "readiness_verify_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
print(f"\n{results['passed']}/{results['total']} readiness checks passed.")
if FAILURES:
    print("FAILURES:")
    for f in FAILURES:
        print(" -", f)
    sys.exit(1)
