"""GoF's own example: an editor that works with everything through `Shape`, and a `TextView`
that already does the work but does not fit. Both forms of the adapter are here, so the
difference between them can be checked, not only described.
"""

from printed import by, held_by, tidy_code_of

from dev.kaldiroglu.adapter.gof import class_adapter, editor, object_adapter, pluggable
from dev.kaldiroglu.adapter.gof.common import (
    BoundingBox,
    LineShape,
    Manipulator,
    Point,
    Shape,
    TextView,
)
from dev.kaldiroglu.adapter.gof.pluggable import Circle, PluggableShapeAdapter


def text_view() -> TextView:
    return TextView(Point(10, 20), 100, 40, "hello")


def test_the_object_adapter() -> None:
    """the object adapter shows a `TextView` as a `Shape`"""
    shape = object_adapter.TextShape(text_view())

    box = shape.bounding_box()
    assert box.bottom_left.x == 10
    assert box.top_right.x == 110
    assert box.top_right.y == 60
    assert not shape.is_empty()


def test_the_editor_is_unchanged() -> None:
    """an editor that holds shapes treats a line and an adapted text view the same way"""
    drawing: list[Shape] = [LineShape(Point(0, 0), Point(5, 5)),
                            object_adapter.TextShape(text_view())]

    for shape in drawing:
        assert isinstance(shape, Shape)
        assert isinstance(shape.create_manipulator(), Manipulator)
        assert isinstance(shape.bounding_box(), BoundingBox)
    assert len(drawing) == 2


def test_is_empty_is_passed_on() -> None:
    """an empty text view is an empty shape: the adaptee answers, not the adapter"""
    assert object_adapter.TextShape(TextView(Point(0, 0), 10, 10, "")).is_empty()
    assert not object_adapter.TextShape(text_view()).is_empty()


def test_the_class_adapter_inherits_the_adaptee() -> None:
    """the class adapter inherits from `TextView` and `Shape`, and holds no adaptee: it adds
    no attribute of its own
    """
    adapter = class_adapter.TextShape

    assert adapter.__bases__ == (TextView, Shape)
    assert issubclass(adapter, Shape)
    assert "__init__" not in vars(adapter)
    instance = adapter(Point(10, 20), 100, 40, "hello")
    assert vars(instance).keys() == vars(text_view()).keys()
    assert not any(isinstance(held, TextView) for held in held_by(instance))


def test_the_class_adapter_inherits_is_empty() -> None:
    """the class adapter gets `is_empty` from `TextView` without writing it, and it is a
    `TextView`; the object adapter is not
    """
    adapter = class_adapter.TextShape(Point(10, 20), 100, 40, "hello")

    assert "is_empty" not in vars(class_adapter.TextShape)
    assert class_adapter.TextShape.is_empty is TextView.is_empty
    assert not adapter.is_empty()
    assert adapter.bounding_box().top_right.x == 110

    assert isinstance(adapter, TextView), "it is a TextView as well as a Shape"
    assert not issubclass(object_adapter.TextShape, TextView), \
        "the object adapter holds a TextView; it is not one"


def test_the_order_of_the_bases_matters() -> None:
    """with `Shape` first, the empty `is_empty` of the protocol comes first and returns
    `None`; with `TextView` first, the adaptee answers
    """

    class ShapeFirst(Shape, TextView):
        def bounding_box(self) -> BoundingBox:
            return BoundingBox(self.get_origin(), self.get_origin())

        def create_manipulator(self) -> Manipulator:
            raise NotImplementedError

    empty = ""
    assert ShapeFirst(Point(0, 0), 0, 0, empty).is_empty() is None
    assert class_adapter.TextShape(Point(0, 0), 0, 0, empty).is_empty() is True


def test_both_forms_agree() -> None:
    """both forms give the same bounding box"""
    by_holding = object_adapter.TextShape(text_view())
    by_inheriting = class_adapter.TextShape(Point(10, 20), 100, 40, "hello")

    assert by_holding.bounding_box() == by_inheriting.bounding_box()


def test_the_pluggable_adapter() -> None:
    """the pluggable adapter adapts something that is not a `TextView` at all, and holds no
    circle
    """
    circle = Circle(Point(50, 50), 10)
    shape = PluggableShapeAdapter("circle", lambda: pluggable.circle_box(circle), lambda: False)

    assert shape.bounding_box() == BoundingBox(Point(40, 40), Point(60, 60))
    assert not shape.is_empty()
    assert isinstance(shape, Shape)
    assert not any(isinstance(held, Circle) for held in held_by(shape))


def test_the_pluggable_adapter_code_names_no_adaptee() -> None:
    """the pluggable adapter's code names neither adaptee"""
    code = tidy_code_of(PluggableShapeAdapter)

    assert "Circle" not in code
    assert "TextView" not in code


def test_drawing_editor_run() -> None:
    """a line, two text views behind the object adapter and one behind the class adapter"""
    assert by(editor.drawing_editor) == [
        "LineShape (0.0, 0.0)-(40.0, 30.0)",
        "  bounding_box = BoundingBox[(0.0, 0.0) -> (40.0, 30.0)]",
        "  is_empty     = False",
        "    [LineManipulator] manipulating LineShape (0.0, 0.0)-(40.0, 30.0)",
        'TextShape wrapping TextView["Hello, Adapter"]',
        "  bounding_box = BoundingBox[(10.0, 10.0) -> (110.0, 30.0)]",
        "  is_empty     = False",
        '    [TextManipulator] manipulating TextShape wrapping TextView["Hello, Adapter"]',
        'TextShape wrapping TextView[""]',
        "  bounding_box = BoundingBox[(5.0, 5.0) -> (5.0, 5.0)]",
        "  is_empty     = True",
        '    [TextManipulator] manipulating TextShape wrapping TextView[""]',
        'TextView["Class adapter"]',
        "  bounding_box = BoundingBox[(50.0, 50.0) -> (130.0, 66.0)]",
        "  is_empty     = False",
        '    [TextManipulator] manipulating TextView["Class adapter"]',
    ]


def test_pluggable_run() -> None:
    """one pluggable adapter class, a text view and a circle"""
    assert by(pluggable.two_adaptees) == [
        "== Domain A: drawing editor (one PluggableShapeAdapter, two adaptees) ==",
        'PluggableShape[TextView["Pluggable"]]',
        "  bounding_box = BoundingBox[(10.0, 10.0) -> (110.0, 30.0)]",
        "  is_empty     = False",
        '    [TextManipulator] manipulating PluggableShape[TextView["Pluggable"]]',
        "PluggableShape[Circle@(50.0, 50.0) r=30.0]",
        "  bounding_box = BoundingBox[(20.0, 20.0) -> (80.0, 80.0)]",
        "  is_empty     = False",
        "    [TextManipulator] manipulating PluggableShape[Circle@(50.0, 50.0) r=30.0]",
    ]
