"""GoF's stream example of Known Uses, pp. 183-184, by subclassing and by decorating."""

import inspect

from printed import by, tidy_code_of

from dev.kaldiroglu.decorator.gof import (
    both,
    stream_common,
    stream_problem,
    stream_solution,
    visual_solution,
)
from dev.kaldiroglu.decorator.gof.stream_common import PAYLOAD, compress, to_ascii7
from dev.kaldiroglu.decorator.gof.stream_problem import (
    CompressingASCII7FileStream,
    CompressingFileStream,
    CompressingSocketStream,
)
from dev.kaldiroglu.decorator.gof.stream_solution import (
    ASCII7Stream,
    CompressingStream,
    FileStream,
    SocketStream,
)

SHORT = "aaa bbb"


def test_the_two_transformations() -> None:
    """the two transformations do what they claim"""
    assert compress(SHORT) == "3a 3b"
    assert to_ascii7("résumé café") == "resume cafe"
    assert to_ascii7("ß").upper() == "SS"
    assert to_ascii7("—") == "?"


def test_one_subclass_for_each_destination() -> None:
    """problem: a subclass for each destination and transformation, each doing its job"""
    socket = CompressingSocketStream()
    socket.put_string(SHORT)
    socket.close()
    file = CompressingASCII7FileStream()
    file.put_string("aaa café")
    file.close()

    assert socket.contents == "3a 3b"
    assert file.contents == "3a cafe"


def test_the_compressing_subclasses_have_one_body() -> None:
    """problem: the compressing file stream and the compressing socket stream have the same
    body under two base classes"""
    assert tidy_code_of(CompressingFileStream._handle_buffer_full) == \
        tidy_code_of(CompressingSocketStream._handle_buffer_full)
    assert CompressingFileStream.__bases__ != CompressingSocketStream.__bases__


def test_one_decorator_serves_every_destination() -> None:
    """solution: one decorator serves every destination"""
    file, socket = FileStream(), SocketStream()
    for sink in (file, socket):
        stream = CompressingStream(sink)  # no compressing socket stream needed
        stream.put_string(SHORT)
        stream.close()

    assert file.contents == socket.contents == "3a 3b"


def test_the_decorators_nest_as_gof_write_them() -> None:
    """solution: the decorators nest, as GoF's client code writes them on p. 184"""
    file = FileStream()
    stream = CompressingStream(ASCII7Stream(file))
    stream.put_int(12)
    stream.put_string(" aaa café")
    stream.close()

    assert file.contents == "12 3a cafe"


def test_the_order_of_two_decorators_changes_the_bytes() -> None:
    """order matters: the same two decorators, swapped, write different bytes"""
    compress_first, fold_first = FileStream(), FileStream()
    for stream in (CompressingStream(ASCII7Stream(compress_first)),
                   ASCII7Stream(CompressingStream(fold_first))):
        stream.put_string("aä")
        stream.close()

    assert (compress_first.contents, fold_first.contents) == ("aa", "2a")


def test_close_flushes_each_buffer_outward() -> None:
    """a decorator must flush its own buffer before it closes what it wraps"""
    file = FileStream(1000)
    stream = CompressingStream(ASCII7Stream(file, 1000), 1000)

    stream.put_string("aaa")
    assert file.contents == ""
    stream.close()
    assert file.contents == "3a"


def test_a_full_buffer_flushes_without_close() -> None:
    """a full buffer flushes on its own, without close"""
    file = FileStream(1)
    stream = CompressingStream(file, 4)

    stream.put_string("aaaa")  # fills the decorator's buffer of 4, which flushes outward
    assert file.contents == "4a"


def test_every_link_has_its_own_buffer() -> None:
    """every link in the chain buffers on its own"""
    file = FileStream(8)
    stream = CompressingStream(file, 4)

    stream.put_string("aaaa")
    assert file.contents == ""  # the decorator flushed, the file's larger buffer kept it
    stream.close()
    assert file.contents == "4a"


def test_both_designs_write_the_same_bytes() -> None:
    """both designs write the same bytes"""
    by_subclassing = CompressingASCII7FileStream()
    by_subclassing.put_string("aaa café")
    by_subclassing.close()
    sink = FileStream()
    by_decorating = CompressingStream(ASCII7Stream(sink))
    by_decorating.put_string("aaa café")
    by_decorating.close()

    assert by_subclassing.contents == sink.contents


def test_six_classes_against_four() -> None:
    """six classes by subclassing; four concrete classes by decorating, beside the
    Decorator"""
    def classes(module: object) -> list[str]:
        return [name for name, value in vars(module).items()
                if isinstance(value, type) and value.__module__ == module.__name__]  # type: ignore[attr-defined]

    assert len(classes(stream_problem)) == 6
    assert classes(stream_solution) == [
        "FileStream", "SocketStream", "StreamDecorator", "CompressingStream", "ASCII7Stream"]


def test_the_problem_run_counts_what_it_prints() -> None:
    """problem: the class, destination and transformation counts the run prints are counted
    from the modules"""
    words = {2: "two", 6: "six"}
    classes = [value for value in vars(stream_problem).values()
               if isinstance(value, type) and value.__module__ == stream_problem.__name__]
    destinations = [cls for cls in classes if cls.__bases__ == (stream_common.Stream,)]
    transformations = [value for name, value in vars(stream_common).items()
                       if inspect.isfunction(value) and not name.startswith("_")
                       and value.__module__ == stream_common.__name__]

    assert (len(classes), len(destinations), len(transformations)) == (6, 2, 2)
    printed = by(stream_problem.one_subclass_per_pair)
    assert (f"{words[len(classes)].capitalize()} classes exist to cover "
            f"{words[len(destinations)]} destinations and "
            f"{words[len(transformations)]} transformations.") in printed
    assert (f"would be {words[len(destinations)]} classes more, "
            "one for each destination.") in printed


def test_the_payload_shows_the_two_orders_apart() -> None:
    """the payload of the runs contains a run that only folding makes"""
    assert "aä" in PAYLOAD
    assert compress(to_ascii7("aä")) != to_ascii7(compress("aä"))


# What the runs print


def test_stream_problem_one_subclass_per_pair_prints_the_slide() -> None:
    """the two subclasses' bytes"""
    assert by(stream_problem.one_subclass_per_pair) == [
        "--- problem: one subclass per (destination x transformation) ------------",
        "CompressingASCII7FileStream -> R2resume of a naive cafe 2? aa 2e 3c",
        "CompressingSocketStream     -> R2résumé of a naïve café 2— aä 2e 3c",
        "Six classes exist to cover two destinations and two transformations.",
        "CompressingSocketStream repeats the body of CompressingFileStream; only",
        "the base class differs. The other order of the two transformations",
        "would be two classes more, one for each destination.",
    ]


def test_stream_solution_two_decorators_over_any_destination_prints_the_slide() -> None:
    """the three chains' bytes"""
    assert by(stream_solution.two_decorators_over_any_destination) == [
        "--- solution: two decorators over any destination -----------------------",
        "CompressingStream(ASCII7Stream(FileStream()))  -> R2resume of a naive cafe 2? aa 2e 3c",
        "CompressingStream(SocketStream())              -> R2résumé of a naïve café 2— aä 2e 3c",
        "ASCII7Stream(CompressingStream(FileStream()))  -> R2resume of a naive cafe 2? 2a 2e 3c",
        "Four classes cover every destination, every transformation and every",
        "order — including the order in the last line, which nobody had to",
        "anticipate when the decorators were written.",
        "",
        "Compare the last two file results: folding \"aä\" to \"aa\" creates a run",
        "that compression can only exploit if it runs after the folding, so the",
        "same two decorators in the other order produce different bytes. Under",
        "subclassing, that second order is another class; here it is another",
        "pair of parentheses.",
    ]


def test_stream_solution_client_chain_prints_the_slide() -> None:
    """the bytes of GoF's client code"""
    assert by(stream_solution.client_chain) == [
        "file now holds   : 12 3a cafe",
        "socket now holds : 12 3a café",
    ]


def test_both_designs_prints_a_title_the_payload_and_the_two_runs() -> None:
    """GoF's stream example both ways, under its correct place in the book: Known Uses,
    pp. 183-184"""
    rule = "=" * 72

    assert by(stream_solution.both_designs) == [
        rule, "GoF Known Uses (pp. 183–184) — compressing and encoding a stream", rule,
        "", f"payload: {PAYLOAD}", "",
        *by(stream_problem.one_subclass_per_pair), "",
        *by(stream_solution.two_decorators_over_any_destination),
    ]


def test_both_examples_prints_the_text_view_then_the_streams() -> None:
    """both GoF examples, one after the other"""
    assert by(both.both_examples) == [
        *by(visual_solution.both_designs), "", *by(stream_solution.both_designs)]
