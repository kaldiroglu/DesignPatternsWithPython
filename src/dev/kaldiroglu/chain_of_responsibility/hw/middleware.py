"""Homework 2: a chain where every link may act, and most links pass the request on.

GoF's chain stops at the first link that handles the request. A middleware chain is the
other form: each link does its own work, such as logging or checking, and then calls the
rest of the chain, unless it decides to answer itself. A link is a function that is given
the request and the rest of the chain.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import reduce


@dataclass(frozen=True)
class HttpRequest:
    """A request to a web server: the path and the user who sent it."""

    path: str
    user: str


type Endpoint = Callable[[HttpRequest], str]
"""Something that turns a request into a response: the end of the line, or the rest of the
chain."""

type Middleware = Callable[[HttpRequest, Endpoint], str]
"""One link: it is given the request and the rest of the chain, and returns the response."""


def chain(links: Sequence[Middleware], end: Endpoint) -> Endpoint:
    """Builds the chain: the first middleware in the list runs first, and `end` runs last."""

    def link(rest: Endpoint, middleware: Middleware) -> Endpoint:
        return lambda request: middleware(request, rest)

    return reduce(link, reversed(links), end)


def logging_to(log: list[str]) -> Middleware:
    """A link that writes every user and path to the log, then passes the request on."""

    def logging(request: HttpRequest, rest: Endpoint) -> str:
        log.append(f"{request.user} {request.path}")
        return rest(request)

    return logging


def admin_only(request: HttpRequest, rest: Endpoint) -> str:
    """A link that answers 403 itself for an admin page when the user is not an admin."""
    if request.path.startswith("/admin") and request.user != "admin":
        return "403 forbidden"
    return rest(request)


def powered_by(request: HttpRequest, rest: Endpoint) -> str:
    """A link that lets the rest of the chain answer, then adds a header to the answer."""
    return f"{rest(request)} [powered by the chain]"


def three_requests() -> None:
    """Three requests through a logging, an admin check and a header link.

    Every request is logged; the admin check stops Elif at the admin page.
    """
    log: list[str] = []
    app = chain([logging_to(log), admin_only, powered_by],
                lambda request: f"200 {request.path}")

    print(f"elif  /home:        {app(HttpRequest('/home', 'elif'))}")
    print(f"elif  /admin/users: {app(HttpRequest('/admin/users', 'elif'))}")
    print(f"admin /admin/users: {app(HttpRequest('/admin/users', 'admin'))}")
    print(f"The log: [{', '.join(log)}]")
