"""The three Flyweight homework solutions: a tile map, a logger and a particle system, each
checked as a count of occurrences against objects.
"""

import inspect
from array import array
from datetime import datetime
from typing import get_type_hints

from printed import by, held_by

from dev.kaldiroglu.flyweight.hw import log, particles, tiles
from dev.kaldiroglu.flyweight.hw.log import MOMENT, LogEvent, Logger, LogSourceRegistry
from dev.kaldiroglu.flyweight.hw.particles import KINDS, ParticleFactory, ParticleSystem
from dev.kaldiroglu.flyweight.hw.tiles import (
    COST,
    TERRAIN,
    GameMap,
    SpriteLoader,
    TileFactory,
    build_the_map,
)

SPRITE = 64 * 1024
PARTICLE_SPRITE = 16 * 1024


def fixed_clock() -> datetime:
    return MOMENT


# ------------------------------------------------------------------ homework 1: tiles


class TestTileMap:
    def test_a_quarter_of_a_million_squares_cost_five_objects(self) -> None:
        """a 500 by 500 map holds five tile objects, and five sprites were loaded"""
        loader = SpriteLoader(SPRITE)
        game_map = build_the_map(500, TileFactory(loader))
        held = {id(game_map[row, column]) for row in range(500) for column in range(500)}

        assert len(game_map) == 500 * 500
        assert game_map.distinct_tiles == len(held) == len(TERRAIN)
        assert loader.load_count == len(TERRAIN)

    def test_sprite_memory_does_not_grow_with_the_map(self) -> None:
        """a map 2,500 times larger holds exactly the same sprite bytes"""
        small_factory = TileFactory(SpriteLoader(SPRITE))
        large_factory = TileFactory(SpriteLoader(SPRITE))
        tiny = GameMap(10, 10, small_factory)
        big = GameMap(500, 500, large_factory)
        for game_map, size in ((tiny, 10), (big, 500)):
            for i in range(size):
                for j in range(size):
                    game_map.set(i, j, TERRAIN[(i + j) % 5], COST[(i + j) % 5])

        assert len(big) == 2_500 * len(tiny)
        assert small_factory.sprite_bytes == large_factory.sprite_bytes
        assert large_factory.sprite_bytes == len(TERRAIN) * SPRITE

    def test_every_square_of_a_kind_holds_the_same_tile(self) -> None:
        """(0, 0) and (5, 5) are both grass, and they hold one object"""
        game_map = build_the_map(20, TileFactory(SpriteLoader(SPRITE)))

        first = game_map[0, 0]
        same = game_map[5, 5]  # (0*7 + 0*13) % 5 == 0 and (5*7 + 5*13) % 5 == 0

        assert first is same
        assert first.terrain == "Grass"

    def test_the_movement_cost_is_read_from_the_shared_tile(self) -> None:
        """the cost of walking a row is read from the shared tiles"""
        game_map = build_the_map(10, TileFactory(SpriteLoader(SPRITE)))

        assert game_map.row_movement_cost(0) == sum(COST[(column * 13) % 5]
                                                    for column in range(10))

    def test_the_factory_loads_the_sprite(self) -> None:
        """the factory loads the sprite itself: get takes a terrain and a cost, and
        nothing else"""
        parameters = list(inspect.signature(TileFactory.get).parameters)

        assert parameters == ["self", "terrain", "movement_cost"]
        assert get_type_hints(TileFactory.get) == {"terrain": str, "movement_cost": int,
                                                   "return": tiles.Tile}

    def test_the_run(self) -> None:
        """the hw-tiles run prints 250,000 squares, 5 tiles, 5 sprites and 327,680 bytes"""
        assert by(tiles.five_kinds_of_ground) == [
            "Squares on the map     : 250,000",
            "Kinds of ground        : 5",
            "Tile objects allocated : 5",
            "Sprites loaded         : 5",
            "Sprite bytes held      : 327,680",
            "Bytes if each square owned its sprite: 16,384,000,000",
            "",
            "Walking row 0 costs    : 1500",
        ]


# ------------------------------------------------------------------ homework 2: the logger


class TestLogSources:
    def test_thirty_thousand_lines_hold_three_sources(self) -> None:
        """thirty thousand lines from three call sites hold three source objects"""
        logger = Logger(LogSourceRegistry(), fixed_clock)
        log.write_the_log(logger)

        assert len(logger) == 3 * log.ROUNDS
        assert len({id(event.source) for event in logger.events}) == 3
        assert logger.distinct_sources == 3

    def test_the_key_is_the_whole_call_site(self) -> None:
        """the method name is part of the key, so two call sites in one class stay apart"""
        registry = LogSourceRegistry()

        confirm = registry.get("orders", "OrderService", "confirm", "order_service.py")
        retry = registry.get("orders", "OrderService", "retry", "order_service.py")
        confirm_again = registry.get("orders", "OrderService", "confirm", "order_service.py")

        assert confirm is not retry
        assert confirm is confirm_again
        assert len(registry) == 2

    def test_the_event_carries_only_what_varies(self) -> None:
        """the event holds the source, the time, the level and the message, and renders
        them in one line"""
        logger = Logger(LogSourceRegistry(), fixed_clock)
        logger.log("INFO", "orders", "OrderService", "confirm", "order_service.py", "hello")

        event = logger.events[0]

        assert list(LogEvent.__dataclass_fields__) == ["source", "at", "level", "message"]
        assert event.render() == (
            "2026-07-28T09:15:00Z INFO OrderService.confirm(order_service.py) - hello")

    def test_rendering_reads_the_shared_source(self) -> None:
        """two lines from one call site hold the same source, and render it"""
        logger = Logger(LogSourceRegistry(), fixed_clock)
        logger.log("INFO", "orders", "OrderService", "confirm", "order_service.py", "first")
        logger.log("INFO", "orders", "OrderService", "confirm", "order_service.py", "second")

        first, second = logger.events

        assert first.source is second.source
        assert str(second.source) == "OrderService.confirm(order_service.py)"

    def test_the_run(self) -> None:
        """the hw-log run prints 30,000 lines, 3 call sites and 3 source objects"""
        assert by(log.three_call_sites) == [
            "Log lines emitted        : 30,000",
            "Call sites in the code   : 3",
            "LogSource objects held   : 3",
            "",
            "First line: 2026-07-28T09:15:00Z INFO OrderService.confirm(order_service.py)"
            " - order 0 confirmed",
        ]


# ------------------------------------------------------------------ homework 3: particles


class TestParticles:
    def test_a_hundred_thousand_particles_need_four_type_objects(self) -> None:
        """a hundred thousand particles of four kinds: four type objects, and the sprite
        bytes of four"""
        factory = ParticleFactory(PARTICLE_SPRITE)
        system = ParticleSystem()
        for i in range(100_000):
            system.spawn(factory.get(*KINDS[i % 4]), i % 800, i % 600, 1, 1)

        assert len(system) == 100_000
        assert factory.requests == len(system)
        assert len(factory) == len({id(system.type_of(i)) for i in range(len(system))}) == 4
        assert factory.sprite_bytes == len(factory) * PARTICLE_SPRITE

    def test_two_particles_of_a_kind_hold_the_same_type(self) -> None:
        """two sparks hold the same type object"""
        factory = ParticleFactory(PARTICLE_SPRITE)
        system = ParticleSystem()

        system.spawn(factory.get(*KINDS[0]), 0, 0, 1, 1)
        system.spawn(factory.get(*KINDS[0]), 500, 500, -1, 2)

        assert system.type_of(0) is system.type_of(1)
        assert len(factory) == 1

    def test_the_varying_state_is_arrays_of_numbers(self) -> None:
        """the varying state is five arrays of numbers and one list of type references, so
        a thousand particles of four kinds hold four objects of their own: the types"""
        factory = ParticleFactory(PARTICLE_SPRITE)
        system = ParticleSystem()
        for i in range(1_000):
            system.spawn(factory.get(*KINDS[i % 4]), i, i, 0, 0)
        attributes = vars(system).values()

        assert sorted(a.typecode for a in attributes if isinstance(a, array)) == [
            "d", "d", "d", "d", "q"]
        assert sum(isinstance(a, list) for a in attributes) == 1
        assert len({id(held) for held in held_by(system)}) == len(vars(system)) + len(factory)

    def test_gravity_reads_the_mass_of_the_shared_type(self) -> None:
        """the heavy particle falls faster, with no copy of the mass on the particle"""
        factory = ParticleFactory(PARTICLE_SPRITE)
        system = ParticleSystem()
        system.spawn(factory.get("Ember", "Red", 1.0, 60), 0, 100, 0, 0)
        system.spawn(factory.get("Smoke", "Gray", 0.01, 120), 0, 100, 0, 0)

        for _ in range(10):
            system.tick()

        assert system.y_of(0) < system.y_of(1)

    def test_the_lifetime_comes_from_the_type(self) -> None:
        """after ten frames the spark, with a lifetime of 5, has expired and the ash has
        not"""
        factory = ParticleFactory(PARTICLE_SPRITE)
        system = ParticleSystem()
        system.spawn(factory.get("Spark", "Orange", 0.1, 5), 0, 0, 0, 0)
        system.spawn(factory.get("Ash", "DarkGray", 0.05, 200), 0, 0, 0, 0)

        for _ in range(10):
            system.tick()

        assert system.expired_count == 1

    def test_a_computed_position_is_the_position_frame_by_frame(self) -> None:
        """the position worked out from the age is where the particle gets by moving one
        frame at a time, for particles spawned in different frames"""
        factory = ParticleFactory(PARTICLE_SPRITE)
        system = ParticleSystem()
        starts = [(i % 800, i % 600, i % 7 - 3, i % 5 - 2) for i in range(12)]
        for i, start in enumerate(starts):
            system.spawn(factory.get(*KINDS[i % 4]), *start)
            system.tick()
        for _ in range(60):
            system.tick()

        for i, (x, y, dx, dy) in enumerate(starts):
            fall = system.type_of(i).fall_per_frame
            for _ in range(system.age_of(i)):
                dy -= fall
                x += dx
                y += dy
            computed_x, computed_y = system.position_of(i)
            assert abs(computed_x - x) < 1e-9
            assert abs(computed_y - y) < 1e-9

    def test_the_run(self) -> None:
        """the hw-particles run prints a million particles, 4 types, 65,536 sprite bytes,
        particle 0 after 60 frames and 500,000 expired"""
        assert by(particles.a_million_particles) == [
            "Particles simulated      : 1,000,000",
            "Kinds of particle        : 4",
            "Requests to the factory  : 1000000",
            "ParticleType objects     : 4",
            "Sprite bytes held        : 65,536",
            "Bytes if each particle owned one: 16,384,000,000",
            "",
            "After 60 frames, particle 0 : Spark(Orange) at (-180.0,-148.7) age 60/30",
            "Expired particles        : 500,000",
        ]
