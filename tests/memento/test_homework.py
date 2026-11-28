"""The three homework solutions: undo and redo, a rollback, and an incremental memento."""

from dataclasses import FrozenInstanceError, fields

import pytest
from printed import by

from dev.kaldiroglu.memento.hw import editor, incremental, rollback
from dev.kaldiroglu.memento.hw.editor import History, TextEditor
from dev.kaldiroglu.memento.hw.incremental import Sheet
from dev.kaldiroglu.memento.hw.rollback import Account, Batch

# Homework 1: undo and redo in a text editor


def test_undo_and_redo() -> None:
    """undo goes back one step at a time, and redo goes forward again"""
    text = TextEditor()
    history = History(text)
    history.type_in("Hello")
    history.type_in(" world")
    assert str(text) == "Hello world|"

    history.undo()
    assert str(text) == "Hello|"
    history.undo()
    assert str(text) == "|"
    history.redo()
    assert str(text) == "Hello|"


def test_a_new_change_clears_redo() -> None:
    """a new change clears the redo stack"""
    text = TextEditor()
    history = History(text)
    history.type_in("Hello")
    history.undo()
    history.type_in("Hi")
    history.redo()

    assert str(text) == "Hi|"


def test_the_cursor_is_saved() -> None:
    """the snapshot keeps the cursor as well as the text"""
    text = TextEditor()
    history = History(text)
    history.type_in("Hello")
    text.move_cursor(0)
    history.type_in(">")
    assert str(text) == ">|Hello"

    history.undo()
    assert str(text) == "|Hello"


def test_editor_run() -> None:
    """homework 1 prints the text after typing, two undos and one redo"""
    assert by(editor.two_words) == [
        "After typing:     Hello world|",
        "After one undo:   Hello|",
        "After two undos:  |",
        "After one redo:   Hello|",
    ]


# Homework 2: a rollback


def test_a_failed_batch_is_rolled_back() -> None:
    """when the second of three transfers fails, every account goes back to where it was"""
    elif_ = Account("Elif", 100)
    burak = Account("Burak", 50)
    mert = Account("Mert", 0)
    batch = Batch()
    batch.add(elif_, burak, 80)
    batch.add(mert, elif_, 30)
    batch.add(burak, mert, 10)

    assert batch.run([elif_, burak, mert]) == "rolled back: Mert cannot pay 30"
    assert [str(account) for account in (elif_, burak, mert)] == [
        "Elif 100", "Burak 50", "Mert 0"]


def test_a_batch_that_succeeds() -> None:
    """a batch where every transfer succeeds is done"""
    elif_ = Account("Elif", 100)
    burak = Account("Burak", 50)
    batch = Batch()
    batch.add(elif_, burak, 80)
    batch.add(burak, elif_, 30)

    assert batch.run([elif_, burak]) == "done"
    assert [str(account) for account in (elif_, burak)] == ["Elif 50", "Burak 100"]


def test_rollback_run() -> None:
    """homework 2 prints a batch that is rolled back and a batch that is done"""
    assert by(rollback.two_batches) == [
        "Batch 1: rolled back: Ayse cannot pay 70 -> Ali 100, Ayse 50, Can 0",
        "Batch 2: done -> Ali 20, Ayse 0, Can 130",
    ]


# Homework 3: an incremental memento


def test_two_entries() -> None:
    """an edit of two cells on a sheet of 10,000 cells makes a memento with 2 entries"""
    sheet = Sheet(100, 100)
    assert len(sheet) == 10_000

    change = sheet.update({"R1C1": 5, "R2C2": 7})

    assert len(change) == 2


def test_undo_in_reverse_order() -> None:
    """undoing the changes in reverse order gives the old values back"""
    sheet = Sheet(100, 100)
    first = sheet.update({"R1C1": 5, "R2C2": 7})
    second = sheet.update({"R1C1": 9})
    assert sheet["R1C1"] == 9

    sheet.undo(second)
    assert sheet["R1C1"] == 5
    sheet.undo(first)
    assert sheet["R1C1"] == 0
    assert sheet["R2C2"] == 0


def test_incremental_run() -> None:
    """homework 3 prints the size of the sheet and of the memento, and the cells before and
    after undo
    """
    assert by(incremental.two_cells) == [
        "Cells in the sheet: 10000",
        "Cells in the memento: 2",
        "After the edit: R1C1 = 5, R1C2 = 7",
        "After undo:     R1C1 = 0, R1C2 = 0",
    ]


# All three mementos


@pytest.mark.parametrize("memento", [
    TextEditor().save(),
    Account("Ali", 100).save(),
    Sheet(1, 1).update({"R1C1": 5}),
], ids=["Snapshot", "Saved", "Change"])
def test_every_memento_is_closed(memento: object) -> None:
    """each homework memento is frozen, its attributes start with an underscore, and it has
    no public name of its own
    """
    memento_type = type(memento)
    names = [field.name for field in fields(memento_type)]  # type: ignore[arg-type]

    assert names and all(name.startswith("_") for name in names)
    assert [name for name in vars(memento_type) if not name.startswith("_")] == []
    with pytest.raises(FrozenInstanceError):
        setattr(memento, names[0], None)
