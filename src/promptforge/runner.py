"""Evaluation runner."""
from __future__ import annotations

from pathlib import Path

from .assertions import run_assertions
from .loader import load_suite
from .models import EvalCase, EvalReport, EvalResult, OutputStatus, PromptSpec
from .renderer import load_prompt, render_prompt


def run_eval(prompt: PromptSpec, case: EvalCase) -> EvalResult:
    """Render a prompt and score its mocked output.

    PromptForge intentionally supports offline evaluation first. A mocked output
    is deterministic, cheap, and perfect for regression tests in CI. Real model
    adapters can be layered on top without changing the assertion engine.
    """
    rendered = render_prompt(prompt, case.variables)
    assertions = run_assertions(case.mock_output, case.expected)
    status = OutputStatus.PASS if all(a.passed for a in assertions) else OutputStatus.FAIL
    return EvalResult(
        name=case.name,
        status=status,
        rendered_prompt=rendered,
        output=case.mock_output,
        assertions=assertions,
        tags=case.tags,
    )


def run_suite(path: Path, *, tags: set[str] | None = None) -> EvalReport:
    """Run every case in a suite YAML file."""
    prompt_name, suite = load_suite(path)
    prompt = load_prompt(suite.prompt_path)
    selected = suite.cases
    if tags:
        selected = [case for case in selected if tags.intersection(case.tags)]
    return EvalReport(prompt_name=prompt_name, results=[run_eval(prompt, case) for case in selected])
