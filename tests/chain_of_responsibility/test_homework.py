"""The three homework solutions: a maintenance queue, a middleware chain and a cash machine."""

from printed import by

from dev.kaldiroglu.chain_of_responsibility.hw import cash_dispenser, maintenance, middleware
from dev.kaldiroglu.chain_of_responsibility.hw.cash_dispenser import NoteSlot
from dev.kaldiroglu.chain_of_responsibility.hw.maintenance import (
    BugFixer,
    FeatureDeveloper,
    Kind,
    ProjectTeam,
    Request,
    RequestQueue,
    UiDesigner,
)
from dev.kaldiroglu.chain_of_responsibility.hw.middleware import (
    HttpRequest,
    admin_only,
    chain,
    logging_to,
    powered_by,
)

# Homework 1: the maintenance queue knows only the first developer.


def test_each_request_finds_its_developer() -> None:
    """each request goes to the developer suited for it, and a 30-day improvement reaches
    the project team
    """
    first = BugFixer("Bora")
    (first.then(UiDesigner("Ece"))
          .then(FeatureDeveloper("Fatih"))
          .then(ProjectTeam("the project team")))
    queue = RequestQueue(first)
    queue.add(Request(Kind.BUG, "login fails", 1))
    queue.add(Request(Kind.UI_CHANGE, "new logo", 2))
    queue.add(Request(Kind.IMPROVEMENT, "export to PDF", 10))
    queue.add(Request(Kind.IMPROVEMENT, "new reports", 30))
    queue.add(Request(Kind.PROJECT, "mobile app", 120))

    assert queue.process_all() == [
        "login fails -> Bora",
        "new logo -> Ece",
        "export to PDF -> Fatih",
        "new reports -> the project team",
        "mobile app -> the project team",
    ]


def test_nobody_takes_it() -> None:
    """a request nobody takes goes back to the team lead"""
    first = BugFixer("Bora")

    assert first.take(Request(Kind.UI_CHANGE, "new logo", 2)) == (
        "new logo -> nobody: back to the team lead")


def test_maintenance_output() -> None:
    """the maintenance run prints who takes each of the five requests"""
    assert by(maintenance.five_requests) == [
        "Login fails -> Ali",
        "Faster search -> Kerem",
        "New logo -> Zeynep",
        "New report engine -> the project team",
        "Mobile app -> the project team",
    ]


# Homework 2: a middleware chain, where every link may act and most pass the request on.


def test_every_link_runs() -> None:
    """every link runs for a normal page, in the order of the list"""
    log: list[str] = []
    server = chain([logging_to(log), admin_only, powered_by],
                   lambda request: f"200 {request.path}")

    assert server(HttpRequest("/home", "elif")) == "200 /home [powered by the chain]"
    assert log == ["elif /home"]


def test_the_admin_check_stops_the_request() -> None:
    """the admin check answers 403 itself, so the links after it never run"""
    log: list[str] = []
    reached: list[str] = []

    def end(request: HttpRequest) -> str:
        reached.append(request.path)
        return f"200 {request.path}"

    server = chain([logging_to(log), admin_only, powered_by], end)

    assert server(HttpRequest("/admin/users", "elif")) == "403 forbidden"
    assert log == ["elif /admin/users"], "the logging link before it still ran"
    assert reached == []
    assert server(HttpRequest("/admin/users", "admin")) == (
        "200 /admin/users [powered by the chain]")


def test_the_list_decides_the_order() -> None:
    """the list decides the order: with the admin check first, a refused request is not
    logged
    """
    log: list[str] = []
    server = chain([admin_only, logging_to(log)], lambda request: f"200 {request.path}")

    assert server(HttpRequest("/admin", "elif")) == "403 forbidden"
    assert log == []


def test_middleware_output() -> None:
    """the middleware run prints three answers, then the log"""
    assert by(middleware.three_requests) == [
        "elif  /home:        200 /home [powered by the chain]",
        "elif  /admin/users: 403 forbidden",
        "admin /admin/users: 200 /admin/users [powered by the chain]",
        "The log: [elif /home, elif /admin/users, admin /admin/users]",
    ]


# Homework 3: a cash machine with 200, 100, 50 and 20 notes.


def _machine() -> NoteSlot:
    """Slots of 200, 100, 50 and 20, in that order."""
    first = NoteSlot(200)
    first.then(NoteSlot(100)).then(NoteSlot(50)).then(NoteSlot(20))
    return first


def test_each_slot_pays_its_part() -> None:
    """each slot pays what it can and passes the rest on"""
    assert _machine().pay(370) == ["1 x 200", "1 x 100", "1 x 50", "1 x 20"]


def test_three_hundred_eighty() -> None:
    """380 leaves 10 that nobody can pay"""
    assert _machine().pay(380) == ["1 x 200", "1 x 100", "1 x 50", "1 x 20",
                                   "10 cannot be paid"]


def test_two_hundred_sixty() -> None:
    """260 leaves 10 as well, although 100 + 100 + 20 + 20 + 20 would pay it"""
    assert _machine().pay(260) == ["1 x 200", "1 x 50", "10 cannot be paid"]
    without_the_two_hundred = NoteSlot(100)
    without_the_two_hundred.then(NoteSlot(20))
    split = without_the_two_hundred.pay(260)
    assert split == ["2 x 100", "3 x 20"], (
        "the split exists; the chain does not find it because each slot decides alone")
    counts_and_notes = [part.split(" x ") for part in split]
    assert sum(int(count) * int(note) for count, note in counts_and_notes) == 260


def test_cash_dispenser_output() -> None:
    """the cash-dispenser run prints what is paid for 370, 380 and 260"""
    assert by(cash_dispenser.three_amounts) == [
        "370: [1 x 200, 1 x 100, 1 x 50, 1 x 20]",
        "380: [1 x 200, 1 x 100, 1 x 50, 1 x 20, 10 cannot be paid]",
        "260: [1 x 200, 1 x 50, 10 cannot be paid]",
    ]
