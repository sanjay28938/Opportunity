"""Batch I regression tests:
- PSEC-010: empty-stdout code submissions must not auto-pass when expected_output is None.
- PSEC-020: spreadsheet formula-leading titles rejected by CSV validator and import confirm check.
- Bandit B103: code_runner_service uses 0o700/0o600 temp permissions instead of 0o777/0o666.
"""

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from app.services import auto_grader_service, code_runner_service, domain_builder_service


def test_psec010_empty_stdout_does_not_auto_pass_without_expected_output():
    dummy_task = SimpleNamespace(
        id=999999,
        task_key="psec010_probe",
        task_type="write_code",
        statement="",
        starter_code=None,
        expected_output=None,
        verification_criteria="",
    )
    with patch.object(
        auto_grader_service,
        "run_sandboxed_code",
        return_value={
            "status": "success",
            "stdout": "   \n",
            "stderr": "",
            "exit_code": 0,
            "execution_time_ms": 12,
        },
    ):
        res = auto_grader_service.grade_task_submission(
            task=dummy_task,
            student_code="x = 1",
            language="python",
        )
    assert res["passed"] is False
    assert res["status"] == "failed"
    assert res["score"] == 0.0

    with patch.object(
        auto_grader_service,
        "run_sandboxed_code",
        return_value={
            "status": "success",
            "stdout": "42\n",
            "stderr": "",
            "exit_code": 0,
            "execution_time_ms": 12,
        },
    ):
        ok_res = auto_grader_service.grade_task_submission(
            task=dummy_task,
            student_code="print(42)",
            language="python",
        )
    assert ok_res["passed"] is True
    assert ok_res["score"] == 100.0


def test_psec020_formula_leading_titles_rejected():
    for payload in ["=CMD()", "+SUM(1,2)", "-1+1", "@SUM(1)", "  \ufeff=1+1"]:
        assert domain_builder_service._is_formula_leading(payload) is True

    assert domain_builder_service.find_formula_leading_titles(
        [{"week_title": "Normal", "day_title": "Normal", "concept_title": "=HYPERLINK(\"http://evil\")"}]
    ) == "concept_title"

    csv_text = (
        "week,week_title,day,day_title,day_type,concept_title,tier,difficulty,estimated_minutes,visual_needed,prerequisites\n"
        "1,=1+1,1,Day One,learn,Safe Concept,essential,basic,10,no,\n"
    )
    report = domain_builder_service.validate_blueprint_csv(csv_text)
    assert any(err.get("column") == "week_title" for err in report.get("errors", []))


def test_bandit_b103_no_world_writable_temp_modes():
    src = Path(code_runner_service.__file__).read_text(encoding="utf-8")
    assert "0o777" not in src
    assert "0o666" not in src
    assert "0o700" in src
    assert "0o600" in src
