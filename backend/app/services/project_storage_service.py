import os
import re
import stat
import uuid
import json
import hashlib
import tarfile
from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models.project import StudentProject

class SecurityViolationException(Exception): pass
class WorkspaceConcurrencyConflictException(Exception): pass
class QuotaExceededException(Exception): pass

SAFE_PATH_PATTERN = re.compile(r"^[a-zA-Z0-9_\-\.]+(/[a-zA-Z0-9_\-\.]+)*$")
MAX_FILE_SIZE_BYTES = 1 * 1024 * 1024       # 1 MB
MAX_PROJECT_QUOTA_BYTES = 50 * 1024 * 1024  # 50 MB
MAX_FILE_COUNT = 500

def validate_safe_relative_path(relative_path: str) -> None:
    if not relative_path:
        raise SecurityViolationException("Path cannot be empty.")
    if "\0" in relative_path:
        raise SecurityViolationException("Path contains forbidden NUL byte.")
    if re.match(r"^[a-zA-Z]:", relative_path) or relative_path.startswith(("\\\\", "//")):
        raise SecurityViolationException(f"Windows drive or UNC path rejected: {relative_path}")
    if relative_path.startswith("/") or relative_path.endswith("/"):
        raise SecurityViolationException(f"Leading or trailing slash forbidden: {relative_path}")
    if "\\" in relative_path:
        raise SecurityViolationException(f"Backslash forbidden in relative path: {relative_path}")
    parts = relative_path.split("/")
    if any(p in (".", "..", "") for p in parts):
        raise SecurityViolationException(f"Directory traversal or empty segment rejected: {relative_path}")
    if any(ord(c) < 32 or ord(c) == 127 for c in relative_path):
        raise SecurityViolationException(f"Control characters forbidden in path: {relative_path}")
    if not SAFE_PATH_PATTERN.match(relative_path):
        raise SecurityViolationException(f"Path contains forbidden characters: {relative_path}")

def os_write_all(fd: int, data: bytes) -> None:
    written = 0
    total = len(data)
    while written < total:
        n = os.write(fd, data[written:])
        if n == 0:
            raise IOError("Write stalled: zero bytes written.")
        written += n

def get_workspace_dir(base_storage_path: Path, student_project_id: int) -> Path:
    ws_dir = base_storage_path / f"project_{student_project_id}"
    ws_dir.mkdir(parents=True, exist_ok=True)
    return ws_dir

def stage_immutable_blob_atomic_noreplace(base_storage_path: Path, student_project_id: int, content: bytes) -> str:
    content_hash = hashlib.sha256(content).hexdigest()
    ws_dir = get_workspace_dir(base_storage_path, student_project_id)
    blobs_dir = ws_dir / ".blobs"
    blobs_dir.mkdir(parents=True, exist_ok=True)
    blob_path = blobs_dir / content_hash

    # Atomic creation without replacement
    open_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_BINARY"):
        open_flags |= os.O_BINARY
    if hasattr(os, "O_NOFOLLOW"):
        open_flags |= os.O_NOFOLLOW

    try:
        fd = os.open(str(blob_path), open_flags, 0o660)
        try:
            os_write_all(fd, content)
            os.fsync(fd)
        finally:
            os.close(fd)
        return content_hash
    except FileExistsError:
        # Blob already exists: stream-verify SHA-256 before reuse
        read_flags = os.O_RDONLY
        if hasattr(os, "O_BINARY"):
            read_flags |= os.O_BINARY
        if hasattr(os, "O_NOFOLLOW"):
            read_flags |= os.O_NOFOLLOW

        fd = os.open(str(blob_path), read_flags)
        try:
            hasher = hashlib.sha256()
            while chunk := os.read(fd, 65536):
                hasher.update(chunk)
            if hasher.hexdigest() == content_hash:
                return content_hash
            raise SecurityViolationException(f"Corrupt existing content-addressed blob: {content_hash}")
        finally:
            os.close(fd)

def reconcile_active_workspace_from_authoritative_manifest(
    db: Session,
    base_storage_path: Path,
    student_project_id: int,
    committed_version: int,
    authoritative_manifest: dict
) -> None:
    # 1. Concurrency Guard: Check if a newer version has already committed
    current_db_version = db.execute(
        text("SELECT workspace_version FROM student_projects WHERE id = :id"),
        {"id": student_project_id}
    ).scalar()
    if current_db_version is not None and current_db_version > committed_version:
        # A newer commit succeeded in the meantime; abort publication to prevent out-of-order clobbering
        return

    ws_dir = get_workspace_dir(base_storage_path, student_project_id)
    blobs_dir = ws_dir / ".blobs"

    # Reconcile each file in the authoritative manifest
    for rel_path, entry in authoritative_manifest.items():
        validate_safe_relative_path(rel_path)
        content_hash = entry["hash"]
        blob_file = blobs_dir / content_hash
        if not blob_file.exists():
            raise SecurityViolationException(f"Missing referenced blob for path: {rel_path}")

        target_file = ws_dir / rel_path
        target_file.parent.mkdir(parents=True, exist_ok=True)

        # Check if target already has correct content
        if target_file.exists() and not target_file.is_symlink():
            try:
                with open(target_file, "rb") as f:
                    if hashlib.sha256(f.read()).hexdigest() == content_hash:
                        continue
            except Exception:
                pass

        # Read from blob and write to temp file then atomic replace
        with open(blob_file, "rb") as bf:
            content = bf.read()

        tmp_file = target_file.parent / f".tmp_pub_{uuid.uuid4().hex}"
        open_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_BINARY"):
            open_flags |= os.O_BINARY
        if hasattr(os, "O_NOFOLLOW"):
            open_flags |= os.O_NOFOLLOW

        fd = os.open(str(tmp_file), open_flags, 0o660)
        try:
            os_write_all(fd, content)
            os.fsync(fd)
        finally:
            os.close(fd)

        os.replace(str(tmp_file), str(target_file))

    # Remove any active workspace files not present in authoritative manifest
    manifest_paths = set(authoritative_manifest.keys())
    for root, dirs, files in os.walk(ws_dir):
        # Skip .blobs directory
        if ".blobs" in root:
            continue
        for file in files:
            if file.startswith(".tmp_"):
                try: os.unlink(os.path.join(root, file))
                except Exception: pass
                continue
            full_path = Path(root) / file
            rel = full_path.relative_to(ws_dir).as_posix()
            if rel not in manifest_paths:
                try: os.unlink(str(full_path))
                except Exception: pass

def execute_autosave_protocol(
    db: Session,
    base_storage_path: Path,
    current_user_id: int,
    student_project_id: int,
    expected_workspace_version: int,
    relative_path: str,
    content: bytes
) -> tuple[int, str]:
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise QuotaExceededException(f"File size {len(content)} exceeds 1 MB limit.")
    validate_safe_relative_path(relative_path)

    # 1. Pre-staging authorization validation
    pre_check = db.execute(
        text("SELECT user_id, status, workspace_version, workspace_manifest FROM student_projects WHERE id = :id"),
        {"id": student_project_id}
    ).fetchone()
    if not pre_check:
        raise SecurityViolationException("Project not found.")
    if pre_check.user_id != current_user_id:
        raise SecurityViolationException("Unauthorized project access.")
    if pre_check.status != "in_progress":
        raise SecurityViolationException("Project is not in progress.")
    if pre_check.workspace_version != expected_workspace_version:
        raise WorkspaceConcurrencyConflictException(
            f"Stale workspace version {expected_workspace_version}. Current is {pre_check.workspace_version}."
        )

    # 2. Stage Immutable Blob Atomic No-Replace (active workspace untouched)
    content_hash = stage_immutable_blob_atomic_noreplace(base_storage_path, student_project_id, content)

    # 3. Database CAS & Quota under BEGIN IMMEDIATE
    db.connection().execute(text("BEGIN IMMEDIATE"))
    locked_row = db.execute(
        text("SELECT workspace_version, workspace_manifest FROM student_projects WHERE id = :id AND user_id = :uid AND status = 'in_progress'"),
        {"id": student_project_id, "uid": current_user_id}
    ).fetchone()
    if not locked_row or locked_row.workspace_version != expected_workspace_version:
        db.rollback()
        raise WorkspaceConcurrencyConflictException("Stale workspace version under lock. Reload latest state.")

    manifest = json.loads(locked_row.workspace_manifest or "{}") if isinstance(locked_row.workspace_manifest, str) else dict(locked_row.workspace_manifest or {})
    for p, entry in manifest.items():
        validate_safe_relative_path(p)
        if not isinstance(entry, dict) or not re.match(r"^[a-f0-9]{64}$", entry.get("hash", "")) or not isinstance(entry.get("size"), int):
            db.rollback()
            raise SecurityViolationException(f"Corrupt manifest schema entry: {p}")

    manifest[relative_path] = {"hash": content_hash, "size": len(content)}
    if len(manifest) > MAX_FILE_COUNT:
        db.rollback()
        raise QuotaExceededException("Project exceeds maximum file count limit (500 files).")
    if sum(entry["size"] for entry in manifest.values()) > MAX_PROJECT_QUOTA_BYTES:
        db.rollback()
        raise QuotaExceededException("Project exceeds maximum aggregate storage quota (50 MB).")

    new_version = expected_workspace_version + 1
    manifest_json = json.dumps(manifest, sort_keys=True, separators=(",", ":"))
    res = db.execute(
        text("UPDATE student_projects SET workspace_version = :new_ver, workspace_manifest = :manifest, updated_at = CURRENT_TIMESTAMP WHERE id = :id AND workspace_version = :exp_ver"),
        {"new_ver": new_version, "manifest": manifest_json, "id": student_project_id, "exp_ver": expected_workspace_version}
    )
    if res.rowcount == 0:
        db.rollback()
        raise WorkspaceConcurrencyConflictException("Concurrent update conflict during CAS commit.")
    db.commit()

    # 4. Post-Commit Workspace Publication Reconciler
    reconcile_active_workspace_from_authoritative_manifest(db, base_storage_path, student_project_id, new_version, manifest)

    return new_version, content_hash

def safe_extract_snapshot_tarball(
    db: Session,
    base_storage_path: Path,
    student_project_id: int,
    tar_path: Path,
    expected_workspace_version: int
) -> tuple[int, dict]:
    MAX_TOTAL_EXTRACTED_BYTES = 50 * 1024 * 1024  # 50 MB
    MAX_INDIVIDUAL_FILE_BYTES = 5 * 1024 * 1024   # 5 MB
    MAX_ENTRY_COUNT = 500

    candidate_manifest = {}
    seen_paths = set()
    total_extracted_bytes = 0
    total_entry_count = 0

    ws_dir = get_workspace_dir(base_storage_path, student_project_id)
    blobs_dir = ws_dir / ".blobs"
    blobs_dir.mkdir(parents=True, exist_ok=True)

    with tarfile.open(tar_path, "r:*") as tar:
        for member in tar:
            total_entry_count += 1
            if total_entry_count > MAX_ENTRY_COUNT:
                raise SecurityViolationException("Archive entry count exceeds limit (500).")

            raw_name = member.name
            validate_safe_relative_path(raw_name.replace("\\", "/"))

            norm_path = raw_name.replace("\\", "/")
            if norm_path in seen_paths:
                raise SecurityViolationException(f"Duplicate path collision in archive: {norm_path}")
            seen_paths.add(norm_path)

            # Reject symlinks, hardlinks, devices, and FIFOs
            if member.issym() or member.islnk() or member.ischr() or member.isblk() or member.isfifo():
                raise SecurityViolationException(f"Forbidden entry type in archive member: {raw_name}")

            if member.isdir():
                continue

            if member.size > MAX_INDIVIDUAL_FILE_BYTES:
                raise SecurityViolationException(f"Member {norm_path} exceeds 5 MB individual limit.")
            total_extracted_bytes += member.size
            if total_extracted_bytes > MAX_TOTAL_EXTRACTED_BYTES:
                raise SecurityViolationException("Archive exceeds total extracted size limit (50 MB).")

            f_in = tar.extractfile(member)
            if not f_in:
                continue

            hasher = hashlib.sha256()
            chunks = []
            bytes_read = 0
            while chunk := f_in.read(65536):
                bytes_read += len(chunk)
                if bytes_read > member.size:
                    raise SecurityViolationException("Decompression bomb: extracted bytes exceed declared size.")
                hasher.update(chunk)
                chunks.append(chunk)

            content_hash = hasher.hexdigest()
            content = b"".join(chunks)

            # Stage blob atomically without replacement
            blob_path = blobs_dir / content_hash
            open_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
            if hasattr(os, "O_BINARY"):
                open_flags |= os.O_BINARY
            if hasattr(os, "O_NOFOLLOW"):
                open_flags |= os.O_NOFOLLOW

            try:
                fd = os.open(str(blob_path), open_flags, 0o660)
                try:
                    os_write_all(fd, content)
                    os.fsync(fd)
                finally:
                    os.close(fd)
            except FileExistsError:
                pass  # Blob already staged

            candidate_manifest[norm_path] = {"hash": content_hash, "size": member.size}

    # Database Commit under BEGIN IMMEDIATE
    db.connection().execute(text("BEGIN IMMEDIATE"))
    locked_row = db.execute(
        text("SELECT workspace_version FROM student_projects WHERE id = :id"),
        {"id": student_project_id}
    ).fetchone()
    if not locked_row or locked_row.workspace_version != expected_workspace_version:
        db.rollback()
        raise WorkspaceConcurrencyConflictException("Stale workspace version during archive extraction commit.")

    new_version = expected_workspace_version + 1
    manifest_json = json.dumps(candidate_manifest, sort_keys=True, separators=(",", ":"))
    db.execute(
        text("UPDATE student_projects SET workspace_version = :new_ver, workspace_manifest = :manifest, updated_at = CURRENT_TIMESTAMP WHERE id = :id"),
        {"new_ver": new_version, "manifest": manifest_json, "id": student_project_id}
    )
    db.commit()

    # Post-Commit Publication
    reconcile_active_workspace_from_authoritative_manifest(db, base_storage_path, student_project_id, new_version, candidate_manifest)

    return new_version, candidate_manifest
