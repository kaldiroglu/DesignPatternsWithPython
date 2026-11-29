"""Homework 3: a video converter, where what the facade hides is the order of the calls.

| GoF role          | Class                                                                |
|-------------------|----------------------------------------------------------------------|
| Facade            | `VideoConverter`                                                     |
| subsystem classes | `Demuxer`, `AudioDecoder`, `VideoDecoder`, `Scaler`, `Encoder`, `Muxer` |

Each subsystem class does one simple step. The steps work only in one order: split the
container into streams, decode, scale the frames, encode, and put the streams back into a
container. Nothing in the classes says so: none of them checks what ran before it, so a
wrong order raises no error. A client could not learn that order from the subsystem itself, so it is the most useful thing the facade can hold.

`Pipeline` is not part of the pattern: it records each step, in order, so that a test can
check the order.
"""

from dataclasses import dataclass, field


@dataclass
class Pipeline:
    """Records what the subsystem was asked to do, in order."""

    _steps: list[str] = field(default_factory=list)

    def record(self, step: str) -> None:
        self._steps.append(step)

    @property
    def steps(self) -> tuple[str, ...]:
        return tuple(self._steps)


@dataclass(frozen=True)
class Demuxer:
    """Subsystem class: splits the container into an audio stream and a video stream."""

    pipeline: Pipeline

    def demux(self) -> None:
        self.pipeline.record("demux")


@dataclass(frozen=True)
class AudioDecoder:
    """Subsystem class: turns the audio stream into samples."""

    pipeline: Pipeline

    def decode_audio(self) -> None:
        self.pipeline.record("decode_audio")


@dataclass(frozen=True)
class VideoDecoder:
    """Subsystem class: turns the video stream into frames."""

    pipeline: Pipeline

    def decode_video(self) -> None:
        self.pipeline.record("decode_video")


@dataclass(frozen=True)
class Scaler:
    """Subsystem class: changes the size of the frames."""

    pipeline: Pipeline

    def scale(self) -> None:
        self.pipeline.record("scale")


@dataclass(frozen=True)
class Encoder:
    """Subsystem class: compresses the frames and the samples again."""

    pipeline: Pipeline

    def encode(self) -> None:
        self.pipeline.record("encode")


@dataclass(frozen=True)
class Muxer:
    """Subsystem class: puts the streams back into a container."""

    pipeline: Pipeline

    def mux(self) -> None:
        self.pipeline.record("mux")


class VideoConverter:
    """The Facade: one call, and the order of the six steps written in one place."""

    def __init__(self, pipeline: Pipeline) -> None:
        self._demuxer = Demuxer(pipeline)
        self._audio = AudioDecoder(pipeline)
        self._video = VideoDecoder(pipeline)
        self._scaler = Scaler(pipeline)
        self._encoder = Encoder(pipeline)
        self._muxer = Muxer(pipeline)

    def convert(self, source: str, target: str) -> None:
        """Converts `source` into `target`. The order of these calls is the whole point
        of the class."""
        self._demuxer.demux()
        self._audio.decode_audio()
        self._video.decode_video()
        self._scaler.scale()
        self._encoder.encode()
        self._muxer.mux()


def one_call() -> None:
    """One call to the facade, and the six steps it made, in order."""
    pipeline = Pipeline()
    VideoConverter(pipeline).convert("holiday.mov", "holiday.mp4")

    print(f"one call became: [{', '.join(pipeline.steps)}]")
    print("""
Six subsystem classes, each easy. The hard part is that they only
work in one order, and nothing in their interfaces says so.

That is the most valuable thing a facade can absorb: knowledge a
client could not have discovered from the subsystem itself.""")
