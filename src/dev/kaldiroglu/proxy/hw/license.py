"""Homework 4, a license proxy: three seats of an expensive application, and five students.

| GoF role    | Class                    |
|-------------|--------------------------|
| Subject     | `Application`, a protocol |
| RealSubject | `VlsiDesigner`           |
| Proxy       | `LicenseProxy`           |

A program must find a free seat before it starts anything. One class, `LicenseProxy`, is
three of GoF's four kinds of proxy at once:

- protection: `launch()` refuses when every seat is taken, with an error and not a
  half-started application;
- virtual: the real application is not created until a seat is granted, so a refused
  student costs no object;
- smart reference: `close()` gives the seat back, and the student who waited longest gets
  it.

`LicenseServer` is not the pattern. It is the resource that is rationed. The pattern is
`LicenseProxy`, in front of the application. The student's code names `Application`, which
says nothing about a license.
"""

from collections import deque
from typing import ClassVar, Protocol, runtime_checkable

PRODUCT = "VlsiDesigner"
SEATS = 3
STUDENTS = ("Ayse", "Bora", "Cem", "Deniz", "Ece")
_NUMBER_WORDS = ("No", "One", "Two", "Three", "Four", "Five")


class NoLicenseAvailableError(Exception):
    """Raised when every seat is taken. `position` is where the refused student now stands
    in the queue, counting from 1."""

    def __init__(self, message: str, position: int) -> None:
        super().__init__(message)
        self.position = position


class ApplicationStateError(Exception):
    """A call the application's state does not allow, such as opening a document before a
    seat was granted."""


@runtime_checkable
class Application(Protocol):
    """The Subject: what a student wants to use, and the only type the student's code
    names. Nothing here says that a seat has to be found first."""

    def launch(self) -> None:
        """Starts the application. It is expensive: it is the thing that is rationed."""
        ...

    def open(self, document: str) -> str: ...

    def close(self) -> None:
        """Finished with it. For the proxy, this is also when the seat goes back."""
        ...


class LicenseServer:
    """The seats the university bought, and the queue for the next free one.

    Waiting is a queue that a release takes from, not a thread that sleeps, so all of it is
    tested without timing. A student who gets no seat joins the queue, and is given the
    seat of the next student who closes.
    """

    def __init__(self, product: str, seats: int) -> None:
        self.product = product
        self.seats = seats
        self._holders: set[str] = set()
        self._waiting: deque[str] = deque()

    def acquire(self, user: str) -> bool:
        """Takes a seat if one is free; otherwise joins the queue and returns `False`."""
        if user in self._holders:
            return True  # already holds one: do not count it twice
        if len(self._holders) < self.seats:
            self._holders.add(user)
            return True
        if user not in self._waiting:
            self._waiting.append(user)
        return False

    def release(self, user: str) -> str | None:
        """Gives a seat back, and returns the student who waited longest and now holds it,
        or `None` when nobody was waiting."""
        if user not in self._holders:
            return None
        self._holders.remove(user)
        if not self._waiting:
            return None
        promoted = self._waiting.popleft()
        self._holders.add(promoted)
        return promoted

    def is_holding(self, user: str) -> bool:
        return user in self._holders

    @property
    def in_use(self) -> int:
        return len(self._holders)

    @property
    def available(self) -> int:
        return self.seats - len(self._holders)

    @property
    def queue(self) -> list[str]:
        """The waiting students, the longest-waiting first."""
        return list(self._waiting)


class VlsiDesigner:
    """The RealSubject: the licensed application. It knows nothing about licenses, seats or
    queues, so the university can buy more seats without changing it.

    It counts the objects created since `reset_launch_count`, so a test can show that no
    application was built for a student who got no seat. Only `LicenseProxy` creates one.
    """

    launch_count: ClassVar[int] = 0

    def __init__(self, user: str) -> None:
        self._user = user
        self._running = False
        VlsiDesigner.launch_count += 1  # in the real application, seconds of start-up

    def launch(self) -> None:
        self._running = True
        print(f"VlsiDesigner: started for {self._user}")

    def open(self, document: str) -> str:
        if not self._running:
            raise ApplicationStateError("not started")
        return f"VlsiDesigner[{self._user}] editing {document}"

    def close(self) -> None:
        self._running = False
        print(f"VlsiDesigner: closed for {self._user}")

    @classmethod
    def reset_launch_count(cls) -> None:
        cls.launch_count = 0


class LicenseProxy:
    """The Proxy, of three kinds: protection, virtual and smart reference.

    A student holds an `Application`, and the same code runs whether the university
    bought three seats or three hundred.
    """

    def __init__(self, user: str, server: LicenseServer) -> None:
        self._user = user
        self._server = server
        self._real: VlsiDesigner | None = None  # created only once a seat is granted

    def launch(self) -> None:
        if not self._server.acquire(self._user):
            position = self._server.queue.index(self._user) + 1
            raise NoLicenseAvailableError(
                f"all {self._server.seats} seats for {self._server.product} are in use; "
                f"{self._user} is number {position} in the queue", position)
        if self._real is None:
            self._real = VlsiDesigner(self._user)  # the expensive part, and only now
        self._real.launch()

    def open(self, document: str) -> str:
        if self._real is None:
            raise ApplicationStateError(f"{self._user} has no license; launch() first")
        return self._real.open(document)

    def close(self) -> None:
        """Gives the seat back. The real application is closed but kept, so the same
        student does not pay for the start-up twice."""
        if self._real is None:
            return
        self._real.close()
        if (promoted := self._server.release(self._user)) is not None:
            print(f"LicenseProxy: seat released by {self._user} — {promoted} may now launch")

    @property
    def has_license(self) -> bool:
        """Whether this student holds one of the university's seats now."""
        return self._server.is_holding(self._user)


def _listed(names: list[str]) -> str:
    """A list of names as the run prints it: `[Deniz, Ece]`."""
    return f"[{', '.join(names)}]"


def three_seats_five_students() -> None:
    """Homework 4: three seats, five students, and how many applications were created."""
    VlsiDesigner.reset_launch_count()
    server = LicenseServer(PRODUCT, SEATS)
    sessions = [LicenseProxy(student, server) for student in STUDENTS]

    for student, session in zip(STUDENTS, sessions, strict=True):
        try:
            session.launch()
            print(f"  {student}: {session.open('adder.vhd')}")
        except NoLicenseAvailableError as refusal:
            print(f"  {student}: refused — {refusal}")
    refused = sum(not session.has_license for session in sessions)

    print()
    print(f"Seats                    : {server.seats}")
    print(f"In use                   : {server.in_use}")
    print(f"Waiting                  : {_listed(server.queue)}")
    print(f"Applications created     : {VlsiDesigner.launch_count}")
    print()

    ayse, deniz = sessions[0], sessions[3]
    print("Ayse closes her session:")
    ayse.close()
    print(f"  waiting now             : {_listed(server.queue)}")
    print(f"  Deniz holds a seat?     : {deniz.has_license}")

    print()
    deniz.launch()
    print(f"  {deniz.open('multiplier.vhd')}")
    print()
    print(f"Applications created     : {VlsiDesigner.launch_count}")
    print(f"{_NUMBER_WORDS[refused]} students were refused, and neither cost a single object.")
