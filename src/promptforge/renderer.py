"""Prompt rendering helpers."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from jinja2 import StrictUndefined
from jinja2.sandbox import SandboxedEnvironment

from .models import PromptSpec


def load_prompt(path: Path) -> PromptSpec:
    """Load a prompt template from a file."""
    template = path.read_text(encoding="utf-8")
    return PromptSpec(name=path.stem, template=template, source=path)


def render_prompt(spec: PromptSpec, variables: dict[str, Any]) -> str:
    """Render a prompt with strict variable checking.

    StrictUndefined is intentional: prompt tests should fail loudly when a fixture
    forgets a variable instead of silently shipping broken placeholders.
    """
    env = SandboxedEnvironment(undefined=StrictUndefined, autoescape=False)
    template = env.from_string(spec.template)
    return template.render(**variables)
