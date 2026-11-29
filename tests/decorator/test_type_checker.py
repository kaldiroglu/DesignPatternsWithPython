"""What a type checker says about the Decorator examples.

A decorator must decorate something: each test that passes `None` as the component expects
mypy to refuse it before the program runs. The vendor's price feed is marked `@final`, so a
subclass of it is refused too, which is why the subclass design cannot reach it and the
decorators can. Each test writes a small module, runs mypy on it, and checks the errors mypy
reports, word for word.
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


def test_a_price_feed_decorator_needs_a_feed(tmp_path: Path, cache: Path) -> None:
    """the price feed: a decorator must decorate something"""
    assert _errors_of("""
        from dev.kaldiroglu.decorator.middleware.classic import RetryingPriceFeed

        RetryingPriceFeed(None, 3)
        """, tmp_path, cache) == [
        'Argument 1 to "RetryingPriceFeed" has incompatible type "None"; expected "PriceFeed"']


def test_a_topping_needs_a_toast(tmp_path: Path, cache: Path) -> None:
    """the toast: a topping must be added to something"""
    assert _errors_of("""
        from dev.kaldiroglu.decorator.toast.solution import Cheese

        Cheese(None)
        """, tmp_path, cache) == [
        'Argument 1 to "Cheese" has incompatible type "None"; expected "Toastable"']


def test_a_border_needs_a_component(tmp_path: Path, cache: Path) -> None:
    """GoF's text view: a decorator must decorate something"""
    assert _errors_of("""
        from dev.kaldiroglu.decorator.gof.visual_solution import BorderDecorator

        BorderDecorator(None)
        """, tmp_path, cache) == [
        'Argument 1 to "BorderDecorator" has incompatible type "None"; '
        'expected "VisualComponent"']


def test_the_vendor_feed_cannot_be_subclassed(tmp_path: Path, cache: Path) -> None:
    """the vendor's feed is final: a subclass of it is refused"""
    assert _errors_of("""
        from dev.kaldiroglu.decorator.middleware.domain import VendorPriceFeed

        class LoggingVendorFeed(VendorPriceFeed):
            pass
        """, tmp_path, cache) == ['Cannot inherit from final class "VendorPriceFeed"']


def test_the_vendor_feed_can_be_decorated(tmp_path: Path, cache: Path) -> None:
    """the vendor's feed is a PriceFeed, so every decorator accepts it"""
    assert _errors_of("""
        from datetime import timedelta

        from dev.kaldiroglu.decorator.middleware.classic import CachingPriceFeed, LoggingPriceFeed
        from dev.kaldiroglu.decorator.middleware.domain import (
            CallLog, VendorPriceFeed, manual_clock)

        feed = CachingPriceFeed(LoggingPriceFeed(VendorPriceFeed(), CallLog()),
                                manual_clock(), timedelta(seconds=60))
        """, tmp_path, cache) == []


def test_a_promotion_is_not_a_topping(tmp_path: Path, cache: Path) -> None:
    """the toast: a promotion cannot be put among the toppings"""
    assert _errors_of("""
        from dev.kaldiroglu.decorator.toast.solution import Promotion, ToastBread, Topping

        toppings: tuple[Topping, ...] = (Promotion(ToastBread(), "student discount", 25),)
        """, tmp_path, cache) == [
        'Incompatible types in assignment (expression has type "tuple[Promotion]", '
        'variable has type "tuple[Topping, ...]")']
