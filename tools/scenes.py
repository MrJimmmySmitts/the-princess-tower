"""The scenes ``task record`` plays (see ``tools/recording.py``): sieges with every dragon.

Each kind of dragon with every set of tiers it can have, against knights of every rank; and whole
sieges on each of the grounds, wide and upright, bought, aimed, sold and roared at random from
fixed seeds; and one lost.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Iterator
from functools import partial
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tests"))

from arcadekit.conditions import pace
from arcadekit.vector import Vec
from recording import STEPS, Look, Scene
from sketches import Recorder

from princesstower import orders
from princesstower.dragons import BY_KEY, KINDS, Kind
from princesstower.drawing.game import draw_game
from princesstower.grounds import GROUNDS
from princesstower.princess import Princess
from princesstower.siege import Siege

DUEL, SIEGE = 40, 90  # seconds
LEVEL = 10  # the princess's: every dragon hatched
WAVES = (7, 10, 14, 25)  # each sent after this many: disguises, plate, crowds and nobles


def state(game: Siege) -> str:
    """Return all that's going on."""
    battle = game.battle
    return repr((
        game.coin, game.patience, game.score, game.wave, game.roar_charge, game.over, game.won,
        [(foe.number, foe.key, foe.distance, foe.health, pace(foe.effects),
          foe.stunned) for foe in battle.horde.foes],
        [(ball.spot, ball.left, ball.pierce, len(ball.burnt)) for ball in battle.fireballs],
        [(pile.distance, pile.thorns, pile.life) for pile in battle.piles],
        [(dragon.number, dragon.levels, dragon.wait, dragon.facing, dragon.beaten)
         for dragon in battle.dragons],
        [(mark.look.name, mark.points) for mark in battle.marks],
        game.random.getstate()[1][-1],
    ))  # fmt: skip


def seen(game: Siege) -> Look:
    """Return what's drawn of ``game``."""
    sketch = Recorder()
    draw_game(sketch, game)
    return Look(repr(sketch.calls))


def place(game: Siege, kind: Kind, chance: random.Random) -> None:
    """Place a dragon of ``kind`` anywhere it can go."""
    field = game.layout.field
    orders.let_go(game)
    orders.pick_kind(game, kind)
    for _ in range(200):
        spot = Vec(field.left + chance.random() * field.width,
                   field.top + chance.random() * field.height)  # fmt: skip
        if orders.place(game, spot) is not None:
            return
    orders.let_go(game)


def duel(kind: Kind, levels: tuple[int, ...], wave: int) -> Iterator[str | Look]:
    """Hold off the wave after ``wave`` with three dragons of ``kind``, with ``levels`` bought."""
    game = Siege(wave, GROUNDS[wave % len(GROUNDS)].key, Princess(LEVEL))
    chance = random.Random(wave)
    game.coin = 50_000
    for _ in range(3):
        place(game, kind, chance)
        game.picked = game.battle.dragons[-1]
        for path, count in enumerate(levels):
            for _ in range(count):
                orders.buy(game, path)
    game.wave = wave
    game.send()
    for step in range(DUEL * STEPS):
        game.step()
        yield state(game)
        if step % 60 == 0:
            yield seen(game)
        if game.over or not game.fighting:
            return


def siege(ground: str, upright: bool, seed: int) -> Iterator[str | Look]:
    """Play a siege on ``ground``, doing something at random every half a second."""
    game = Siege(seed, ground, Princess(LEVEL), upright=upright)
    chance = random.Random(seed)
    game.coin, game.auto, game.wave = 6000, True, seed * 3
    for _ in range(4):
        place(game, chance.choice(KINDS), chance)
    game.send()
    does = (
        lambda: place(game, chance.choice(KINDS), chance),
        lambda: orders.buy(game, 0),
        lambda: orders.buy(game, 1),
        lambda: orders.change_aim(game),
        lambda: orders.roar(game),
        lambda: orders.sell(game),
        lambda: setattr(game, "fast", not game.fast),
    )
    for step in range(SIEGE * STEPS):
        if step % 60 == 0 and game.battle.dragons:
            game.picked = chance.choice(game.battle.dragons)
            chance.choices(does, (4, 5, 5, 2, 2, 1, 1))[0]()
        game.step()
        yield state(game)
        if step % 60 == 0:
            yield seen(game)
        if game.over:
            yield seen(game)
            return


def lost(upright: bool) -> Iterator[str | Look]:
    """Lose: a hard wave, and nobody to hold it."""
    game = Siege(1, GROUNDS[-1].key, Princess(1), upright=upright)
    game.wave = 12
    game.send()
    while not game.over:
        game.step()
        yield state(game)
    yield seen(game)


def _tiers(kind: Kind) -> list[tuple[int, ...]]:
    """Return every set of tiers ``kind`` can have, by buying them."""
    paths = kind.paths
    found = {paths.start}
    grown = [paths.start]
    while grown:
        levels = grown.pop()
        for path in range(len(paths.paths)):
            if (
                paths.shut(levels, path) is None
                and (more := paths.raised(levels, path)) not in found
            ):
                found.add(more)
                grown.append(more)
    return sorted(found)


BUILDS = [(kind, levels) for kind in KINDS for levels in _tiers(kind)]
SCENES: dict[str, Scene] = {
    **{f"{kind.name} {'-'.join(map(str, levels))}":
       partial(duel, BY_KEY[kind.key], levels, WAVES[n % len(WAVES)])
       for n, (kind, levels) in enumerate(BUILDS)},
    **{f"{ground.name}, {'upright' if upright else 'wide'}": partial(siege, ground.key, upright, n)
       for n, (ground, upright) in enumerate(product(GROUNDS, (False, True)))},
    "lost, wide": partial(lost, False),
    "lost, upright": partial(lost, True),
}  # fmt: skip
"""Every scene, by its name."""
