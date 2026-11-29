"""The second design without the pattern: one class for each (department, store) pair.

Three of the six are written here. The class name states both axes, because the class is
both.

Problem: compare `FinanceEvernoteManager` with `InsuranceEvernoteManager`: the Evernote
calls are the same and only `KEEP` differs. Compare it with `FinanceSharepointManager`:
`KEEP` is the same and only the vendor calls differ. Neither axis can be changed alone,
and a fourth store is one more class for each department.
"""

from typing import ClassVar

from dev.kaldiroglu.bridge.file.stores import PATH, Department, VendorStores, report_kept


class FinanceEvernoteManager:
    """Finance documents on Evernote."""

    KEEP: ClassVar[int] = 5
    NOTEBOOK: ClassVar[str] = "finance"

    def __init__(self, stores: VendorStores) -> None:
        self._stores = stores

    def save(self, path: str, content: str) -> str:
        guid = self._stores.evernote_create_note(self.NOTEBOOK, path, content)
        kept = self._stores.evernote_note_versions(self.NOTEBOOK, path)
        for old in kept[:-self.KEEP]:
            self._stores.evernote_expunge(self.NOTEBOOK, path, old)
        return guid


class InsuranceEvernoteManager:
    """The same store, the other department. Every Evernote call is the same as in
    `FinanceEvernoteManager`; only `KEEP` differs."""

    KEEP: ClassVar[int] = 2
    NOTEBOOK: ClassVar[str] = "insurance"

    def __init__(self, stores: VendorStores) -> None:
        self._stores = stores

    def save(self, path: str, content: str) -> str:
        guid = self._stores.evernote_create_note(self.NOTEBOOK, path, content)
        kept = self._stores.evernote_note_versions(self.NOTEBOOK, path)
        for old in kept[:-self.KEEP]:
            self._stores.evernote_expunge(self.NOTEBOOK, path, old)
        return guid


class FinanceSharepointManager:
    """The same department, the other store. The retention rule is the same rule, written
    a second time against another vendor. When finance's rule changes, this class must be
    found and changed too, and nothing fails on the day it is missed."""

    KEEP: ClassVar[int] = 5
    SITE: ClassVar[str] = "/sites/finance/"

    def __init__(self, stores: VendorStores) -> None:
        self._stores = stores

    def save(self, path: str, content: str) -> str:
        url = self.SITE + path
        version = self._stores.sharepoint_upload(url, content.encode())
        numbers = self._stores.sharepoint_version_history(url)
        for number in numbers[:-self.KEEP]:
            self._stores.sharepoint_delete_version(url, number)
        return str(version)


def stage_two() -> None:
    """Stage two: one class per (department, store) pair."""
    print("Design 2 — one class per (department, store) pair")
    stores = VendorStores()
    finance = FinanceEvernoteManager(stores)
    insurance = InsuranceEvernoteManager(stores)

    for draft in range(1, 9):
        finance.save(PATH, f"draft {draft}")
        insurance.save(PATH, f"draft {draft}")

    report_kept(stores, "Evernote", f"finance/{PATH}", Department.FINANCE)
    report_kept(stores, "Evernote", f"insurance/{PATH}", Department.INSURANCE)
    print("""\
  Both rules are right this time, and each was written by hand. The two
  classes differ by one number; the Evernote calls in them are identical.
  Two departments and three stores is six such classes, and a fourth store
  is two more.
""")
