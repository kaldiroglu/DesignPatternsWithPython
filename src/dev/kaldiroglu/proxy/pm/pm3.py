"""Stage 3, the pattern: a `PM` protocol, the real Prime Minister, and a proxy in front of
her.

| GoF role    | Class                |
|-------------|----------------------|
| Subject     | `PM`, a protocol     |
| RealSubject | `RealPM`             |
| Proxy       | `ProxyPM`            |
| Client      | `Citizen`            |

`Citizen` holds a `PM`. In stage 1 `PM` was a class; here it is a protocol, and both
`RealPM` and `ProxyPM` satisfy it, so a citizen cannot tell which one she holds.

Three things are still wrong. `Citizen` takes a `PMSecretary`, so the client changed.
`ProxyPM` receives a `RealPM` that is already built, so the proxy delays nothing: the
Prime Minister exists from the first citizen, before any call. And `RealPM` is public, so
any code can create one and call it directly.
"""

from typing import Protocol, runtime_checkable


@runtime_checkable
class PM(Protocol):
    """The Subject: what a citizen may ask of the Prime Minister's office."""

    def listen(self, problem: str) -> None: ...

    def find_job(self, name: str) -> None: ...


class RealPM:
    """The RealSubject: the Prime Minister, doing one job. She screens nothing and does not
    know that anybody stands in front of her."""

    def __init__(self) -> None:
        self.problems_heard = 0

    def listen(self, problem: str) -> None:
        self.problems_heard += 1
        print("RealPM: listening to you.")
        self._resolve(problem)

    def find_job(self, name: str) -> None:
        print(f"RealPM: do not ask me to find a job for you, {name}.")

    def _resolve(self, problem: str) -> None:
        print(f"RealPM: I will have this resolved — {problem}")


class ProxyPM:
    """The Proxy, a protection proxy: it decides whether a call reaches the real subject.

    It has the methods of `PM` and holds a `PM`, so it can replace the real one and forward
    to it. Decorator has the same shape; the difference is the purpose. A decorator adds to
    what the subject does. This proxy decides whether the subject is called at all, and it
    answers `find_job` by itself, without forwarding.
    """

    def __init__(self, pm: PM) -> None:
        self._pm = pm
        self.calls_screened = 0
        self.calls_passed_on = 0
        self.calls_refused = 0

    def listen(self, problem: str) -> None:
        self.calls_screened += 1
        print("ProxyPM: let me hear it first.")
        if self._worth_her_time(problem):
            self.calls_passed_on += 1
            self._pm.listen(problem)
        else:
            self.calls_refused += 1
            print("ProxyPM: I am afraid that is not something she deals with.")

    def find_job(self, name: str) -> None:
        """Answered here and never forwarded: the request does not reach the real
        subject."""
        print(f"ProxyPM: I will see what can be done, {name}.")

    def _worth_her_time(self, problem: str) -> bool:
        text = problem.lower()
        return "job" not in text and "cousin" not in text


class PMSecretary:
    """How a citizen gets a `PM`: the secretary hands out a `ProxyPM`, and no caller is
    given the `RealPM` behind it.

    The pair is created the first time `get_pm` is called, and `Citizen` calls it when it is
    created. So the Prime Minister exists from the first citizen, before any call. That is
    a lazy factory, not yet a virtual proxy: `pm4` creates her on the first forwarded call.
    """

    def __init__(self) -> None:
        self._pm: PM | None = None

    def get_pm(self) -> PM:
        if self._pm is None:
            self._pm = ProxyPM(RealPM())
        return self._pm

    @property
    def has_been_asked_for_the_pm(self) -> bool:
        """For the runs and the tests: has the office been set up yet?"""
        return self._pm is not None


class Citizen:
    """A citizen who holds a `PM`, and gets it from a `PMSecretary`.

    The attribute is `pm: PM`, the protocol. In stage 1 it was the class `PM`, and in stage
    2 a `Proxy`. The screening now happens, and this class does not know it does.
    """

    name: str
    pm: PM

    def __init__(self, name: str, secretary: PMSecretary) -> None:
        self.name = name
        self.pm = secretary.get_pm()

    def tell_problem(self, problem: str) -> None:
        self.pm.listen(problem)

    def ask_for_job(self) -> None:
        self.pm.find_job(self.name)


def every_call_is_screened() -> None:
    """Stage 3: the citizen holds a PM, and every call is screened."""
    secretary = PMSecretary()
    ayse = Citizen("Ayse", secretary)
    bora = Citizen("Bora", secretary)

    ayse.tell_problem("the bridge on the coast road is closed")
    print()
    bora.tell_problem("my cousin needs a job at the ministry")
    print()
    bora.ask_for_job()

    proxy = secretary.get_pm()
    assert isinstance(proxy, ProxyPM)
    print()
    print(f"calls screened : {proxy.calls_screened}")
    print(f"passed on      : {proxy.calls_passed_on}")
    print(f"refused        : {proxy.calls_refused}")
    print("""
Citizen holds PM, which is now an interface. In stage 1 PM was a
class; the name is the same, the type is not. Citizen does not
know that its calls are screened, and RealPM screens nothing.

This is a protection proxy: one call was refused, and find_job never
reached her.

It is not yet a virtual proxy. The Prime Minister was created when
the first citizen was built, before any call.""")


def the_secretary_creates_the_pm() -> None:
    """Stage 3: the secretary creates the Prime Minister with the first citizen."""
    secretary = PMSecretary()
    print(f"Prime Minister created yet? {secretary.has_been_asked_for_the_pm}")

    Citizen("Ayse", secretary)
    print(f"Prime Minister created yet? {secretary.has_been_asked_for_the_pm}")
