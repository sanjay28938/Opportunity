"""OpportunityAI Phase 3E: Advanced Adaptive Learning Engine.

Provides:
1. Dynamic Mastery Paths & Remediation Planning.
2. Adaptive Pedagogy Tier Scaling (beginner <-> intermediate <-> advanced <-> master).
3. Prerequisite Gap Diagnosis across topological curriculum dependencies.
4. Spaced Retrieval Scheduling & Ebbinghaus Retention Decay Modeling.
"""

from datetime import datetime, timezone, timedelta
import math
from typing import Any, Literal, Optional, Tuple
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import Session

from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    DayTask,
)
from app.models.domain import Domain
from app.models.understanding import (
    ConceptUnderstandingRecord,
    UnderstandingAttemptHistory,
    StudentMisconceptionLog,
    SpacedReviewItem,
)
from app.schemas.adaptive import (
    TierAdjustmentResponse,
    PrerequisiteDiagnosisResponse,
    PrerequisiteGapItem,
    SpacedReviewItemResponse,
    RemediationQueueResponse,
    RemediationTaskItem,
    AdaptiveLearningPathResponse,
    AdaptiveConceptNode,
)

TIER_ORDER = ["beginner", "intermediate", "advanced", "master"]

INTERVAL_SCHEDULE_DAYS = {
    1: 1,
    2: 3,
    3: 7,
    4: 21,
    5: 60,
}


def calculate_retention_decay(
    days_elapsed: float,
    repetition_number: int,
    last_score: Optional[float] = None,
) -> float:
    """
    Computes estimated memory retention R(t) using an adapted Ebbinghaus exponential decay model:
        R(t) = exp(-t / S)
    where stability factor S scales with prior recall accuracy and repetition count:
        S = 2.0 * (0.8 + 0.6 * (last_score or 0.75)) * (repetition_number ** 1.15)
    Returns float clamped to [0.0, 1.0].
    """
    effective_score = max(0.0, min(1.0, float(last_score if last_score is not None else 0.75)))
    stability = 2.0 * (0.8 + 0.6 * effective_score) * (max(1, repetition_number) ** 1.15)
    t = max(0.0, float(days_elapsed))
    decay = math.exp(-t / stability)
    return round(max(0.0, min(1.0, decay)), 4)


class AdaptiveLearningService:
    @staticmethod
    def evaluate_and_adjust_tier(
        db: Session,
        user_id: int,
        concept_id: str,
        latest_score: float | None = None,
        detected_misconceptions: Optional[list[str]] = None,
    ) -> TierAdjustmentResponse:
        """
        Dynamically adjusts the active pedagogy tier for a student on a concept:
        - Struggling (score < 0.60 or active misconception) -> Demote tier to beginner/intermediate with scaffolding.
        - High performance (2 consecutive scores >= 0.85, no misconceptions) -> Promote tier toward master.
        - Otherwise -> Maintain current tier.

        SECURITY (M-SEC-03, Batch F): `latest_score` is accepted only for
        backward compatibility and is IGNORED. Scores are derived exclusively
        from server-recorded UnderstandingAttemptHistory rows. With no
        verified attempts on record the tier is maintained (fail-closed).
        Client-supplied `detected_misconceptions` can only trigger
        demotion/scaffolding (never promotion), matching the pre-existing
        behaviour; unresolved misconception logs in the DB also demote.
        """
        detected_misconceptions = detected_misconceptions or []
        
        # Get or create understanding record
        record = db.execute(
            select(ConceptUnderstandingRecord).where(
                ConceptUnderstandingRecord.user_id == user_id,
                ConceptUnderstandingRecord.concept_id == concept_id,
            )
        ).scalar_one_or_none()

        if not record:
            record = ConceptUnderstandingRecord(
                user_id=user_id,
                concept_id=concept_id,
                active_pedagogy_tier="intermediate",
                mastery_status="NOT_STARTED",
            )
            db.add(record)
            db.flush()

        current_tier = record.active_pedagogy_tier or "intermediate"
        if current_tier not in TIER_ORDER:
            current_tier = "intermediate"
        current_idx = TIER_ORDER.index(current_tier)

        # Check recent attempts
        recent_attempts = db.execute(
            select(UnderstandingAttemptHistory)
            .where(
                UnderstandingAttemptHistory.user_id == user_id,
                UnderstandingAttemptHistory.concept_id == concept_id,
            )
            .order_by(UnderstandingAttemptHistory.attempted_at.desc())
            .limit(3)
        ).scalars().all()

        # SECURITY (M-SEC-03): server-derived scores only. The client-supplied
        # latest_score parameter is deliberately not consulted.
        recent_scores = [a.score for a in recent_attempts if a.score is not None]
        server_latest_score = recent_scores[0] if recent_scores else None

        has_misconceptions = len(detected_misconceptions) > 0
        
        # Check active unresolved misconceptions in DB
        unresolved_count = db.execute(
            select(func.count(StudentMisconceptionLog.id)).where(
                StudentMisconceptionLog.user_id == user_id,
                StudentMisconceptionLog.concept_id == concept_id,
                StudentMisconceptionLog.was_resolved.is_(False),
            )
        ).scalar_one()

        if unresolved_count > 0:
            has_misconceptions = True

        direction: Literal["promoted", "demoted", "maintained"] = "maintained"
        new_tier = current_tier
        scaffolding_needed = False
        reason = "Performance consistent with current pedagogy tier."
        action = f"Continue with {current_tier} tier content and standard practice."

        # Case 1: Struggle -> Demote tier
        if (server_latest_score is not None and server_latest_score < 0.60) or has_misconceptions:
            if current_idx > 0:
                new_tier = TIER_ORDER[current_idx - 1]
                direction = "demoted"
            scaffolding_needed = True
            if has_misconceptions:
                reason = "Cognitive misconception detected; activating foundational scaffolding."
                action = "Review targeted mental model analogy and inspect visualizer before re-attempting."
            else:
                reason = f"Score ({server_latest_score:.2f}) fell below 0.60 threshold; stepping down tier for clearer guidance."
                action = "Engage with beginner step-by-step code trace and simplified examples."

        # Case 2: Consistent Excellence -> Promote tier (server evidence only)
        elif (
            server_latest_score is not None
            and len(recent_scores) >= 2
            and all(s >= 0.85 for s in recent_scores[:2])
            and not has_misconceptions
            and server_latest_score >= 0.85
        ):
            if current_idx < len(TIER_ORDER) - 1:
                new_tier = TIER_ORDER[current_idx + 1]
                direction = "promoted"
                reason = "Consistently demonstrated mastery (>= 0.85 across consecutive attempts); unlocking advanced tier."
                action = f"Explore {new_tier} internal mechanics, edge cases, and architectural tradeoffs."
            else:
                reason = "Student is already at the highest mastery tier (master)."
                action = "Challenge with real-world synthesis and cross-domain practical projects."

        if server_latest_score is None and not has_misconceptions:
            reason = "No verified attempt evidence recorded yet; pedagogy tier unchanged."
            action = f"Complete a graded attempt to establish the current tier; continuing with {current_tier} content meanwhile."

        # Update and persist record
        record.active_pedagogy_tier = new_tier
        db.commit()
        db.refresh(record)

        return TierAdjustmentResponse(
            concept_id=concept_id,
            user_id=user_id,
            previous_tier=current_tier,
            active_tier=new_tier,
            direction=direction,
            reason=reason,
            scaffolding_needed=scaffolding_needed,
            recommended_action=action,
        )

    @staticmethod
    def diagnose_prerequisite_gaps(
        db: Session,
        user_id: int,
        concept_id: str,
    ) -> PrerequisiteDiagnosisResponse:
        """
        Traverses preceding curriculum concepts to detect prerequisite deficits,
        unmet mastery thresholds, or active cognitive blocks.
        """
        # Find target concept
        target_concept = db.execute(
            select(Concept).where(Concept.id == concept_id)
        ).scalar_one_or_none()

        if not target_concept:
            # Fallback if concept is purely in pedagogy registry or dynamic
            return PrerequisiteDiagnosisResponse(
                target_concept_id=concept_id,
                target_concept_title="Concept " + concept_id,
                has_unresolved_gaps=False,
                critical_gap_count=0,
                gaps=[],
                readiness_status="ready",
                recommended_learning_order=[concept_id],
            )

        target_day = db.execute(
            select(CurriculumDay).where(CurriculumDay.id == target_concept.day_id)
        ).scalar_one()

        target_week = db.execute(
            select(CurriculumWeek).where(CurriculumWeek.id == target_day.week_id)
        ).scalar_one()

        domain_id = target_week.domain_id

        # Query all preceding concepts in the same domain in curriculum topological order
        preceding_concepts_stmt = (
            select(Concept, CurriculumDay.day_number, CurriculumWeek.week_number)
            .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
            .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
            .where(
                CurriculumWeek.domain_id == domain_id,
                Concept.status != "archived",
                or_(
                    CurriculumWeek.week_number < target_week.week_number,
                    and_(
                        CurriculumWeek.week_number == target_week.week_number,
                        CurriculumDay.day_number < target_day.day_number,
                    ),
                    and_(
                        CurriculumWeek.week_number == target_week.week_number,
                        CurriculumDay.day_number == target_day.day_number,
                        Concept.order_index < target_concept.order_index,
                    ),
                ),
            )
            .order_by(
                CurriculumWeek.week_number.asc(),
                CurriculumDay.day_number.asc(),
                Concept.order_index.asc(),
            )
        )
        preceding_rows = db.execute(preceding_concepts_stmt).all()

        gaps: list[PrerequisiteGapItem] = []
        critical_count = 0
        recommended_order: list[str] = []

        # Inspect up to the last 5 immediate prerequisites (or all in same/prev week)
        relevant_prereqs = preceding_rows[-5:] if len(preceding_rows) > 5 else preceding_rows

        for row in relevant_prereqs:
            prereq_concept = row[0]
            rec = db.execute(
                select(ConceptUnderstandingRecord).where(
                    ConceptUnderstandingRecord.user_id == user_id,
                    ConceptUnderstandingRecord.concept_id == prereq_concept.id,
                )
            ).scalar_one_or_none()

            status = rec.mastery_status if rec else "NOT_STARTED"
            cui = rec.cui if rec else None

            # Check for gaps
            if status in ("STRUGGLING", "NOT_STARTED") or cui is None or cui < 0.70:
                severity: Literal["critical", "moderate", "minor"] = (
                    "critical" if status == "STRUGGLING" or cui is None or cui < 0.60 else "moderate"
                )
                if severity == "critical":
                    critical_count += 1

                reason = (
                    f"Prerequisite '{prereq_concept.title}' has status {status} (CUI: {cui if cui is not None else 'None'})."
                )
                refresher = (
                    f"Complete foundational exercises for '{prereq_concept.title}' before advancing to '{target_concept.title}'."
                )

                gaps.append(
                    PrerequisiteGapItem(
                        prerequisite_concept_id=prereq_concept.id,
                        prerequisite_title=prereq_concept.title,
                        current_status=status,
                        current_cui=cui,
                        gap_severity=severity,
                        gap_reason=reason,
                        refresher_action=refresher,
                    )
                )
                recommended_order.append(prereq_concept.id)

        recommended_order.append(concept_id)

        readiness: Literal["ready", "caution", "blocked"] = "ready"
        if critical_count > 0:
            readiness = "blocked"
        elif len(gaps) > 0:
            readiness = "caution"

        return PrerequisiteDiagnosisResponse(
            target_concept_id=target_concept.id,
            target_concept_title=target_concept.title,
            has_unresolved_gaps=len(gaps) > 0,
            critical_gap_count=critical_count,
            gaps=gaps,
            readiness_status=readiness,
            recommended_learning_order=recommended_order,
        )

    @staticmethod
    def schedule_spaced_review(
        db: Session,
        user_id: int,
        concept_id: str,
        recall_score: float,
    ) -> SpacedReviewItemResponse:
        """
        Schedules or updates spaced retrieval item based on recall performance.
        - Score >= 0.75: advances interval (1 -> 3 -> 7 -> 21 -> 60 days).
        - Score < 0.75: resets interval to 1 day and sets status to DUE.
        """
        now = datetime.now(timezone.utc)
        
        # Find latest review item for this user and concept
        existing_item = db.execute(
            select(SpacedReviewItem)
            .where(
                SpacedReviewItem.user_id == user_id,
                SpacedReviewItem.concept_id == concept_id,
            )
            .order_by(SpacedReviewItem.repetition_number.desc())
        ).scalars().first()

        if existing_item and existing_item.status != "COMPLETED":
            item = existing_item
            if recall_score >= 0.75:
                item.repetition_number = item.repetition_number + 1
                item.interval_days = INTERVAL_SCHEDULE_DAYS.get(item.repetition_number, 60)
                item.due_date = now + timedelta(days=item.interval_days)
                item.status = "PENDING"
                item.last_score = recall_score
                item.completed_at = now
            else:
                item.repetition_number = 1
                item.interval_days = 1
                item.due_date = now + timedelta(days=1)
                item.status = "DUE"
                item.last_score = recall_score
        else:
            rep_num = 1
            if recall_score >= 0.75:
                interval = INTERVAL_SCHEDULE_DAYS[1]
                due_date = now + timedelta(days=interval)
                status = "PENDING"
            else:
                interval = 1
                due_date = now
                status = "DUE"

            item = SpacedReviewItem(
                user_id=user_id,
                concept_id=concept_id,
                repetition_number=rep_num,
                interval_days=interval,
                due_date=due_date,
                status=status,
                last_score=recall_score,
            )
            db.add(item)

        db.commit()
        db.refresh(item)

        # Calculate retention decay
        due_dt = item.due_date
        if due_dt.tzinfo is None:
            due_dt = due_dt.replace(tzinfo=timezone.utc)
        days_diff = (due_dt - now).total_seconds() / 86400.0
        retention = calculate_retention_decay(
            days_elapsed=max(0.0, days_diff),
            repetition_number=item.repetition_number,
            last_score=item.last_score,
        )

        return SpacedReviewItemResponse(
            id=item.id,
            user_id=item.user_id,
            concept_id=item.concept_id,
            due_date=item.due_date,
            interval_days=item.interval_days,
            repetition_number=item.repetition_number,
            status=item.status,
            last_score=item.last_score,
            estimated_retention=retention,
        )

    @staticmethod
    def get_remediation_queue(
        db: Session,
        user_id: int,
    ) -> RemediationQueueResponse:
        """
        Constructs a prioritized remediation queue from:
        1. Unresolved misconceptions in StudentMisconceptionLog.
        2. Concepts with STRUGGLING status or low transfer/debug scores.
        3. Due spaced retrieval reviews.
        """
        now = datetime.now(timezone.utc)
        tasks: list[RemediationTaskItem] = []
        urgent_count = 0

        # 1. Unresolved misconceptions
        misconceptions = db.execute(
            select(StudentMisconceptionLog, Concept)
            .outerjoin(Concept, StudentMisconceptionLog.concept_id == Concept.id)
            .where(
                StudentMisconceptionLog.user_id == user_id,
                StudentMisconceptionLog.was_resolved.is_(False),
            )
            .order_by(StudentMisconceptionLog.detected_at.desc())
        ).all()

        for misc, concept in misconceptions:
            title = concept.title if concept else f"Concept {misc.concept_id}"
            tasks.append(
                RemediationTaskItem(
                    task_id=f"misc_{misc.id}",
                    task_type="misconception_repair",
                    concept_id=misc.concept_id,
                    concept_title=title,
                    priority="urgent",
                    headline=f"Misconception Detected: {misc.misconception_code}",
                    action_instructions=f"Review targeted mental model and correct the trap in {title}.",
                    pedagogy_tier="beginner",
                )
            )
            urgent_count += 1

        # 2. Struggling understanding records
        struggling_records = db.execute(
            select(ConceptUnderstandingRecord, Concept)
            .outerjoin(Concept, ConceptUnderstandingRecord.concept_id == Concept.id)
            .where(
                ConceptUnderstandingRecord.user_id == user_id,
                or_(
                    ConceptUnderstandingRecord.mastery_status == "STRUGGLING",
                    and_(
                        ConceptUnderstandingRecord.cui.isnot(None),
                        ConceptUnderstandingRecord.cui < 0.60,
                    ),
                ),
            )
        ).all()

        for rec, concept in struggling_records:
            title = concept.title if concept else f"Concept {rec.concept_id}"
            weak_vectors = []
            if rec.transfer_score is not None and rec.transfer_score < 0.70:
                weak_vectors.append("transfer problem solving")
            if rec.debug_score is not None and rec.debug_score < 0.70:
                weak_vectors.append("fault localization & debugging")

            vector_text = ", ".join(weak_vectors) if weak_vectors else "core conceptual application"
            tasks.append(
                RemediationTaskItem(
                    task_id=f"struggle_{rec.id}",
                    task_type="weak_vector_drill",
                    concept_id=rec.concept_id,
                    concept_title=title,
                    priority="high",
                    headline=f"Reinforce Weak Vector: {title}",
                    action_instructions=f"Engage in targeted practice drills for {vector_text}.",
                    pedagogy_tier=rec.active_pedagogy_tier or "intermediate",
                )
            )

        # 3. Due spaced reviews
        due_reviews = db.execute(
            select(SpacedReviewItem, Concept)
            .outerjoin(Concept, SpacedReviewItem.concept_id == Concept.id)
            .where(
                SpacedReviewItem.user_id == user_id,
                or_(
                    SpacedReviewItem.status == "DUE",
                    and_(
                        SpacedReviewItem.status == "PENDING",
                        SpacedReviewItem.due_date <= now,
                    ),
                ),
            )
            .order_by(SpacedReviewItem.due_date.asc())
        ).all()

        for review, concept in due_reviews:
            title = concept.title if concept else f"Concept {review.concept_id}"
            tasks.append(
                RemediationTaskItem(
                    task_id=f"review_{review.id}",
                    task_type="spaced_retrieval",
                    concept_id=review.concept_id,
                    concept_title=title,
                    priority="medium",
                    headline=f"Spaced Review Due: {title}",
                    action_instructions=f"Complete flash recall and tracing challenge (Repetition #{review.repetition_number}).",
                    pedagogy_tier="intermediate",
                )
            )

        return RemediationQueueResponse(
            user_id=user_id,
            total_remediations=len(tasks),
            urgent_count=urgent_count,
            items=tasks,
        )

    @staticmethod
    def generate_adaptive_learning_path(
        db: Session,
        user_id: int,
        domain_id: int,
    ) -> AdaptiveLearningPathResponse:
        """
        Generates an end-to-end adaptive learning path for a domain,
        annotating each concept with live mastery status, CUI, tier, and unlock prerequisites.
        """
        domain = db.execute(select(Domain).where(Domain.id == domain_id)).scalar_one_or_none()
        domain_name = domain.name if domain else f"Domain {domain_id}"

        # Fetch all active concepts in domain
        concept_stmt = (
            select(
                Concept,
                CurriculumDay.day_number,
                CurriculumWeek.week_number,
            )
            .join(CurriculumDay, Concept.day_id == CurriculumDay.id)
            .join(CurriculumWeek, CurriculumDay.week_id == CurriculumWeek.id)
            .where(
                CurriculumWeek.domain_id == domain_id,
                Concept.status != "archived",
            )
            .order_by(
                CurriculumWeek.week_number.asc(),
                CurriculumDay.day_number.asc(),
                Concept.order_index.asc(),
            )
        )
        concept_rows = db.execute(concept_stmt).all()

        # Fetch all understanding records for user in this domain
        records = db.execute(
            select(ConceptUnderstandingRecord).where(
                ConceptUnderstandingRecord.user_id == user_id
            )
        ).scalars().all()
        rec_map = {r.concept_id: r for r in records}

        nodes: list[AdaptiveConceptNode] = []
        mastered_count = 0
        in_progress_count = 0
        struggling_count = 0
        ready_count = 0
        locked_count = 0
        next_recommended: Optional[str] = None

        prior_all_satisfied = True

        for concept, day_num, week_num in concept_rows:
            rec = rec_map.get(concept.id)
            cui = rec.cui if rec else None
            mastery = rec.mastery_status if rec else "NOT_STARTED"
            tier = rec.active_pedagogy_tier if rec else "intermediate"

            # Determine node status
            if mastery == "VERIFIED_MASTERED":
                status: Literal["mastered", "proficient", "in_progress", "struggling", "ready_to_learn", "locked"] = "mastered"
                mastered_count += 1
                prereqs_met = True
            elif mastery == "PROVISIONAL_COMPETENT":
                status = "proficient"
                in_progress_count += 1
                prereqs_met = True
            elif mastery == "STRUGGLING" or (cui is not None and cui < 0.60):
                status = "struggling"
                struggling_count += 1
                prereqs_met = prior_all_satisfied
                if next_recommended is None:
                    next_recommended = concept.id
                prior_all_satisfied = False
            elif cui is not None and cui >= 0.60:
                status = "in_progress"
                in_progress_count += 1
                prereqs_met = prior_all_satisfied
            elif prior_all_satisfied:
                status = "ready_to_learn"
                ready_count += 1
                prereqs_met = True
                if next_recommended is None:
                    next_recommended = concept.id
                prior_all_satisfied = False
            else:
                status = "locked"
                locked_count += 1
                prereqs_met = False

            nodes.append(
                AdaptiveConceptNode(
                    concept_id=concept.id,
                    title=concept.title,
                    order_index=concept.order_index,
                    day_number=day_num,
                    week_number=week_num,
                    status=status,
                    cui=cui,
                    mastery_status=mastery,
                    active_tier=tier,
                    prerequisites_met=prereqs_met,
                )
            )

        total = len(nodes)
        progress_pct = round((mastered_count / total * 100.0), 1) if total > 0 else 0.0

        return AdaptiveLearningPathResponse(
            user_id=user_id,
            domain_id=domain_id,
            domain_name=domain_name,
            total_concepts=total,
            mastered_count=mastered_count,
            in_progress_count=in_progress_count,
            struggling_count=struggling_count,
            ready_count=ready_count,
            locked_count=locked_count,
            progress_percentage=progress_pct,
            next_recommended_concept=next_recommended,
            nodes=nodes,
        )
