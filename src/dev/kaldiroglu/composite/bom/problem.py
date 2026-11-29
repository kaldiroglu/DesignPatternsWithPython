"""The bill of materials without the pattern: a part and an assembly with no common type.

The design follows the sentence "an assembly contains parts and sub-assemblies", so
`Assembly` keeps two child lists, `parts` and `sub_assemblies`. It gives the right totals.
What it costs shows in four places:

- Every walk, in every client, must visit both lists. Forget one and the answer is wrong,
  with no error.
- There is no place for a quantity. Thirty-two spokes are thirty-two entries in `parts`,
  and two wheels are two `Assembly` objects built the same way.
- So nothing is shared. A change to one wheel does not reach the other.
- No operation can be a method on "a thing in the bill of materials", because there is no
  such type. `naive_total_cost`, `naive_part_count` and `naive_total_weight_grams` are
  functions that take any object and test its type, and each one is the same walk.

`naive_catalog` builds the sample bicycle in this design and holds its runs. `solution` and
`assembly` are the same bicycle as a Composite.
"""

from dataclasses import dataclass, field
from typing import Self

from dev.kaldiroglu.composite.bom.domain import (
    SHIPPING_RATE_PER_KILO,
    AssemblySpec,
    Money,
    PartSpec,
    ServiceSpec,
)


@dataclass(frozen=True, eq=False)
class Part:
    """A purchased part. It is small and correct; what it lacks is a type it shares with
    `Assembly`, so no client can be written for "a thing in a bill of materials"."""

    part_number: str
    name: str
    unit_cost: Money
    weight_grams: int

    @classmethod
    def from_spec(cls, spec: PartSpec) -> Self:
        return cls(spec.part_number, spec.name, spec.unit_cost, spec.weight_grams)


@dataclass(frozen=True, eq=False)
class Service:
    """A third kind of item, added later: a subcontracted operation such as powder coating.

    `Assembly` cannot hold one, because its two lists hold parts and assemblies. And each of
    the three walks raises `ValueError` for it, until somebody adds a branch to each.
    """

    part_number: str
    name: str
    fee: Money

    @classmethod
    def from_spec(cls, spec: ServiceSpec) -> Self:
        return cls(spec.part_number, spec.name, spec.fee)


@dataclass(eq=False)
class Assembly:
    """An assembly with two child lists, because no type covers both parts and assemblies.

    The lists are public and can be changed by anyone. The operations that matter live
    outside this class, so it cannot react to a change, and there is nothing to protect.
    """

    part_number: str
    name: str
    assembly_cost: Money
    assembly_weight_grams: int
    parts: list[Part] = field(default_factory=list)
    sub_assemblies: list[Assembly] = field(default_factory=list)

    @classmethod
    def from_spec(cls, spec: AssemblySpec) -> Self:
        return cls(spec.part_number, spec.name, spec.assembly_cost, spec.assembly_weight_grams)

    def add_part(self, part: Part, quantity: int = 1) -> None:
        """Adds `part` `quantity` times, because a quantity has nowhere else to live."""
        self.parts.extend([part] * quantity)

    def add_sub_assembly(self, sub_assembly: Assembly) -> None:
        self.sub_assemblies.append(sub_assembly)


def naive_total_cost(node: object) -> Money:
    """The total cost of a part or an assembly: walk 1.

    It takes `object`, because no narrower type covers both. Raises `ValueError` for anything
    else, and that includes `Service`, which arrived later.
    """
    if isinstance(node, Part):
        return node.unit_cost
    if isinstance(node, Assembly):
        total = node.assembly_cost
        for part in node.parts:  # the first list
            total += part.unit_cost
        for sub in node.sub_assemblies:  # the second list
            total += naive_total_cost(sub)
        return total
    raise ValueError(f"naive_total_cost cannot cost a {type(node).__name__}")


def naive_part_count(node: object) -> int:
    """The number of purchased parts in a part or an assembly: walk 2.

    The same walk as `naive_total_cost`, with the figure changed. Only a line-by-line
    comparison shows that both visit the same nodes.
    """
    if isinstance(node, Part):
        return 1
    if isinstance(node, Assembly):
        total = len(node.parts)
        for sub in node.sub_assemblies:
            total += naive_part_count(sub)
        return total
    raise ValueError(f"naive_part_count cannot count a {type(node).__name__}")


def naive_total_weight_grams(node: object) -> int:
    """The mass of a part or an assembly, in grams: walk 3, written later for shipping.

    Nothing from the costing walk could be reused, because the walk and the figure it adds
    up are written together. So the walk is written a third time.
    """
    if isinstance(node, Part):
        return node.weight_grams
    if isinstance(node, Assembly):
        total = node.assembly_weight_grams
        for part in node.parts:
            total += part.weight_grams
        for sub in node.sub_assemblies:
            total += naive_total_weight_grams(sub)
        return total
    raise ValueError(f"naive_total_weight_grams cannot weigh a {type(node).__name__}")


WALKS = (naive_total_cost, naive_part_count, naive_total_weight_grams)
"""The three functions that each walk both child lists."""


def naive_shipping_estimate(node: object) -> Money:
    """What it costs to ship a part or an assembly, for each started kilo."""
    kilos = max(1, (naive_total_weight_grams(node) + 999) // 1000)
    return SHIPPING_RATE_PER_KILO * kilos


def list_entries(assembly: Assembly) -> int:
    """How many child-list entries a walk of the whole assembly visits."""
    return (len(assembly.parts) + len(assembly.sub_assemblies)
            + sum(list_entries(sub) for sub in assembly.sub_assemblies))
