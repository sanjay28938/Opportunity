import sqlite3
import subprocess
import sys
import os

# Create clone
src = sqlite3.connect("backend/opportunity.db")
dst = sqlite3.connect("scratch/phase2b_dry_run_clone.db")
src.backup(dst)
src.close()
dst.close()
print("Cloned backend/opportunity.db -> scratch/phase2b_dry_run_clone.db")

# Run remediator with --dry-run
cmd = [
    sys.executable,
    "backend/scripts/phase2b_task_remediator.py",
    "--db-path", "scratch/phase2b_dry_run_clone.db",
    "--dry-run"
]
p = subprocess.run(cmd, capture_output=True, text=True)
print("STDOUT:\n", p.stdout)
print("STDERR:\n", p.stderr)
print("Return code:", p.returncode)

if os.path.exists("scratch/phase2b_dry_run_clone.db"):
    os.remove("scratch/phase2b_dry_run_clone.db")
