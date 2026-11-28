"""The team chat without the pattern: members that hold each other, members that share a
directory, and a message bus whose clients decide what to show.
"""

from printed import by, count_of, held_by, tidy_code_of

from dev.kaldiroglu.mediator.chat import bus, direct, directory
from dev.kaldiroglu.mediator.chat.bus import ChatClient, Client, GuestClient, Message, MessageBus
from dev.kaldiroglu.mediator.chat.directory import Directory
from dev.kaldiroglu.mediator.chat.direct import team_of_four

# Stage one: every member holds every other member.


def _members_held_by(member: object) -> int:
    """How many members of stage one this object holds, counted from its attributes."""
    return sum(isinstance(held, direct.Member) for held in held_by(member))


def test_twelve_references() -> None:
    """four members hold twelve references to each other: six lines, held from both ends"""
    team = team_of_four()

    assert len(team) == 4
    assert sum(_members_held_by(member) for member in team) == 12
    assert [_members_held_by(member) for member in team] == [3, 3, 3, 3]
    assert [member.references for member in team] == [3, 3, 3, 3]


def test_a_private_message_reaches_only_its_receiver() -> None:
    """it works: a private message goes straight to its receiver and to nobody else"""
    elif_, burak, mert, selin = team_of_four()

    elif_.whisper(mert, "Your review is late.")

    assert mert.inbox == ("Elif (private): Your review is late.",)
    assert burak.inbox == ()
    assert selin.inbox == ()


def test_a_fifth_member() -> None:
    """a fifth member must be added to four lists; a member who was not told never sends
    to them
    """
    team = team_of_four()
    elif_, burak, *_ = team
    can = direct.Member("Can")
    elif_.meet(can)                          # only Elif is told

    burak.say("Lunch at one?")               # Burak does not know Can

    assert can.inbox == ()
    elif_.say("Hello")
    assert can.inbox == ("Elif: Hello",)
    # one new line, held from both ends; three more lines are still missing
    assert sum(_members_held_by(member) for member in [*team, can]) == 14


def test_stage_one_output() -> None:
    """the stage-one run prints the twelve references, the private message, and the
    message Can missed
    """
    assert by(direct.stage_one) == [
        "References held by four members: 12",
        "Mert's inbox:  [Elif (private): Your review is late.]",
        "Burak's inbox: []",
        "Can's inbox:   [Elif: Hello]  (Burak's lunch message is missing)",
    ]


# Stage two: the members share one directory, and every sender applies the rules.


def test_a_new_member_is_added_once() -> None:
    """a new member is added once, to the directory, and everyone can reach them"""
    shared = Directory()
    elif_ = directory.Member("Elif", shared)
    burak = directory.Member("Burak", shared)
    can = directory.Member("Can", shared)

    burak.say("Lunch at one?")

    assert len(shared) == 3
    assert elif_.inbox == ("Burak: Lunch at one?",)
    assert can.inbox == ("Burak: Lunch at one?",)
    assert burak.inbox == (), "the sender skips itself"


def test_the_sender_applies_the_block() -> None:
    """the sender skips anyone who blocked it, for messages to everyone and for private ones"""
    shared = Directory()
    elif_ = directory.Member("Elif", shared)
    burak = directory.Member("Burak", shared)
    mert = directory.Member("Mert", shared)
    mert.block("Burak")

    burak.say("Lunch at one?")
    burak.whisper("Mert", "Are you there?")
    elif_.whisper("Mert", "Your review is late.")

    assert elif_.inbox == ("Burak: Lunch at one?",)
    assert mert.inbox == ("Elif (private): Your review is late.",)


def test_the_rules_are_in_the_sender() -> None:
    """the block rule is written in the sending code, once for `say` and once for
    `whisper`, and the directory has none
    """
    member = tidy_code_of(directory.Member)

    assert count_of(member, "self.name not in other._blocked") == 2
    assert count_of(tidy_code_of(directory.Member.say), "_blocked") == 1
    assert count_of(tidy_code_of(directory.Member.whisper), "_blocked") == 1
    assert "blocked" not in tidy_code_of(Directory)


def test_stage_two_output() -> None:
    """the stage-two run prints one directory of three members, and the block applied by
    the sender
    """
    assert by(directory.stage_two) == [
        "Members in the directory: 3",
        "Elif's inbox: [Burak: Lunch at one?]",
        "Mert's inbox: [Elif (private): Your review is late.]  (Burak is blocked)",
        "The block is checked in Member.say and Member.whisper, by the sender.",
    ]


# Stage three: a message bus, and clients that decide what to show.


def test_the_guest_shows_the_private_message() -> None:
    """the bus delivers Elif's private message to Burak, Mert and Can, and the guest
    client shows it
    """
    message_bus, elif_, burak, mert, can = bus.team_on_a_bus()

    message_bus.publish(Message("Elif", "Mert", "Your review is late."))

    assert message_bus.deliveries == ("Burak", "Mert", "Can")
    assert mert.shown == ("Elif (private): Your review is late.",)
    assert burak.shown == (), "a team client filters"
    assert can.shown == ("Elif: Your review is late.",), "the guest client does not"
    assert elif_.shown == (), "the sender is not delivered to"


def test_a_message_to_everyone() -> None:
    """a message to everyone is shown by every client except the sender"""
    message_bus = MessageBus()
    elif_, burak = ChatClient("Elif"), ChatClient("Burak")
    message_bus.subscribe(elif_)
    message_bus.subscribe(burak)

    message_bus.publish(Message("Burak", None, "Lunch at one?"))

    assert elif_.shown == ("Burak: Lunch at one?",)
    assert burak.shown == ()


def test_no_client_knows_another() -> None:
    """no client holds another client, after a private message and a message to everyone;
    every client fits the `Client` protocol
    """
    message_bus, *clients = bus.team_on_a_bus()
    message_bus.publish(Message("Elif", "Mert", "Your review is late."))
    message_bus.publish(Message("Burak", None, "Lunch at one?"))

    for client in clients:
        assert isinstance(client, Client)
        assert not any(isinstance(held, (ChatClient, GuestClient)) for held in held_by(client))
    assert sum(isinstance(held, Client) for held in held_by(message_bus)) == 4


def test_stage_three_output() -> None:
    """the stage-three run prints the table on the slide: delivered to three clients, and
    the guest shows the private message
    """
    assert by(bus.stage_three) == [
        "Delivered to: [Burak, Mert, Can]",
        "Mert shows:   [Elif (private): Your review is late.]",
        "Burak shows:  []",
        "Can shows:    [Elif: Your review is late.]  (a private message for Mert)",
    ]
