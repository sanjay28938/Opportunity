"""Batch E (D1) regression tests: Main signing-key rotation tool & key-ring behavior."""

import json
import subprocess
import sys
from pathlib import Path

import jwt
import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
ROTATE_SCRIPT = BACKEND_DIR / "scripts" / "rotate_main_signing_keys.py"


def test_rotate_script_dry_run_never_writes_or_prints_secrets(tmp_path):
    env_file = tmp_path / ".env"
    old_secret = "old_secret_value_should_never_leak_9876543210ABCDEF"
    old_cred = "old_cred_value_should_never_leak_0123456789ABCDEF"
    env_file.write_text(
        f"ENVIRONMENT=development\nSECRET_KEY={old_secret}\nCREDENTIAL_SIGNING_KEY={old_cred}\n",
        encoding="utf-8",
    )

    proc = subprocess.run(
        [sys.executable, str(ROTATE_SCRIPT), "--env", str(env_file)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0
    assert "DRY-RUN" in proc.stdout
    assert old_secret not in proc.stdout
    assert old_cred not in proc.stdout
    # File unchanged
    assert old_secret in env_file.read_text(encoding="utf-8")
    assert list(tmp_path.glob(".env.pre-rotation-*")) == []


def test_rotate_script_apply_rotates_keys_preserves_verify_ring_and_never_echoes_secrets(tmp_path):
    env_file = tmp_path / ".env"
    old_secret = "old_secret_alpha_should_never_appear_in_logs_12345678"
    old_cred = "old_cred_beta_should_never_appear_in_logs_87654321"
    env_file.write_text(
        "ENVIRONMENT=development\n"
        f"SECRET_KEY={old_secret}\n"
        f"CREDENTIAL_SIGNING_KEY={old_cred}\n"
        "CREDENTIAL_SIGNING_KEY_ID=k2026_cred_v2\n",
        encoding="utf-8",
    )

    proc = subprocess.run(
        [sys.executable, str(ROTATE_SCRIPT), "--env", str(env_file), "--apply"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, f"STDOUT: {proc.stdout}\nSTDERR: {proc.stderr}"
    assert "validation: SETTINGS_OK" in proc.stdout
    assert old_secret not in proc.stdout
    assert old_cred not in proc.stdout

    # Backup exists and matches original content
    backups = list(tmp_path.glob(".env.pre-rotation-*"))
    assert len(backups) == 1
    assert old_secret in backups[0].read_text(encoding="utf-8")

    # Parse rotated env without printing
    parsed = {}
    for line in env_file.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            parsed[k.strip()] = v.strip()

    assert parsed["SECRET_KEY"] != old_secret
    assert len(parsed["SECRET_KEY"]) >= 64
    assert parsed["CREDENTIAL_SIGNING_KEY"] != old_cred
    assert len(parsed["CREDENTIAL_SIGNING_KEY"]) >= 64
    assert parsed["SECRET_KEY"] != parsed["CREDENTIAL_SIGNING_KEY"]
    assert parsed["SECRET_KEY"] not in proc.stdout
    assert parsed["CREDENTIAL_SIGNING_KEY"] not in proc.stdout
    assert parsed["CREDENTIAL_SIGNING_KEY_ID"] == "k2026_cred_v3"

    ring = json.loads(parsed["CREDENTIAL_SIGNING_KEYS"])
    assert ring.get("k2026_cred_v2") == old_cred

    # Old JWT secret cannot validate tokens signed under new secret, and vice versa
    new_token = jwt.encode({"sub": "1", "jti": "j1", "tv": 1}, parsed["SECRET_KEY"], algorithm="HS256")
    with pytest.raises(jwt.InvalidSignatureError):
        jwt.decode(new_token, old_secret, algorithms=["HS256"])

    forged_old_token = jwt.encode({"sub": "1", "jti": "j2", "tv": 1}, old_secret, algorithm="HS256")
    with pytest.raises(jwt.InvalidSignatureError):
        jwt.decode(forged_old_token, parsed["SECRET_KEY"], algorithms=["HS256"])
