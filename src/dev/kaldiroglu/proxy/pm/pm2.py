"""Stage 2, a stand-in that screens, and the reason this stage is not yet the solution.

The screening has moved out of `PM`, and `Proxy` does it well. But `Proxy` and `PM` share
no type: nothing says that one can stand in for the other. So `Citizen` had to change. Its
attribute was a `PM` in stage 1, and here it is a `Proxy`: every client was edited to accept
the stand-in, which is what a proxy should make unnecessary.
"""

from dataclasses import dataclass


class PM:
    """The Prime Minister, relieved of the screening. Everything that reaches `listen` is
    something she should hear."""

    def __init__(self) -> None:
        self.problems_heard = 0

    def listen(self, problem: str) -> None:
        self.problems_heard += 1
        print("PM: listening to you.")
        self._resolve(problem)

    def find_job(self, name: str) -> None:
        print(f"PM: do not ask me to find a job for you, {name}.")

    def _resolve(self, problem: str) -> None:
        print(f"PM: I will have this resolved — {problem}")


class Proxy:
    """A stand-in that screens the calls, in a class of its own.

    It has the methods of `PM` and holds a `PM`, but it is not a `PM`, and no protocol
    says the two can replace each other. A stand-in the client can see is not a proxy.
    """

    def __init__(self, pm: PM) -> None:
        self._pm = pm
        self.calls_screened = 0
        self.calls_passed_on = 0

    def listen(self, problem: str) -> None:
        self.calls_screened += 1
        print("Proxy: let me hear it first.")
        if self._worth_her_time(problem):
            self.calls_passed_on += 1
            self._pm.listen(problem)
        else:
            print("Proxy: I am afraid that is not something she deals with.")

    def find_job(self, name: str) -> None:
        print(f"Proxy: I will see what can be done, {name}.")

    def _worth_her_time(self, problem: str) -> bool:
        text = problem.lower()
        return "job" not in text and "cousin" not in text


@dataclass(frozen=True)
class Citizen:
    """A citizen who now telephones a `Proxy`. In stage 1 the attribute was `pm: PM`: the
    citizen was rewritten because the way she is answered changed."""

    name: str
    proxy: Proxy

    def tell_problem(self, problem: str) -> None:
        self.proxy.listen(problem)

    def ask_for_job(self) -> None:
        self.proxy.find_job(self.name)


def a_stand_in_with_no_shared_type() -> None:
    """Stage 2: a stand-in screens the calls, and the citizen had to be rewritten."""
    pm = PM()
    proxy = Proxy(pm)
    ayse = Citizen("Ayse", proxy)
    bora = Citizen("Bora", proxy)

    ayse.tell_problem("the bridge on the coast road is closed")
    print()
    bora.tell_problem("my cousin needs a job at the ministry")

    print()
    print(f"calls screened by the proxy : {proxy.calls_screened}")
    print(f"calls passed to the PM      : {proxy.calls_passed_on}")
    print(f"problems the PM heard       : {pm.problems_heard}")
    print("""
Better: the Prime Minister's class no longer screens anything,
and one of the two calls never reached her.

Still wrong: Citizen holds a Proxy, not a PM. The two classes
share no type, so the stand-in is visible to every client — and
every client had to be edited to accept it.

A stand-in the client can see is not a proxy.""")
