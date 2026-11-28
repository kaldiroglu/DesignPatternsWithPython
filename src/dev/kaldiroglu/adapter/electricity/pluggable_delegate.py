"""A pluggable adapter, GoF implementation issue 2 (pluggable adapters), technique (b)
(using delegate objects).

The narrow interface is an object of its own, a `PowerDelivery`. There is one adapter
class, `DelegatingPowerAdapter`, and it passes `turn_on` and `turn_off` to the delivery it
holds. A new socket needs a new delivery, not a new adapter class: GoF's adapter "can use a
different adaptation strategy by substituting a different delegate".
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.adapter.electricity.pluggable_common import (
    TurkishHomeAppliance,
    UKPowerSource,
    USPowerSource,
    run_appliance,
)


@runtime_checkable
class PowerDelivery(Protocol):
    """The narrow interface, as an object the adapter holds."""

    def deliver(self) -> None: ...

    def cut(self) -> None: ...


@dataclass(frozen=True)
class USPowerDelivery:
    """The delegate for the American source."""

    us: USPowerSource

    def deliver(self) -> None:
        self.us.push_switch()

    def cut(self) -> None:
        self.us.push_switch()


@dataclass(frozen=True)
class UKPowerDelivery:
    """The delegate for the British source."""

    uk: UKPowerSource

    def deliver(self) -> None:
        self.uk.flip_toggle()

    def cut(self) -> None:
        self.uk.flip_toggle()


@dataclass(frozen=True)
class DelegatingPowerAdapter:
    """The Adapter: one class for every socket. It passes each request to its delivery."""

    delivery: PowerDelivery

    def turn_on(self) -> None:
        self.delivery.deliver()

    def turn_off(self) -> None:
        self.delivery.cut()


def iron_on_two_sockets() -> None:
    """A Turkish iron on an American socket, then on a British one: one delivery each."""
    iron = TurkishHomeAppliance("Iron")

    iron.set_power_source(DelegatingPowerAdapter(USPowerDelivery(USPowerSource())))
    run_appliance(iron)

    iron.set_power_source(DelegatingPowerAdapter(UKPowerDelivery(UKPowerSource())))
    run_appliance(iron)
