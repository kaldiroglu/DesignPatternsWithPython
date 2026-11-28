"""The lender in four steps: what its `lend` method takes, and what each run prints."""

from collections.abc import Callable
from typing import get_type_hints, is_protocol

from printed import by

from dev.kaldiroglu.command.lender import functions, pattern, problem1, problem2


def lend_hints(lender: type) -> dict[str, object]:
    """The parameter hints of a lender's `lend` method, without its return hint."""
    hints = get_type_hints(lender.lend)
    hints.pop("return")
    return hints


class TestProblem1:
    """step one: the lender knows one borrower class"""

    def test_lends_to_the_borrower(self) -> None:
        """the lender passes the money to the borrower"""
        assert by(lambda: problem1.Lender().lend(problem1.Borrower(), 1000)) == [
            "Borrowing 1000 and spending for family!"]

    def test_lend_names_the_concrete_class(self) -> None:
        """lend takes the concrete Borrower class, so no other borrower fits"""
        assert lend_hints(problem1.Lender) == {"borrower": problem1.Borrower, "money": int}
        assert not is_protocol(problem1.Borrower)

    def test_the_run_prints_one_loan(self) -> None:
        """the run prints one loan"""
        assert by(problem1.lend_once) == ["Borrowing 1000 and spending for family!"]


class TestProblem2:
    """step two: the lender knows a borrower protocol"""

    def test_lend_names_the_protocol(self) -> None:
        """lend takes the Borrower protocol"""
        assert lend_hints(problem2.Lender) == {"borrower": problem2.Borrower, "money": int}
        assert is_protocol(problem2.Borrower)

    def test_any_borrower_works(self) -> None:
        """any borrower works, even one written in this test"""
        received: list[int] = []

        class Recorder:
            def borrow(self, money: int) -> None:
                received.append(money)

        recorder = Recorder()
        assert isinstance(recorder, problem2.Borrower)
        problem2.Lender().lend(recorder, 750)
        assert received == [750]

    def test_two_borrowers(self) -> None:
        """the two borrowers spend the money in two ways"""
        lender = problem2.Lender()

        def lend_to_both() -> None:
            lender.lend(problem2.ConcreteBorrower1(), 1000)
            lender.lend(problem2.ConcreteBorrower2(), 2000)

        assert by(lend_to_both) == ["Borrowing 1000 and spending for family!",
                                    "Borrowing 2000 and spending for school!"]

    def test_the_run_prints_two_loans(self) -> None:
        """the run prints two loans"""
        assert by(problem2.lend_twice) == ["Borrowing 1000 and spending for family!",
                                           "Borrowing 2000 and spending for school!"]


class TestPattern:
    """step three: the lender runs any command"""

    def test_lend_names_only_command(self) -> None:
        """lend takes a Command, and the lender names no concrete command"""
        hints = lend_hints(pattern.Lender)
        assert hints == {"command": pattern.Command, "money": int}
        assert pattern.Borrower not in hints.values()
        assert pattern.TaxOffice not in hints.values()

    def test_the_amount_arrives_at_execute(self) -> None:
        """the money reaches the command at execute time"""
        received: list[int] = []

        class Recorder:
            def execute(self, money: int) -> None:
                received.append(money)

        recorder = Recorder()
        assert isinstance(recorder, pattern.Command)
        lender = pattern.Lender()
        lender.lend(recorder, 1000)
        lender.lend(recorder, 2000)
        assert received == [1000, 2000]

    def test_two_commands(self) -> None:
        """a borrower and a tax office are both commands"""
        lender = pattern.Lender()

        def lend_to_both() -> None:
            lender.lend(pattern.Borrower(), 1000)
            lender.lend(pattern.TaxOffice(), 2000)

        assert by(lend_to_both) == ["Borrowing 1000 and spending for family!",
                                    "Receiving for the tax payment!"]

    def test_the_tax_office_ignores_the_amount(self) -> None:
        """the tax office does not use the amount it is given"""
        lines = by(lambda: pattern.TaxOffice().execute(2000))
        assert len(lines) == 1
        assert "2000" not in lines[0]

    def test_the_run_prints_a_loan_and_a_tax_payment(self) -> None:
        """the run prints a loan and a tax payment"""
        assert by(pattern.lend_to_commands) == ["Borrowing 1000 and spending for family!",
                                                "Receiving for the tax payment!"]


class TestFunctions:
    """the lender with the command as a function: any function of an amount is the borrower"""

    def test_lend_takes_a_function(self) -> None:
        """lend takes a function from an amount to nothing"""
        assert lend_hints(functions.Lender) == {"command": Callable[[int], None], "money": int}

    def test_a_function_is_the_command(self) -> None:
        """a function receives the money at the moment of lending"""
        received: list[int] = []
        lender = functions.Lender()
        lender.lend(received.append, 1000)
        lender.lend(received.append, 2000)
        assert received == [1000, 2000]

    def test_the_run_prints_the_two_lines(self) -> None:
        """the run prints the borrower's line, and the tax office's line with the amount"""
        assert by(functions.lend_to_functions) == ["Borrowing 1000 and spending for family!",
                                                   "Receiving for the tax payment: 2000"]
