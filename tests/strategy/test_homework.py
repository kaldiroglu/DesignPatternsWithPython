"""Worked solutions for the three homework problems, so that every figure on the homework
slides is one a test asserts.
"""

import pytest
from printed import by

from dev.kaldiroglu.strategy.hw import late_fee, seating, validation
from dev.kaldiroglu.strategy.hw.late_fee import (
    CappedFee,
    FeeRule,
    GraceThenDouble,
    Loan,
    ReturnsDesk,
    StandardFee,
)
from dev.kaldiroglu.strategy.hw.seating import (
    BookingDesk,
    FirstAvailable,
    KeepTogether,
    SeatPlan,
    WindowPreferred,
)
from dev.kaldiroglu.strategy.hw.validation import (
    MinimumLength,
    MixedCharacters,
    NoCommonWords,
    PassphraseRule,
    SignUpForm,
)


class TestSeating:
    """1 - seating a booking"""

    cabin = SeatPlan(3, 4)  # 3 rows, A to D

    def test_three_policies(self) -> None:
        """three policies, three different sets of seats for the same party"""
        desk = BookingDesk(FirstAvailable())
        assert desk.seat(self.cabin, 2) == ["1A", "1B"]

        desk.policy = WindowPreferred()
        assert desk.seat(self.cabin, 2) == ["1A", "1D"]

        desk.policy = KeepTogether()
        assert desk.seat(self.cabin, 2) == ["1A", "1B"]

    def test_keep_together_can_refuse(self) -> None:
        """a policy may legitimately fail where the others succeed"""
        # Two free seats, but never two in the same row.
        scattered = self.cabin.with_taken(
            ["1A", "1B", "1C", "2A", "2B", "2C", "3A", "3B", "3C", "3D"])

        assert len(scattered.free) == 2
        assert FirstAvailable().allocate(scattered, 2) == ["1D", "2D"]
        assert KeepTogether().allocate(scattered, 2) == [], "an empty list is an answer, not an error"

    def test_windows_are_the_edges(self) -> None:
        """window seats are the first and last letter of a row"""
        assert self.cabin.is_window("2A")
        assert self.cabin.is_window("2D")
        assert not self.cabin.is_window("2B")

    def test_the_run_prints_three_policies(self) -> None:
        """the seating run seats a party of two three ways, then shows one policy refusing"""
        assert by(seating.seat_a_party) == [
            "An empty cabin of 3 rows, seats A to D, and a party of two:",
            "  FIRST_AVAILABLE: [1A, 1B]",
            "  WINDOW_PREFERRED: [1A, 1D]",
            "  KEEP_TOGETHER: [1A, 1B]",
            "Free seats left: [1D, 2D]",
            "  FIRST_AVAILABLE: [1D, 2D]",
            "  KEEP_TOGETHER: [] (no row has two free seats)",
        ]


class TestLateFees:
    """2 - what an overdue item costs"""

    ten_days_late = Loan("Design Patterns", 10, 50)

    def test_three_rules(self) -> None:
        """three rules, three charges for the same loan"""
        desk = ReturnsDesk(StandardFee())
        assert desk.charge(self.ten_days_late) == 500

        desk.rule = CappedFee(300)
        assert desk.charge(self.ten_days_late) == 300

        desk.rule = GraceThenDouble(3)
        assert desk.charge(self.ten_days_late) == 700  # 7 chargeable days at double

    def test_inside_the_grace(self) -> None:
        """the grace rule charges nothing inside the grace period"""
        rule: FeeRule = GraceThenDouble(3)
        assert rule.charge(Loan("Refactoring", 3, 50)) == 0
        assert rule.charge(Loan("Refactoring", 4, 50)) == 100

    def test_not_every_rule_is_a_rate(self) -> None:
        """a rule that is not a multiplier is why the protocol is a method"""
        # Doubling after a grace period cannot be written as a rate per day: at ten days the
        # standard rule charges 500 and this one 700, and at two days the standard rule
        # charges 100 and this one nothing.
        assert StandardFee().charge(self.ten_days_late) == 500
        assert GraceThenDouble(3).charge(self.ten_days_late) == 700

        two_days = Loan("Design Patterns", 2, 50)
        assert StandardFee().charge(two_days) == 100
        assert GraceThenDouble(3).charge(two_days) == 0

    def test_negative_days_are_rejected(self) -> None:
        """an item returned early is a mistake, and says so"""
        with pytest.raises(ValueError):
            Loan("Design Patterns", -1, 50)

    def test_the_run_prints_three_charges(self) -> None:
        """the late-fee run charges one late book under three rules on one desk"""
        assert by(late_fee.charge_a_late_book) == [
            "'Design Patterns', 10 days late, 50 a day:",
            "  STANDARD: 500",
            "  CAPPED: 300",
            "  GRACE_THEN_DOUBLE: 700",
            "Two days late: STANDARD 100, GRACE_THEN_DOUBLE 0",
        ]


class TestValidation:
    """3 - what a market requires of a passphrase"""

    @staticmethod
    def strict() -> SignUpForm:
        return SignUpForm(MinimumLength(12), MixedCharacters(), NoCommonWords.the_usual_suspects())

    def test_markets_differ(self) -> None:
        """the market decides the rules, and that is configuration"""
        relaxed = SignUpForm(MinimumLength(8))
        strict = self.strict()

        assert relaxed.accepts("hunter2024")
        assert not strict.accepts("hunter2024")
        assert len(relaxed) == 1
        assert len(strict) == 3

    def test_all_complaints(self) -> None:
        """every complaint is collected, not just the first"""
        complaints = self.strict().complaints("password")

        assert len(complaints) == 4
        assert "shorter than 12 characters" in complaints
        assert "no digits" in complaints
        assert "no punctuation" in complaints
        assert "contains a word from the banned list" in complaints

    def test_one_that_passes(self) -> None:
        """a good passphrase satisfies every rule at once"""
        strict = self.strict()

        assert strict.accepts("kedi-42-balkon!")
        assert strict.complaints("kedi-42-balkon!") == []

    def test_is_a_class_worth_it(self) -> None:
        """and the question the exercise really asks"""
        # MinimumLength is one comparison. NoCommonWords carries data, will grow, and is the
        # one somebody will want to replace with a call to a service. Both are strategies
        # here; only the second earns its class. That is the judgment the exercise is for,
        # and no test settles it. This one only shows the difference in what they hold.
        trivial: PassphraseRule = MinimumLength(8)
        substantial: PassphraseRule = NoCommonWords.the_usual_suspects()

        assert len(trivial.complaints("longenough")) == 0
        assert len(substantial.complaints("my-password-1")) == 1
        assert len(vars(trivial)) == 1
        assert len(vars(substantial)) == 1

    def test_the_run_prints_both_forms(self) -> None:
        """the validation run checks three passphrases on a relaxed form and a strict one"""
        assert by(validation.check_passphrases) == [
            "Relaxed form: 1 rule. Strict form: 3 rules.",
            "'hunter2024'",
            "  relaxed accepts: true",
            "  strict accepts: false [shorter than 12 characters, no punctuation]",
            "'password'",
            "  relaxed accepts: true",
            "  strict accepts: false [shorter than 12 characters, no digits, no punctuation,"
            " contains a word from the banned list]",
            "'kedi-42-balkon!'",
            "  relaxed accepts: true",
            "  strict accepts: true []",
        ]
