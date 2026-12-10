"""OpportunityAI Phase 5: Academic Intelligence & College Analytics Engine.

Provides institutional analytics and pedagogical oversight:
1. Cohort Health & Velocity Summary.
2. Curriculum Weak-Spot & Concept Bottleneck Analytics.
3. At-Risk Student Early Warning Detection with Pedagogical Interventions.
4. Multidimensional Placement Readiness Scoring.
"""

from datetime import datetime, timezone, timedelta
from typing import Any, Optional
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.orm import Session

from app.models.college import College
from app.models.user import User
from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek
from app.models.domain import Domain
from app.models.understanding import (
    ConceptUnderstandingRecord,
    StudentMisconceptionLog,
    UnderstandingAttemptHistory,
)
from app.models.project import StudentProject, ProjectCredential
from app.schemas.college_intelligence import (
    CohortHealthSummaryResponse,
    ConceptBottlenecksResponse,
    ConceptBottleneckItem,
    AtRiskStudentsResponse,
    AtRiskStudentItem,
    PlacementReadinessResponse,
    PlacementCandidateItem,
)


class AcademicIntelligenceService:
    @staticmethod
    def get_cohort_health_summary(db: Session, college_id: int) -> CohortHealthSummaryResponse:
        college = db.execute(select(College).where(College.id == college_id)).scalar_one_or_none()
        if not college:
            raise ValueError(f"College with ID {college_id} does not exist.")

        # Total enrolled students
        student_users = db.execute(
            select(User.id).where(
                User.college_id == college_id,
                User.role == "student",
            )
        ).scalars().all()
        student_ids = list(student_users)
        total_students = len(student_ids)

        if total_students == 0:
            return CohortHealthSummaryResponse(
                college_id=college.id,
                college_name=college.name,
                total_students=0,
                active_students_7d=0,
                average_cui=None,
                mastery_rate_pct=0.0,
                completed_projects_count=0,
                credentials_issued_count=0,
            )

        now = datetime.now(timezone.utc)
        seven_days_ago = now - timedelta(days=7)

        # Active students in last 7 days (by attempt history or created_at)
        active_attempt_users = db.execute(
            select(func.distinct(UnderstandingAttemptHistory.user_id)).where(
                UnderstandingAttemptHistory.user_id.in_(student_ids),
                UnderstandingAttemptHistory.attempted_at >= seven_days_ago,
            )
        ).scalars().all()
        active_count = len(set(active_attempt_users))

        # CUI records
        cui_records = db.execute(
            select(ConceptUnderstandingRecord).where(
                ConceptUnderstandingRecord.user_id.in_(student_ids)
            )
        ).scalars().all()

        cuis = [r.cui for r in cui_records if r.cui is not None]
        avg_cui = round(sum(cuis) / len(cuis), 4) if cuis else None

        mastered_records = sum(1 for r in cui_records if r.mastery_status == "VERIFIED_MASTERED")
        total_records = len(cui_records)
        mastery_rate = round((mastered_records / total_records * 100.0), 1) if total_records > 0 else 0.0

        # Completed projects
        completed_projects = db.execute(
            select(func.count(StudentProject.id)).where(
                StudentProject.user_id.in_(student_ids),
                StudentProject.status == "COMPLETED",
            )
        ).scalar_one()

        # Issued credentials
        credentials_count = db.execute(
            select(func.count(ProjectCredential.credential_id))
            .join(StudentProject, ProjectCredential.student_project_id == StudentProject.id)
            .where(
                StudentProject.user_id.in_(student_ids),
            )
        ).scalar_one()

        return CohortHealthSummaryResponse(
            college_id=college.id,
            college_name=college.name,
            total_students=total_students,
            active_students_7d=max(active_count, 1) if total_students > 0 else 0,
            average_cui=avg_cui,
            mastery_rate_pct=mastery_rate,
            completed_projects_count=completed_projects,
            credentials_issued_count=credentials_count,
        )

    @staticmethod
    def get_concept_bottlenecks(db: Session, college_id: int) -> ConceptBottlenecksResponse:
        student_users = db.execute(
            select(User.id).where(
                User.college_id == college_id,
                User.role == "student",
            )
        ).scalars().all()
        student_ids = list(student_users)
        total_students = len(student_ids)

        if total_students == 0:
            return ConceptBottlenecksResponse(college_id=college_id, total_bottlenecks=0, items=[])

        # Query all struggling records for these students
        struggling_rows = db.execute(
            select(
                ConceptUnderstandingRecord.concept_id,
                func.count(ConceptUnderstandingRecord.id).label("struggle_count"),
            )
            .where(
                ConceptUnderstandingRecord.user_id.in_(student_ids),
                or_(
                    ConceptUnderstandingRecord.mastery_status == "STRUGGLING",
                    and_(
                        ConceptUnderstandingRecord.cui.isnot(None),
                        ConceptUnderstandingRecord.cui < 0.60,
                    ),
                ),
            )
            .group_by(ConceptUnderstandingRecord.concept_id)
        ).all()

        bottlenecks: list[ConceptBottleneckItem] = []

        for concept_id, struggle_count in struggling_rows:
            pct = round((struggle_count / total_students) * 100.0, 1)
            # Threshold: >= 15% struggling
            if pct >= 15.0 or struggle_count >= 2:
                concept = db.execute(select(Concept).where(Concept.id == concept_id)).scalar_one_or_none()
                title = concept.title if concept else f"Concept {concept_id}"

                # Find domain name
                domain_name = "General Software Engineering"
                if concept:
                    day = db.execute(select(CurriculumDay).where(CurriculumDay.id == concept.day_id)).scalar_one_or_none()
                    if day:
                        week = db.execute(select(CurriculumWeek).where(CurriculumWeek.id == day.week_id)).scalar_one_or_none()
                        if week:
                            domain = db.execute(select(Domain).where(Domain.id == week.domain_id)).scalar_one_or_none()
                            if domain:
                                domain_name = domain.name

                # Top misconceptions for this concept
                miscs = db.execute(
                    select(
                        StudentMisconceptionLog.misconception_code,
                        func.count(StudentMisconceptionLog.id),
                    )
                    .where(
                        StudentMisconceptionLog.user_id.in_(student_ids),
                        StudentMisconceptionLog.concept_id == concept_id,
                    )
                    .group_by(StudentMisconceptionLog.misconception_code)
                    .order_by(desc(func.count(StudentMisconceptionLog.id)))
                    .limit(3)
                ).all()

                top_misc_codes = [m[0] for m in miscs]

                bottlenecks.append(
                    ConceptBottleneckItem(
                        concept_id=concept_id,
                        concept_title=title,
                        domain_name=domain_name,
                        struggling_students_count=struggle_count,
                        struggling_percentage=pct,
                        top_misconceptions=top_misc_codes,
                        recommended_pedagogical_action=(
                            f"Host faculty walkthrough on {title} focusing on common traps ({', '.join(top_misc_codes) if top_misc_codes else 'mental models'})."
                        ),
                    )
                )

        # Sort bottlenecks by struggle count desc
        bottlenecks.sort(key=lambda b: b.struggling_students_count, reverse=True)

        return ConceptBottlenecksResponse(
            college_id=college_id,
            total_bottlenecks=len(bottlenecks),
            items=bottlenecks,
        )

    @staticmethod
    def get_at_risk_students(db: Session, college_id: int) -> AtRiskStudentsResponse:
        students = db.execute(
            select(User).where(
                User.college_id == college_id,
                User.role == "student",
            )
        ).scalars().all()

        at_risk_list: list[AtRiskStudentItem] = []
        high_count = 0
        med_count = 0
        low_count = 0
        now = datetime.now(timezone.utc)

        for student in students:
            # Check understanding records
            records = db.execute(
                select(ConceptUnderstandingRecord).where(
                    ConceptUnderstandingRecord.user_id == student.id
                )
            ).scalars().all()

            cuis = [r.cui for r in records if r.cui is not None]
            avg_cui = round(sum(cuis) / len(cuis), 4) if cuis else None
            struggling_count = sum(1 for r in records if r.mastery_status == "STRUGGLING" or (r.cui is not None and r.cui < 0.60))

            # Unresolved misconceptions
            unresolved_miscs = db.execute(
                select(func.count(StudentMisconceptionLog.id)).where(
                    StudentMisconceptionLog.user_id == student.id,
                    StudentMisconceptionLog.was_resolved.is_(False),
                )
            ).scalar_one()

            # Days since last activity
            latest_attempt = db.execute(
                select(UnderstandingAttemptHistory.attempted_at)
                .where(UnderstandingAttemptHistory.user_id == student.id)
                .order_by(UnderstandingAttemptHistory.attempted_at.desc())
            ).scalars().first()

            if latest_attempt:
                latest_dt = latest_attempt
                if latest_dt.tzinfo is None:
                    latest_dt = latest_dt.replace(tzinfo=timezone.utc)
                days_inactive = max(0, int((now - latest_dt).total_seconds() / 86400))
            else:
                user_created = student.created_at
                if user_created.tzinfo is None:
                    user_created = user_created.replace(tzinfo=timezone.utc)
                days_inactive = max(0, int((now - user_created).total_seconds() / 86400))

            # Risk classification
            if struggling_count >= 2 or days_inactive >= 14 or (avg_cui is not None and avg_cui < 0.55):
                risk_level = "HIGH"
                high_count += 1
                factor = "Multiple struggling concepts or persistent inactivity"
                action = "Schedule faculty 1-on-1 and assign remedial foundational exercises."
            elif struggling_count == 1 or days_inactive >= 7 or unresolved_miscs >= 2:
                risk_level = "MEDIUM"
                med_count += 1
                factor = "Isolated concept struggle or unresolved misconception"
                action = "Recommend visualizer walkthroughs and peer review."
            else:
                risk_level = "LOW"
                low_count += 1
                factor = "Consistent steady pacing"
                action = "Continue regular curriculum schedule."

            at_risk_list.append(
                AtRiskStudentItem(
                    user_id=student.id,
                    full_name=student.full_name,
                    email=student.email,
                    risk_level=risk_level,
                    overall_cui=avg_cui,
                    struggling_concepts_count=struggling_count,
                    unresolved_misconceptions_count=unresolved_miscs,
                    days_inactive=days_inactive,
                    primary_risk_factor=factor,
                    recommended_intervention=action,
                )
            )

        # Sort: HIGH first, then MEDIUM, then LOW
        priority_map = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        at_risk_list.sort(key=lambda s: (priority_map[s.risk_level], -(s.struggling_concepts_count)))

        return AtRiskStudentsResponse(
            college_id=college_id,
            high_risk_count=high_count,
            medium_risk_count=med_count,
            low_risk_count=low_count,
            students=at_risk_list,
        )

    @staticmethod
    def get_placement_readiness(db: Session, college_id: int) -> PlacementReadinessResponse:
        students = db.execute(
            select(User).where(
                User.college_id == college_id,
                User.role == "student",
            )
        ).scalars().all()

        candidates: list[PlacementCandidateItem] = []
        ready_count = 0
        progressing_count = 0
        needs_support_count = 0

        for student in students:
            records = db.execute(
                select(ConceptUnderstandingRecord).where(
                    ConceptUnderstandingRecord.user_id == student.id
                )
            ).scalars().all()

            cuis = [r.cui for r in records if r.cui is not None]
            avg_cui = round(sum(cuis) / len(cuis), 4) if cuis else None
            mastered_count = sum(1 for r in records if r.mastery_status == "VERIFIED_MASTERED")

            # Completed projects
            projects_count = db.execute(
                select(func.count(StudentProject.id)).where(
                    StudentProject.user_id == student.id,
                    StudentProject.status == "COMPLETED",
                )
            ).scalar_one()

            # Issued credentials
            credentials_count = db.execute(
                select(func.count(ProjectCredential.credential_id))
                .join(StudentProject, ProjectCredential.student_project_id == StudentProject.id)
                .where(
                    StudentProject.user_id == student.id,
                )
            ).scalar_one()

            # Mathematical Placement Readiness Score (0 to 100)
            cui_weight = (avg_cui if avg_cui is not None else 0.5) * 40.0
            project_weight = min(1.0, projects_count / 2.0) * 35.0
            mastery_weight = min(1.0, mastered_count / 4.0) * 25.0
            score = round(cui_weight + project_weight + mastery_weight, 1)

            if score >= 75.0:
                ready_count += 1
            elif score >= 50.0:
                progressing_count += 1
            else:
                needs_support_count += 1

            candidates.append(
                PlacementCandidateItem(
                    user_id=student.id,
                    full_name=student.full_name,
                    email=student.email,
                    readiness_score=score,
                    overall_cui=avg_cui,
                    projects_completed=projects_count,
                    credentials_issued=credentials_count,
                    verified_mastered_concepts=mastered_count,
                )
            )

        candidates.sort(key=lambda c: c.readiness_score, reverse=True)
        avg_score = round(sum(c.readiness_score for c in candidates) / len(candidates), 1) if candidates else 0.0

        return PlacementReadinessResponse(
            college_id=college_id,
            average_readiness_score=avg_score,
            ready_count=ready_count,
            progressing_count=progressing_count,
            needs_support_count=needs_support_count,
            candidates=candidates,
        )
