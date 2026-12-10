# OpportunityAI Main — Security Batch 5: SEC-011 Remediation Report

**Finding Remediated:** `SEC-011` (Code Runner Restriction Bypass)  
**Scope:** `D:\Opportunity` (Main workspace only; `SEC-010`, `SEC-012`–`SEC-016` intentionally untouched; migration `025` not applied)  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  

---

## 1. Root Causes Identified

In [`backend/app/services/code_runner_service.py`](file:///D:/Opportunity/backend/app/services/code_runner_service.py) (`validate_code_safety`):

1. **JavaScript Single-Match Regex Bypass (`SEC-011` Primary Defect):**
   - `re.search(r"require\s*\(...\)", code)` and `re.search(r"(?:import\s+.*?\s+from\s+|import\s*\()\s*['\"]([^'\"]+)['\"]", code)` inspected only the **first** match in submitted code. Placing any benign `require('lodash')` or `import x from 'lodash'` before `require('fs')` / `import cp from 'child_process'` bypassed `FORBIDDEN_JS_MODULES`.
   - The regexes also missed backtick specifiers (``require(`fs`)``), side-effect ESM imports (`import 'fs'`), `export ... from 'fs'`, `node:` built-in prefixes (`require('node:fs')`), dynamic expressions (`require('f'+'s')`, `require(var)`), `require` / `process` aliasing (`const r = require`), comment interruptions (`require(/* x */ 'fs')`), Unicode/hex escapes (`\x66\x73`, `requ\u0069re`), and dynamic code execution sinks (`eval`, `new Function`, `.constructor`, `createRequire`, `process.getBuiltinModule`, `process.mainModule`).
2. **Python AST Validation Gaps:**
   - Checked `ast.Call` only on bare `ast.Name` calls (`eval`, `exec`, `compile`, `__import__`), missing callable aliasing (`fns = [eval]; fns[0](...)`), `from . import os` (`node.module is None`), introspection escapes (`().__class__.__base__.__subclasses__()`, `getattr(..., '__sub' + 'classes__')`, `globals()['__builtins__']`), dangerous runtime modules (`runpy`, `pickle`, `inspect`, `gc`, `pathlib`, `ctypes`/`_winapi`, etc.), custom source encoding cookies (`# -*- coding: raw_unicode_escape -*-`), and null bytes.

### Code Execution Route Trace Verified
- `POST /curriculum/tasks/{task_id}/run` -> [`curriculum_service.run_task_code_in_sandbox`](file:///D:/Opportunity/backend/app/services/curriculum_service.py) -> `code_runner_service.run_sandboxed_code()` -> `validate_code_safety()`.
- `POST /curriculum/tasks/{task_id}/grade` -> [`curriculum_service.grade_task_code_submission`](file:///D:/Opportunity/backend/app/services/curriculum_service.py) -> `auto_grader_service.grade_task_submission()` -> `evaluate_function_suite_with_supervisor()` / `run_sandboxed_code()` -> `validate_code_safety()`.
- Validation failures (`is_safe == False`) return `status="security_violation"`, `passed=False`, `score=0.0`, and never call `record_understanding_evidence()` or award mastery/CUI credits.

---

## 2. Files Changed

- [`backend/app/services/code_runner_service.py`](file:///D:/Opportunity/backend/app/services/code_runner_service.py)
  - Expanded `FORBIDDEN_MODULES` (Python), `FORBIDDEN_CALLS`, `FORBIDDEN_PYTHON_NAMES`, `FORBIDDEN_PYTHON_ATTRS`, and `FORBIDDEN_JS_MODULES` / `FORBIDDEN_JS_IDENTIFIERS` / `FORBIDDEN_JS_PROPERTIES`.
  - Replaced regex-based JavaScript checking with a full-source JS lexical tokenizer (`_tokenize_javascript`, `_scan_js_segments`) and whole-stream validator (`_validate_javascript_safety`) handling comments (`//`, `/*...*/`), regex literals vs. division `/`, string/template hex & Unicode escapes, recursive `${...}` template interpolations, multiline ESM/CommonJS `import`/`export ... from`/`require` statements, `node:` prefixes, local path/URL specifiers, aliasing, dynamic specifiers (fail-closed), malformed/unterminated syntax, and `process` restrictions (preserving benign `process.env` reads while blocking control/binding/alias access).
  - Hardened `_validate_python_safety` with null-byte and PEP 263 coding-cookie guards, expanded `ast.walk()` checks over every node (aliases, multiline imports, relative `from . import os`, non-direct `ast.Name` references to builtins/eval/exec/compile/`__import__`, dangerous dunder attributes, `getattr`/`setattr`/`delattr` literal + non-literal attribute guards), while keeping safe educational modules (`json`, `csv`, `io`, `math`, `collections`, `datetime`, `re`, etc.) and normal patterns (`e.__class__.__name__`, plain data strings) intact.
- [`backend/tests/test_security_batch5_sec011.py`](file:///D:/Opportunity/backend/tests/test_security_batch5_sec011.py) *(new — 76 test cases)*

---

## 3. Security Behavior: Before vs. After

| Attack / Edge Case | Before (`SEC-011`) | After (`SEC-011`) |
|---|---|---|
| JS multi-import (`require('lodash'); require('fs');`) | Allowed `(True, None)` (only checked first match) | Rejected `(False, "Security Violation: ...")` |
| JS `node:fs` / `import 'fs'` / multiline / `export ... from` | Missed or bypassed first match | Rejected across entire token stream |
| JS dynamic `require('f'+'s')` / ``require(`${x}`)`` / aliased `const r = require` | Bypassed literal quote regex silently | Rejected fail-closed as dynamic/aliased `require` |
| JS comments, `\x66\x73`, `requ\u0069re`, unterminated strings/comments | Bypassed or ignored | Normalized/checked and fail-closed rejected |
| JS `eval`, `new Function`, `.constructor`, `process.mainModule` | Only `process.(exit\|kill\|abort)` checked | Blocked across all tokens (`process.env` preserved) |
| Python aliased `eval` (`fns = [eval]; fns[0](...)`), `from . import os`, `().__class__.__base__.__subclasses__()`, `getattr(..., dynamic)` | Passed AST check (only checked direct `ast.Call` on bare `Name` and `node.module` in `ImportFrom`) | Blocked in full AST traversal while keeping legitimate stdlib/educational code passing |
| Failed validation on `/grade` | Blocked only when caught | Returns `status="security_violation"`, `passed=False`, `score=0.0`, `self_check_passed=False`, `0` CUI/mastery rows |

---

## 4. Verification & Test Results

### Isolated Security & Regression Pytest Run
- **Command:** `d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch5_sec011.py tests/test_multi_language_sandbox.py tests/test_curriculum_engine_phase6.py tests/test_phase3a_integrity.py tests/test_r14_batch_a_safety.py tests/test_security_batch1.py tests/test_security_batch1a.py tests/test_security_batch2_sec002.py tests/test_security_batch3_sec008.py tests/test_security_batch4_sec009.py tests/test_zero_paid_ai_compliance.py -vv -rs`
- **Result:** **`185 passed, 0 failed, 0 skipped`** (`1` third-party Starlette/httpx deprecation warning) in `39.90s`:
  - `tests/test_security_batch5_sec011.py`: **`76 passed`**
  - `tests/test_multi_language_sandbox.py`: **`26 passed`**
  - `tests/test_curriculum_engine_phase6.py`: **`9 passed`**
  - `tests/test_phase3a_integrity.py`: **`26 passed`**
  - `tests/test_r14_batch_a_safety.py`: **`4 passed`**
  - `tests/test_security_batch1.py`: **`6 passed`**
  - `tests/test_security_batch1a.py`: **`5 passed`**
  - `tests/test_security_batch2_sec002.py`: **`4 passed`**
  - `tests/test_security_batch3_sec008.py`: **`6 passed`**
  - `tests/test_security_batch4_sec009.py`: **`20 passed`**
  - `tests/test_zero_paid_ai_compliance.py`: **`3 passed`**

### Frontend TypeScript Check
- Not required (`0` frontend files modified).

---

## 5. Remaining Bypass Risks & Runtime Boundary Notes

- **Static Validation Is Defense-in-Depth Only:** In highly dynamic languages (Python and JavaScript), runtime mechanisms such as computed dynamic string indexing on non-restricted objects (`const k = "constr" + "uctor"; [][k]`) or dynamic attribute/builtin chains via allowed third-party objects cannot be proven 100% unreachable by source-level static rules alone without breaking legitimate expressions (`arr[i + 1]`). Therefore, the authoritative security boundary in staging/production remains:
  1. `ALLOW_UNSAFE_HOST_EXECUTION=False` (`enforce_safe_host_execution_in_prod` active in `production`/`prod`/`staging`),
  2. Ephemeral Docker containers with `--network none`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--pids-limit`, `--memory`, and `--cpus`, and
  3. Node runtime hardening (`--no-addons --disallow-code-generation-from-strings`) plus scrubbed environment variables (`get_sanitized_env()`).
- **Docker Smoke Test Pending:** As noted in Batch 3 (`SEC-008`), live Docker execution remains unexecuted on this Docker-less Windows host and must be smoke-tested on a Docker-enabled host prior to production rollout.
- **Note on Python `SyntaxError`:** Broken Python syntax still delegates to `python -I` so beginner typos surface as `status="error"` (`SyntaxError`) rather than `security_violation`, because CPython rejects invalid syntax before executing any bytecode (after null-byte and encoding-cookie checks pass).

---

## 6. Database, Git & Pilot Isolation Integrity

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: `88,674,304` bytes *(unchanged)*
  - SHA-256: `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1` *(identical to baseline)*
  - `PRAGMA integrity_check`: `ok`
  - Migration `025` intentionally **not** applied.
- **Git State:** Branch `integration/phase1-phase2-mastery`, HEAD `02fa0a1ec81c4631443a82fbafc91ead3b843f70` *(preserved)*; zero secrets printed or committed.
- **Pilot Workspace & Live Services:** `D:\Opportunity-Pilot`, its DB, and live ports (`8000`, `3000`, `8001`, `3001`) remained untouched.
- **Paid AI / Safety Flags:** `AI_MOCK_MODE=True` and `ALLOW_UNSAFE_HOST_EXECUTION=False` verified active (`test_zero_paid_ai_compliance.py` passed).
