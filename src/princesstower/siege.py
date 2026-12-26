"""The game: thirty waves of knights against the princess's dragons (no toolkit).

A :class:`Siege` is defensekit's :class:`~defensekit.playing.DefenceGame` of all that's
described here: the knights (:mod:`princesstower.knights`) in their waves
(:mod:`princesstower.waves`), the dragons (:mod:`princesstower.dragons`) that the
princess's level has hatched, and the old dragon's roar, on one of the grounds (its
variant), as hard as is picked (:data:`CHALLENGES`, its mode). It's wide for a computer, or
upright for a phone.

The lives are the princess's patience: a knight who reaches the door costs a point for each
of its layers, and with none left she's rescued. Hold all thirty waves and they give up.
"""

from __future__ import annotations

from defensekit.challenge import Challenge, challenge_of
from defensekit.defence import Setup
from defensekit.frame import Shows, upright, wide
from defensekit.playing import DefenceGame
from defensekit.stats import Stats

from princesstower.dragons import KINDS, ROAR
from princesstower.drawing.look import TowerLook
from princesstower.grounds import ACROSS, DOWN, KEEP_ROOM, ROAD, ground_of
from princesstower.knights import LADDER
from princesstower.princess import Princess, roar_seconds, start_coin
from princesstower.waves import WAVES
from princesstower.words import LABELS, says

PATIENCE = 100
WAVE_PAY = 100  # for a wave held, and a coin more for each wave there's been
MOST_INTEREST = 120  # a wave, from every Hoard
WAVE_SCORE = 25
PATIENCE_SCORE = 10  # for each point left, when it's won

NORMAL = Challenge("", "Normal")
HARD = Challenge("hard", "Hard", pace=1.25, coin=0.75)
CHALLENGES = (NORMAL, HARD)
"""How hard it can be: Hard has faster knights and less coin."""

SHOWS = Shows(kinds=len(KINDS))
WIDE = wide(ACROSS, DOWN, SHOWS)
UPRIGHT = upright(ACROSS, DOWN, SHOWS)


def setup_for(princess: Princess, challenge: Challenge = NORMAL) -> Setup:
    """Return all a game's made of, for ``princess`` at her level, as hard as ``challenge``."""
    setup = Setup(
        LADDER,
        WAVES,
        KINDS,
        level=princess.level,
        coin=start_coin(princess),
        lives=PATIENCE,
        pay=WAVE_PAY,
        most_interest=MOST_INTEREST,
        wave_score=WAVE_SCORE,
        life_score=PATIENCE_SCORE,
        power=ROAR,
        recharge=roar_seconds(princess),
        says=says,
    )
    return challenge.of(setup)


class Siege(DefenceGame[Stats]):
    """One game, from ``seed``, on ``ground``, for ``princess``; ``upright`` on a phone.

    ``ground`` and ``challenge`` are keys; any other is the first of its kind.
    """

    def __init__(
        self, seed: int, ground: str = "", princess: Princess | None = None, *,
        upright: bool = False, challenge: str = "",
    ) -> None:  # fmt: skip
        """Lay out the grounds, with an empty roost and the coin to start."""
        self.princess = princess or Princess()
        self.ground = ground_of(ground)
        self.challenge = challenge_of(CHALLENGES, challenge)
        frame = UPRIGHT if upright else WIDE
        field = frame.laid(self.ground.road, ROAD, KEEP_ROOM)
        super().__init__(
            seed,
            setup_for(self.princess, self.challenge),
            frame,
            field,
            look=TowerLook(),
            labels=LABELS,
        )
