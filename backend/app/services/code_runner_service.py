"""OpportunityAI Multi-Language Sandboxed Code Runner Service.

Executes student code submissions in a secured, resource-constrained sandbox
supporting Python, JavaScript (Node.js), and SQL (SQLite) with:
1. Docker-based container isolation where available (--network none, --memory 64m, --cpus 0.5).
2. Hardened host runner fallback with scrubbed environment variables (secrets/keys purged).
3. Pre-execution static and AST security analysis.
4. SQLite in-memory isolation with authorizer blocking external database attachments.
5. Hard execution timeouts, output stream capping (50KB), and safe ephemeral cleanup.
"""

import ast
import logging
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

logger = logging.getLogger("opportunity.code_runner")

# ============================================================================
# CONSTANTS & SECURITY POLICIES
# ============================================================================

DEFAULT_TIMEOUT_SECONDS = 3.0
MAX_OUTPUT_LENGTH = 50_000

# Python modules that compromise server infrastructure, host operating system, or network
FORBIDDEN_MODULES: set[str] = {
    "os",
    "sys",
    "subprocess",
    "socket",
    "pty",
    "ctypes",
    "multiprocessing",
    "threading",
    "_thread",
    "paramiko",
    "telnetlib",
    "http",
    "urllib",
    "requests",
    "httpx",
    "aiohttp",
    "shutil",
    "posix",
    "nt",
    "importlib",
    "builtins",
    "signal",
    "resource",
    "runpy",
    "code",
    "codeop",
    "pkgutil",
    "zipimport",
    "modulefinder",
    "compileall",
    "py_compile",
    "pdb",
    "bdb",
    "webbrowser",
    "inspect",
    "gc",
    "mmap",
    "fcntl",
    "termios",
    "tty",
    "winreg",
    "msvcrt",
    "_winapi",
    "_posixsubprocess",
    "pickle",
    "_pickle",
    "cPickle",
    "marshal",
    "shelve",
    "linecache",
    "traceback",
    "faulthandler",
    "ftplib",
    "smtplib",
    "poplib",
    "imaplib",
    "nntplib",
    "socketserver",
    "ssl",
    "xmlrpc",
    "pathlib",
    "glob",
    "tempfile",
    "fileinput",
    "asyncio",
}

# Python runtime calls allowing arbitrary code execution
FORBIDDEN_CALLS: set[str] = {
    "eval",
    "exec",
    "compile",
    "__import__",
    "execfile",
    "breakpoint",
}

FORBIDDEN_PYTHON_NAMES: set[str] = FORBIDDEN_CALLS | {
    "__builtins__",
    "__loader__",
    "__spec__",
}

FORBIDDEN_PYTHON_ATTRS: set[str] = FORBIDDEN_PYTHON_NAMES | {
    "__globals__",
    "__subclasses__",
    "__bases__",
    "__base__",
    "__mro__",
    "__code__",
    "__closure__",
    "__getattribute__",
    "__dict__",
}

# JavaScript / Node.js core modules compromising host infrastructure or network
FORBIDDEN_JS_MODULES: set[str] = {
    "child_process",
    "cluster",
    "dgram",
    "dns",
    "fs",
    "http",
    "http2",
    "https",
    "net",
    "tls",
    "v8",
    "vm",
    "worker_threads",
    "os",
    "module",
    "inspector",
    "repl",
    "readline",
    "tty",
    "async_hooks",
    "perf_hooks",
    "diagnostics_channel",
    "wasi",
    "process",
    "test",
    "trace_events",
    "domain",
}

FORBIDDEN_JS_IDENTIFIERS: set[str] = {
    "eval",
    "Function",
    "AsyncFunction",
    "GeneratorFunction",
    "createRequire",
    "getBuiltinModule",
    "globalThis",
    "global",
    "Reflect",
    "WebAssembly",
}

FORBIDDEN_JS_PROPERTIES: set[str] = {
    "constructor",
    "eval",
    "Function",
    "AsyncFunction",
    "GeneratorFunction",
    "require",
    "mainModule",
    "binding",
    "_linkedBinding",
    "dlopen",
    "getBuiltinModule",
    "exit",
    "kill",
    "abort",
    "reallyExit",
    "chdir",
    "setuid",
    "setgid",
    "initgroups",
    "setgroups",
    "seteuid",
    "setegid",
}

_SAFE_PYTHON_ENCODINGS = frozenset({"utf-8", "utf8", "utf-8-sig", "ascii"})
_PYTHON_CODING_COOKIE_RE = re.compile(r"^[ \t\f]*#.*?coding[:=][ \t]*([-\w.]+)", re.IGNORECASE)


# Environment variable name substrings that must be stripped before subprocess execution
BLOCKED_ENV_SUBSTRINGS: tuple[str, ...] = (
    "SECRET",
    "KEY",
    "DATABASE",
    "GEMINI",
    "TOKEN",
    "PASSWORD",
    "API",
    "AUTH",
    "CREDENTIAL",
    "POSTGRES",
    "SQLALCHEMY",
    "REDIS",
    "JWT",
    "ADMIN",
    "PRIVATE",
)

# Allowed host environment variables for basic runtime execution
ALLOWED_ENV_VARS_WIN: set[str] = {
    "SYSTEMROOT",
    "SYSTEMDRIVE",
    "WINDIR",
    "PATHEXT",
    "COMSPEC",
    "TEMP",
    "TMP",
    "LOCALAPPDATA",
    "APPDATA",
    "USERPROFILE",
    "HOMEDRIVE",
    "HOMEPATH",
    "NUMBER_OF_PROCESSORS",
    "PROCESSOR_ARCHITECTURE",
    "PATH",
}

ALLOWED_ENV_VARS_POSIX: set[str] = {
    "PATH",
    "HOME",
    "LANG",
    "LC_ALL",
    "TMPDIR",
    "TEMP",
    "TMP",
}

# SQL Bootstrap schema for curriculum queries (customers, orders, products)
SQL_BOOTSTRAP_SCHEMA: str = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT,
    full_name TEXT,
    email TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    total_amount REAL,
    status TEXT DEFAULT 'completed',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT,
    category TEXT,
    price REAL,
    stock INTEGER
);

INSERT OR IGNORE INTO customers (id, name, full_name, email, is_active) VALUES
    (1, 'Alice Smith', 'Alice Smith', 'alice@example.com', 1),
    (2, 'Bob Jones', 'Bob Jones', 'bob@example.com', 1),
    (3, 'Carol White', 'Carol White', 'carol@example.com', 1),
    (4, 'David Brown', 'David Brown', 'david@example.com', 1),
    (5, 'Eve Black', 'Eve Black', 'eve@example.com', 1),
    (6, 'Frank Green', 'Frank Green', 'frank@example.com', 0),
    (7, 'Grace Lee', 'Grace Lee', 'grace@example.com', 1),
    (8, 'Heidi Miller', 'Heidi Miller', 'heidi@example.com', 1),
    (9, 'Ivan Davis', 'Ivan Davis', 'ivan@example.com', 0),
    (10, 'Judy Wilson', 'Judy Wilson', 'judy@example.com', 1);

INSERT OR IGNORE INTO orders (id, customer_id, total_amount, status) VALUES
    (101, 1, 99.50, 'completed'),
    (102, 1, 45.00, 'completed'),
    (103, 2, 120.00, 'completed'),
    (104, 3, 30.00, 'completed'),
    (105, 4, 210.00, 'completed'),
    (106, 5, 85.00, 'completed'),
    (107, 7, 150.00, 'completed'),
    (108, 8, 60.00, 'completed'),
    (109, 10, 199.99, 'completed'),
    (110, 1, 15.00, 'completed');

INSERT OR IGNORE INTO products (id, name, category, price, stock) VALUES
    (1, 'Standard Laptop', 'Electronics', 899.99, 45),
    (2, 'Ergonomic Mouse', 'Electronics', 49.99, 120),
    (3, 'Mechanical Keyboard', 'Electronics', 119.50, 75);
"""

# Docker availability is cached briefly to avoid spawning a CLI process for every
# request while still allowing the Retry action to recover after Docker Desktop starts.
_docker_available_cache: bool | None = None
_docker_available_checked_at: float = 0.0
_DOCKER_AVAILABILITY_CACHE_TTL_SECONDS = 5.0


# ============================================================================
# ENVIRONMENT & DOCKER HELPERS
# ============================================================================

def is_docker_available() -> bool:
    """Checks Docker CLI/daemon reachability, refreshing negative results frequently.

    A permanent negative cache made a running backend stay unavailable even after
    Docker Desktop was started. The short TTL lets a student's Retry action detect
    Docker recovery without requiring an API server restart.
    """
    global _docker_available_cache, _docker_available_checked_at
    now = time.monotonic()
    if (
        _docker_available_cache is not None
        and now - _docker_available_checked_at < _DOCKER_AVAILABILITY_CACHE_TTL_SECONDS
    ):
        return _docker_available_cache

    docker_bin = shutil.which("docker")
    if not docker_bin:
        _docker_available_cache = False
        _docker_available_checked_at = now
        return False

    try:
        proc = subprocess.run(
            [docker_bin, "info"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=1.5,
        )
        _docker_available_cache = proc.returncode == 0
    except Exception:
        _docker_available_cache = False

    _docker_available_checked_at = now
    return _docker_available_cache


JAVA_PINNED_IMAGES: tuple[str, ...] = (
    "eclipse-temurin:21-jdk-alpine",
    "openjdk:21-slim",
)


def get_trusted_java_image() -> str:
    docker_bin = shutil.which("docker")
    if not docker_bin:
        return JAVA_PINNED_IMAGES[0]
    for img in JAVA_PINNED_IMAGES:
        try:
            res = subprocess.run(
                [docker_bin, "image", "inspect", img],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=1.5,
            )
            if res.returncode == 0:
                return img
        except Exception:
            continue
    return JAVA_PINNED_IMAGES[0]


def is_docker_java_available() -> tuple[bool, str | None]:
    """Checks whether the Docker daemon is running and a trusted Java container image is present."""
    docker_bin = shutil.which("docker")
    if not docker_bin:
        return False, "Docker CLI is not installed or not found in system PATH."

    try:
        proc = subprocess.run(
            [docker_bin, "info"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=1.5,
        )
        if proc.returncode != 0:
            return False, "Docker daemon is not running or unreachable."
    except Exception as exc:
        return False, f"Docker daemon communication error: {exc}"

    # Verify at least one pinned image exists
    found_image = False
    for img in JAVA_PINNED_IMAGES:
        try:
            insp = subprocess.run(
                [docker_bin, "image", "inspect", img],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=1.5,
            )
            if insp.returncode == 0:
                found_image = True
                break
        except Exception:
            pass

    if not found_image:
        return False, f"Required secure Java container image ('{JAVA_PINNED_IMAGES[0]}' or '{JAVA_PINNED_IMAGES[1]}') is not pulled in local Docker store."

    return True, None


def is_container_sandbox_available(language: str = "python") -> tuple[bool, str | None]:
    """Checks whether a genuinely isolated container runtime is available for the given language.

    Returns:
        (is_available, unavailable_reason)
    """
    canonical_lang = normalize_language(language)
    if canonical_lang == "sql":
        return True, None
    if canonical_lang == "java":
        return is_docker_java_available()

    if is_docker_available():
        return True, None

    # Check if host subprocess fallback is explicitly authorized (strictly dev / test only)
    from app.config import settings
    env = str(getattr(settings, "ENVIRONMENT", "development")).lower().strip()
    if env not in ("production", "prod", "staging") and getattr(settings, "ALLOW_UNSAFE_HOST_EXECUTION", False):
        return True, None

    return (
        False,
        f"Secure {canonical_lang.capitalize()} execution requires containerized isolation (Docker), but the container sandbox is unavailable on this host. To protect system security, arbitrary code cannot run directly under the host operating system account.",
    )


def get_sanitized_env() -> dict[str, str]:
    """Generates a scrubbed environment dictionary stripping secrets, keys, and tokens."""
    sanitized: dict[str, str] = {}
    is_win = sys.platform.startswith("win")
    allowed_keys = ALLOWED_ENV_VARS_WIN if is_win else ALLOWED_ENV_VARS_POSIX

    for k, v in os.environ.items():
        k_upper = k.upper()
        # Verify whitelist
        if k_upper in allowed_keys:
            # Verify no secret keywords in key name
            if not any(blocked in k_upper for blocked in BLOCKED_ENV_SUBSTRINGS):
                sanitized[k] = v

    # Set hardened runtime flags
    sanitized["PYTHONUNBUFFERED"] = "1"
    sanitized["PYTHONDONTWRITEBYTECODE"] = "1"
    sanitized["NODE_OPTIONS"] = "--no-addons --disallow-code-generation-from-strings"

    return sanitized


def normalize_language(lang: str) -> str:
    """Normalizes language aliases into canonical language identifiers."""
    cleaned = (lang or "python").strip().lower()
    if cleaned in ("python", "py", "python3"):
        return "python"
    if cleaned in ("javascript", "js", "node", "nodejs", "typescript", "ts"):
        return "javascript"
    if cleaned in ("sql", "sqlite", "sqlite3"):
        return "sql"
    if cleaned in ("java",):
        return "java"
    return cleaned


# ============================================================================
# SECURITY VALIDATION
# ============================================================================

class _JSValidationError(Exception):
    """Raised when JavaScript lexing or static policy validation fails closed."""


class _JSToken:
    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind: str, value: str, pos: int) -> None:
        self.kind = kind
        self.value = value
        self.pos = pos


_JS_REGEX_PREV_KEYWORDS = frozenset(
    {
        "return",
        "typeof",
        "void",
        "delete",
        "throw",
        "case",
        "in",
        "of",
        "instanceof",
        "new",
        "await",
        "yield",
        "else",
        "do",
        "export",
        "default",
    }
)
_JS_REGEX_PREV_PUNCT = frozenset(
    {
        "(",
        "[",
        "{",
        ",",
        ";",
        ":",
        "=",
        "!",
        "?",
        "+",
        "-",
        "*",
        "/",
        "%",
        "&",
        "|",
        "^",
        "~",
        "<",
        ">",
        "=>",
        "...",
    }
)
_JS_MULTI_PUNCT = (
    "===",
    "!==",
    ">>>=",
    ">>>",
    "<<=",
    ">>=",
    "**=",
    "&&=",
    "||=",
    "??=",
    "...",
    "=>",
    "==",
    "!=",
    "<=",
    ">=",
    "&&",
    "||",
    "??",
    "?.",
    "++",
    "--",
    "<<",
    ">>",
    "**",
    "+=",
    "-=",
    "*=",
    "/=",
    "%=",
    "&=",
    "|=",
    "^=",
)


def _decode_js_unicode_escape(code: str, idx: int) -> tuple[str, int]:
    """Decodes \\uXXXX or \\u{XXXXX} starting at '\\'. Returns (char, next_idx)."""
    n = len(code)
    if idx + 1 >= n or code[idx + 1] != "u":
        raise _JSValidationError("Security Violation: Malformed Unicode escape in JavaScript source.")
    if idx + 2 < n and code[idx + 2] == "{":
        close = code.find("}", idx + 3)
        if close == -1:
            raise _JSValidationError("Security Violation: Unterminated Unicode code-point escape.")
        hex_part = code[idx + 3 : close]
        if not hex_part or len(hex_part) > 6:
            raise _JSValidationError("Security Violation: Invalid Unicode code-point escape.")
        try:
            cp = int(hex_part, 16)
        except ValueError as exc:
            raise _JSValidationError("Security Violation: Invalid hex in Unicode escape.") from exc
        if cp > 0x10FFFF:
            raise _JSValidationError("Security Violation: Out-of-range Unicode escape.")
        return chr(cp), close + 1
    if idx + 6 > n:
        raise _JSValidationError("Security Violation: Truncated Unicode escape in JavaScript source.")
    hex_part = code[idx + 2 : idx + 6]
    try:
        cp = int(hex_part, 16)
    except ValueError as exc:
        raise _JSValidationError("Security Violation: Invalid hex in Unicode escape.") from exc
    return chr(cp), idx + 6


def _read_js_string(code: str, start: int, quote: str) -> tuple[str, int]:
    """Reads a quoted JS string decoding standard, hex, and Unicode escapes."""
    n = len(code)
    i = start + 1
    chars: list[str] = []
    simple_escapes = {"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f", "v": "\v", "0": "\x00"}
    while i < n:
        ch = code[i]
        if ch == quote:
            return "".join(chars), i + 1
        if ch in ("\n", "\r"):
            raise _JSValidationError("Security Violation: Unterminated string literal in JavaScript source.")
        if ch == "\\":
            i += 1
            if i >= n:
                raise _JSValidationError("Security Violation: Unterminated escape in string literal.")
            esc = code[i]
            if esc in ("\n", "\r"):
                if esc == "\r" and i + 1 < n and code[i + 1] == "\n":
                    i += 1
                i += 1
                continue
            if esc == "x":
                if i + 3 > n:
                    raise _JSValidationError("Security Violation: Truncated hex escape in string literal.")
                try:
                    chars.append(chr(int(code[i + 1 : i + 3], 16)))
                except ValueError as exc:
                    raise _JSValidationError("Security Violation: Invalid hex escape in string literal.") from exc
                i += 3
                continue
            if esc == "u":
                decoded, next_i = _decode_js_unicode_escape(code, i - 1)
                chars.append(decoded)
                i = next_i
                continue
            chars.append(simple_escapes.get(esc, esc))
            i += 1
            continue
        chars.append(ch)
        i += 1
    raise _JSValidationError("Security Violation: Unterminated string literal in JavaScript source.")


def _scan_js_segments(
    code: str,
    start: int,
    tokens: list[_JSToken],
    stop_on_top_brace: bool = False,
) -> int:
    """Lexes JavaScript source into tokens, normalizing escapes and scanning template interpolations."""
    n = len(code)
    i = start
    brace_depth = 0
    while i < n:
        ch = code[i]
        if ch.isspace():
            i += 1
            continue

        # Line comment
        if ch == "/" and i + 1 < n and code[i + 1] == "/":
            nl = code.find("\n", i + 2)
            i = n if nl == -1 else nl + 1
            continue

        # Block comment
        if ch == "/" and i + 1 < n and code[i + 1] == "*":
            end = code.find("*/", i + 2)
            if end == -1:
                raise _JSValidationError("Security Violation: Unterminated block comment in JavaScript source.")
            i = end + 2
            continue

        # Close brace for template ${...} interpolation
        if stop_on_top_brace and ch == "}" and brace_depth == 0:
            return i + 1

        # Quoted strings
        if ch in ("'", '"'):
            val, i = _read_js_string(code, i, ch)
            tokens.append(_JSToken("string", val, i))
            continue

        # Template literal (supports static backticks and recursive ${...} scanning)
        if ch == "`":
            tmpl_start = i
            i += 1
            buf: list[str] = []
            had_interp = False
            closed = False
            while i < n:
                tch = code[i]
                if tch == "`":
                    closed = True
                    kind = "template_tail" if had_interp else "template_static"
                    tokens.append(_JSToken(kind, "".join(buf), tmpl_start))
                    i += 1
                    break
                if tch == "$" and i + 1 < n and code[i + 1] == "{":
                    kind = "template_middle" if had_interp else "template_head"
                    tokens.append(_JSToken(kind, "".join(buf), tmpl_start))
                    tokens.append(_JSToken("punct", "${", i))
                    had_interp = True
                    buf = []
                    i = _scan_js_segments(code, i + 2, tokens, stop_on_top_brace=True)
                    tokens.append(_JSToken("punct", "}", i - 1))
                    continue
                if tch == "\\":
                    i += 1
                    if i >= n:
                        raise _JSValidationError("Security Violation: Unterminated escape in template literal.")
                    esc = code[i]
                    if esc == "x":
                        if i + 3 > n:
                            raise _JSValidationError("Security Violation: Truncated hex escape in template literal.")
                        try:
                            buf.append(chr(int(code[i + 1 : i + 3], 16)))
                        except ValueError as exc:
                            raise _JSValidationError("Security Violation: Invalid hex escape in template literal.") from exc
                        i += 3
                        continue
                    if esc == "u":
                        decoded, next_i = _decode_js_unicode_escape(code, i - 1)
                        buf.append(decoded)
                        i = next_i
                        continue
                    simple = {"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f", "v": "\v", "0": "\x00"}
                    buf.append(simple.get(esc, esc))
                    i += 1
                    continue
                buf.append(tch)
                i += 1
            if not closed:
                raise _JSValidationError("Security Violation: Unterminated template literal in JavaScript source.")
            continue

        # Regex literal vs division operator
        if ch == "/":
            prev = tokens[-1] if tokens else None
            starts_regex = prev is None or (
                (prev.kind == "punct" and prev.value in _JS_REGEX_PREV_PUNCT)
                or (prev.kind == "ident" and prev.value in _JS_REGEX_PREV_KEYWORDS)
            )
            if starts_regex:
                ri = i + 1
                in_class = False
                found_end = False
                while ri < n:
                    rch = code[ri]
                    if rch in ("\n", "\r"):
                        break
                    if rch == "\\":
                        ri += 2
                        continue
                    if rch == "[":
                        in_class = True
                    elif rch == "]":
                        in_class = False
                    elif rch == "/" and not in_class:
                        ri += 1
                        while ri < n and (code[ri].isalpha() or code[ri] in ("_", "$")):
                            ri += 1
                        found_end = True
                        break
                    ri += 1
                if found_end:
                    tokens.append(_JSToken("regex", code[i:ri], i))
                    i = ri
                    continue
                raise _JSValidationError("Security Violation: Unterminated regular expression or obfuscated syntax.")

        # Identifiers (reject Unicode escape obfuscation inside identifiers)
        if ch.isalpha() or ch in ("_", "$") or (ch == "\\" and i + 1 < n and code[i + 1] == "u"):
            if ch == "\\":
                raise _JSValidationError("Security Violation: Unicode-escaped identifiers are restricted in the sandbox.")
            ident_start = i
            while i < n:
                ich = code[i]
                if ich.isalnum() or ich in ("_", "$"):
                    i += 1
                elif ich == "\\" and i + 1 < n and code[i + 1] == "u":
                    raise _JSValidationError("Security Violation: Unicode-escaped identifiers are restricted in the sandbox.")
                else:
                    break
            tokens.append(_JSToken("ident", code[ident_start:i], ident_start))
            continue

        # Numbers
        if ch.isdigit():
            num_start = i
            while i < n and (code[i].isalnum() or code[i] in (".", "_")):
                i += 1
            tokens.append(_JSToken("number", code[num_start:i], num_start))
            continue

        # Multi-character punctuators
        matched_multi = None
        for op in _JS_MULTI_PUNCT:
            if code.startswith(op, i):
                matched_multi = op
                break
        if matched_multi:
            tokens.append(_JSToken("punct", matched_multi, i))
            i += len(matched_multi)
            continue

        if ch == "{":
            brace_depth += 1
        elif ch == "}":
            brace_depth -= 1
            if brace_depth < 0:
                raise _JSValidationError("Security Violation: Unbalanced braces in JavaScript source.")

        tokens.append(_JSToken("punct", ch, i))
        i += 1

    if stop_on_top_brace or brace_depth != 0:
        raise _JSValidationError("Security Violation: Unbalanced braces or template interpolation in JavaScript source.")
    return i


def _tokenize_javascript(code: str) -> list[_JSToken]:
    tokens: list[_JSToken] = []
    _scan_js_segments(code, 0, tokens, stop_on_top_brace=False)
    return tokens


def _find_matching_paren(tokens: list[_JSToken], open_idx: int) -> int:
    """Returns the index of the closing ')' matching tokens[open_idx] == '('."""
    depth = 0
    for idx in range(open_idx, len(tokens)):
        tok = tokens[idx]
        if tok.kind == "punct" and tok.value == "(":
            depth += 1
        elif tok.kind == "punct" and tok.value == ")":
            depth -= 1
            if depth == 0:
                return idx
    raise _JSValidationError("Security Violation: Unterminated call expression in JavaScript source.")


def _check_js_specifier_safety(specifier: str) -> str | None:
    """Returns violation message if a JS/Node module specifier is prohibited, else None."""
    cleaned = specifier.strip()
    if not cleaned:
        return "Security Violation: Empty module specifier is restricted in the sandbox."

    lowered = cleaned.lower()
    if (
        cleaned.startswith(("/", "./", "../", "\\", "~"))
        or "://" in cleaned
        or lowered.startswith(("file:", "data:", "http:", "https:", "vbscript:", "javascript:"))
        or (len(cleaned) >= 2 and cleaned[1] == ":" and cleaned[0].isalpha())
    ):
        return f"Security Violation: Path or URL module specifier '{specifier}' is restricted in the sandbox."

    no_node = lowered[5:] if lowered.startswith("node:") else lowered
    base_pkg = no_node.split("/", 1)[0]
    if no_node in FORBIDDEN_JS_MODULES or base_pkg in FORBIDDEN_JS_MODULES:
        return f"Security Violation: Importing module '{base_pkg}' is restricted in the sandbox."
    return None


def _validate_js_call_single_literal(tokens: list[_JSToken], open_idx: int, label: str) -> tuple[bool, str | None]:
    """Ensures require(...) / import(...) takes a single safe static string/template literal."""
    close_idx = _find_matching_paren(tokens, open_idx)
    args = tokens[open_idx + 1 : close_idx]
    # Allow optional trailing comma e.g. require('math',)
    if len(args) == 2 and args[1].kind == "punct" and args[1].value == ",":
        args = [args[0]]
    if len(args) != 1 or args[0].kind not in ("string", "template_static"):
        return (
            False,
            f"Security Violation: Dynamic or non-literal {label}() specifiers are restricted in the sandbox.",
        )
    err = _check_js_specifier_safety(args[0].value)
    if err:
        return False, err
    return True, None


def _is_js_property_key(tokens: list[_JSToken], idx: int) -> bool:
    """Returns True when identifier at idx is strictly an object property key `{ foo: ... }`."""
    prev_tok = tokens[idx - 1] if idx > 0 else None
    next_tok = tokens[idx + 1] if idx + 1 < len(tokens) else None
    return (
        prev_tok is not None
        and prev_tok.kind == "punct"
        and prev_tok.value in ("{", ",")
        and next_tok is not None
        and next_tok.kind == "punct"
        and next_tok.value == ":"
    )


def _validate_javascript_safety(code: str) -> tuple[bool, str | None]:
    """Performs full-stream lexical and structural validation for JavaScript/TypeScript code."""
    try:
        tokens = _tokenize_javascript(code)
    except _JSValidationError as exc:
        return False, str(exc)

    n = len(tokens)
    for idx, tok in enumerate(tokens):
        prev_tok = tokens[idx - 1] if idx > 0 else None
        next_tok = tokens[idx + 1] if idx + 1 < n else None
        after_dot = prev_tok is not None and prev_tok.kind == "punct" and prev_tok.value in (".", "?.")

        # 1. Forbidden global execution / reflection identifiers
        if tok.kind == "ident" and tok.value in FORBIDDEN_JS_IDENTIFIERS:
            if not _is_js_property_key(tokens, idx):
                return (
                    False,
                    f"Security Violation: Use of '{tok.value}' is restricted in the sandbox.",
                )

        # 2. Forbidden reflective / host-escape member access (e.g. .constructor, .mainModule, .require)
        if tok.kind == "ident" and after_dot and tok.value in FORBIDDEN_JS_PROPERTIES:
            return (
                False,
                f"Security Violation: Member access '.{tok.value}' is restricted in the sandbox.",
            )

        # 3. Forbidden bracket property lookup using forbidden property names
        if tok.kind == "punct" and tok.value == "[" and idx + 2 < n:
            key_tok = tokens[idx + 1]
            end_tok = tokens[idx + 2]
            if (
                key_tok.kind in ("string", "template_static")
                and end_tok.kind == "punct"
                and end_tok.value == "]"
                and key_tok.value in FORBIDDEN_JS_PROPERTIES
            ):
                return (
                    False,
                    f"Security Violation: Property access ['{key_tok.value}'] is restricted in the sandbox.",
                )

        # 4. Restrict `process` exclusively to benign `process.env` reads
        if tok.kind == "ident" and tok.value == "process" and not after_dot and not _is_js_property_key(tokens, idx):
            if (
                next_tok is not None
                and next_tok.kind == "punct"
                and next_tok.value in (".", "?.")
                and idx + 2 < n
                and tokens[idx + 2].kind == "ident"
                and tokens[idx + 2].value == "env"
            ):
                pass
            elif prev_tok is not None and prev_tok.kind == "ident" and prev_tok.value == "typeof":
                pass
            else:
                return (
                    False,
                    "Security Violation: Process control, bindings, and aliases are restricted in the sandbox (only process.env is allowed).",
                )

        # 5. All `require` usages (literal validation + aliasing rejection)
        if tok.kind == "ident" and tok.value == "require" and not after_dot and not _is_js_property_key(tokens, idx):
            if next_tok is None or not (next_tok.kind == "punct" and next_tok.value == "("):
                return (
                    False,
                    "Security Violation: Aliasing or indirect passing of 'require' is restricted in the sandbox.",
                )
            ok, err = _validate_js_call_single_literal(tokens, idx + 1, "require")
            if not ok:
                return False, err

        # 6. Dynamic `import(...)`, `import.meta`, and static/multiline ESM `import` statements
        if tok.kind == "ident" and tok.value == "import" and not after_dot and not _is_js_property_key(tokens, idx):
            if next_tok is None:
                return False, "Security Violation: Incomplete import statement is restricted in the sandbox."
            if next_tok.kind == "punct" and next_tok.value == "(":
                ok, err = _validate_js_call_single_literal(tokens, idx + 1, "import")
                if not ok:
                    return False, err
                continue
            if next_tok.kind == "punct" and next_tok.value == ".":
                return False, "Security Violation: 'import.meta' is restricted in the sandbox."
            if next_tok.kind == "string":
                err = _check_js_specifier_safety(next_tok.value)
                if err:
                    return False, err
                continue

            # Scan forward across multiline bindings `{ ... }` / identifiers to find `from '<mod>'`
            depth = 0
            found_spec: str | None = None
            scan = idx + 1
            while scan < n:
                stok = tokens[scan]
                if stok.kind == "punct":
                    if stok.value in ("{", "("):
                        depth += 1
                    elif stok.value in ("}", ")"):
                        depth -= 1
                        if depth < 0:
                            break
                    elif stok.value == ";" and depth == 0:
                        break
                elif depth == 0 and stok.kind == "ident" and stok.value == "from":
                    if scan + 1 < n and tokens[scan + 1].kind == "string":
                        found_spec = tokens[scan + 1].value
                    break
                scan += 1
            if found_spec is None:
                return (
                    False,
                    "Security Violation: Unsupported or dynamic ES module import syntax is restricted in the sandbox.",
                )
            err = _check_js_specifier_safety(found_spec)
            if err:
                return False, err

        # 7. ESM re-exports `export { ... } from '...'` and `export * from '...'`
        if tok.kind == "ident" and tok.value == "export" and not after_dot and not _is_js_property_key(tokens, idx):
            if next_tok is not None and next_tok.kind == "punct" and next_tok.value in ("{", "*"):
                scan = idx + 1
                depth = 0
                while scan < n:
                    stok = tokens[scan]
                    if stok.kind == "punct":
                        if stok.value == "{":
                            depth += 1
                        elif stok.value == "}":
                            depth -= 1
                            if depth < 0:
                                break
                        elif stok.value == ";" and depth == 0:
                            break
                    elif depth == 0 and stok.kind == "ident" and stok.value == "from":
                        if scan + 1 < n and tokens[scan + 1].kind == "string":
                            err = _check_js_specifier_safety(tokens[scan + 1].value)
                            if err:
                                return False, err
                        break
                    elif depth == 0 and scan > idx + 1 and stok.kind == "ident" and stok.value in (
                        "const",
                        "let",
                        "var",
                        "function",
                        "class",
                        "return",
                    ):
                        break
                    scan += 1

    return True, None


def _validate_python_safety(code: str) -> tuple[bool, str | None]:
    """Validates Python source using full AST inspection for imports, aliases, calls, and escapes."""
    for line in code.splitlines()[:2]:
        m = _PYTHON_CODING_COOKIE_RE.match(line)
        if m and m.group(1).lower() not in _SAFE_PYTHON_ENCODINGS:
            return (
                False,
                f"Security Violation: Custom source encoding '{m.group(1)}' is restricted in the sandbox.",
            )

    try:
        tree = ast.parse(code)
    except SyntaxError:
        # CPython rejects unparseable code at compile time before executing any instruction
        return True, None

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".")[0]
                if root_pkg in FORBIDDEN_MODULES:
                    return (
                        False,
                        f"Security Violation: Importing module '{root_pkg}' is restricted in the sandbox.",
                    )
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root_pkg = node.module.split(".")[0]
                if root_pkg in FORBIDDEN_MODULES:
                    return (
                        False,
                        f"Security Violation: Importing from module '{root_pkg}' is restricted in the sandbox.",
                    )
            for alias in node.names:
                alias_root = alias.name.split(".")[0]
                if alias_root in FORBIDDEN_MODULES:
                    return (
                        False,
                        f"Security Violation: Importing symbol '{alias_root}' is restricted in the sandbox.",
                    )
        elif isinstance(node, ast.Name):
            if node.id in FORBIDDEN_PYTHON_NAMES:
                return (
                    False,
                    f"Security Violation: Reference to '{node.id}' is restricted in the sandbox.",
                )
        elif isinstance(node, ast.Attribute):
            if node.attr in FORBIDDEN_PYTHON_ATTRS:
                return (
                    False,
                    f"Security Violation: Attribute access '.{node.attr}' is restricted in the sandbox.",
                )
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if node.value in (
                "__import__",
                "__builtins__",
                "__subclasses__",
                "__globals__",
                "__loader__",
                "__spec__",
            ):
                return (
                    False,
                    f"Security Violation: Access to restricted runtime symbol '{node.value}' is not permitted in the sandbox.",
                )
        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id in FORBIDDEN_CALLS:
                return (
                    False,
                    f"Security Violation: Invocation of '{func.id}()' is restricted in the sandbox.",
                )
            if isinstance(func, ast.Name) and func.id in ("getattr", "setattr", "delattr"):
                if len(node.args) >= 2:
                    attr_arg = node.args[1]
                    if isinstance(attr_arg, ast.Constant) and isinstance(attr_arg.value, str):
                        if attr_arg.value in FORBIDDEN_PYTHON_ATTRS or attr_arg.value in FORBIDDEN_CALLS:
                            return (
                                False,
                                f"Security Violation: Dynamic attribute '{attr_arg.value}' access via {func.id}() is restricted in the sandbox.",
                            )
                    else:
                        return (
                            False,
                            f"Security Violation: Non-literal attribute names in {func.id}() are restricted in the sandbox.",
                        )

    return True, None


def validate_code_safety(code: str, language: str = "python") -> tuple[bool, str | None]:
    """Validates code safety according to language-specific security policies.

    Returns:
        (is_safe, error_message)
    """
    if not isinstance(code, str):
        return False, "Security Violation: Source code must be a valid string."
    if "\x00" in code:
        return False, "Security Violation: Null bytes are not permitted in sandboxed source code."

    canonical_lang = normalize_language(language)

    if canonical_lang not in ("python", "javascript", "sql", "java"):
        return False, f"Unsupported language '{language}'. Supported languages are: python, javascript, sql, java."

    if canonical_lang == "python":
        return _validate_python_safety(code)

    if canonical_lang == "javascript":
        return _validate_javascript_safety(code)

    if canonical_lang == "sql":
        upper_code = code.upper()
        if re.search(r'''\bATTACH\s+(?:DATABASE\s+)?''', upper_code):
            return (
                False,
                "Security Violation: ATTACH DATABASE is restricted in the sandbox.",
            )
        if re.search(r'''\bDETACH\s+(?:DATABASE\s+)?''', upper_code):
            return (
                False,
                "Security Violation: DETACH DATABASE is restricted in the sandbox.",
            )
        if re.search(r'''\bPRAGMA\b''', upper_code):
            return (
                False,
                "Security Violation: PRAGMA statements are restricted in the sandbox.",
            )

    return True, None


# ============================================================================
# SQL SCRIPT EXECUTION ENGINE
# ============================================================================

def _split_sql_statements(sql: str) -> list[str]:
    """Splits a multi-statement SQL script into individual executable statements."""
    statements: list[str] = []
    buffer: list[str] = []
    for line in sql.splitlines():
        buffer.append(line)
        candidate = "\n".join(buffer).strip()
        if candidate and sqlite3.complete_statement(candidate):
            statements.append(candidate)
            buffer = []
    if buffer:
        remainder = "\n".join(buffer).strip()
        if remainder:
            statements.append(remainder if remainder.endswith(";") else remainder + ";")
    return statements


def execute_sql_in_sandbox(
    sql_code: str,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    bootstrap_schema: str | None = None,
) -> dict[str, Any]:
    """Executes SQL queries against an isolated in-memory SQLite sandbox.

    Features:
    - Pre-seeded educational schema (customers, orders, products) or custom bootstrap_schema.
    - Hardened authorizer blocking external file or database attachments.
    - Progress handler timeout killer.
    - Clean tabular formatted output.
    """
    start_time = time.perf_counter()
    conn = sqlite3.connect(":memory:")

    # 1. Authorizer to forbid ATTACH, DETACH, PRAGMA
    def _authorizer(action: int, p1: Any, p2: Any, dbname: Any, trigger_name: Any) -> int:
        if action in (sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH, sqlite3.SQLITE_PRAGMA):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    conn.set_authorizer(_authorizer)

    # 2. Progress handler to catch infinite execution / recursive CTEs
    def _progress_handler() -> int:
        if (time.perf_counter() - start_time) > timeout_seconds:
            return 1  # Interrupts SQLite query execution
        return 0

    conn.set_progress_handler(_progress_handler, 1000)

    try:
        # 3. Bootstrap standard curriculum schema or task-specific schema
        conn.cursor().executescript(bootstrap_schema or SQL_BOOTSTRAP_SCHEMA)

        # 4. Parse student statements
        statements = _split_sql_statements(sql_code)
        if not statements:
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            return {
                "status": "success",
                "stdout": "Query executed successfully (0 statements).",
                "stderr": "",
                "exit_code": 0,
                "execution_time_ms": elapsed_ms,
                "error_detail": None,
            }

        cur = conn.cursor()
        outputs: list[str] = []

        for stmt in statements:
            # Check if timeout exceeded before executing next statement
            if (time.perf_counter() - start_time) > timeout_seconds:
                raise sqlite3.OperationalError("interrupted")

            stripped = stmt.strip()
            # Skip empty or pure comment statements
            non_comment = "\n".join([
                line for line in stripped.splitlines()
                if not line.strip().startswith("--") and not line.strip().startswith("/*")
            ]).strip()
            if not non_comment:
                continue

            cur.execute(stmt)

            if cur.description:
                # Query statement (SELECT / EXPLAIN / PRAGMA)
                cols = [d[0] for d in cur.description]
                rows = cur.fetchall()
                outputs.append(" | ".join(cols))
                for row in rows:
                    outputs.append(" | ".join(str(v) if v is not None else "NULL" for v in row))
                outputs.append(f"({len(rows)} rows returned)")
            else:
                # DDL / DML statement
                upper_stmt = stmt.upper()
                if "CREATE INDEX" in upper_stmt:
                    outputs.append("CREATE INDEX")
                elif "CREATE TABLE" in upper_stmt:
                    outputs.append("CREATE TABLE")
                elif "INSERT" in upper_stmt:
                    outputs.append(f"INSERT ({cur.rowcount} row(s) affected)" if cur.rowcount >= 0 else "INSERT OK")
                elif "UPDATE" in upper_stmt:
                    outputs.append(f"UPDATE ({cur.rowcount} row(s) affected)" if cur.rowcount >= 0 else "UPDATE OK")
                elif "DELETE" in upper_stmt:
                    outputs.append(f"DELETE ({cur.rowcount} row(s) affected)" if cur.rowcount >= 0 else "DELETE OK")

        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        stdout_text = ("\n".join(outputs) if outputs else "Query executed successfully.")[:MAX_OUTPUT_LENGTH]

        return {
            "status": "success",
            "stdout": stdout_text,
            "stderr": "",
            "exit_code": 0,
            "execution_time_ms": elapsed_ms,
            "error_detail": None,
        }

    except sqlite3.OperationalError as op_err:
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        if "interrupted" in str(op_err).lower():
            return {
                "status": "timeout",
                "stdout": "",
                "stderr": f"Execution timed out after {timeout_seconds} seconds (infinite recursive query or heavy join detected).",
                "exit_code": 124,
                "execution_time_ms": elapsed_ms,
                "error_detail": f"Time Limit Exceeded ({timeout_seconds}s)",
            }
        return {
            "status": "error",
            "stdout": "",
            "stderr": f"SQLite Operational Error: {op_err}",
            "exit_code": 1,
            "execution_time_ms": elapsed_ms,
            "error_detail": str(op_err),
        }
    except sqlite3.DatabaseError as db_err:
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "status": "error",
            "stdout": "",
            "stderr": f"SQLite Database Error: {db_err}",
            "exit_code": 1,
            "execution_time_ms": elapsed_ms,
            "error_detail": str(db_err),
        }
    except Exception as exc:
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "status": "error",
            "stdout": "",
            "stderr": f"SQL Execution Failure: {exc}",
            "exit_code": 1,
            "execution_time_ms": elapsed_ms,
            "error_detail": str(exc),
        }
    finally:
        try:
            conn.close()
        except Exception:
            pass


# ============================================================================
# MAIN CODE RUNNER
# ============================================================================

def run_sandboxed_code(
    code: str,
    language: str = "python",
    stdin_input: str | None = None,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    bootstrap_schema: str | None = None,
) -> dict[str, Any]:
    """Executes student code in a multi-language sandbox with timeout and stream capture.

    Returns a dictionary conforming to CodeRunResult schema:
        status: 'success' | 'error' | 'timeout' | 'security_violation'
        stdout: str
        stderr: str
        exit_code: int
        execution_time_ms: float
        error_detail: str | None
    """
    canonical_lang = normalize_language(language)

    # 1. Pre-execution Security Check
    is_safe, sec_error = validate_code_safety(code, language=canonical_lang)
    if not is_safe:
        return {
            "status": "security_violation",
            "stdout": "",
            "stderr": sec_error or "Security violation detected.",
            "exit_code": 1,
            "execution_time_ms": 0.0,
            "error_detail": sec_error,
        }

    # 2. SQL execution route
    if canonical_lang == "sql":
        return execute_sql_in_sandbox(
            code,
            timeout_seconds=timeout_seconds,
            bootstrap_schema=bootstrap_schema,
        )

    # 3. Java execution route - strictly isolated Docker container only
    if canonical_lang == "java":
        docker_ok, docker_reason = is_docker_java_available()
        if not docker_ok:
            return {
                "status": "environment_unavailable",
                "stdout": "",
                "stderr": f"Secure Java execution requires containerized isolation (Docker), but the container sandbox is unavailable: {docker_reason}",
                "exit_code": 1,
                "execution_time_ms": 0.0,
                "error_detail": f"Secure Java execution is unavailable. {docker_reason} To protect host security, arbitrary Java compilation and execution cannot run directly on the host.",
            }

        match = re.search(r"\bpublic\s+class\s+([A-Za-z0-9_]+)", code)
        class_name = match.group(1) if match else "Solution"
        target_image = get_trusted_java_image()

        with tempfile.TemporaryDirectory(prefix="opp_java_sandbox_") as temp_dir:
            temp_path = Path(temp_dir)
            source_file = temp_path / f"{class_name}.java"
            try:
                with open(source_file, "w", encoding="utf-8") as f:
                    f.write(code)
            except Exception as write_err:
                return {
                    "status": "error",
                    "stdout": "",
                    "stderr": f"Failed to initialize sandbox environment: {write_err}",
                    "exit_code": 1,
                    "execution_time_ms": 0.0,
                    "error_detail": str(write_err),
                }

            try:
                # SECURITY (Bandit B103, Batch I): owner-only modes inside the
                # random TemporaryDirectory (deleted after the run); the
                # container runs as the host uid/gid so it can still
                # traverse/read without any world-access bits.
                os.chmod(temp_path, 0o700)
                os.chmod(source_file, 0o600)
            except Exception:
                pass

            _getuid = getattr(os, "getuid", None)
            _getgid = getattr(os, "getgid", None)
            _container_user = f"{_getuid()}:{_getgid()}" if (_getuid and _getgid) else "1000:1000"
            cmd = [
                "docker", "run", "--rm",
                "--user", _container_user,
                "--network", "none",
                "--cap-drop=ALL",
                "--security-opt=no-new-privileges",
                "--pids-limit", "64",
                "--memory", "128m",
                "--cpus", "0.5",
                "-v", f"{temp_path.resolve()}:/sandbox:rw",
                "-w", "/sandbox",
                target_image,
                "sh", "-c", f"javac -encoding UTF-8 {class_name}.java && java -Xmx96m -Xss256k {class_name}",
            ]

            start_time = time.perf_counter()
            try:
                proc = subprocess.run(
                    cmd,
                    input=stdin_input or "",
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=timeout_seconds,
                    cwd=str(temp_path),
                )
                elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
                stdout_text = (proc.stdout or "")[:MAX_OUTPUT_LENGTH]
                stderr_text = (proc.stderr or "")[:MAX_OUTPUT_LENGTH]

                if proc.returncode == 0:
                    return {
                        "status": "success",
                        "stdout": stdout_text,
                        "stderr": stderr_text,
                        "exit_code": 0,
                        "execution_time_ms": elapsed_ms,
                        "error_detail": None,
                    }
                else:
                    err_detail = stderr_text.strip().splitlines()[-1] if stderr_text.strip() else f"Process exited with code {proc.returncode}"
                    return {
                        "status": "error",
                        "stdout": stdout_text,
                        "stderr": stderr_text,
                        "exit_code": proc.returncode,
                        "execution_time_ms": elapsed_ms,
                        "error_detail": err_detail,
                    }
            except subprocess.TimeoutExpired as timeout_err:
                elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
                return {
                    "status": "timeout",
                    "stdout": "",
                    "stderr": f"Execution timed out after {timeout_seconds} seconds.",
                    "exit_code": 124,
                    "execution_time_ms": elapsed_ms,
                    "error_detail": f"Time Limit Exceeded ({timeout_seconds}s)",
                }
            except Exception as exc:
                elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
                return {
                    "status": "error",
                    "stdout": "",
                    "stderr": f"Sandbox execution failure: {exc}",
                    "exit_code": 1,
                    "execution_time_ms": elapsed_ms,
                    "error_detail": str(exc),
                }

    # 4. Container isolation check for Python / JavaScript
    avail, reason = is_container_sandbox_available(canonical_lang)
    if not avail:
        return {
            "status": "environment_unavailable",
            "stdout": "",
            "stderr": reason or f"Execution environment is unavailable for {canonical_lang}.",
            "exit_code": 1,
            "execution_time_ms": 0.0,
            "error_detail": reason,
        }

    # 5. Setup isolated ephemeral environment for Python / JavaScript
    sanitized_env = get_sanitized_env()

    with tempfile.TemporaryDirectory(prefix="opp_sandbox_") as temp_dir:
        temp_path = Path(temp_dir)
        use_docker = is_docker_available()

        if canonical_lang == "javascript":
            script_file = temp_path / "solution.js"
            if use_docker:
                # Docker command for JavaScript
                cmd = [
                    "docker", "run", "--rm",
                    "--user", "1000:1000",
                    "--network", "none",
                    "--cap-drop=ALL",
                    "--security-opt=no-new-privileges",
                    "--pids-limit", "64",
                    "--memory", "64m",
                    "--cpus", "0.5",
                    "-v", f"{temp_path.resolve()}:/sandbox:rw",
                    "-w", "/sandbox",
                    "node:22-alpine",
                    "node", "--no-addons", "--disallow-code-generation-from-strings", "solution.js",
                ]
            else:
                node_bin = shutil.which("node") or "node"
                cmd = [node_bin, "--no-addons", "--disallow-code-generation-from-strings", str(script_file)]
        else:
            # Python runner
            script_file = temp_path / "solution.py"
            if use_docker:
                # Docker command for Python
                cmd = [
                    "docker", "run", "--rm",
                    "--user", "1000:1000",
                    "--network", "none",
                    "--cap-drop=ALL",
                    "--security-opt=no-new-privileges",
                    "--pids-limit", "64",
                    "--memory", "64m",
                    "--cpus", "0.5",
                    "-v", f"{temp_path.resolve()}:/sandbox:rw",
                    "-w", "/sandbox",
                    "python:3.13-slim",
                    "python", "-I", "-u", "solution.py",
                ]
            else:
                cmd = [sys.executable, "-I", "-u", str(script_file)]

        try:
            with open(script_file, "w", encoding="utf-8") as f:
                f.write(code)
        except Exception as write_err:
            return {
                "status": "error",
                "stdout": "",
                "stderr": f"Failed to initialize sandbox environment: {write_err}",
                "exit_code": 1,
                "execution_time_ms": 0.0,
                "error_detail": str(write_err),
            }

        start_time = time.perf_counter()
        try:
            proc = subprocess.run(
                cmd,
                input=stdin_input or "",
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_seconds,
                cwd=str(temp_path),
                env=sanitized_env if not use_docker else None,
            )
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

            stdout_text = (proc.stdout or "")[:MAX_OUTPUT_LENGTH]
            stderr_text = (proc.stderr or "")[:MAX_OUTPUT_LENGTH]

            if proc.returncode == 0:
                return {
                    "status": "success",
                    "stdout": stdout_text,
                    "stderr": stderr_text,
                    "exit_code": 0,
                    "execution_time_ms": elapsed_ms,
                    "error_detail": None,
                }
            else:
                err_detail = None
                if stderr_text.strip():
                    err_detail = stderr_text.strip().splitlines()[-1]
                else:
                    err_detail = f"Process exited with code {proc.returncode}"

                return {
                    "status": "error",
                    "stdout": stdout_text,
                    "stderr": stderr_text,
                    "exit_code": proc.returncode,
                    "execution_time_ms": elapsed_ms,
                    "error_detail": err_detail,
                }

        except subprocess.TimeoutExpired as timeout_err:
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            stdout_text = ""
            if timeout_err.stdout:
                stdout_text = (
                    timeout_err.stdout
                    if isinstance(timeout_err.stdout, str)
                    else timeout_err.stdout.decode("utf-8", errors="replace")
                )[:MAX_OUTPUT_LENGTH]

            return {
                "status": "timeout",
                "stdout": stdout_text,
                "stderr": f"Execution timed out after {timeout_seconds} seconds (infinite loop or high latency detected).",
                "exit_code": 124,
                "execution_time_ms": elapsed_ms,
                "error_detail": f"Time Limit Exceeded ({timeout_seconds}s)",
            }
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            return {
                "status": "error",
                "stdout": "",
                "stderr": f"Sandbox execution failure: {exc}",
                "exit_code": 1,
                "execution_time_ms": elapsed_ms,
                "error_detail": str(exc),
            }

