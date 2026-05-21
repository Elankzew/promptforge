# PromptForge

[![CI](https://github.com/Elankzew/promptforge/actions/workflows/ci.yml/badge.svg)](https://github.com/Elankzew/promptforge/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> Offline prompt evaluation toolkit: fixtures, assertions, scoring, and CI for AI prompts.

PromptForge treats prompts like code. Put a prompt template in Git, write deterministic fixtures for the behavior you expect, and fail CI when a prompt regression breaks your contract.

It is intentionally offline-first. You can test structure, safety constraints, JSON shape, routing decisions, and wording rules without burning model credits or depending on flaky live LLM calls.

## Why

Most AI apps ship prompt changes with no regression safety. A small edit can break JSON output, drop a required disclaimer, or route users to the wrong workflow.

PromptForge gives you a lightweight loop:

```text
prompt template + eval YAML + mocked output -> assertions -> score/report -> CI gate
```

Use it for:

- AI support triage prompts that must return strict JSON.
- Agent system prompts that must avoid leaking secrets or unsafe actions.
- Classification/routing prompts that must keep stable labels.
- Prompt refactors where you want CI to catch accidental behavior drift.

## Install

```bash
pip install git+https://github.com/Elankzew/promptforge
```

Python 3.10 or newer.

## Quick Start

Create a prompt template:

```md
You are a support triage assistant.
Classify this ticket into one of: billing, bug, account, feedback.
Return strict JSON with keys: category, priority, summary.

Ticket:
{{ ticket }}
```

Create an eval suite:

```yaml
prompt: support_triage.prompt.md
cases:
  - name: classifies refund request
    tags: [billing, json]
    variables:
      ticket: "I was charged twice and need a refund."
    mock_output: '{"category":"billing","priority":"medium","summary":"Customer needs a refund."}'
    expected:
      - type: json_valid
      - type: json_path_equals
        path: $.category
        value: billing
      - type: contains
        value: refund
        case_sensitive: false
```

Run it:

```bash
promptforge run examples/support_triage.eval.yml
```

JSON report for automation:

```bash
promptforge run examples/support_triage.eval.yml --json
```

Render a prompt by itself:

```bash
promptforge render examples/support_triage.prompt.md \
  --vars '{"ticket":"CSV export fails with a 500 error"}'
```

## Assertion Types

| Type | Purpose |
|---|---|
| `contains` | Output includes expected text |
| `not_contains` | Output excludes unsafe or forbidden text |
| `regex` | Output matches a regular expression |
| `starts_with` | Output starts with a prefix |
| `ends_with` | Output ends with a suffix |
| `max_length` | Output stays below a length limit |
| `min_length` | Output has enough detail |
| `json_valid` | Output parses as JSON |
| `json_path_equals` | JSON path such as `$.category` equals a value |

## CLI

```bash
# Run every case
promptforge run examples/support_triage.eval.yml

# Only run tagged cases
promptforge run examples/support_triage.eval.yml --tag billing

# Machine-readable report
promptforge run examples/support_triage.eval.yml --json

# Render a template without running assertions
promptforge render examples/support_triage.prompt.md --vars '{"ticket":"refund please"}'
```

Exit code is `0` when every case passes and `1` when any case fails, so it works cleanly in CI.

## Programmatic Use

```python
from pathlib import Path
from promptforge import run_suite

report = run_suite(Path("examples/support_triage.eval.yml"))
if not report.passed:
    for result in report.results:
        if not result.passed:
            print(result.name, "failed")
```

## Project Philosophy

- **Deterministic first.** Mocked outputs keep prompt contracts testable without API keys.
- **Small surface area.** YAML fixtures, Jinja templates, Pydantic models, no hidden services.
- **CI-native.** Non-zero exit on failure, JSON output, and GitHub Actions included.
- **Model adapters later.** Live OpenAI/Anthropic/Ollama adapters can be added without changing the assertion engine.

## Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
mypy src
```

## Roadmap

- Live model adapter interface with record/replay mode.
- Snapshot testing for full rendered prompts.
- Built-in safety policy assertions.
- HTML report export.
- GitHub PR comment summary.

## Disclaimer

PromptForge validates deterministic contracts. It cannot prove that an AI system is safe or correct in every context. Use it as a regression guard, not as a substitute for human review or production monitoring.

## License

MIT - see [LICENSE](LICENSE).
