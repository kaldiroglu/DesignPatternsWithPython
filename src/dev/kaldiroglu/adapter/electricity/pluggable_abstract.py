"""A pluggable adapter, GoF implementation issue 2 (pluggable adapters), technique (a)
(using abstract operations).

`PowerAdapter` is an abstract base class. Its `turn_on` and `turn_off` are fixed, and they
call the narrow interface, `_deliver` and `_cut`, which are abstract. Each socket gets one
subclass that writes those two methods for its own adaptee. The design taught here is
inheritance, so the base class is an `abc.ABC`.
"""

from abc import ABC, abstractmethod
from typing import final

from dev.kaldiroglu.adapter.electricity.pluggable_common import (
    TurkishHomeAppliance,
    UKPowerSource,
    USPowerSource,
    run_appliance,
)


class PowerAdapter(ABC):
    """The Adapter: a `TurkishPowerSource` whose two operations call the narrow interface."""

    @final
    def turn_on(self) -> None:
        self._deliver()

    @final
    def turn_off(self) -> None:
        self._cut()

    @abstractmethod
    def _deliver(self) -> None:
        """Delivers the power, in the adaptee's own way."""

    @abstractmethod
    def _cut(self) -> None:
        """Cuts the power, in the adaptee's own way."""


class USTurkishPowerAdapter(PowerAdapter):
    """One subclass for the American source."""

    def __init__(self, us_power_source: USPowerSource) -> None:
        print("\nUSTurkishPowerAdapter: Converting from USPowerSource to TurkishPowerSource")
        self._us_power_source = us_power_source

    def _deliver(self) -> None:
        self._us_power_source.push_switch()

    def _cut(self) -> None:
        self._us_power_source.push_switch()


class UKTurkishPowerAdapter(PowerAdapter):
    """One subclass for the British source."""

    def __init__(self, uk_power_source: UKPowerSource) -> None:
        print("\nUKTurkishPowerAdapter: Converting from UKPowerSource to TurkishPowerSource")
        self._uk_power_source = uk_power_source

    def _deliver(self) -> None:
        self._uk_power_source.flip_toggle()

    def _cut(self) -> None:
        self._uk_power_source.flip_toggle()


def iron_on_two_sockets() -> None:
    """A Turkish iron on an American socket, then on a British one: one subclass each."""
    iron = TurkishHomeAppliance("Iron")

    iron.set_power_source(USTurkishPowerAdapter(USPowerSource()))
    run_appliance(iron)

    iron.set_power_source(UKTurkishPowerAdapter(UKPowerSource()))
    run_appliance(iron)
