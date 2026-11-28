"""The second design without the pattern: move the branch into a subclass.

`TurkishHomeApplianceCompatibleWithUSPowerSource` inherits the domain's appliance and adds
the same second source, flag and branches that `problem1` added. The domain's appliance
stays as it was.

Problem: the class name says two things, a Turkish appliance and an American socket. The
class pairs one appliance class with one foreign socket. A British socket needs another
class of this kind, and a second appliance class needs one for each socket again.
"""

from dev.kaldiroglu.adapter.electricity.domain import (
    TurkishHomeAppliance,
    TurkishPowerProvider,
    TurkishPowerSource,
    USPowerProvider,
    USPowerSource,
)


class TurkishHomeApplianceCompatibleWithUSPowerSource(TurkishHomeAppliance):
    """A Turkish appliance that can also use an American socket."""

    _us_power_source: USPowerSource

    def __init__(self, name: str) -> None:
        super().__init__(name)
        self._turkish_power_source = True

    def set_power_source(self, power_source: TurkishPowerSource) -> None:
        super().set_power_source(power_source)
        self._turkish_power_source = True

    def set_us_power_source(self, us_power_source: USPowerSource) -> None:
        """Not on the `Appliance` protocol: only a client that names this class can call it."""
        self._us_power_source = us_power_source
        self._turkish_power_source = False

    def start(self) -> None:
        if self._turkish_power_source:
            super().start()
        else:
            print(f"TurkishHomeAppliance {self.name} is starting!")
            self._us_power_source.push_switch()

    def stop(self) -> None:
        if self._turkish_power_source:
            super().stop()
        else:
            print(f"TurkishHomeAppliance {self.name} stopping!")
            self._us_power_source.push_switch()


def both_sockets() -> None:
    """The subclass runs on a Turkish socket, then on an American one."""
    turkish_power_source = TurkishPowerProvider()

    # The client cannot hold an Appliance any more: it needs this class.
    mixer = TurkishHomeApplianceCompatibleWithUSPowerSource("Mixer")
    mixer.set_power_source(turkish_power_source)
    mixer.start()
    mixer.stop()

    print()

    us_power_source = USPowerProvider()

    mixer.set_us_power_source(us_power_source)
    mixer.start()
    mixer.stop()
