"""OpportunityAI Phase 4: Recognition, Badges and Student Competency Profile Engine.

Provides:
1. Automated badge evaluation across project building, domain mastery, and engagement.
2. Head Admin distinction awards.
3. Strict separation between appreciation/achievement badges (non-cryptographic)
   and HMAC-SHA256 verified project credentials.
4. Comprehensive multidimensional student competency profile synthesis.
"""

from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import select, func, and_
from sqlalchemy.orm import Session

from app.models.badge import Badge, UserBadge
from app.models.user import User
from app.models.profile import Profile
from app.models.domain import Domain
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek
from app.models.project import StudentProject, ProjectCredential
from app.models.understanding import ConceptUnderstandingRecord
from app.schemas.badge import (
    BadgeResponse,
    UserBadgeResponse,
    DomainCompetencySummary,
    VectorAverageScores,
    StudentCompetencyProfileResponse,
)

DEFAULT_BADGES = [
    {
        "slug": "project_first_step",
        "name": "Project Builder: First Flight",
        "description": "Successfully completed and defended first practical project.",
        "category": "PROJECT_BUILDER",
        "tier": "bronze",
        "icon": "code",
        "is_cryptographic": False,
        "criteria_type": "completed_projects",
        "criteria_threshold": 1,
    },
    {
        "slug": "project_master",
        "name": "Project Master: Systems Architect",
        "description": "Successfully defended 3 rigorous practical projects.",
        "category": "PROJECT_BUILDER",
        "tier": "gold",
        "icon": "shield-check",
        "is_cryptographic": False,
        "criteria_type": "completed_projects",
        "criteria_threshold": 3,
    },
    {
        "slug": "domain_java_adept",
        "name": "Java Core Craftsman",
        "description": "Achieved VERIFIED_MASTERED across at least 3 Java concepts.",
        "category": "DOMAIN_MASTERY",
        "tier": "silver",
        "icon": "coffee",
        "is_cryptographic": False,
        "criteria_type": "mastered_domain_1",
        "criteria_threshold": 3,
    },
    {
        "slug": "domain_python_adept",
        "name": "Python Data Practitioner",
        "description": "Achieved VERIFIED_MASTERED across at least 3 Python concepts.",
        "category": "DOMAIN_MASTERY",
        "tier": "silver",
        "icon": "terminal",
        "is_cryptographic": False,
        "criteria_type": "mastered_domain_2",
        "criteria_threshold": 3,
    },
    {
        "slug": "cui_high_achiever",
        "name": "Cognitive Mastery: 90+ CUI",
        "description": "Attained an outstanding Composite Understanding Index of 0.90 or above on a concept.",
        "category": "ACADEMIC_EXCELLENCE",
        "tier": "gold",
        "icon": "sparkles",
        "is_cryptographic": False,
        "criteria_type": "cui_threshold_90",
        "criteria_threshold": 1,
    },
    {
        "slug": "head_admin_fellow",
        "name": "Head Admin Fellowship",
        "description": "Distinguished academic honor conferred by Head Administration.",
        "category": "HEAD_ADMIN_HONOR",
        "tier": "platinum",
        "icon": "crown",
        "is_cryptographic": False,
        "criteria_type": "manual_admin",
        "criteria_threshold": 1,
    },
]


class BadgeService:
    @staticmethod
    def seed_default_badges(db: Session) -> None:
        """Seeds standard platform badges if not already present."""
        for b_data in DEFAULT_BADGES:
            exists = db.execute(
                select(Badge).where(Badge.slug == b_data["slug"])
            ).scalar_one_or_none()
            if not exists:
                badge = Badge(**b_data)
                db.add(badge)
        db.commit()

    @staticmethod
    def evaluate_and_award_badges(db: Session, user_id: int) -> list[UserBadge]:
        """
        Evaluates student accomplishments and awards earned badges idempotently.
        """
        BadgeService.seed_default_badges(db)

        existing_user_badges = db.execute(
            select(UserBadge.badge_id).where(UserBadge.user_id == user_id)
        ).scalars().all()
        awarded_badge_ids = set(existing_user_badges)

        all_badges = db.execute(select(Badge)).scalars().all()
        badge_map = {b.slug: b for b in all_badges}

        newly_awarded: list[UserBadge] = []
        now = datetime.now(timezone.utc)

        # 1. Check completed projects count
        completed_projects_count = db.execute(
            select(func.count(StudentProject.id)).where(
                StudentProject.user_id == user_id,
                StudentProject.status == "COMPLETED",
            )
        ).scalar_one()

        if completed_projects_count >= 1 and "project_first_step" in badge_map:
            b = badge_map["project_first_step"]
            if b.id not in awarded_badge_ids:
                ub = UserBadge(
                    user_id=user_id,
                    badge_id=b.id,
                    awarded_at=now,
                    award_reason="Completed first practical project defense.",
                    extra_metadata={"projects_completed": completed_projects_count},
                )
                db.add(ub)
                newly_awarded.append(ub)
                awarded_badge_ids.add(b.id)

        if completed_projects_count >= 3 and "project_master" in badge_map:
            b = badge_map["project_master"]
            if b.id not in awarded_badge_ids:
                ub = UserBadge(
                    user_id=user_id,
                    badge_id=b.id,
                    awarded_at=now,
                    award_reason="Completed 3 practical project defenses.",
                    extra_metadata={"projects_completed": completed_projects_count},
                )
                db.add(ub)
                newly_awarded.append(ub)
                awarded_badge_ids.add(b.id)

        # 2. Check CUI >= 0.90 achievement
        high_cui_count = db.execute(
            select(func.count(ConceptUnderstandingRecord.id)).where(
                ConceptUnderstandingRecord.user_id == user_id,
                ConceptUnderstandingRecord.cui.isnot(None),
                ConceptUnderstandingRecord.cui >= 0.90,
            )
        ).scalar_one()

        if high_cui_count >= 1 and "cui_high_achiever" in badge_map:
            b = badge_map["cui_high_achiever"]
            if b.id not in awarded_badge_ids:
                ub = UserBadge(
                    user_id=user_id,
                    badge_id=b.id,
                    awarded_at=now,
                    award_reason="Achieved CUI score >= 0.90 on a concept.",
                    extra_metadata={"high_cui_concepts_count": high_cui_count},
                )
                db.add(ub)
                newly_awarded.append(ub)
                awarded_badge_ids.add(b.id)

        # 3. Check Domain Mastery for Java (Domain 1)
        java_mastered_count = db.execute(
            select(func.count(ConceptUnderstandingRecord.id))
            .join(Concept, ConceptUnderstandingRecord.concept_id == Concept.id)
            .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
            .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
            .where(
                ConceptUnderstandingRecord.user_id == user_id,
                CurriculumWeek.domain_id == 1,
                ConceptUnderstandingRecord.mastery_status == "VERIFIED_MASTERED",
            )
        ).scalar_one()

        if java_mastered_count >= 3 and "domain_java_adept" in badge_map:
            b = badge_map["domain_java_adept"]
            if b.id not in awarded_badge_ids:
                ub = UserBadge(
                    user_id=user_id,
                    badge_id=b.id,
                    awarded_at=now,
                    award_reason="Mastered 3 or more foundational Java concepts.",
                    extra_metadata={"mastered_java_concepts": java_mastered_count},
                )
                db.add(ub)
                newly_awarded.append(ub)
                awarded_badge_ids.add(b.id)

        # 4. Check Domain Mastery for Python (Domain 2)
        python_mastered_count = db.execute(
            select(func.count(ConceptUnderstandingRecord.id))
            .join(Concept, ConceptUnderstandingRecord.concept_id == Concept.id)
            .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
            .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
            .where(
                ConceptUnderstandingRecord.user_id == user_id,
                CurriculumWeek.domain_id == 2,
                ConceptUnderstandingRecord.mastery_status == "VERIFIED_MASTERED",
            )
        ).scalar_one()

        if python_mastered_count >= 3 and "domain_python_adept" in badge_map:
            b = badge_map["domain_python_adept"]
            if b.id not in awarded_badge_ids:
                ub = UserBadge(
                    user_id=user_id,
                    badge_id=b.id,
                    awarded_at=now,
                    award_reason="Mastered 3 or more foundational Python concepts.",
                    extra_metadata={"mastered_python_concepts": python_mastered_count},
                )
                db.add(ub)
                newly_awarded.append(ub)
                awarded_badge_ids.add(b.id)

        if newly_awarded:
            db.commit()
            for ub in newly_awarded:
                db.refresh(ub)

        return newly_awarded

    @staticmethod
    def award_admin_badge(
        db: Session,
        user_id: int,
        badge_slug: str,
        admin_user_id: int,
        reason: str,
    ) -> UserBadge:
        """Awards a head-admin distinction badge to a student."""
        BadgeService.seed_default_badges(db)

        badge = db.execute(
            select(Badge).where(Badge.slug == badge_slug)
        ).scalar_one_or_none()
        if not badge:
            raise ValueError(f"Badge with slug '{badge_slug}' does not exist.")

        existing = db.execute(
            select(UserBadge).where(
                UserBadge.user_id == user_id,
                UserBadge.badge_id == badge.id,
            )
        ).scalar_one_or_none()

        if existing:
            existing.award_reason = reason
            existing.awarded_by_user_id = admin_user_id
            db.commit()
            db.refresh(existing)
            return existing

        ub = UserBadge(
            user_id=user_id,
            badge_id=badge.id,
            awarded_at=datetime.now(timezone.utc),
            awarded_by_user_id=admin_user_id,
            award_reason=reason,
            extra_metadata={"awarded_by_admin": True},
        )
        db.add(ub)
        db.commit()
        db.refresh(ub)
        return ub

    @staticmethod
    def get_student_competency_profile(
        db: Session,
        user_id: int,
    ) -> StudentCompetencyProfileResponse:
        """
        Synthesizes a complete multidimensional student competency profile:
        - CUI distributions & vector averages
        - Domain-by-domain mastery
        - Completed projects & cryptographically verified credentials
        - Recognition badges
        """
        user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
        if not user:
            raise ValueError(f"User with ID {user_id} not found.")

        profile = db.execute(select(Profile).where(Profile.user_id == user_id)).scalar_one_or_none()
        college_name = profile.college_name if profile else (user.college.name if user.college else None)

        # Trigger badge evaluation
        BadgeService.evaluate_and_award_badges(db, user_id)

        # Query all understanding records
        records = db.execute(
            select(ConceptUnderstandingRecord).where(
                ConceptUnderstandingRecord.user_id == user_id
            )
        ).scalars().all()

        # Compute vector averages
        transfer_scores = [r.transfer_score for r in records if r.transfer_score is not None]
        debug_scores = [r.debug_score for r in records if r.debug_score is not None]
        prediction_scores = [r.prediction_score for r in records if r.prediction_score is not None]
        retention_scores = [r.retention_score for r in records if r.retention_score is not None]
        cui_scores = [r.cui for r in records if r.cui is not None]

        overall_cui = round(sum(cui_scores) / len(cui_scores), 4) if cui_scores else None

        vector_averages = VectorAverageScores(
            transfer=round(sum(transfer_scores) / len(transfer_scores), 4) if transfer_scores else None,
            debug=round(sum(debug_scores) / len(debug_scores), 4) if debug_scores else None,
            prediction=round(sum(prediction_scores) / len(prediction_scores), 4) if prediction_scores else None,
            retention=round(sum(retention_scores) / len(retention_scores), 4) if retention_scores else None,
        )

        # Domain summaries
        domains = db.execute(select(Domain).order_by(Domain.id.asc())).scalars().all()
        domain_summaries: list[DomainCompetencySummary] = []

        for d in domains:
            # Query concepts for this domain
            d_records = db.execute(
                select(ConceptUnderstandingRecord)
                .join(Concept, ConceptUnderstandingRecord.concept_id == Concept.id)
                .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
                .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
                .where(
                    ConceptUnderstandingRecord.user_id == user_id,
                    CurriculumWeek.domain_id == d.id,
                )
            ).scalars().all()

            d_cuis = [r.cui for r in d_records if r.cui is not None]
            avg_d_cui = round(sum(d_cuis) / len(d_cuis), 4) if d_cuis else None
            m_count = sum(1 for r in d_records if r.mastery_status == "VERIFIED_MASTERED")
            p_count = sum(1 for r in d_records if r.mastery_status == "PROVISIONAL_COMPETENT")
            s_count = sum(1 for r in d_records if r.mastery_status == "STRUGGLING")

            domain_summaries.append(
                DomainCompetencySummary(
                    domain_id=d.id,
                    domain_name=d.name,
                    average_cui=avg_d_cui,
                    mastered_count=m_count,
                    provisional_count=p_count,
                    struggling_count=s_count,
                )
            )

        # Fetch badges
        user_badges_rows = db.execute(
            select(UserBadge)
            .where(UserBadge.user_id == user_id)
            .order_by(UserBadge.awarded_at.desc())
        ).scalars().all()

        badge_responses: list[UserBadgeResponse] = []
        for ub in user_badges_rows:
            badge_responses.append(
                UserBadgeResponse(
                    id=ub.id,
                    badge=BadgeResponse.model_validate(ub.badge),
                    awarded_at=ub.awarded_at,
                    award_reason=ub.award_reason,
                    extra_metadata=ub.extra_metadata or {},
                )
            )

        # Fetch projects & cryptographically verified credentials
        completed_projects = db.execute(
            select(func.count(StudentProject.id)).where(
                StudentProject.user_id == user_id,
                StudentProject.status == "COMPLETED",
            )
        ).scalar_one()

        credentials = db.execute(
            select(ProjectCredential, StudentProject)
            .join(StudentProject, ProjectCredential.student_project_id == StudentProject.id)
            .where(StudentProject.user_id == user_id)
            .order_by(ProjectCredential.issued_at.desc())
        ).all()

        credentials_list: list[dict[str, Any]] = []
        for cred, proj in credentials:
            credentials_list.append({
                "credential_id": cred.credential_id,
                "project_id": proj.template_id,
                "tier": cred.verification_tier,
                "issued_at": cred.issued_at.isoformat() if cred.issued_at else None,
                "verification_url": f"/verify/{cred.credential_id}",
                "is_cryptographic": True,
            })

        return StudentCompetencyProfileResponse(
            user_id=user.id,
            full_name=user.full_name,
            email=user.email,
            college_name=college_name,
            overall_cui=overall_cui,
            vector_averages=vector_averages,
            domains=domain_summaries,
            badges=badge_responses,
            verified_credentials_count=len(credentials_list),
            completed_projects_count=completed_projects,
            credentials=credentials_list,
        )
