"""The first design without the pattern: teach the appliance both sockets.

This `TurkishHomeAppliance` is the domain's appliance, edited. It gets a second power
source, a flag that says which one is plugged in, and a branch in every method that uses
power. It works on both sockets.

Problem: `set_us_power_source` is not on the `Appliance` protocol, so a client that holds
an `Appliance` cannot call it. The client has to name this concrete class. The protocol was
there so that clients need not know the class, and this design gives that up.
"""

from dev.kaldiroglu.adapter.electricity.domain import (
    TurkishPowerProvider,
    TurkishPowerSource,
    USPowerProvider,
    USPowerSource,
)


class TurkishHomeAppliance:
    """A Turkish appliance that also knows the American socket."""

    _power_source: TurkishPowerSource
    _us_power_source: USPowerSource

    def __init__(self, name: str) -> None:
        self.name = name
        self._turkish_power_source = True

    def set_power_source(self, power_source: TurkishPowerSource) -> None:
        self._power_source = power_source
        self._turkish_power_source = True

    def set_us_power_source(self, us_power_source: USPowerSource) -> None:
        """Not on the `Appliance` protocol: only a client that names this class can call it."""
        self._us_power_source = us_power_source
        self._turkish_power_source = False

    def start(self) -> None:
        print(f"TurkishHomeAppliance {self.name} is starting!")
        if self._turkish_power_source:
            self._power_source.turn_on()
        else:
            self._us_power_source.push_switch()

    def stop(self) -> None:
        print(f"TurkishHomeAppliance {self.name} stopping!")
        if self._turkish_power_source:
            self._power_source.turn_off()
        else:
            self._us_power_source.push_switch()


def both_sockets() -> None:
    """The edited appliance runs on a Turkish socket, then on an American one."""
    turkish_power_source = TurkishPowerProvider()

    # The client cannot hold an Appliance any more: it needs this class.
    shaver = TurkishHomeAppliance("Shaver")
    shaver.set_power_source(turkish_power_source)
    shaver.start()
    shaver.stop()

    print()

    us_power_source = USPowerProvider()

    shaver.set_us_power_source(us_power_source)
    shaver.start()
    shaver.stop()
