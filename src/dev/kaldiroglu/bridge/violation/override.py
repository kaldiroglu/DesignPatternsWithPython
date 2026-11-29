"""Why the implementation does not belong in a subclass. This is not a Bridge; it is the
reason for one.

`AType` makes a promise: calling `do_it()` prints something. `ASubType` overrides `do_it()`
to store a string instead, and adds `write_it()` to print it later. Every test written for
`ASubType` passes. The harm is to code that holds an `AType`: it was promised output, and
it gets nothing, with no error. It cannot find out except by testing the type, which is
what polymorphism was meant to remove. That breaks the Liskov Substitution Principle: a
subtype must work wherever its parent type works.

A second promise breaks in the same move: `a_string_variable` is set only by the
override, so `write_it()` before `do_it()` prints `None`.

The subclass was used to change how something is done, which is the job of an
implementation. Delegation cannot break the promise this way: in `basic.pattern`,
`ASubAbstraction.do_it()` runs its own code and then calls the implementation, so its own
promise holds whichever implementation it holds.
"""


class AType:
    """A parent type that promises: calling `do_it` prints something."""

    def __init__(self, an_int_variable: int, a_bool_variable: bool) -> None:
        self.an_int_variable = an_int_variable
        self.a_bool_variable = a_bool_variable

    def do_it(self) -> None:
        """Prints. Every caller of this type may rely on that."""
        if self.a_bool_variable:
            print(f"My variable: {self.an_int_variable}")
        else:
            print("Nothing happened!")


class ASubType(AType):
    """The subtype that breaks the promise: its `do_it` stores the text instead of
    printing it."""

    def __init__(self, an_int_variable: int, a_bool_variable: bool) -> None:
        super().__init__(an_int_variable, a_bool_variable)
        self.a_string_variable: str | None = None

    def do_it(self) -> None:
        """Stores instead of printing, and the parent type said this method prints."""
        if self.a_bool_variable:
            self.a_string_variable = f"My variable: {self.an_int_variable}"
        else:
            self.a_string_variable = "Nothing happened!"

    def write_it(self) -> None:
        print(f"a_string_variable : {self.a_string_variable}")


def broken_promise() -> None:
    """A caller holding AType: one of two objects prints nothing, and nothing says so."""
    everything = [AType(42, True), ASubType(42, True)]

    print("A caller holding AType, expecting each do_it() to print:")
    for each in everything:
        print(f"  {type(each).__name__} -> ", end="")
        each.do_it()
        print()

    print("""\
One line of output, two objects. The second printed nothing, threw
nothing, and logged nothing. A caller cannot tell, and cannot defend
itself except by testing the type — which is the thing polymorphism
was supposed to remove.

And before do_it() is ever called:""")

    early = ASubType(42, True)
    early.write_it()

    print("""\
None, because the string is only assigned by the override.

The fix is not a better override. It is to stop using inheritance to
supply an implementation: see bridge.basic.pattern, where the
refinement delegates to an implementor and keeps its own contract
whichever implementation it is given.""")
