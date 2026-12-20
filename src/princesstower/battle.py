"""The fight on the field, step by step: the knights walk, the dragons breathe (no toolkit).

A :class:`Battle` holds the horde of knights on the road (defensekit's
:class:`~defensekit.foes.Horde`), the dragons placed, and what they've breathed:
fireballs in flight, brambles on the road, and marks for the eye
(:mod:`princesstower.missiles`). :meth:`Battle.step` moves it all on a step and
returns the knights who reached the tower; the coin and the layers beaten since
the game last asked are kept until :meth:`Battle.takings` hands them over.

Dragons breathe only while a wave is on (``fighting``), each when it's ready
again, at the knight its aim picks (defensekit's
:func:`~defensekit.targeting.pick`); one with no knight in reach looks again a
moment later. Fire does nothing to plate but White heat's; only keen eyes (Ember's
Keen eyes, every Storm) aim at a troubadour, though a chill, a burst or a thorn
harms one all the same. A knight beaten near a Hoard with Glint pays double.
"""

from __future__ import annotations

import math
import random

from arcadekit.core import per_step, steps
from arcadekit.vector import Vec
from defensekit.foes import Foe, Horde
from defensekit.targeting import chain, pick
from defensekit.track import Track

from princesstower.dragon import Dragon
from princesstower.dragons import EMBER, FROST, MOSS, STORM
from princesstower.knights import DISGUISED, FIREPROOF, LADDER
from princesstower.missiles import (
    FIREBALL_SIZE,
    FIREBALL_SPEED,
    PILE_REACH,
    Fireball,
    Look,
    Mark,
    Pile,
)

LOOK_AGAIN = 6  # steps a dragon with no knight in reach waits before looking again
SPREAD = 0.22  # radians between twin fireballs
LEAP = 1.9  # how far a bolt leaps from knight to knight
MOST_PILES = 8  # a moss dragon's piles on the road at once
FLIGHT = 1.5  # how much farther than its reach a fireball flies
ROAR_STUN = steps(2.0)

Area = tuple[float, float, float, float]


def _towards(here: Vec, there: Vec, old: Vec) -> Vec:
    """Return the way from ``here`` to ``there`` (``old``, if they're the same spot)."""
    way = (there - here).normalised()
    return old if way == Vec() else way


def _turned(way: Vec, angle: float) -> Vec:
    cos, sin = math.cos(angle), math.sin(angle)
    return Vec(way.x * cos - way.y * sin, way.x * sin + way.y * cos)


class Battle:
    """The knights on ``track``, the dragons on the field, and everything they breathe."""

    def __init__(self, track: Track, field: Area, rng: random.Random) -> None:
        """Start with an empty road on ``field``, the game's ``rng`` for what's left to chance."""
        self.horde = Horde(track, LADDER)
        self.field = field
        self.random = rng
        self.dragons: list[Dragon] = []
        self.fireballs: list[Fireball] = []
        self.piles: list[Pile] = []
        self.marks: list[Mark] = []
        self.ticks = 0
        self._coin = 0
        self._layers = 0

    @property
    def track(self) -> Track:
        """Return the road."""
        return self.horde.track

    def add(self, dragon: Dragon) -> None:
        """Put ``dragon`` on the field."""
        dragon.settle(self.track)
        self.dragons.append(dragon)

    def remove(self, dragon: Dragon) -> None:
        """Take ``dragon`` off the field, with its brambles."""
        self.dragons.remove(dragon)
        self.piles = [pile for pile in self.piles if pile.dragon != dragon.number]

    def takings(self) -> tuple[int, int]:
        """Return the coin earned and the layers beaten since the last time, and start again."""
        taken = self._coin, self._layers
        self._coin = self._layers = 0
        return taken

    # ----- a step -----

    def step(self, *, fighting: bool) -> list[Foe]:
        """Move it all on a step (the dragons breathe if ``fighting``); return who got through."""
        self.ticks += 1
        through = self.horde.step()
        if fighting:
            for dragon in self.dragons:
                self._ready(dragon)
        self._fly()
        self._prick()
        if self.marks:
            self.marks = [mark for mark in self.marks if self.ticks - mark.made < mark.life]
        return through

    def calm(self) -> None:
        """Clear the air and the road once a wave is held: no fireball or bramble stays."""
        self.fireballs.clear()
        self.piles.clear()

    def strike(
        self, foe: Foe, damage: int, *, by: Dragon | None = None, fire: bool = False,
        hot: bool = False,
    ) -> int:  # fmt: skip
        """Hit ``foe`` for ``damage`` (``fire``: not plate, unless ``hot``); return layers beat."""
        if damage <= 0 or (fire and foe.has(FIREPROOF) and not hot):
            return 0
        spot = foe.spot
        beaten = self.horde.hit(foe, damage).beaten
        if beaten:
            self._coin += beaten * (2 if self._glinted(spot) else 1)
            self._layers += beaten
            if by is not None:
                by.beaten += beaten
        return beaten

    def roar(self, at: Vec) -> None:
        """The old dragon roars: every knight stands stunned a while, and loses a layer."""
        for foe in list(self.horde.foes):
            self.strike(foe, 1)
        for foe in self.horde.foes:  # (after: those a layer came off are new)
            foe.stun(ROAR_STUN)
        self.marks.append(Mark(Look.ROAR, (at,), 30.0, steps(0.8), self.ticks))

    def _glinted(self, spot: Vec) -> bool:
        return any(
            dragon.stats.glint and (spot - dragon.spot).length <= dragon.stats.reach
            for dragon in self.dragons
        )

    # ----- the dragons -----

    def _ready(self, dragon: Dragon) -> None:
        if dragon.wait > 0:
            dragon.wait -= 1
            return
        breathed = self._breathe(dragon)
        dragon.wait = steps(dragon.stats.wait) if breathed else LOOK_AGAIN

    def _breathe(self, dragon: Dragon) -> bool:
        key = dragon.kind.key
        if key == EMBER:
            return self._spit(dragon)
        if key == FROST:
            return self._chill(dragon)
        if key == MOSS:
            return self._drop(dragon)
        if key == STORM:
            return self._cast(dragon)
        return False  # a hoard breathes no fire: it counts its coin

    def _target(self, dragon: Dragon) -> Foe | None:
        stats = dragon.stats
        if stats.keen:
            return pick(self.horde, dragon.spot, stats.reach, dragon.aim)
        sees = lambda foe: not foe.has(DISGUISED)
        return pick(self.horde, dragon.spot, stats.reach, dragon.aim, sees)

    def _spit(self, dragon: Dragon) -> bool:
        target = self._target(dragon)
        if target is None:
            return False
        stats = dragon.stats
        flight = (target.spot - dragon.spot).length / FIREBALL_SPEED
        pace = 0.0 if target.stunned else target.rank.speed * (target.slow if target.slowed else 1)
        ahead = self.track.at(target.distance + pace * flight)
        way = _towards(dragon.spot, ahead, dragon.facing)
        dragon.facing = way
        for n in range(stats.shots):
            turned = _turned(way, (n - (stats.shots - 1) / 2) * SPREAD)
            self.fireballs.append(
                Fireball(
                    dragon.spot + turned * 0.5,
                    turned * per_step(FIREBALL_SPEED),
                    stats.reach + FLIGHT,
                    stats.damage,
                    stats.pierce,
                    stats.burst,
                    stats.burst_damage,
                    stats.hot,
                    dragon.number,
                )
            )
        return True

    def _chill(self, dragon: Dragon) -> bool:
        stats = dragon.stats
        near = self.horde.within(dragon.spot, stats.reach)
        if not near:
            return False
        for foe in near:
            self.strike(foe, stats.damage, by=dragon)
        for foe in self.horde.within(dragon.spot, stats.reach):  # (those left, after)
            foe.slow_down(stats.slow, steps(stats.slow_for))
            if stats.stun_for:
                foe.stun(steps(stats.stun_for))
        self.marks.append(Mark(Look.CHILL, (dragon.spot,), stats.reach, made=self.ticks))
        return True

    def _drop(self, dragon: Dragon) -> bool:
        stats = dragon.stats
        if not dragon.road or self.horde.clear:
            return False
        for _ in range(stats.piles):
            distance = self.random.choice(dragon.road)
            mine = [pile for pile in self.piles if pile.dragon == dragon.number]
            if len(mine) >= MOST_PILES:
                self.piles.remove(mine[0])
            self.piles.append(
                Pile(
                    distance,
                    self.track.at(distance),
                    stats.thorns,
                    stats.damage,
                    stats.slow,
                    steps(stats.slow_for),
                    stats.lasting,
                    dragon=dragon.number,
                )
            )
        dragon.facing = _towards(dragon.spot, self.piles[-1].spot, dragon.facing)
        return True

    def _cast(self, dragon: Dragon) -> bool:
        target = self._target(dragon)
        if target is None:
            return False
        stats = dragon.stats
        struck = chain(self.horde, target, stats.leaps, LEAP)
        dragon.facing = _towards(dragon.spot, target.spot, dragon.facing)
        points = (dragon.spot, *(foe.spot for foe in struck))
        for foe in struck:
            if stats.stun_for:
                foe.stun(steps(stats.stun_for))
            self.strike(foe, stats.damage, by=dragon)
        self.marks.append(Mark(Look.BOLT, points, made=self.ticks))
        return True

    # ----- fireballs and brambles -----

    def _fly(self) -> None:
        left, top, right, bottom = self.field
        flown = []
        for ball in self.fireballs:
            ball.spot = ball.spot + ball.velocity
            ball.left -= ball.velocity.length
            spot = ball.spot
            if (
                ball.left <= 0
                or not (left <= spot.x <= right and top <= spot.y <= bottom)
                or self._burn(ball)
            ):
                flown.append(ball)
        if flown:
            self.fireballs = [ball for ball in self.fireballs if ball not in flown]

    def _burn(self, ball: Fireball) -> bool:
        """Burn the knights ``ball`` meets this step; return whether it's spent."""
        reach = FIREBALL_SIZE * FIREBALL_SIZE
        by = next((d for d in self.dragons if d.number == ball.dragon), None)
        for foe in list(self.horde.foes):
            if foe.number in ball.burnt:
                continue
            dx, dy = foe.spot.x - ball.spot.x, foe.spot.y - ball.spot.y
            if dx * dx + dy * dy > reach:
                continue
            ball.burnt.add(foe.number)
            self.strike(foe, ball.damage, by=by, fire=True, hot=ball.hot)
            if ball.burst:
                for near in self.horde.within(ball.spot, ball.burst / 2):
                    self.strike(near, ball.burst_damage, by=by, fire=True, hot=ball.hot)
                self.marks.append(Mark(Look.BURST, (ball.spot,), ball.burst, made=self.ticks))
            ball.pierce -= 1
            if ball.pierce <= 0:
                return True
        return False

    def _prick(self) -> None:
        spent = []
        for pile in self.piles:
            if not pile.lasting:
                pile.life -= 1
                if pile.life <= 0:
                    spent.append(pile)
                    continue
            if self._thorns(pile):
                spent.append(pile)
        if spent:
            self.piles = [pile for pile in self.piles if pile not in spent]

    def _thorns(self, pile: Pile) -> bool:
        """Prick the knights walking over ``pile`` this step; return whether it's spent."""
        by = None
        for foe in list(self.horde.foes):
            if foe.number in pile.pricked or abs(foe.distance - pile.distance) > PILE_REACH:
                continue
            pile.pricked.add(foe.number)
            if pile.slow_for:
                foe.slow_down(pile.slow, pile.slow_for)
            if by is None:
                by = next((d for d in self.dragons if d.number == pile.dragon), None)
            self.strike(foe, pile.damage, by=by)
            pile.thorns -= 1
            if pile.thorns <= 0:
                return True
        return False
