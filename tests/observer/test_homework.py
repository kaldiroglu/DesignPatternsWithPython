"""Worked solutions for the three homework problems: every line their runs print."""

from printed import by

from dev.kaldiroglu.observer.hw import account_log, auction, inbox


def test_the_account_log_run() -> None:
    """the hw-accountlog run: a refused withdrawal, and the log's two transactions"""
    assert by(account_log.two_changes) == [
        "Refused: Ayse cannot withdraw 500",
        "Transaction(owner='Ayse', kind='deposit', amount=50, balance_after=150)",
        "Transaction(owner='Ayse', kind='withdrawal', amount=30, balance_after=120)",
    ]


def test_the_auction_run() -> None:
    """the hw-auction run: Deniz stops watching inside the update, and Ayse hears every bid"""
    assert by(auction.three_bids) == [
        "Ayse heard:  [Deniz 150, Ayse 250, Ayse 300]",
        "Deniz heard: [Deniz 150, Ayse 250, too much for Deniz, stops watching]",
        "Leader: Ayse at 300, watchers left: 1",
    ]


def test_the_inbox_run() -> None:
    """the hw-inbox run: the badge pulls the count, the pop-up and the list use the message"""
    assert by(inbox.three_views) == [
        "Badge: 1 unread",
        "Pop-up: new message from Ayse",
        "Badge: 2 unread",
        "Pop-up: new message from Deniz",
        "List: [Meeting at ten, October sales]",
        "After reading all: 0 unread",
    ]
