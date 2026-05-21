from __future__ import annotations

from promptforge.assertions import check_assertion, run_assertions
from promptforge.models import AssertionSpec


def test_contains_can_be_case_insensitive() -> None:
    result = check_assertion(
        "Refund approved",
        AssertionSpec(type="contains", value="refund", case_sensitive=False),
    )

    assert result.passed is True


def test_not_contains_fails_when_text_is_present() -> None:
    result = check_assertion("secret token", AssertionSpec(type="not_contains", value="token"))

    assert result.passed is False


def test_regex_assertion() -> None:
    result = check_assertion("ticket-123", AssertionSpec(type="regex", value=r"ticket-\d+"))

    assert result.passed is True


def test_length_assertions() -> None:
    results = run_assertions(
        "hello",
        [
            AssertionSpec(type="min_length", value=3),
            AssertionSpec(type="max_length", value=10),
        ],
    )

    assert [r.passed for r in results] == [True, True]


def test_json_valid_and_path_equals() -> None:
    results = run_assertions(
        '{"category":"bug","nested":{"priority":"high"}}',
        [
            AssertionSpec(type="json_valid"),
            AssertionSpec(type="json_path_equals", path="$.nested.priority", value="high"),
        ],
    )

    assert [r.passed for r in results] == [True, True]


def test_json_path_equals_fails_for_missing_path() -> None:
    result = check_assertion("{}", AssertionSpec(type="json_path_equals", path="$.missing", value=True))

    assert result.passed is False
