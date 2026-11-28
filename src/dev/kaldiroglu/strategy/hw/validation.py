"""Homework 3: what a market requires of a passphrase, as a list of rules."""

from dataclasses import dataclass
from typing import Protocol, Self, runtime_checkable


@runtime_checkable
class PassphraseRule(Protocol):
    """The Strategy: what a market requires of a passphrase.

    This homework has a trap in it. Two of these rules are a single condition each, and the
    exercise asks whether a class per rule is worth it. The answer is not always yes.
    """

    @property
    def name(self) -> str:
        """The rule's name, for the settings screen."""
        ...

    def complaints(self, passphrase: str) -> list[str]:
        """Every reason this passphrase is not acceptable. Empty means it is fine."""
        ...


@dataclass(frozen=True)
class MinimumLength:
    """A ConcreteStrategy with one condition, and the reason the exercise asks whether it
    deserves a class."""

    minimum: int

    @property
    def name(self) -> str:
        return f"MIN_LENGTH_{self.minimum}"

    def complaints(self, passphrase: str) -> list[str]:
        if len(passphrase) >= self.minimum:
            return []
        return [f"shorter than {self.minimum} characters"]


class MixedCharacters:
    """A ConcreteStrategy: letters, digits and something else, the rule most markets chose."""

    name = "MIXED"

    def complaints(self, passphrase: str) -> list[str]:
        complaints = []
        if not any(character.isalpha() for character in passphrase):
            complaints.append("no letters")
        if not any(character.isdigit() for character in passphrase):
            complaints.append("no digits")
        if all(character.isalnum() for character in passphrase):
            complaints.append("no punctuation")
        return complaints


@dataclass(frozen=True)
class NoCommonWords:
    """A ConcreteStrategy that needs data, which is why it is worth a class where the length
    rule is not.

    It carries a word list, it is the rule that will grow, and it is the one somebody will
    want to replace with a call to a service.
    """

    banned: frozenset[str]
    name = "NO_COMMON_WORDS"

    @classmethod
    def the_usual_suspects(cls) -> Self:
        return cls(frozenset({"password", "123456", "qwerty", "admin", "letmein"}))

    def complaints(self, passphrase: str) -> list[str]:
        lower = passphrase.lower()
        if any(word in lower for word in self.banned):
            return ["contains a word from the banned list"]
        return []


class SignUpForm:
    """The Context: runs whichever rules this market requires.

    It holds a list of strategies, not one. That is a valid shape: GoF's Strategy says
    nothing about how many strategies a context may hold. It is what makes "the market
    decides the rules" one line of setup. `len(form)` is the number of rules.
    """

    def __init__(self, *rules: PassphraseRule) -> None:
        self._rules = list(rules)

    def __len__(self) -> int:
        return len(self._rules)

    def complaints(self, passphrase: str) -> list[str]:
        return [complaint for rule in self._rules for complaint in rule.complaints(passphrase)]

    def accepts(self, passphrase: str) -> bool:
        return not self.complaints(passphrase)


def check_passphrases() -> None:
    """Checks the same passphrases on a relaxed form with one rule and a strict form with three."""
    relaxed = SignUpForm(MinimumLength(8))
    strict = SignUpForm(MinimumLength(12), MixedCharacters(), NoCommonWords.the_usual_suspects())
    print(f"Relaxed form: {len(relaxed)} rule. Strict form: {len(strict)} rules.")

    for passphrase in ["hunter2024", "password", "kedi-42-balkon!"]:
        print(f"'{passphrase}'")
        print(f"  relaxed accepts: {str(relaxed.accepts(passphrase)).lower()}")
        print(f"  strict accepts: {str(strict.accepts(passphrase)).lower()} "
              f"[{', '.join(strict.complaints(passphrase))}]")
