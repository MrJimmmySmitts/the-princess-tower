"""The game's save: the princess's experience, the records, and what's been held (no toolkit).

It's a small JSON file on the device, kept with savekit: written whole each
time, and checked before it's used. A file too big, not JSON, of another shape
or with a number out of range is refused, put aside as ``save.json.damaged``
(so nothing is lost), and the princess starts afresh. Where it's kept:
:func:`save_dir`.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from recordkit.book import RecordBook
from recordkit.ranking import Ranking
from savekit import check, jsonfile, place
from savekit.check import DamagedError

from princesstower.grounds import GROUNDS, MOAT

VERSION = 1
NAME = "save.json"
MOST_BYTES = 64 * 1024  # a save is a few hundred bytes
MOST_NUMBER = 10**12  # far beyond any count, score or experience
LONGEST = 16  # rows in any of its tables
GROUND_KEYS = tuple(ground.key for ground in GROUNDS)
RANKING = Ranking.HIGHEST
"""How the records rank: by score."""


@dataclass
class Save:
    """Everything the game keeps between games; scores and counts by ground."""

    xp: int = 0
    ground: str = MOAT.key  # the ground last picked
    records: RecordBook = field(default_factory=RecordBook)  # a top 10 of scores by ground
    played: dict[str, int] = field(default_factory=dict)
    won: dict[str, int] = field(default_factory=dict)
    waves: int = 0  # every wave held, all told

    def to_dict(self) -> dict[str, Any]:
        """Return the save as JSON can hold it."""
        return {
            "version": VERSION,
            "xp": self.xp,
            "ground": self.ground,
            "records": self.records.to_dict(),
            "played": dict(self.played),
            "won": dict(self.won),
            "waves": self.waves,
        }

    @classmethod
    def from_dict(cls, data: object) -> Save:
        """Return the save ``data`` holds, checked.

        Raises:
            DamagedError: if it isn't a save of this version, with numbers in range.
        """
        if not isinstance(data, dict):
            raise DamagedError("not a save")
        if data.get("version") != VERSION:
            raise DamagedError(f"version {data.get('version')!r}, not {VERSION}")
        records = RecordBook.from_dict(data.get("records", {}))
        for key in records.boards:
            check.choice(key, "ground", GROUND_KEYS)
        return cls(
            xp=check.whole(data.get("xp", 0), "xp", MOST_NUMBER),
            ground=check.choice(data.get("ground", MOAT.key), "ground", GROUND_KEYS),
            records=records,
            played=_by_ground(data, "played"),
            won=_by_ground(data, "won"),
            waves=check.whole(data.get("waves", 0), "waves", MOST_NUMBER),
        )


def _by_ground(data: Mapping[str, Any], name: str) -> dict[str, int]:
    counts = check.counts(data, name, LONGEST, MOST_NUMBER)
    for key in counts:
        check.choice(key, "ground", GROUND_KEYS)
    return counts


def best(save: Save, ground: str) -> int:
    """Return the best score on ``ground`` (0 before the first game that scored)."""
    top = save.records.board(ground, RANKING).best
    return 0 if top is None else top.score


def load(path: Path) -> tuple[Save, str]:
    """Return the save at ``path``, and ``""``; or, if it's damaged, a new one and why.

    A damaged save is moved aside (``save.json.damaged``), never deleted.
    """
    save, why = jsonfile.load(path, Save.from_dict, Save, MOST_BYTES)
    if why:
        return save, f"The save was damaged ({why}), so the princess starts afresh."
    return save, ""


def store(path: Path, save: Save) -> None:
    """Write ``save`` to ``path`` whole (making its folder if needed)."""
    jsonfile.write(path, save.to_dict())


def save_dir(environ: Mapping[str, str] | None = None, platform: str = sys.platform) -> Path:
    """Return the folder the save is kept in on this device.

    ``PRINCESSTOWER_HOME`` wins (for trying the game out with a throwaway save);
    then the phone's app storage; then ``%APPDATA%/ThePrincessTower`` on Windows, or
    ``$XDG_DATA_HOME/princesstower`` elsewhere (:func:`savekit.place.save_dir`).
    """
    return place.save_dir(
        "PRINCESSTOWER_HOME", "ThePrincessTower", "princesstower", environ, platform
    )
