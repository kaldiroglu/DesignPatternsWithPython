"""The pattern with no story around it. The design without the pattern: the implementation
is a subclass of the refinement.

Below `AnAbstraction`, the implementation is chosen by the class that is created. So every
pair of refinement and implementation needs a class of its own.

Problem: two refinements and two implementations are four leaf classes, plus the two
refinements, six in all. A third implementation costs two more classes, one for each
refinement. Nothing here can change its implementation once it exists.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


class AnAbstraction(ABC):
    """The Abstraction: the operation every client calls."""

    @abstractmethod
    def do_it(self) -> None: ...


class ASubAbstraction(AnAbstraction):
    """A refinement. It cannot do anything itself: the implementation is a subclass."""

    def do_it(self) -> None:
        print("ASubAbstraction: I am the first refinement, and I do nothing.")


class AnotherSubAbstraction(AnAbstraction):
    """A second refinement, which is why this module needs four leaf classes."""

    def do_it(self) -> None:
        print("AnotherSubAbstraction: I am the second refinement, and I do nothing.")


class AConcreteImplementation1(ASubAbstraction):
    """One cell of the grid: the first refinement, done the first way. This
    implementation is a refinement, so changing the implementation changes the class."""

    def do_it(self) -> None:
        print("ASubAbstraction, implementation 1: I am doing it!")


class AConcreteImplementation2(ASubAbstraction):
    """The first refinement, done the second way."""

    def do_it(self) -> None:
        print("ASubAbstraction, implementation 2: I am doing it!")


class AnotherConcreteImplementation1(AnotherSubAbstraction):
    """The second refinement, done the first way, written again for it."""

    def do_it(self) -> None:
        print("AnotherSubAbstraction, implementation 1: I am doing it!")


class AnotherConcreteImplementation2(AnotherSubAbstraction):
    """The second refinement, done the second way, written again for it."""

    def do_it(self) -> None:
        print("AnotherSubAbstraction, implementation 2: I am doing it!")


@dataclass
class Client:
    """The Client: it holds an abstraction and starts it."""

    an_abstraction: AnAbstraction

    def start(self) -> None:
        self.an_abstraction.do_it()


def every_combination() -> None:
    """Every refinement with every implementation, one class each."""
    every_combination: list[AnAbstraction] = [
        AConcreteImplementation1(), AConcreteImplementation2(),
        AnotherConcreteImplementation1(), AnotherConcreteImplementation2()]
    for each in every_combination:
        Client(each).start()

    refinements = AnAbstraction.__subclasses__()
    leaves = [leaf for refinement in refinements for leaf in refinement.__subclasses__()]
    implementations = len(leaves) // len(refinements)
    print()
    print(f"{len(refinements)} refinements x {implementations} implementations = "
          f"{len(leaves)} leaf classes,")
    print(f"plus the {len(refinements)} refinements themselves = "
          f"{len(leaves) + len(refinements)}.")
    print(f"A third implementation costs {len(refinements)} more. basic.pattern would cost 1.")
