"""The whole game drawn, for the spec: the grounds, everyone on them, the panel, and the end.

Only what's in sight is drawn (the field is always whole on screen, so that's
all of it). Once it's over, the field is shaded and the princess's verdict
written over it, with the waves held and the score.
"""

from __future__ import annotations

from sketchkit.hud import shade, wrap
from sketchkit.sketch import Sketch

from princesstower.drawing import creatures, grounds, panel
from princesstower.orders import where_blocked
from princesstower.siege import Siege
from princesstower.waves import LAST
from princesstower.words import ending


def draw_game(sketch: Sketch, game: Siege) -> None:
    """Draw ``game`` as it stands."""
    sketch.frame(0, 0, game.width, game.height)
    grounds.lawn(sketch, game)
    battle = game.battle
    for brambles in battle.piles:
        creatures.pile(sketch, brambles)
    for foe in sorted(battle.horde.foes, key=lambda foe: foe.distance):
        creatures.knight(sketch, game, foe)
    grounds.tower(sketch, game)
    for placed in battle.dragons:
        creatures.dragon(sketch, game, placed)
    for ball in battle.fireballs:
        creatures.fireball(sketch, ball)
    for flash in battle.marks:
        creatures.mark(sketch, battle.ticks, flash)
    if game.ghost is not None and game.placing is not None:
        fits = not where_blocked(game, game.ghost)
        creatures.ghost(sketch, game, game.ghost, fits=fits)
    panel.header(sketch, game)
    panel.roost_or_card(sketch, game)
    panel.buttons(sketch, game)
    if game.over:
        _over(sketch, game)


def _over(sketch: Sketch, game: Siege) -> None:
    colours = sketch.colours
    field = game.layout.field
    shade(sketch, field.left, field.top, field.width, field.height)
    x, y = field.middle
    size = 0.9 if game.layout.upright else 0.8
    held = game.wave if game.won else max(game.wave - 1, 0)
    lines = wrap(ending(won=game.won, wave=game.wave), int(field.width * 0.8 / (size * 0.55)))
    top = y - size * (1.4 * len(lines))
    for n, line in enumerate(lines):
        sketch.text(x, top + n * size * 1.4, line, points=sketch.points(size), bold=True,
                    colour=colours.text)  # fmt: skip
    said = f"Held {held} of {LAST} waves  ·  {game.score:,} points"
    sketch.text(x, y + size * 0.6, said, points=sketch.points(size * 0.7), colour=colours.muted)
