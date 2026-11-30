"""The two runs of GoF's example: a page laid out and drawn, and a document of twenty figures
laid out without one image read from disk."""

from dev.kaldiroglu.proxy.gof.images import Extent, ImageProxy, Point, TextDocument

A4 = Extent(210, 297)
FIGURES = 20


def lay_out_and_draw() -> None:
    """GoF's Motivation: the page is laid out with no image, and the first draw loads them."""
    print("== Building the document (insert proxies — no image is loaded) ==")
    document = TextDocument()
    document.insert(ImageProxy("diagram.png", Extent(800, 600)))
    document.insert(ImageProxy("photo.png", Extent(1024, 768)))

    print("\n== Laying out the page (uses extent — still no image loaded) ==")
    print(f"Total page extent: {document.layout_extent()}")

    print("\n== Drawing the page (first draw forces the real images to load) ==")
    document.draw(Point(0, 0))

    print("\n== Drawing again (images already loaded — no reload) ==")
    document.draw(Point(0, 0))


def twenty_figures() -> None:
    """A document of twenty figures is laid out, and not one image is read from disk."""
    document = TextDocument()
    images = [ImageProxy(f"figure-{i}.png", A4) for i in range(FIGURES)]
    for image in images:
        document.insert(image)

    total_height = sum(image.extent.height for image in images)
    loaded = sum(image.is_image_loaded for image in images)

    print(f"figures in the document : {len(images)}")
    print(f"total page height       : {total_height}")
    print(f"images read from disk   : {loaded}")
