"""Run the example scripts and the code in the README."""

import inspect
import re
import runpy
from importlib.metadata import version
from pathlib import Path

import pytest

import qla

ROOT = Path(__file__).parent.parent
EXAMPLES = sorted((ROOT / "examples").glob("*.py"))


def test_examples_are_found() -> None:
    """Guard against the parametrised test below silently collecting nothing."""
    assert EXAMPLES


@pytest.mark.parametrize("script", EXAMPLES, ids=lambda path: path.stem)
def test_example_runs(
    script: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each example checks its own result and saves a diagram."""
    monkeypatch.chdir(tmp_path)
    runpy.run_path(str(script), run_name="__main__")
    assert list(tmp_path.glob("*.png"))


def test_readme_code_runs() -> None:
    """The quick start works as written."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```python\n(.*?)```", readme, flags=re.DOTALL)
    assert blocks
    for block in blocks:
        exec(compile(block, "README.md", "exec"), {})  # noqa: S102


def test_every_public_name_is_in_the_api_reference() -> None:
    """A new public function cannot be left out of the documentation."""
    reference = (ROOT / "docs" / "api.md").read_text(encoding="utf-8")
    documented = re.findall(
        r"auto(?:class|function):: qla\.(\w+)$", reference, re.MULTILINE
    )
    assert sorted(documented) == sorted(qla.__all__)


@pytest.mark.parametrize("name", qla.__all__)
def test_every_public_docstring_is_complete(name: str) -> None:
    """Users can rely on every docstring listing inputs, errors and an example."""
    docstring = inspect.getdoc(getattr(qla, name)) or ""
    inputs = "Attributes:" if inspect.isclass(getattr(qla, name)) else "Args:"
    for section in (inputs, "Raises:", "Example:"):
        assert f"\n{section}\n" in docstring, section


def test_every_example_is_on_the_examples_page() -> None:
    """A new example script cannot be left out of the documentation."""
    page = (ROOT / "docs" / "examples.md").read_text(encoding="utf-8")
    shown = re.findall(r"{literalinclude} \.\./examples/(\S+)", page)
    assert sorted(shown) == [path.name for path in EXAMPLES]


def test_version_matches_the_installed_distribution() -> None:
    """__version__ has a single source, pyproject.toml."""
    assert qla.__version__ == version("qlinalg")
    assert set(qla.__all__) <= set(dir(qla))
