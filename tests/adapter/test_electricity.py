"""A Turkish appliance on an American socket.

Adapting is not renaming. The Turkish side has two operations where the American side has
one toggle, and whether the translation keeps its meaning depends on something neither
protocol says. These tests measure it.
"""

import inspect
from collections.abc import Callable
from typing import get_protocol_members

import pytest
from printed import by, held_by, tidy_code_of

from dev.kaldiroglu.adapter.electricity import (
    class_adapter,
    domain,
    pluggable_abstract,
    pluggable_delegate,
    pluggable_functions,
    power_adapter1,
    power_adapter2,
    problem1,
    problem2,
    two_way,
)
from dev.kaldiroglu.adapter.electricity.domain import (
    Appliance,
    TurkishHomeAppliance,
    TurkishPowerProvider,
    TurkishPowerSource,
    USPowerProvider,
    USPowerSource,
)


class CountingUSSource:
    """An American source that records the switch, so a test can see what happened."""

    def __init__(self) -> None:
        self.live = False
        self.pushes = 0

    def provide_power_at_110v(self) -> None:
        pass

    def push_switch(self) -> None:
        self.pushes += 1
        self.live = not self.live


# The two designs without the pattern


def test_attempt_one_loses_the_protocol() -> None:
    """attempt 1: the second setter is not on `Appliance`, so the client must name the class"""
    assert "set_us_power_source" not in get_protocol_members(Appliance)
    assert callable(getattr(problem1.TurkishHomeAppliance, "set_us_power_source", None))


def test_attempt_two_is_a_name_that_says_two_things() -> None:
    """attempt 2 moves the branch into a class whose name states two things"""
    name = problem2.TurkishHomeApplianceCompatibleWithUSPowerSource.__name__

    assert "TurkishHomeAppliance" in name and "USPowerSource" in name
    assert len(name) > 40


def test_attempt_two_is_one_class_per_pair() -> None:
    """attempt 2 pairs one appliance class with one foreign socket: it inherits exactly one
    appliance class, and of the attributes it adds, exactly one holds a power source, the
    American one
    """
    attempt2 = problem2.TurkishHomeApplianceCompatibleWithUSPowerSource
    assert attempt2.__bases__ == (TurkishHomeAppliance,)

    appliance = attempt2("Mixer")
    parent = TurkishHomeAppliance("Mixer")
    turkish, american = TurkishPowerProvider(), USPowerProvider()
    for each in (appliance, parent):
        each.set_power_source(turkish)
    appliance.set_us_power_source(american)

    added = {name: value for name, value in vars(appliance).items() if name not in vars(parent)}
    sources = [value for value in added.values()
               if isinstance(value, (TurkishPowerSource, USPowerSource))]
    assert sources == [american]


# The object adapter


def test_object_adapter_works() -> None:
    """the object adapter lets an unchanged Turkish appliance, held as an `Appliance`, run on
    an American source
    """
    source = CountingUSSource()
    adapter = power_adapter1.USTurkishPowerAdapter(source)
    shaver: Appliance = TurkishHomeAppliance("Shaver")
    shaver.set_power_source(adapter)

    shaver.start()
    assert source.live
    shaver.stop()
    assert not source.live
    assert source.pushes == 2


@pytest.mark.parametrize("adapter_class", [power_adapter1.USTurkishPowerAdapter,
                                           power_adapter2.USTurkishPowerAdapter])
def test_the_adapter_keeps_the_meaning(adapter_class: Callable[[USPowerSource],
                                                                TurkishPowerSource]) -> None:
    """both object adapters remember the state: "on" twice is still on, "off" twice still off"""
    source = CountingUSSource()
    adapter = adapter_class(source)

    adapter.turn_on()
    adapter.turn_on()
    assert source.live
    assert source.pushes == 1, "the second turn_on did nothing"

    adapter.turn_off()
    adapter.turn_off()
    assert not source.live
    assert source.pushes == 2


def test_the_richer_adapter_does_extra_work() -> None:
    """the second adapter has work of its own beyond renaming: a check and a regulator"""
    members = vars(power_adapter2.USTurkishPowerAdapter)

    assert inspect.isfunction(members["_check"])
    assert inspect.isfunction(members["_regulate_voltage"])
    assert "_check" not in vars(power_adapter1.USTurkishPowerAdapter)


def test_the_richer_adapter_does_it_once() -> None:
    """the check and the regulation run once, when the adapter is made, not on every call"""
    lines = by(lambda: power_adapter2.USTurkishPowerAdapter(CountingUSSource()))
    assert lines == [
        "",
        "USTurkishPowerAdapter: converting USPowerSource to TurkishPowerSource",
        "USTurkishPowerAdapter: making safety checks.",
        "USTurkishPowerAdapter: regulating voltage.",
        "USTurkishPowerAdapter: converting from 110V to 220V",
    ]
    adapter = power_adapter2.USTurkishPowerAdapter(CountingUSSource())
    assert by(adapter.turn_on) == []


# The class adapter


def test_the_class_adapter_inherits_the_adaptee() -> None:
    """the class adapter inherits from the adaptee and the target, and holds no adaptee: it
    adds no attribute of its own
    """
    adapter = class_adapter.USTurkishPowerAdapter

    assert adapter.__bases__ == (class_adapter.USPowerSource, class_adapter.TurkishPowerSource)
    assert issubclass(adapter, class_adapter.TurkishPowerSource)
    assert "__init__" not in vars(adapter)
    assert vars(adapter()).keys() == vars(class_adapter.USPowerSource()).keys()
    assert not any(isinstance(held, class_adapter.USPowerSource)
                   for held in held_by(adapter()))


def test_the_class_adapter_is_also_the_adaptee() -> None:
    """the class adapter can be used as the adaptee; the object adapter cannot"""
    assert isinstance(class_adapter.USTurkishPowerAdapter(), class_adapter.USPowerSource)

    object_adapter = power_adapter1.USTurkishPowerAdapter(USPowerProvider())
    assert not isinstance(object_adapter, USPowerSource), "the object adapter is not a US source"


def test_the_class_adapter_maps_two_operations_onto_one_toggle() -> None:
    """the class adapter uses the inherited `is_live`, so "on" twice is still on"""
    adapter = class_adapter.USTurkishPowerAdapter()

    assert by(adapter.turn_on) == ["    US source: switch pushed -> LIVE (110V/60Hz)"]
    assert by(adapter.turn_on) == []
    assert adapter.is_live
    assert by(adapter.turn_off) == ["    US source: switch pushed -> OFF"]
    assert not adapter.is_live


# The two-way adapter


def test_the_two_way_adapter_is_both() -> None:
    """the two-way adapter is a Turkish source and an American source at once"""
    for source in (USPowerProvider(), TurkishPowerProvider()):
        adapter = two_way.TwoWayUSTurkishPowerAdapter(source)
        assert isinstance(adapter, TurkishPowerSource)
        assert isinstance(adapter, USPowerSource)


def test_the_two_way_adapter_keeps_the_meaning_both_ways() -> None:
    """over an American source "on" twice is one push; over a Turkish source each push of the
    switch is turn_on, then turn_off
    """
    us = CountingUSSource()
    in_the_us = two_way.TwoWayUSTurkishPowerAdapter(us)
    in_the_us.turn_on()
    in_the_us.turn_on()
    assert us.pushes == 1

    in_turkey = two_way.TwoWayUSTurkishPowerAdapter(TurkishPowerProvider())
    assert by(in_turkey.push_switch) == ["TurkishPowerProvider started to provide electricity."]
    assert by(in_turkey.push_switch) == ["TurkishPowerProvider stopped to provide electricity."]


# The pluggable adapters


def test_the_parameterized_adapter_is_one_class_for_all() -> None:
    """two functions stand for the whole narrow interface, and the third attribute is the
    on/off state; no method of the adapter names a socket
    """
    us = pluggable_functions.USPowerSource()
    adapter = pluggable_functions.PluggablePowerAdapter(us.push_switch, us.push_switch)

    assert len(vars(adapter)) == 3
    methods = [name for name, member in vars(pluggable_functions.PluggablePowerAdapter).items()
               if inspect.isfunction(member)]
    assert methods
    for name in methods:
        assert "us" not in name.lower(), f"no source is named in the adapter: {name}"


def test_the_parameterized_adapter_code_names_no_socket() -> None:
    """the adapter's code names no socket class and no socket method"""
    code = tidy_code_of(pluggable_functions.PluggablePowerAdapter)

    for socket_name in ("PowerSource", "push_switch", "flip_toggle", "hakuna_matata"):
        assert socket_name not in code


def test_the_parameterized_adapter_tracks_the_toggle() -> None:
    """the pluggable adapter keeps two operations correct on one toggle"""
    pushes = 0

    def push() -> None:
        nonlocal pushes
        pushes += 1

    adapter = pluggable_functions.PluggablePowerAdapter(push, push)

    adapter.turn_on()
    adapter.turn_on()
    assert pushes == 1, "a second turn_on must not switch the power off"

    adapter.turn_off()
    adapter.turn_off()
    assert pushes == 2, "a second turn_off must not switch the power on"

    adapter.turn_off()
    assert pushes == 2


def test_the_abstract_operations_are_abstract() -> None:
    """technique (a): the base class cannot be made, and each socket is one subclass"""
    with pytest.raises(TypeError):
        pluggable_abstract.PowerAdapter()  # type: ignore[abstract]

    subclasses = pluggable_abstract.PowerAdapter.__subclasses__()
    assert subclasses == [pluggable_abstract.USTurkishPowerAdapter,
                          pluggable_abstract.UKTurkishPowerAdapter]


def test_the_delegate_is_the_narrow_interface() -> None:
    """technique (b): one adapter class, and each socket is one delivery"""
    for delivery in (pluggable_delegate.USPowerDelivery(pluggable_delegate.USPowerSource()),
                     pluggable_delegate.UKPowerDelivery(pluggable_delegate.UKPowerSource())):
        assert isinstance(delivery, pluggable_delegate.PowerDelivery)
        adapter = pluggable_delegate.DelegatingPowerAdapter(delivery)
        assert isinstance(adapter, pluggable_functions.TurkishPowerSource)
        assert held_by(adapter) == [delivery]


# What each run prints


def test_domain_runs() -> None:
    """each side alone, on its own socket"""
    assert by(domain.turkish_side) == [
        "TurkishPowerProvider is up and running.",
        "TurkishHomeAppliance Mixer is starting!",
        "TurkishPowerProvider started to provide electricity.",
        "TurkishHomeAppliance Mixer stopping!",
        "TurkishPowerProvider stopped to provide electricity.",
        "",
        "TurkishHomeAppliance Broom is starting!",
        "TurkishPowerProvider started to provide electricity.",
        "TurkishHomeAppliance Broom stopping!",
        "TurkishPowerProvider stopped to provide electricity.",
    ]
    assert by(domain.us_side) == [
        "USPowerProvider is up and running.",
        "USHomeAppliance Mixer is turning on!",
        "USPowerProvider started to provide electricity.",
        "USHomeAppliance Mixer turning off!",
        "USPowerProvider stopped to provide electricity.",
    ]


@pytest.mark.parametrize(("run", "name"), [(problem1.both_sockets, "Shaver"),
                                           (problem2.both_sockets, "Mixer")])
def test_problem_runs(run: Callable[[], None], name: str) -> None:
    """both designs without the pattern run on a Turkish socket, then on an American one"""
    assert by(run) == [
        "TurkishPowerProvider is up and running.",
        f"TurkishHomeAppliance {name} is starting!",
        "TurkishPowerProvider started to provide electricity.",
        f"TurkishHomeAppliance {name} stopping!",
        "TurkishPowerProvider stopped to provide electricity.",
        "",
        "USPowerProvider is up and running.",
        f"TurkishHomeAppliance {name} is starting!",
        "USPowerProvider started to provide electricity.",
        f"TurkishHomeAppliance {name} stopping!",
        "USPowerProvider stopped to provide electricity.",
    ]


def test_power_adapter1_run() -> None:
    """a Turkish shaver on an American socket"""
    assert by(power_adapter1.shaver_on_a_us_socket) == [
        "USPowerProvider is up and running.",
        "",
        "USTurkishPowerAdapter: Converting from USPowerSource to TurkishPowerSource",
        "",
        "TurkishHomeAppliance Shaver is starting!",
        "USPowerProvider started to provide electricity.",
        "TurkishHomeAppliance Shaver stopping!",
        "USPowerProvider stopped to provide electricity.",
        "",
    ]


def test_power_adapter2_run() -> None:
    """a mixer and a broom on one American socket, through one adapter that checks once"""
    assert by(power_adapter2.two_appliances_on_a_us_socket) == [
        "USPowerProvider is up and running.",
        "",
        "USTurkishPowerAdapter: converting USPowerSource to TurkishPowerSource",
        "USTurkishPowerAdapter: making safety checks.",
        "USTurkishPowerAdapter: regulating voltage.",
        "USTurkishPowerAdapter: converting from 110V to 220V",
        "",
        "TurkishHomeAppliance Mixer is starting!",
        "USPowerProvider started to provide electricity.",
        "TurkishHomeAppliance Mixer stopping!",
        "USPowerProvider stopped to provide electricity.",
        "",
        "TurkishHomeAppliance Broom is starting!",
        "USPowerProvider started to provide electricity.",
        "TurkishHomeAppliance Broom stopping!",
        "USPowerProvider stopped to provide electricity.",
    ]


def test_two_way_run() -> None:
    """a Turkish mixer in the United States, then an American broom in Turkey"""
    assert by(two_way.both_ways) == [
        "USPowerProvider is up and running.",
        "",
        "TurkishHomeAppliance Mixer is starting!",
        "USPowerProvider started to provide electricity.",
        "TurkishHomeAppliance Mixer stopping!",
        "USPowerProvider stopped to provide electricity.",
        "",
        "TurkishPowerProvider is up and running.",
        "",
        "USHomeAppliance Broom is turning on!",
        "TurkishPowerProvider started to provide electricity.",
        "USHomeAppliance Broom turning off!",
        "TurkishPowerProvider stopped to provide electricity.",
    ]


def test_class_adapter_run() -> None:
    """the class adapter as a Turkish source, then as an American one"""
    assert by(class_adapter.both_roles) == [
        "Mixer starting",
        "    US source: switch pushed -> LIVE (110V/60Hz)",
        "Mixer stopping",
        "    US source: switch pushed -> OFF",
        "",
        "Used as a raw US source; is_live=False",
        "    US source: switch pushed -> LIVE (110V/60Hz)",
        "after push_switch(); is_live=True",
    ]


@pytest.mark.parametrize("run", [pluggable_abstract.iron_on_two_sockets,
                                 pluggable_delegate.iron_on_two_sockets])
def test_iron_runs(run: Callable[[], None]) -> None:
    """techniques (a) and (b): an iron on an American socket, then on a British one; only
    the subclasses of technique (a) print when they are made
    """
    def heading(adapter: str, source: str) -> list[str]:
        if run is pluggable_delegate.iron_on_two_sockets:
            return []
        return ["", f"{adapter}: Converting from {source} to TurkishPowerSource"]

    def on_and_off(line: str) -> list[str]:
        return ["", "*** Starting ***", "TurkishHomeAppliance Iron is starting!", line,
                "", "*** Stopping ***", "TurkishHomeAppliance Iron stopping!", line]

    assert by(run) == (heading("USTurkishPowerAdapter", "USPowerSource")
                       + on_and_off("US source: switch pushed (110V / 60Hz)")
                       + heading("UKTurkishPowerAdapter", "UKPowerSource")
                       + on_and_off("UK source: toggle flipped (230V / 50Hz)"))


def test_parameterized_run() -> None:
    """technique (c): a shaver on an American socket, then on a Kenyan one"""
    kenya = "Kenyan source: switch is pushed in a hakuna matata way :)"
    assert by(pluggable_functions.shaver_on_two_sockets) == [
        "",
        "*** Starting ***",
        "TurkishHomeAppliance Shaver is starting!",
        "US source: switch pushed (110V / 60Hz)",
        "",
        "*** Stopping ***",
        "TurkishHomeAppliance Shaver stopping!",
        "US source: switch pushed (110V / 60Hz)",
        "",
        "*** Starting ***",
        "TurkishHomeAppliance Shaver is starting!",
        kenya,
        "",
        "*** Stopping ***",
        "TurkishHomeAppliance Shaver stopping!",
        kenya,
    ]


def test_three_sockets_run() -> None:
    """one adapter class, three sockets, each turned on and off"""
    us = "US source: switch pushed (110V / 60Hz)"
    uk = "UK source: toggle flipped (230V / 50Hz)"
    kenya = "Kenyan source: switch is pushed in a hakuna matata way :)"
    assert by(pluggable_functions.three_sockets) == [us, us, "", uk, uk, "", kenya, kenya, ""]
