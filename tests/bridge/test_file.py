"""Departments and document stores: the three designs without the pattern, and the Bridge.

Each design without the pattern works, and each is what a sensible team writes next. The
problem tests measure what each one costs. The solution tests check one retention rule
for each department, written once and right on every store, and a provider that does not
repeat the manager's operations.
"""

import inspect
from types import ModuleType
from typing import get_protocol_members, get_type_hints

import pytest
from printed import by, code_of, tidy_code_of

from dev.kaldiroglu.bridge.file import class_per_pair, inherited_store, solution, switching
from dev.kaldiroglu.bridge.file.class_per_pair import (
    FinanceEvernoteManager,
    FinanceSharepointManager,
    InsuranceEvernoteManager,
)
from dev.kaldiroglu.bridge.file.inherited_store import EvernoteBoundFinanceManager, EvernoteStore
from dev.kaldiroglu.bridge.file.solution import (
    EvernoteProvider,
    FileManager,
    FileNetProvider,
    FileProvider,
    FinanceFileManager,
    InMemoryProvider,
    InsuranceFileManager,
    SharepointProvider,
)
from dev.kaldiroglu.bridge.file.stores import PATH, Department, Store, VendorStores
from dev.kaldiroglu.bridge.file.switching import SwitchingFileManager


@pytest.fixture
def stores() -> VendorStores:
    return VendorStores()


def all_stores() -> list[FileProvider]:
    return [EvernoteProvider(), SharepointProvider(), FileNetProvider()]


def defined_in(module: ModuleType) -> list[type]:
    """The classes a module defines, not the ones it imports."""
    return [value for value in vars(module).values()
            if isinstance(value, type) and value.__module__ == module.__name__]


# Design 1: a match on each axis


def test_the_switch_works(stores: VendorStores) -> None:
    """switch: it works, and both departments get their own rule on Evernote"""
    manager = SwitchingFileManager(stores)
    for draft in range(1, 9):
        manager.save(Department.FINANCE, Store.EVERNOTE, PATH, f"draft {draft}")
        manager.save(Department.INSURANCE, Store.EVERNOTE, PATH, f"draft {draft}")

    assert stores.versions_held("Evernote", f"finance/{PATH}") == 5
    assert stores.versions_held("Evernote", f"insurance/{PATH}") == 2
    assert stores.latest_content("Evernote", f"finance/{PATH}") == "draft 8"


def test_the_forgotten_retention_rule(stores: VendorStores) -> None:
    """switch: insurance keeps two versions on Evernote and all eight on FileNet"""
    manager = SwitchingFileManager(stores)
    for draft in range(1, 9):
        manager.save(Department.INSURANCE, Store.EVERNOTE, PATH, f"draft {draft}")
        manager.save(Department.INSURANCE, Store.FILENET, PATH, f"draft {draft}")

    assert stores.versions_held("Evernote", f"insurance/{PATH}") == 2
    assert stores.versions_held("FileNet", f"insurance!{PATH}") == 8
    assert Department.INSURANCE.retained_versions == 2


def test_the_rules_leak() -> None:
    """switch: six branches by hand, and the retention rule written in five; counted from
    the class's code"""
    code = tidy_code_of(SwitchingFileManager)

    leaves = sum(code.count(f"case Store.{store.name}:") for store in Store)
    assert leaves == 6 == len(Department) * len(Store)
    assert code.count("[:-") == 5


# Design 2: a class per pair


def test_class_per_pair_works(stores: VendorStores) -> None:
    """class per pair: it works, and the class name states both axes"""
    finance = FinanceEvernoteManager(stores)
    insurance = InsuranceEvernoteManager(stores)
    for draft in range(1, 9):
        finance.save(PATH, f"draft {draft}")
        insurance.save(PATH, f"draft {draft}")

    assert stores.versions_held("Evernote", f"finance/{PATH}") == 5
    assert stores.versions_held("Evernote", f"insurance/{PATH}") == 2
    for pair in (FinanceEvernoteManager, InsuranceEvernoteManager, FinanceSharepointManager):
        name = pair.__name__
        assert name.startswith(("Finance", "Insurance")), f"{name} states its department"
        assert name.removeprefix("Finance").removeprefix("Insurance") != "Manager"


def test_the_same_thing_twice() -> None:
    """class per pair: one store's calls written once per department, one department's rule
    written once per store"""
    assert "evernote_create_note" in code_of(FinanceEvernoteManager)
    assert "evernote_create_note" in code_of(InsuranceEvernoteManager)

    assert FinanceEvernoteManager.KEEP == FinanceSharepointManager.KEEP == 5
    assert len(Department) * len(Store) == 6


# Design 3: the store is the base class


def test_the_store_is_the_base_class(stores: VendorStores) -> None:
    """inherit: the store is the base class, so it cannot be changed at all"""
    manager = EvernoteBoundFinanceManager(stores)
    for draft in range(1, 9):
        manager.save(PATH, f"draft {draft}")
    assert stores.versions_held("Evernote", f"finance/{PATH}") == 5

    assert EvernoteStore in EvernoteBoundFinanceManager.__mro__
    assert not any(hasattr(manager, name) for name in ("store", "provider", "set_store"))
    assert "Evernote" in EvernoteBoundFinanceManager.__name__


# What the solution does instead


def test_the_bridge_moves_a_live_manager() -> None:
    """the bridge does what none of the three can: move a live manager to another store"""
    evernote, sharepoint = EvernoteProvider(), SharepointProvider()
    finance = FinanceFileManager(evernote)
    finance.save(PATH, "draft 1")

    finance.provider = sharepoint
    finance.save(PATH, "draft 2")

    assert evernote.read(evernote.open(PATH)) == b"draft 1"
    assert sharepoint.read(sharepoint.open(PATH)) == b"draft 2"
    assert finance.retained_versions == 5


def test_ids_are_not_reused(stores: VendorStores) -> None:
    """a vendor never gives out an id twice, even after old versions are deleted"""
    manager = SwitchingFileManager(stores)
    issued = [manager.save(Department.INSURANCE, Store.EVERNOTE, PATH, f"draft {draft}")
              for draft in range(1, 9)]

    assert len(set(issued)) == 8
    assert stores.evernote_note_versions("insurance", PATH) == ["note-7", "note-8"]
    assert stores.latest_content("Evernote", f"insurance/{PATH}") == "draft 8"


def test_a_fourth_store_is_two_more_classes() -> None:
    """stage two: a fourth store adds one class for each department, so two more"""
    printed = by(class_per_pair.stage_two)

    assert (len(Department), len(Department) * len(Store)) == (2, 6)
    assert printed[-3:] == [
        "  Two departments and three stores is six such classes, and a fourth store",
        "  is two more.",
        "",
    ]


# The Bridge


def test_one_rule_every_store() -> None:
    """one rule, every store, the same answer"""
    for store in all_stores():
        finance = FinanceFileManager(store)
        for draft in range(1, 9):
            finance.save("q3", f"draft {draft}")
        assert finance.versions("q3") == [4, 5, 6, 7, 8]
        assert finance.read("q3") == "draft 8"
        assert finance.retained_versions == 5


def test_deleted_versions_are_not_listed() -> None:
    """a deleted version is not listed, and later version numbers do not move"""
    for store in all_stores():
        insurance = InsuranceFileManager(store)
        for draft in range(1, 9):
            insurance.save("policy", f"draft {draft}")
        assert insurance.versions("policy") == [7, 8]
        assert insurance.save("policy", "draft 9") == 9
        assert insurance.versions("policy") == [8, 9]


def test_two_departments_one_store() -> None:
    """two departments keep different histories on the same store"""
    store = SharepointProvider()

    assert FinanceFileManager(store).retained_versions == 5
    assert InsuranceFileManager(store).retained_versions == 2


def test_the_store_can_change_at_run_time() -> None:
    """the store can change on a manager that already exists"""
    finance = FinanceFileManager(EvernoteProvider())
    finance.save("memo", "written on Evernote")
    assert finance.read("memo") == "written on Evernote"

    finance.provider = FileNetProvider()
    finance.save("memo", "written on FileNet")
    assert finance.read("memo") == "written on FileNet"


def test_the_provider_does_not_repeat_the_manager() -> None:
    """the provider offers storage primitive operations, not the manager's operations;
    `read` and `versions` are words both sides use"""
    members = get_protocol_members(FileProvider)

    assert members == {"name", "open", "read", "write", "versions", "delete_version"}
    assert not members & {"save", "provider"}
    assert {"open", "write", "delete_version"} <= members


def test_two_departments_and_three_stores_are_five_classes() -> None:
    """2 departments and 3 stores are 5 classes, not 6, counted from the module"""
    classes = defined_in(solution)
    departments = [each for each in classes
                   if issubclass(each, FileManager) and not inspect.isabstract(each)]
    stores = [each for each in classes
              if issubclass(each, InMemoryProvider) and each is not InMemoryProvider]

    assert all(isinstance(store(), FileProvider) for store in stores)
    assert len(departments) == 2
    assert len(stores) == 3
    assert len(departments) + len(stores) == 5
    assert len(departments) * len(stores) == 6
    assert get_type_hints(FileManager.__init__)["provider"] is FileProvider


def test_nothing_is_called_an_adapter() -> None:
    """nothing in the Bridge module is called an adapter"""
    for each in defined_in(solution):
        assert "adapt" not in each.__name__.lower(), (
            f"{each.__name__} is an Implementor, not an Adapter")


# What the runs print


def test_stage_one_run() -> None:
    assert by(switching.stage_one) == [
        "Design 1 — one class, a switch on each axis",
        "  after eight drafts of the same document:",
        "    Evernote   finance/claims/2026/case-4021      kept 5, allowed 5",
        "    Evernote   insurance/claims/2026/case-4021    kept 2, allowed 2",
        "    FileNet    insurance!claims/2026/case-4021    kept 8, allowed 2   <-- over the limit",
        "  The last line is the whole problem. Insurance may keep two versions and",
        "  is holding eight, because the FileNet branch never applied the rule.",
        "  Nothing threw. The vendor is happy. Only an auditor would find it.",
        "",
    ]


def test_stage_two_run() -> None:
    assert by(class_per_pair.stage_two) == [
        "Design 2 — one class per (department, store) pair",
        "    Evernote   finance/claims/2026/case-4021      kept 5, allowed 5",
        "    Evernote   insurance/claims/2026/case-4021    kept 2, allowed 2",
        "  Both rules are right this time, and each was written by hand. The two",
        "  classes differ by one number; the Evernote calls in them are identical.",
        "  Two departments and three stores is six such classes, and a fourth store",
        "  is two more.",
        "",
    ]


def test_stage_three_run() -> None:
    assert by(inherited_store.stage_three) == [
        "Design 3 — the store becomes the superclass",
        "    Evernote   finance/claims/2026/case-4021      kept 5, allowed 5",
        "  The retention rule is written once now, which is a real improvement.",
        "  But the store is in the superclass, so it was chosen when this code was",
        "  compiled. There is no line you can write here that moves this manager to",
        "  SharePoint — see bridge.file, where the store is a field and",
        "  setting provider does exactly that.",
        "",
    ]


def test_combinations_run() -> None:
    assert by(solution.combinations) == [
        "Evernote     finance keeps 5, live versions [4, 5, 6, 7, 8]",
        "Evernote     insurance keeps 2, live versions [7, 8]",
        "",
        "Sharepoint   finance keeps 5, live versions [4, 5, 6, 7, 8]",
        "Sharepoint   insurance keeps 2, live versions [7, 8]",
        "",
        "FileNet      finance keeps 5, live versions [4, 5, 6, 7, 8]",
        "FileNet      insurance keeps 2, live versions [7, 8]",
        "",
        "2 departments + 3 stores = 5 classes, 6 combinations.",
        "A fourth store is one class, and no retention rule is touched.",
    ]


def test_swap_run() -> None:
    assert by(solution.swap) == [
        "The same manager object, moved between stores at run time:",
        "  written on FileNet",
    ]
