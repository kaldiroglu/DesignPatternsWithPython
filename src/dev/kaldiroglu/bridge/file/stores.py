"""What the three designs without the pattern share: the two axes, the three vendor
services, and the document they save.

The two axes do not depend on each other. A `Department` decides how long a document is
kept; a `Store` decides which vendor holds the bytes.

`VendorStores` is the three vendor services, as they were given to us. They agree on
nothing: not what an address is (a notebook and a title, a site-relative URL, an object
store and a document id), not what a version is (Evernote and FileNet give out ids of two
different shapes, SharePoint numbers them from 1), and not what "store this" is called
(create a note, upload a file, check a document in). They are kept in memory, so the
example runs anywhere and a test can count what was kept.
"""

import enum
from collections import Counter, defaultdict

PATH = "claims/2026/case-4021"
"""The document every stage saves."""


class Department(enum.Enum):
    """Who owns the document, and so how many versions are kept.

    Finance must keep an audit trail; insurance must not keep more than it needs. The two
    rules pull in opposite directions, which is why neither can belong to a store.
    """

    FINANCE = 5
    """Seven years of audit trail, which here is the last five versions."""

    INSURANCE = 2
    """Data minimization: no more than the last two versions."""

    @property
    def retained_versions(self) -> int:
        return self.value


class Store(enum.Enum):
    """Which vendor holds the bytes. Procurement chooses it, and changes it when a contract
    ends."""

    EVERNOTE = enum.auto()
    SHAREPOINT = enum.auto()
    FILENET = enum.auto()


class VendorStores:
    """The three document stores, as their vendors gave them to us."""

    def __init__(self) -> None:
        self._versions: defaultdict[str, list[str]] = defaultdict(list)
        """Version ids for each "vendor|address", oldest first."""
        self._contents: dict[str, str] = {}
        """Content for each "vendor|address|version"."""
        self._last_issued: Counter[str] = Counter()
        """The last number given out for each "vendor|address". A deleted version's id is
        never given out again."""

    # Evernote: a note in a notebook, addressed by its title.

    def evernote_create_note(self, notebook: str, title: str, body: str) -> str:
        """Returns the new note's id."""
        address = f"{notebook}/{title}"
        guid = f"note-{self._next_number('Evernote', address)}"
        self._store("Evernote", address, guid, body)
        return guid

    def evernote_note_versions(self, notebook: str, title: str) -> list[str]:
        return list(self._versions[f"Evernote|{notebook}/{title}"])

    def evernote_expunge(self, notebook: str, title: str, guid: str) -> None:
        self._remove("Evernote", f"{notebook}/{title}", guid)

    # SharePoint: bytes at a site-relative URL, with versions numbered from 1.

    def sharepoint_upload(self, site_relative_url: str, content: bytes) -> int:
        version = self._next_number("SharePoint", site_relative_url)
        self._store("SharePoint", site_relative_url, str(version), content.decode())
        return version

    def sharepoint_version_history(self, site_relative_url: str) -> list[int]:
        return [int(version) for version in self._versions[f"SharePoint|{site_relative_url}"]]

    def sharepoint_delete_version(self, site_relative_url: str, version: int) -> None:
        self._remove("SharePoint", site_relative_url, str(version))

    # FileNet: a document checked in to an object store.

    def filenet_checkin(self, object_store: str, document_id: str, content: bytes) -> str:
        """Returns the new version's series id."""
        address = f"{object_store}!{document_id}"
        series_id = f"vs-{self._next_number('FileNet', address)}"
        self._store("FileNet", address, series_id, content.decode())
        return series_id

    def filenet_version_series(self, object_store: str, document_id: str) -> list[str]:
        return list(self._versions[f"FileNet|{object_store}!{document_id}"])

    def filenet_delete(self, object_store: str, document_id: str, series_id: str) -> None:
        self._remove("FileNet", f"{object_store}!{document_id}", series_id)

    # What a test can see.

    def versions_held(self, vendor: str, address: str) -> int:
        """How many versions this vendor holds at this address now."""
        return len(self._versions[f"{vendor}|{address}"])

    def latest_content(self, vendor: str, address: str) -> str:
        """The content stored last at this address."""
        held = self._versions[f"{vendor}|{address}"]
        if not held:
            raise LookupError(f"nothing stored at {vendor}|{address}")
        return self._contents[f"{vendor}|{address}|{held[-1]}"]

    def _next_number(self, vendor: str, address: str) -> int:
        self._last_issued[f"{vendor}|{address}"] += 1
        return self._last_issued[f"{vendor}|{address}"]

    def _store(self, vendor: str, address: str, version: str, content: str) -> None:
        self._versions[f"{vendor}|{address}"].append(version)
        self._contents[f"{vendor}|{address}|{version}"] = content

    def _remove(self, vendor: str, address: str, version: str) -> None:
        self._versions[f"{vendor}|{address}"].remove(version)
        del self._contents[f"{vendor}|{address}|{version}"]


def report_kept(stores: VendorStores, vendor: str, address: str,
                department: Department) -> None:
    """Prints one line: how many versions a vendor holds, and how many are allowed."""
    held = stores.versions_held(vendor, address)
    allowed = department.retained_versions
    over = "   <-- over the limit" if held > allowed else ""
    print(f"    {vendor:<10} {address:<34} kept {held}, allowed {allowed}{over}")
