"""The game on its own, as arcadeshell's screens see it: a :class:`Keeper` (no toolkit).

It's the ``GameHost`` the window and the phone are given: the princess's level
from her experience (a point for each wave held, on arcadekit's
:class:`~arcadekit.growth.Levels`), the ground last picked, the records, and each
finished game noted in the save (:mod:`princesstower.save`), written at once.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

from arcadekit.growth import Levels, Progress
from recordkit.entry import Entry, utc_now

from princesstower.grounds import BY_KEY, GROUNDS
from princesstower.princess import Princess
from princesstower.save import RANKING, best, load, store
from princesstower.siege import Siege
from princesstower.waves import LAST

if TYPE_CHECKING:
    from arcadekit.core import ArcadeGame
    from arcadeshell.spec import GameSpec
    from recordkit.board import Board
    from sketchkit.palette import Palette

LEVELS = Levels(step=5, top=12)
"""Level 2 takes 5 waves held, level 3 10 more, level 4 15 more, ..."""


def held(game: Siege) -> int:
    """Return the waves ``game`` held: the one it was lost on doesn't count."""
    return game.wave if game.won else max(game.wave - 1, 0)


class Keeper:
    """The save at ``path``, kept for the screens; ``changed`` hears of each game noted."""

    def __init__(
        self,
        path: Path,
        colours: Palette,
        tell: Callable[[str], None],
        changed: Callable[[], None] = lambda: None,
    ) -> None:
        """Read the save (a damaged one is put aside, and ``tell`` hears why)."""
        self.path = path
        self.colours = colours
        self.tell = tell
        self.changed = changed
        self.save, problem = load(path)
        if problem:
            tell(problem)

    @property
    def progress(self) -> Progress:
        """Return the princess's experience and level."""
        return Progress(LEVELS, self.save.xp)

    def player(self, spec: GameSpec[Any]) -> Princess:
        """Return who's in the tower: the princess, at her level."""
        del spec
        return Princess(self.progress.level)

    def variant(self, spec: GameSpec[Any]) -> str:
        """Return the ground last picked."""
        del spec
        return self.save.ground

    def remember_variant(self, spec: GameSpec[Any], variant: str) -> None:
        """Remember ``variant`` as the ground picked."""
        del spec
        if variant in BY_KEY:
            self.save.ground = variant
            store(self.path, self.save)

    def records(self, spec: GameSpec[Any], variant: str) -> Board:
        """Return the ten best scores on ``variant`` (a ground)."""
        del spec
        return self.save.records.board(variant, RANKING)

    def finished(self, spec: GameSpec[Any], game: ArcadeGame, variant: str) -> str:
        """Note a finished game and write the save; return what to say about it."""
        del spec
        if not isinstance(game, Siege) or variant not in BY_KEY:
            return ""
        save = self.save
        before, level = best(save, variant), self.progress.level
        waves = held(game)
        save.xp += waves
        save.waves += waves
        save.played[variant] = save.played.get(variant, 0) + 1
        if game.won:
            save.won[variant] = save.won.get(variant, 0) + 1
        save.records.note(variant, Entry(game.score, game.seconds, won=game.won, at=utc_now()),
                          RANKING)  # fmt: skip
        store(self.path, save)
        self.changed()
        said = f"Held {waves} of {LAST} waves: {game.score:,} points"
        said += ", your best yet." if game.score > before else f". Your best is {before:,}."
        if self.progress.level > level:
            said += f" The princess reached level {self.progress.level}."
        return said

    def prize_earned(self, spec: GameSpec[Any]) -> str | None:
        """Keep no prizes: on its own, the game has none."""
        del spec
        return None

    def say(self, message: str) -> None:
        """Tell the player ``message``."""
        self.tell(message)


def level_text(keeper: Keeper) -> str:
    """Return the princess's level and how far into the next, such as ``Princess 2 · 3/10``."""
    progress = keeper.progress
    if progress.top:
        return f"Princess {progress.level} · quite grown up"
    into, needed = progress.into
    return f"Princess {progress.level} · {into}/{needed} waves"


def record_lines(keeper: Keeper) -> tuple[str, ...]:
    """Return each ground's best score and games won, and the waves held, a line each."""
    save = keeper.save
    lines = tuple(
        f"{ground.name}: best {best(save, ground.key):,}, won {save.won.get(ground.key, 0):,}"
        f" of {save.played.get(ground.key, 0):,}"
        for ground in GROUNDS
    )
    return (*lines, f"Waves held: {save.waves:,}")
