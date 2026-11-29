"""GoF's two Decorator examples, each without the pattern and then with it."""

from dev.kaldiroglu.decorator.gof import stream_solution, visual_solution


def both_examples() -> None:
    """Both GoF examples, the text view and then the stream, each both ways."""
    visual_solution.both_designs()
    print()
    stream_solution.both_designs()
