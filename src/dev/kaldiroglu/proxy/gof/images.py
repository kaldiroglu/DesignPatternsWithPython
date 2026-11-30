"""GoF's own example of the pattern: a document editor whose images are created only when
they are drawn (Proxy, Motivation, p. 207).

| GoF role    | Class                                      |
|-------------|--------------------------------------------|
| Subject     | `Graphic`, a protocol                      |
| RealSubject | `Image`                                    |
| Proxy       | `ImageProxy`, a virtual proxy              |
| Client      | `TextDocument`, a small document editor    |

Creating an `Image` is expensive, because it reads the whole picture from disk. The
`ImageProxy` keeps the file name and the extent, so the editor can lay out the page without
an image. It creates the real `Image` the first time it is drawn, and forwards to it after
that.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class Point:
    """The position of a graphic on the page."""

    x: int
    y: int


@dataclass(frozen=True)
class Extent:
    """The size of a graphic, its width and height. The editor uses it to lay out the
    page, which is why the proxy keeps it."""

    width: int
    height: int


@runtime_checkable
class Graphic(Protocol):
    """The Subject: a graphical element of a document. `Image` and `ImageProxy` both have
    these members, so the editor uses them in the same way and cannot tell them apart."""

    def draw(self, at: Point) -> None:
        """Draws the graphic at a position."""
        ...

    @property
    def extent(self) -> Extent:
        """The size of the graphic, used to lay out the page."""
        ...

    def store(self) -> None:
        """Saves the graphic."""
        ...

    def load(self) -> None:
        """Restores the graphic."""
        ...


# Stands in for the image files on disk: the width and height in each file's header. The
# document stores the same extent in its `ImageProxy`, so a page is drawn at the size it was
# laid out with.
_FILES_ON_DISK: dict[str, Extent] = {
    "diagram.png": Extent(800, 600),
    "photo.png": Extent(1024, 768),
    "map.png": Extent(210, 297),
}


class Image:
    """The RealSubject: the picture itself. Creating one reads the whole picture from disk,
    so the editor should create it only when it must be drawn."""

    def __init__(self, file_name: str) -> None:
        self.file_name = file_name
        self._extent = Extent(0, 0)
        self.load()  # expensive: reads the whole picture at once

    def load(self) -> None:
        print(f"[Image] Loading raster data from '{self.file_name}' (expensive)...")
        self._extent = self._read_extent_from_file()

    def _read_extent_from_file(self) -> Extent:
        """Reads the size from the file's header, and refuses a file that does not exist."""
        if (header := _FILES_ON_DISK.get(self.file_name)) is None:
            raise ValueError(f"no such image file: {self.file_name}")
        return header

    def draw(self, at: Point) -> None:
        print(f"[Image] Drawing '{self.file_name}' {self._extent} at {at}")

    @property
    def extent(self) -> Extent:
        return self._extent

    def store(self) -> None:
        print(f"[Image] Storing raster data of '{self.file_name}'")


class ImageProxy:
    """The Proxy, a virtual proxy: a light stand-in for an `Image`.

    It keeps the file name and an extent, so `extent` is answered without the image. The
    real `Image` is created the first time the proxy is drawn, and every later call is
    forwarded to it. `load_count` counts the images it created.
    """

    def __init__(self, file_name: str, extent: Extent) -> None:
        self._file_name = file_name
        self._extent = extent
        self._image: Image | None = None
        self.load_count = 0

    def _real_image(self) -> Image:
        """Creates the real image the first time, and returns it."""
        if self._image is None:
            self._image = Image(self._file_name)
            self._extent = self._image.extent  # the image's own size from now on
            self.load_count += 1
        return self._image

    def draw(self, at: Point) -> None:
        self._real_image().draw(at)

    @property
    def extent(self) -> Extent:
        """Answered from the extent the proxy keeps: the image is not created."""
        return self._extent

    def store(self) -> None:
        """Only the file name and the extent are saved for a proxy."""
        print(f"[ImageProxy] Storing reference to '{self._file_name}' {self._extent}")

    def load(self) -> None:
        print(f"[ImageProxy] Restoring reference to '{self._file_name}' "
              "(image not loaded yet)")

    @property
    def is_image_loaded(self) -> bool:
        return self._image is not None


class TextDocument:
    """The Client: a small document editor. A document is a list of graphics. Laying out
    the page needs only each graphic's extent; drawing the page is what creates the
    images."""

    def __init__(self) -> None:
        self._graphics: list[Graphic] = []

    def insert(self, graphic: Graphic) -> None:
        self._graphics.append(graphic)

    def layout_extent(self) -> Extent:
        """Puts the graphics one under the other, and returns the size of the page."""
        return Extent(max((g.extent.width for g in self._graphics), default=0),
                      sum(g.extent.height for g in self._graphics))

    def draw(self, at: Point) -> None:
        """Draws every graphic, one under the other, from `at` down."""
        y = at.y
        for graphic in self._graphics:
            graphic.draw(Point(at.x, y))
            y += graphic.extent.height

    def __len__(self) -> int:
        return len(self._graphics)
