"""The bill of materials as a Composite: the roll-ups at every level, the structure rules,
the kept totals and their clearing, a new kind of leaf, and what the runs print.
"""

import pytest
from printed import by, tidy_code_of

from dev.kaldiroglu.composite.bom import domain, product_catalog
from dev.kaldiroglu.composite.bom.domain import Money
from dev.kaldiroglu.composite.bom.product_catalog import (
    Bicycle,
    city_bicycle,
    lines_walked,
    shipping_estimate,
)
from dev.kaldiroglu.composite.bom.assembly import Assembly
from dev.kaldiroglu.composite.bom.solution import (
    BomComponent,
    BomLine,
    Part,
    Service,
)


@pytest.fixture
def catalog() -> Bicycle:
    return city_bicycle()


@pytest.fixture
def coating() -> Service:
    return Service.from_spec(domain.POWDER_COATING)  # $14.00, 0 g, 0 parts


def count_nodes(component: BomComponent) -> int:
    """Counts the distinct nodes, not the quantities: the shared wheel counts once."""
    return 1 + sum(count_nodes(line.component) for line in component.lines)


# The roll-ups


def test_a_part_answers_for_itself(catalog: Bicycle) -> None:
    """a purchased part answers from its own two figures"""
    assert catalog.spoke.total_cost == Money("0.40")
    assert catalog.spoke.total_weight_grams == 5
    assert catalog.spoke.part_count == 1
    assert not catalog.spoke.is_assembly


def test_the_hub_rolls_up(catalog: Bicycle) -> None:
    """the innermost assembly adds its own cost to its lines"""
    assert catalog.hub.total_cost == Money("13.70")  # labor 3.00 + axle 6.50 + 2 x 2.10
    assert catalog.hub.total_weight_grams == 170  # own 20 + axle 120 + 2 x 15
    assert catalog.hub.part_count == 3  # the axle and 2 bearings
    assert catalog.hub.is_assembly


def test_the_wheel_rolls_up_through_the_hub(catalog: Bicycle) -> None:
    """an assembly that holds an assembly rolls up through it"""
    # labor 12.00 + rim 24.00 + 32 x 0.40 + hub 13.70 + tire 18.00 + tube 4.50
    assert catalog.wheel.total_cost == Money("85.00")
    assert catalog.wheel.total_weight_grams == 1535  # 850 + 160 + 170 + 260 + 95
    assert catalog.wheel.part_count == 38  # rim + 32 spokes + 3 in the hub + tire + tube


def test_the_bicycle_rolls_up_everything(catalog: Bicycle) -> None:
    """the finished product rolls up all four levels"""
    # 40.00 final assembly + frame 168.00 + 2 wheels at 85.00 + saddle 18.00
    assert catalog.bicycle.total_cost == Money("396.00")
    assert catalog.bicycle.total_weight_grams == 5950  # 2570 + 2 x 1535 + 310
    assert catalog.bicycle.part_count == 80  # 3 + 2 x 38 + 1


def test_an_assembly_counts_its_own_share(catalog: Bicycle) -> None:
    """the frame's own weight and cost are counted, not only its parts'"""
    assert catalog.frame.total_cost == Money("168.00")  # 25 welding + 95 + 42 + 6
    assert catalog.frame.total_weight_grams == 2570  # 30 own + 1800 + 700 + 40
    assert catalog.frame.assembly_cost == Money("25.00")


def test_an_empty_assembly_is_the_base_case() -> None:
    """an empty assembly costs only what it costs to build"""
    empty = Assembly("EMPTY", "Nothing In It", Money("7.50"), 12)

    assert empty.total_cost == Money("7.50")
    assert empty.total_weight_grams == 12
    assert empty.part_count == 0
    assert empty.lines == ()
    assert len(empty) == 0


# The structure


def test_a_sub_assembly_is_shared_not_copied(catalog: Bicycle) -> None:
    """two wheels are one object, with the quantity on the line"""
    wheel_line = next(line for line in catalog.bicycle
                      if line.component.part_number == "WHEEL-ASM")

    assert wheel_line.component is catalog.wheel
    assert wheel_line.quantity == 2
    # Three lines, not four: the frame, the wheel twice, the saddle.
    assert len(catalog.bicycle) == 3


def test_extended_figures_multiply_by_the_quantity(catalog: Bicycle) -> None:
    """a line multiplies the child's roll-ups by its quantity"""
    two_wheels = BomLine(catalog.wheel, 2)

    assert two_wheels.extended_cost == Money("170.00")
    assert two_wheels.extended_weight_grams == 3070
    assert two_wheels.extended_part_count == 76


def test_a_shared_assembly_knows_all_its_parents(catalog: Bicycle) -> None:
    """the one wheel object, used by two products, knows both"""
    tandem_frame = Assembly("FRAME-TANDEM", "Tandem Frame")
    tandem_frame.add(catalog.wheel, 2)

    assert catalog.wheel.parents == (catalog.bicycle, tandem_frame)


def test_a_component_that_is_already_a_line_is_refused(catalog: Bicycle) -> None:
    """adding the wheel again raises ValueError; its quantity is changed instead"""
    with pytest.raises(ValueError, match="already a line"):
        catalog.bicycle.add(catalog.wheel, 1)


def test_cycles_are_refused(catalog: Bicycle) -> None:
    """a component may not contain itself, directly or two levels down"""
    with pytest.raises(ValueError):
        catalog.bicycle.add(catalog.bicycle)
    with pytest.raises(ValueError):
        catalog.wheel.add(catalog.bicycle)  # the bicycle holds the wheel
    with pytest.raises(ValueError):
        catalog.hub.add(catalog.bicycle)  # two levels down


def test_remove_detaches_a_child(catalog: Bicycle) -> None:
    """removing a line takes the child out and clears its parent"""
    assert catalog.bicycle.remove(catalog.wheel)
    assert len(catalog.bicycle.lines) == 2
    assert catalog.wheel.parents == ()
    assert not catalog.bicycle.remove(catalog.wheel)  # already gone


def test_one_walk_visits_parts_and_assemblies_alike(catalog: Bicycle) -> None:
    """a part has no lines, so one walk handles every node"""
    assert catalog.spoke.lines == ()
    assert list(catalog.spoke) == []
    # bicycle, frame, 3 frame parts, wheel, 4 wheel parts, hub, 2 hub parts, saddle
    assert count_nodes(catalog.bicycle) == 14
    assert count_nodes(catalog.spoke) == 1


def test_the_tree_shows_quantities_and_extended_figures(catalog: Bicycle) -> None:
    tree = catalog.bicycle.to_tree()

    assert "City Bicycle [BIKE-CITY]" in tree
    assert "2x 700c Wheel [WHEEL-ASM]" in tree
    assert "32x 14g Spoke [SPOKE-14G]" in tree
    assert "$170.00" in tree  # two wheels, extended


def test_child_management_is_on_the_composite_only() -> None:
    """the safe side: `add` is on Assembly, and BomComponent has no `add`"""
    assert not hasattr(BomComponent, "add")
    assert not hasattr(Part, "add")
    assert "add" in vars(Assembly)


def test_a_part_has_no_parents() -> None:
    """only an assembly knows its parents, so a part cannot walk up"""
    assert hasattr(Assembly, "parents")
    assert not hasattr(Part, "parents")


# The kept roll-ups, and their clearing: GoF implementation issue 7 (caching to improve
# performance), p. 169


def test_a_roll_up_is_worked_out_once_and_kept(catalog: Bicycle) -> None:
    assert not catalog.bicycle.is_cost_cached

    first = catalog.bicycle.total_cost
    assert catalog.bicycle.is_cost_cached
    assert catalog.bicycle.total_cost is first  # the same object: no second walk


def test_a_deep_change_clears_every_ancestor(catalog: Bicycle) -> None:
    """a change two levels down clears the root's kept total"""
    for assembly in (catalog.bicycle, catalog.wheel, catalog.hub):
        _ = assembly.total_cost
    assert catalog.bicycle.is_cost_cached

    catalog.hub.add(Part("CAP-DUST", "Dust Cap", Money("0.75"), 4), 2)

    assert not catalog.hub.is_cost_cached
    assert not catalog.wheel.is_cost_cached
    assert not catalog.bicycle.is_cost_cached  # the clearing went up


def test_a_change_to_a_shared_assembly_is_felt_everywhere(catalog: Bicycle) -> None:
    """36 spokes instead of 32: 4 more at $0.40 and 5 g, on both wheels"""
    assert catalog.bicycle.total_cost == Money("396.00")
    assert catalog.bicycle.total_weight_grams == 5950

    catalog.wheel.change_quantity(catalog.spoke, 36)

    assert catalog.wheel.total_cost == Money("86.60")  # 85.00 + 1.60
    assert catalog.wheel.total_weight_grams == 1555  # 1535 + 20
    assert catalog.bicycle.total_cost == Money("399.20")  # 2 x 1.60 more
    assert catalog.bicycle.total_weight_grams == 5990  # 2 x 20 more
    assert catalog.bicycle.part_count == 88  # 80 + 2 x 4


def test_removing_a_component_clears_the_ancestors(catalog: Bicycle) -> None:
    _ = catalog.bicycle.total_cost
    catalog.wheel.remove(catalog.hub)

    assert not catalog.bicycle.is_cost_cached
    assert catalog.wheel.total_cost == Money("71.30")  # 85.00 - 13.70
    assert catalog.bicycle.total_cost == Money("368.60")  # 396.00 - 2 x 13.70


def test_the_clearing_follows_every_parent(catalog: Bicycle) -> None:
    """a shared wheel on a second product: one change, two products cleared"""
    spare_wheelset = Assembly("WHEELSET-SPARE", "Spare Wheelset").add(catalog.wheel, 2)
    _ = catalog.bicycle.total_cost
    _ = spare_wheelset.total_cost
    assert catalog.bicycle.is_cost_cached
    assert spare_wheelset.is_cost_cached

    catalog.wheel.change_quantity(catalog.spoke, 36)

    assert not catalog.bicycle.is_cost_cached
    assert not spare_wheelset.is_cost_cached
    assert spare_wheelset.total_cost == Money("173.20")


# A new kind of leaf. GoF Consequences, p. 166: "Newly defined Composite or Leaf subclasses
# work automatically with existing structures and client code."


def test_a_service_answers_in_its_own_way(coating: Service) -> None:
    assert coating.total_cost == Money("14.00")
    assert coating.total_weight_grams == 0  # an operation adds no mass
    assert coating.part_count == 0  # and is not a purchased part
    assert not coating.is_assembly


def test_an_existing_assembly_takes_the_new_leaf(catalog: Bicycle, coating: Service) -> None:
    catalog.frame.add(coating)

    assert catalog.frame.total_cost == Money("182.00")  # 168.00 + 14.00
    assert catalog.frame.total_weight_grams == 2570  # unchanged
    assert catalog.frame.part_count == 3  # unchanged


def test_the_roll_up_above_takes_it_in(catalog: Bicycle, coating: Service) -> None:
    """the bicycle's totals are right, and the kept totals were cleared"""
    _ = catalog.bicycle.total_cost  # fill the cache first, to show the clearing works

    catalog.frame.add(coating)

    assert catalog.bicycle.total_cost == Money("410.00")  # 396.00 + 14.00
    assert catalog.bicycle.total_weight_grams == 5950  # unchanged
    assert catalog.bicycle.part_count == 80  # unchanged


def test_clients_written_before_the_class_handle_it(catalog: Bicycle, coating: Service) -> None:
    """the tree printer, the shipping estimate and a walk, none of them edited"""
    catalog.frame.add(coating)

    assert "Powder Coating [SVC-COAT]" in catalog.bicycle.to_tree()
    assert shipping_estimate(catalog.bicycle) == Money("29.40")  # no mass added
    assert count_nodes(catalog.bicycle) == 15  # 14 before, and the service


def test_a_service_nests_like_any_other_component(catalog: Bicycle, coating: Service) -> None:
    """a service on the hub is on both wheels, so the bicycle has it twice"""
    catalog.hub.add(coating)  # four levels down

    assert catalog.hub.total_cost == Money("27.70")  # 13.70 + 14.00
    assert catalog.wheel.total_cost == Money("99.00")  # 85.00 + 14.00
    assert catalog.bicycle.total_cost == Money("424.00")  # 396.00 + 2 x 14.00


def test_the_clients_never_test_a_type() -> None:
    """the shipping estimate, the walk that counts lines and the report of the runs ask
    no component what kind it is"""
    for client in (shipping_estimate, lines_walked, product_catalog._report):
        assert "isinstance(" not in tidy_code_of(client), client.__name__


# What the runs print


def test_product_structure_prints_the_tree() -> None:
    assert by(product_catalog.product_structure) == [
        "=== The product structure ===",
        "City Bicycle [BIKE-CITY]  cost $396.00, 5950 g",
        "    Frame Assembly [FRAME-ASM]  cost $168.00, 2570 g",
        "        Cromoly Tubeset [TUBESET-CR]  cost $95.00, 1800 g",
        "        Cromoly Fork [FORK-CR]  cost $42.00, 700 g",
        "        Paint & Decals [PAINT-KIT]  cost $6.00, 40 g",
        "    2x 700c Wheel [WHEEL-ASM]  cost $170.00, 3070 g",
        "        700c Rim [RIM-700C]  cost $24.00, 850 g",
        "        32x 14g Spoke [SPOKE-14G]  cost $12.80, 160 g",
        "        Wheel Hub [HUB-ASM]  cost $13.70, 170 g",
        "            Quick-release Axle [AXLE-QR]  cost $6.50, 120 g",
        "            2x 6001 Sealed Bearing [BEARING-6001]  cost $4.20, 30 g",
        "        700x25 Tire [TIRE-700x25]  cost $18.00, 260 g",
        "        700c Inner Tube [TUBE-700]  cost $4.50, 95 g",
        "    Cromoly Saddle [SADDLE-CR]  cost $18.00, 310 g",
    ]


def test_roll_ups_prints_four_levels() -> None:
    assert by(product_catalog.roll_ups) == [
        "=== Roll-ups: one call each, at any level ===",
        "City Bicycle           (assembly)         cost   $396.00     5950 g    80 part(s)",
        "700c Wheel             (assembly)         cost    $85.00     1535 g    38 part(s)",
        "Wheel Hub              (assembly)         cost    $13.70      170 g     3 part(s)",
        "14g Spoke              (purchased part)   cost     $0.40        5 g     1 part(s)",
    ]


def test_sharing_prints_one_wheel_object() -> None:
    assert by(product_catalog.sharing) == [
        "=== Sharing: two wheels, one object ===",
        "Line 2 of the bicycle requires 2 x 700c Wheel",
        "Is it the same object as the catalog's wheel? True",
    ]


def test_engineering_change_prints_both_wheels_changed() -> None:
    assert by(product_catalog.engineering_change) == [
        "=== An engineering change deep in the tree ===",
        "Before: bicycle costs $396.00 and weighs 5950 g",
        "Change: 36 spokes per wheel instead of 32",
        "After:  bicycle costs $399.20 and weighs 5990 g",
        "Both wheels changed, and the roll-up above them was recomputed automatically.",
    ]


def test_shipping_estimate_prints_a_bicycle_and_a_spoke() -> None:
    assert by(product_catalog.shipping_for_any_component) == [
        "=== A client that does not know or care about the type ===",
        "Shipping estimate for the bicycle: $29.40",
        "Shipping estimate for a single spoke: $4.90",
    ]


def test_new_item_prints_one_class_and_no_edits() -> None:
    assert by(product_catalog.new_item) == [
        "=== A new kind of item costs one class and no client edits ===",
        "Added Powder Coating ($14.00) to the frame.",
        "Bicycle cost $399.20 -> $413.20, weight unchanged at 5990 g, part count unchanged "
        "at 88.",
        "The tree printer and shipping_estimate were never told this class exists:",
        "Shipping estimate is still $29.40.",
    ]


def test_acyclic_prints_the_refusal() -> None:
    assert by(product_catalog.acyclic) == [
        "=== The structure is kept acyclic ===",
        "Rejected as expected: adding BIKE-CITY to WHEEL-ASM would create a cycle in the "
        "product structure",
    ]
