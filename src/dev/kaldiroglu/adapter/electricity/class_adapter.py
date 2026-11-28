"""The class adapter: the adapter inherits the adaptee instead of holding one.

This module is complete on its own: its own Target, Adaptee and Client, smaller than the
domain's.

`USTurkishPowerAdapter` inherits from two classes, `USPowerSource` (the adaptee) and
`TurkishPowerSource` (the target). The target is a protocol, so a class does not need to
inherit from it; this one does so that its two roles can be read on its first line. The
order of the bases matters: `USPowerSource` comes first, so its methods come first in the
method resolution order.

The adapter has no adaptee attribute and calls no other object. `turn_on` and `turn_off`
call the `push_switch` and the `is_live` they inherit.

GoF's consequences for a class adapter, and what they mean here:

- it "adapts Adaptee to Target by committing to a concrete Adaptee class", so "a class
  adapter won't work when we want to adapt a class and all its subclasses". This adapter
  adapts `USPowerSource` and nothing else;
- it "lets Adapter override some of Adaptee's behavior, since Adapter is a subclass of
  Adaptee";
- it "introduces only one object, and no additional pointer indirection is needed to get to
  the adaptee".

It is also a `USPowerSource`, so code that expects the adaptee can use it. The object
adapter is not one. Python allows more than one base class, so choosing this form does not
use up the class's only base. The cost that stays is GoF's first one: the adaptee class is
fixed when the adapter class is written.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@runtime_checkable
class TurkishPowerSource(Protocol):
    """The Target: what a Turkish appliance knows how to use."""

    def turn_on(self) -> None: ...

    def turn_off(self) -> None: ...


class USPowerSource:
    """The Adaptee: an American source. One switch turns the power on and off, and
    `is_live` says which. The adapter reuses this class without changing it."""

    def __init__(self) -> None:
        self._live = False

    def push_switch(self) -> None:
        self._live = not self._live
        print(f"    US source: switch pushed -> {'LIVE (110V/60Hz)' if self._live else 'OFF'}")

    @property
    def is_live(self) -> bool:
        return self._live


class USTurkishPowerAdapter(USPowerSource, TurkishPowerSource):
    """The Adapter, as a class adapter: a `USPowerSource` that is also a
    `TurkishPowerSource`."""

    def turn_on(self) -> None:
        if not self.is_live:  # inherited from USPowerSource
            self.push_switch()  # inherited from USPowerSource

    def turn_off(self) -> None:
        if self.is_live:
            self.push_switch()


@dataclass
class TurkishHomeAppliance:
    """The Client: a Turkish appliance. It holds a `TurkishPowerSource` and never learns that
    the power comes from an American source."""

    name: str
    power: TurkishPowerSource

    def start(self) -> None:
        print(f"{self.name} starting")
        self.power.turn_on()

    def stop(self) -> None:
        print(f"{self.name} stopping")
        self.power.turn_off()


def both_roles() -> None:
    """The class adapter as a Turkish source for a mixer, then as an American source."""
    adapter: TurkishPowerSource = USTurkishPowerAdapter()

    mixer = TurkishHomeAppliance("Mixer", adapter)
    mixer.start()
    mixer.stop()

    print()

    # The class adapter is a USPowerSource, so it can be used as one.
    as_us_source = USTurkishPowerAdapter()
    print(f"Used as a raw US source; is_live={as_us_source.is_live}")
    as_us_source.push_switch()
    print(f"after push_switch(); is_live={as_us_source.is_live}")
