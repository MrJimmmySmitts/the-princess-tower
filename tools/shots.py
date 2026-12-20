"""Draw a few moments of the game to pictures: ``python tools/shots.py [folder]`` (``task shots``).

Each is a game played by a few set moves (dragons placed, upgrades bought, waves
sent), then drawn wide and upright, in the dark theme and the light, to PNG files
in ``.shots/`` (or ``folder``), to look at how a change draws without playing to
it. Qt draws them offscreen, so no window opens.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from arcadekit.vector import Vec
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter
from sketchkit.fit import Fit
from sketchkit.qt.sketch import QtSketch

from princesstower import orders
from princesstower.dragons import BY_KEY
from princesstower.drawing.game import draw_game
from princesstower.palette import DARK, LIGHT
from princesstower.princess import Princess
from princesstower.siege import Siege

ROOT = Path(__file__).resolve().parent.parent
PIXELS = {False: (1400, 760), True: (600, 1180)}


def placed(game: Siege, spots: list[tuple[str, float, float]]) -> None:
    """Place dragons of the kinds named at each (across, down) share of the field."""
    field = game.layout.field
    game.coin += 5000
    for key, across, down in spots:
        if game.layout.upright:
            across, down = down, across
        orders.pick_kind(game, BY_KEY[key])
        orders.place(game, Vec(field.left + across * field.width, field.top + down * field.height))
        orders.let_go(game)


def played(seconds: float, game: Siege) -> Siege:
    """Play ``game`` on for ``seconds``."""
    for _ in range(int(seconds * 120)):
        game.step()
    return game


def moments(upright: bool) -> dict[str, Siege]:
    """Return the moments to draw, by name."""
    ready = Siege(1, "moat", Princess(5), upright=upright)
    fight = Siege(2, "garden", Princess(5), upright=upright)
    placed(fight, [("ember", 0.3, 0.33), ("frost", 0.62, 0.36), ("moss", 0.5, 0.65),
                   ("storm", 0.9, 0.5), ("hoard", 0.1, 0.65), ("ember", 0.7, 0.66)])  # fmt: skip
    fight.picked = fight.battle.dragons[0]
    orders.buy(fight, 1)
    orders.buy(fight, 1)
    fight.wave = 9
    fight.send()
    played(9, fight)
    placing = Siege(3, "switchback", Princess(1), upright=upright)
    orders.pick_kind(placing, BY_KEY["ember"])
    field = placing.layout.field
    placing.ghost = Vec(field.left + field.width * 0.4, field.top + field.height * 0.3)
    lost = Siege(4, "switchback", Princess(1), upright=upright)
    lost.wave = 12
    lost.send()
    played(40, lost)
    return {"ready": ready, "fight": fight, "placing": placing, "over": lost}


def draw(game: Siege, light: bool, path: Path) -> None:
    """Draw ``game`` to a PNG at ``path``."""
    width, height = PIXELS[game.layout.upright]
    image = QImage(width, height, QImage.Format.Format_ARGB32)
    colours = LIGHT if light else DARK
    image.fill(QColor(colours.bg))
    painter = QPainter(image)
    draw_game(QtSketch(painter, Fit.of(game.width, game.height, width, height, 8), colours), game)
    painter.end()
    image.save(str(path))


def main(arguments: list[str]) -> int:
    """Draw every moment, wide and upright, dark and light."""
    folder = Path(arguments[0]) if arguments else ROOT / ".shots"
    folder.mkdir(parents=True, exist_ok=True)
    QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    for upright in (False, True):
        for name, game in moments(upright).items():
            for light in (False, True):
                shape = "upright" if upright else "wide"
                draw(game, light, folder / f"{name}-{shape}-{'light' if light else 'dark'}.png")
    print(f"Drew them in {folder}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
