"""What the dragons leave in the air and on the road: fireballs, brambles and marks (no toolkit).

A :class:`Fireball` flies straight, burning the knights it meets until it has gone
through its ``pierce`` of them or flown its range. A :class:`Pile` of brambles
lies on the road, pricking each knight that walks over it, a thorn each, until
its thorns are gone or it withers. A :class:`Mark` is only for the eye: a bolt's
path, a chill's ring, a burst, the old dragon's roar, fading over a few steps.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from arcadekit.core import steps
from arcadekit.vector import Vec

FIREBALL_SPEED = 14.0  # units a second
FIREBALL_SIZE = 0.5  # how near a knight it must pass to burn it
PILE_LIFE = steps(20.0)
PILE_REACH = 0.4  # how near along the road a knight must be to be pricked
MARK_LIFE = steps(0.25)


@dataclass(eq=False)
class Fireball:
    """A fireball in flight."""

    spot: Vec
    velocity: Vec  # units a step
    left: float  # how much farther it flies, in units
    damage: int
    pierce: int
    burst: float = 0.0
    burst_damage: int = 0
    hot: bool = False
    dragon: int = 0  # the number of the dragon that spat it
    burnt: set[int] = field(default_factory=set)  # the knights it has burnt already
    size: float = FIREBALL_SIZE  # how near a knight it must pass


@dataclass(eq=False)
class Pile:
    """Brambles on the road, ``distance`` along it."""

    distance: float
    spot: Vec
    thorns: int
    damage: int
    slow: float = 1.0
    slow_for: int = 0  # steps
    lasting: bool = False
    life: int = PILE_LIFE
    dragon: int = 0
    pricked: set[int] = field(default_factory=set)


class Look(Enum):
    """What a mark shows."""

    BOLT = "bolt"
    CHILL = "chill"
    BURST = "burst"
    ROAR = "roar"


@dataclass(frozen=True)
class Mark:
    """A flash for the eye: its look, the points it's drawn through, a size, and its life."""

    look: Look
    points: tuple[Vec, ...]
    size: float = 0.0
    life: int = MARK_LIFE
    made: int = 0  # the step it was made

    def age(self, now: int) -> float:
        """Return how far through its life it is at step ``now``, 0 to 1."""
        return min(max((now - self.made) / self.life, 0.0), 1.0) if self.life else 1.0
