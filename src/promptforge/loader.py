"""Load PromptForge suite files."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field

from .models import EvalCase
from .renderer import load_prompt


class SuiteSpec(BaseModel):
    """Parsed evaluation suite."""

    prompt_path: Path
    cases: list[EvalCase] = Field(default_factory=list)


def load_suite(path: Path) -> tuple[str, SuiteSpec]:
    """Load a YAML suite and resolve prompt path relative to it."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise ValueError("suite YAML must be a mapping")

    prompt_ref = raw.get("prompt")
    if not prompt_ref:
        raise ValueError("suite must define a 'prompt' file")

    prompt_path = (path.parent / str(prompt_ref)).resolve()
    cases_raw = raw.get("cases", [])
    if not isinstance(cases_raw, list):
        raise ValueError("suite 'cases' must be a list")

    spec = SuiteSpec(
        prompt_path=prompt_path,
        cases=[EvalCase.model_validate(case) for case in cases_raw],
    )
    prompt = load_prompt(prompt_path)
    return prompt.name, spec


def dump_reportable(data: Any) -> str:
    """Serialize data as stable JSON for CLI output."""
    import json

    return json.dumps(data, indent=2, sort_keys=True, default=str)
