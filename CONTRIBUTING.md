# Contributing

Thanks for improving PromptForge.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
mypy src
```

## Adding Assertions

1. Add the assertion type to `AssertionKind` in `src/promptforge/models.py`.
2. Implement the behavior in `src/promptforge/assertions.py`.
3. Add passing and failing tests in `tests/test_assertions.py`.
4. Document it in `README.md`.

## Adding Model Adapters

PromptForge is offline-first. Live model adapters should be optional and must not require API keys for the default test suite.

## Security

Do not commit API keys, transcripts containing secrets, or real customer data. Tests should use synthetic fixtures.
