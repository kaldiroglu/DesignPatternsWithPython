"""Magazines and their subscribers: one publish, two different reactions."""

from datetime import date

from printed import by

from dev.kaldiroglu.observer.publisher import magazines
from dev.kaldiroglu.observer.publisher.magazines import (
    IndividualSubscriber,
    InstitutionalSubscriber,
    Publication,
    Publisher,
    Subscriber,
)


def test_one_publish_two_reactions() -> None:
    """Akin and Sevgi read the new issue, and BankOne puts it on the shelf"""
    newsweek = Publication("Newsweek")
    newsweek.add_subscriber(IndividualSubscriber("Akin"))
    newsweek.add_subscriber(IndividualSubscriber("Sevgi"))
    newsweek.add_subscriber(InstitutionalSubscriber("BankOne"))

    assert by(lambda: newsweek.publish("2026-10-09")) == [
        "Akin is reading Newsweek - 2026-10-09",
        "Sevgi is reading Newsweek - 2026-10-09",
        "Newsweek - 2026-10-09 is on the shelf of BankOne",
    ]


def test_two_magazines() -> None:
    """a person can subscribe to both magazines, and a removed subscriber is not told"""
    publisher = Publisher()
    akin = IndividualSubscriber("Akin")
    bank = InstitutionalSubscriber("BankOne")
    publisher.newsweek.add_subscriber(akin)
    publisher.four_four_two.add_subscriber(akin)
    publisher.four_four_two.add_subscriber(bank)
    publisher.four_four_two.remove_subscriber(bank)

    assert by(lambda: publisher.four_four_two.publish("May")) == [
        "Akin is reading FourFourTwo - May"]
    assert publisher.newsweek.name == "Newsweek"


def test_unsubscribing_inside_receive() -> None:
    """a subscriber that unsubscribes while it receives an issue does not cost the next one
    that issue
    """

    class Leaver:
        name = "Leaver"

        def receive(self, publication: Publication) -> None:
            publication.remove_subscriber(self)

    leaver = Leaver()
    assert isinstance(leaver, Subscriber)
    newsweek = Publication("Newsweek")
    newsweek.add_subscriber(IndividualSubscriber("Akin"))
    newsweek.add_subscriber(leaver)
    newsweek.add_subscriber(IndividualSubscriber("Sevgi"))

    assert by(lambda: newsweek.publish("May")) == [
        "Akin is reading Newsweek - May", "Sevgi is reading Newsweek - May"]
    assert [subscriber.name for subscriber in newsweek.subscribers] == ["Akin", "Sevgi"]


# ------------------------------------------------------------------ the run


def test_the_run() -> None:
    """the publisher run prints that Akin and Sevgi are reading the issue, and that it is on
    the shelf of BankOne, dated today
    """
    today = date.today().isoformat()

    assert by(magazines.new_newsweek) == [
        "",
        " New Newsweek On The Way",
        f"Akin is reading Newsweek - {today}",
        f"Sevgi is reading Newsweek - {today}",
        f"Newsweek - {today} is on the shelf of BankOne",
    ]
