"""What both designs lay out: components, and the layout that measures its lines."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Self

PARAGRAPH = ("A document editor breaks a stream of text into lines "
             "and there are many algorithms for it")
"""GoF's own motivation sentence, which the problem and solution runs lay out."""

MEASURE = 26
"""The column width. At this width the two text algorithms give different lines."""


@dataclass(frozen=True)
class Component:
    """One thing on a line of text: a word, an image, a rule.

    GoF's Strategy chapter (p. 315) uses a document editor called Lexi, and what it lays out
    is a stream of components. A line-breaking algorithm needs to know only two things about
    one: how wide it is, and whether the line may break after it.

    - `text`: what it says, so the result can be read back
    - `width`: how much room it takes
    - `breakable`: whether a line may end here
    """

    text: str
    width: int
    breakable: bool

    @classmethod
    def word(cls, text: str) -> Self:
        """A word, after which a line may break."""
        return cls(text, len(text), True)

    @classmethod
    def glued(cls, text: str) -> Self:
        """Something that must stay with what follows, such as a figure and its caption."""
        return cls(text, len(text), False)


@dataclass(frozen=True)
class Layout:
    """The result of laying components out: which components went on which line.

    `len(layout)` is the number of lines.

    - `lines`: the components, grouped by the line they were placed on
    - `line_width`: the column width they were fitted into
    """

    lines: Sequence[Sequence[Component]]
    line_width: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "lines", tuple(tuple(line) for line in self.lines))

    def __len__(self) -> int:
        return len(self.lines)

    def width_of(self, line: int) -> int:
        """How wide the text on one line came out, with one space between components."""
        components = self.lines[line]
        return sum(component.width for component in components) + max(0, len(components) - 1)

    def slack_on(self, line: int) -> int:
        """The room left over on one line. A good break makes this small."""
        return self.line_width - self.width_of(line)

    @property
    def worst_slack(self) -> int:
        """The worst gap on any line except the last, which is where bad breaks show.

        Zero when there is no such line, or when every such line is over the measure.
        """
        return max([0, *(self.slack_on(i) for i in range(len(self) - 1))])

    def render(self) -> list[str]:
        """The text as it would be read, one line per entry."""
        return [" ".join(component.text for component in line) for line in self.lines]


def show_layout() -> None:
    """Shows the shared types on their own: words as components, and a layout that measures its lines."""
    first = [Component.word("A"), Component.word("document"), Component.word("editor")]
    second = [Component.word("breaks"), Component.word("lines")]
    layout = Layout([first, second], 20)

    print(f"A layout of {len(layout)} lines in a 20-column measure:")
    for i, text in enumerate(layout.render()):
        print(f"  '{text}' width {layout.width_of(i)}, slack {layout.slack_on(i)}")
    print(f"Worst slack, last line not counted: {layout.worst_slack}")
