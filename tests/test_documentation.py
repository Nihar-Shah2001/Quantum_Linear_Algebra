"""Run the example scripts and the code in the README."""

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


def test_version_matches_the_installed_distribution() -> None:
    """__version__ has a single source, pyproject.toml."""
    assert qla.__version__ == version("qla")
    assert set(qla.__all__) <= set(dir(qla))
