"""Command-line interface for PromptForge."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import click
from rich.console import Console
from rich.table import Table

from . import __version__
from .loader import dump_reportable
from .renderer import load_prompt, render_prompt
from .runner import run_suite

_console = Console()


def _render_report(report: Any) -> None:
    table = Table(title=f"PromptForge: {report.prompt_name}", title_style="bold cyan")
    table.add_column("Case", style="cyan")
    table.add_column("Status")
    table.add_column("Assertions", justify="right")
    table.add_column("Tags")

    for result in report.results:
        passed = sum(1 for assertion in result.assertions if assertion.passed)
        total = len(result.assertions)
        style = "bold green" if result.passed else "bold red"
        table.add_row(
            result.name,
            f"[{style}]{result.status.value}[/]",
            f"{passed}/{total}",
            ", ".join(result.tags),
        )
    _console.print(table)
    _console.print(
        f"Score: [bold]{report.score:.0%}[/] "
        f"({report.total - report.failed}/{report.total} passing)"
    )


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(__version__, prog_name="promptforge")
def main() -> None:
    """Offline prompt evaluation toolkit for AI teams."""


@main.command(name="render")
@click.argument("prompt", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--vars", "vars_json", default="{}", help="JSON object passed to the prompt.")
def render_cmd(prompt: Path, vars_json: str) -> None:
    """Render PROMPT with variables and print the result."""
    try:
        variables = json.loads(vars_json)
    except json.JSONDecodeError as exc:
        raise click.ClickException(f"invalid --vars JSON: {exc}") from exc
    if not isinstance(variables, dict):
        raise click.ClickException("--vars must decode to a JSON object")
    click.echo(render_prompt(load_prompt(prompt), variables))


@main.command(name="run")
@click.argument("suite", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--tag", "tags", multiple=True, help="Only run cases with this tag.")
@click.option("--json", "as_json", is_flag=True, help="Emit JSON report.")
def run_cmd(suite: Path, tags: tuple[str, ...], as_json: bool) -> None:
    """Run a PromptForge YAML suite."""
    report = run_suite(suite, tags=set(tags) or None)
    if as_json:
        click.echo(dump_reportable(report.model_dump()))
    else:
        _render_report(report)
    if not report.passed:
        sys.exit(1)


if __name__ == "__main__":  # pragma: no cover
    main()
