"""The third design without the pattern: the store is a base class, and a department
inherits it.

This is better than one class per pair: the Evernote calls are written once, in
`EvernoteStore`, and every department that inherits it gets them.

Problem: `EvernoteBoundFinanceManager` is an `EvernoteStore`; it does not have a store, it
is one. Its base class was fixed when the class was written. When the Evernote contract
ends, this object cannot follow the documents: there is no attribute to change, and a new
class must be written. The retention rule is inside an Evernote class, so finance on
SharePoint cannot reach it, and a second store is one new class for each department.
"""

from typing import ClassVar

from dev.kaldiroglu.bridge.file.stores import PATH, Department, VendorStores, report_kept


class EvernoteStore:
    """A base class that is the Evernote store."""

    def __init__(self, stores: VendorStores, notebook: str) -> None:
        self._stores = stores
        self._notebook = notebook

    def _put(self, path: str, content: str) -> str:
        return self._stores.evernote_create_note(self._notebook, path, content)

    def _keep_only(self, path: str, versions: int) -> None:
        kept = self._stores.evernote_note_versions(self._notebook, path)
        for old in kept[:-versions]:
            self._stores.evernote_expunge(self._notebook, path, old)


class EvernoteBoundFinanceManager(EvernoteStore):
    """The finance department, tied to one vendor by its base class."""

    KEEP: ClassVar[int] = 5

    def __init__(self, stores: VendorStores) -> None:
        super().__init__(stores, "finance")

    def save(self, path: str, content: str) -> str:
        guid = self._put(path, content)
        self._keep_only(path, self.KEEP)
        return guid


def stage_three() -> None:
    """Stage three: the store becomes the base class."""
    print("Design 3 — the store becomes the superclass")
    stores = VendorStores()
    manager = EvernoteBoundFinanceManager(stores)

    for draft in range(1, 9):
        manager.save(PATH, f"draft {draft}")
    report_kept(stores, "Evernote", f"finance/{PATH}", Department.FINANCE)

    print("""\
  The retention rule is written once now, which is a real improvement.
  But the store is in the superclass, so it was chosen when this code was
  compiled. There is no line you can write here that moves this manager to
  SharePoint — see bridge.file, where the store is a field and
  setting provider does exactly that.
""")
