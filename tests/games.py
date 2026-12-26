"""Games for the tests, and what's in them."""

from __future__ import annotations

from typing import Any

from arcadekit.vector import Vec
from defensekit.foes import Foe
from defensekit.towers import Kind, Tower
from defensekit.waves import Spawner, Wave

from princesstower.princess import Princess
from princesstower.siege import Siege

GRASS = Vec(10.5, 4.5)  # on the Moat, between two stretches of road


def stood(
    game: Siege, kind: Kind[Any], levels: tuple[int, int] = (0, 0), at: Vec = GRASS
) -> Tower:
    """Stand a dragon of ``kind`` in ``game``, free, with ``levels`` bought."""
    tower = game.battle.place(kind, at)
    for path, count in enumerate(levels):
        for _ in range(count):
            game.battle.upgrade(tower, path)
    return tower


def calm_wave(game: Siege) -> None:
    """Send the next wave, with nobody in it."""
    game.send()
    game.spawner = Spawner(Wave(()))


def beside(game: Siege, tower: Tower, rank: str) -> Foe:
    """Bring a knight of ``rank`` on to the road, as near ``tower`` as it goes."""
    track = game.battle.track
    near = min(range(int(track.length * 10)),
               key=lambda n: (track.at(n / 10) - tower.position).length)  # fmt: skip
    return game.battle.horde.add(rank, near / 10)


def facing(kind: Kind[Any], rank: str, levels: tuple[int, int] = (0, 0)) -> tuple[Siege, Tower]:
    """Return a game with a dragon of ``kind`` ready and a knight of ``rank`` beside it."""
    game = Siege(1, princess=Princess(5))
    tower = stood(game, kind, levels)
    calm_wave(game)
    beside(game, tower, rank)
    return game, tower


def on(game: Siege, seconds: float) -> None:
    """Play ``game`` on for ``seconds``."""
    for _ in range(round(seconds * 120)):
        game.step()
