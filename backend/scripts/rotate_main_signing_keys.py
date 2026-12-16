"""Main signing-key rotation tool (M-SEC-01 live half) — Batch E preparation.

SAFETY CONTRACT
- Default mode is DRY-RUN: parses the target .env, prints only key NAMES and
  planned actions, writes nothing, generates nothing printable.
- --apply (requires an explicitly approved rotation window): backs up the
  .env file next to it as .env.pre-rotation-<timestamp>, generates two fresh
  cryptographically-random secrets in-process, writes them directly into the
  .env (values are never printed, logged, or returned), and validates the new
  configuration in a subprocess before reporting success.
- If the OLD credential-signing key is present in the .env, it is preserved
  VERIFY-ONLY in CREDENTIAL_SIGNING_KEYS under its previous key id (or "k1")
  so historically issued credentials keep verifying. If it is absent (the
  current live situation, where the effective key came from the former code
  default), the script performs a hard cut and says so — preserving the old
  credential key then requires the operator to add it to the ring manually
  from the pre-rotation code at their own console (never paste it into
  tickets/chat/logs).
- This tool does NOT restart services and does NOT change ENVIRONMENT.
  Restart + re-login announcement are operator steps in the runbook
  (docs/SECURITY_REMEDIATION_BATCH_E_REPORT.md).
"""
import argparse
import json
import os
import secrets
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

NEW_KID = "k2026_cred_v3"
KEY_FIELDS = [
    "SECRET_KEY",
    "CREDENTIAL_SIGNING_KEY",
    "CREDENTIAL_SIGNING_KEY_ID",
    "CREDENTIAL_SIGNING_KEYS",
    "CREDENTIAL_SIGNING_LEGACY_KEY",
    "CHALLENGE_SIGNING_KEY",
    "ENVIRONMENT",
]


def parse_env(path: Path) -> dict:
    values = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, val = stripped.split("=", 1)
        values[key.strip()] = val.strip().strip('"').strip("'")
    return values


def set_env_value(lines, key, value):
    prefix = key + "="
    for i, line in enumerate(lines):
        if line.strip().startswith(prefix):
            lines[i] = f"{key}={value}"
            return lines
    lines.append(f"{key}={value}")
    return lines


def plan_and_maybe_rotate(env_path: Path, backend_dir: Path, apply: bool) -> int:
    values = parse_env(env_path)
    print(f"target: {env_path} (exists={env_path.exists()})")
    for field in KEY_FIELDS:
        print(f"  {field}: {'present' if values.get(field) else 'absent'}")
    old_kid = (values.get("CREDENTIAL_SIGNING_KEY_ID") or "").strip()
    hard_cut = not bool(values.get("CREDENTIAL_SIGNING_KEY"))
    print(f"  new credential key id: {NEW_KID}")
    print(f"  credential ring preservation: {'HARD CUT (old credential key not in .env)' if hard_cut else 'verify-only ring for previous kid'}")
    print(f"  JWT SECRET_KEY: {'rotate (all sessions invalidated)' }")
    if not apply:
        print("DRY-RUN: no changes written. Re-run with --apply inside the approved rotation window.")
        return 0

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = env_path.with_name(f".env.pre-rotation-{stamp}")
    shutil.copy2(env_path, backup)
    print(f"backup written: {backup.name}")

    new_secret = secrets.token_urlsafe(64)
    new_cred = secrets.token_urlsafe(64)
    while new_cred == new_secret:
        new_cred = secrets.token_urlsafe(64)

    lines = env_path.read_text(encoding="utf-8", errors="replace").splitlines()
    lines = set_env_value(lines, "SECRET_KEY", new_secret)
    lines = set_env_value(lines, "CREDENTIAL_SIGNING_KEY", new_cred)
    lines = set_env_value(lines, "CREDENTIAL_SIGNING_KEY_ID", NEW_KID)
    if not hard_cut:
        ring = {}
        raw_ring = (values.get("CREDENTIAL_SIGNING_KEYS") or "").strip()
        if raw_ring:
            try:
                parsed = json.loads(raw_ring)
                if isinstance(parsed, dict):
                    ring = {str(k): str(v) for k, v in parsed.items()}
            except json.JSONDecodeError:
                ring = {}
        ring[old_kid or "k1"] = values["CREDENTIAL_SIGNING_KEY"]
        lines = set_env_value(lines, "CREDENTIAL_SIGNING_KEYS", json.dumps(ring))
    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    del new_secret, new_cred

    # Validate in a clean subprocess (prints only OK/FAIL, never values).
    # app.config instantiates Settings() at import time, so the subprocess
    # imports under the test-environment exemption, then validates the TARGET
    # file explicitly under the development profile.
    probe = (
        "from app.config import Settings; "
        f"s=Settings(_env_file={str(env_path)!r}, ENVIRONMENT='development'); "
        "print('SETTINGS_OK' if s.SECRET_KEY and s.CREDENTIAL_SIGNING_KEY else 'SETTINGS_MISSING')"
    )
    child_env = {**os.environ, "ENVIRONMENT": "test"}
    proc = subprocess.run(
        [sys.executable, "-c", probe], cwd=str(backend_dir), env=child_env,
        capture_output=True, text=True, timeout=120,
    )
    if proc.returncode == 0 and "SETTINGS_OK" in proc.stdout:
        print("validation: SETTINGS_OK")
        print("rotation written. Next operator steps: restart backend, expect forced re-login, run smoke tests (see Batch E report).")
        return 0
    print("validation: FAILED — restore the .env backup immediately and restart with the previous configuration.")
    print(f"backup file: {backup}")
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description="Rotate Main JWT + credential signing keys (dry-run by default).")
    parser.add_argument("--env", default=None, help="Path to .env (default: backend/.env relative to this script)")
    parser.add_argument("--apply", action="store_true", help="Actually rotate (approved window only)")
    args = parser.parse_args()
    script_dir = Path(__file__).resolve().parent
    backend_dir = script_dir.parent
    env_path = Path(args.env) if args.env else backend_dir / ".env"
    return plan_and_maybe_rotate(env_path, backend_dir, apply=args.apply)


if __name__ == "__main__":
    raise SystemExit(main())
