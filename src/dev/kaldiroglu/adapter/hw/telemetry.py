"""Homework 3: two unrelated instruments behind one pluggable adapter class.

A Fahrenheit probe and a kelvin thermometer have different names, different units and no
common base. The clear design is one adapter class for each, and another one for the next
instrument.

`PluggableSensorAdapter` takes the narrow interface, a name and a reading in Celsius, as two
functions instead. This is GoF implementation issue 2 (pluggable adapters), technique (c)
(parameterized adapters). One class adapts every instrument, and a third instrument is two
functions, not a new class. The conversions are written once, in `PluggableSensorAdapter.of`,
where the instrument is known.

What it costs: nothing names the adaptee any more, so no type check can show that the
right conversion went with the right instrument.
"""

from collections.abc import Callable
from typing import Protocol, runtime_checkable


@runtime_checkable
class CelsiusSensor(Protocol):
    """The Target: what the dashboard reads. A name, and a reading in Celsius."""

    @property
    def name(self) -> str: ...

    def read_celsius(self) -> float: ...


class FahrenheitProbe:
    """An Adaptee: an American probe. It reads in Fahrenheit, with its own method names."""

    def __init__(self, label: str, fahrenheit: float) -> None:
        self._label = label
        self._fahrenheit = fahrenheit

    def get_label(self) -> str:
        return self._label

    def current_f(self) -> float:
        return self._fahrenheit

    def set(self, fahrenheit: float) -> None:
        self._fahrenheit = fahrenheit


class KelvinThermometer:
    """A second Adaptee, unrelated to the first: a laboratory instrument that reads in
    kelvin."""

    def __init__(self, serial: str, kelvin: float) -> None:
        self._serial = serial
        self._kelvin = kelvin

    def serial(self) -> str:
        return self._serial

    def kelvin(self) -> float:
        return self._kelvin

    def set_kelvin(self, kelvin: float) -> None:
        self._kelvin = kelvin


class PluggableSensorAdapter:
    """The Adapter: any instrument, used as a `CelsiusSensor`, through two functions."""

    def __init__(self, name_fn: Callable[[], str], celsius_fn: Callable[[], float]) -> None:
        self._name_fn = name_fn
        self._celsius_fn = celsius_fn

    @classmethod
    def of(cls, instrument: FahrenheitProbe | KelvinThermometer) -> PluggableSensorAdapter:
        """The adapter for one of the two instruments, with its conversion."""
        match instrument:
            case FahrenheitProbe() as probe:
                return cls(probe.get_label, lambda: (probe.current_f() - 32) * 5 / 9)
            case KelvinThermometer() as thermometer:
                return cls(thermometer.serial, lambda: thermometer.kelvin() - 273.15)

    @property
    def name(self) -> str:
        return self._name_fn()

    def read_celsius(self) -> float:
        return self._celsius_fn()


def print_dashboard(dashboard: list[CelsiusSensor]) -> None:
    for sensor in dashboard:
        print(f"{sensor.name:<8} {sensor.read_celsius():6.2f} C")


def two_instruments() -> None:
    """Two unrelated instruments on one dashboard, before and after their readings change."""
    probe = FahrenheitProbe("outside", 212)
    lab = KelvinThermometer("K-9", 273.15)

    dashboard: list[CelsiusSensor] = [PluggableSensorAdapter.of(probe),
                                      PluggableSensorAdapter.of(lab)]
    print_dashboard(dashboard)

    # The adapters hold the instruments, so a new reading shows through.
    probe.set(32)
    lab.set_kelvin(373.15)
    print("\nafter the instruments move:")
    print_dashboard(dashboard)

    print("""
Two instruments with nothing in common — different names, different
units, no shared supertype — behind one interface and ONE adapter
class. A third instrument is two lambdas, not a new class.

The price: nothing names the adaptee any more, so no type check
can show that the right conversion went with the right probe.""")
