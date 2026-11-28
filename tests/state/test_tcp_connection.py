"""GoF's TCP connection (Design Patterns, pp. 305-313), before and after the pattern: the two
versions give the same logs.
"""

import inspect
from itertools import product

from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.state.gof import problem, solution
from dev.kaldiroglu.state.gof.solution import (
    CLOSED,
    ESTABLISHED,
    LISTEN,
    TCPClosed,
    TCPConnection,
    TCPEstablished,
    TCPListen,
    TCPState,
)

REQUESTS = ("active_open", "passive_open", "send", "acknowledge", "close")


def _run(connection: problem.TCPConnection | TCPConnection, request: str) -> None:
    if request == "send":
        connection.send("data")
    else:
        getattr(connection, request)()


def test_both_versions_agree() -> None:
    """both versions give the same log and the same state for every three requests in a row"""
    for path in product(REQUESTS, repeat=3):
        before, after = problem.TCPConnection(), TCPConnection()
        for request in path:
            _run(before, request)
            _run(after, request)
        assert before.log == after.log, path
        assert before.state == after.state, path


def test_established() -> None:
    """an established connection sends, acknowledges, and goes back to listening when closed"""
    connection = TCPConnection()
    connection.active_open()
    assert connection.state == "ESTABLISHED"

    connection.send("hello")
    connection.acknowledge()
    connection.close()

    assert connection.log == ("send SYN", "sent: hello", "ACK", "send FIN")
    assert connection.state == "LISTEN"


def test_listen_and_closed() -> None:
    """a listening connection opens when it sends, and a closed one ignores send"""
    connection = TCPConnection()
    connection.send("x")
    connection.passive_open()
    assert connection.state == "LISTEN"
    connection.send("x")

    assert connection.log == ("ignored: send", "send SYN, SYN-ACK")
    assert connection.state == "ESTABLISHED"


def test_five_requests_three_states() -> None:
    """before the pattern, five requests and three states: every request is a match"""
    assert count_of(tidy_code_of(problem.TCPConnection), "match self._state:") == 5
    assert len(problem._State) == 3
    established = [request for request in REQUESTS
                   if "ESTABLISHED" in tidy_code_of(getattr(problem.TCPConnection, request))]
    assert established == list(REQUESTS), (
        "the rules of the established state are in all five methods")


def test_defaults_and_change_state() -> None:
    """the state ignores every request by default, and only the states change the connection"""
    assert inspect.isabstract(TCPState)
    assert TCPState.__abstractmethods__ == {"name"}
    for request in REQUESTS:
        assert request in vars(TCPState), request

    assert "_change_state" in vars(TCPConnection)
    assert "change_state" not in dir(TCPConnection), "no public way to change the state"


def test_shared_states() -> None:
    """each concrete state is one shared object, because it holds no data"""
    for state_class, shared in ((TCPClosed, CLOSED), (TCPListen, LISTEN),
                                (TCPEstablished, ESTABLISHED)):
        assert state_class.__slots__ == (), state_class.__name__
        assert not hasattr(shared, "__dict__"), "a state object cannot hold data"

    first, second = TCPConnection(), TCPConnection()
    first.active_open()
    second.active_open()
    assert first._state is second._state is ESTABLISHED
    assert TCPConnection().state == "CLOSED"


# ------------------------------------------------------------------ the runs


LOG = "[ignored: acknowledge, send SYN, sent: hello, ACK, send FIN]"


def test_the_both_logs_run() -> None:
    """the gof run prints the same log for the match version and for State objects"""
    assert by(solution.both_logs) == [f"Switch:       {LOG} -> LISTEN",
                                      f"State objects: {LOG} -> LISTEN"]


def test_the_problem_run() -> None:
    """the gof-problem run prints the log and the state after the five requests"""
    assert by(problem.five_requests) == [f"Log:   {LOG}", "State: LISTEN"]


def test_the_solution_run() -> None:
    """the gof-solution run prints the state at the start and after the open, then the log"""
    assert by(solution.five_requests) == [
        "State at the start: CLOSED",
        "State after active_open: ESTABLISHED",
        f"Log:   {LOG}",
        "State: LISTEN",
    ]
