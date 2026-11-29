"""The headings the runs print, so that each run printed on its own still looks like part of
the same program."""

_RULE = "=" * 72


def heading(title: str) -> None:
    """A blank line, then the title between two rules."""
    print(f"\n{_RULE}\n{title}\n{_RULE}")


def section(title: str) -> None:
    """A blank line, then `--- title` followed by dashes to 72 characters."""
    print(f"\n--- {title} " + "-" * max(0, 68 - len(title)))
