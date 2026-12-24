"""What the dragons do: each breath an action, and a dragon in battle to do it (no toolkit).

A breath is an :class:`~arcadekit.actions.Action`: it knows only a :class:`Breather`, the dragon
doing it. :data:`BREATHS` says which kind does which; for a new breath, add it there. As a breather
is a :class:`~arcadekit.actions.Doer`, a dragon can do any action that asks no more of whoever does
it, another game's included.
"""

from __future__ import annotations

import math
from abc import ABC
from functools import cached_property
from typing import TYPE_CHECKING, Any

from arcadekit.actions import Action, Load, Shoot
from arcadekit.core import per_step, steps
from arcadekit.projectiles import Launcher
from arcadekit.vector import Vec
from defensekit.foes import Foe
from defensekit.targeting import chain, pick

from princesstower.dragon import Dragon
from princesstower.dragons import EMBER, FROST, MOSS, STORM
from princesstower.knights import DISGUISED
from princesstower.missiles import (
    FIREBALL_SIZE,
    FIREBALL_SPEED,
    Fireball,
    Look,
    Mark,
    Pile,
)

if TYPE_CHECKING:
    from princesstower.battle import Battle

SPREAD = 0.22  # radians between twin fireballs
LEAP = 1.9  # how far a bolt leaps from knight to knight
MOST_PILES = 8  # a moss dragon's piles on the road at once
FLIGHT = 1.5  # how much farther than its reach a fireball flies


def _towards(here: Vec, there: Vec, old: Vec) -> Vec:
    """Return the way from ``here`` to ``there`` (``old``, if they're the same spot)."""
    way = (there - here).normalised()
    return old if way == Vec() else way


def _turned(way: Vec, angle: float) -> Vec:
    cos, sin = math.cos(angle), math.sin(angle)
    return Vec(way.x * cos - way.y * sin, way.x * sin + way.y * cos)


class Breather:
    """A dragon in battle, as an action sees it, for one breath."""

    def __init__(self, battle: Battle, dragon: Dragon) -> None:
        """Be ``dragon`` in ``battle``."""
        self.battle, self.dragon, self.stats = battle, dragon, dragon.stats

    @cached_property
    def target(self) -> Foe | None:
        """Return the knight its aim picks, of those in reach it sees."""
        dragon, reach = self.dragon, self.stats.reach
        if self.stats.keen:
            return pick(self.battle.horde, dragon.position, reach, dragon.aim)
        sees = lambda foe: not foe.has(DISGUISED)
        return pick(self.battle.horde, dragon.position, reach, dragon.aim, sees)

    @property
    def near(self) -> list[Foe]:
        """Return every knight in reach, seen or not."""
        return self.battle.horde.within(self.dragon.position, self.stats.reach)

    @property
    def position(self) -> Vec:
        """Return where it sits."""
        return self.dragon.position

    @property
    def way(self) -> Vec:
        """Return the way to its target (the way it faces, with none)."""
        old = self.dragon.facing
        return old if self.target is None else _towards(self.position, self.target.position, old)

    @property
    def aimed(self) -> bool:
        """Return whether there's a knight to aim at."""
        return self.target is not None

    def power(self, tags: tuple[Any, ...]) -> float:
        """Return 1: nothing it has raises what's tagged (its tiers change its own numbers)."""
        del tags
        return 1.0

    def armed(self, load: Load, tags: tuple[Any, ...]) -> Launcher:
        """Return how it spits, loaded with ``load``."""
        stats = self.stats
        spits = Launcher(
            FIREBALL_SPEED, stats.damage, wait=stats.wait, range=stats.reach + FLIGHT,
            radius=FIREBALL_SIZE, pierce=stats.pierce - 1, count=stats.shots,
        )  # fmt: skip
        return load.on(spits, self.power(tags))

    def loose(self, action: Action[Any, Any]) -> None:
        """Spit fireballs, as ``action`` loads them, to meet its target where it'll be."""
        spits, stats = action.launcher(self), self.stats
        way = self.dragon.facing = self._leading(spits.speed)
        for n in range(spits.count):
            turned = _turned(way, (n - (spits.count - 1) / 2) * SPREAD)
            self.battle.fireballs.append(
                Fireball(
                    self.position + turned * 0.5,
                    turned * per_step(spits.speed),
                    spits.range,
                    spits.damage,
                    spits.pierce + 1,
                    stats.burst,
                    stats.burst_damage,
                    stats.hot,
                    self.dragon.number,
                    size=spits.radius,
                )
            )

    def _leading(self, speed: float) -> Vec:
        """Return the way to where its target will be when something at ``speed`` gets there."""
        target = self.target
        if target is None:
            return self.dragon.facing
        flight = (target.position - self.position).length / speed
        walked = target.rank.speed * target.pace * flight
        ahead = self.battle.track.at(target.distance + walked)
        return _towards(self.position, ahead, self.dragon.facing)

    def mark(self, look: Look, points: tuple[Vec, ...], size: float = 0.0) -> None:
        """Leave a flash for the eye."""
        self.battle.marks.append(Mark(look, points, size, made=self.battle.ticks))


class Breath(Action[Breather, str], ABC):
    """What a dragon does each time it's ready."""


class Chill(Breath):
    """Frost's: a chill on every knight near, slowing them."""

    def ready(self, by: Breather) -> bool:
        """Return whether any knight's near."""
        return bool(by.near)

    def land(self, by: Breather) -> None:
        """Sting them all, then slow (and freeze) those left."""
        stats = by.stats
        for foe in by.near:
            by.battle.strike(foe, stats.damage, by=by.dragon)
        for foe in by.near:  # (those left, after)
            foe.slow_down(stats.slow, steps(stats.slow_for))
            if stats.stun_for:
                foe.stun(steps(stats.stun_for))
        by.mark(Look.CHILL, (by.position,), stats.reach)


class Drop(Breath):
    """Moss's: brambles on the road in reach."""

    def ready(self, by: Breather) -> bool:
        """Return whether there's road in reach, and knights to come along it."""
        return bool(by.dragon.road) and not by.battle.horde.clear

    def land(self, by: Breather) -> None:
        """Drop its piles anywhere on that road, its oldest giving way."""
        battle, dragon, stats = by.battle, by.dragon, by.stats
        for _ in range(stats.piles):
            distance = battle.random.choice(dragon.road)
            mine = [pile for pile in battle.piles if pile.dragon == dragon.number]
            if len(mine) >= MOST_PILES:
                battle.piles.remove(mine[0])
            battle.piles.append(
                Pile(
                    distance,
                    battle.track.at(distance),
                    stats.thorns,
                    stats.damage,
                    stats.slow,
                    steps(stats.slow_for),
                    stats.lasting,
                    dragon=dragon.number,
                )
            )
        dragon.facing = _towards(dragon.position, battle.piles[-1].spot, dragon.facing)


class Cast(Breath):
    """Storm's: a bolt that leaps from knight to knight."""

    def ready(self, by: Breather) -> bool:
        """Return whether there's a knight to aim at."""
        return by.aimed

    def land(self, by: Breather) -> None:
        """Strike its target, and those the bolt leaps to."""
        target, stats = by.target, by.stats
        if target is None:
            return
        struck = chain(by.battle.horde, target, stats.leaps, LEAP)
        by.dragon.facing = by.way
        points = (by.position, *(foe.position for foe in struck))
        for foe in struck:
            if stats.stun_for:
                foe.stun(steps(stats.stun_for))
            by.battle.strike(foe, stats.damage, by=by.dragon)
        by.mark(Look.BOLT, points)


SPIT: Shoot[Breather, str] = Shoot(key="spit", name="Fireball")
"""Ember's: fireballs, at the knight it aims at."""
BREATHS: dict[str, Action[Breather, Any]] = {
    EMBER: SPIT,
    FROST: Chill(key="chill", name="Chill"),
    MOSS: Drop(key="drop", name="Brambles"),
    STORM: Cast(key="cast", name="Bolt"),
}
"""What each kind of dragon does (a hoard, nothing: it counts its coin)."""
