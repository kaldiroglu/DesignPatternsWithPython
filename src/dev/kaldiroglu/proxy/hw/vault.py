"""Homework 3, a smart reference: a handle to a stored document that several people hold.

| GoF role    | Class                   |
|-------------|-------------------------|
| Subject     | `Document`, a protocol  |
| RealSubject | `StoredDocument`        |
| Proxy       | `DocumentHandle`        |

GoF's fourth kind (Proxy, Applicability, p. 209): "A smart reference is a replacement for
a bare pointer that performs additional actions when an object is accessed." GoF list three
such actions, and `DocumentHandle` does all three:

- it counts the holders, so the document is closed only when the last holder lets go;
- it opens the stored document on the first read or write, not before: a virtual proxy
  inside the smart reference;
- it keeps a lock, so a second writer is refused instead of writing over the first.

`close()` on the handle does not mean "close it". It means "I am finished with it". Two
holders, two closes, and one real close. The handle counts its holders itself, in
`holders`; nothing here depends on how the language counts references.
"""

from typing import ClassVar, Protocol, runtime_checkable


class DocumentStateError(Exception):
    """A call the document's state does not allow: it is not acquired, it is locked by
    somebody else, or it is closed."""


@runtime_checkable
class Document(Protocol):
    """The Subject: a document that can be read, written and closed."""

    def read(self) -> str: ...

    def write(self, text: str) -> None: ...

    def close(self) -> None: ...


class StoredDocument:
    """The RealSubject: the document itself, expensive to open, and unaware of who holds
    it. `opens_performed` counts the documents opened since `reset_opens`."""

    opens_performed: ClassVar[int] = 0

    def __init__(self, name: str, text: str) -> None:
        self._name = name
        self._text = text
        self._open = True
        StoredDocument.opens_performed += 1
        print(f"  [disk] opened {name}")

    def read(self) -> str:
        self._require_open()
        return self._text

    def write(self, text: str) -> None:
        self._require_open()
        self._text = text

    def close(self) -> None:
        self._open = False
        print(f"  [disk] closed {self._name}")

    @property
    def is_open(self) -> bool:
        return self._open

    @classmethod
    def reset_opens(cls) -> None:
        cls.opens_performed = 0

    def _require_open(self) -> None:
        if not self._open:
            raise DocumentStateError(f"{self._name} is closed")


class DocumentHandle:
    """The Proxy, a smart reference: it counts its holders, opens the document on first
    use, and keeps a write lock."""

    def __init__(self, name: str, initial_text: str) -> None:
        self._name = name
        self._initial_text = initial_text
        self._document: StoredDocument | None = None
        self._holders = 0
        self._write_lock_owner: str | None = None

    def acquire(self) -> DocumentHandle:
        """Adds a holder and returns the handle. The document is not opened here."""
        self._holders += 1
        return self

    def read(self) -> str:
        self._require_holder()
        return self._stored().read()

    def write(self, text: str) -> None:
        self._require_holder()
        if self._write_lock_owner is not None:
            raise DocumentStateError(f"{self._name} is being edited by {self._write_lock_owner}")
        self._stored().write(text)

    def lock_for_writing(self, owner: str) -> None:
        if self._write_lock_owner is not None:
            raise DocumentStateError(
                f"{self._name} is already locked by {self._write_lock_owner}")
        self._write_lock_owner = owner

    def write_as(self, owner: str, text: str) -> None:
        self._require_holder()
        if owner != self._write_lock_owner:
            raise DocumentStateError(f"{owner} does not hold the lock on {self._name}")
        self._stored().write(text)

    def unlock(self, owner: str) -> None:
        if owner == self._write_lock_owner:
            self._write_lock_owner = None

    def close(self) -> None:
        """Not "close it", but "I am finished with it". The last holder closes the
        document; a close with no holder does nothing."""
        if self._holders == 0:
            return
        self._holders -= 1
        if self._holders == 0 and self._document is not None:
            self._document.close()
            self._document = None

    @property
    def holders(self) -> int:
        return self._holders

    @property
    def is_open(self) -> bool:
        return self._document is not None and self._document.is_open

    def _stored(self) -> StoredDocument:
        """The stored document, opened on the first call that needs it."""
        if self._document is None:
            self._document = StoredDocument(self._name, self._initial_text)
        return self._document

    def _require_holder(self) -> None:
        if self._holders == 0:
            raise DocumentStateError(f"acquire {self._name} before using it")


def two_holders() -> None:
    """Homework 3: two holders, two closes, one real close, and no open before the first read."""
    StoredDocument.reset_opens()
    contract = DocumentHandle("contract.txt", "the original terms")

    print(f"handle created. opened on disk yet? {contract.is_open}")

    ayse = contract.acquire()
    bora = contract.acquire()
    print(f"two holders. opened on disk yet? {contract.is_open}")

    print(f"Ayse reads: {ayse.read()}")
    print(f"opened on disk now?  {contract.is_open}  "
          f"(opens performed: {StoredDocument.opens_performed})")

    print("\n-- locking --")
    contract.lock_for_writing("Ayse")
    contract.write_as("Ayse", "the amended terms")
    try:
        contract.write("Bora's version")
    except DocumentStateError as refusal:
        print(f"  refused: {refusal}")
    contract.unlock("Ayse")
    print(f"  now reads: {bora.read()}")

    print("\n-- letting go --")
    ayse.close()
    print(f"Ayse finished. still open? {contract.is_open}  (holders: {contract.holders})")
    bora.close()
    print(f"Bora finished. still open? {contract.is_open}")

    print("""
close() on the proxy means "I am finished with it", not "close it".
Two holders, two closes, one actual close — and the document was
never opened at all until somebody read from it.""")
