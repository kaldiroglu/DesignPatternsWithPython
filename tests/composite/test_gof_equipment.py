"""GoF's equipment (Sample Code, pp. 170–172): the book's PC, a cabinet holding a chassis,
which holds a bus with one card and a floppy disk.
"""

from dataclasses import dataclass

import pytest
from printed import by, tidy_code_of

from dev.kaldiroglu.composite.gof import pc as computer
from dev.kaldiroglu.composite.gof.equipment import Card, Currency, Equipment, FloppyDisk
from dev.kaldiroglu.composite.gof.pc import Bus, Cabinet, Chassis


@dataclass(frozen=True)
class Pc:
    cabinet: Cabinet
    chassis: Chassis
    bus: Bus
    card: Card
    floppy: FloppyDisk


@pytest.fixture
def pc() -> Pc:
    cabinet = Cabinet("PC Cabinet")  # own net  $90.00,  0 W
    chassis = Chassis("PC Chassis")  # own net $210.00, 25 W
    bus = Bus("MCA Bus")  # own net  $75.00, 10 W
    card = Card("16Mbs Token Ring")  # net $120.00,  8 W
    floppy = FloppyDisk("3.5in Floppy")  # net  $35.00, 15 W
    cabinet.add(chassis)
    bus.add(card)
    chassis.add(bus)
    chassis.add(floppy)
    return Pc(cabinet, chassis, bus, card, floppy)


def count_nodes(piece: Equipment) -> int:
    return 1 + sum(count_nodes(part) for part in piece)


def test_a_leaf_answers_from_its_own_figures(pc: Pc) -> None:
    assert pc.card.net_price == Currency(120)
    assert pc.card.power == 8


def test_net_price_rolls_up_through_the_tree(pc: Pc) -> None:
    assert pc.bus.net_price == Currency(195)  # 75 + card 120
    assert pc.chassis.net_price == Currency(440)  # 210 + bus 195 + floppy 35
    assert pc.cabinet.net_price == Currency(530)  # 90 + chassis 440


def test_power_rolls_up_the_same_way(pc: Pc) -> None:
    assert pc.bus.power == 18  # 10 + 8
    assert pc.chassis.power == 58  # 25 + 18 + 15
    assert pc.cabinet.power == 58  # 0 + 58: the cabinet uses nothing itself


def test_discount_price_applies_each_node_s_own_rate(pc: Pc) -> None:
    # card 120 x 0.95 = 114.00; bus own 75 x 0.90 = 67.50
    assert pc.bus.discount_price == Currency("181.50")
    # chassis own 210 x 0.85 = 178.50; + bus 181.50; + floppy 35 x 0.90 = 31.50
    assert pc.chassis.discount_price == Currency("391.50")
    # cabinet own 90 x 0.80 = 72.00; + chassis 391.50
    assert pc.cabinet.discount_price == Currency("463.50")


def test_adding_equipment_changes_every_ancestor(pc: Pc) -> None:
    before = pc.cabinet.net_price
    pc.bus.add(Card("Ethernet", 6, Currency(60)))

    assert pc.cabinet.net_price == before + Currency(60)
    assert pc.cabinet.power == 64  # 58 + 6


def test_removing_equipment_does_the_same_in_reverse(pc: Pc) -> None:
    pc.chassis.remove(pc.floppy)

    assert pc.chassis.net_price == Currency(405)  # 440 - 35
    assert pc.cabinet.net_price == Currency(495)  # 530 - 35


def test_a_simple_piece_refuses_the_child_operations(pc: Pc) -> None:
    with pytest.raises(TypeError):
        pc.card.add(pc.floppy)
    with pytest.raises(TypeError):
        pc.floppy.remove(pc.card)
    assert pc.chassis.is_composite
    assert pc.cabinet.is_composite


def test_any_equipment_can_be_walked(pc: Pc) -> None:
    """one walk covers leaves and assemblies, with no type test"""
    assert count_nodes(pc.cabinet) == 5  # cabinet, chassis, bus, card, floppy
    assert count_nodes(pc.card) == 1  # a leaf is a tree of one
    assert "isinstance(" not in tidy_code_of(computer._tree_lines)


def test_the_run_prints_the_pc() -> None:
    assert by(computer.assemble_a_pc) == [
        "--- The assembled equipment ---",
        "PC Cabinet (net $530.00, 58 W)",
        "    PC Chassis (net $440.00, 58 W)",
        "        MCA Bus (net $195.00, 18 W)",
        "            16Mbs Token Ring (net $120.00, 8 W)",
        "        3.5in Floppy (net $35.00, 15 W)",
        "",
        "--- One call, answered by the whole subtree ---",
        "The net price of the chassis is $440.00",
        "The net price of the cabinet is $530.00",
        "The cabinet draws 58 W",
        "The cabinet's discount price is $463.50",
        "",
        "--- The same calls work on a single leaf ---",
        "Ethernet: net $120.00, discount $114.00, 8 W",
    ]
