"""A dragon on the field: its kind, where it sits, what's been bought, and its aim (no toolkit).

Its stats are its kind's with the tiers bought (:meth:`~princesstower.dragons.Kind.stats`),
worked out again only when a tier is bought. ``wait`` counts the steps to its next
breath; ``facing`` is the way it last breathed, for the drawing; ``beaten`` counts
the knights' layers it has beaten, for its card. A moss dragon keeps the stretches
of road within its reach (:attr:`Dragon.road`), where it can drop brambles.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from arcadekit.entities import Entity
from arcadekit.vector import Vec
from defensekit.targeting import Aim
from defensekit.tiers import Levels
from defensekit.track import Track

from princesstower.dragons import MOSS, SIZE, Kind, Stats, sale_price

ROAD_STEP = 0.25
"""How finely, in units, the road within a moss dragon's reach is laid out."""


def road_within(track: Track, spot: Vec, reach: float) -> tuple[float, ...]:
    """Return the distances along ``track``, :data:`ROAD_STEP` apart, ``reach`` from ``spot``."""
    count = int(track.length / ROAD_STEP)
    found = (n * ROAD_STEP for n in range(count + 1))
    return tuple(d for d in found if (track.at(d) - spot).length <= reach)


@dataclass(eq=False)
class Dragon(Entity):
    """One dragon placed on the field."""

    kind: Kind
    position: Vec
    number: int  # in the order placed
    levels: Levels = ()
    aim: Aim = Aim.FIRST
    wait: int = 0  # steps to its next breath
    facing: Vec = field(default_factory=lambda: Vec(0.0, 1.0))
    beaten: int = 0
    road: tuple[float, ...] = ()
    stats: Stats = field(init=False)

    radius = SIZE

    def __post_init__(self) -> None:
        """Start with nothing bought, unless told otherwise."""
        if not self.levels:
            self.levels = self.kind.paths.start
        self.stats = self.kind.stats(self.levels)

    def settle(self, track: Track) -> None:
        """Note the road within its reach on ``track`` (a moss dragon drops brambles there)."""
        if self.kind.key == MOSS:
            self.road = road_within(track, self.position, self.stats.reach)

    def buy(self, path: int, track: Track) -> None:
        """Buy the next tier on ``path`` (its price is the caller's to take)."""
        self.levels = self.kind.paths.raised(self.levels, path)
        self.stats = self.kind.stats(self.levels)
        self.settle(track)

    @property
    def tiers(self) -> int:
        """Return how many tiers it has, all told."""
        return sum(self.levels)

    @property
    def worth(self) -> int:
        """Return what selling it brings back."""
        return sale_price(self.kind, self.levels)
