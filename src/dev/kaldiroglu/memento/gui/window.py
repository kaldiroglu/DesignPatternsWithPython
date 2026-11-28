"""A window whose state is one frozen value, kept by a memento.

The window holds its whole state as one `GuiComponentState`, a frozen dataclass. A move or
a resize makes a new state with `dataclasses.replace`; nothing changes the old one. So a
memento can hold the state itself, without a copy: later changes cannot reach it.

`GuiComponent.Memento` has one underscore attribute, `_state`, and nothing to call. The
caretaker, the run `move_and_undo`, keeps it and passes it back. The underscore tells it not
to read `_state`; Python does not stop it, and a type checker and the reader enforce it.
"""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class GuiComponentState:
    """The state of a window, as one value that cannot change."""

    x: int
    y: int
    length: int
    width: int


class GuiComponent:
    """The Originator: a window with a position and a size."""

    @dataclass(frozen=True, slots=True, repr=False, eq=False)
    class Memento:
        """The Memento: one state, in an underscore attribute, with nothing to call."""

        _state: GuiComponentState

    def __init__(self, name: str, x: int, y: int, length: int, width: int) -> None:
        self._name = name
        self._state = GuiComponentState(x, y, length, width)

    @property
    def name(self) -> str:
        return self._name

    def move_to(self, x: int, y: int) -> None:
        """Moves the window. The only way to change its position."""
        self._state = replace(self._state, x=x, y=y)

    def resize(self, length: int, width: int) -> None:
        """Changes the window's size. The only way to change its length and width."""
        self._state = replace(self._state, length=length, width=width)

    def create_memento(self) -> GuiComponent.Memento:
        return GuiComponent.Memento(self._state)

    def restore(self, memento: GuiComponent.Memento) -> None:
        self._state = memento._state

    def __str__(self) -> str:
        state = self._state
        return (f"GuiComponent [name={self._name}, x={state.x}, y={state.y}, "
                f"length={state.length}, width={state.width}]")


def move_and_undo() -> None:
    """The caretaker keeps the memento while the window moves and resizes, then gives it back."""
    window = GuiComponent("window", 0, 0, 20, 10)
    print(window)

    saved = window.create_memento()

    window.move_to(20, 0)
    window.resize(40, 10)
    print(window)

    window.restore(saved)
    print(window)
