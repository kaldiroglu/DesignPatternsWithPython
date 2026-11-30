*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-30*

# Proxy — GoF's image proxy

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The book's own example (Proxy, Motivation, p. 207). A document editor shows large images,
and creating an image is expensive. Opening a document should be fast, so the editor puts
an image proxy in the document in place of each image. GoF (p. 207): "The image proxy
creates the real image only when the document editor asks it to display itself by invoking
its Draw operation."

![GoF's image proxy](uml/Proxy%20-%20Image%20(GoF)%20-%20Class%20Diagram.png)

## The modules

| Module | What it holds |
|---|---|
| `images` | `Graphic`, `Image`, `ImageProxy`, `TextDocument`, and the values `Point` and `Extent` |
| `document` | The two runs |

| GoF role | Class |
|---|---|
| Subject | `Graphic`, a protocol |
| RealSubject | `Image` |
| Proxy | `ImageProxy`, a virtual proxy |
| Client | `TextDocument`, a small document editor |

## How the proxy works

- `ImageProxy` keeps the file name and the image's extent, its width and height. GoF
  (Motivation, p. 208): "The extent lets the proxy respond to requests for its size from the formatter
  without actually instantiating the image."
- `extent` is answered from what the proxy keeps. Laying out the page reads only the
  extents, so it creates no image.
- `draw` creates the real `Image` the first time, and forwards every draw to it.
  `load_count` counts the images the proxy created, and `is_image_loaded` says whether it
  holds one.

GoF's sample code (Sample Code, p. 213) also declares `HandleMouse`. This example keeps
four operations: `draw`, `extent`, `store` and `load`.

## Choices worth seeing

- **`Graphic` is a `typing.Protocol`**, and `extent` is a read-only property on it. `Image`
  and `ImageProxy` do not inherit from it.
- **`Point` and `Extent` are frozen dataclasses**, so the runs print them as
  `Extent(width=1024, height=1368)`.
- **The images are counted from the objects.** A test finds the `Image` objects a proxy
  holds, and checks that there are none after the layout and one after two draws.

## A detail of the demo

The demo inserts `diagram.png` at 800 by 600 and `photo.png` at 1024 by 768, so the layout
is 1024 by 1368. This example has no image files: `Image` reads each size from a small table
that stands in for the files' headers, and the table gives each file the size the document
stored in its proxy. So each image is drawn at the size the page was laid out with. GoF
describe how the proxy answers once the image exists (Motivation, p. 208): "GetExtent
forwards the request to the image only if it's instantiated; otherwise ImageProxy returns
the extent it stores."

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `gof` | `document.lay_out_and_draw` | The layout with no image loaded, the first draw that loads both, the second that loads none |
| `gof-twenty-figures` | `document.twenty_figures` | 20 figures, a page 5,940 high, 0 images read from disk |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/proxy/test_images.py
uv run python -m dev.kaldiroglu.proxy gof
uv run python -m dev.kaldiroglu.proxy gof-twenty-figures
```
