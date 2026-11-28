"""The Receiver, and the value a command holds: an air conditioner and a temperature."""

from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Temperature:
    """A temperature in degrees. Comparisons read as `target < room`."""

    degrees: int

    def __str__(self) -> str:
        return str(self.degrees)


class AirConditioner:
    """The Receiver. It knows how to turn on, turn off, heat and cool, and it prints what it
    does.

    Turning it off keeps the room's temperature. So turning it back on at the same
    temperature starts only the fan.
    """

    def __init__(self, room: Temperature) -> None:
        self._room = room
        self._target: Temperature | None = None
        self._is_on = False

    def turn_on(self, target: Temperature) -> None:
        if self._is_on:
            print("\nAirConditioner is already on!")
            return
        self._is_on = True
        self._target = target
        print(f"\nFan is turned on. Target temperature is: {target}")
        if target < self._room:
            self.turn_on_cooler(target)
        elif target > self._room:
            self.turn_on_heater(target)

    def turn_off(self) -> None:
        if not self._is_on:
            print("AirConditioner is already off!\n")
            return
        print("AirConditioner is turned off.\n")
        self._is_on = False
        self._target = None           # the room keeps its temperature

    def turn_on_heater(self, target: Temperature) -> None:
        if not self._is_on:
            print("AirConditioner is off, please first turn it on!")
        elif target > self._room:
            self._target = self._room = target
            print(f"Heater is turned on. Target temperature is: {target}")
        else:
            print(f"The heater is not needed: the room is at {self._room}.")

    def turn_on_cooler(self, target: Temperature) -> None:
        if not self._is_on:
            print("AirConditioner is off, please first turn it on!")
        elif target < self._room:
            self._target = self._room = target
            print(f"Cooler is turned on. Target temperature is: {target}")
        else:
            print(f"The cooler is not needed: the room is at {self._room}.")
