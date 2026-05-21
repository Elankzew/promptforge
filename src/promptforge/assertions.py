"""Assertion engine for deterministic prompt evaluations."""
from __future__ import annotations

import json
import re
from typing import Any

from .models import AssertionResult, AssertionSpec


def _normalise(text: str, *, case_sensitive: bool) -> str:
    return text if case_sensitive else text.lower()


def _json_path(data: Any, path: str) -> Any:
    current = data
    for part in path[2:].split("."):
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            raise KeyError(path)
    return current


def _message(spec: AssertionSpec, default: str) -> str:
    return spec.message or default


def check_assertion(output: str, spec: AssertionSpec) -> AssertionResult:
    """Evaluate one assertion spec against output."""
    kind = spec.type
    value = spec.value

    if kind == "contains":
        needle = str(value)
        passed = _normalise(needle, case_sensitive=spec.case_sensitive) in _normalise(
            output, case_sensitive=spec.case_sensitive
        )
        return AssertionResult(
            passed=passed,
            type=kind,
            message=_message(spec, f"output contains {needle!r}"),
        )

    if kind == "not_contains":
        needle = str(value)
        passed = _normalise(needle, case_sensitive=spec.case_sensitive) not in _normalise(
            output, case_sensitive=spec.case_sensitive
        )
        return AssertionResult(
            passed=passed,
            type=kind,
            message=_message(spec, f"output does not contain {needle!r}"),
        )

    if kind == "regex":
        flags = 0 if spec.case_sensitive else re.IGNORECASE
        passed = re.search(str(value), output, flags=flags) is not None
        return AssertionResult(
            passed=passed,
            type=kind,
            message=_message(spec, f"output matches /{value}/"),
        )

    if kind == "starts_with":
        prefix = str(value)
        passed = _normalise(output, case_sensitive=spec.case_sensitive).startswith(
            _normalise(prefix, case_sensitive=spec.case_sensitive)
        )
        return AssertionResult(
            passed=passed,
            type=kind,
            message=_message(spec, f"output starts with {prefix!r}"),
        )

    if kind == "ends_with":
        suffix = str(value)
        passed = _normalise(output, case_sensitive=spec.case_sensitive).endswith(
            _normalise(suffix, case_sensitive=spec.case_sensitive)
        )
        return AssertionResult(
            passed=passed,
            type=kind,
            message=_message(spec, f"output ends with {suffix!r}"),
        )

    if kind == "max_length":
        limit = int(value or 0)
        return AssertionResult(
            passed=len(output) <= limit,
            type=kind,
            message=_message(spec, f"output length <= {limit}"),
        )

    if kind == "min_length":
        limit = int(value or 0)
        return AssertionResult(
            passed=len(output) >= limit,
            type=kind,
            message=_message(spec, f"output length >= {limit}"),
        )

    if kind == "json_valid":
        try:
            json.loads(output)
        except json.JSONDecodeError:
            passed = False
        else:
            passed = True
        return AssertionResult(
            passed=passed,
            type=kind,
            message=_message(spec, "output is valid JSON"),
        )

    if kind == "json_path_equals":
        try:
            actual = _json_path(json.loads(output), spec.path or "")
        except (json.JSONDecodeError, KeyError):
            passed = False
        else:
            passed = actual == value
        return AssertionResult(
            passed=passed,
            type=kind,
            message=_message(spec, f"{spec.path} equals {value!r}"),
        )

    raise ValueError(f"Unsupported assertion kind: {kind}")


def run_assertions(output: str, specs: list[AssertionSpec]) -> list[AssertionResult]:
    """Run all assertions against output."""
    return [check_assertion(output, spec) for spec in specs]
