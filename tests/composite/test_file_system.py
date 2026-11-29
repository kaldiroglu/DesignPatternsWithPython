"""The file system: six roll-ups asked of a root and of one file, the element operations,
the client that names one type, the kept total and its clearing upward, the safe side of
child management, and what the runs print.
"""

import typing
from dataclasses import dataclass
from datetime import datetime

import pytest
from printed import by, tidy_code_of

from dev.kaldiroglu.composite.file_system import disk_report
from dev.kaldiroglu.composite.file_system.disk_report import DiskReport
from dev.kaldiroglu.composite.file_system.elements import (
    Alias,
    Directory,
    File,
    Link,
    ShortCut,
)
from dev.kaldiroglu.composite.file_system.storage import (
    Storage,
    StorageContainer,
    StorageElement,
)


@dataclass(frozen=True)
class Tree:
    home: Directory
    dev: Directory
    reports: Directory
    report: File


@pytest.fixture
def tree() -> Tree:
    home = Directory("akin")
    dev = Directory("Dev", home)
    File("Readme.txt", dev, 2_048)
    report = File("Report.docx", dev, 45_000)
    reports = Directory("Reports", dev)
    File("Important.docx", reports, 120_000)
    return Tree(home, dev, reports, report)


@pytest.fixture(autouse=True)
def no_recomputations_yet() -> None:
    Directory.recomputations = 0


def test_size_answers_for_the_whole_subtree(tree: Tree) -> None:
    assert tree.report.size == 45_000
    assert tree.reports.size == 120_256  # 120000 and the directory
    assert tree.dev.size == 2_048 + 45_000 + 120_256 + 256
    assert tree.home.size == tree.dev.size + 256


def test_copy_is_deep_and_detached(tree: Tree) -> None:
    duplicate = tree.reports.copy()

    assert duplicate is not tree.reports
    assert duplicate.size == tree.reports.size
    assert duplicate.parent is None, "a copy starts with no parent"

    # Deep: a change to the copy does not touch the original.
    File("extra.txt", duplicate, 10)
    assert duplicate.size != tree.reports.size


def test_move_does_both_halves(tree: Tree) -> None:
    assert tree.report in tree.dev.elements

    tree.report.move(tree.reports)

    assert tree.report in tree.reports.elements, "arrived"
    assert tree.report not in tree.dev.elements, "and left"
    assert tree.report.parent is tree.reports, "and knows where it lives"
    assert tree.report.path == "akin/Dev/Reports/Report.docx"


def test_moving_a_directory_moves_its_subtree_once(tree: Tree) -> None:
    reports_size = tree.reports.size
    tree.reports.move(tree.home)

    assert tree.reports in tree.home.elements
    assert tree.reports not in tree.dev.elements
    assert tree.reports.size == reports_size  # its contents came along
    assert sum(element is tree.reports for element in tree.home) == 1


def test_deleting_a_root_is_harmless(tree: Tree) -> None:
    tree.home.delete()  # no parent, and no error
    assert tree.home.parent is None

    tree.report.delete()
    assert tree.report not in tree.dev.elements


def test_rendering_asks_nothing_about_types(tree: Tree) -> None:
    rendered = tree.home.render()

    assert "akin/" in rendered
    assert "Important.docx" in rendered, "three levels down"
    assert not hasattr(StorageElement, "is_directory")
    assert "isinstance(" not in tidy_code_of(Directory.render)


def test_the_walk_reaches_the_whole_tree(tree: Tree) -> None:
    visited = [element.name for element in tree.home.walk()]

    assert visited == ["Dev", "Readme.txt", "Report.docx", "Reports", "Important.docx"]
    assert len(visited) == 5, "the walk gives the elements below"
    assert tree.home.count == 6, "count includes the element itself, so a leaf is one"


def test_a_link_is_its_own_small_size(tree: Tree) -> None:
    before = tree.home.size
    Alias("latest", tree.reports, tree.report)

    assert tree.home.size == before + Link.LINK_BYTES
    assert tree.home.size < before + tree.report.size


# The roll-ups


def test_count_crosses_every_level(tree: Tree) -> None:
    assert tree.home.count == 6, "akin, Dev, Readme, Report, Reports, Important"
    assert tree.reports.count == 2, "Reports and the file in it"
    assert tree.report.count == 1, "a leaf is one element, and answers for itself"


def test_last_modified_is_a_maximum(tree: Tree) -> None:
    older = datetime.fromisoformat("2026-01-04T09:00:00Z")
    newest = datetime.fromisoformat("2026-07-21T17:45:00Z")
    tree.report.touch(older)
    tree.reports.elements[0].touch(newest)

    assert tree.home.last_modified == newest, "the newest anywhere below the root"
    assert tree.reports.last_modified == newest
    assert tree.report.last_modified == older, "and a leaf answers for itself"


def test_largest_gives_an_element(tree: Tree) -> None:
    biggest = tree.home.largest

    assert biggest is not None
    assert biggest.name == "Important.docx"
    assert biggest.size == 120_000
    assert tree.report.largest is tree.report, "a leaf is its own largest"
    assert Directory("empty").largest is None, "and an empty directory has none"


def test_find_reaches_any_depth(tree: Tree) -> None:
    important = tree.home.find("Important.docx")
    reports = tree.home.find("Reports")

    assert important is not None and important.name == "Important.docx"
    assert reports is tree.reports, "and a directory can be found too"
    assert tree.home.find("nothing.txt") is None


def test_find_all_gives_directories_and_files_alike(tree: Tree) -> None:
    big = [element.name for element in tree.home.find_all(lambda e: e.size > 40_000)]

    assert big == ["akin", "Dev", "Report.docx", "Reports", "Important.docx"]


# The client


def test_the_client_cannot_tell_a_tree_from_a_file(tree: Tree) -> None:
    of_tree = DiskReport(tree.home)
    assert of_tree.total_bytes == tree.home.size
    assert of_tree.elements == 6
    assert of_tree.biggest == "Important.docx"

    of_leaf = DiskReport(tree.report)  # one file, the same five questions
    assert of_leaf.total_bytes == 45_000
    assert of_leaf.elements == 1
    assert of_leaf.biggest == "Report.docx"


def _types_in(hint: object) -> set[object]:
    return {hint, *(found for argument in typing.get_args(hint) for found in _types_in(argument))}


def test_the_client_names_only_the_component() -> None:
    """no element class appears in any of DiskReport's hints; it holds a Storage"""
    concrete = {Directory, File, Link, Alias, ShortCut, StorageElement}
    hinted: set[object] = set()
    for member in vars(DiskReport).values():
        function = member.fget if isinstance(member, property) else member
        if callable(function):
            for hint in typing.get_type_hints(function).values():
                hinted |= _types_in(hint)

    assert not hinted & concrete
    assert typing.get_type_hints(DiskReport.__init__)["root"] is Storage


def test_the_client_tests_no_type_and_writes_no_loop() -> None:
    code = tidy_code_of(DiskReport)

    assert "isinstance(" not in code
    assert "for " not in code


# The kept total: GoF implementation issue 7 (caching to improve performance), p. 169


def test_a_kept_total_is_not_worked_out_again(tree: Tree) -> None:
    _ = tree.home.size  # fill every level
    Directory.recomputations = 0

    for _ in range(3):
        _ = tree.home.size

    assert Directory.recomputations == 0, "three calls, and the tree is not walked"


def test_a_change_clears_exactly_its_ancestors(tree: Tree) -> None:
    _ = tree.home.size
    Directory.recomputations = 0

    File("Notes.md", tree.reports, 900)  # three levels down
    after = tree.home.size

    assert Directory.recomputations == 3, "Reports, Dev and akin, and no more"
    assert after == 168_716, "and the answer is right"


def test_removing_clears_too(tree: Tree) -> None:
    before = tree.home.size

    tree.report.delete()

    assert tree.home.size == before - 45_000, "the tree noticed"


def test_a_directory_cannot_contain_itself(tree: Tree) -> None:
    with pytest.raises(ValueError):
        tree.dev.add(tree.dev)
    with pytest.raises(ValueError):
        tree.dev.move(tree.dev)


def test_child_management_is_off_the_component() -> None:
    """the safe side, as in the graphic example"""
    assert "add" not in typing.get_protocol_members(Storage)
    assert not hasattr(File, "add")
    assert isinstance(Directory("d"), StorageContainer)
    assert not isinstance(File("f", None), StorageContainer)


def test_a_directory_cannot_move_below_itself(tree: Tree) -> None:
    """and the failed move changes nothing"""
    with pytest.raises(ValueError):
        tree.dev.move(tree.reports)

    assert tree.dev.parent is tree.home
    assert tree.dev in tree.home.elements
    assert tree.dev not in tree.reports.elements


def test_a_directory_cannot_add_its_ancestor(tree: Tree) -> None:
    with pytest.raises(ValueError):
        tree.reports.add(tree.home)

    assert tree.home not in tree.reports.elements
    assert tree.home.parent is None


def test_add_takes_the_child_from_its_old_parent(tree: Tree) -> None:
    total_before = tree.home.size

    tree.reports.add(tree.report)

    assert tree.report.parent is tree.reports
    assert tree.report not in tree.dev.elements, "not in two directories at once"
    assert sum(element is tree.report for element in tree.reports) == 1
    assert tree.home.size == total_before, "the file is counted once"


def test_a_link_keeps_a_deleted_target(tree: Tree) -> None:
    """nothing marks the link as broken"""
    alias = Alias("latest", tree.reports, tree.report)

    tree.report.delete()

    assert alias.target is tree.report
    assert "Report.docx" in alias.render()


def test_disk_report_totals_prints_the_two_totals(tree: Tree) -> None:
    printed = by(disk_report.disk_report_totals)

    assert DiskReport(tree.home).total_bytes == 167_816
    assert "whole tree : 167,816 bytes" in printed
    assert "one file   : 45,000 bytes" in printed


# What the runs print


def test_six_questions_prints_the_tree_and_six_answers() -> None:
    assert by(disk_report.six_questions) == [
        "akin/",
        "    Dev/",
        "        Readme.txt  (2048 bytes)",
        "        Report.docx  (45000 bytes)",
        "        Selam.py  (3100 bytes)",
        "        Reports/",
        "            ImportantReport.docx  (120000 bytes)",
        "            Latest report  -> Report.docx",
        "",
        "-- six questions, one call each --",
        "size of the whole tree : 170980 bytes",
        "size of Reports only   : 120320 bytes",
        "elements in the tree   : 8",
        "newest anywhere        : 2026-07-21T17:45:00Z",
        "biggest leaf           : ImportantReport.docx",
        "find Selam.py          : Selam.py",
        "over 40 KB, any depth  : [akin, Dev, Report.docx, Reports, ImportantReport.docx]",
        "  Directories are in that list because a directory over 40 KB",
        "  is over 40 KB. The predicate never asked what kind it was.",
        "  Any depth, and not one loop at the call site.",
    ]


def test_disk_report_totals_prints_a_tree_and_a_file() -> None:
    assert by(disk_report.disk_report_totals) == [
        "whole tree : 167,816 bytes",
        "one file   : 45,000 bytes",
        "  The same client, and the same five questions. It cannot tell the",
        "  difference, because it holds a Storage.",
    ]


def test_cache_prints_zero_then_three() -> None:
    assert by(disk_report.cache) == [
        "-- the cache, and why the parent reference exists --",
        "three calls, nothing changed : 0 totals computed — the tree is not walked at all",
        "after one file is added      : 3 — exactly Reports, Dev and akin",
        "  Invalidation runs upward, which is why an element keeps a",
        "  reference to its parent. Nothing below the change is touched.",
    ]


def test_move_prints_the_file_in_its_new_place() -> None:
    assert by(disk_report.move) == [
        "-- move Report.docx into Reports --",
        "akin/",
        "    Dev/",
        "        Readme.txt  (2048 bytes)",
        "        Selam.py  (3100 bytes)",
        "        Reports/",
        "            ImportantReport.docx  (120000 bytes)",
        "            Latest report  -> Report.docx",
        "            Notes.md  (900 bytes)",
        "            Report.docx  (45000 bytes)",
        "Report.docx now lives at: akin/Dev/Reports/Report.docx",
        "  It left Dev and arrived in Reports — both halves, in one call.",
    ]


def test_copy_prints_the_same_total() -> None:
    assert by(disk_report.copy) == [
        "-- copy the Reports directory --",
        "copy size             : 166220 bytes",
        "  A deep copy: the directory and everything under it, detached",
        "  from any parent, with the same total.",
    ]


def test_walk_prints_every_element_depth_first() -> None:
    assert by(disk_report.walk) == [
        "-- walk the tree depth-first --",
        "  Dev",
        "  Readme.txt",
        "  Selam.py",
        "  Reports",
        "  ImportantReport.docx",
        "  Latest report",
        "  Notes.md",
        "  Report.docx",
    ]
