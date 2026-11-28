"""Before the pattern: a timer that draws its own clocks.

GoF's sample code has a timer and two clocks that show its time. Here the timer draws both
clocks on every tick. A third clock is an edit to the timer, and a clock cannot be closed
while the timer runs.
"""


class ClockTimer:
    """A timer that keeps the time and draws a digital and an analog clock on its screen."""

    def __init__(self) -> None:
        self._seconds = 0
        self._screen: list[str] = []

    def tick(self) -> None:
        self._seconds += 1
        self._draw_digital()
        self._draw_analog()

    def _draw_digital(self) -> None:
        s = self._seconds
        self._screen.append(f"digital {s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}")

    def _draw_analog(self) -> None:
        self._screen.append(f"analog second hand at {self._seconds % 60 * 6} degrees")

    @property
    def screen(self) -> list[str]:
        """A copy of what the clocks have drawn, oldest first."""
        return list(self._screen)


def two_ticks() -> None:
    """Two ticks of a timer that draws its own two clocks."""
    timer = ClockTimer()
    timer.tick()
    timer.tick()
    for line in timer.screen:
        print(line)
