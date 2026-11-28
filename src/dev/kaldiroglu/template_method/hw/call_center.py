"""Homework 1: bring a call center's call records into the company's own system.

The five steps are fixed: retrieve the metadata, store it, retrieve the audio, verify the
audio against the metadata, store the audio. Only the two "retrieve" steps depend on the
call center, so only they are primitive operations. `CallImport.run` is the template
method, and the verification is a private method that no call center can skip.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import final


@dataclass(frozen=True)
class CallRecord:
    """What a call center says about one call: its id and how long it lasted."""

    id: str
    seconds: int


@dataclass(frozen=True)
class Recording:
    """The audio of one call, with the length the audio really has."""

    call_id: str
    seconds: int


class CallImport(ABC):
    """The AbstractClass: the import of one call center's calls.

    `run` is the template method, marked `@final` for type checkers. The verification is
    `__verify`, with two leading underscores: Python changes the name to
    `_CallImport__verify`, so a subclass that writes its own `__verify` gets a different
    name and does not replace this one.
    """

    def __init__(self) -> None:
        self._stored: list[str] = []
        self._rejected: list[str] = []

    @final
    def run(self) -> None:
        """The template method."""
        records = self._retrieve_metadata()
        self._stored.extend(f"metadata {record.id}" for record in records)
        for record in records:
            if self.__verify(record, self._retrieve_audio(record)):
                self._stored.append(f"audio {record.id}")
            else:
                self._rejected.append(record.id)

    @abstractmethod
    def _retrieve_metadata(self) -> list[CallRecord]:
        """A primitive operation: depends on the call center."""

    @abstractmethod
    def _retrieve_audio(self, record: CallRecord) -> Recording | None:
        """A primitive operation: depends on the call center."""

    def __verify(self, record: CallRecord, audio: Recording | None) -> bool:
        """The same for every call center: the audio must be the call it claims to be."""
        return (audio is not None and audio.call_id == record.id
                and audio.seconds == record.seconds)

    @property
    def stored(self) -> tuple[str, ...]:
        return tuple(self._stored)

    @property
    def rejected(self) -> tuple[str, ...]:
        return tuple(self._rejected)


class IstanbulCallCenter(CallImport):
    """One call center. In a real system the two methods would call its web service."""

    def _retrieve_metadata(self) -> list[CallRecord]:
        return [CallRecord("IST-1", 120), CallRecord("IST-2", 45)]

    def _retrieve_audio(self, record: CallRecord) -> Recording:
        return Recording(record.id, record.seconds)


class AnkaraCallCenter(CallImport):
    """A second call center. Its audio for one call is cut short, so the standard
    verification step rejects it. The call center's code cannot skip that step.
    """

    def _retrieve_metadata(self) -> list[CallRecord]:
        return [CallRecord("ANK-1", 300), CallRecord("ANK-2", 60)]

    def _retrieve_audio(self, record: CallRecord) -> Recording:
        seconds = 30 if record.id == "ANK-2" else record.seconds
        return Recording(record.id, seconds)


class IzmirCallCenter(CallImport):
    """The third call center. It has no calls today."""

    def _retrieve_metadata(self) -> list[CallRecord]:
        return []

    def _retrieve_audio(self, record: CallRecord) -> Recording:
        return Recording(record.id, record.seconds)


def _listed(items: tuple[str, ...]) -> str:
    return f"[{', '.join(items)}]"


def import_three_call_centers() -> None:
    """Imports the calls of three call centers; one of Ankara's recordings is rejected."""
    for call_import in (IstanbulCallCenter(), AnkaraCallCenter(), IzmirCallCenter()):
        call_import.run()
        print(f"{type(call_import).__name__}: stored {_listed(call_import.stored)}, "
              f"rejected {_listed(call_import.rejected)}")
