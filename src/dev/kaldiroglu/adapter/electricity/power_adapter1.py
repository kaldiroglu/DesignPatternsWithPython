"""The object adapter: a Turkish appliance on an American socket, and neither one changes.

`USTurkishPowerAdapter` has the members of `TurkishPowerSource` and holds a
`USPowerSource`. The appliance holds the adapter as its Turkish power source and calls
`turn_on` and `turn_off`, as it always did.

The adapter must remember whether the power is on. The American socket has one switch that
toggles, so `turn_on` may push it only when the power is off. Without the `_on` field, two
calls to `turn_on` in a row would leave the appliance off. Adapting an interface is not only
renaming methods: the adapter keeps the meaning of each operation when the other side works
differently.
"""

from dev.kaldiroglu.adapter.electricity.domain import (
    Appliance,
    TurkishHomeAppliance,
    USPowerProvider,
    USPowerSource,
)


class USTurkishPowerAdapter:
    """The Adapter: an American socket, used as a Turkish one."""

    def __init__(self, us_power_source: USPowerSource) -> None:
        print("\nUSTurkishPowerAdapter: Converting from USPowerSource to TurkishPowerSource")
        self._us_power_source = us_power_source
        self._on = False

    def provide_power_at_220v(self) -> None:
        self._us_power_source.provide_power_at_110v()
        self._convert_110_to_220()

    def turn_on(self) -> None:
        """Pushes the switch only if the power is off: "on" twice still means on."""
        if not self._on:
            self._us_power_source.push_switch()
            self._on = True

    def turn_off(self) -> None:
        """Pushes the switch only if the power is on."""
        if self._on:
            self._us_power_source.push_switch()
            self._on = False

    def _convert_110_to_220(self) -> None:
        print("USTurkishPowerAdapter: Converting from 110V to 220V")


def shaver_on_a_us_socket() -> None:
    """A Turkish shaver on an American socket, through the adapter."""
    us_power_source = USPowerProvider()
    adapter = USTurkishPowerAdapter(us_power_source)

    print()

    shaver: Appliance = TurkishHomeAppliance("Shaver")
    shaver.set_power_source(adapter)
    shaver.start()
    shaver.stop()

    print()
