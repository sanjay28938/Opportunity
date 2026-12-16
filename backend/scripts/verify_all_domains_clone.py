"""End-to-end verification of all 10 domains against an ISOLATED DB clone.

For each domain: signup -> profile (rotating BCA/MCA + semester) ->
diagnostic (rotating target starting level) -> plan generation ->
first-phase authenticity -> checkpoint alignment -> lesson completion ->
Mark-done mastery gate (409 before evidence, 200 after) -> persistence.

Requires DATABASE_URL pointing at the clone (script enforces the path
contains 'audit_clone'). Writes results JSON next to the clone DB.
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
RUNTIME = BACKEND_DIR / ".runtime"
CLONE_PATH = RUNTIME / "audit_clone.db"

os.environ["DATABASE_URL"] = f"sqlite:///./.runtime/audit_clone.db"
os.environ["AUTH_THROTTLE_DB_PATH"] = str(RUNTIME / "audit_throttle.db")
os.environ["AI_MOCK_MODE"] = "true"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.services.domain_registry import list_all_registry_domains  # noqa: E402

REGISTRY = {e.id: e for e in list_all_registry_domains()}
START_WEEK_BY_LEVEL = {"beginner": 1, "beginner_plus": 5, "intermediate": 10, "advanced": 18}
LEVEL_PLAN = ["advanced", "beginner", "beginner_plus", "intermediate"]
# fraction of correct answers per difficulty tier to land each starting level
TIER_FRACTIONS = {
    "beginner": {"basic": 0.5, "intermediate": 0.0, "advanced": 0.0},
    "beginner_plus": {"basic": 1.0, "intermediate": 0.3, "advanced": 0.0},
    "intermediate": {"basic": 1.0, "intermediate": 0.8, "advanced": 0.2},
    "advanced": {"basic": 1.0, "intermediate": 1.0, "advanced": 0.8},
}

clone = sqlite3.connect(f"file:{CLONE_PATH}?mode=ro", uri=True)
Q_CORRECT = {r[0]: (r[1], r[2]) for r in clone.execute("SELECT id, correct_answer, difficulty FROM questions")}
QC_CORRECT = {r[0]: r[1] for r in clone.execute("SELECT id, correct_option_index FROM quick_check_questions")}
WEEK_TITLE = {(r[0], r[1]): r[2] for r in clone.execute("SELECT domain_id, week_number, title FROM curriculum_weeks")}
clone.close()


def signup_login(client, email: str) -> dict:
    r = client.post("/auth/signup", json={
        "email": email, "password": "SecurePassword123!", "full_name": "Audit Student",
        "college_code": "CAMPUS-2026", "consent_given": True,
    })
    assert r.status_code in (200, 201), f"signup {email}: {r.status_code} {r.text[:200]}"
    r = client.post("/auth/login", json={"email": email, "password": "SecurePassword123!"})
    assert r.status_code == 200, f"login {email}: {r.status_code} {r.text[:200]}"
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def run_diagnostic(client, headers, target_level: str) -> dict:
    fractions = TIER_FRACTIONS[target_level]
    targets = {tier: round(frac * 10) for tier, frac in fractions.items()}
    seen = {tier: 0 for tier in fractions}
    r = client.post("/diagnostic/start", headers=headers)
    assert r.status_code == 200, f"diagnostic start: {r.status_code} {r.text[:300]}"
    test_id = r.json()["test_id"]
    question = r.json()["question"]
    domain_id = r.json()["domain_id"]
    while question:
        qid = question["id"]
        correct, difficulty = Q_CORRECT[qid]
        seen[difficulty] += 1
        if seen[difficulty] <= targets[difficulty]:
            answer = correct
        else:
            answer = next(o for o in question["options"] if o != correct)
        r = client.post(f"/diagnostic/{test_id}/answer", headers=headers,
                        json={"question_id": qid, "selected_answer": answer, "time_spent_seconds": 5})
        assert r.status_code == 200, f"answer: {r.status_code} {r.text[:300]}"
        body = r.json()
        question = None if body.get("completed") else body.get("question")
    r = client.get(f"/diagnostic/{test_id}/result", headers=headers)
    assert r.status_code == 200, f"result: {r.status_code} {r.text[:300]}"
    result = r.json()
    return {"test_id": test_id, "domain_id": domain_id, "result": result}


def main() -> None:
    assert "audit_clone" in str(CLONE_PATH)
    rows = []
    with TestClient(app) as client:
        for domain_id in range(1, 11):
            entry = REGISTRY[domain_id]
            target_level = LEVEL_PLAN[(domain_id - 1) % 4]
            is_bca = domain_id % 2 == 1
            course = "BCA" if is_bca else "MCA"
            semester = ((domain_id - 1) % 4) + 1 if not is_bca else ((domain_id - 1) // 2) + 1
            degree_years = 3 if is_bca else 2
            email = f"audit_domain_{domain_id}@example.com"
            headers = signup_login(client, email)

            payload = {
                "college_name": "Audit University",
                "course": course,
                "year_of_study": max(1, (semester + 1) // 2),
                "skills": list(entry.suggested_competencies[:3]),
                "interests": ["Career Growth"],
                "target_role": entry.name,
                "domain_id": domain_id,
                "current_semester": semester,
                "degree_duration_years": degree_years,
                "hours_per_week": 15,
                "short_goal": "Verify domain curriculum alignment end to end",
            }
            r = client.put("/profile", json=payload, headers=headers)
            assert r.status_code == 200, f"domain {domain_id} profile: {r.status_code} {r.text[:300]}"

            diag = run_diagnostic(client, headers, target_level)
            starting_level = diag["result"].get("starting_level")
            assert diag["domain_id"] == domain_id, (domain_id, diag["domain_id"])
            start_week = START_WEEK_BY_LEVEL.get(starting_level, 1)

            r = client.post("/plans/generate", headers=headers)
            assert r.status_code == 201, f"domain {domain_id} plan: {r.status_code} {r.text[:300]}"
            plan = r.json()
            plan_id = plan["id"]
            steps = plan["steps"]
            phases = plan.get("roadmap", {}).get("phases") or []
            first_phase = steps[0].get("phase_name", "") if steps else (phases[0].get("name", "") if phases else "")
            expected_first = f"Week {start_week}: {WEEK_TITLE.get((domain_id, start_week), '')}"
            all_text = " ".join(
                [p.get("name", "") for p in phases] + [s.get("title", "") for s in steps]
            ).lower()
            contaminated = domain_id != 3 and "html5" in all_text
            ckpts = plan.get("checkpoint_schedule", [])
            import re as _re

            _m = _re.match(r"Week (\d+): (.+)", ckpts[0].get("phase_name", "") if ckpts else "")
            ckpt1_authentic = bool(
                _m and WEEK_TITLE.get((domain_id, int(_m.group(1)))) == _m.group(2)
            ) if _m and int(_m.group(1)) <= 26 else bool(_m)

            # Mastery gate: bare toggle must be refused.
            learn_step = steps[0]
            practice_step = steps[1] if len(steps) > 1 else None
            pre = client.patch(f"/plan-steps/{learn_step['id']}", headers=headers)
            gate_before = pre.status_code

            # Lesson evidence for the first day of the starting week.
            r = client.get(f"/curriculum/days/{start_week}/1", params={"domain_id": domain_id}, headers=headers)
            assert r.status_code == 200, f"domain {domain_id} day: {r.status_code} {r.text[:300]}"
            day = r.json()
            concepts = day.get("concepts", [])
            for concept in concepts:
                for qc in concept.get("quick_checks", []):
                    client.post(
                        f"/curriculum/quick-checks/{qc['id']}/answer", headers=headers,
                        json={"question_id": qc["id"], "selected_option_index": QC_CORRECT[qc["id"]]},
                    )
                cr = client.post(f"/curriculum/concepts/{concept['id']}/complete", headers=headers)
                assert cr.status_code == 200, f"complete {concept['id']}: {cr.status_code} {cr.text[:200]}"
            tasks = day.get("tasks", [])
            evidence_path = "concepts+quickchecks" if concepts else "none"
            post = client.patch(f"/plan-steps/{learn_step['id']}", headers=headers)
            if post.status_code == 409 and tasks:
                # No published concepts on this day: task attempt is the evidence.
                tr = client.post(f"/curriculum/tasks/{tasks[0]['id']}/attempt", headers=headers,
                                 json={"attempt_text": "Audit verification task attempt for the first day lesson."})
                assert tr.status_code == 200, f"task attempt: {tr.status_code} {tr.text[:200]}"
                evidence_path = "task-fallback"
                post = client.patch(f"/plan-steps/{learn_step['id']}", headers=headers)
            learn_toggle = post.status_code

            practice_toggle = None
            if practice_step:
                pre2 = client.patch(f"/plan-steps/{practice_step['id']}", headers=headers)
                if pre2.status_code == 409 and tasks:
                    tr = client.post(f"/curriculum/tasks/{tasks[0]['id']}/attempt", headers=headers,
                                     json={"attempt_text": "Audit verification practice attempt for the first day drills."})
                    assert tr.status_code == 200, f"task attempt 2: {tr.status_code} {tr.text[:200]}"
                    done2 = client.patch(f"/plan-steps/{practice_step['id']}", headers=headers)
                    practice_toggle = done2.status_code
                else:
                    practice_toggle = pre2.status_code

            fetched = client.get(f"/plans/{plan_id}", headers=headers)
            assert fetched.status_code == 200
            done_ids = {s["id"] for s in fetched.json()["steps"] if s.get("is_done")}

            row = {
                "domain_id": domain_id,
                "domain": entry.name,
                "course": course,
                "semester": semester,
                "target_level": target_level,
                "diagnostic_starting_level": starting_level,
                "plan_source": plan.get("source"),
                "duration_months": plan.get("duration_months"),
                "first_phase_expected": expected_first,
                "first_phase_actual": first_phase,
                "first_phase_matches": first_phase == expected_first,
                "html5_contamination": contaminated,
                "step_count": len(steps),
                "checkpoint_count": len(ckpts),
                "checkpoint1_week_authentic": ckpt1_authentic,
                "checkpoint1": ckpts[0] if ckpts else None,
                "day1_concepts_served": len(concepts),
                "evidence_path": evidence_path,
                "gate_before_evidence": gate_before,
                "learn_toggle_after_evidence": learn_toggle,
                "practice_toggle_after_task": practice_toggle,
                "persisted_done": sorted(done_ids),
            }
            row["ok"] = (
                row["first_phase_matches"]
                and ckpt1_authentic
                and not contaminated
                and gate_before == 409
                and learn_toggle == 200
                and (practice_toggle in (200, None))
                and learn_step["id"] in done_ids
            )
            rows.append(row)
            print(
                f"D{domain_id} {entry.name}: level={starting_level} expectWeek={start_week} "
                f"firstPhaseOK={row['first_phase_matches']} ckpts={len(ckpts)} steps={len(steps)} "
                f"concepts={len(concepts)} gate={gate_before}->{learn_toggle} practice={practice_toggle} ok={row['ok']}"
            )
            if not row["first_phase_matches"]:
                print("   expected:", expected_first)
                print("   actual  :", first_phase)

    out = RUNTIME / "audit_verify_results.json"
    out.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    passed = sum(1 for r in rows if r["ok"])
    print(f"\n{passed}/10 domains fully verified. Results: {out}")


if __name__ == "__main__":
    main()
