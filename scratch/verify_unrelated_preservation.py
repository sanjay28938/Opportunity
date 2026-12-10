import sys
import os
import shutil
import sqlite3
import hashlib
import json

sys.path.insert(0, '.')
from backend.scripts.phase2b_task_remediator import run_remediation, ALL_REMEDIATION_TASKS

print("=== POINT 3: UNRELATED DATA PRESERVATION VERIFICATION ===")

LIVE_DB = "backend/opportunity.db"
CLONE_DB = "scratch/clone_preservation.db"

# 1. Create fresh isolated clone
if os.path.exists(CLONE_DB):
    os.remove(CLONE_DB)
shutil.copy2(LIVE_DB, CLONE_DB)
print(f"Created isolated test clone: {CLONE_DB}")

authored_ids = [t["id"] for t in ALL_REMEDIATION_TASKS]
authored_ids_set = set(authored_ids)
placeholders = ",".join("?" for _ in authored_ids)

# 2. Extract baseline snapshot before migration
conn_pre = sqlite3.connect(CLONE_DB)
conn_pre.row_factory = sqlite3.Row
cur_pre = conn_pre.cursor()

# 2a. Unrelated day_tasks
cur_pre.execute(f"SELECT * FROM day_tasks WHERE id NOT IN ({placeholders}) ORDER BY id", authored_ids)
pre_unrelated_tasks = [dict(r) for r in cur_pre.fetchall()]

# 2b. Unrelated task_hints
cur_pre.execute(f"SELECT * FROM task_hints WHERE task_id NOT IN ({placeholders}) ORDER BY id", authored_ids)
pre_unrelated_hints = [dict(r) for r in cur_pre.fetchall()]

# 2c. Student task attempts
cur_pre.execute("SELECT * FROM student_task_attempts ORDER BY id")
pre_student_attempts = [dict(r) for r in cur_pre.fetchall()]

# 2d. Global tables baseline
cur_pre.execute("SELECT COUNT(*) FROM concepts")
pre_concept_count = cur_pre.fetchone()[0]

cur_pre.execute("SELECT COUNT(*) FROM curriculum_days")
pre_days_count = cur_pre.fetchone()[0]

cur_pre.execute("SELECT COUNT(*) FROM curriculum_weeks")
pre_weeks_count = cur_pre.fetchone()[0]

cur_pre.execute("SELECT COUNT(*) FROM questions")
pre_mcq_count = cur_pre.fetchone()[0]

cur_pre.execute("SELECT COUNT(*) FROM users")
pre_users_count = cur_pre.fetchone()[0]

conn_pre.close()

print(f"Baseline Snapshot:")
print(f"  Unrelated day_tasks count: {len(pre_unrelated_tasks)}")
print(f"  Unrelated task_hints count: {len(pre_unrelated_hints)}")
print(f"  Student task attempts count: {len(pre_student_attempts)}")
for att in pre_student_attempts:
    print(f"    Attempt ID {att['id']}: user_id={att['user_id']}, task_id={att['task_id']}, is_submitted={att['is_submitted']}")

# 3. Execute full migration on clone
print("\nExecuting run_remediation on clone (dry_run=False)...")
res = run_remediation(db_path=CLONE_DB, dry_run=False, backup_dir="scratch/backups_test")
print(f"Remediation exit status: {res}")
assert res["success"] is True, "Remediation failed on clone!"

# 4. Extract post-migration snapshot
conn_post = sqlite3.connect(CLONE_DB)
conn_post.row_factory = sqlite3.Row
cur_post = conn_post.cursor()

# 4a. Unrelated day_tasks
cur_post.execute(f"SELECT * FROM day_tasks WHERE id NOT IN ({placeholders}) ORDER BY id", authored_ids)
post_unrelated_tasks = [dict(r) for r in cur_post.fetchall()]

# 4b. Unrelated task_hints
cur_post.execute(f"SELECT * FROM task_hints WHERE task_id NOT IN ({placeholders}) ORDER BY id", authored_ids)
post_unrelated_hints = [dict(r) for r in cur_post.fetchall()]

# 4c. Student task attempts
cur_post.execute("SELECT * FROM student_task_attempts ORDER BY id")
post_student_attempts = [dict(r) for r in cur_post.fetchall()]

# 4d. Global tables post
cur_post.execute("SELECT COUNT(*) FROM concepts")
post_concept_count = cur_post.fetchone()[0]

cur_post.execute("SELECT COUNT(*) FROM curriculum_days")
post_days_count = cur_post.fetchone()[0]

cur_post.execute("SELECT COUNT(*) FROM curriculum_weeks")
post_weeks_count = cur_post.fetchone()[0]

cur_post.execute("SELECT COUNT(*) FROM questions")
post_mcq_count = cur_post.fetchone()[0]

cur_post.execute("SELECT COUNT(*) FROM users")
post_users_count = cur_post.fetchone()[0]

# 4e. Target 73 tasks verification
cur_post.execute(f"SELECT COUNT(*) FROM day_tasks WHERE id IN ({placeholders})", authored_ids)
target_task_count = cur_post.fetchone()[0]

cur_post.execute(f"SELECT COUNT(*) FROM task_hints WHERE task_id IN ({placeholders})", authored_ids)
target_hints_count = cur_post.fetchone()[0]

conn_post.close()

# 5. Row-by-row comparisons
print("\n--- COMPARISON RESULTS ---")

# Check 1: 1,750 unrelated tasks
tasks_match = (pre_unrelated_tasks == post_unrelated_tasks)
print(f"1. Unrelated Tasks (1,750 rows): {'IDENTICAL (0 differences)' if tasks_match else 'MISMATCH'}")
if not tasks_match:
    print(f"   Pre count: {len(pre_unrelated_tasks)}, Post count: {len(post_unrelated_tasks)}")
    for i in range(min(len(pre_unrelated_tasks), len(post_unrelated_tasks))):
        if pre_unrelated_tasks[i] != post_unrelated_tasks[i]:
            print(f"   Diff at index {i}: PRE={pre_unrelated_tasks[i]} POST={post_unrelated_tasks[i]}")
            break

# Check 2: Unrelated task_hints
hints_match = (pre_unrelated_hints == post_unrelated_hints)
print(f"2. Unrelated Task Hints: {'IDENTICAL (0 differences)' if hints_match else 'MISMATCH'}")
if not hints_match:
    print(f"   Pre count: {len(pre_unrelated_hints)}, Post count: {len(post_unrelated_hints)}")

# Check 3: Student attempts
attempts_match = (pre_student_attempts == post_student_attempts)
print(f"3. Student Task Attempts (2 rows): {'IDENTICAL (0 differences)' if attempts_match else 'MISMATCH'}")
for att in post_student_attempts:
    print(f"    Post Attempt ID {att['id']}: user_id={att['user_id']}, task_id={att['task_id']}, is_submitted={att['is_submitted']}")

# Check 4: Invariant counts across schema
print("4. Other Schema Invariants:")
print(f"   Concepts: pre={pre_concept_count}, post={post_concept_count} (Delta: {post_concept_count - pre_concept_count})")
print(f"   Days: pre={pre_days_count}, post={post_days_count} (Delta: {post_days_count - pre_days_count})")
print(f"   Weeks: pre={pre_weeks_count}, post={post_weeks_count} (Delta: {post_weeks_count - pre_weeks_count})")
print(f"   MCQs: pre={pre_mcq_count}, post={post_mcq_count} (Delta: {post_mcq_count - pre_mcq_count})")
print(f"   Users: pre={pre_users_count}, post={post_users_count} (Delta: {post_users_count - pre_users_count})")

# Check 5: Target tasks and hints counts
print("5. Target Pilot Scope Invariants:")
print(f"   Target Tasks Updated In-Place: {target_task_count} / 73")
print(f"   Target Hints Synchronized: {target_hints_count} / 219 (exactly 3 per task)")

# Final assertion
all_preservation_passed = (
    tasks_match and
    hints_match and
    attempts_match and
    pre_concept_count == post_concept_count and
    pre_days_count == post_days_count and
    pre_weeks_count == post_weeks_count and
    pre_mcq_count == post_mcq_count and
    pre_users_count == post_users_count and
    target_task_count == 73 and
    target_hints_count == 219
)

print("\n" + "=" * 60)
print(f"UNRELATED DATA PRESERVATION STATUS: {'VERIFIED PASS' if all_preservation_passed else 'FAILED'}")
print("=" * 60)

# Clean up test clone
if os.path.exists(CLONE_DB):
    os.remove(CLONE_DB)
    print("Cleaned up temporary clone.")
