"""The Bridge: a department's file manager holds a document store.

Two departments and three stores are five classes, and they make six pairs. A fourth store
is one class, and no retention rule changes.

Nothing here is called an adapter. An adapter makes an existing class fit the operations a
client expects, after both were written. `FileProvider` was designed together with
`FileManager`, so that the two could change independently. That is a Bridge.

The provider does not repeat the manager's operations. It offers storage primitive
operations (`open`, `read`, `write`, `versions`, `delete_version`), and each manager builds
its own work from them. `FileManager.save` writes a version and then applies the
department's retention rule: a rule written once that is right on every store. The stores
are kept in memory, so the example runs anywhere and a test can see what was stored.
"""

from abc import ABC, abstractmethod
from typing import ClassVar, Protocol, runtime_checkable


@runtime_checkable
class FileProvider(Protocol):
    """The Implementor: the primitive operations a document store offers."""

    @property
    def name(self) -> str: ...

    def open(self, path: str) -> str:
        """Opens a document, creating it if it does not exist, and returns a handle."""
        ...

    def read(self, handle: str) -> bytes:
        """The latest version's content."""
        ...

    def write(self, handle: str, content: bytes) -> int:
        """Stores the content as a new version and returns its number."""
        ...

    def versions(self, handle: str) -> list[int]:
        """The version numbers still held, oldest first. Deleted versions are not listed."""
        ...

    def delete_version(self, handle: str, version: int) -> None: ...


class InMemoryProvider:
    """What the three stores share. A real store would call its vendor here; these keep
    the documents in memory, in a `dict` of versions for each handle."""

    def __init__(self, name: str) -> None:
        self.name = name
        self._documents: dict[str, dict[int, bytes]] = {}
        self._last_version: dict[str, int] = {}

    def open(self, path: str) -> str:
        handle = f"{self.name}:{path}"
        self._documents.setdefault(handle, {})
        return handle

    def read(self, handle: str) -> bytes:
        stored = self._contents_of(handle)
        if not stored:
            raise LookupError(f"nothing stored at {handle}")
        return stored[max(stored)]

    def write(self, handle: str, content: bytes) -> int:
        stored = self._contents_of(handle)
        version = self._last_version.get(handle, 0) + 1
        self._last_version[handle] = version
        stored[version] = content
        return version

    def versions(self, handle: str) -> list[int]:
        return sorted(self._contents_of(handle))

    def delete_version(self, handle: str, version: int) -> None:
        if self._contents_of(handle).pop(version, None) is None:
            raise ValueError(f"no version {version} at {handle}")

    def _contents_of(self, handle: str) -> dict[int, bytes]:
        if handle not in self._documents:
            raise LookupError(f"open() first: {handle}")
        return self._documents[handle]


class EvernoteProvider(InMemoryProvider):
    """A ConcreteImplementor: the Evernote document store."""

    def __init__(self) -> None:
        super().__init__("Evernote")


class SharepointProvider(InMemoryProvider):
    """A ConcreteImplementor: the SharePoint document store."""

    def __init__(self) -> None:
        super().__init__("Sharepoint")


class FileNetProvider(InMemoryProvider):
    """A ConcreteImplementor: the FileNet document store."""

    def __init__(self) -> None:
        super().__init__("FileNet")


class FileManager(ABC):
    """The Abstraction: what a department does with its documents.

    It holds a `FileProvider` in a public attribute and never asks which one. The store can
    change on a manager that already exists: `finance.provider = FileNetProvider()`. Each
    department's retention rule is in a subclass, not in a provider.
    """

    retained_versions: ClassVar[int]
    """How many versions this department keeps."""

    def __init__(self, provider: FileProvider) -> None:
        self.provider = provider

    def read(self, path: str) -> str:
        return self.provider.read(self.provider.open(path)).decode()

    def save(self, path: str, content: str) -> int:
        """Stores a new version, then applies this department's retention rule."""
        handle = self.provider.open(path)
        version = self.provider.write(handle, content.encode())
        self._apply_retention(handle)
        return version

    def versions(self, path: str) -> list[int]:
        return self.provider.versions(self.provider.open(path))

    @abstractmethod
    def _apply_retention(self, handle: str) -> None:
        """Deletes the versions this department may not keep."""


class FinanceFileManager(FileManager):
    """A RefinedAbstraction: finance keeps seven years, which here is the last five
    versions. The rule is written once and is right on every store."""

    retained_versions = 5

    def _apply_retention(self, handle: str) -> None:
        for version in self.provider.versions(handle)[:-self.retained_versions]:
            self.provider.delete_version(handle, version)


class InsuranceFileManager(FileManager):
    """A RefinedAbstraction: insurance keeps only the current version and the one before
    it."""

    retained_versions = 2

    def _apply_retention(self, handle: str) -> None:
        for version in self.provider.versions(handle)[:-self.retained_versions]:
            self.provider.delete_version(handle, version)


def combinations() -> None:
    """Two departments over three stores: six pairs from five classes."""
    departments: list[type[FileManager]] = [FinanceFileManager, InsuranceFileManager]
    stores: list[FileProvider] = [EvernoteProvider(), SharepointProvider(), FileNetProvider()]

    for store in stores:
        finance = FinanceFileManager(store)
        insurance = InsuranceFileManager(store)

        for draft in range(1, 9):
            finance.save("q3-report", f"finance draft {draft}")
            insurance.save("policy-4417", f"insurance draft {draft}")

        print(f"{store.name:<12} finance keeps {finance.retained_versions}, "
              f"live versions {finance.versions('q3-report')}")
        print(f"{store.name:<12} insurance keeps {insurance.retained_versions}, "
              f"live versions {insurance.versions('policy-4417')}")
        print()

    print(f"{len(departments)} departments + {len(stores)} stores = "
          f"{len(departments) + len(stores)} classes, "
          f"{len(departments) * len(stores)} combinations.")
    print("A fourth store is one class, and no retention rule is touched.")


def swap() -> None:
    """The same manager object moves to another store while the program runs."""
    finance = FinanceFileManager(EvernoteProvider())
    finance.save("memo", "written on Evernote")
    finance.provider = FileNetProvider()
    finance.save("memo", "written on FileNet")
    print("The same manager object, moved between stores at run time:")
    print(f"  {finance.read('memo')}")
