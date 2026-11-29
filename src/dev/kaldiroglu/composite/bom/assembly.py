"""The Composite of the bill of materials: an assembly, made of lines.

Child management is declared here and not on `BomComponent`: the safe side of GoF
implementation issue 4 (declaring the child management operations), p. 167. The lines
share their components, so each roll-up is kept and cleared upward through the parents:
GoF implementation issue 2 (sharing components), issue 7 (caching to improve performance)
and issue 1 (explicit parent references). The Component and the two leaves are in
`solution`.
"""

from typing import Self

from dev.kaldiroglu.composite.bom.domain import AssemblySpec, Money
from dev.kaldiroglu.composite.bom.solution import BomComponent, BomLine


class Assembly(BomComponent):
    """The Composite: a sub-assembly or a finished product.

    Each roll-up is the assembly's own share plus the sum over its lines. A line may hold a
    part or another assembly, so the sum goes as deep as the product does. Each roll-up is
    kept after it is worked out, and `_invalidate` clears it, and every total above it, when
    anything below changes.
    """

    def __init__(self, part_number: str, name: str,
                 assembly_cost: Money = Money(), assembly_weight_grams: int = 0) -> None:
        if assembly_weight_grams < 0:
            raise ValueError("weight must not be negative")
        super().__init__(part_number, name)
        self.assembly_cost = assembly_cost
        self._assembly_weight_grams = assembly_weight_grams
        self._lines: list[BomLine] = []
        self._parents: list[Assembly] = []
        # The kept roll-ups; None means "not worked out since the last change".
        self._cost: Money | None = None
        self._weight_grams: int | None = None
        self._part_count: int | None = None

    @classmethod
    def from_spec(cls, spec: AssemblySpec) -> Self:
        return cls(spec.part_number, spec.name, spec.assembly_cost, spec.assembly_weight_grams)

    # Child management: declared here, on the Composite, and not on BomComponent.

    def add(self, component: BomComponent, quantity: int = 1) -> Self:
        """Adds `quantity` of `component`, and returns this assembly so that lines can be
        chained. Raises `ValueError` if the component is already a line here, or if adding
        it would make the structure contain itself."""
        if self._line_of(component) is not None:
            raise ValueError(f"component {component.part_number} is already a line of "
                             f"{self.part_number}; change its quantity instead")
        if component is self or component._contains_deep(self):
            # Without this check a product could contain itself, and every roll-up would
            # recurse until the interpreter stops it.
            raise ValueError(f"adding {component.part_number} to {self.part_number} "
                             "would create a cycle in the product structure")
        self._lines.append(BomLine(component, quantity))
        if isinstance(component, Assembly):
            component._parents.append(self)
        self._invalidate()
        return self

    def remove(self, component: BomComponent) -> bool:
        """Removes the line of `component`, and returns whether there was one."""
        line = self._line_of(component)
        if line is None:
            return False
        self._lines.remove(line)
        if isinstance(component, Assembly):
            component._parents.remove(self)
        self._invalidate()
        return True

    def change_quantity(self, component: BomComponent, quantity: int) -> None:
        """Gives the line of `component` a new quantity: the everyday engineering change."""
        line = self._line_of(component)
        if line is None:
            raise ValueError(f"{component.part_number} is not a line of {self.part_number}")
        self._lines[self._lines.index(line)] = BomLine(component, quantity)
        self._invalidate()

    # The roll-ups: the assembly's own share plus the sum over the lines.

    @property
    def total_cost(self) -> Money:
        if self._cost is None:
            self._cost = sum((line.extended_cost for line in self._lines), self.assembly_cost)
        return self._cost

    @property
    def total_weight_grams(self) -> int:
        if self._weight_grams is None:
            self._weight_grams = self._assembly_weight_grams + sum(
                line.extended_weight_grams for line in self._lines)
        return self._weight_grams

    @property
    def part_count(self) -> int:
        if self._part_count is None:
            self._part_count = sum(line.extended_part_count for line in self._lines)
        return self._part_count

    @property
    def lines(self) -> tuple[BomLine, ...]:
        return tuple(self._lines)

    def __len__(self) -> int:
        return len(self._lines)

    @property
    def is_assembly(self) -> bool:
        return True

    @property
    def parents(self) -> tuple[Assembly, ...]:
        """The assemblies that hold this one directly, in the order they added it."""
        return tuple(self._parents)

    @property
    def is_cost_cached(self) -> bool:
        """Whether the total cost is kept, so a test can watch the cache."""
        return self._cost is not None

    def _invalidate(self) -> None:
        """Clears this assembly's kept roll-ups and those of every assembly above it.

        A change deep in the tree makes the totals higher up wrong, so the change must
        travel up. The cycle check in `add` is what makes this walk end.
        """
        self._cost = self._weight_grams = self._part_count = None
        for parent in self._parents:
            parent._invalidate()

    def _line_of(self, component: BomComponent) -> BomLine | None:
        return next((line for line in self._lines if line.component is component), None)
