"""Worked solutions for the three homework problems, and every line their runs print."""

import inspect

import pytest
from printed import by

from dev.kaldiroglu.state.hw import air_conditioner, document, vending
from dev.kaldiroglu.state.hw.air_conditioner import AcState, AirConditioner
from dev.kaldiroglu.state.hw.document import (
    Action,
    ActionRefusedError,
    Document,
    Status,
    Workflow,
)
from dev.kaldiroglu.state.hw.vending import VendingMachine


class TestAirConditioner:
    """homework 1: the air conditioner, whose "which state now?" rule is written once"""

    def test_the_room_and_the_target_choose_the_state(self) -> None:
        """on in a warm room it cools; at the target it is idle; below the target it heats"""
        ac = AirConditioner(26)
        ac.power_on()
        assert ac.state == "cooling"
        ac.room = 22
        assert ac.state == "idle"
        ac.target = 24
        assert ac.state == "heating"

    def test_off_stays_off(self) -> None:
        """when it is off, a new target or room temperature does not start it"""
        ac = AirConditioner(26)
        ac.target = 20
        ac.room = 30

        assert ac.state == "off"
        assert ac.log == ()

    def test_the_rule_is_written_once(self) -> None:
        """the rule is written once: running is one function, no state defines it, and the
        base class defines changed
        """
        states = AcState.__subclasses__()

        assert [state.__name__ for state in states] == ["Off", "Idle", "Cooling", "Heating"]
        assert all("running" not in vars(state) for state in states)
        assert inspect.isfunction(air_conditioner.running)
        assert "changed" in vars(AcState)
        assert [state.__name__ for state in states if "changed" in vars(state)] == ["Off"]

    def test_the_run(self) -> None:
        """the hw-airconditioner run prints cooling, idle, heating, off, and the log"""
        assert by(air_conditioner.warm_room) == [
            "On in a 26 degree room, target 22: cooling",
            "The room is now 22:                idle",
            "The target is now 24:              heating",
            "Off, then the target is set to 20: off",
            "Log: [cooling (room 26, target 22), idle (room 22, target 22), "
            "heating (room 22, target 24), off]",
        ]


class TestDocument:
    """homework 2: the document workflow, with the transitions in one central table"""

    def test_a_draft_cannot_be_approved(self) -> None:
        """a draft cannot be approved: the table has no such line"""
        draft = Document(Workflow())

        with pytest.raises(ActionRefusedError, match="^cannot approve a draft document$"):
            draft.apply(Action.APPROVE)
        assert draft.status is Status.DRAFT

    def test_the_table_has_four_lines(self) -> None:
        """the table holds four transitions and nothing else"""
        workflow = Workflow()
        allowed = [(status, action) for status in Status for action in Action
                   if workflow.after(status, action) is not None]

        assert len(allowed) == 4
        assert workflow.after(Status.IN_REVIEW, Action.REJECT) is Status.DRAFT

    def test_the_statuses_are_only_names(self) -> None:
        """the statuses hold no rules: this module defines no method on Status"""
        own = [name for name, member in vars(Status).items()
               if callable(member) and getattr(member, "__module__", None) == document.__name__]

        assert own == []

    def test_the_run(self) -> None:
        """the hw-document run prints the refusal, then the document's way to ARCHIVED"""
        assert by(document.review) == [
            "APPROVE -> refused: cannot approve a draft document",
            "SUBMIT -> IN_REVIEW",
            "REJECT -> DRAFT",
            "SUBMIT -> IN_REVIEW",
            "APPROVE -> PUBLISHED",
            "ARCHIVE -> ARCHIVED",
        ]


class TestVendingMachine:
    """homework 3: the vending machine, where a sold-out machine returns the coin at once"""

    def test_sold_out_returns_the_coin(self) -> None:
        """after the last drink the machine is sold out, and it returns the next coin"""
        machine = VendingMachine(1)
        machine.insert_coin()
        machine.press_button()
        assert machine.state == "SoldOut"
        machine.insert_coin()

        assert machine.state == "SoldOut"
        assert machine.log[-1] == "coin returned: sold out"

    def test_one_coin_at_a_time(self) -> None:
        """a second coin is returned, and a button with no coin gives nothing"""
        machine = VendingMachine(3)
        machine.press_button()
        machine.insert_coin()
        machine.insert_coin()

        assert machine.log == ("insert a coin first", "coin accepted",
                               "coin returned: one coin is enough")
        assert machine.state == "HasCoin"

    def test_a_refill(self) -> None:
        """a refill makes a sold-out machine wait for a coin again"""
        machine = VendingMachine(0)
        assert machine.state == "SoldOut"
        machine.refill(5)

        assert machine.state == "WaitingForCoin"

    def test_the_run(self) -> None:
        """the hw-vending run prints the states after one sale and after a refill, and the log"""
        assert by(vending.one_drink) == [
            "After one sale: SoldOut",
            "After a refill: WaitingForCoin",
            "Log: [insert a coin first, coin accepted, coin returned: one coin is enough, "
            "drink given, coin returned: sold out]",
        ]
