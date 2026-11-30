"""Stage 1, no proxy: everyone gets through, and the Prime Minister screens her own calls.

`PM` does two jobs. It resolves problems, which is the Prime Minister's work, and it
decides which problems are worth her time, which is not. The screening rule is inside the
class it exists to protect, and every `Citizen` holds the Prime Minister herself.
"""

from dataclasses import dataclass


class PM:
    """The Prime Minister, who listens to every call and screens it herself."""

    def __init__(self) -> None:
        self.problems_heard = 0
        self.problems_resolved = 0

    def listen(self, problem: str) -> None:
        self.problems_heard += 1
        print("PM: listening to you.")
        if self._worth_my_time(problem):
            self._resolve(problem)
        else:
            print("PM: that is not something I deal with.")

    def find_job(self, name: str) -> None:
        print(f"PM: do not ask me to find a job for you, {name}.")

    def _worth_my_time(self, problem: str) -> bool:
        """The screening rule. It is a sensible rule in the wrong class: the Prime Minister
        runs it herself, on every call, before she can do any of her own work."""
        text = problem.lower()
        return "job" not in text and "cousin" not in text

    def _resolve(self, problem: str) -> None:
        self.problems_resolved += 1
        print(f"PM: I will have this resolved — {problem}")


@dataclass(frozen=True)
class Citizen:
    """A citizen who holds the Prime Minister herself."""

    name: str
    pm: PM

    def tell_problem(self, problem: str) -> None:
        self.pm.listen(problem)

    def ask_for_job(self) -> None:
        self.pm.find_job(self.name)


def everyone_gets_through() -> None:
    """Stage 1: no proxy. Both calls reach the Prime Minister, and she screens them."""
    pm = PM()
    ayse = Citizen("Ayse", pm)
    bora = Citizen("Bora", pm)

    ayse.tell_problem("the bridge on the coast road is closed")
    print()
    bora.tell_problem("my cousin needs a job at the ministry")
    print()
    bora.ask_for_job()

    print()
    print(f"problems heard by the PM herself : {pm.problems_heard}")
    print(f"problems actually resolved       : {pm.problems_resolved}")
    print("""
Both calls reached her. She listened to both, and screened both,
before doing any work of her own.

Two things are wrong, and neither is the screening rule:
  1. The Prime Minister's class contains a job that is not hers.
  2. Every citizen holds a direct reference to her. There is no
     way to change who answers without changing the citizens.""")
