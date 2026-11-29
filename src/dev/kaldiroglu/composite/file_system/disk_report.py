"""The client, the sample tree, and the runs.

`DiskReport` answers five questions about a tree of any shape, and the only element type it
names is `Storage`. It tests no type and writes no loop: each answer is one call to the root.
Given a single file instead of a root, every answer is still right.
"""

from dataclasses import dataclass
from datetime import datetime

from dev.kaldiroglu.composite.file_system.elements import Alias, Directory, File
from dev.kaldiroglu.composite.file_system.storage import Storage


class DiskReport:
    """The Client: five questions, each one call to the root."""

    def __init__(self, root: Storage) -> None:
        self.root = root

    @property
    def total_bytes(self) -> int:
        return self.root.size

    @property
    def elements(self) -> int:
        return self.root.count

    @property
    def newest(self) -> datetime:
        return self.root.last_modified

    @property
    def biggest(self) -> str:
        largest = self.root.largest
        return "nothing" if largest is None else largest.name

    def over(self, size: int) -> tuple[Storage, ...]:
        """Everything bigger than `size` bytes, wherever it is in the tree."""
        return self.root.find_all(lambda element: element.size > size)

    @property
    def summary(self) -> str:
        return (f"{self.root.name}\n"
                f"  {self.total_bytes:,} bytes in {self.elements} elements\n"
                f"  newest    : {instant(self.newest)}\n"
                f"  biggest   : {self.biggest}\n")


def instant(when: datetime) -> str:
    """A moment in UTC, written as `2026-07-21T17:45:00Z`."""
    return f"{when:%Y-%m-%dT%H:%M:%SZ}"


@dataclass(frozen=True)
class SampleTree:
    """The small tree the runs here use: a home directory, `Dev` inside it, and `Reports`
    inside `Dev`, with an alias to `Report.docx` in `Reports`."""

    home: Directory
    dev: Directory
    readme: File
    report: File
    selam: File
    reports: Directory
    important: File

    def add_notes(self) -> None:
        """Adds `Notes.md` three levels down: the change `cache` measures."""
        File("Notes.md", self.reports, 900)


def sample_tree() -> SampleTree:
    home = Directory("akin")
    dev = Directory("Dev", home)
    readme = File("Readme.txt", dev, 2_048)
    report = File("Report.docx", dev, 45_000)
    selam = File("Selam.py", dev, 3_100)
    reports = Directory("Reports", dev)
    important = File("ImportantReport.docx", reports, 120_000)
    Alias("Latest report", reports, report)

    readme.touch(datetime.fromisoformat("2026-01-04T09:00:00Z"))
    report.touch(datetime.fromisoformat("2026-03-19T14:30:00Z"))
    selam.touch(datetime.fromisoformat("2026-02-11T08:15:00Z"))
    important.touch(datetime.fromisoformat("2026-07-21T17:45:00Z"))
    return SampleTree(home, dev, readme, report, selam, reports, important)


def after_changes() -> SampleTree:
    """The tree after `Notes.md` is added and `Report.docx` has moved into `Reports`."""
    tree = sample_tree()
    tree.add_notes()
    tree.report.move(tree.reports)
    return tree


def six_questions() -> None:
    """The tree, and six roll-ups, one call each."""
    tree = sample_tree()
    home = tree.home
    home.list_tree()

    print()
    print("-- six questions, one call each --")
    biggest = home.largest
    found = home.find("Selam.py")
    over = [element.name for element in home.find_all(lambda element: element.size > 40_000)]
    print(f"size of the whole tree : {home.size} bytes")
    print(f"size of Reports only   : {tree.reports.size} bytes")
    print(f"elements in the tree   : {home.count}")
    print(f"newest anywhere        : {instant(home.last_modified)}")
    print(f"biggest leaf           : {'none' if biggest is None else biggest.name}")
    print(f"find Selam.py          : {'not found' if found is None else found.name}")
    print(f"over 40 KB, any depth  : [{', '.join(over)}]")
    print("  Directories are in that list because a directory over 40 KB")
    print("  is over 40 KB. The predicate never asked what kind it was.")
    print("  Any depth, and not one loop at the call site.")


def disk_report_totals() -> None:
    """One client: the total of a whole tree, and of one file."""
    home = Directory("akin")
    dev = Directory("Dev", home)
    File("Readme.txt", dev, 2_048)
    report = File("Report.docx", dev, 45_000)
    reports = Directory("Reports", dev)
    File("Important.docx", reports, 120_000)

    print(f"whole tree : {DiskReport(home).total_bytes:,} bytes")
    print(f"one file   : {DiskReport(report).total_bytes:,} bytes")
    print("  The same client, and the same five questions. It cannot tell the")
    print("  difference, because it holds a Storage.")


def cache() -> None:
    """The kept totals, and the walk up that clears them."""
    tree = sample_tree()
    home = tree.home
    _ = home.size  # fills the caches, so the three calls below find them full

    print("-- the cache, and why the parent reference exists --")
    Directory.recomputations = 0
    for _ in range(3):
        _ = home.size
    print(f"three calls, nothing changed : {Directory.recomputations} totals computed"
          " — the tree is not walked at all")

    tree.add_notes()  # three levels down
    _ = home.size
    print(f"after one file is added      : {Directory.recomputations}"
          " — exactly Reports, Dev and akin")
    print("  Invalidation runs upward, which is why an element keeps a")
    print("  reference to its parent. Nothing below the change is touched.")


def move() -> None:
    """Report.docx leaves one directory and arrives in the other, in one call."""
    tree = sample_tree()
    tree.add_notes()

    print("-- move Report.docx into Reports --")
    tree.report.move(tree.reports)
    tree.home.list_tree()
    print(f"Report.docx now lives at: {tree.report.path}")
    print("  It left Dev and arrived in Reports — both halves, in one call.")


def copy() -> None:
    """A deep copy of Reports, with no parent."""
    tree = after_changes()

    print("-- copy the Reports directory --")
    duplicate = tree.reports.copy()
    duplicate.rename("Reports (copy)")
    print(f"copy size             : {duplicate.size} bytes")
    print("  A deep copy: the directory and everything under it, detached")
    print("  from any parent, with the same total.")


def walk() -> None:
    """The whole tree, depth first, from a generator."""
    tree = after_changes()

    print("-- walk the tree depth-first --")
    for element in tree.home.walk():
        print(f"  {element.name}")
