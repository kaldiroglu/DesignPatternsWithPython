"""The first design without the pattern: one class, one method, and a `match` on each axis.

This is the code after the second store arrives, before anybody has time to think. For one
department and one store it is clear.

Problem: every branch is one (department, store) pair, written by hand: two departments and
three stores are six branches, and a third department makes nine. No edit touches one axis
alone. The retention rule belongs to nothing, so it is repeated wherever somebody
remembered it. Six branches store a version, and five of them then delete the old ones. The
insurance branch for FileNet does not, so insurance keeps every version: a breach of the
rule that raises nothing and logs nothing.
"""

from dev.kaldiroglu.bridge.file.stores import (
    PATH,
    Department,
    Store,
    VendorStores,
    report_kept,
)


class SwitchingFileManager:
    """Saves a document for every department on every store, one branch per pair."""

    def __init__(self, stores: VendorStores) -> None:
        self._stores = stores

    def save(self, department: Department, store: Store, path: str, content: str) -> str:
        match department:
            case Department.FINANCE:
                return self._save_for_finance(store, path, content)
            case Department.INSURANCE:
                return self._save_for_insurance(store, path, content)

    def _save_for_finance(self, store: Store, path: str, content: str) -> str:
        notebook = "finance"
        match store:
            case Store.EVERNOTE:
                guid = self._stores.evernote_create_note(notebook, path, content)
                kept = self._stores.evernote_note_versions(notebook, path)
                for old in kept[:-5]:
                    self._stores.evernote_expunge(notebook, path, old)
                return guid
            case Store.SHAREPOINT:
                url = f"/sites/{notebook}/{path}"
                version = self._stores.sharepoint_upload(url, content.encode())
                numbers = self._stores.sharepoint_version_history(url)
                for number in numbers[:-5]:
                    self._stores.sharepoint_delete_version(url, number)
                return str(version)
            case Store.FILENET:
                series = self._stores.filenet_checkin(notebook, path, content.encode())
                kept = self._stores.filenet_version_series(notebook, path)
                for old in kept[:-5]:
                    self._stores.filenet_delete(notebook, path, old)
                return series

    def _save_for_insurance(self, store: Store, path: str, content: str) -> str:
        notebook = "insurance"
        match store:
            case Store.EVERNOTE:
                guid = self._stores.evernote_create_note(notebook, path, content)
                kept = self._stores.evernote_note_versions(notebook, path)
                for old in kept[:-2]:
                    self._stores.evernote_expunge(notebook, path, old)
                return guid
            case Store.SHAREPOINT:
                url = f"/sites/{notebook}/{path}"
                version = self._stores.sharepoint_upload(url, content.encode())
                numbers = self._stores.sharepoint_version_history(url)
                for number in numbers[:-2]:
                    self._stores.sharepoint_delete_version(url, number)
                return str(version)
            case Store.FILENET:
                # The two-version rule is missing here. Nobody removed it: the person who
                # added FileNet copied the finance branch, which keeps five, and deleted the
                # loop instead of changing the number. Nothing raises an error.
                return self._stores.filenet_checkin(notebook, path, content.encode())


def stage_one() -> None:
    """Stage one: eight drafts through the match, and FileNet keeps all eight."""
    print("Design 1 — one class, a switch on each axis")
    stores = VendorStores()
    manager = SwitchingFileManager(stores)

    for draft in range(1, 9):
        for department in Department:
            for store in Store:
                manager.save(department, store, PATH, f"draft {draft}")

    print("  after eight drafts of the same document:")
    report_kept(stores, "Evernote", f"finance/{PATH}", Department.FINANCE)
    report_kept(stores, "Evernote", f"insurance/{PATH}", Department.INSURANCE)
    report_kept(stores, "FileNet", f"insurance!{PATH}", Department.INSURANCE)
    print("""\
  The last line is the whole problem. Insurance may keep two versions and
  is holding eight, because the FileNet branch never applied the rule.
  Nothing threw. The vendor is happy. Only an auditor would find it.
""")
