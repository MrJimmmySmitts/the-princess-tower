"""Who's in the tower: the :class:`Princess` and what her level brings (no toolkit).

The level only helps. It hatches dragons (Storm at :data:`~princesstower.dragons.KINDS`'
level 3, Hoard at 5), starts her with a little more coin (:func:`start_coin`), and
from :data:`QUICK_ROAR_AT` her own dragon, the old one curled round the tower,
roars again sooner (:func:`roar_seconds`). On its own the game raises it from the
waves held (:mod:`princesstower.keeper`); an app may bring its own instead (such
as a character's level).
"""

from __future__ import annotations

from dataclasses import dataclass

from princesstower.dragons import KINDS, Kind

START_COIN = 650
COIN_A_LEVEL = 25
MOST_EXTRA_LEVELS = 10  # past level 11, no more coin
ROAR_SECONDS = 45.0
QUICK_ROAR_SECONDS = 32.0
QUICK_ROAR_AT = 7


@dataclass(frozen=True)
class Princess:
    """The princess's level."""

    level: int = 1

    def hatched(self, kind: Kind) -> bool:
        """Return whether a dragon of ``kind`` has hatched for her yet."""
        return self.level >= kind.level

    @property
    def roost(self) -> tuple[Kind, ...]:
        """Return the kinds of dragon she can place."""
        return tuple(kind for kind in KINDS if self.hatched(kind))


def start_coin(princess: Princess) -> int:
    """Return the coin a game starts with: a little more each level, up to a point."""
    extra = min(max(princess.level - 1, 0), MOST_EXTRA_LEVELS)
    return START_COIN + COIN_A_LEVEL * extra


def roar_seconds(princess: Princess) -> float:
    """Return how many seconds of a wave her dragon takes to get its breath back."""
    return QUICK_ROAR_SECONDS if princess.level >= QUICK_ROAR_AT else ROAR_SECONDS
