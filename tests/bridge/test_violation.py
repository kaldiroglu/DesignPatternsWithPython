"""The override that breaks its parent's promise, and says nothing.

`AType.do_it` prints. `ASubType.do_it` stores the text instead, and a caller holding an
`AType` cannot tell which one it has except by testing the type.
"""

from printed import by, held_by

from dev.kaldiroglu.bridge.basic import pattern as basic
from dev.kaldiroglu.bridge.violation import override
from dev.kaldiroglu.bridge.violation.override import ASubType, AType


def test_the_parent_keeps_its_promise() -> None:
    """the parent type prints, which is the promise"""
    assert by(AType(42, True).do_it) == ["My variable: 42"]


def test_the_subtype_breaks_it_silently() -> None:
    """the subtype prints nothing, and says nothing about it"""
    printed = by(ASubType(42, True).do_it)

    assert printed == []
    assert printed != by(AType(42, True).do_it)


def test_a_caller_cannot_tell() -> None:
    """a caller holding AType cannot tell, except by testing the type"""
    both: list[AType] = [AType(42, True), ASubType(42, True)]

    assert sum(1 for each in both if by(each.do_it)) == 1


def test_the_second_broken_promise() -> None:
    """and the stored string is None until do_it has run"""
    early = ASubType(42, True)
    assert early.a_string_variable is None

    early.do_it()

    assert early.a_string_variable == "My variable: 42"


def test_the_fix_is_delegation() -> None:
    """the fix is delegation, not a better override: the refinement holds one attribute,
    its implementation"""
    implementation = basic.AConcreteImplementation1()
    refinement = basic.ASubAbstraction(implementation)

    assert issubclass(basic.ASubAbstraction, basic.AnAbstraction)
    assert held_by(refinement) == [implementation]


def test_broken_promise_run() -> None:
    assert by(override.broken_promise) == [
        "A caller holding AType, expecting each do_it() to print:",
        "  AType -> My variable: 42",
        "",
        "  ASubType -> ",
        "One line of output, two objects. The second printed nothing, threw",
        "nothing, and logged nothing. A caller cannot tell, and cannot defend",
        "itself except by testing the type — which is the thing polymorphism",
        "was supposed to remove.",
        "",
        "And before do_it() is ever called:",
        "a_string_variable : None",
        "None, because the string is only assigned by the override.",
        "",
        "The fix is not a better override. It is to stop using inheritance to",
        "supply an implementation: see bridge.basic.pattern, where the",
        "refinement delegates to an implementor and keeps its own contract",
        "whichever implementation it is given.",
    ]
