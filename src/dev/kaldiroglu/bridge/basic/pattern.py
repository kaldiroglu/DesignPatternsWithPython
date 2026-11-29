"""The pattern with no story around it. The Bridge: the implementation is held in an
attribute of the refinement.

Two refinements and two implementations are four classes here; `problem` needs six for the
same four pairs. A third implementation adds one class here, and two there.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.bridge.basic import problem


@runtime_checkable
class AnAbstractionImplementation(Protocol):
    """The Implementor."""

    def doing_it(self) -> None: ...


class AConcreteImplementation1:
    """A ConcreteImplementor."""

    def doing_it(self) -> None:
        print("  AConcreteImplementation1: I am doing it!")


class AConcreteImplementation2:
    """A ConcreteImplementor."""

    def doing_it(self) -> None:
        print("  AConcreteImplementation2: I am doing it!")


class AnAbstraction(ABC):
    """The Abstraction: it holds an implementation and never asks which one."""

    def __init__(self, implementation: AnAbstractionImplementation) -> None:
        self.implementation = implementation

    @abstractmethod
    def do_it(self) -> None: ...


class ASubAbstraction(AnAbstraction):
    """A RefinedAbstraction. Its own work runs first, then the implementation's."""

    def do_it(self) -> None:
        print("ASubAbstraction: I am the first refinement.")
        self.implementation.doing_it()


class AnotherSubAbstraction(AnAbstraction):
    """A second RefinedAbstraction. It cost one class, and it works with every
    implementation."""

    def do_it(self) -> None:
        print("AnotherSubAbstraction: I am the second refinement.")
        self.implementation.doing_it()
        self.implementation.doing_it()  # a refinement may use a primitive more than once


@dataclass
class Client:
    """The Client: it holds an abstraction and starts it."""

    an_abstraction: AnAbstraction

    def start(self) -> None:
        self.an_abstraction.do_it()


def every_combination() -> None:
    """Every refinement over every implementation, from four classes."""
    implementations: list[AnAbstractionImplementation] = [
        AConcreteImplementation1(), AConcreteImplementation2()]
    refinements = AnAbstraction.__subclasses__()

    for implementation in implementations:
        for refinement in refinements:
            Client(refinement(implementation)).start()

    print()
    print(f"{len(refinements)} abstractions + {len(implementations)} implementations = "
          f"{len(refinements) + len(implementations)} classes, "
          f"{len(refinements) * len(implementations)} combinations.")
    naive = problem.AnAbstraction.__subclasses__()
    leaves = [leaf for refinement in naive for leaf in refinement.__subclasses__()]
    print(f"basic.problem needs {len(naive) + len(leaves)} classes for the same four "
          "combinations.")
