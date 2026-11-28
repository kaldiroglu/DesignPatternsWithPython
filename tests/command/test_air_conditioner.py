"""The air conditioner and its wall switch. The room starts at 22 degrees. The classes print
what they do and have no other output, so the tests check what they print.
"""

import inspect

from printed import by

from dev.kaldiroglu.command.ac import functions, solution
from dev.kaldiroglu.command.ac.domain import AirConditioner, Temperature
from dev.kaldiroglu.command.ac.solution import (
    ACSwitch,
    Command,
    CoolCommand,
    HeatCommand,
    TurnOffCommand,
    TurnOnCommand,
)

ONE_DAY = [
    "",
    "Fan is turned on. Target temperature is: 20",
    "Cooler is turned on. Target temperature is: 20",
    "AirConditioner is turned off.",
    "",
    "AirConditioner is off, please first turn it on!",
    "AirConditioner is off, please first turn it on!",
    "",
    "Fan is turned on. Target temperature is: 20",
    "Cooler is turned on. Target temperature is: 18",
    "The cooler is not needed: the room is at 18.",
    "Cooler is turned on. Target temperature is: 15",
    "Heater is turned on. Target temperature is: 23",
    "The heater is not needed: the room is at 23.",
    "Heater is turned on. Target temperature is: 25",
    "AirConditioner is turned off.",
    "",
]


class TestCommandSwitch:
    """the switch that makes a command for each press"""

    def test_turn_on_cools(self) -> None:
        """turning on below the room temperature starts the cooler"""
        switch = ACSwitch()
        assert by(lambda: switch.turn_on(20)) == [
            "", "Fan is turned on. Target temperature is: 20",
            "Cooler is turned on. Target temperature is: 20"]

    def test_turn_on_heats(self) -> None:
        """turning on above the room temperature starts the heater"""
        switch = ACSwitch()
        assert by(lambda: switch.turn_on(25)) == [
            "", "Fan is turned on. Target temperature is: 25",
            "Heater is turned on. Target temperature is: 25"]

    def test_turn_on_at_room_temperature(self) -> None:
        """turning on at the room temperature starts only the fan"""
        switch = ACSwitch()
        assert by(lambda: switch.turn_on(22)) == [
            "", "Fan is turned on. Target temperature is: 22"]

    def test_on_twice_off_twice(self) -> None:
        """turning on twice, or off twice, says so"""
        switch = ACSwitch()
        by(lambda: switch.turn_on(22))
        assert by(lambda: switch.turn_on(22)) == ["", "AirConditioner is already on!"]
        by(switch.turn_off)
        assert by(switch.turn_off) == ["AirConditioner is already off!", ""]

    def test_turn_off(self) -> None:
        """turning off prints one line and an empty one"""
        switch = ACSwitch()
        by(lambda: switch.turn_on(22))
        assert by(switch.turn_off) == ["AirConditioner is turned off.", ""]

    def test_turn_off_keeps_the_room_temperature(self) -> None:
        """turning off keeps the room temperature: back on at 20, only the fan starts"""
        switch = ACSwitch()
        by(lambda: switch.turn_on(20))            # cools the room from 22 to 20
        by(switch.turn_off)
        assert by(lambda: switch.turn_on(20)) == [
            "", "Fan is turned on. Target temperature is: 20"]

    def test_heater_and_cooler_need_power(self) -> None:
        """the heater and the cooler need the air conditioner to be on"""
        switch = ACSwitch()

        def heat_and_cool() -> None:
            switch.turn_on_cooler(18)
            switch.turn_on_heater(25)

        assert by(heat_and_cool) == ["AirConditioner is off, please first turn it on!",
                                     "AirConditioner is off, please first turn it on!"]

    def test_each_only_goes_one_way(self) -> None:
        """the cooler only cools, the heater only heats, and each says so when it is not needed"""
        switch = ACSwitch()
        by(lambda: switch.turn_on(22))

        def four_presses() -> None:
            switch.turn_on_cooler(25)              # warmer than the room
            switch.turn_on_cooler(18)
            switch.turn_on_heater(15)              # colder than the room
            switch.turn_on_heater(23)

        assert by(four_presses) == ["The cooler is not needed: the room is at 22.",
                                    "Cooler is turned on. Target temperature is: 18",
                                    "The heater is not needed: the room is at 18.",
                                    "Heater is turned on. Target temperature is: 23"]

    def test_commands_forward(self) -> None:
        """each command passes its request to the air conditioner"""
        ac = AirConditioner(Temperature(22))

        def four_commands() -> None:
            TurnOnCommand(ac, Temperature(22)).execute()
            HeatCommand(ac, Temperature(24)).execute()
            CoolCommand(ac, Temperature(19)).execute()
            TurnOffCommand(ac).execute()

        assert by(four_commands) == ["", "Fan is turned on. Target temperature is: 22",
                                     "Heater is turned on. Target temperature is: 24",
                                     "Cooler is turned on. Target temperature is: 19",
                                     "AirConditioner is turned off.", ""]

    def test_a_command_is_complete(self) -> None:
        """execute takes no argument: a command holds what it needs"""
        assert list(inspect.signature(Command.execute).parameters) == ["self"]
        assert by(ACSwitch) == [], "creating the switch prints nothing"

    def test_undo_and_redo_do_nothing_yet(self) -> None:
        """undo and redo are declared, not yet written: they do nothing"""
        ac = AirConditioner(Temperature(22))
        commands: list[Command] = [TurnOnCommand(ac, Temperature(22)), TurnOffCommand(ac),
                                   HeatCommand(ac, Temperature(24)),
                                   CoolCommand(ac, Temperature(19))]

        def undo_and_redo_all() -> None:
            for command in commands:
                command.undo()
                command.redo()

        assert all(isinstance(command, Command) for command in commands)
        assert by(undo_and_redo_all) == []

    def test_the_run_prints_one_day(self) -> None:
        """the ac run prints the presses of one day"""
        assert by(solution.one_day) == ONE_DAY


class TestFunctionSwitch:
    """the switch whose requests are bound methods"""

    def test_four_functions(self) -> None:
        """the switch holds four bound methods of the air conditioner and no Command"""
        held = list(vars(functions.ACSwitch()).values())

        assert len(held) == 4
        assert all(inspect.ismethod(f) and isinstance(f.__self__, AirConditioner) for f in held)
        assert sorted(len(inspect.signature(f).parameters) for f in held) == [0, 1, 1, 1]
        assert not any(isinstance(f, Command) for f in held)

    def test_same_output_as_the_command_switch(self) -> None:
        """the presses of the day print the same lines through either switch"""
        assert by(functions.one_day) == by(solution.one_day)

    def test_turn_on_cools(self) -> None:
        """turning on below the room temperature starts the cooler"""
        switch = functions.ACSwitch()
        assert by(lambda: switch.turn_on(20)) == [
            "", "Fan is turned on. Target temperature is: 20",
            "Cooler is turned on. Target temperature is: 20"]
