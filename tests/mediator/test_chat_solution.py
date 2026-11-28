"""The chat room as the mediator: it decides who receives each message."""

from printed import by, held_by

from dev.kaldiroglu.mediator.chat import solution
from dev.kaldiroglu.mediator.chat.solution import ChatRoom, Guest, Member, Participant


def test_the_room_delivers_to_mert_only() -> None:
    """the room delivers Elif's private message to Mert only, and the guest shows nothing"""
    room = ChatRoom()
    elif_ = Member("Elif", room)
    Member("Burak", room)
    mert = Member("Mert", room)
    can = Guest("Can", room)

    elif_.whisper("Mert", "Your review is late.")

    assert room.deliveries == ("Mert",)
    assert mert.shown == ("Elif (private): Your review is late.",)
    assert can.shown == ()


def test_a_block_is_kept_by_the_room() -> None:
    """Mert blocks Burak: Burak's message to everyone goes to Elif and Can, not to Mert,
    and his private message to Mert goes nowhere
    """
    room = ChatRoom()
    elif_ = Member("Elif", room)
    burak = Member("Burak", room)
    mert = Member("Mert", room)
    can = Guest("Can", room)

    mert.block("Burak")
    burak.say("Lunch at one?")
    burak.whisper("Mert", "Are you there?")

    assert room.deliveries == ("Elif", "Can")
    assert elif_.shown == ("Burak: Lunch at one?",)
    assert can.shown == ("Burak: Lunch at one?",)
    assert mert.shown == ()
    assert burak.shown == (), "the sender does not receive its own message"


def test_everyone_holds_the_room() -> None:
    """no participant holds another participant; a member holds one object, the room, and
    both kinds fit the `Participant` protocol
    """
    room = ChatRoom()
    elif_ = Member("Elif", room)
    mert = Member("Mert", room)
    can = Guest("Can", room)
    elif_.whisper("Mert", "Your review is late.")
    mert.say("Thanks.")

    for participant in (elif_, mert, can):
        assert isinstance(participant, Participant)
        assert not any(isinstance(held, (Member, Guest)) for held in held_by(participant))
    assert [held for held in held_by(elif_) if isinstance(held, ChatRoom)] == [room]
    assert not any(isinstance(held, ChatRoom) for held in held_by(can))


def test_chat_room_output() -> None:
    """the chat-room run prints what every participant has after the private message and
    after the block
    """
    assert by(solution.chat_room) == [
        "Elif sends Mert a private message:",
        "delivered to [Mert]",
        "Elif shows []",
        "Burak shows []",
        "Mert shows [Elif (private): Your review is late.]",
        "Can shows []",
        "",
        "Mert blocks Burak; Burak says something to everyone:",
        "delivered to [Mert, Elif, Can]",
        "Elif shows [Burak: Lunch at one?]",
        "Burak shows []",
        "Mert shows [Elif (private): Your review is late.]",
        "Can shows [Burak: Lunch at one?]",
        "",
    ]


def test_references_output() -> None:
    """the references run prints the twelve references of stage one"""
    assert by(solution.references) == ["Stage one: 4 members hold 12 references to each other."]


def test_two_ways_output() -> None:
    """the two-ways run sends the same private message through the bus and the room, and
    prints the table on the slide
    """
    assert by(solution.two_ways) == [
        "Stage three: Elif sends Mert a private message.",
        "  delivered to: [Burak, Mert, Can]",
        "  Mert shows:   [Elif (private): Your review is late.]",
        "  Burak shows:  []",
        "  Can shows:    [Elif: Your review is late.]",
        "Chat room: Elif sends Mert a private message.",
        "  delivered to: [Mert]",
        "  Mert shows:   [Elif (private): Your review is late.]",
        "  Can shows:    []",
        "Mert blocks Burak; Burak says something to everyone.",
        "  Elif shows:   [Burak: Lunch at one?]",
        "  Mert shows:   [Elif (private): Your review is late.]",
        "  Can shows:    [Burak: Lunch at one?]",
    ]
