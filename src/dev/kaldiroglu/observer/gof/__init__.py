"""GoF's own Observer example: a timer and two clocks (Design Patterns, pp. 293-303).

`problem` is a timer that draws its own two clocks. `solution` is GoF's design: a
`ClockTimer` that notifies its observers, and a digital and an analog clock that pull the
time from it.
"""
