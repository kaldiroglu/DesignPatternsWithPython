"""Homework 2: a document workflow, with the transitions in one central table.

A document is a draft, in review, published or archived. The homework question was
whether each status should be a class. No: the statuses have no behavior of their own, so
a table from a status and an action to the next status is enough. This is GoF
implementation issue 2 (a table-based alternative). The whole life of a document is one
table, so a reviewer can read every rule on one screen, and a new rule is one line.

The cost: the statuses are only names. A status that needs its own behavior or data, as
the order's `Shipped` state does, does not fit a table.
"""

from enum import Enum, auto


class Action(Enum):
    """What a user can ask a document to do."""

    SUBMIT = auto()
    APPROVE = auto()
    REJECT = auto()
    ARCHIVE = auto()


class Status(Enum):
    """The statuses of a document. They hold no rules; the `Workflow` does."""

    DRAFT = auto()
    IN_REVIEW = auto()
    PUBLISHED = auto()
    ARCHIVED = auto()


class ActionRefusedError(RuntimeError):
    """The workflow has no line for this status and action. The document did not change."""


class Workflow:
    """The table: the four transitions a document may make, and nothing else."""

    def __init__(self) -> None:
        self._next: dict[tuple[Status, Action], Status] = {
            (Status.DRAFT, Action.SUBMIT): Status.IN_REVIEW,
            (Status.IN_REVIEW, Action.APPROVE): Status.PUBLISHED,
            (Status.IN_REVIEW, Action.REJECT): Status.DRAFT,
            (Status.PUBLISHED, Action.ARCHIVE): Status.ARCHIVED,
        }

    def after(self, status: Status, action: Action) -> Status | None:
        """The status after the action, or `None` when the table has no such line."""
        return self._next.get((status, action))


class Document:
    """The Context. It asks the workflow for its next status."""

    def __init__(self, workflow: Workflow) -> None:
        self._workflow = workflow
        self._status = Status.DRAFT

    @property
    def status(self) -> Status:
        return self._status

    def apply(self, action: Action) -> None:
        next_status = self._workflow.after(self._status, action)
        if next_status is None:
            raise ActionRefusedError(f"cannot {action.name.lower()} a "
                                     f"{self._status.name.lower()} document")
        self._status = next_status


def review() -> None:
    """A draft cannot be approved; then it is rejected once, approved and archived."""
    document = Document(Workflow())
    try:
        document.apply(Action.APPROVE)
    except ActionRefusedError as refused:
        print(f"APPROVE -> refused: {refused}")
    for action in (Action.SUBMIT, Action.REJECT, Action.SUBMIT, Action.APPROVE,
                   Action.ARCHIVE):
        document.apply(action)
        print(f"{action.name} -> {document.status.name}")
