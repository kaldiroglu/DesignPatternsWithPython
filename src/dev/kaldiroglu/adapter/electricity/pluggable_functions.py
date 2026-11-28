"""A pluggable adapter, GoF implementation issue 2 (pluggable adapters), technique (c)
(parameterized adapters).

GoF: "The usual way to support pluggable adapters in Smalltalk is to parameterize an
adapter with one or more blocks." In Python the blocks are functions. `PluggablePowerAdapter`
takes two of them, one for turning the power on and one for turning it off, so the
American, British and Kenyan sockets need no class each: a bound method such as
`us.push_switch` is the whole adaptation.

Each socket here has one toggle, so both functions may be the same method. The `_on` field
keeps the meaning of the two operations: a second `turn_on` does not turn the power off.

What it costs: nothing names the adaptee any more, so no type check can show that the right
function went with the right socket.
"""

from collections.abc import Callable

from dev.kaldiroglu.adapter.electricity.pluggable_common import (
    KenyaPowerSource,
    TurkishHomeAppliance,
    TurkishPowerSource,
    UKPowerSource,
    USPowerSource,
    run_appliance,
)


class PluggablePowerAdapter:
    """The Adapter: one class for every socket. The narrow interface is two functions."""

    def __init__(self, on_turn_on: Callable[[], None], on_turn_off: Callable[[], None]) -> None:
        self._on_turn_on = on_turn_on
        self._on_turn_off = on_turn_off
        self._on = False

    def turn_on(self) -> None:
        if not self._on:
            self._on_turn_on()
            self._on = True

    def turn_off(self) -> None:
        if self._on:
            self._on_turn_off()
            self._on = False


def shaver_on_two_sockets() -> None:
    """A Turkish shaver on an American socket, then on a Kenyan one: one adapter class."""
    shaver = TurkishHomeAppliance("Shaver")

    us = USPowerSource()
    shaver.set_power_source(PluggablePowerAdapter(us.push_switch, us.push_switch))
    run_appliance(shaver)

    kenya = KenyaPowerSource()
    shaver.set_power_source(PluggablePowerAdapter(kenya.hakuna_matata, kenya.hakuna_matata))
    run_appliance(shaver)


def three_sockets() -> None:
    """One adapter class serves three sockets with three different methods."""
    us = USPowerSource()
    from_us: TurkishPowerSource = PluggablePowerAdapter(us.push_switch, us.push_switch)

    uk = UKPowerSource()
    from_uk: TurkishPowerSource = PluggablePowerAdapter(uk.flip_toggle, uk.flip_toggle)

    kenya = KenyaPowerSource()
    from_kenya: TurkishPowerSource = PluggablePowerAdapter(kenya.hakuna_matata,
                                                           kenya.hakuna_matata)

    for source in (from_us, from_uk, from_kenya):
        source.turn_on()
        source.turn_off()
        print()
