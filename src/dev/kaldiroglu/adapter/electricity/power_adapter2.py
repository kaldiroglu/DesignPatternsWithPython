"""The object adapter again, with work of its own.

GoF consequence 1 (how much adapting does Adapter do?) says that adapters "vary in the
amount of work they do", from changing the names of operations to "supporting an entirely
different set of operations". This adapter translates, as `power_adapter1` does, and it
also makes a safety check and regulates the voltage, once, when it is made.

Like the first one, it remembers whether the power is on, and it has to: the Turkish side
has two operations, the American side one toggle.
"""

from dev.kaldiroglu.adapter.electricity.domain import (
    Appliance,
    TurkishHomeAppliance,
    USPowerProvider,
    USPowerSource,
)


class USTurkishPowerAdapter:
    """The Adapter: an American socket, used as a Turkish one, with a check and a voltage
    regulator."""

    def __init__(self, us_power_source: USPowerSource) -> None:
        print("\nUSTurkishPowerAdapter: converting USPowerSource to TurkishPowerSource")
        self._us_power_source = us_power_source
        self._on = False
        self._convert_110_to_220()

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
        """The work this adapter does beyond translating."""
        self._check()
        self._regulate_voltage()
        print("USTurkishPowerAdapter: converting from 110V to 220V")

    def _check(self) -> None:
        print("USTurkishPowerAdapter: making safety checks.")

    def _regulate_voltage(self) -> None:
        print("USTurkishPowerAdapter: regulating voltage.")


def two_appliances_on_a_us_socket() -> None:
    """A Turkish mixer and a Turkish broom on one American socket, through one adapter."""
    us_power_source = USPowerProvider()
    adapter = USTurkishPowerAdapter(us_power_source)

    print()

    mixer: Appliance = TurkishHomeAppliance("Mixer")
    mixer.set_power_source(adapter)
    mixer.start()
    mixer.stop()

    print()

    broom: Appliance = TurkishHomeAppliance("Broom")
    broom.set_power_source(adapter)
    broom.start()
    broom.stop()
