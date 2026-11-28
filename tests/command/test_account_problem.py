"""The three designs without the pattern, and what each one costs.

All three undo correctly for the case they were built for, which is what makes them worth
teaching. So every figure the slides quote about them is measured here.
"""

from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.command.account import history, last_move, teller
from dev.kaldiroglu.command.account.domain import Account, Money
from dev.kaldiroglu.command.account.history import HistoryAccount, Kind
from dev.kaldiroglu.command.account.last_move import OneStepAccount
from dev.kaldiroglu.command.account.teller import Teller


def public_members(obj: object) -> set[str]:
    """The names a caller can use on `obj`: its methods, properties and public attributes."""
    return {name for name in dir(obj) if not name.startswith("_")}


# ------------------------------------------------ stage one: the account remembers one move

def test_one_undo_works() -> None:
    """stage one: one undo works"""
    account = OneStepAccount("Deniz", Money("1000.00"))
    account.withdraw(Money("200.00"))
    account.undo()

    assert account.balance == Money("1000.00")


def test_only_one_step() -> None:
    """stage one: a second undo finds nothing, because the first one erased it"""
    account = OneStepAccount("Deniz", Money("1000.00"))
    account.deposit(Money("500.00"))
    account.withdraw(Money("200.00"))

    account.undo()
    account.undo()

    assert account.balance == Money("1500.00"), "the deposit can no longer be undone"


def test_the_account_carries_bookkeeping() -> None:
    """stage one: two of the account's four attributes are bookkeeping"""
    attributes = [name.lstrip("_") for name in vars(OneStepAccount("Deniz", Money()))]

    assert attributes == ["owner", "balance", "last_kind", "last_amount"]
    assert sum(name.startswith("last") for name in attributes) == 2


# ---------------------------------------------------- stage two: the account keeps a history

def test_the_history_works() -> None:
    """stage two: undo as far back as you like, redo, and a journal"""
    account = HistoryAccount("Deniz", Money("1000.00"))
    account.deposit(Money("500.00"))
    account.withdraw(Money("200.00"))

    account.undo()
    account.undo()
    assert account.balance == Money("1000.00")

    account.redo()
    assert account.balance == Money("1500.00")
    assert account.journal == ["deposit 500.00", "withdraw 200.00", "undo withdraw 200.00",
                               "undo deposit 500.00", "redo deposit 500.00"]


def test_a_family_of_helper_methods() -> None:
    """stage two: eight public members, and three of them are banking"""
    every = public_members(HistoryAccount("Deniz", Money()))
    banking = public_members(Account("Deniz", Money()))

    assert len(every) == 8
    assert len(every & banking) == 3, "balance, deposit and withdraw are what an account is for"
    assert every - banking == {"undo", "redo", "can_undo", "can_redo", "journal"}


def test_every_operation_is_three_edits() -> None:
    """stage two: every operation lives in three places"""
    code = tidy_code_of(HistoryAccount)

    assert count_of(code, "match ") == 2, "one match to undo, one to redo"
    assert count_of(code, "case Kind.") == 2 * len(Kind), "each kind is a case in both"


# --------------------------------------------------- stage three: the history moves out

def test_the_teller_works() -> None:
    """stage three: the account is clean again and the teller undoes"""
    deniz = Account("Deniz", Money("1000.00"))
    clerk = Teller()
    clerk.withdraw(deniz, Money("200.00"))
    clerk.deposit(deniz, Money("50.00"))

    clerk.undo()
    clerk.undo()
    assert deniz.balance == Money("1000.00")

    clerk.redo()
    assert deniz.balance == Money("800.00")
    assert public_members(deniz) == {"owner", "balance", "deposit", "withdraw"}, \
        "banking and nothing else"


def test_the_switches_moved() -> None:
    """stage three: the match statements have moved into the teller, and there are still two"""
    code = tidy_code_of(Teller)

    assert count_of(code, "match ") == 2
    assert count_of(code, "case Kind.") == 2 * len(Kind)


# ------------------------------------------------------------- the problem with stage three

def test_the_reversal() -> None:
    """the problem with stage three: undo takes back half a transfer, and 300 lira vanish"""
    deniz = Account("Deniz", Money("1000.00"))
    emre = Account("Emre", Money("0.00"))
    clerk = Teller()

    clerk.transfer(deniz, emre, Money("300.00"))
    assert deniz.balance == Money("700.00")
    assert emre.balance == Money("300.00")

    # The teller presses Undo once, to take back the transfer.
    clerk.undo()

    assert deniz.balance == Money("700.00"), "the withdrawal is still there"
    assert emre.balance == Money("0.00"), "the deposit is gone"
    assert Money("1000.00") - (deniz.balance + emre.balance) == Money("300.00"), \
        "money that left one account and arrived nowhere"

    # One transfer, and the journal cannot tell it was one.
    assert clerk.journal == ["withdraw 300.00 Deniz", "deposit 300.00 Emre",
                             "undo deposit 300.00 Emre"]


def test_the_transfer_reuses_and_records_twice() -> None:
    """the problem with stage three: transfer adds no case, which is why it breaks"""
    code = tidy_code_of(Teller.transfer)

    assert count_of(code, "self.withdraw(") == 1
    assert count_of(code, "self.deposit(") == 1
    assert count_of(code, "_record(") == 0, "it records nothing of its own"


# ------------------------------------------------------------------- the runs the slides show

def test_stage_one_run_prints() -> None:
    """the stage-one run: the second undo does nothing"""
    assert by(last_move.stage_one) == [
        "Stage one: deposit 500, withdraw 200, undo twice. Balance: 1500.00"
        " (the second undo did nothing)",
    ]


def test_stage_two_run_prints() -> None:
    """the stage-two run: both steps undone, and the journal"""
    assert by(history.stage_two) == [
        "Stage two: the same steps. Balance: 1000.00",
        "Stage two journal: [deposit 500.00, withdraw 200.00, undo withdraw 200.00,"
        " undo deposit 500.00]",
    ]


def test_transfer_undo_run_prints() -> None:
    """the transfer-undo run: one undo takes back only the deposit"""
    assert by(teller.transfer_undo) == [
        "Stage three: transfer 300 from Deniz to Emre. Deniz 700.00, Emre 300.00",
        "Undo pressed once. Deniz 700.00, Emre 0.00",
        "Undo took back only the deposit. 300.00 lira left Deniz and arrived nowhere.",
        "Journal: [withdraw 300.00 Deniz, deposit 300.00 Emre, undo deposit 300.00 Emre]",
    ]
