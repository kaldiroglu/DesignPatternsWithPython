"""Homework 3: read a file of records, one record per line.

Opening, reading line by line and closing are the same for every kind of record; only
`_parse` differs. The template method also gives a guarantee: the file is closed even when
`_parse` fails on a bad line. A subclass cannot forget to close it, because it never sees
the file.
"""

import io
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TextIO, final


class RecordFileReader[T](ABC):
    """The AbstractClass: `read_all` is the template method, marked `@final` for type
    checkers.
    """

    @final
    def read_all(self, source: TextIO) -> list[T]:
        """The template method: one record for each line that is not blank. Closes `source`."""
        with source:
            return [self._parse(line.rstrip("\n")) for line in source if line.strip()]

    @abstractmethod
    def _parse(self, line: str) -> T:
        """A primitive operation: turn one line into one record."""


@dataclass(frozen=True)
class Customer:
    """One customer record."""

    name: str
    city: str


class CustomerFileReader(RecordFileReader[Customer]):
    """Reads lines such as `Ayse;Istanbul`. A line without exactly one ';' is an error."""

    def _parse(self, line: str) -> Customer:
        parts = line.split(";")
        if len(parts) != 2:
            raise ValueError(f"not a customer: {line}")
        name, city = parts
        return Customer(name.strip(), city.strip())


def read_two_files() -> None:
    """Reads a file of customers, then a file with a bad line, which is still closed."""
    reader = CustomerFileReader()
    print(f"Customers: {reader.read_all(io.StringIO("Ayse;Istanbul\n\nDeniz ; Izmir\n"))}")

    bad = io.StringIO("Ayse;Istanbul\nnot a customer\n")
    try:
        reader.read_all(bad)
    except ValueError as error:
        print(f"Bad line: {error}")
    print(f"Reader closed after the bad line: {bad.closed}")
