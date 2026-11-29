*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Bridge — GoF's window on two platforms

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

GoF's own example. A window toolkit must run on the X Window System and on IBM's
Presentation Manager (PM). There are three kinds of window: a plain window, an icon window
and a transient window, such as a dialog. Both designs draw on a grid of characters, so a
run can show the two platforms side by side.

## The modules

| Module | What it shows |
|---|---|
| `common` | The `Canvas` both designs draw on, and the helpers that print it |
| `problem` | GoF Motivation (p. 151): the platform is a subclass of the window |
| `solution` | GoF Sample Code (p. 157): the window holds a `WindowImp` |

## The platform as a subclass

![The platform as a subclass](uml/Bridge%20-%20Window%20(GoF%20Problem)%20-%20Class%20Diagram.png)

Three window kinds and two platforms make six leaf classes. The X drawing code is in
`XWindow`, `XIconWindow` and `XTransientWindow`. A third platform is three more classes; a
fourth kind is two more. GoF Motivation drawback 2 (p. 152): "It makes client code
platform-dependent." A window made as an `XIconWindow` is an X window until it is thrown
away.

## The window holds a `WindowImp`

![The Bridge](uml/Bridge%20-%20Window%20(GoF)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Window` | Abstraction | Holds a `WindowImp` in `imp`, as GoF name it |
| `IconWindow`, `TransientWindow` | RefinedAbstraction | Each draws its contents with the window's operations |
| `WindowImp` | Implementor | A protocol: `device_rect`, `device_text`, `device_raise`, `device_lower` |
| `XWindowImp`, `PMWindowImp` | ConcreteImplementor | Each platform's calls |

GoF Sample Code (p. 157): `Window` "maintains a reference to a WindowImp, the abstract
class that declares an interface to the underlying windowing system." Here `WindowImp` is a
protocol, and `journal` records each platform call so that a run can print it.

PM has no call that draws a rectangle, so `PMWindowImp.device_rect` draws a path of four
points with `GpiBeginPath`, `GpiPolyLine` and `GpiEndPath`, as GoF's `PMWindowImp::DeviceRect`
does (p. 159). An icon window costs seven PM calls and three X calls, and the window does not
know.

Six classes replace nine, and a third platform is one class instead of three. A window
that exists can move to the other platform: `window.imp = pm`.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `window-problem` | `problem.platform_as_superclass` | Each window kind once per platform, and the count |
| `window-solution` | `solution.platform_behind_an_implementor` | One class per kind on both platforms, and each platform's calls |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/bridge/test_window.py
uv run python -m dev.kaldiroglu.bridge window-problem
uv run python -m dev.kaldiroglu.bridge window-solution
```
