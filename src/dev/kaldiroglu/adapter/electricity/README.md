*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Adapter — a Turkish appliance on an American socket

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Two sides that were written without each other in mind:

| | Turkish | American |
|---|---|---|
| Power | `provide_power_at_220v()` | `provide_power_at_110v()` |
| Switching | `turn_on()` and `turn_off()` | one `push_switch()` that toggles |

The voltage is the clear difference. The switching is the harder one: two operations on
one side, one toggle on the other. Most of what this example teaches is in that difference.

## The modules

| Module | What it shows |
|---|---|
| `domain` | The two sides, which do not change and do not know each other |
| `problem1` | Teach the appliance both sockets, and lose the `Appliance` protocol |
| `problem2` | Move the branch into a subclass whose name says two things |
| `power_adapter1` | The object adapter, which remembers whether the power is on |
| `power_adapter2` | The object adapter again, with a safety check and a voltage regulator of its own |
| `class_adapter` | The class adapter: it inherits from the adaptee and from the target |
| `two_way` | GoF consequence 3 (using two-way adapters to provide transparency): one object that is both sockets |
| `pluggable_common` | What the three pluggable adapters share: a smaller target, the appliance, three sockets |
| `pluggable_abstract` | Pluggable adapter, GoF implementation issue 2 (pluggable adapters), technique (a) (using abstract operations) |
| `pluggable_delegate` | Pluggable adapter, technique (b) (using delegate objects) |
| `pluggable_functions` | Pluggable adapter, technique (c) (parameterized adapters): the narrow interface as two functions |

## The two designs without the pattern

![The two designs without the pattern](uml/Adapter%20-%20Electricity%20(Problem)%20-%20Class%20Diagram.png)

`problem1` gives `TurkishHomeAppliance` a second power source, a flag that says which one is
plugged in, and a branch in every method that uses power. It works on both sockets. What it
costs is in the first line of its run:

```python
# The client cannot hold an Appliance any more: it needs this class.
shaver = TurkishHomeAppliance("Shaver")
```

`set_us_power_source` is not on the `Appliance` protocol, so a client must name the
concrete class to call it. The protocol was there so that clients need not know the class,
and this design gives that up.

`problem2` moves the same branch into a subclass,
`TurkishHomeApplianceCompatibleWithUSPowerSource`. The name says two things: a Turkish
appliance and an American socket. A British socket needs another class of this kind, and a
second appliance class needs one for each socket again.

## The object adapter

![The object adapter](uml/Adapter%20-%20Electricity%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `TurkishPowerSource` | Target | A protocol: `provide_power_at_220v`, `turn_on`, `turn_off` |
| `TurkishHomeAppliance` | Client | Holds a `TurkishPowerSource`, and does not change |
| `USPowerSource` | Adaptee | A protocol: `provide_power_at_110v`, `push_switch` |
| `USTurkishPowerAdapter` | Adapter | Has the members of `TurkishPowerSource`, and holds a `USPowerSource` |

Both object adapters remember whether the power is on, and they must. `push_switch`
toggles, so `turn_on` may push it only when the power is off. Without the `_on` field, two
calls to `turn_on` in a row would leave the appliance off.

Adapting an interface is not only renaming methods. The adapter keeps the meaning of each
operation when the other side works differently.

`power_adapter2` also does work of its own: a safety check and a voltage regulator, once,
when the adapter is made. GoF consequence 1 (how much adapting does Adapter do?) says that
adapters "vary in the amount of work they do".

## The class adapter

![The class adapter](uml/Adapter%20-%20Electricity%20(Class%20Adapter)%20-%20Class%20Diagram.png)

`class_adapter.USTurkishPowerAdapter` has two base classes: `USPowerSource`, the adaptee,
and `TurkishPowerSource`, the target. The target is a protocol, so inheriting from it is
not required; the class does it so that its two roles can be read on its first line.
`USPowerSource` comes first, so its methods come first in the method resolution order.

The adapter has no adaptee attribute. Its `turn_on` and `turn_off` call the `is_live` and
`push_switch` it inherits. It is also a `USPowerSource`, so code that expects the adaptee
can use it; the object adapter cannot be used that way.

GoF list what a class adapter gives and what it costs:

- it "adapts Adaptee to Target by committing to a concrete Adaptee class", so it "won't work
  when we want to adapt a class and all its subclasses";
- it "lets Adapter override some of Adaptee's behavior, since Adapter is a subclass of
  Adaptee";
- it "introduces only one object".

Python allows more than one base class, so the class adapter does not use up a class's only
base. The first cost stays: the adaptee class is fixed when the adapter class is written.

## The two-way adapter

![The two-way adapter](uml/Adapter%20-%20Electricity%20(Two-Way)%20-%20Class%20Diagram.png)

GoF consequence 3 (using two-way adapters to provide transparency): "An adapted object no
longer conforms to the Adaptee interface". `TwoWayUSTurkishPowerAdapter` has every member of
both protocols, so `isinstance` accepts it as a `TurkishPowerSource` and as a
`USPowerSource`. It holds one source of either kind. In the run, a Turkish mixer uses it in
the United States, and an American broom uses it in Turkey.

## The pluggable adapters

GoF implementation issue 2 (pluggable adapters) starts with a "narrow" interface: "the
smallest subset of operations that lets us do the adaptation". Here it is two operations:
deliver the power, and cut it. Then there are three ways to write the adapter.

![Technique (a)](uml/Adapter%20-%20Electricity%20(Pluggable%20Abstract%20Operations)%20-%20Class%20Diagram.png)

Technique (a), `pluggable_abstract`: `PowerAdapter` is an abstract base class whose
`turn_on` and `turn_off` call the abstract `_deliver` and `_cut`. Each socket gets one
subclass.

![Technique (b)](uml/Adapter%20-%20Electricity%20(Pluggable%20Delegate%20Objects)%20-%20Class%20Diagram.png)

Technique (b), `pluggable_delegate`: the narrow interface is a protocol of its own,
`PowerDelivery`. One adapter class, `DelegatingPowerAdapter`, passes each request to the
delivery it holds. A new socket needs a new delivery, not a new adapter class.

![Technique (c)](uml/Adapter%20-%20Electricity%20(Pluggable%20Functions)%20-%20Class%20Diagram.png)

Technique (c), `pluggable_functions`: `PluggablePowerAdapter` takes two functions. A bound
method such as `us.push_switch` is the whole adaptation, so the American, British and
Kenyan sockets need no class each. Each socket has one toggle, so both functions may be the
same method, and the `_on` field keeps the meaning: a second `turn_on` does not turn the
power off. What it costs: nothing names the adaptee any more, so no type check can show that
the right function went with the right socket.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `electricity-domain-tr` | `domain.turkish_side` | Two Turkish appliances on a Turkish socket |
| `electricity-domain-us` | `domain.us_side` | One American appliance on an American socket |
| `electricity-problem1` | `problem1.both_sockets` | The edited appliance on a Turkish socket, then on an American one |
| `electricity-problem2` | `problem2.both_sockets` | The subclass on a Turkish socket, then on an American one |
| `electricity-power-adapter1` | `power_adapter1.shaver_on_a_us_socket` | A Turkish shaver on an American socket |
| `electricity-power-adapter2` | `power_adapter2.two_appliances_on_a_us_socket` | The check and the regulation once, then a mixer and a broom |
| `electricity-two-way-adapter` | `two_way.both_ways` | A Turkish mixer in the United States, then an American broom in Turkey |
| `electricity-class-adapter` | `class_adapter.both_roles` | The class adapter as a Turkish source, then as an American one |
| `pluggable-abstract-operations` | `pluggable_abstract.iron_on_two_sockets` | An iron on an American socket, then on a British one |
| `pluggable-delegate-object` | `pluggable_delegate.iron_on_two_sockets` | The same, with one adapter class and two deliveries |
| `pluggable-parameterized` | `pluggable_functions.shaver_on_two_sockets` | A shaver on an American socket, then on a Kenyan one |
| `pluggable-parameterized-demo` | `pluggable_functions.three_sockets` | One adapter class, three sockets |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/adapter/test_electricity.py
uv run python -m dev.kaldiroglu.adapter electricity-problem1
uv run python -m dev.kaldiroglu.adapter electricity-power-adapter1
uv run python -m dev.kaldiroglu.adapter electricity-class-adapter
uv run python -m dev.kaldiroglu.adapter electricity-two-way-adapter
uv run python -m dev.kaldiroglu.adapter pluggable-parameterized-demo
```
