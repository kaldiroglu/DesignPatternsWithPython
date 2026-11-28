"""The two-way adapter: one object that is a Turkish socket and an American socket at once.

GoF consequence 3 (using two-way adapters to provide transparency): "An adapted object no
longer conforms to the Adaptee interface, so it can't be used as is wherever an Adaptee
object can. Two-way adapters can provide such transparency."

`TwoWayUSTurkishPowerAdapter` has every member of `TurkishPowerSource` and every member of
`USPowerSource`, so `isinstance` accepts it as both. It holds one source of either kind. In
the United States it holds an American socket and a Turkish appliance uses it; in Turkey it
holds a Turkish socket and an American appliance uses it.

It remembers whether the power is on, for both directions: `push_switch` toggles, while
`turn_on` and `turn_off` do nothing when the power is already as asked.
"""

from dev.kaldiroglu.adapter.electricity.domain import (
    Appliance,
    TurkishHomeAppliance,
    TurkishPowerProvider,
    TurkishPowerSource,
    USHomeAppliance,
    USPowerProvider,
    USPowerSource,
)


class TwoWayUSTurkishPowerAdapter:
    """The Adapter, both ways: a `TurkishPowerSource` and a `USPowerSource`, over a source of
    either kind."""

    def __init__(self, power_source: USPowerSource | TurkishPowerSource) -> None:
        self._power_source = power_source
        self._on = False

    def provide_power_at_110v(self) -> None:
        match self._power_source:
            case USPowerSource() as us:
                us.provide_power_at_110v()
            case _:
                self._convert_220_to_110()

    def provide_power_at_220v(self) -> None:
        match self._power_source:
            case USPowerSource():
                self._convert_110_to_220()
            case turkish:
                turkish.provide_power_at_220v()

    def push_switch(self) -> None:
        """The American operation: each push turns the power on, or off."""
        if self._on:
            self._switch_off()
        else:
            self._switch_on()

    def turn_on(self) -> None:
        """The Turkish operation: does nothing if the power is already on."""
        if not self._on:
            self._switch_on()

    def turn_off(self) -> None:
        """The Turkish operation: does nothing if the power is already off."""
        if self._on:
            self._switch_off()

    def _switch_on(self) -> None:
        match self._power_source:
            case USPowerSource() as us:
                us.push_switch()
            case turkish:
                turkish.turn_on()
        self._on = True

    def _switch_off(self) -> None:
        match self._power_source:
            case USPowerSource() as us:
                us.push_switch()
            case turkish:
                turkish.turn_off()
        self._on = False

    def _convert_110_to_220(self) -> None:
        print("TwoWayUSTurkishPowerAdapter: Converting from USPowerSource to provide 220V")

    def _convert_220_to_110(self) -> None:
        print("TwoWayUSTurkishPowerAdapter: Converting from TurkishPowerSource to provide 110V")


def both_ways() -> None:
    """A Turkish mixer in the United States, then an American broom in Turkey."""
    # In the United States, with a Turkish appliance.
    us_power_source = USPowerProvider()
    adapter_in_the_us = TwoWayUSTurkishPowerAdapter(us_power_source)

    print()

    mixer: Appliance = TurkishHomeAppliance("Mixer")
    mixer.set_power_source(adapter_in_the_us)
    mixer.start()
    mixer.stop()

    print()

    # In Turkey, with an American appliance.
    turkish_power_source = TurkishPowerProvider()
    adapter_in_turkey = TwoWayUSTurkishPowerAdapter(turkish_power_source)

    print()

    broom = USHomeAppliance("Broom")
    broom.set_power_source(adapter_in_turkey)
    broom.start()
    broom.stop()
