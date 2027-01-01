# Contributing

Bug reports, ideas and pull requests are welcome. By taking part you agree to the [Code of Conduct](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/blob/main/CODE_OF_CONDUCT.md).

- **Bugs and ideas**: [open an issue](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/issues/new/choose). For security problems, follow [SECURITY.md](https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra/blob/main/SECURITY.md) instead.
- **Small fixes**: open a pull request directly.
- **New constructions or API changes**: open an issue first, so the design can be agreed before you write the code.

Fork the repository, work on a branch, and open the pull request against `main`. The code owner is asked to review it.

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

## Adding a construction

1. Put the code in the subpackage it belongs to: `block_encoding` for new encodings, `operations` for functions that combine them, `arithmetic` for integer circuits. Modules that start with an underscore are internal.
2. Follow the [qubit order](https://nihar-shah2001.github.io/Quantum_Linear_Algebra/concepts.html#qubit-order): ancillas first, and the most significant bit first. Work qubits must return to |0⟩.
3. Set `alpha`, `ancillas` and `error` exactly, and derive `error` as an upper bound. Do not turn inputs into dense matrices, which limits their size and can lose precision.
4. Check the arguments and raise `TypeError` or `ValueError` with a message that says what is allowed.
5. Export the function from its subpackage and from `qla`.

## Documentation

Everything is documented, including internal functions and tests. Docstrings use the Google style, and CI checks that they describe what is returned and raised. Every public function also needs:

- a docstring that lists its arguments, its errors and an example, and cites the paper it follows
- an entry in `docs/api.md`
- a section in the matching guide under `docs/guide/`, with any limits stated plainly


The site is built from `docs/` and the docstrings. Building it runs every example, and warnings are errors:

```sh
pip install -e ".[docs]"
sphinx-build -W -b html docs docs/_build/html      # then open docs/_build/html/index.html
sphinx-build -W -b doctest docs docs/_build/doctest
sphinx-build -b linkcheck docs docs/_build/linkcheck   # optional, needs the network
```

Record anything a user would notice in `CHANGELOG.md`.

## Releasing

For maintainers. Before the first release, add a [pending trusted publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) on PyPI with project `qlinalg`, owner `Nihar-Shah2001`, repository `Quantum_Linear_Algebra`, workflow `release.yml` and environment `pypi`.

1. In a pull request, set the new `version` in `pyproject.toml` and rename `[Unreleased]` in `CHANGELOG.md` to that version and date.
2. After it is merged, tag `main` and push the tag:

   ```sh
   git switch main && git pull
   git tag -m "qlinalg 0.1.0" v0.1.0 && git push origin v0.1.0
   ```

The release workflow then publishes to PyPI and creates a GitHub release. A version on PyPI can never be replaced, only followed by a new one.
