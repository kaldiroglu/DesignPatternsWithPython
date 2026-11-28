"""The two sides of the example: Turkish appliances and sockets, and American ones.

Each side was written without the other in mind, and neither changes in this example.

| | Turkish | American |
|---|---|---|
| Power | `provide_power_at_220v()` | `provide_power_at_110v()` |
| Switching | `turn_on()` and `turn_off()` | one `push_switch()` that toggles |

The voltage is the clear difference. The switching is the harder one: two operations on
one side, one toggle on the other.
"""

from typing import Protocol, runtime_checkable

# The Turkish side.


@runtime_checkable
class TurkishPowerSource(Protocol):
    """The Target: the socket a Turkish appliance knows how to use."""

    def provide_power_at_220v(self) -> None: ...

    def turn_on(self) -> None: ...

    def turn_off(self) -> None: ...


@runtime_checkable
class Appliance(Protocol):
    """What a client holds when it uses a Turkish appliance."""

    def set_power_source(self, power_source: TurkishPowerSource) -> None: ...

    def start(self) -> None: ...

    def stop(self) -> None: ...


class TurkishPowerProvider:
    """A Turkish socket."""

    def __init__(self) -> None:
        print("TurkishPowerProvider is up and running.")

    def provide_power_at_220v(self) -> None:
        print("I provide electricity at 220V. Be careful, there may be some casual "
              "interruptions!")

    def turn_on(self) -> None:
        print("TurkishPowerProvider started to provide electricity.")

    def turn_off(self) -> None:
        print("TurkishPowerProvider stopped to provide electricity.")


class TurkishHomeAppliance:
    """The Client: a Turkish appliance. It knows only `TurkishPowerSource`."""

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


# The American side.


@runtime_checkable
class USPowerSource(Protocol):
    """The Adaptee: an American socket. One switch turns the power on and off."""

    def provide_power_at_110v(self) -> None: ...

    def push_switch(self) -> None: ...


class USPowerProvider:
    """An American socket. Each push of the switch turns the power on, or off."""

    def __init__(self) -> None:
        self._on = False
        print("USPowerProvider is up and running.")

    def provide_power_at_110v(self) -> None:
        print("USPowerProvider provides electricity at 110V!")

    def push_switch(self) -> None:
        self._on = not self._on
        if self._on:
            print("USPowerProvider started to provide electricity.")
        else:
            print("USPowerProvider stopped to provide electricity.")


class USHomeAppliance:
    """An American appliance. It knows only `USPowerSource`, and pushes the switch to start
    and to stop."""

    _power_source: USPowerSource

    def __init__(self, name: str) -> None:
        self.name = name

    def set_power_source(self, power_source: USPowerSource) -> None:
        self._power_source = power_source

    def start(self) -> None:
        print(f"USHomeAppliance {self.name} is turning on!")
        self._power_source.push_switch()

    def stop(self) -> None:
        print(f"USHomeAppliance {self.name} turning off!")
        self._power_source.push_switch()


def turkish_side() -> None:
    """The Turkish side alone: two appliances on a Turkish socket."""
    turkish_power_source = TurkishPowerProvider()

    mixer = TurkishHomeAppliance("Mixer")
    mixer.set_power_source(turkish_power_source)
    mixer.start()
    mixer.stop()

    print()

    broom = TurkishHomeAppliance("Broom")
    broom.set_power_source(turkish_power_source)
    broom.start()
    broom.stop()


def us_side() -> None:
    """The American side alone: one appliance on an American socket."""
    us_power_source = USPowerProvider()

    mixer = USHomeAppliance("Mixer")
    mixer.set_power_source(us_power_source)
    mixer.start()
    mixer.stop()
