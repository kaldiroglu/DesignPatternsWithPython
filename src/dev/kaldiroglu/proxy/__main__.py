"""The Proxy runner: `python -m dev.kaldiroglu.proxy <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.proxy.gof import document
from dev.kaldiroglu.proxy.hw import license as license_proxy
from dev.kaldiroglu.proxy.hw import pricing, remote, vault
from dev.kaldiroglu.proxy.network import firewall
from dev.kaldiroglu.proxy.pm import pm1, pm2, pm3, pm4

RUNS: dict[str, Callable[[], None]] = {
    "pm1": pm1.everyone_gets_through,
    "pm2": pm2.a_stand_in_with_no_shared_type,
    "pm3-screening": pm3.every_call_is_screened,
    "pm3-secretary": pm3.the_secretary_creates_the_pm,
    "pm4": pm4.created_on_the_first_forwarded_call,
    "gof": document.lay_out_and_draw,
    "gof-twenty-figures": document.twenty_figures,
    "network": firewall.three_requests,
    "hw-pricing": pricing.five_requests,
    "hw-remote": remote.a_six_line_basket,
    "hw-vault": vault.two_holders,
    "hw-license": license_proxy.three_seats_five_students,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.proxy <run-name>")
    width = max(map(len, RUNS))
    for name, run in RUNS.items():
        summary = (run.__doc__ or "").strip().splitlines()[0]
        print(f"  {name:<{width}} {summary}")


def main(arguments: list[str] | None = None) -> int:
    """Runs the example the first argument names, and returns the exit status."""
    arguments = sys.argv[1:] if arguments is None else arguments
    if not arguments:
        _list_runs()
        return 0
    name = arguments[0].lower()
    if name not in RUNS:
        print(f"unknown run '{name}'")
        _list_runs()
        return 2
    RUNS[name]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
