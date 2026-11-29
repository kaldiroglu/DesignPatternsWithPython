"""Subsystem classes of GoF's compiler: the tokens, the scanner that makes them and the
parser that reads them (GoF Sample Code, p. 189).

The language is small: one statement on each line.

    statement  := IDENT '=' expression | 'return' expression
    expression := term (('+' | '-') term)*
    term       := INT | IDENT
"""

import re
from dataclasses import dataclass
from enum import Enum, auto

from dev.kaldiroglu.facade.gof.program import ProgramNode, ProgramNodeBuilder


class Kind(Enum):
    """The kinds of token in the language."""

    IDENT = auto()
    INT = auto()
    ASSIGN = auto()
    PLUS = auto()
    MINUS = auto()
    RETURN = auto()
    NEWLINE = auto()
    EOF = auto()


@dataclass(frozen=True)
class Token:
    """Subsystem class: one token of the source, such as `IDENT('x')` or `PLUS('+')`."""

    kind: Kind
    text: str

    def __str__(self) -> str:
        return self.kind.name + (f"('{self.text}')" if self.text else "")


_TOKEN = re.compile(r"""
      (?P<NEWLINE>\n)
    | (?P<SPACE>[ \t\r]+)
    | (?P<INT>[0-9]+)
    | (?P<WORD>[A-Za-z][A-Za-z0-9]*)
    | (?P<ASSIGN>=)
    | (?P<PLUS>\+)
    | (?P<MINUS>-)
    | (?P<OTHER>.)
""", re.VERBOSE)


def _tokens(source: str) -> list[Token]:
    """The tokens of `source`, ending with one `EOF` token."""
    tokens = []
    for match in _TOKEN.finditer(source):
        text = match.group()
        match match.lastgroup:
            case "SPACE":
                continue
            case "NEWLINE":
                tokens.append(Token(Kind.NEWLINE, ""))
            case "WORD":
                tokens.append(Token(Kind.RETURN if text == "return" else Kind.IDENT, text))
            case "OTHER":
                raise ValueError(f"Unexpected character: '{text}'")
            case group:
                tokens.append(Token(Kind[str(group)], text))
    tokens.append(Token(Kind.EOF, ""))
    return tokens


class Scanner:
    """Subsystem class: turns source text into tokens, one token at a time.

    `scan` gives the next token and moves past it, as GoF's `Scanner::Scan` does; `peek`
    gives it without moving. At the end both keep giving the `EOF` token.
    """

    def __init__(self, source: str) -> None:
        self._tokens = _tokens(source)
        self._position = 0

    def peek(self) -> Token:
        return self._tokens[self._position]

    def scan(self) -> Token:
        token = self.peek()
        if self._position < len(self._tokens) - 1:
            self._position += 1
        return token


class Parser:
    """Subsystem class: reads the scanner's tokens and calls the builder to make the parse
    tree. The parser never creates a node itself; that is the builder's job."""

    def parse(self, scanner: Scanner, builder: ProgramNodeBuilder) -> None:
        """Parses every statement the scanner gives into `builder`."""
        while scanner.peek().kind is not Kind.EOF:
            if scanner.peek().kind is Kind.NEWLINE:
                scanner.scan()
                continue
            builder.add_statement(self._statement(scanner, builder))

    def _statement(self, scanner: Scanner, builder: ProgramNodeBuilder) -> ProgramNode:
        if scanner.peek().kind is Kind.RETURN:
            scanner.scan()
            return builder.new_return(self._expression(scanner, builder))
        identifier = self._expect(scanner, Kind.IDENT)
        self._expect(scanner, Kind.ASSIGN)
        return builder.new_assignment(identifier.text, self._expression(scanner, builder))

    def _expression(self, scanner: Scanner, builder: ProgramNodeBuilder) -> ProgramNode:
        left = self._term(scanner, builder)
        while scanner.peek().kind in (Kind.PLUS, Kind.MINUS):
            operator = scanner.scan().text
            right = self._term(scanner, builder)
            left = builder.new_binary_operator(operator, left, right)
        return left

    def _term(self, scanner: Scanner, builder: ProgramNodeBuilder) -> ProgramNode:
        token = scanner.scan()
        match token.kind:
            case Kind.INT:
                return builder.new_constant(int(token.text))
            case Kind.IDENT:
                return builder.new_variable(token.text)
            case _:
                raise ValueError(f"Expected a number or variable but found {token}")

    @staticmethod
    def _expect(scanner: Scanner, kind: Kind) -> Token:
        token = scanner.scan()
        if token.kind is not kind:
            raise ValueError(f"Expected {kind.name} but found {token}")
        return token
