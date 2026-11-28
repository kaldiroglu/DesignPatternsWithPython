"""The wall switch of `solution`, with each request as a bound method instead of a command
class.

`solution.Command` has three methods, `execute`, `undo` and `redo`, so one function cannot
be a command. Here each request is a bound method of the air conditioner, such as
`ac.turn_on`. The four command classes are gone. So are `undo` and `redo`: in `solution`
they are empty, and a function cannot remember what it did. A request that must be undone
needs a class, as the teller's transactions show.
"""

from collections.abc import Callable

from dev.kaldiroglu.command.ac.domain import AirConditioner, Temperature


class ACSwitch:
    """A switch that holds four bound methods: three take a temperature, one takes nothing."""

    def __init__(self) -> None:
        ac = AirConditioner(Temperature(22))
        self._turn_on: Callable[[Temperature], None] = ac.turn_on
        self._turn_off: Callable[[], None] = ac.turn_off
        self._turn_on_heater: Callable[[Temperature], None] = ac.turn_on_heater
        self._turn_on_cooler: Callable[[Temperature], None] = ac.turn_on_cooler

    def turn_on(self, temperature: int) -> None:
        self._turn_on(Temperature(temperature))

    def turn_off(self) -> None:
        self._turn_off()

    def turn_on_heater(self, temperature: int) -> None:
        self._turn_on_heater(Temperature(temperature))

    def turn_on_cooler(self, temperature: int) -> None:
        self._turn_on_cooler(Temperature(temperature))


def one_day() -> None:
    """The same presses as `solution.Person`, through the switch that holds functions."""
    switch = ACSwitch()
    temperature = 20
    switch.turn_on(temperature)
    switch.turn_off()
    switch.turn_on_cooler(18)
    switch.turn_on_heater(25)
    switch.turn_on(temperature)
    switch.turn_on_cooler(18)
    switch.turn_on_cooler(25)
    switch.turn_on_cooler(15)
    switch.turn_on_heater(23)
    switch.turn_on_heater(20)
    switch.turn_on_heater(25)
    switch.turn_off()
