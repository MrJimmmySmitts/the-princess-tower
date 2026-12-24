"""The fight on the field, step by step: the knights walk, the dragons breathe (no toolkit).

A :class:`Battle` holds the horde of knights on the road (defensekit's
:class:`~defensekit.foes.Horde`), the dragons placed, and what they've breathed:
fireballs in flight, brambles on the road, and marks for the eye
(:mod:`princesstower.missiles`). :meth:`Battle.step` moves it all on a step and
returns the knights who reached the tower; the coin and the layers beaten since
the game last asked are kept until :meth:`Battle.takings` hands them over.

Dragons breathe only while a wave is on (``fighting``), each when it's ready
again (:mod:`princesstower.breaths` is what each does); one with nothing to breathe at
looks again a moment later. Fire does nothing to plate but White heat's; only keen eyes (Ember's
Keen eyes, every Storm) aim at a troubadour, though a chill, a burst or a thorn
harms one all the same. A knight beaten near a Hoard with Glint pays double.
"""

from __future__ import annotations

import random

from arcadekit.core import steps
from arcadekit.vector import Vec
from defensekit.foes import Foe, Horde
from defensekit.track import Track

from princesstower.breaths import BREATHS, Breather
from princesstower.dragon import Dragon
from princesstower.knights import FIREPROOF, LADDER
from princesstower.missiles import (
    PILE_REACH,
    Fireball,
    Look,
    Mark,
    Pile,
)

LOOK_AGAIN = 6  # steps a dragon with no knight in reach waits before looking again
ROAR_STUN = steps(2.0)

Area = tuple[float, float, float, float]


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
        spot = foe.position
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
            dragon.stats.glint and (spot - dragon.position).length <= dragon.stats.reach
            for dragon in self.dragons
        )

    # ----- the dragons -----

    def _ready(self, dragon: Dragon) -> None:
        if dragon.wait > 0:
            dragon.wait -= 1
            return
        breath = BREATHS.get(dragon.kind.key)
        by = Breather(self, dragon)
        if breath is None or not breath.ready(by):
            dragon.wait = LOOK_AGAIN
            return
        breath.land(by)
        dragon.wait = steps(breath.launcher(by).wait)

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
        reach = ball.size * ball.size
        by = next((d for d in self.dragons if d.number == ball.dragon), None)
        for foe in list(self.horde.foes):
            if foe.number in ball.burnt:
                continue
            dx, dy = foe.position.x - ball.spot.x, foe.position.y - ball.spot.y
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
