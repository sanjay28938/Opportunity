import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models.user import User
from app.services.auth_service import create_access_token

client = TestClient(app)
db = SessionLocal()

student = db.query(User).filter(User.role == "student").first()
token = create_access_token(subject=student.id)
headers = {"Authorization": f"Bearer {token}"}

# 1. FDE Student access blocked check
resp_weeks = client.get("/curriculum/weeks?domain_id=5", headers=headers)
print("Live Student FDE weeks status:", resp_weeks.status_code, resp_weeks.json()["detail"])
assert resp_weeks.status_code == 400
assert "currently in authoring" in resp_weeks.json()["detail"]

resp_day = client.get("/curriculum/days/1/1?domain_id=5", headers=headers)
print("Live Student FDE day status:", resp_day.status_code, resp_day.json()["detail"])
assert resp_day.status_code == 400
assert "currently in authoring" in resp_day.json()["detail"]

# 2. Published domains check
resp_py = client.get("/curriculum/days/1/1?domain_id=2", headers=headers)
assert resp_py.status_code == 200
print("Live Student Python Day 1 active concepts:", len(resp_py.json()["concepts"]))
assert len(resp_py.json()["concepts"]) == 3

db.close()
print("Live API FDE guard verification successful!")
