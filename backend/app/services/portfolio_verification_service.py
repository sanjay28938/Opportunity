import json
import hmac
import hashlib
import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import text
import rfc8785

from app.models.project import StudentProject, ProjectCredential, ProjectCredentialEvent

class CredentialVerificationException(Exception): pass

def reject_constants(c):
    raise ValueError(f"Forbidden JSON constant in RFC 8785 input: {c}")

def reject_duplicate_keys(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        seen = set()
        duplicates = [k for k in keys if k in seen or seen.add(k)]
        raise ValueError(f"Duplicate key detected in JSON input: {duplicates}")
    return dict(pairs)

def parse_and_canonicalize_rfc8785(raw_json_bytes: bytes) -> bytes:
    if not isinstance(raw_json_bytes, bytes):
        raw_json_bytes = raw_json_bytes.encode("utf-8")
    raw_str = raw_json_bytes.decode("utf-8")
    payload_dict = json.loads(
        raw_str,
        object_pairs_hook=reject_duplicate_keys,
        parse_constant=reject_constants
    )
    if not isinstance(payload_dict, dict):
        raise ValueError("Top-level payload must be a JSON object.")
    return rfc8785.dumps(payload_dict)

def generate_credential_signature(canonical_payload_bytes: bytes, secret_key: bytes) -> str:
    if isinstance(secret_key, str):
        secret_key = secret_key.encode("utf-8")
    return hmac.new(secret_key, canonical_payload_bytes, hashlib.sha256).hexdigest()

def verify_credential_signature(canonical_payload_bytes: bytes, secret_key: bytes, expected_signature: str) -> bool:
    actual = generate_credential_signature(canonical_payload_bytes, secret_key)
    return hmac.compare_digest(actual, expected_signature)

def issue_project_credential(
    db: Session,
    student_project_id: int,
    secret_key: bytes,
    key_id: str = "k2026_cred_v2",
    expires_in_days: int = 365,
    verification_tier: str = "automated_hidden_and_rubric"
) -> ProjectCredential:
    project = db.query(StudentProject).filter(StudentProject.id == student_project_id).first()
    if not project:
        raise CredentialVerificationException("Student project not found.")

    credential_id = f"urn:uuid:{uuid.uuid4()}"
    now_utc = datetime.now(timezone.utc)
    expires_at = now_utc + timedelta(days=expires_in_days)

    evidence_digest = hashlib.sha256(json.dumps(project.rubric_scores or {}, sort_keys=True).encode("utf-8")).hexdigest()
    test_results_digest = hashlib.sha256(json.dumps(project.workspace_manifest or {}, sort_keys=True).encode("utf-8")).hexdigest()
    rubric_evidence_digest = hashlib.sha256(json.dumps(project.rubric_scores or {}, sort_keys=True).encode("utf-8")).hexdigest()
    defense_digest = hashlib.sha256(json.dumps(project.defense_submission or {}, sort_keys=True).encode("utf-8")).hexdigest() if project.defense_submission else None

    user_public_id = f"usr_{hashlib.sha256(str(project.user_id).encode('utf-8')).hexdigest()[:16]}"

    payload_dict = {
        "credential_id": credential_id,
        "student_project_id": project.id,
        "template_slug": project.template.slug if project.template else "unknown",
        "project_template_version": project.template.version if project.template else 1,
        "test_suite_version": project.template.test_suite_version if project.template else "v1.0.0",
        "user_public_id": user_public_id,
        "evidence_digest": evidence_digest,
        "test_results_digest": test_results_digest,
        "rubric_evidence_digest": rubric_evidence_digest,
        "defense_evidence_digest": defense_digest,
        "verification_tier": verification_tier,
        "issued_at": now_utc.isoformat(),
        "expires_at": expires_at.isoformat(),
    }

    raw_json_bytes = json.dumps(payload_dict).encode("utf-8")
    canonical_bytes = parse_and_canonicalize_rfc8785(raw_json_bytes)
    signature = generate_credential_signature(canonical_bytes, secret_key)

    db.connection().execute(text("BEGIN IMMEDIATE"))
    credential = ProjectCredential(
        credential_id=credential_id,
        student_project_id=project.id,
        key_id=key_id,
        project_template_version=payload_dict["project_template_version"],
        test_suite_version=payload_dict["test_suite_version"],
        user_public_id=user_public_id,
        evidence_digest=evidence_digest,
        test_results_digest=test_results_digest,
        rubric_evidence_digest=rubric_evidence_digest,
        defense_evidence_digest=defense_digest,
        verification_tier=verification_tier,
        canonical_payload=canonical_bytes.decode("utf-8"),
        hmac_signature=signature,
        issued_at=now_utc,
        expires_at=expires_at,
    )
    db.add(credential)

    initial_event = ProjectCredentialEvent(
        credential_id=credential_id,
        sequence_number=1,
        event_type="ISSUED",
        idempotency_key=f"issue_{credential_id}",
        actor_id=project.user_id,
        reason="Initial project credential issuance after verification criteria passed.",
    )
    db.add(initial_event)
    db.commit()

    return credential

def append_credential_event(
    db: Session,
    credential_id: str,
    event_type: str,
    idempotency_key: str,
    actor_id: int | None = None,
    reason: str | None = None
) -> ProjectCredentialEvent:
    db.connection().execute(text("BEGIN IMMEDIATE"))

    # Check idempotency
    existing = db.query(ProjectCredentialEvent).filter(
        ProjectCredentialEvent.idempotency_key == idempotency_key
    ).first()
    if existing:
        db.rollback()
        return existing

    # Allocate sequence number
    next_seq = db.execute(
        text("SELECT COALESCE(MAX(sequence_number), 0) + 1 FROM project_credential_events WHERE credential_id = :cid"),
        {"cid": credential_id}
    ).scalar()

    event = ProjectCredentialEvent(
        credential_id=credential_id,
        sequence_number=next_seq,
        event_type=event_type,
        idempotency_key=idempotency_key,
        actor_id=actor_id,
        reason=reason,
    )
    db.add(event)
    db.commit()
    return event

def _is_valid_hex_sha256_signature(signature: str | None) -> bool:
    """Return True only if signature is a 64-character hexadecimal HMAC-SHA256 digest."""
    if not signature or len(signature) != 64:
        return False
    return all(ch in "0123456789abcdefABCDEF" for ch in signature)


def verify_project_credential(
    db: Session,
    credential_id: str,
    secret_key: bytes,
    legacy_secret_key: bytes | None = None,
    *,
    verification_keys: dict[str, bytes] | None = None,
    active_key_id: str | None = None,
) -> dict:
    credential = db.query(ProjectCredential).filter(ProjectCredential.credential_id == credential_id).first()
    if not credential:
        return {
            "credential_id": credential_id,
            "exists": False,
            "historical_authenticity": False,
            "is_valid": False,
            "status": "CREDENTIAL_NOT_FOUND",
            "reason": "CREDENTIAL_NOT_FOUND",
        }

    # Fail closed on missing key_id, empty payload, or synthetic/malformed signatures
    cred_key_id = (credential.key_id or "").strip()
    is_authentic = False
    if cred_key_id and _is_valid_hex_sha256_signature(credential.hmac_signature):
        canonical_bytes = (credential.canonical_payload or "").encode("utf-8")
        if verification_keys is not None:
            # Strict key_id lookup: never substitute keys across IDs
            candidate_key: bytes | None = None
            if active_key_id and cred_key_id == active_key_id:
                candidate_key = secret_key
            elif cred_key_id in verification_keys:
                candidate_key = verification_keys[cred_key_id]
            elif legacy_secret_key and cred_key_id in ("k2026_primary", "k1"):
                candidate_key = legacy_secret_key
            if candidate_key:
                is_authentic = verify_credential_signature(
                    canonical_bytes, candidate_key, credential.hmac_signature
                )
        else:
            if active_key_id is None or cred_key_id == active_key_id:
                is_authentic = verify_credential_signature(
                    canonical_bytes, secret_key, credential.hmac_signature
                )
            if (
                not is_authentic
                and legacy_secret_key
                and cred_key_id in ("k2026_primary", "k1")
            ):
                is_authentic = verify_credential_signature(
                    canonical_bytes, legacy_secret_key, credential.hmac_signature
                )

    if not is_authentic:
        return {
            "credential_id": credential_id,
            "exists": True,
            "historical_authenticity": False,
            "is_valid": False,
            "status": "HMAC_SIGNATURE_MISMATCH",
            "reason": "HMAC_SIGNATURE_MISMATCH",
        }

    # Query latest event
    latest_event = db.query(ProjectCredentialEvent).filter(
        ProjectCredentialEvent.credential_id == credential_id
    ).order_by(ProjectCredentialEvent.sequence_number.desc()).first()

    now_utc = datetime.now(timezone.utc)
    # Check expiry
    expires_at = credential.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    is_expired = now_utc >= expires_at

    latest_event_type = latest_event.event_type if latest_event else "UNKNOWN"
    is_valid = is_authentic and (not is_expired) and (latest_event_type == "ISSUED")

    reason = "ACTIVE"
    if is_expired:
        reason = "EXPIRED"
    elif latest_event_type != "ISSUED":
        reason = latest_event_type

    return {
        "credential_id": credential_id,
        "exists": True,
        "historical_authenticity": True,
        "is_valid": is_valid,
        "status": reason,
        "key_id": credential.key_id,
        "verification_tier": credential.verification_tier,
        "issued_at": credential.issued_at.isoformat() if credential.issued_at else None,
        "expires_at": credential.expires_at.isoformat() if credential.expires_at else None,
        "latest_event_type": latest_event_type,
        "latest_event_reason": latest_event.reason if latest_event else None,
    }
