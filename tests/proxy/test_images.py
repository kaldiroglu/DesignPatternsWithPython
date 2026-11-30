"""GoF's own example, a virtual proxy: the expensive image is never created unless it is
drawn, and that is counted.
"""

import contextlib
import io

import pytest

from printed import by, held_by

from dev.kaldiroglu.proxy.gof import document
from dev.kaldiroglu.proxy.gof.images import (
    Extent,
    Graphic,
    Image,
    ImageProxy,
    Point,
    TextDocument,
)

A4 = Extent(210, 297)


def images_held_by(proxy: ImageProxy) -> list[Image]:
    return [held for held in held_by(proxy) if isinstance(held, Image)]


def test_the_extent_is_answered_without_loading() -> None:
    """laying out the page does not load the image"""
    proxy = ImageProxy("map.png", A4)

    printed = by(lambda: proxy.extent)

    assert proxy.extent == A4
    assert printed == []
    assert not proxy.is_image_loaded
    assert proxy.load_count == 0
    assert images_held_by(proxy) == []


def test_drawing_loads_the_image_once_and_forwards_every_draw() -> None:
    """the first draw creates the image, the second reuses it, and each draw is drawn
    once"""
    proxy = ImageProxy("map.png", A4)

    first = by(lambda: proxy.draw(Point(0, 0)))
    assert proxy.is_image_loaded
    assert proxy.load_count == 1
    held = images_held_by(proxy)

    second = by(lambda: proxy.draw(Point(10, 10)))

    assert proxy.load_count == 1
    assert len(held) == 1
    assert images_held_by(proxy) == held
    assert first == ["[Image] Loading raster data from 'map.png' (expensive)...",
                     "[Image] Drawing 'map.png' Extent(width=210, height=297) "
                     "at Point(x=0, y=0)"]
    assert second == ["[Image] Drawing 'map.png' Extent(width=210, height=297) "
                      "at Point(x=10, y=10)"]


def test_the_drawn_extent_equals_the_laid_out_extent() -> None:
    """for each image of the document, the real image has the size the layout used, and
    the proxy still reports it after the draw"""
    stored = {"diagram.png": Extent(800, 600), "photo.png": Extent(1024, 768)}

    for file_name, extent in stored.items():
        proxy = ImageProxy(file_name, extent)
        laid_out = proxy.extent
        with contextlib.redirect_stdout(io.StringIO()):
            proxy.draw(Point(0, 0))
            image = Image(file_name)

        assert image.extent == laid_out, file_name
        assert proxy.extent == laid_out, file_name


def test_an_image_file_that_does_not_exist_is_refused() -> None:
    """the real image reads its size from the file, so a missing file is refused"""
    with (contextlib.redirect_stdout(io.StringIO()),
          pytest.raises(ValueError, match="no such image file")):
        Image("missing.png")


def test_the_proxy_can_replace_the_real_image() -> None:
    """the proxy and the image both satisfy Graphic"""
    with contextlib.redirect_stdout(io.StringIO()):
        image = Image("map.png")

    assert isinstance(ImageProxy("map.png", A4), Graphic)
    assert isinstance(image, Graphic)


def test_a_document_of_proxies_costs_nothing_to_lay_out() -> None:
    """twenty figures are laid out, and none of them is read from disk"""
    doc = TextDocument()
    images = [ImageProxy(f"figure-{i}.png", A4) for i in range(20)]
    for image in images:
        doc.insert(image)

    total_height = sum(image.extent.height for image in images)

    assert len(doc) == len(images)
    assert total_height == len(images) * A4.height
    assert doc.layout_extent() == Extent(A4.width, total_height)
    assert not any(image.is_image_loaded for image in images)


def test_the_twenty_figures_run() -> None:
    """what the twenty-figures run prints: twenty images, none read from disk"""
    assert by(document.twenty_figures) == [
        f"figures in the document : {document.FIGURES}",
        f"total page height       : {document.FIGURES * A4.height}",
        "images read from disk   : 0",
    ]


def test_the_demo_run() -> None:
    """what the demo run prints: the page is laid out from the proxies' extents, and each
    image is loaded on its first draw and not on the second"""
    assert by(document.lay_out_and_draw) == [
        "== Building the document (insert proxies — no image is loaded) ==",
        "",
        "== Laying out the page (uses extent — still no image loaded) ==",
        "Total page extent: Extent(width=1024, height=1368)",
        "",
        "== Drawing the page (first draw forces the real images to load) ==",
        "[Image] Loading raster data from 'diagram.png' (expensive)...",
        "[Image] Drawing 'diagram.png' Extent(width=800, height=600) at Point(x=0, y=0)",
        "[Image] Loading raster data from 'photo.png' (expensive)...",
        "[Image] Drawing 'photo.png' Extent(width=1024, height=768) at Point(x=0, y=600)",
        "",
        "== Drawing again (images already loaded — no reload) ==",
        "[Image] Drawing 'diagram.png' Extent(width=800, height=600) at Point(x=0, y=0)",
        "[Image] Drawing 'photo.png' Extent(width=1024, height=768) at Point(x=0, y=600)",
    ]
