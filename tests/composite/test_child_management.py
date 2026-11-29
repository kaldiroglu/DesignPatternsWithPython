"""What a type checker says about adding a child to a leaf, on each side of GoF
implementation issue 4 (declaring the child management operations), p. 167.

On the safe side (the bill of materials, the shapes, the file system) a leaf has no `add`,
so mypy refuses the call before the program runs. On the transparent side (GoF's graphics
and equipment, the survey form) the leaf has an `add` that fails when it runs, and mypy
accepts the call. Each test writes a small module that makes the call, runs mypy on it,
and checks the errors mypy reports, word for word.
"""

import re
import textwrap
from pathlib import Path

import pytest
from mypy import api
from printed import SRC

_ERROR = re.compile(r"^[^:]+:\d+: error: (.*)$")


@pytest.fixture(scope="module")
def cache(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """One mypy cache for the module, so the checks after the first reuse it."""
    return tmp_path_factory.mktemp("mypy-cache")


@pytest.fixture(autouse=True)
def source_path(monkeypatch: pytest.MonkeyPatch) -> None:
    """mypy finds the course's code through MYPYPATH, set to src/ for each test."""
    monkeypatch.setenv("MYPYPATH", str(SRC))


def _errors_of(source: str, folder: Path, cache: Path) -> list[str]:
    """Runs mypy on `source` and returns each error message, without the file name, the
    line number and the error code."""
    module = folder / "snippet.py"
    module.write_text(textwrap.dedent(source), encoding="utf-8")
    report, errors, _ = api.run([
        str(module),
        "--cache-dir", str(cache),
        "--no-site-packages",
        "--explicit-package-bases",
        "--hide-error-codes",
        "--no-error-summary",
        "--no-color-output",
    ])
    assert not errors, errors
    found = [_ERROR.match(line) for line in report.splitlines()]
    return [match.group(1) for match in found if match]


def test_a_part_cannot_be_given_a_line(tmp_path: Path, cache: Path) -> None:
    """the bill of materials: `add` is on `Assembly` only"""
    assert _errors_of("""
        from dev.kaldiroglu.composite.bom.product_catalog import city_bicycle

        catalog = city_bicycle()
        catalog.spoke.add(catalog.hub)
        """, tmp_path, cache) == ['"Part" has no attribute "add"']


def test_a_circle_cannot_be_given_children(tmp_path: Path, cache: Path) -> None:
    """the shapes: what the graphic-safety run says about `add_graphic`"""
    assert _errors_of("""
        from dev.kaldiroglu.composite.graphic.shapes import Circle

        Circle("c", "Red").add_graphic(Circle("d", "Blue"))
        """, tmp_path, cache) == ['"Circle" has no attribute "add_graphic"']


def test_a_file_cannot_be_given_children(tmp_path: Path, cache: Path) -> None:
    """the file system: `add` is on `Directory` only"""
    assert _errors_of("""
        from dev.kaldiroglu.composite.file_system.elements import File

        File("a.txt", None).add(File("b.txt", None))
        """, tmp_path, cache) == ['"File" has no attribute "add"']


def test_a_question_takes_a_child_without_complaint(tmp_path: Path, cache: Path) -> None:
    """the survey form: what the hw-survey-form run says, that the checker accepts the line
    which fails when it runs"""
    assert _errors_of("""
        from dev.kaldiroglu.composite.hw.survey_form import Question

        Question("Name", False).add(Question("Nested", False))
        """, tmp_path, cache) == []


def test_gof_leaves_take_children_without_complaint(tmp_path: Path, cache: Path) -> None:
    """GoF's graphics and equipment: the leaves inherit an `add` that fails when it runs"""
    assert _errors_of("""
        from dev.kaldiroglu.composite.gof.equipment import Card, FloppyDisk
        from dev.kaldiroglu.composite.gof.graphics import Line, Text

        Text("a lone leaf").add(Line(1))
        Card("Ethernet").add(FloppyDisk("3.5in Floppy"))
        """, tmp_path, cache) == []
