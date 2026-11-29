"""Every design of the example, in the order the course shows them, under four headings.

It holds no example of its own: it calls the runs of the other modules, so each of them can
still be run alone.
"""

from dev.kaldiroglu.decorator.middleware import (
    classic,
    copy_paste,
    flags,
    fluent,
    functional,
    ordering,
    subclasses,
)
from dev.kaldiroglu.decorator.middleware.console import heading


def every_design() -> None:
    """Every design, each printing how many times the supplier was called."""
    heading("THE PROBLEM")
    copy_paste.copy_paste()
    flags.flags()
    subclasses.subclass_chain()

    heading("THE SOLUTION — classic decorators")
    classic.classic_chain()
    ordering.logging_order()
    ordering.timing_order()
    ordering.cache_retry_order()
    ordering.rate_limit_placement()
    classic.vendor_feed()

    heading("THE SOLUTION — variation: functional")
    functional.functional_chain()

    heading("THE SOLUTION — variation: fluent assembly")
    fluent.fluent_chain()
