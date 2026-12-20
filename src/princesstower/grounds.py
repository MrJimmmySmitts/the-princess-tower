"""The tower's grounds: the three roads the knights take to it (no toolkit).

Each is a game's variant. Its road is drawn on a field :data:`ACROSS` by
:data:`DOWN` units, laid out wide; upright on a phone it's the same road with
across and down swapped (:meth:`~defensekit.track.Track.transposed`), so it fills
the screen either way. The road ends at the tower's door. The Moat is the longest
way round, so the gentlest; the Switchback the shortest, and the hardest.
"""

from __future__ import annotations

from dataclasses import dataclass

from arcadekit.vector import Vec
from defensekit.track import Track

ACROSS = 24.0
DOWN = 16.0
ROAD = 1.2
"""How wide the road is."""


@dataclass(frozen=True)
class Ground:
    """One of the grounds: its key, its name, a line about it, and its road (laid out wide)."""

    key: str
    name: str
    words: str
    road: Track

    def laid(self, origin: Vec, *, upright: bool = False) -> Track:
        """Return the road where the field is drawn (from ``origin``), upright or wide."""
        road = self.road.transposed() if upright else self.road
        return road.moved(origin)


MOAT = Ground(
    "moat",
    "The Moat",
    "The long way round. Knights rarely think it through.",
    Track.of([(0, 2), (22, 2), (22, 14), (2, 14), (2, 6), (18, 6), (18, 10), (8.5, 10)]),
)
GARDEN = Ground(
    "garden",
    "The Rose Garden",
    "Through the roses, and they will trample them.",
    Track.of([(0, 3), (19, 3), (19, 8), (5, 8), (5, 13), (20.5, 13)]),
)
SWITCHBACK = Ground(
    "switchback",
    "The Switchback",
    "Short, steep, and straight to the door.",
    Track.of([(0, 8), (7, 8), (7, 2.5), (15, 2.5), (15, 13), (21, 13)]),
)
GROUNDS = (MOAT, GARDEN, SWITCHBACK)
"""Every ground, gentlest first."""
BY_KEY = {ground.key: ground for ground in GROUNDS}
VARIANTS = tuple((ground.key, ground.name) for ground in GROUNDS)
"""(key, name) for each ground: the game's variants."""


def ground_of(key: str) -> Ground:
    """Return the ground called ``key`` (the first, for any other)."""
    return BY_KEY.get(key, GROUNDS[0])
