from __future__ import annotations

from pathlib import Path

from promptforge.models import AssertionSpec, EvalCase, OutputStatus, PromptSpec
from promptforge.runner import run_eval, run_suite


def test_run_eval_passes_when_all_assertions_pass() -> None:
    result = run_eval(
        PromptSpec(name="triage", template="Classify: {{ ticket }}"),
        EvalCase(
            name="billing",
            variables={"ticket": "refund"},
            mock_output='{"category":"billing"}',
            expected=[
                AssertionSpec(type="json_valid"),
                AssertionSpec(type="json_path_equals", path="$.category", value="billing"),
            ],
        ),
    )

    assert result.status is OutputStatus.PASS
    assert result.rendered_prompt == "Classify: refund"


def test_run_eval_fails_when_any_assertion_fails() -> None:
    result = run_eval(
        PromptSpec(name="triage", template="Classify: {{ ticket }}"),
        EvalCase(
            name="bad",
            variables={"ticket": "refund"},
            mock_output='{"category":"bug"}',
            expected=[AssertionSpec(type="json_path_equals", path="$.category", value="billing")],
        ),
    )

    assert result.status is OutputStatus.FAIL
    assert result.passed is False


def test_run_suite_filters_by_tags(tmp_path: Path) -> None:
    prompt = tmp_path / "demo.prompt.md"
    prompt.write_text("Ticket: {{ ticket }}", encoding="utf-8")
    suite = tmp_path / "demo.eval.yml"
    suite.write_text(
        """
prompt: demo.prompt.md
cases:
  - name: billing
    tags: [billing]
    variables: {ticket: refund}
    mock_output: refund ok
    expected:
      - type: contains
        value: refund
  - name: bug
    tags: [bug]
    variables: {ticket: crash}
    mock_output: crash ok
    expected:
      - type: contains
        value: crash
""",
        encoding="utf-8",
    )

    report = run_suite(suite, tags={"bug"})

    assert report.total == 1
    assert report.results[0].name == "bug"
    assert report.score == 1.0
