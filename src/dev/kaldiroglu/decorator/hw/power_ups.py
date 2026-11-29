"""Homework 3: power-ups granted in the middle of a fight, which expire.

| GoF role          | Class                                  |
|-------------------|----------------------------------------|
| Component         | `Combatant`, a protocol                |
| ConcreteComponent | `Fighter`                              |
| Decorator         | `PowerUp`                              |
| ConcreteDecorator | `DoubleDamage`, `Poison`, `Berserk`    |

Stacking is ordinary Decorator. Taking one effect off is the half with no clean answer. A
link cannot be taken out of a chain: every decorator holds the one under it, and nothing
holds the one above. `EffectStack` keeps the recipe for each effect, not the decorator
object, and builds the chain again whenever the list changes. GoF consequence 1 (more
flexibility than static inheritance), p. 178, says responsibilities "can be added and
removed at run-time simply by attaching and detaching them": attaching is simple, and
detaching costs this class.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol, Self, runtime_checkable


@runtime_checkable
class Combatant(Protocol):
    """The Component: anything that can be asked how hard it hits."""

    @property
    def damage(self) -> int: ...


@dataclass(frozen=True)
class Fighter:
    """The ConcreteComponent: the character, with no effects on it."""

    base_damage: int

    @property
    def damage(self) -> int:
        return self.base_damage


class PowerUp:
    """The Decorator: one effect, wrapped around the combatant it was granted to. The
    component is a read-only property: no decorator offers a way to replace what it wraps.
    """

    def __init__(self, component: Combatant) -> None:
        self._component = component

    @property
    def component(self) -> Combatant:
        return self._component


class DoubleDamage(PowerUp):
    """Multiplies by two. Two of them give four times the base."""

    @property
    def damage(self) -> int:
        return self.component.damage * 2


class Poison(PowerUp):
    """Takes a flat amount off, never below zero."""

    def __init__(self, component: Combatant, severity: int) -> None:
        super().__init__(component)
        self._severity = severity

    @property
    def damage(self) -> int:
        return max(0, self.component.damage - self._severity)


class Berserk(PowerUp):
    """Ignores what is under it and returns a fixed number.

    It never forwards. It has the shape of a decorator, and it throws away every effect
    under it: a player who drinks a potion and then goes berserk has wasted the potion. The
    pattern fixes the shape of the code, not what the code does with it.
    """

    def __init__(self, component: Combatant, fixed_damage: int) -> None:
        super().__init__(component)
        self._fixed_damage = fixed_damage

    @property
    def damage(self) -> int:
        return self._fixed_damage


@dataclass(frozen=True)
class Effect:
    """One granted effect: its name, the tick at which it lapses, and how to wrap a
    combatant in it.

    What is stored is not the decorator object but the recipe for making one. That is how
    `EffectStack` works: a link cannot be pulled out of a chain already built, so the stack
    keeps the parts and builds again.
    """

    name: str
    expires_at_tick: int
    apply: Callable[[Combatant], Combatant]

    @classmethod
    def double_damage(cls, name: str, expires_at_tick: int) -> Self:
        return cls(name, expires_at_tick, DoubleDamage)

    @classmethod
    def poison(cls, name: str, expires_at_tick: int, severity: int) -> Self:
        return cls(name, expires_at_tick, lambda combatant: Poison(combatant, severity))

    @classmethod
    def berserk(cls, name: str, expires_at_tick: int, fixed_damage: int) -> Self:
        return cls(name, expires_at_tick, lambda combatant: Berserk(combatant, fixed_damage))


class EffectStack:
    """The answer to "how do you take one effect back off a chain?": you do not.

    Taking the middle out of `Poison(DoubleDamage(fighter))` would mean reaching into an
    object and replacing what it wraps, which no decorator offers. So this class keeps the
    list of active effects and builds the chain again whenever it is asked. Granting,
    revoking and expiry are list operations; the chain is made fresh and thrown away. The
    stack is a `Combatant` itself, so a caller cannot tell.
    """

    def __init__(self, base: Combatant) -> None:
        self._base = base
        self._active: list[Effect] = []
        self._tick = 0

    def grant(self, effect: Effect) -> Self:
        self._active.append(effect)
        return self

    def revoke(self, name: str) -> bool:
        """Removes the effects with this name, and says whether any was removed."""
        kept = [effect for effect in self._active if effect.name != name]
        removed = len(kept) != len(self._active)
        self._active = kept
        return removed

    def advance(self, ticks: int) -> Self:
        """Moves the fight forward, and drops what has lapsed."""
        self._tick += ticks
        self._active = [effect for effect in self._active if effect.expires_at_tick > self._tick]
        return self

    @property
    def active_effects(self) -> tuple[str, ...]:
        return tuple(effect.name for effect in self._active)

    def chain(self) -> Combatant:
        """Builds the chain from the parts, the first granted innermost. It makes new
        objects on every call: the price of being able to revoke."""
        combatant = self._base
        for effect in self._active:
            combatant = effect.apply(combatant)
        return combatant

    @property
    def damage(self) -> int:
        return self.chain().damage


def _names(stack: EffectStack) -> str:
    return f"[{', '.join(stack.active_effects)}]"


def grant_and_revoke() -> None:
    """Effects stacked by hand, then from a list that can change."""
    fighter = Fighter(10)

    # Built by hand, as every decorator example is built.
    buffed = DoubleDamage(Poison(DoubleDamage(fighter), 3))
    print(f"fighter                                    {fighter.damage}")
    print(f"double, poisoned, doubled again            {buffed.damage}")
    print("  ... and there is no way to cure the poison in that chain.")
    print()

    # Built from a list, which can change.
    stack = (EffectStack(fighter)
             .grant(Effect.double_damage("battle cry", 5))
             .grant(Effect.poison("venom", 3, 3))
             .grant(Effect.double_damage("rage", 8)))
    print(f"same three effects, via EffectStack         {stack.damage}")
    print(f"active                                     {_names(stack)}")

    stack.revoke("venom")
    print(f"after an antidote                          {stack.damage}")
    print(f"active                                     {_names(stack)}")

    stack.advance(6)
    print(f"six ticks later, battle cry has lapsed     {stack.damage}")
    print(f"active                                     {_names(stack)}")

    print()
    print(f"Every call to chain() builds new objects: {stack.chain() is not stack.chain()}")
    print("Attaching is simple. Detaching costs you EffectStack.")
