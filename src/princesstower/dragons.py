"""The roost: the five baby dragons, what each does, and their upgrades (no toolkit).

A dragon's :class:`Kind` is what it costs, the princess's level it hatches at, what
it does at first (its :class:`Stats`) and two upgrade paths (defensekit's
:class:`~defensekit.tiers.Paths`): either may take one tier, but only one goes
further. Each tier changes the stats (:data:`Change`); :meth:`Kind.stats` applies
the tiers bought, the first path's then the second's.

- **Ember** spits fireballs at one knight; plate shrugs them off until White heat.
- **Frost** breathes a chill on every knight near it, slowing them.
- **Moss** drops brambles on the road: each thorn pricks the next knight over it.
- **Storm** casts a bolt that leaps from knight to knight; it sees through disguises.
- **Hoard** fights no one: it brings coin after each wave.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

from defensekit.tiers import Levels, Paths, Tier

EMBER = "ember"
FROST = "frost"
MOSS = "moss"
STORM = "storm"
HOARD = "hoard"

SIZE = 0.6
AIMED = frozenset({EMBER, STORM})
"""The kinds that aim at one knight (the others breathe round them, or don't fight)."""
"""A dragon's radius, in units: how much room it takes on the field."""


@dataclass(frozen=True)
class Stats:
    """What a dragon does, as bought so far. Times are seconds; reaches, units."""

    reach: float
    wait: float = 1.0  # between breaths
    damage: int = 1
    pierce: int = 1  # knights one fireball goes through
    shots: int = 1  # fireballs at once
    burst: float = 0.0  # a fireball's blast, across (0: none)
    burst_damage: int = 0
    hot: bool = False  # its fire harms plate
    keen: bool = False  # it sees troubadours
    slow: float = 1.0  # the share of their speed it leaves knights (1: none)
    slow_for: float = 0.0
    stun_for: float = 0.0
    thorns: int = 0  # in each pile of brambles
    piles: int = 1  # dropped at once
    lasting: bool = False  # its brambles last the wave
    leaps: int = 0  # a bolt's leaps after the first knight
    gold: int = 0  # coin after each wave
    interest: bool = False  # a share of the coin kept, after each wave
    glint: bool = False  # knights beaten within its reach pay double
    tithe: int = 0  # patience after each wave


Change = Callable[[Stats], Stats]
"""What one tier does to a dragon's stats."""


def _quicker(share: float) -> Change:
    return lambda stats: replace(stats, wait=stats.wait * share)


def _further(by: float) -> Change:
    return lambda stats: replace(stats, reach=stats.reach + by)


@dataclass(frozen=True)
class Kind:
    """One kind of dragon: its name, price, the level it hatches at, and its paths."""

    key: str
    name: str
    cost: int
    level: int
    words: str
    base: Stats
    paths: Paths
    changes: tuple[tuple[Change, ...], ...]

    def stats(self, levels: Levels) -> Stats:
        """Return what a dragon of this kind does with the tiers ``levels`` bought."""
        stats = self.base
        for path, level in enumerate(levels):
            for change in self.changes[path][:level]:
                stats = change(stats)
        return stats


def _paths(*paths: tuple[Tier, ...]) -> Paths:
    return Paths(paths, open=1, deep=1)


KINDS: tuple[Kind, ...] = (
    Kind(
        EMBER,
        "Ember",
        200,
        1,
        "Spits fireballs at one knight. Plate shrugs them off.",
        Stats(reach=3.6, wait=0.6),
        _paths(
            (Tier("Quick spit", 140, "Spits faster"),
             Tier("Twin flame", 320, "Two fireballs at once"),
             Tier("Wildfire", 1100, "Much faster, through three knights")),
            (Tier("Keen eyes", 120, "Further, and sees troubadours"),
             Tier("Burst", 420, "Fireballs burst on a hit"),
             Tier("White heat", 1500, "Bigger, hotter bursts that melt plate")),
        ),
        (
            (_quicker(0.7), lambda s: replace(s, shots=2),
             lambda s: replace(s, wait=s.wait * 0.55, pierce=s.pierce + 2)),
            (lambda s: replace(s, reach=s.reach + 1.0, keen=True),
             lambda s: replace(s, burst=1.0, burst_damage=1),
             lambda s: replace(s, burst=1.6, burst_damage=2, damage=2, hot=True)),
        ),
    ),
    Kind(
        FROST,
        "Frost",
        300,
        1,
        "Breathes a chill on every knight near it, slowing them all.",
        Stats(reach=2.3, wait=1.3, damage=0, slow=0.55, slow_for=1.4),
        _paths(
            (Tier("Deep chill", 150, "Slows them more"),
             Tier("Hoarfrost", 380, "The chill stings"),
             Tier("Deep freeze", 1300, "Freezes them solid for a moment")),
            (Tier("Wide breath", 160, "Breathes further"),
             Tier("Long frost", 260, "The chill lasts"),
             Tier("Blizzard", 1000, "Further still, and often")),
        ),
        (
            (lambda s: replace(s, slow=0.4), lambda s: replace(s, damage=1),
             lambda s: replace(s, stun_for=0.9, damage=2)),
            (_further(0.9), lambda s: replace(s, slow_for=3.0),
             lambda s: replace(s, reach=s.reach + 1.2, wait=s.wait * 0.6)),
        ),
    ),
    Kind(
        MOSS,
        "Moss",
        380,
        1,
        "Drops brambles on the road in reach. Each thorn pricks a knight.",
        Stats(reach=3.0, wait=2.0, thorns=5),
        _paths(
            (Tier("More thorns", 180, "Thornier piles"),
             Tier("Briar", 480, "Thorns that hurt twice as much"),
             Tier("Thicket", 1400, "Huge piles, dropped often")),
            (Tier("Long roots", 140, "Drops them further"),
             Tier("Snares", 300, "Pricked knights stumble"),
             Tier("Rose wall", 1100, "Two piles at once, lasting the wave")),
        ),
        (
            (lambda s: replace(s, thorns=7), lambda s: replace(s, damage=2),
             lambda s: replace(s, thorns=12, wait=s.wait * 0.6)),
            (_further(1.5), lambda s: replace(s, slow=0.5, slow_for=1.0),
             lambda s: replace(s, piles=2, lasting=True)),
        ),
    ),
    Kind(
        STORM,
        "Storm",
        550,
        3,
        "Casts a bolt that leaps from knight to knight. Sees through disguises.",
        Stats(reach=3.8, wait=1.4, leaps=3, keen=True),
        _paths(
            (Tier("Forked", 300, "Leaps to more knights"),
             Tier("Thunder", 700, "Each strike hurts twice as much"),
             Tier("Tempest", 2100, "Leaps far more, and casts often")),
            (Tier("Far sight", 200, "Casts further"),
             Tier("Jolt", 480, "Strikes stun for a moment"),
             Tier("Eye of the storm", 1700, "Casts twice as often")),
        ),
        (
            (lambda s: replace(s, leaps=s.leaps + 2), lambda s: replace(s, damage=2),
             lambda s: replace(s, leaps=s.leaps + 4, wait=s.wait * 0.6)),
            (_further(1.5), lambda s: replace(s, stun_for=0.35), _quicker(0.45)),
        ),
    ),
    Kind(
        HOARD,
        "Hoard",
        650,
        5,
        "Fights no one. Brings coin after every wave, as dragons do.",
        Stats(reach=2.6, damage=0, gold=70),
        _paths(
            (Tier("Deeper hoard", 300, "More coin each wave"),
             Tier("Gilded", 650, "Much more coin"),
             Tier("Trove", 1900, "A great deal of coin")),
            (Tier("Interest", 400, "A twentieth of your coin, each wave"),
             Tier("Glint", 520, "Knights beaten near it pay double"),
             Tier("Tithe", 1100, "Restores a little patience each wave")),
        ),
        (
            (lambda s: replace(s, gold=s.gold + 50), lambda s: replace(s, gold=s.gold + 90),
             lambda s: replace(s, gold=s.gold + 220)),
            (lambda s: replace(s, interest=True), lambda s: replace(s, glint=True),
             lambda s: replace(s, tithe=2)),
        ),
    ),
)  # fmt: skip
"""The roost, in the order it's shown."""
BY_KEY = {kind.key: kind for kind in KINDS}

SELL_BACK = 0.7
"""The share of all a dragon cost that selling it brings back."""


def sale_price(kind: Kind, levels: Levels) -> int:
    """Return what selling a dragon of ``kind`` with ``levels`` bought brings back."""
    return int((kind.cost + kind.paths.spent(levels)) * SELL_BACK)
