"""Homework 1, the statement run: three documents over three media, one of them a screen
reader.

The screen reader decides what `Medium` may hold. A first draft has `draw_box`, `set_font`,
`new_page` and `margin`, and each of those is a question about paper. A voice has no page,
no font and no margin. What a voice can answer describes meaning, not ink: `heading`,
`field`, `row`, `total`. That is the test for what belongs on an Implementor.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Protocol, final, runtime_checkable


@runtime_checkable
class Medium(Protocol):
    """The Implementor: everything a document may ask of what it is rendered on."""

    def heading(self, level: int, text: str) -> None: ...

    def field(self, label: str, value: str) -> None: ...

    def row(self, *cells: str) -> None: ...

    def total(self, label: str, amount: str) -> None: ...

    @property
    def output(self) -> str:
        """Everything rendered so far."""
        ...


class HtmlMedium:
    """A ConcreteImplementor: HTML."""

    def __init__(self) -> None:
        self._parts: list[str] = []

    def heading(self, level: int, text: str) -> None:
        self._parts.append(f"<h{level}>{text}</h{level}>\n")

    def field(self, label: str, value: str) -> None:
        self._parts.append(f"<p><b>{label}:</b> {value}</p>\n")

    def row(self, *cells: str) -> None:
        self._parts.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>\n")

    def total(self, label: str, amount: str) -> None:
        self._parts.append(f'<p class="total">{label}: {amount}</p>\n')

    @property
    def output(self) -> str:
        return "".join(self._parts)


class PlainTextMedium:
    """A ConcreteImplementor: fixed-width text, for the body of an email."""

    def __init__(self) -> None:
        self._parts: list[str] = []

    def heading(self, level: int, text: str) -> None:
        underline = "=" if level == 1 else "-"
        self._parts.append(f"{text}\n{underline * len(text)}\n")

    def field(self, label: str, value: str) -> None:
        self._parts.append(f"{label + ':':<18} {value}\n")

    def row(self, *cells: str) -> None:
        self._parts.append(f"  {'   '.join(cells)}\n")

    def total(self, label: str, amount: str) -> None:
        self._parts.append(f"{label.upper() + ':':<18} {amount}\n")

    @property
    def output(self) -> str:
        return "".join(self._parts)


class SpokenMedium:
    """A ConcreteImplementor: what a screen reader says. It has no page, no column and no
    font, so a primitive operation that named one would have to be faked here."""

    def __init__(self) -> None:
        self._parts: list[str] = []

    def heading(self, level: int, text: str) -> None:
        self._parts.append(f"{'Document' if level == 1 else 'Section'}: {text}. ")

    def field(self, label: str, value: str) -> None:
        self._parts.append(f"{label}, {value}. ")

    def row(self, *cells: str) -> None:
        self._parts.append(f"Line: {', '.join(cells)}. ")

    def total(self, label: str, amount: str) -> None:
        self._parts.append(f"{label} of {amount}. ")

    @property
    def output(self) -> str:
        return "".join(self._parts).strip()


@dataclass
class Document(ABC):
    """The Abstraction: a document that can be rendered on any `Medium`. It holds a medium
    and never asks which one."""

    medium: Medium

    @final
    def render(self) -> str:
        """Writes this document on its medium and returns what the medium produced."""
        self._body()
        return self.medium.output

    @abstractmethod
    def _body(self) -> None:
        """The document's own content, written only in the medium's primitive
        operations."""


@dataclass
class Invoice(Document):
    """A RefinedAbstraction: what we are owed, and for what."""

    number: str
    customer: str
    lines: tuple[tuple[str, ...], ...]
    total: str

    def _body(self) -> None:
        self.medium.heading(1, f"Invoice {self.number}")
        self.medium.field("Customer", self.customer)
        self.medium.heading(2, "Items")
        for line in self.lines:
            self.medium.row(*line)
        self.medium.total("Amount due", self.total)


@dataclass
class AccountStatement(Document):
    """A RefinedAbstraction: what moved, and where it left the balance."""

    account: str
    period: str
    movements: tuple[tuple[str, ...], ...]
    closing: str

    def _body(self) -> None:
        self.medium.heading(1, "Account statement")
        self.medium.field("Account", self.account)
        self.medium.field("Period", self.period)
        self.medium.heading(2, "Movements")
        for movement in self.movements:
            self.medium.row(*movement)
        self.medium.total("Closing balance", self.closing)


@dataclass
class DunningLetter(Document):
    """A RefinedAbstraction: a polite letter about an unpaid invoice."""

    customer: str
    invoice_number: str
    amount: str
    days_overdue: int

    def _body(self) -> None:
        self.medium.heading(1, "Payment reminder")
        self.medium.field("Customer", self.customer)
        self.medium.field("Invoice", self.invoice_number)
        self.medium.field("Days overdue", str(self.days_overdue))
        self.medium.total("Amount outstanding", self.amount)


LINES = (("Consultancy, March", "8 days", "24,000.00"), ("Travel", "1 trip", "1,450.00"))


def invoice(medium: Medium) -> Invoice:
    return Invoice(medium, "4417", "Bora Yilmaz", LINES, "25,450.00")


def one_invoice_three_media() -> None:
    """One Invoice class, rendered on HTML, plain text and speech."""
    print("--- HTML ---")
    print(invoice(HtmlMedium()).render())

    print("--- plain text ---")
    print(invoice(PlainTextMedium()).render())

    print("--- spoken ---")
    print(invoice(SpokenMedium()).render())

    print("\n--- a different document, the same three media ---")
    print(DunningLetter(SpokenMedium(), "Bora Yilmaz", "4417", "25,450.00", 34).render())

    documents = Document.__subclasses__()
    media = [HtmlMedium, PlainTextMedium, SpokenMedium]
    print(f"\n{len(documents)} documents + {len(media)} media = "
          f"{len(documents) + len(media)} classes, not {len(documents)} x {len(media)} = "
          f"{len(documents) * len(media)}.")
    print("A fourth medium is one class, and no document is touched.")
