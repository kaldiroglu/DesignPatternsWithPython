"""The file system example: a directory and the iterator over its own elements."""

from collections.abc import Iterator

from printed import by

from dev.kaldiroglu.iterator.file_system import storage
from dev.kaldiroglu.iterator.file_system.storage import (
    Alias,
    Directory,
    DirectoryIterator,
    File,
    ShortCut,
    Storage,
)


def names_in(directory: Directory) -> list[str]:
    return [str(element) for element in directory]


def test_the_run_prints_both_directories() -> None:
    """the filesystem run prints the Dev directory's four elements, then the two files in Reports"""
    assert by(storage.list_two_directories) == [
        "",
        "List of the directory: /Users/akin",
        "",
        "Iterating",
        "Readme.txt", "Report.docs", "Selam.py", "Reports",
        "",
        "Iterating",
        "ImportantReport.docs", "SelamTest.py",
    ]


def test_move_changes_the_parent() -> None:
    """move takes the element out of its directory, sets the parent and adds it to the target"""
    dev = Directory("Dev")
    reports = Directory("Reports")
    readme = File("Readme.txt", dev)
    archive = Directory("Archive", dev)

    readme.move(reports)
    archive.move(reports)

    assert names_in(dev) == []
    assert names_in(reports) == ["Readme.txt", "Archive"]
    assert readme.parent is reports
    assert archive.parent is reports


def test_copy_a_file() -> None:
    """copying a file gives a new file in no directory"""
    dev = Directory("Dev")
    readme = File("Readme.txt", dev)

    copied = readme.copy()

    assert copied is not readme
    assert isinstance(copied, File)
    assert copied.name == "Readme.txt"
    assert copied.parent is None
    assert names_in(dev) == ["Readme.txt"]


def test_copy_a_directory() -> None:
    """copying a directory copies its elements, so a change to the copy does not reach the original"""
    dev = Directory("Dev")
    File("Readme.txt", dev)
    reports = Directory("Reports", dev)
    File("ImportantReport.docs", reports)

    copied = dev.copy()
    File("Extra.txt", copied)

    assert names_in(copied) == ["Readme.txt", "Reports", "Extra.txt"]
    assert names_in(dev) == ["Readme.txt", "Reports"]
    assert next(iter(copied)).parent is copied


def test_delete_a_root() -> None:
    """deleting a directory with no parent changes nothing and does not fail"""
    root = Directory("Root")
    root.delete()
    assert root.parent is None


def test_a_folder_is_one_element() -> None:
    """the iterator lists only the directory's own elements: a folder inside it is one element"""
    dev = Directory("Dev")
    File("Readme.txt", dev)
    reports = Directory("Reports", dev)
    File("ImportantReport.docs", reports)
    File("SelamTest.py", reports)

    assert names_in(dev) == ["Readme.txt", "Reports"]
    assert names_in(reports) == ["ImportantReport.docs", "SelamTest.py"]


def test_the_list_is_hidden() -> None:
    """a directory has no public member that gives out its list of elements"""
    dev = Directory("Dev")
    File("Readme.txt", dev)
    public = {name for name in dir(dev) if not name.startswith("_")}

    assert "elements" not in public
    assert not [name for name in public if isinstance(getattr(dev, name), list | tuple)]


def test_the_iterator_sits_beside_the_directory() -> None:
    """DirectoryIterator is in the same module as Directory, so it may read the private list"""
    assert DirectoryIterator.__module__ == Directory.__module__


def test_the_directory_iterator_follows_the_protocol() -> None:
    """iter(directory) is a DirectoryIterator, an iterator with __iter__ and __next__"""
    dev = Directory("Dev")
    File("Readme.txt", dev)
    walk = iter(dev)

    assert isinstance(walk, DirectoryIterator)
    assert isinstance(walk, Iterator)
    assert str(next(walk)) == "Readme.txt"
    assert next(walk, None) is None


def test_every_element_is_storage() -> None:
    """files, shortcuts, aliases and directories all have the Storage operations"""
    home = Directory("Home")
    elements = [File("a.txt", home), ShortCut("b", home), Alias("c", home), Directory("d", home)]

    assert all(isinstance(element, Storage) for element in elements)
    assert [element.is_directory for element in elements] == [False, False, False, True]


def test_rename_save_and_list() -> None:
    """rename changes the name, save prints one line, and the listing marks directories"""
    home = Directory("Home")
    readme = File("readme", home)
    Directory("Reports", home)

    readme.rename("Readme.txt")

    assert by(readme.save) == ["Saving the element."]
    assert by(home.print_list) == [
        "",
        "List of the directory: Home",
        "Readme.txt",
        "Reports                     dir",
    ]
