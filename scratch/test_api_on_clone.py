import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import get_db
from app.models.user import User
from app.services.auth_service import create_access_token

CLONE_DB = REPO_ROOT / "scratch" / "clone_opportunity.db"
clone_engine = create_engine(f"sqlite:///{CLONE_DB}")
CloneSession = sessionmaker(bind=clone_engine)

def override_get_db():
    db = CloneSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)
db = CloneSession()

student = db.query(User).filter(User.role == "student").first()
token = create_access_token(subject=student.id)
headers = {"Authorization": f"Bearer {token}"}

# 1. FDE Student access blocked check
resp_weeks = client.get("/curriculum/weeks?domain_id=5", headers=headers)
print("Student FDE weeks status:", resp_weeks.status_code, resp_weeks.json()["detail"])
assert resp_weeks.status_code == 400
assert "currently in authoring" in resp_weeks.json()["detail"]

resp_day = client.get("/curriculum/days/1/1?domain_id=5", headers=headers)
print("Student FDE day status:", resp_day.status_code, resp_day.json()["detail"])
assert resp_day.status_code == 400
assert "currently in authoring" in resp_day.json()["detail"]

# 2. Published domain student access check (Domain 2 - Python)
resp_py_weeks = client.get("/curriculum/weeks?domain_id=2", headers=headers)
print("Student Python weeks status:", resp_py_weeks.status_code, "weeks returned:", len(resp_py_weeks.json()))
assert resp_py_weeks.status_code == 200

resp_py_day = client.get("/curriculum/days/1/1?domain_id=2", headers=headers)
day_data = resp_py_day.json()
print("Student Python Day 1 status:", resp_py_day.status_code, "concepts returned:", len(day_data["concepts"]))
assert resp_py_day.status_code == 200
assert len(day_data["concepts"]) == 3
# Verify none of the returned concepts are archived
for c in day_data["concepts"]:
    assert c.get("status") != "archived"

# 3. Data Analyst Day 13 and Day 14 checks on clone
resp_da_d13 = client.get("/curriculum/days/2/6?domain_id=4", headers=headers)
assert resp_da_d13.status_code == 200
print("Data Analyst Day 13 Title:", resp_da_d13.json()["title"])
assert "Power BI" in resp_da_d13.json()["title"]

resp_da_d14 = client.get("/curriculum/days/2/7?domain_id=4", headers=headers)
assert resp_da_d14.status_code == 200
print("Data Analyst Day 14 Title:", resp_da_d14.json()["title"])
assert "Customer Churn" in resp_da_d14.json()["title"]

db.close()
print("All API checks on migrated clone passed successfully!")
