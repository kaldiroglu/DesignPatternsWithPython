"""The person: the caller changes the emotional state, and the person passes greetings on."""

from printed import by

from dev.kaldiroglu.state.person import emotions
from dev.kaldiroglu.state.person.emotions import EmotionalState, HappyState, Person, SadState


def test_the_run_prints_both_states() -> None:
    """the person run prints both greetings in each state"""
    assert by(emotions.happy_then_sad) == [
        "Hello in happy state: Hello, friend!",
        "Goodbye in happy state: Bye, friend!",
        "",
        "Hello in sad state: Hello. Sniff, sniff.",
        "Goodbye in sad state: Bye. Sniff, sniff.",
    ]


def test_the_person_is_not_a_state() -> None:
    """the person is the context, not a state: it holds a state and does not inherit one"""
    person = Person(HappyState())

    assert EmotionalState not in Person.__mro__
    assert isinstance(person.emotional_state, EmotionalState)
    assert not isinstance(person.emotional_state, Person)
    # The protocol is structural: the person has the same two methods, so this check alone
    # cannot tell a context from a state.
    assert isinstance(person, EmotionalState)


def test_a_greeting_does_not_change_the_state() -> None:
    """a greeting does not change the state"""
    person = Person(SadState())
    person.say_hello()

    assert person.say_goodbye() == "Bye. Sniff, sniff."
