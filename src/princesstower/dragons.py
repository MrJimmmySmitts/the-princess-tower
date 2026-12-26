"""The roost: the six baby dragons, what each does, and their upgrades (no toolkit).

Each is a defensekit :class:`~defensekit.towers.Kind`: what it costs, the princess's level it
hatches at, its numbers, what it does with them, and two upgrade paths: either may take one
tier, but only one goes further.

- **Ember** spits fireballs at one knight; plate shrugs them off until White heat.
- **Frost** breathes a chill on every knight near it, slowing them.
- **Moss** drops brambles on the road: each thorn pricks the next knight over it.
- **Storm** casts a bolt that leaps from knight to knight; it sees through disguises.
- **Hearth** keeps the dragons near it warm: they breathe more often.
- **Hoard** fights no one: it brings coin after each wave.

The old dragon's own :data:`ROAR` is the player's.
"""

from __future__ import annotations

import math

from arcadekit.actions import Shoot
from defensekit.attacks import Bolt, Lay, Pulse, Sweep
from defensekit.stats import (
    AidStats,
    BoltStats,
    EarnStats,
    ShotStats,
    Stats,
    TrapStats,
    adds,
    sets,
    times,
)
from defensekit.tiers import Paths, Tier
from defensekit.towers import Kind

from princesstower.knights import FIRE

CHILL, BOLT, BRAMBLES = "chill", "bolt", "brambles"
"""What Frost, Storm and Moss do: a chill and a bolt are drawn as they say."""
TWINS_APART = math.degrees(0.22)  # between two fireballs spat at once

EMBER = Kind(
    "ember", "Ember", 200,
    ShotStats(reach=3.6, wait=0.6, harm=FIRE, spread=TWINS_APART),
    "Spits fireballs at one knight. Plate shrugs them off.",
    does=Shoot(key="fireball", name="Fireball"),
    paths=Paths((
        (Tier("Quick spit", 140, "Spits faster", (times(wait=0.7),)),
         Tier("Twin flame", 320, "Two fireballs at once", (sets(shots=2),)),
         Tier("Wildfire", 1100, "Much faster, through three knights",
              (times(wait=0.55), adds(pierce=2)))),
        (Tier("Keen eyes", 120, "Further, and sees troubadours",
              (adds(reach=1.0), sets(keen=True))),
         Tier("Burst", 420, "Fireballs burst on a hit", (sets(burst=1.0, burst_damage=1),)),
         Tier("White heat", 1500, "Bigger, hotter bursts that melt plate",
              (sets(burst=1.6, burst_damage=2, damage=2, harm=""),))),
    )),
)  # fmt: skip
FROST = Kind(
    "frost", "Frost", 300,
    Stats(reach=2.3, wait=1.3, damage=0, slow=0.55, slow_for=1.4),
    "Breathes a chill on every knight near it, slowing them all.",
    does=Pulse(key=CHILL, name="Chill"),
    aims=False,
    paths=Paths((
        (Tier("Deep chill", 150, "Slows them more", (sets(slow=0.4),)),
         Tier("Hoarfrost", 380, "The chill stings", (sets(damage=1),)),
         Tier("Deep freeze", 1300, "Freezes them solid for a moment",
              (sets(stun_for=0.9, damage=2),))),
        (Tier("Wide breath", 160, "Breathes further", (adds(reach=0.9),)),
         Tier("Long frost", 260, "The chill lasts", (sets(slow_for=3.0),)),
         Tier("Blizzard", 1000, "Further still, and often",
              (adds(reach=1.2), times(wait=0.6)))),
    )),
)  # fmt: skip
MOSS = Kind(
    "moss", "Moss", 380,
    TrapStats(reach=3.0, wait=2.0, foes=5, most=8, lasts=20.0),
    "Drops brambles on the road in reach. Each thorn pricks a knight.",
    does=Lay(key=BRAMBLES, name="Brambles"),
    aims=False,
    paths=Paths((
        (Tier("More thorns", 180, "Thornier piles", (sets(foes=7),)),
         Tier("Briar", 480, "Thorns that hurt twice as much", (sets(damage=2),)),
         Tier("Thicket", 1400, "Huge piles, dropped often", (sets(foes=12), times(wait=0.6)))),
        (Tier("Long roots", 140, "Drops them further", (adds(reach=1.5),)),
         Tier("Snares", 300, "Pricked knights stumble", (sets(slow=0.5, slow_for=1.0),)),
         Tier("Rose wall", 1100, "Two piles at once, lasting the wave",
              (sets(traps=2, lasts=0.0),))),
    )),
)  # fmt: skip
STORM = Kind(
    "storm", "Storm", 550,
    BoltStats(reach=3.8, wait=1.4, keen=True, leaps=3, leap=1.9),
    "Casts a bolt that leaps from knight to knight. Sees through disguises.",
    does=Bolt(key=BOLT, name="Bolt"),
    level=3,
    paths=Paths((
        (Tier("Forked", 300, "Leaps to more knights", (adds(leaps=2),)),
         Tier("Thunder", 700, "Each strike hurts twice as much", (sets(damage=2),)),
         Tier("Tempest", 2100, "Leaps far more, and casts often",
              (adds(leaps=4), times(wait=0.6)))),
        (Tier("Far sight", 200, "Casts further", (adds(reach=1.5),)),
         Tier("Jolt", 480, "Strikes stun for a moment", (sets(stun_for=0.35),)),
         Tier("Eye of the storm", 1700, "Casts twice as often", (times(wait=0.45),))),
    )),
)  # fmt: skip
HEARTH = Kind(
    "hearth", "Hearth", 450,
    AidStats(reach=2.4, damage=0, quickens=0.85),
    "Fights no one. Keeps the dragons near it warm, so they breathe more often.",
    level=4,
    aims=False,
    paths=Paths((
        (Tier("Warmer", 250, "They breathe more often still", (sets(quickens=0.77),)),
         Tier("Stoked", 700, "And more often again", (sets(quickens=0.7),)),
         Tier("Bonfire", 3600, "What they breathe hurts more", (sets(sharpens=1),))),
        (Tier("Wide glow", 200, "Warms dragons further off", (adds(reach=0.9),)),
         Tier("Lantern", 450, "They see troubadours by its light", (sets(reveals=True),)),
         Tier("Beacon", 1500, "They breathe further", (sets(lengthens=1.2),))),
    )),
)  # fmt: skip
HOARD = Kind(
    "hoard", "Hoard", 650,
    EarnStats(reach=2.6, damage=0, gold=70),
    "Fights no one. Brings coin after every wave, as dragons do.",
    level=5,
    aims=False,
    paths=Paths((
        (Tier("Deeper hoard", 300, "More coin each wave", (adds(gold=50),)),
         Tier("Gilded", 650, "Much more coin", (adds(gold=90),)),
         Tier("Trove", 1900, "A great deal of coin", (adds(gold=220),))),
        (Tier("Interest", 400, "A twentieth of your coin, each wave", (sets(interest=0.05),)),
         Tier("Glint", 520, "Knights beaten near it pay double", (sets(pays=2),)),
         Tier("Tithe", 1100, "Restores a little patience each wave", (sets(mends=2),))),
    )),
)  # fmt: skip
KINDS: tuple[Kind[Stats], ...] = (EMBER, FROST, MOSS, STORM, HEARTH, HOARD)
"""The roost, in the order it's shown."""
ROAR = Sweep(key="roar", name="Roar", stun_for=2.0)
"""The old dragon's: a layer off every knight on the road, and those left are stunned."""
