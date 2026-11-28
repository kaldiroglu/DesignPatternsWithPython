"""The box on the canvas, which both designs share."""

from dataclasses import dataclass


@dataclass
class Graphic:
    """A box on the canvas. Only its x position matters here."""

    name: str
    x: int

    def move(self, dx: int) -> None:
        self.x += dx
