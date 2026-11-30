"""Stage 4: the citizen holds a `PM` and knows nothing else, and the proxy creates the real
Prime Minister on the first call it has to forward.

| GoF role    | Class                         |
|-------------|-------------------------------|
| Subject     | `PM`, a protocol              |
| RealSubject | `_RealPM`, private to this module |
| Proxy       | `ProxyPM`                     |
| Client      | `Citizen`                     |

This stage removes what stage 3 still got wrong. `Citizen` takes a `PM`, so it names no
proxy and no secretary. `ProxyPM` starts with no real Prime Minister and creates one on the
first call it forwards, so a refused call and `find_job` never create her. And the real
subject is `_RealPM`: the leading underscore marks it private to this module, and only
`ProxyPM` creates one.

GoF implementation issue 3 (Proxy doesn't always have to know the type of real subject),
p. 213: "But if Proxies are going to instantiate RealSubjects (such as in a virtual proxy),
then they have to know the concrete class." `ProxyPM` creates `_RealPM`, so it names that
class.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@runtime_checkable
class PM(Protocol):
    """The Subject: what a citizen may ask of the Prime Minister's office. `Citizen`
    depends on this and on nothing else."""

    def listen(self, problem: str) -> None: ...

    def find_job(self, name: str) -> None: ...


class _RealPM:
    """The RealSubject: the Prime Minister, doing one job. Only `ProxyPM` creates one."""

    def __init__(self) -> None:
        print("RealPM: the Prime Minister takes office.")

    def listen(self, problem: str) -> None:
        print(f"RealPM: I will have this resolved — {problem}")

    def find_job(self, name: str) -> None:
        print(f"RealPM: do not ask me to find a job for you, {name}.")


class ProxyPM:
    """The Proxy, of two kinds in one class.

    A protection proxy: it decides whether a call reaches the real subject. A virtual
    proxy: it starts with no `_RealPM` and creates one the first time a call has to be
    forwarded.
    """

    def __init__(self) -> None:
        self._real_pm: _RealPM | None = None
        self.calls_screened = 0
        self.calls_passed_on = 0
        self.calls_refused = 0

    def listen(self, problem: str) -> None:
        self.calls_screened += 1
        print("ProxyPM: let me hear it first.")
        if self._worth_her_time(problem):
            self.calls_passed_on += 1
            self._real().listen(problem)
        else:
            self.calls_refused += 1
            print("ProxyPM: I am afraid that is not something she deals with.")

    def find_job(self, name: str) -> None:
        """Answered here and never forwarded, so it never creates the real subject."""
        print(f"ProxyPM: I will see what can be done, {name}.")

    @property
    def real_pm_created(self) -> bool:
        return self._real_pm is not None

    def _real(self) -> _RealPM:
        """The real Prime Minister, created on the first call that needs her."""
        if self._real_pm is None:
            self._real_pm = _RealPM()
        return self._real_pm

    def _worth_her_time(self, problem: str) -> bool:
        text = problem.lower()
        return "job" not in text and "cousin" not in text


@dataclass(frozen=True)
class Citizen:
    """A citizen who holds a `PM`, the protocol. This class names no proxy and no
    secretary, so it does not change when the object behind `PM` does."""

    name: str
    pm: PM

    def tell_problem(self, problem: str) -> None:
        self.pm.listen(problem)

    def ask_for_job(self) -> None:
        self.pm.find_job(self.name)


def created_on_the_first_forwarded_call() -> None:
    """Stage 4: the proxy creates the real Prime Minister on the first call it forwards."""
    proxy = ProxyPM()
    ayse = Citizen("Ayse", proxy)
    bora = Citizen("Bora", proxy)
    print(f"Prime Minister created yet? {proxy.real_pm_created}")
    print()

    bora.tell_problem("my cousin needs a job at the ministry")
    bora.ask_for_job()
    print(f"Prime Minister created yet? {proxy.real_pm_created}")
    print()

    ayse.tell_problem("the bridge on the coast road is closed")
    print(f"Prime Minister created yet? {proxy.real_pm_created}")
    print()

    print(f"calls screened : {proxy.calls_screened}")
    print(f"passed on      : {proxy.calls_passed_on}")
    print(f"refused        : {proxy.calls_refused}")
