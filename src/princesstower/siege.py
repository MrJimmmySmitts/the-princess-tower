"""The game: thirty waves of knights against the princess's dragons (no toolkit).

A :class:`Siege` is an arcadekit game on one of the grounds (its variant), laid
out wide or upright (:mod:`princesstower.layout`). It waits, ready, while the
first dragons are placed; the first wave starts it. Between waves the clock runs
on but nothing comes until the next is sent (or comes by itself, with **Auto**).

Each layer of a knight beaten is a coin and a point; a held wave pays
:data:`WAVE_PAY` and its number more, and scores :data:`WAVE_SCORE`. A knight who
reaches the door costs a point of patience for each of its layers; with none left
she's rescued, and the game is over. Hold all thirty and the knights give up, and
the patience left scores ten a point. What the player clicks is
:mod:`princesstower.orders`'.
"""

from __future__ import annotations

from arcadekit.core import ArcadeGame, Control, steps
from arcadekit.vector import Vec
from defensekit.waves import Spawner

from princesstower import orders
from princesstower.battle import Battle
from princesstower.dragon import Dragon
from princesstower.dragons import Kind
from princesstower.grounds import Ground, ground_of
from princesstower.knights import LADDER
from princesstower.layout import Layout, layout_for
from princesstower.princess import Princess, roar_seconds, start_coin
from princesstower.waves import LAST, wave
from princesstower.words import LEAK, SHOWN_LEAKS, ending, wave_line

PATIENCE = 100
WAVE_PAY = 100
WAVE_SCORE = 25
PATIENCE_SCORE = 10  # for each point left, when it's won
INTEREST = 0.05
MOST_INTEREST = 120
SAID = steps(3.0)  # how long a line stays up
AUTO_WAIT = steps(1.5)  # between a wave held and the next, with Auto on


class Siege(ArcadeGame):
    """One game, from ``seed``, on ``ground`` (a key), for ``princess``; ``upright`` on a phone."""

    def __init__(
        self, seed: int, ground: str = "", princess: Princess | None = None, *,
        upright: bool = False,
    ) -> None:  # fmt: skip
        """Lay out the grounds, with an empty roost and the coin to start."""
        super().__init__(seed)
        self.princess = princess or Princess()
        self.ground: Ground = ground_of(ground)
        self.layout: Layout = layout_for(upright=upright)
        self.width, self.height = self.layout.screen.width, self.layout.screen.height
        road = self.ground.laid(self.layout.origin, upright=upright)
        self.battle = Battle(road, self.layout.area, self.random)
        self.coin = start_coin(self.princess)
        self.patience = PATIENCE
        self.wave = 0  # the wave on, or the last one held
        self.spawner: Spawner | None = None  # the wave coming in (None: between waves)
        self.fast = False
        self.auto = False
        self.roar_charge = 0
        self.roar_full = steps(roar_seconds(self.princess))
        self.placing: Kind | None = None  # the kind of dragon picked, to place
        self.ghost: Vec | None = None  # where it would go (the mouse, or a first tap)
        self.picked: Dragon | None = None  # the dragon on the field picked, for its card
        self.selling = 0  # steps left to tap Sell again to sell it
        self.said = ""
        self.said_left = 0
        self.leaks = 0
        self.waiting = 0  # steps until the next wave comes by itself, with Auto
        self.placed = 0

    # ----- what the screens read -----

    @property
    def fighting(self) -> bool:
        """Return whether a wave is on."""
        return self.spawner is not None

    @property
    def roar_ready(self) -> bool:
        """Return whether the old dragon can roar."""
        return self.roar_charge >= self.roar_full

    @property
    def tower(self) -> Vec:
        """Return the tower's door, where the road ends."""
        return self.battle.track.end

    def words(self) -> str:
        """Return what the princess is saying (``""``: nothing just now)."""
        return self.said if self.said_left > 0 else ""

    def say(self, words: str) -> None:
        """Have the princess say ``words`` for a moment."""
        self.said, self.said_left = words, SAID

    # ----- waves -----

    def send(self) -> None:
        """Send the next wave (starting the game, if it's waiting), unless one is on."""
        if self.over or self.fighting:
            return
        self.start()
        self.wave += 1
        self.spawner = Spawner(wave(self.wave))
        self.waiting = 0
        self.say(wave_line(self.wave))

    def _wave_held(self) -> None:
        """The wave is held: pay for it, and see whether it was the last."""
        self.spawner = None
        self.battle.calm()
        hoards = [dragon.stats for dragon in self.battle.dragons]
        pay = WAVE_PAY + self.wave + sum(stats.gold for stats in hoards)
        if any(stats.interest for stats in hoards):
            pay += min(int(self.coin * INTEREST), MOST_INTEREST)
        self.coin += pay
        self.patience = min(self.patience + sum(stats.tithe for stats in hoards), PATIENCE)
        self.score += WAVE_SCORE
        if self.wave >= LAST:
            self.won = True
            self.score += self.patience * PATIENCE_SCORE
            self.say(ending(won=True, wave=self.wave))
            self.end()
            return
        if self.auto:
            self.waiting = AUTO_WAIT

    def roar(self) -> None:
        """Have the old dragon roar, if she has her breath back and there's anyone to roar at."""
        if not self.roar_ready or not self.fighting:
            return
        self.battle.roar(self.tower)
        self.roar_charge = 0

    # ----- each step -----

    def update(self) -> None:
        """Move the game on a step (two, while it's fast)."""
        for _ in range(2 if self.fast else 1):
            if not self.over:
                self._tick()

    def _tick(self) -> None:
        if self.said_left:
            self.said_left -= 1
        if self.selling:
            self.selling -= 1
        if self.spawner is not None:
            for rank in self.spawner.step():
                self.battle.horde.add(rank)
            self.roar_charge = min(self.roar_charge + 1, self.roar_full)
        through = self.battle.step(fighting=self.fighting)
        coin, layers = self.battle.takings()
        self.coin += coin
        self.score += layers
        if through:
            self._let_through(sum(LADDER.harm(foe.key) for foe in through))
            if self.over:
                return
        if self.spawner is not None and self.spawner.done and self.battle.horde.clear:
            self._wave_held()
        elif self.waiting:
            self.waiting -= 1
            if not self.waiting:
                self.send()

    def _let_through(self, harm: int) -> None:
        self.patience = max(self.patience - harm, 0)
        if self.patience == 0:
            self.say(ending(won=False, wave=self.wave))
            self.end()
        elif self.leaks < SHOWN_LEAKS:
            self.leaks += 1
            self.say(LEAK)

    # ----- what the player does -----

    def pressed(self, control: Control) -> None:
        """React to a key."""
        orders.key(self, control)

    def pointed(self, x: float, y: float, *, alt: bool) -> None:
        """React to a click or a tap at (``x``, ``y``); ``alt`` lets go of what's picked."""
        orders.point(self, Vec(x, y), alt=alt)

    def aimed(self, x: float, y: float) -> None:
        """Follow the mouse with the dragon being placed (on the computer)."""
        orders.hover(self, Vec(x, y))
