from __future__ import annotations

import pytest
from jinja2 import UndefinedError

from promptforge.models import PromptSpec
from promptforge.renderer import render_prompt


def test_render_prompt_with_variables() -> None:
    rendered = render_prompt(PromptSpec(name="demo", template="Hello {{ name }}"), {"name": "Bos"})

    assert rendered == "Hello Bos"


def test_render_prompt_uses_strict_undefined() -> None:
    with pytest.raises(UndefinedError):
        render_prompt(PromptSpec(name="demo", template="Hello {{ missing }}"), {})
