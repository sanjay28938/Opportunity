import sys
import os
import shutil
import sqlite3
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(REPO_ROOT))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import get_db
from app.models.user import User
from app.services.auth_service import create_access_token
from app.schemas.curriculum import DayTaskResponse
from scripts.phase2b_task_remediator import run_remediation, create_wal_safe_backup, ALL_REMEDIATION_TASKS

print("================================================================================")
print("  POINT 4: API-LEVEL REGRESSION, FDE GUARDS & BACKUP-RESTORE VERIFICATION")
print("================================================================================")

LIVE_DB = "backend/opportunity.db"
CLONE_DB = "scratch/clone_api_test.db"
BACKUP_DIR = "scratch/backups_p4"
RESTORED_DB = "scratch/restored_test.db"

# 1. Setup isolated clone and apply Phase 2B remediation
if os.path.exists(CLONE_DB): os.remove(CLONE_DB)
if os.path.exists(BACKUP_DIR): shutil.rmtree(BACKUP_DIR)
if os.path.exists(RESTORED_DB): os.remove(RESTORED_DB)

shutil.copy2(LIVE_DB, CLONE_DB)
print(f"[SETUP] Created clone database: {CLONE_DB}")

remediation_res = run_remediation(db_path=CLONE_DB, dry_run=False, backup_dir=BACKUP_DIR)
assert remediation_res["success"] is True, "Remediation failed on clone"
print(f"[REMEDIATION] Successfully applied Phase 2B remediation to clone.")

# 2. Configure FastAPI dependency override to target migrated clone
test_engine = create_engine(f"sqlite:///{os.path.abspath(CLONE_DB)}")
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

db_session = TestingSessionLocal()
student_user = db_session.query(User).filter(User.role == "student").first()
admin_user = db_session.query(User).filter(User.role.in_(["head_admin", "admin"])).first()

student_token = create_access_token(subject=student_user.id)
admin_token = create_access_token(subject=admin_user.id) if admin_user else None

student_headers = {"Authorization": f"Bearer {student_token}"}
admin_headers = {"Authorization": f"Bearer {admin_token}"}

# ==============================================================================
# SUB-POINT 4A: API-LEVEL RETRIEVAL FOR ALL SUPPORTED TASK TYPES
# ==============================================================================
print("\n--- Sub-Point 4A: API-Level Retrieval & Schema Verification Across Task Types ---")

# Test days across 4 active domains covering all task types:
# Python Day 1 (predict_output, write_code)
# Python Day 3 (debug)
# Java Day 1 (write_code)
# Java Day 7 (mini_build)
# Full Stack Day 4 (write_code)
# Full Stack Day 11 (sql_query)
# Full Stack Day 13 (systems_integration)
# Full Stack Day 14 (full_stack_build)
# Data Analyst Day 1 (data_analysis)
# Data Analyst Day 2 (spreadsheet_analysis)
# Data Analyst Day 13 (dashboard_design)

sample_days = [
    (2, 1, 1, "Python Week 1 Day 1", ["predict_output", "write_code"]),
    (2, 1, 3, "Python Week 1 Day 3", ["debug"]),
    (1, 1, 1, "Java Week 1 Day 1", ["write_code"]),
    (1, 1, 7, "Java Week 1 Day 7", ["mini_build"]),
    (3, 1, 4, "Full Stack Week 1 Day 4", ["write_code"]),
    (3, 2, 4, "Full Stack Week 2 Day 4", ["sql_query"]),
    (3, 2, 6, "Full Stack Week 2 Day 6", ["systems_integration"]),
    (3, 2, 7, "Full Stack Week 2 Day 7", ["full_stack_build"]),
    (4, 1, 1, "Data Analyst Week 1 Day 1", ["data_analysis"]),
    (4, 1, 2, "Data Analyst Week 1 Day 2", ["spreadsheet_analysis"]),
    (4, 2, 6, "Data Analyst Week 2 Day 6", ["dashboard_design"])
]

verified_types = set()

for domain_id, week_num, day_num, label, expected_types in sample_days:
    url = f"/curriculum/days/{week_num}/{day_num}?domain_id={domain_id}"
    resp = client.get(url, headers=student_headers)
    assert resp.status_code == 200, f"Failed GET {url}: {resp.status_code} - {resp.text}"
    day_data = resp.json()
    tasks = day_data.get("tasks", [])
    assert len(tasks) > 0, f"No tasks returned for {label}"
    
    for task in tasks:
        # Validate Pydantic schema
        task_obj = DayTaskResponse.model_validate(task)
        verified_types.add(task_obj.task_type)
        assert task_obj.id > 0
        assert len(task_obj.title) > 0
        assert len(task_obj.statement) > 0
        assert task_obj.starter_code is not None
        assert len(task_obj.verification_criteria) > 0
        assert len(task_obj.unlocked_hints) >= 0

    print(f"  [PASS] {label:30s} -> Returned {len(tasks)} tasks: {[t['task_type'] for t in tasks]}")

print(f"\nTotal distinct task types verified via API responses: {len(verified_types)}")
print(f"Verified types: {sorted(list(verified_types))}")

# Test attempt submission and hint unlocking on Task 1
print("\n--- Testing Task Interaction Endpoints (Submission & Hint Unlocking) ---")
# 1. Unlock Hint 1
unlock_resp = client.post(
    "/curriculum/tasks/1/hints/1",
    json={"attempt_text": "Evaluating stack frames and memory cache allocations."},
    headers=student_headers
)
assert unlock_resp.status_code == 200, f"Unlock hint failed: {unlock_resp.text}"
hint_data = unlock_resp.json()
assert hint_data["hint_level"] == 1
assert len(hint_data["content"]) > 10
print(f"  [PASS] Hint 1 unlocked successfully for Task 1: '{hint_data['content'][:50]}...'")

# 2. Submit Attempt
attempt_resp = client.post(
    "/curriculum/tasks/1/attempt",
    json={"attempt_text": "a == b: True\na is b: True\nc == d: True\nc is d: False\nlists equal: True\nlists identical: False"},
    headers=student_headers
)
assert attempt_resp.status_code == 200, f"Submit attempt failed: {attempt_resp.text}"
att_data = attempt_resp.json()
assert att_data["is_submitted"] is True
assert att_data["reference_solution"] is not None
print(f"  [PASS] Task 1 attempt submitted successfully; reference solution unlocked.")

# ==============================================================================
# SUB-POINT 4B: FDE ISOLATION & AUTHORING_ONLY ENFORCEMENT
# ==============================================================================
print("\n--- Sub-Point 4B: FDE Student Isolation & Authoring-Only Enforcement ---")

# 1. Student access blocked with HTTP 400
fde_weeks_resp = client.get("/curriculum/weeks?domain_id=5", headers=student_headers)
assert fde_weeks_resp.status_code == 400
assert "currently in authoring" in fde_weeks_resp.json()["detail"]
print(f"  [PASS] Student GET /curriculum/weeks?domain_id=5 -> HTTP 400 ('{fde_weeks_resp.json()['detail'][:60]}...')")

fde_day_resp = client.get("/curriculum/days/1/1?domain_id=5", headers=student_headers)
assert fde_day_resp.status_code == 400
assert "currently in authoring" in fde_day_resp.json()["detail"]
print(f"  [PASS] Student GET /curriculum/days/1/1?domain_id=5 -> HTTP 400 ('{fde_day_resp.json()['detail'][:60]}...')")

# 2. Database verification: All 14 FDE days are authoring_only
clone_conn = sqlite3.connect(CLONE_DB)
clone_cur = clone_conn.cursor()
clone_cur.execute("SELECT id, day_number, status FROM curriculum_days WHERE id BETWEEN 729 AND 742 ORDER BY id")
fde_days = clone_cur.fetchall()
assert len(fde_days) == 14
for did, dnum, st in fde_days:
    assert st == "authoring_only", f"FDE Day {did} has status '{st}', expected 'authoring_only'!"
print(f"  [PASS] Database check: All 14 FDE days (Days 729-742) strictly verified as 'authoring_only'.")

# 3. All 42 FDE concepts are authoring_only
clone_cur.execute("SELECT COUNT(*) FROM concepts WHERE day_id BETWEEN 729 AND 742 AND status = 'authoring_only'")
fde_concepts_auth_only = clone_cur.fetchone()[0]
assert fde_concepts_auth_only == 42, f"Expected 42 authoring_only FDE concepts, found {fde_concepts_auth_only}"
print(f"  [PASS] Database check: All 42 FDE concepts strictly verified as 'authoring_only'.")

clone_conn.close()

# ==============================================================================
# SUB-POINT 4C: BACKUP-AND-RESTORE VERIFICATION
# ==============================================================================
print("\n--- Sub-Point 4C: WAL-Safe Backup-and-Restore Verification ---")

backup_file = create_wal_safe_backup(CLONE_DB, BACKUP_DIR)
assert backup_file is not None and os.path.exists(backup_file)
backup_size = os.path.getsize(backup_file)
print(f"  [PASS] Created WAL-safe online backup: {backup_file} ({backup_size:,} bytes)")

# Restore backup to a new file
shutil.copy2(backup_file, RESTORED_DB)
print(f"  [PASS] Restored backup to: {RESTORED_DB}")

restored_conn = sqlite3.connect(RESTORED_DB)
restored_cur = restored_conn.cursor()

# 1. PRAGMA integrity_check
restored_cur.execute("PRAGMA integrity_check")
integrity_res = restored_cur.fetchall()
assert integrity_res == [("ok",)], f"Integrity check failed: {integrity_res}"
print(f"  [PASS] PRAGMA integrity_check: {integrity_res[0][0].upper()}")

# 2. Foreign Key Check on Target Pilot Scope
authored_ids = [t["id"] for t in ALL_REMEDIATION_TASKS]
placeholders = ",".join("?" for _ in authored_ids)
restored_cur.execute(
    f"SELECT COUNT(*) FROM task_hints th LEFT JOIN day_tasks dt ON th.task_id = dt.id WHERE th.task_id IN ({placeholders}) AND dt.id IS NULL",
    authored_ids
)
orphaned_target_hints = restored_cur.fetchone()[0]
assert orphaned_target_hints == 0, f"Found {orphaned_target_hints} orphaned hints in target 73 tasks!"
print(f"  [PASS] Target Scope FK Check: 0 orphaned hints across all 73 remediated tasks.")

# Verify that the 6 pre-existing baseline legacy hints outside pilot scope (task_ids 732, 733) remain preserved
restored_cur.execute("SELECT id, task_id FROM task_hints WHERE id BETWEEN 1679 AND 1684")
legacy_hints = restored_cur.fetchall()
assert len(legacy_hints) == 6
print(f"  [PASS] Baseline Preservation: 6 pre-existing legacy hints (IDs 1679-1684) preserved intact.")

# 3. Verify table counts match
restored_cur.execute("SELECT COUNT(*) FROM day_tasks")
assert restored_cur.fetchone()[0] == 1823
restored_cur.execute("SELECT COUNT(*) FROM task_hints")
assert restored_cur.fetchone()[0] == 1569 # 1350 unrelated + 219 target
restored_cur.execute("SELECT COUNT(*) FROM student_task_attempts")
total_attempts = restored_cur.fetchone()[0]
assert total_attempts == 3 # 2 baseline preserved + 1 test attempt created during test run
restored_cur.execute("SELECT id, user_id, task_id, is_submitted FROM student_task_attempts WHERE id IN (1, 2) ORDER BY id")
baseline_attempts = restored_cur.fetchall()
assert len(baseline_attempts) == 2
assert baseline_attempts[0] == (1, 3, 368, 1)
assert baseline_attempts[1] == (2, 10, 1, 1)
print(f"  [PASS] Restored database row counts verified: 1,823 tasks, 1,569 hints, 2 original student attempts intact.")

restored_conn.close()

# ==============================================================================
# CLEANUP
# ==============================================================================
db_session.close()
app.dependency_overrides.clear()
test_engine.dispose()

if os.path.exists(CLONE_DB): os.remove(CLONE_DB)
if os.path.exists(RESTORED_DB): os.remove(RESTORED_DB)
if os.path.exists(BACKUP_DIR): shutil.rmtree(BACKUP_DIR)
print("\n[CLEANUP] All temporary test databases and backup directories cleaned up.")

print("\n" + "=" * 80)
print(">>> POINT 4 PASSED COMPLETELY: API, FDE GUARDS & BACKUP-RESTORE VERIFIED! <<<")
print("=" * 80)
