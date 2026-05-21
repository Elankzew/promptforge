"""Data models used by PromptForge."""
from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

AssertionKind = Literal[
    "contains",
    "not_contains",
    "regex",
    "starts_with",
    "ends_with",
    "max_length",
    "min_length",
    "json_valid",
    "json_path_equals",
]


class OutputStatus(str, Enum):
    """Outcome status for a single eval case."""

    PASS = "pass"
    FAIL = "fail"


class PromptSpec(BaseModel):
    """A Jinja prompt template loaded from disk."""

    name: str
    template: str
    source: Path | None = None


class AssertionSpec(BaseModel):
    """Declarative expectation against a rendered model output."""

    type: AssertionKind
    value: str | int | float | bool | None = None
    path: str | None = None
    message: str | None = None
    case_sensitive: bool = True

    @field_validator("path")
    @classmethod
    def validate_path(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith("$."):
            raise ValueError("json_path_equals path must start with '$.'")
        return value


class EvalCase(BaseModel):
    """One prompt evaluation fixture."""

    name: str
    variables: dict[str, Any] = Field(default_factory=dict)
    expected: list[AssertionSpec] = Field(default_factory=list)
    mock_output: str = ""
    tags: list[str] = Field(default_factory=list)


class AssertionResult(BaseModel):
    """Result of a single assertion."""

    passed: bool
    type: AssertionKind
    message: str


class EvalResult(BaseModel):
    """Full result for a single fixture."""

    name: str
    status: OutputStatus
    rendered_prompt: str
    output: str
    assertions: list[AssertionResult]
    tags: list[str] = Field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.status is OutputStatus.PASS


class EvalReport(BaseModel):
    """Aggregated suite result."""

    prompt_name: str
    results: list[EvalResult]

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.results)

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def failed(self) -> int:
        return sum(1 for r in self.results if not r.passed)

    @property
    def score(self) -> float:
        if not self.results:
            return 0.0
        return (self.total - self.failed) / self.total
