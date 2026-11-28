"""What the three pluggable adapters share: a smaller Target, the appliance, and three
foreign sockets that have nothing in common.

GoF implementation issue 2 (pluggable adapters) starts the same way for all three
techniques: find a "narrow" interface for the adaptee, "the smallest subset of operations
that lets us do the adaptation". Here it is two operations, deliver the power and cut it.
Each socket does both with a single call of its own: `push_switch`, `flip_toggle` or
`hakuna_matata`.
"""

from typing import Protocol, runtime_checkable


@runtime_checkable
class TurkishPowerSource(Protocol):
    """The Target: the appliance knows only how to turn a Turkish source on and off."""

    def turn_on(self) -> None: ...

    def turn_off(self) -> None: ...


class TurkishHomeAppliance:
    """The Client: a Turkish appliance that knows only `TurkishPowerSource`."""

    _power_source: TurkishPowerSource

    def __init__(self, name: str) -> None:
        self.name = name

    def set_power_source(self, power_source: TurkishPowerSource) -> None:
        self._power_source = power_source

    def start(self) -> None:
        print(f"TurkishHomeAppliance {self.name} is starting!")
        self._power_source.turn_on()

    def stop(self) -> None:
        print(f"TurkishHomeAppliance {self.name} stopping!")
        self._power_source.turn_off()


class USPowerSource:
    """An Adaptee: an American source, with `push_switch`."""

    def push_switch(self) -> None:
        print("US source: switch pushed (110V / 60Hz)")


class UKPowerSource:
    """An Adaptee: a British source, with a different method, `flip_toggle`."""

    def flip_toggle(self) -> None:
        print("UK source: toggle flipped (230V / 50Hz)")


class KenyaPowerSource:
    """An Adaptee: a Kenyan source, with a third method, `hakuna_matata`."""

    def hakuna_matata(self) -> None:
        print("Kenyan source: switch is pushed in a hakuna matata way :)")


def run_appliance(appliance: TurkishHomeAppliance) -> None:
    """Starts the appliance and stops it, with a heading before each."""
    print("\n*** Starting ***")
    appliance.start()
    print("\n*** Stopping ***")
    appliance.stop()
