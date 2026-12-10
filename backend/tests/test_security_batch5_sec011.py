"""Security Batch 5 (SEC-011): Code Runner Restriction Bypass Regression Tests.

Independently verifies Python AST validation and JavaScript lexical/structural
validation against multi-import bypasses, aliases, multiline statements, nested
expressions, dynamic imports/require, comment/whitespace tricks, and obfuscation,
while preserving legitimate student exercises and ensuring validation failures
never award task completion or CUI/mastery evidence.
"""

import pytest

from app.models.curriculum import Concept, CurriculumDay, CurriculumWeek, DayTask, StudentTaskAttempt
from app.models.understanding import ConceptUnderstandingRecord, UnderstandingAttemptHistory
from app.models.user import User
from app.services import auth_service
from app.services.code_runner_service import run_sandboxed_code, validate_code_safety


# ============================================================================
# 1. PYTHON AST VALIDATION & BYPASS PREVENTION
# ============================================================================


@pytest.mark.parametrize(
    "payload",
    [
        # Multiple prohibited imports after harmless imports
        "import json\nimport os\nprint(os.name)",
        "import math, subprocess",
        "import json, socket as sock",
        # Import aliases and relative/dotted imports
        "import os as operating_system",
        "from subprocess import Popen as run_proc",
        "from os.path import join",
        "from . import os",
        # Multiline imports
        "from os import (\n    path,\n    system,\n)",
        # Nested / comprehension / lambda expressions
        "def helper():\n    import shutil\n    return shutil",
        "res = (lambda: __import__('os'))()",
        "fns = [eval]\nfns[0]('1 + 1')",
        "runner = exec\nrunner('print(1)')",
        # Dynamic / introspection escape paths
        "import importlib\nimportlib.import_module('os')",
        "import runpy",
        "().__class__.__base__.__subclasses__()",
        "getattr(object, '__sub' + 'classes__')()",
        "getattr(object, '__subclasses__')()",
        "g = globals()['__builtins__']",
        # Comments, whitespace, encoding cookie & Unicode normalization tricks
        "# harmless comment\nimport   \tos",
        "# -*- coding: raw_unicode_escape -*-\nprint(1)",
        "import ｏｓ",
        "print('hello')\x00import os",
    ],
)
def test_python_blocks_bypass_vectors(payload: str):
    is_safe, err = validate_code_safety(payload, language="python")
    assert is_safe is False, f"Expected Python payload to be rejected: {payload!r}"
    assert err is not None and "Security Violation" in err

    res = run_sandboxed_code(payload, language="python")
    assert res["status"] == "security_violation"
    assert res["exit_code"] == 1


@pytest.mark.parametrize(
    "safe_code,expected_substr",
    [
        ("import json\nimport math\nprint(json.dumps({'v': int(math.sqrt(25))}))", '"v": 5'),
        ("import csv, io\nfrom collections import Counter\nprint(Counter('aab')['a'])", "2"),
        ("stages = ['parse', 'compile', 'run']\nprint(','.join(stages))", "parse,compile,run"),
        (
            "class DemoError(Exception):\n    pass\ntry:\n    raise DemoError('oops')\nexcept DemoError as e:\n    print(e.__class__.__name__)",
            "DemoError",
        ),
    ],
)
def test_python_preserves_legitimate_exercises(safe_code: str, expected_substr: str):
    is_safe, err = validate_code_safety(safe_code, language="python")
    assert is_safe is True, f"Legitimate Python code falsely rejected: {err}"
    res = run_sandboxed_code(safe_code, language="python")
    assert res["status"] == "success", res
    assert expected_substr in res["stdout"]


# ============================================================================
# 2. JAVASCRIPT / NODE LEXICAL & STRUCTURAL VALIDATION
# ============================================================================


@pytest.mark.parametrize(
    "payload",
    [
        # Original SEC-011 PoC: harmless import/require before prohibited module
        "const a = require('lodash'); const fs = require('fs');",
        "import a from 'lodash'; import cp from 'child_process';",
        "import 'lodash'; import 'fs';",
        # node: built-in specifier bypass
        "const fs = require('node:fs');",
        "import { execSync } from 'node:child_process';",
        "import('node:os').then(console.log);",
        # Import/require aliases and indirect passing
        "const r = require; r('fs');",
        "[require][0]('child_process');",
        "((fn) => fn('net'))(require);",
        "const m = require('module');",
        "import { createRequire } from 'node:module';",
        "const p = process; console.log(p);",
        "process['mainModule'].require('fs');",
        "process.getBuiltinModule('fs');",
        "module.require('fs');",
        # Multiline ESM & CommonJS imports
        "import {\n  readFileSync,\n  writeFileSync\n} from 'fs';",
        "export { execSync as run } from 'child_process';",
        "const cp = require(\n  'child_process'\n);",
        # Nested / template-interpolation / callback expressions
        "const out = `${require('fs')}`;",
        "function probe() { if (true) { return require('net'); } }",
        "Promise.resolve().then(() => import('fs'));",
        # Dynamic require/import and code generation sinks
        "const name = 'f' + 's'; require(name);",
        "require('f' + 's');",
        "require(`fs`);",
        "const x = 's'; require(`f${x}`);",
        "import('fs');",
        "const dyn = 'net'; import(dyn);",
        "require('/etc/passwd');",
        "import 'file:///etc/passwd';",
        "(0, eval)('1 + 1');",
        "const fn = new Function('return 1');",
        "[].filter.constructor('return process')();",
        "globalThis['process'].exit(1);",
        # Comments, whitespace, hex/unicode escapes, malformed/obfuscated syntax
        "const a = require(/* benign */ 'lodash'); const b = require(/* escape */ 'fs');",
        "import /* comment */ 'child_process';",
        "const r = requ\\u0069re('fs');",
        "\\u0069mport 'fs';",
        "require('\\x66\\x73');",
        "require('\\u0066s');",
        "require('\\u{66}s');",
        "/* unterminated comment bypass ",
        "const s = 'unterminated;\nrequire('fs');",
        "console.log(1);\x00require('fs');",
    ],
)
def test_javascript_blocks_bypass_vectors(payload: str):
    is_safe, err = validate_code_safety(payload, language="javascript")
    assert is_safe is False, f"Expected JS payload to be rejected: {payload!r}"
    assert err is not None and "Security Violation" in err

    res = run_sandboxed_code(payload, language="javascript")
    assert res["status"] == "security_violation"
    assert res["exit_code"] == 1


@pytest.mark.parametrize(
    "safe_code,expected_substr",
    [
        (
            "// Regex & division handling\nconst pat = /fs|require/;\nconst ratio = 20 / 4;\nconsole.log(`ratio=${ratio},match=${pat.test('ok')}`);",
            "ratio=5,match=false",
        ),
        (
            "const name = \"require('fs')\";\n// require('child_process') inside comment only\nconsole.log(`safe:${name.length}`);",
            "safe:13",
        ),
        (
            "const port = process.env.PORT || 3000;\nconsole.log('PORT=' + port);",
            "PORT=3000",
        ),
        (
            "const obj = { label: 'hello' };\nconsole.log(obj.label === 'hello' ? 'ok' : 'no');",
            "ok",
        ),
    ],
)
def test_javascript_preserves_legitimate_exercises(safe_code: str, expected_substr: str):
    is_safe, err = validate_code_safety(safe_code, language="javascript")
    assert is_safe is True, f"Legitimate JS code falsely rejected: {err}"
    res = run_sandboxed_code(safe_code, language="javascript")
    assert res["status"] == "success", res
    assert expected_substr in res["stdout"]


# ============================================================================
# 3. GRADE ENDPOINT: NO COMPLETION OR CUI EVIDENCE ON VALIDATION FAILURE
# ============================================================================


@pytest.mark.parametrize(
    "lang,bad_code",
    [
        ("python", "import json\nimport os\nprint('Target Output')"),
        ("javascript", "const ok = require('lodash'); const fs = require('fs'); console.log('Target Output');"),
        ("javascript", "require('\\x66\\x73'); console.log('Target Output');"),
    ],
)
def test_sec011_validation_failure_never_awards_completion_or_cui(
    client, db_session, lang: str, bad_code: str
):
    student = User(
        email=f"sec011_{lang}_{abs(hash(bad_code)) % 100000}@example.com",
        hashed_password=auth_service.hash_password("SecurePass123!"),
        full_name="SEC011 Student",
        role="student",
        college_id=1,
        consent_given=True,
        is_active=True,
    )
    db_session.add(student)
    db_session.flush()

    week = CurriculumWeek(domain_id=3, week_number=1, title="Week 1", goal="Goal", status="published")
    db_session.add(week)
    db_session.flush()
    day = CurriculumDay(week_id=week.id, day_number=1, title="Day 1", goal="Goal", status="published")
    db_session.add(day)
    db_session.flush()
    concept = Concept(
        id=f"sec011_concept_{lang}_{abs(hash(bad_code)) % 100000}",
        day_id=day.id,
        title="Sandbox Safety",
        tier="essential",
        status="published",
    )
    db_session.add(concept)
    db_session.flush()

    task = DayTask(
        day_id=day.id,
        task_key=f"sec011_task_{lang}_{abs(hash(bad_code)) % 100000}",
        task_type="write_code",
        title="SEC011 Task",
        statement="Print Target Output cleanly.",
        requires_concepts=[concept.id],
        verification_criteria="Prints Target Output",
        reference_solution="print('Target Output')" if lang == "python" else "console.log('Target Output');",
        starter_code="# starter" if lang == "python" else "// starter",
        expected_output="Target Output",
        order_index=1,
    )
    db_session.add(task)
    db_session.commit()

    token = auth_service.create_access_token(subject=student.id)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. /run returns security_violation
    run_res = client.post(
        f"/curriculum/tasks/{task.id}/run",
        json={"code": bad_code, "language": lang},
        headers=headers,
    )
    assert run_res.status_code == 200
    assert run_res.json()["status"] == "security_violation"

    # 2. /grade rejects execution, records failed attempt, and records ZERO CUI/mastery evidence
    grade_res = client.post(
        f"/curriculum/tasks/{task.id}/grade",
        json={"code": bad_code, "language": lang},
        headers=headers,
    )
    assert grade_res.status_code == 200
    grade_data = grade_res.json()
    assert grade_data["status"] == "security_violation"
    assert grade_data["passed"] is False
    assert grade_data["score"] == 0.0

    attempt = (
        db_session.query(StudentTaskAttempt)
        .filter_by(user_id=student.id, task_id=task.id)
        .first()
    )
    assert attempt is not None
    assert attempt.self_check_passed is False
    assert (attempt.auto_grade_score or 0.0) == 0.0

    assert (
        db_session.query(ConceptUnderstandingRecord)
        .filter_by(user_id=student.id, concept_id=concept.id)
        .count()
        == 0
    )
    assert (
        db_session.query(UnderstandingAttemptHistory)
        .filter_by(user_id=student.id, concept_id=concept.id)
        .count()
        == 0
    )
