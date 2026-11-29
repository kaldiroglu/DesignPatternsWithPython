"""Homework 3: a survey form of sections that hold questions and other sections.

| GoF role  | Class                      |
|-----------|----------------------------|
| Component | `FormElement`, a protocol  |
| Leaf      | `Question`                 |
| Composite | `Section`                  |

`validate` returns problems, not a number, so a section joins its children's lists instead
of adding numbers. That is the shape most real composite operations have.

This example takes the transparent side of GoF implementation issue 4 (declaring the child
management operations), p. 167: `add` is on `FormElement`, so every element looks alike and
no client tests a type. The price: `Question.add` must fail when it runs, and a type checker
accepts the call. GoF, p. 169: "Usually it's better to make Add and Remove fail by default
(perhaps by raising an exception) if the component isn't allowed to have children".
"""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@runtime_checkable
class FormElement(Protocol):
    """The Component: one question or a whole section."""

    @property
    def title(self) -> str: ...

    def validate(self) -> tuple[str, ...]:
        """Everything wrong with this element and anything inside it. Empty means valid."""
        ...

    @property
    def question_count(self) -> int: ...

    @property
    def answered_count(self) -> int: ...

    def render(self, indent: str = "") -> str: ...

    def add(self, element: FormElement) -> None:
        """Adds a child. A question raises `TypeError`: the mistake is accepted by a type
        checker and fails when it runs."""
        ...


@dataclass(eq=False)
class Question:
    """A Leaf: one question, answered or not."""

    title: str
    required: bool
    answer: str | None = None

    @property
    def is_answered(self) -> bool:
        return bool(self.answer and self.answer.strip())

    def validate(self) -> tuple[str, ...]:
        missing = self.required and not self.is_answered
        return (f"required and unanswered: {self.title}",) if missing else ()

    @property
    def question_count(self) -> int:
        return 1

    @property
    def answered_count(self) -> int:
        return 1 if self.is_answered else 0

    def render(self, indent: str = "") -> str:
        mark = "[x]  " if self.is_answered else "[ ] *" if self.required else "[ ]  "
        return f"{indent}{mark} {self.title}"

    def add(self, element: FormElement) -> None:
        """Refuses, because a question has no children. This fails when the program runs:
        the call itself is accepted."""
        raise TypeError(f"a question has no children: {self.title}")


class Section:
    """The Composite: a titled group of questions and other sections."""

    def __init__(self, title: str, *elements: FormElement) -> None:
        self.title = title
        self._children: list[FormElement] = []
        for element in elements:
            self.add(element)

    def validate(self) -> tuple[str, ...]:
        """Joins the children's lists instead of adding numbers."""
        return tuple(problem for child in self._children for problem in child.validate())

    @property
    def question_count(self) -> int:
        return sum(child.question_count for child in self._children)

    @property
    def answered_count(self) -> int:
        return sum(child.answered_count for child in self._children)

    def render(self, indent: str = "") -> str:
        return "\n".join([f"{indent}{self.title}",
                          *(child.render(indent + "    ") for child in self._children)])

    def add(self, element: FormElement) -> None:
        if element is self:
            raise ValueError("a section cannot contain itself")
        self._children.append(element)

    def __iter__(self) -> Iterator[FormElement]:
        return iter(tuple(self._children))

    def __len__(self) -> int:
        return len(self._children)


def course_feedback() -> FormElement:
    """The form the run fills in: seven questions, three of them answered."""
    return Section(
        "Course feedback",
        Section("About you",
                Question("Name", False, "Bora"),
                Question("Role", True, "engineer"),
                Question("Years of experience", True)),
        Section("The session",
                Question("Which solution was clearest?", True, "Composite"),
                Question("What should we cut?", False),
                Section("Exercises",
                        Question("Was the homework the right length?", True),
                        Question("Anything else?", False))))


def fill_in_the_form() -> None:
    """The form, its counts, its problems, and add on a question."""
    form = course_feedback()
    print(form.render())
    print()
    print(f"{form.answered_count} of {form.question_count} answered")

    print()
    print("validation problems, gathered from the whole tree:")
    for problem in form.validate():
        print(f"  - {problem}")

    print()
    print("Every element above was handled through FormElement. Nothing asked")
    print("whether it held a section or a question, at any depth.")
    print()
    print("That is what transparency buys. Here is what it costs:")
    try:
        Question("Name", False).add(Question("Nested", False))
    except TypeError as error:
        print(f"  {error}")
        print("  ...and the type checker accepted that line without complaint.")
