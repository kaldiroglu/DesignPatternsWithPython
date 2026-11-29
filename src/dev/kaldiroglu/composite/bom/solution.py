"""The bill of materials as a Composite: one component type, and the walk written once.

| GoF role  | Class                 |
|-----------|-----------------------|
| Component | `BomComponent`        |
| Leaf      | `Part`, `Service`     |
| Composite | `Assembly`, in `assembly` |
| Client    | the runs in `product_catalog`, and `shipping_estimate` |

`BomComponent` is an abstract base class, because the Component here carries shared state
(the part number and the name) and shared behavior (`lines`, the cycle search and the tree
printer) that every part and assembly inherits.

Child management is declared on `Assembly` only, not on `BomComponent`. That is the safe
side of GoF implementation issue 4 (declaring the child management operations), p. 167:
`add` does not exist on a part, so a type checker refuses `spoke.add(rim)`. A bill of
materials is edited by a small amount of engineering-change code that knows it holds an
assembly, while the many clients that only read it (costing, shipping, reports) call the
queries and lose nothing.

The quantity is on the edge, in `BomLine`, so one `Assembly` object serves every parent
that needs it: the two wheels of the bicycle are one object, used twice. Three GoF
implementation issues follow from that sharing, and all three are in `Assembly`:

- GoF implementation issue 2 (sharing components), p. 166: one wheel, two parents' lines.
- GoF implementation issue 7 (caching to improve performance), p. 169: each roll-up is
  kept until something below it changes.
- GoF implementation issue 1 (explicit parent references), p. 166: a change must reach
  every cached total above it, so an assembly keeps a list of its parents, not one parent.
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Self

from dev.kaldiroglu.composite.bom.domain import Money, PartSpec, ServiceSpec


class BomComponent(ABC):
    """The Component: one entry in a bill of materials, a part or an assembly.

    The questions the business asks (what does it cost, what does it weigh, how many parts
    is it, and what is its structure) are answered the same way for one bearing and for a
    finished bicycle, so no client asks "part or assembly?".
    """

    def __init__(self, part_number: str, name: str) -> None:
        self.part_number = part_number
        self.name = name

    @property
    @abstractmethod
    def total_cost(self) -> Money:
        """The cost of this component and everything inside it."""

    @property
    @abstractmethod
    def total_weight_grams(self) -> int:
        """The mass of this component and everything inside it, in grams."""

    @property
    @abstractmethod
    def part_count(self) -> int:
        """The purchased parts inside this component, counting quantities."""

    @property
    def lines(self) -> tuple[BomLine, ...]:
        """The lines this component is made of: none for a part.

        A read-only view of the children is safe to offer on a leaf, and it lets a client
        walk any subtree without a type test.
        """
        return ()

    def __iter__(self) -> Iterator[BomLine]:
        return iter(self.lines)

    @property
    def is_assembly(self) -> bool:
        """Whether this component can hold other components."""
        return False

    def _contains_deep(self, target: BomComponent) -> bool:
        """Whether `target` is anywhere below this component. A part has no lines, so it
        answers `False` with no special case."""
        return any(line.component is target or line.component._contains_deep(target)
                   for line in self.lines)

    def to_tree(self) -> str:
        """This component and everything below it, one indented line each."""
        return "\n".join(self._tree_lines("", 1))

    def _tree_lines(self, indent: str, quantity: int) -> Iterator[str]:
        times = f"{quantity}x " if quantity > 1 else ""
        yield (f"{indent}{times}{self.name} [{self.part_number}]  "
               f"cost {self.total_cost * quantity}, {self.total_weight_grams * quantity} g")
        for line in self.lines:
            yield from line.component._tree_lines(indent + "    ", line.quantity)


@dataclass(frozen=True)
class BomLine:
    """One line of a bill of materials: a component, and how many of it the parent needs.

    The quantity is on the line, not on the component, so one component can be on the lines
    of several parents. GoF implementation issue 2 (sharing components), p. 166, and on
    p. 167 GoF point to Flyweight (195) for sharing taken further.
    """

    component: BomComponent
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity < 1:
            raise ValueError(f"quantity must be at least 1, was {self.quantity}")

    @property
    def extended_cost(self) -> Money:
        """The child's total cost, times the quantity."""
        return self.component.total_cost * self.quantity

    @property
    def extended_weight_grams(self) -> int:
        return self.component.total_weight_grams * self.quantity

    @property
    def extended_part_count(self) -> int:
        return self.component.part_count * self.quantity


class Part(BomComponent):
    """A Leaf: a purchased part, such as a rim, a spoke or a bearing. It answers every
    question from its own two figures, and the walk stops here."""

    def __init__(self, part_number: str, name: str, unit_cost: Money, weight_grams: int) -> None:
        if weight_grams < 0:
            raise ValueError("weight must not be negative")
        super().__init__(part_number, name)
        self.unit_cost = unit_cost
        self._weight_grams = weight_grams

    @classmethod
    def from_spec(cls, spec: PartSpec) -> Self:
        return cls(spec.part_number, spec.name, spec.unit_cost, spec.weight_grams)

    @property
    def total_cost(self) -> Money:
        return self.unit_cost

    @property
    def total_weight_grams(self) -> int:
        return self._weight_grams

    @property
    def part_count(self) -> int:
        return 1


class Service(BomComponent):
    """A second kind of Leaf, written after everything else: a subcontracted operation.

    It answers the three questions in its own way: a fee, no grams, and no parts. This class
    is the whole change. No client and no other class was edited, because they were all
    written for `BomComponent`. GoF Consequences, p. 166: "Newly defined Composite or Leaf
    subclasses work automatically with existing structures and client code."
    """

    def __init__(self, part_number: str, name: str, fee: Money) -> None:
        super().__init__(part_number, name)
        self.fee = fee

    @classmethod
    def from_spec(cls, spec: ServiceSpec) -> Self:
        return cls(spec.part_number, spec.name, spec.fee)

    @property
    def total_cost(self) -> Money:
        return self.fee

    @property
    def total_weight_grams(self) -> int:
        """An operation adds no mass."""
        return 0

    @property
    def part_count(self) -> int:
        """An operation is not a purchased part."""
        return 0
