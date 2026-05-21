from __future__ import annotations

from pathlib import Path

import pytest

from promptforge.loader import load_suite


def test_load_suite_resolves_prompt_relative_to_suite(tmp_path: Path) -> None:
    (tmp_path / "prompts").mkdir()
    (tmp_path / "prompts" / "demo.md").write_text("Hello {{ name }}", encoding="utf-8")
    suite = tmp_path / "suite.yml"
    suite.write_text(
        """
prompt: prompts/demo.md
cases:
  - name: demo
    variables: {name: Rose}
    mock_output: hello
    expected:
      - type: contains
        value: hello
""",
        encoding="utf-8",
    )

    name, spec = load_suite(suite)

    assert name == "demo"
    assert spec.prompt_path == (tmp_path / "prompts" / "demo.md").resolve()
    assert spec.cases[0].name == "demo"


def test_load_suite_requires_mapping(tmp_path: Path) -> None:
    suite = tmp_path / "bad.yml"
    suite.write_text("- nope", encoding="utf-8")

    with pytest.raises(ValueError, match="mapping"):
        load_suite(suite)


def test_load_suite_requires_prompt(tmp_path: Path) -> None:
    suite = tmp_path / "bad.yml"
    suite.write_text("cases: []", encoding="utf-8")

    with pytest.raises(ValueError, match="prompt"):
        load_suite(suite)
