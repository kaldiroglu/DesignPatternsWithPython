"""The window whose state is one frozen value, kept by a memento."""

import dataclasses
from dataclasses import FrozenInstanceError, fields

import pytest
from printed import by, held_by

from dev.kaldiroglu.memento.gui import window
from dev.kaldiroglu.memento.gui.window import GuiComponent, GuiComponentState


def test_restore_goes_back_to_the_saved_state() -> None:
    """restore puts the window back where it was saved, although x and length changed after"""
    component = GuiComponent("window", 0, 0, 20, 10)
    saved = component.create_memento()
    component.move_to(20, 0)
    component.resize(40, 10)

    component.restore(saved)

    assert str(component) == "GuiComponent [name=window, x=0, y=0, length=20, width=10]"


def test_two_mementos() -> None:
    """the caretaker can keep two mementos, and the window can go back to either"""
    component = GuiComponent("window", 0, 0, 20, 10)
    first = component.create_memento()
    component.move_to(20, 0)
    second = component.create_memento()
    component.move_to(40, 0)

    component.restore(first)
    assert str(component) == "GuiComponent [name=window, x=0, y=0, length=20, width=10]"
    component.restore(second)
    assert str(component) == "GuiComponent [name=window, x=20, y=0, length=20, width=10]"


def test_no_public_setters() -> None:
    """the window has nothing that sets a value: it changes only through `move_to` and
    `resize`, and `name` can be read but not set
    """
    public = {name: member for name, member in vars(GuiComponent).items()
              if not name.startswith("_")}

    assert sorted(public) == ["Memento", "create_memento", "move_to", "name", "resize",
                              "restore"]
    assert isinstance(public["name"], property) and public["name"].fset is None
    assert not any(name.startswith("set_") for name in public)


def test_the_window_holds_no_memento() -> None:
    """the window holds no memento: the caretaker keeps it"""
    component = GuiComponent("window", 0, 0, 20, 10)
    component.create_memento()

    assert not any(isinstance(held, GuiComponent.Memento) for held in held_by(component))


def test_the_memento_is_closed() -> None:
    """the memento holds one state in an underscore attribute, has no public name of its
    own and is frozen; the state is a frozen dataclass
    """
    (state_field,) = fields(GuiComponent.Memento)
    assert state_field.name == "_state"
    assert state_field.type is GuiComponentState
    assert [name for name in vars(GuiComponent.Memento) if not name.startswith("_")] == []

    memento = GuiComponent("window", 0, 0, 20, 10).create_memento()
    with pytest.raises(FrozenInstanceError):
        memento._state = GuiComponentState(1, 1, 1, 1)  # type: ignore[misc]

    assert dataclasses.is_dataclass(GuiComponentState)
    with pytest.raises(FrozenInstanceError):
        GuiComponentState(0, 0, 20, 10).x = 5  # type: ignore[misc]


def test_run() -> None:
    """the run prints the window before, after the change, and after undo"""
    assert by(window.move_and_undo) == [
        "GuiComponent [name=window, x=0, y=0, length=20, width=10]",
        "GuiComponent [name=window, x=20, y=0, length=40, width=10]",
        "GuiComponent [name=window, x=0, y=0, length=20, width=10]",
    ]
