"""What the game keeps between games when it's an app of its own: :data:`PROGRESSION`.

Every game counts, by ground, and each wave held is a point of the princess's experience, which
raises her level; the engine keeps the save (:class:`alloengine.keeper.Keeper`).
"""

from __future__ import annotations

from alloengine.keeper import Keeper
from alloengine.progress import Noted, PerVariant, Progression, Total
from arcadekit.growth import Levels
from arcadeshell.spec import split_variant

from princesstower.grounds import ground_of
from princesstower.princess import Princess
from princesstower.siege import HARD, Siege
from princesstower.waves import LAST


def _held(game: Siege) -> int:
    return game.waves_held


def _won(game: Siege) -> bool:
    return game.won


XP = Total("xp", _held)
WAVES = Total("waves", _held)
PLAYED = PerVariant("played", lambda _game: 1)
WON = PerVariant("won", _won)
LEVELS = Levels(step=5, top=12)
"""Level 2 takes 5 waves held, level 3 10 more, level 4 15 more, ..."""


def _princess(keeper: Keeper) -> Princess:
    return Princess(keeper.progress.level)


def _says(noted: Noted) -> str:
    score, before = noted.entry.score, noted.best.score if noted.best else 0
    said = f"Held {noted.game.waves_held} of {LAST} waves: {score:,} points"
    said += ", your best yet." if score > before else f". Your best is {before:,}."
    return said + (f" The princess reached level {noted.level}." if noted.levelled else "")


def _lines(keeper: Keeper) -> list[str]:
    """Return each ground's best score and games won, and the waves held, a line each.

    A ground's Hard has a line once it's been played.
    """
    lines = []
    for variant in keeper.variants:
        won, played = WON.at(keeper.save, variant), PLAYED.at(keeper.save, variant)
        ground, challenge = split_variant(variant)
        if challenge and not played:
            continue
        name = f"{ground_of(ground).name}, {HARD.name}" if challenge else ground_of(ground).name
        best = keeper.records(keeper.spec, variant).best
        score = best.score if best else 0
        lines.append(f"{name}: best {score:,}, won {won:,} of {played:,}")
    return [*lines, f"Waves held: {WAVES.total(keeper.save):,}"]


PROGRESSION = Progression(
    tallies=(WAVES, PLAYED, WON), xp=XP, levels=LEVELS, player=_princess,
    who="Princess", unit="waves", top="quite grown up", says=_says, lines=_lines,
    variant_key="ground", afresh="the princess starts afresh",
)  # fmt: skip
