import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.database import SessionLocal
from app.models.plan import Plan
from app.models.profile import Profile
from app.ai.template_generator import generate_template_plan

db = SessionLocal()
try:
    plans = db.query(Plan).all()
    print(f"Found {len(plans)} plans to enrich.")
    for p in plans:
        prof = db.query(Profile).filter(Profile.user_id == p.user_id).first()
        if prof:
            enriched = generate_template_plan(prof)
            p.result_json = enriched.model_dump()
            print(f"Enriched Plan {p.id} for user {p.user_id}")
    db.commit()
    print("Successfully committed enriched plans.")
finally:
    db.close()
