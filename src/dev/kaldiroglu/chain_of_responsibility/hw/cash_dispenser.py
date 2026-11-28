"""Homework 3: a cash machine. Each slot holds one kind of note, pays out as many as it can,
and passes the rest of the amount to the next slot.

Every link handles part of the request. What is left at the end of the chain cannot be
paid. Each slot decides alone, taking the largest notes first, so the chain can fail where
another split of notes would work: 260 leaves 10 after 200 and 50, although
100 + 100 + 20 + 20 + 20 is 260.
"""

from dataclasses import dataclass, field


@dataclass(eq=False)
class NoteSlot:
    """A slot for one kind of note, and the next slot in the machine."""

    note: int
    _next: NoteSlot | None = field(default=None, init=False, repr=False)

    def then(self, slot: NoteSlot) -> NoteSlot:
        """Links the next slot and returns it, so a machine can be written in one line."""
        self._next = slot
        return slot

    def pay(self, amount: int) -> list[str]:
        """The notes this slot and the slots after it pay, and what is left unpaid."""
        count, rest = divmod(amount, self.note)
        paid = [f"{count} x {self.note}"] if count else []
        if rest == 0:
            return paid
        if self._next is None:
            return [*paid, f"{rest} cannot be paid"]
        return [*paid, *self._next.pay(rest)]


def three_amounts() -> None:
    """Pays 370, 380 and 260 from slots of 200, 100, 50 and 20; two leave 10 unpaid."""
    machine = NoteSlot(200)
    machine.then(NoteSlot(100)).then(NoteSlot(50)).then(NoteSlot(20))

    for amount in (370, 380, 260):
        print(f"{amount}: [{', '.join(machine.pay(amount))}]")
