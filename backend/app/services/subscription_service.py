"""OpportunityAI Phase 7: Access, Subscriptions & Learning Packages Engine.

Guarantees:
- Domain Entitlement Checks: verifies user subscription tier allows access to specified domain.
- Practical Project Sandbox Gating: restricts docker runner execution to paid or institutional seats.
- Institutional License Seat Allocation: enforces hard seat quotas with atomic increment under transaction.
- Entitlement Access Audit Logging: records every access authorization check.
"""

from datetime import datetime, timezone, timedelta
from typing import Any, Optional, Tuple
from sqlalchemy import select, func, and_, or_, update
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.college import College
from app.models.subscription import (
    SubscriptionTier,
    UserSubscription,
    CollegeLicensePackage,
    EntitlementAccessLog,
)
from app.schemas.subscription import (
    SubscriptionTierResponse,
    UserSubscriptionStatusResponse,
    CollegePackageCreate,
    CollegePackageResponse,
)

DEFAULT_TIERS = [
    {
        "code": "FREE",
        "name": "Community Starter",
        "description": "Foundational access to all 10 OpportunityAI career domains.",
        "price_inr": 0,
        "billing_cycle": "monthly",
        "accessible_domains": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "can_run_practical_projects": False,
        "can_issue_credentials": False,
        "monthly_runner_hours": 0,
    },
    {
        "code": "STUDENT_PRO",
        "name": "Student Pro",
        "description": "Full access to all 10 domains, containerized project execution runner, and verified credentials.",
        "price_inr": 499,
        "billing_cycle": "monthly",
        "accessible_domains": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "can_run_practical_projects": True,
        "can_issue_credentials": True,
        "monthly_runner_hours": 50,
    },
    {
        "code": "COLLEGE_INSTITUTIONAL",
        "name": "College Institutional License",
        "description": "Institutional cohort license granting all 10 domains, runner access, and academic intelligence.",
        "price_inr": 0,
        "billing_cycle": "yearly",
        "accessible_domains": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "can_run_practical_projects": True,
        "can_issue_credentials": True,
        "monthly_runner_hours": 100,
    },
    {
        "code": "ENTERPRISE_PARTNER",
        "name": "Hiring Partner Enterprise",
        "description": "Talent discovery search, verified candidate portfolio review, and assessment invitations.",
        "price_inr": 15000,
        "billing_cycle": "yearly",
        "accessible_domains": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "can_run_practical_projects": True,
        "can_issue_credentials": True,
        "monthly_runner_hours": 200,
    },
]


class SubscriptionService:
    @staticmethod
    def seed_default_tiers(db: Session) -> None:
        for t_data in DEFAULT_TIERS:
            existing = db.execute(
                select(SubscriptionTier).where(SubscriptionTier.code == t_data["code"])
            ).scalar_one_or_none()
            if not existing:
                tier = SubscriptionTier(**t_data)
                db.add(tier)
        db.commit()

    @staticmethod
    def get_user_subscription_status(db: Session, user_id: int) -> UserSubscriptionStatusResponse:
        SubscriptionService.seed_default_tiers(db)
        now = datetime.now(timezone.utc)

        user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
        if not user:
            raise ValueError(f"User with ID {user_id} does not exist.")

        # Super-admin privilege
        if user.role == "head_admin":
            return UserSubscriptionStatusResponse(
                user_id=user.id,
                tier_code="ENTERPRISE_PARTNER",
                tier_name="Platform Administrator",
                status="active",
                is_active=True,
                accessible_domains=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
                can_run_practical_projects=True,
                can_issue_credentials=True,
                monthly_runner_hours=999,
                expires_at=None,
                institutional_package_name="System Administration",
            )

        sub = db.execute(
            select(UserSubscription).where(UserSubscription.user_id == user_id)
        ).scalar_one_or_none()

        if not sub:
            # Check if user belongs to a college with an active package
            auto_institutional_pkg = None
            if user.college_id:
                auto_institutional_pkg = db.execute(
                    select(CollegeLicensePackage).where(
                        CollegeLicensePackage.college_id == user.college_id,
                        CollegeLicensePackage.status == "active",
                    )
                ).scalars().first()

            if auto_institutional_pkg and auto_institutional_pkg.used_student_seats < auto_institutional_pkg.max_student_seats:
                auto_institutional_pkg.used_student_seats += 1
                sub = UserSubscription(
                    user_id=user_id,
                    tier_code="COLLEGE_INSTITUTIONAL",
                    status="active",
                    started_at=now,
                    expires_at=auto_institutional_pkg.valid_until,
                    college_license_package_id=auto_institutional_pkg.id,
                )
            else:
                sub = UserSubscription(
                    user_id=user_id,
                    tier_code="FREE",
                    status="active",
                    started_at=now,
                    expires_at=None,
                )
            db.add(sub)
            db.commit()
            db.refresh(sub)

        # Check expiration
        is_active = sub.status == "active"
        if sub.expires_at:
            exp = sub.expires_at
            if exp.tzinfo is None:
                exp = exp.replace(tzinfo=timezone.utc)
            if exp < now:
                is_active = False
                sub.status = "expired"
                db.commit()

        tier_code = sub.tier_code if is_active else "FREE"
        tier = db.execute(
            select(SubscriptionTier).where(SubscriptionTier.code == tier_code)
        ).scalar_one_or_none()

        tier_name = tier.name if tier else tier_code
        domains = tier.accessible_domains if tier else [1, 2]
        can_run = tier.can_run_practical_projects if tier else False
        can_issue = tier.can_issue_credentials if tier else False
        hours = tier.monthly_runner_hours if tier else 0

        pkg_name = None
        if sub.license_package:
            pkg_name = sub.license_package.name

        return UserSubscriptionStatusResponse(
            user_id=user_id,
            tier_code=tier_code,
            tier_name=tier_name,
            status=sub.status,
            is_active=is_active,
            accessible_domains=domains,
            can_run_practical_projects=can_run,
            can_issue_credentials=can_issue,
            monthly_runner_hours=hours,
            expires_at=sub.expires_at,
            institutional_package_name=pkg_name,
        )

    @staticmethod
    def check_domain_entitlement(
        db: Session,
        user_id: int,
        domain_id: int,
    ) -> Tuple[bool, Optional[str]]:
        user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
        if not user:
            return False, "User not found."

        if user.role == "head_admin":
            return True, None

        status = SubscriptionService.get_user_subscription_status(db, user_id)
        allowed = domain_id in status.accessible_domains
        reason = None if allowed else f"Domain {domain_id} is not accessible on the {status.tier_name} plan. Upgrade to Student Pro."

        log_entry = EntitlementAccessLog(
            user_id=user_id,
            domain_id=domain_id,
            feature="domain_access",
            allowed=allowed,
            denial_reason=reason,
            accessed_at=datetime.now(timezone.utc),
        )
        db.add(log_entry)
        db.commit()

        return allowed, reason

    @staticmethod
    def check_feature_entitlement(
        db: Session,
        user_id: int,
        feature: str,  # "practical_project_run" or "credential_issuance"
    ) -> Tuple[bool, Optional[str]]:
        user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
        if not user:
            return False, "User not found."

        if user.role == "head_admin":
            return True, None

        status = SubscriptionService.get_user_subscription_status(db, user_id)

        allowed = False
        reason = None

        if feature == "practical_project_run":
            allowed = status.can_run_practical_projects
            if not allowed:
                reason = "Practical project execution sandbox requires Student Pro or an Institutional License."
        elif feature == "credential_issuance":
            allowed = status.can_issue_credentials
            if not allowed:
                reason = "Cryptographic credential issuance requires Student Pro or an Institutional License."
        else:
            allowed = True

        log_entry = EntitlementAccessLog(
            user_id=user_id,
            domain_id=None,
            feature=feature,
            allowed=allowed,
            denial_reason=reason,
            accessed_at=datetime.now(timezone.utc),
        )
        db.add(log_entry)
        db.commit()

        return allowed, reason

    @staticmethod
    def assign_subscription(
        db: Session,
        user_id: int,
        tier_code: str,
        duration_days: Optional[int] = None,
    ) -> UserSubscription:
        SubscriptionService.seed_default_tiers(db)
        now = datetime.now(timezone.utc)

        tier = db.execute(select(SubscriptionTier).where(SubscriptionTier.code == tier_code)).scalar_one_or_none()
        if not tier:
            raise ValueError(f"Subscription tier '{tier_code}' does not exist.")

        expires_at = now + timedelta(days=duration_days) if duration_days else None

        sub = db.execute(
            select(UserSubscription).where(UserSubscription.user_id == user_id)
        ).scalar_one_or_none()

        if sub:
            sub.tier_code = tier_code
            sub.status = "active"
            sub.started_at = now
            sub.expires_at = expires_at
        else:
            sub = UserSubscription(
                user_id=user_id,
                tier_code=tier_code,
                status="active",
                started_at=now,
                expires_at=expires_at,
            )
            db.add(sub)

        db.commit()
        db.refresh(sub)
        return sub

    @staticmethod
    def create_college_package(
        db: Session,
        payload: CollegePackageCreate,
    ) -> CollegePackageResponse:
        college = db.execute(select(College).where(College.id == payload.college_id)).scalar_one_or_none()
        if not college:
            raise ValueError(f"College with ID {payload.college_id} does not exist.")

        existing = db.execute(
            select(CollegeLicensePackage).where(CollegeLicensePackage.package_code == payload.package_code)
        ).scalar_one_or_none()
        if existing:
            raise ValueError(f"Package code '{payload.package_code}' already exists.")

        now = datetime.now(timezone.utc)
        valid_until = now + timedelta(days=payload.valid_duration_days)

        pkg = CollegeLicensePackage(
            college_id=payload.college_id,
            package_code=payload.package_code,
            name=payload.name,
            max_student_seats=payload.max_student_seats,
            used_student_seats=0,
            max_faculty_seats=payload.max_faculty_seats,
            status="active",
            valid_from=now,
            valid_until=valid_until,
        )
        db.add(pkg)
        db.commit()
        db.refresh(pkg)

        return CollegePackageResponse(
            id=pkg.id,
            college_id=pkg.college_id,
            package_code=pkg.package_code,
            name=pkg.name,
            max_student_seats=pkg.max_student_seats,
            used_student_seats=pkg.used_student_seats,
            available_student_seats=pkg.max_student_seats - pkg.used_student_seats,
            status=pkg.status,
            valid_from=pkg.valid_from,
            valid_until=pkg.valid_until,
        )

    @staticmethod
    def claim_college_seat(
        db: Session,
        user_id: int,
        package_code: str,
    ) -> UserSubscriptionStatusResponse:
        now = datetime.now(timezone.utc)

        pkg = db.execute(
            select(CollegeLicensePackage).where(
                CollegeLicensePackage.package_code == package_code
            )
        ).scalar_one_or_none()

        if not pkg:
            raise ValueError(f"College license package '{package_code}' not found.")

        if pkg.status != "active":
            raise ValueError("This institutional package is not active.")

        valid_until = pkg.valid_until
        if valid_until.tzinfo is None:
            valid_until = valid_until.replace(tzinfo=timezone.utc)
        if valid_until < now:
            raise ValueError("This institutional package has expired.")

        # SECURITY (M-SEC-02): a package code only entitles students of the package's
        # own college, and re-claiming a seat the user already holds is idempotent
        # (it must not burn another seat).
        user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
        if not user:
            raise ValueError("User not found.")
        if user.college_id != pkg.college_id:
            raise ValueError("This institutional package belongs to a different college.")

        existing_sub = db.execute(
            select(UserSubscription).where(UserSubscription.user_id == user_id)
        ).scalar_one_or_none()
        _exp = existing_sub.expires_at if existing_sub else None
        if (
            existing_sub
            and existing_sub.college_license_package_id == pkg.id
            and existing_sub.tier_code == "COLLEGE_INSTITUTIONAL"
            and existing_sub.status == "active"
            and (_exp is None or (_exp if _exp.tzinfo else _exp.replace(tzinfo=timezone.utc)) >= now)
        ):
            return SubscriptionService.get_user_subscription_status(db, user_id)

        # Atomic conditional seat increment: one UPDATE guarded by used < max.
        _upd = db.execute(
            update(CollegeLicensePackage)
            .where(
                CollegeLicensePackage.id == pkg.id,
                CollegeLicensePackage.used_student_seats < CollegeLicensePackage.max_student_seats,
            )
            .values(used_student_seats=CollegeLicensePackage.used_student_seats + 1)
        )
        if _upd.rowcount != 1:
            db.rollback()
            raise ValueError("All student seats in this institutional package have been exhausted.")

        sub = existing_sub

        if sub:
            sub.tier_code = "COLLEGE_INSTITUTIONAL"
            sub.status = "active"
            sub.started_at = now
            sub.expires_at = pkg.valid_until
            sub.college_license_package_id = pkg.id
        else:
            sub = UserSubscription(
                user_id=user_id,
                tier_code="COLLEGE_INSTITUTIONAL",
                status="active",
                started_at=now,
                expires_at=pkg.valid_until,
                college_license_package_id=pkg.id,
            )
            db.add(sub)

        db.commit()
        return SubscriptionService.get_user_subscription_status(db, user_id)
