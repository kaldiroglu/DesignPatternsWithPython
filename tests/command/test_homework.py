"""Worked solutions for the three homework problems, so that every figure on the homework
slides is one a test asserts.
"""

import pytest
from printed import by

from dev.kaldiroglu.command.hw import kitchen, macro, remote
from dev.kaldiroglu.command.hw.kitchen import Kitchen, Order, OrderRail
from dev.kaldiroglu.command.hw.macro import (
    DeleteLast,
    Editor,
    EditorCommand,
    MacroRecorder,
    TypeText,
    UpperCaseLastWord,
)
from dev.kaldiroglu.command.hw.remote import Command, RemoteControl, Television


class TestRemote:
    """a remote control whose undo puts back what was there"""

    def test_select_channel_remembers_the_channel_before(self) -> None:
        """undo of a channel button goes back to the channel the television had"""
        tv = Television()
        remote_control = RemoteControl.standard_for(tv)
        remote_control.press("7")
        remote_control.press("3")
        remote_control.undo()
        assert tv.channel == 7
        remote_control.undo()
        assert tv.channel == 1

    def test_a_press_that_changed_nothing_undoes_nothing(self) -> None:
        """at the top of the range, volume up changes nothing, and its undo changes nothing"""
        tv = Television(volume=Television.MAX_VOLUME)
        remote_control = RemoteControl.standard_for(tv)
        remote_control.press("volume+")
        remote_control.undo()
        assert tv.volume == Television.MAX_VOLUME

    def test_every_press_makes_a_new_command(self) -> None:
        """a button makes a new command for each press, and an unknown button is refused"""
        made: list[Command] = []
        tv = Television()
        remote_control = RemoteControl()

        def make() -> Command:
            command = remote.VolumeUp(tv)
            made.append(command)
            return command

        remote_control.assign("volume+", make)
        remote_control.press("volume+")
        remote_control.press("volume+")
        assert len(made) == 2 and made[0] is not made[1]
        assert all(isinstance(command, Command) for command in made)
        with pytest.raises(ValueError, match="nothing assigned to mute"):
            remote_control.press("mute")

    def test_the_run_prints_six_lines(self) -> None:
        """the remote run: channel, volume and power, each undone"""
        assert by(remote.undo_what_was_there) == [
            "On, then channel 7. Channel: 7",
            "Undo. Channel: 1 (the command remembered the channel before)",
            "Volume up six times from 5. Volume: 10 (the top is 10)",
            "Undo the last press, which changed nothing. Volume: 10",
            "Undo once more. Volume: 9",
            "Off, then undo. The television is on: true",
        ]


class TestKitchen:
    """orders on a rail, cancelled only while they wait"""

    def test_two_equal_tickets_are_two_orders(self) -> None:
        """cancelling one of two identical tickets leaves the other on the rail"""
        rail = OrderRail()
        first = Order(Kitchen(), "soup", 4)
        second = Order(first.kitchen, "soup", 4)
        rail.place(first)
        rail.place(second)
        assert rail.cancel(second)
        assert not rail.cancel(second)
        assert len(rail) == 1

    def test_the_rail_cooks_the_oldest_ticket_once(self) -> None:
        """the kitchen takes the oldest ticket, and an empty rail cooks nothing"""
        cooking = Kitchen()
        rail = OrderRail()
        rail.place(Order(cooking, "soup", 4))
        rail.place(Order(cooking, "salad", 2))
        rail.cook_next()
        rail.cook_next()
        rail.cook_next()
        assert cooking.cooked == ["soup for table 4", "salad for table 2"]
        assert len(rail) == 0

    def test_the_run_prints_the_rail(self) -> None:
        """the kitchen run: the salad is cancelled while it waits, the soup cannot be"""
        assert by(kitchen.cancel_while_waiting) == [
            "Orders waiting on the rail: 3",
            "The kitchen cooked: [soup for table 4]",
            "Cancel the salad, still waiting: true",
            "Cancel the soup, already cooked: false",
            "The kitchen cooked: [soup for table 4, kebab for table 4]",
            "Orders waiting on the rail: 0",
        ]


class TestMacro:
    """edits recorded in one editor and replayed in another"""

    def test_a_copy_is_aimed_at_the_other_editor(self) -> None:
        """on() answers a new command for the other editor, and leaves the first one alone"""
        first, second = Editor(), Editor()
        command = TypeText(first, "hi")
        copy = command.on(second)
        assert isinstance(copy, EditorCommand)
        assert copy == TypeText(second, "hi")
        assert command.editor is first

    def test_only_recorded_commands_are_replayed(self) -> None:
        """commands run before start or after stop are not recorded"""
        editor = Editor()
        recorder = MacroRecorder()
        recorder.run(TypeText(editor, "a"))
        recorder.start()
        recorder.run(UpperCaseLastWord(editor))
        recorder.stop()
        recorder.run(DeleteLast(editor, 1))
        assert len(recorder) == 1

    def test_the_run_prints_three_lines(self) -> None:
        """the macro run: four edits recorded, replayed on a second editor"""
        assert by(macro.record_and_replay) == [
            "Recorded 4 edits. First editor: hello WORLD!",
            "Replayed on the second editor: goodbye hello WORLD!",
            "The first editor did not change: hello WORLD!",
        ]
