# Contributing

## Setup

```sh
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
```

## Checks

CI runs the same commands, and all of them must pass:

```sh
pre-commit run --all-files                  # ruff, mypy, zizmor and file hygiene
pytest --cov -n auto                        # tests, docstring examples, README, examples/
```

- **Lint and format**: every ruff rule is on, except the few listed with a reason in `pyproject.toml`.
- **Types**: mypy in strict mode, for the tests and examples too.
- **Tests**: any warning is an error, and line and branch coverage must be 100%.
- **Suppressions**: silence a single line with the specific code (`# noqa: XXX`, `# type: ignore[xxx]`), never a whole file.

## Writing tests

Coverage only shows that a line ran. Check every construction numerically against an independent classical calculation, as the helpers in `tests/helpers.py` do:

- Compare the full encoded matrix, including `alpha`, and check that `error` and `ancillas` are right.
- For arithmetic circuits, try every input for small sizes and check every register, including that work qubits return to |0⟩.
- For a bug fix, add a test that fails without the fix.

Record anything a user would notice in `CHANGELOG.md`.
