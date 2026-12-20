"""The thirty waves of rescuers, the same every game (no toolkit).

Each wave is a defensekit :class:`~defensekit.waves.Wave`: groups of one rank,
so many seconds apart, from so far into the wave. They are written out by hand,
weakest first, a new rank every few waves, so a player learns each in turn: the
squires at 3, knights at 5, troubadours in disguise at 8, cavaliers at 10, plate
at 12, the Baron at 18, the Duke at 24, and the Prince himself, last. Holding all
:data:`LAST` wins the game.
"""

from __future__ import annotations

from defensekit.waves import Group, Wave

from princesstower.knights import (
    BARON,
    CAVALIER,
    DUKE,
    KNIGHT,
    PAGE,
    PLATE,
    PRINCE,
    SQUIRE,
    TROUBADOUR,
)


def _wave(*groups: tuple[str, int, float, float]) -> Wave:
    return Wave(tuple(Group(rank, count, gap, start) for rank, count, gap, start in groups))


WAVES: tuple[Wave, ...] = (
    _wave((PAGE, 14, 1.2, 0)),
    _wave((PAGE, 24, 0.8, 0)),
    _wave((PAGE, 18, 0.8, 0), (SQUIRE, 5, 1.6, 6)),
    _wave((PAGE, 20, 0.6, 0), (SQUIRE, 12, 1.0, 4)),
    _wave((SQUIRE, 18, 0.7, 0), (KNIGHT, 4, 1.5, 8)),
    _wave((PAGE, 30, 0.3, 0), (KNIGHT, 10, 1.0, 6)),
    _wave((SQUIRE, 24, 0.5, 0), (KNIGHT, 14, 0.8, 5)),
    _wave((KNIGHT, 16, 0.7, 0), (TROUBADOUR, 4, 2.0, 6)),
    _wave((SQUIRE, 40, 0.25, 0), (TROUBADOUR, 8, 1.2, 4)),
    _wave((KNIGHT, 20, 0.5, 0), (CAVALIER, 4, 2.0, 8)),
    _wave((CAVALIER, 12, 1.0, 0), (TROUBADOUR, 10, 1.0, 3)),
    _wave((KNIGHT, 24, 0.4, 0), (PLATE, 3, 3.0, 6)),
    _wave((CAVALIER, 18, 0.6, 0), (PLATE, 5, 2.0, 4)),
    _wave((PAGE, 80, 0.12, 0), (KNIGHT, 30, 0.3, 4)),
    _wave((PLATE, 10, 1.2, 0), (TROUBADOUR, 16, 0.6, 2)),
    _wave((CAVALIER, 30, 0.4, 0), (PLATE, 8, 1.2, 6)),
    _wave((TROUBADOUR, 30, 0.4, 0), (CAVALIER, 20, 0.5, 4)),
    _wave((KNIGHT, 30, 0.4, 0), (BARON, 1, 1.0, 8)),
    _wave((PLATE, 18, 0.8, 0), (CAVALIER, 30, 0.35, 3)),
    _wave((CAVALIER, 50, 0.25, 0), (TROUBADOUR, 30, 0.3, 4)),
    _wave((BARON, 2, 6.0, 0), (PLATE, 16, 0.7, 4)),
    _wave((PLATE, 30, 0.5, 0), (TROUBADOUR, 40, 0.25, 2)),
    _wave((CAVALIER, 80, 0.15, 0), (BARON, 2, 4.0, 6)),
    _wave((KNIGHT, 60, 0.2, 0), (DUKE, 1, 1.0, 6)),
    _wave((BARON, 4, 3.0, 0), (PLATE, 30, 0.4, 2)),
    _wave((TROUBADOUR, 80, 0.15, 0), (PLATE, 30, 0.4, 3), (BARON, 2, 4.0, 8)),
    _wave((DUKE, 2, 8.0, 0), (CAVALIER, 60, 0.2, 2)),
    _wave((BARON, 8, 1.5, 0), (PLATE, 50, 0.25, 2)),
    _wave((DUKE, 3, 5.0, 0), (BARON, 6, 2.0, 4), (TROUBADOUR, 60, 0.2, 1)),
    _wave((PRINCE, 1, 1.0, 0), (PLATE, 40, 0.4, 6), (BARON, 4, 3.0, 12)),
)
"""Every wave, in the order they come."""
LAST = len(WAVES)
"""Hold this many waves, and the knights give up."""


def wave(number: int) -> Wave:
    """Return wave ``number`` (counted from 1; past the last, the last again)."""
    return WAVES[min(max(number, 1), LAST) - 1]
