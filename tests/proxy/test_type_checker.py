"""What a type checker says about the Proxy examples.

A proxy must stand in front of something: passing `None` as the subject of a proxy is
refused by mypy before the program runs. Each test writes a small module, runs mypy on it,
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


def test_a_proxy_must_stand_in_front_of_something(tmp_path: Path, cache: Path) -> None:
    """the Prime Minister's proxy: None is not a PM"""
    assert _errors_of("""
        from dev.kaldiroglu.proxy.pm.pm3 import ProxyPM

        ProxyPM(None)
        """, tmp_path, cache) == [
        'Argument 1 to "ProxyPM" has incompatible type "None"; expected "PM"']


def test_the_proxy_and_the_real_pm_are_both_a_pm(tmp_path: Path, cache: Path) -> None:
    """a proxy may stand in front of the real Prime Minister or of another proxy"""
    assert _errors_of("""
        from dev.kaldiroglu.proxy.pm.pm3 import PM, ProxyPM, RealPM

        pm: PM = ProxyPM(ProxyPM(RealPM()))
        """, tmp_path, cache) == []


def test_the_stage_two_proxy_is_not_a_pm(tmp_path: Path, cache: Path) -> None:
    """stage 2: a citizen built for the Prime Minister cannot be given the stand-in"""
    assert _errors_of("""
        from dev.kaldiroglu.proxy.pm.pm1 import Citizen
        from dev.kaldiroglu.proxy.pm.pm2 import PM, Proxy

        Citizen("Ayse", Proxy(PM()))
        """, tmp_path, cache) == [
        'Argument 2 to "Citizen" has incompatible type "Proxy"; expected "PM"']
