"""A person who passes each greeting to the current emotional state.

`Person` is the Context, `EmotionalState` the State, and `HappyState` and `SadState` the
ConcreteStates. The caller changes the state by setting `person.emotional_state`; the
states never change it. The person holds a state and is not one: it does not inherit from
`EmotionalState`, though it has the same two methods.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@runtime_checkable
class EmotionalState(Protocol):
    """The State: how a person greets in one mood."""

    def say_hello(self) -> str: ...

    def say_goodbye(self) -> str: ...


class HappyState:
    """A ConcreteState: a happy greeting."""

    def say_hello(self) -> str:
        return "Hello, friend!"

    def say_goodbye(self) -> str:
        return "Bye, friend!"


class SadState:
    """A ConcreteState: a sad greeting."""

    def say_hello(self) -> str:
        return "Hello. Sniff, sniff."

    def say_goodbye(self) -> str:
        return "Bye. Sniff, sniff."


@dataclass
class Person:
    """The Context. It passes each greeting to its emotional state, which the caller sets."""

    emotional_state: EmotionalState

    def say_hello(self) -> str:
        return self.emotional_state.say_hello()

    def say_goodbye(self) -> str:
        return self.emotional_state.say_goodbye()


def happy_then_sad() -> None:
    """A person greets while happy, then the caller makes the person sad and it greets again."""
    person = Person(HappyState())
    print(f"Hello in happy state: {person.say_hello()}")
    print(f"Goodbye in happy state: {person.say_goodbye()}")

    print()

    person.emotional_state = SadState()
    print(f"Hello in sad state: {person.say_hello()}")
    print(f"Goodbye in sad state: {person.say_goodbye()}")
