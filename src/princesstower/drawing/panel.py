"""The panel drawn: the coin and the wave, the roost, the dragon's card, and the three buttons.

A button is a rounded box: filled in the theme's soft accent while it's lit (the
dragon picked, a wave to send, the roar ready), plain while it can be pressed,
and its words muted while it can't. The card shows the dragon picked on the field
(its paths, aim and sale), or what the one picked from the roost does, or a hint.
No toolkit.
"""

from __future__ import annotations

from sketchkit.hud import wrap
from sketchkit.sketch import Sketch

from princesstower.dragon import Dragon
from princesstower.dragons import KINDS, Kind
from princesstower.layout import Box
from princesstower.orders import AIMED
from princesstower.siege import Siege
from princesstower.waves import LAST
from princesstower.words import HINT

LETTER = 0.55  # a letter's width, as a share of its height


def _text_size(game: Siege) -> float:
    return 0.62 if game.layout.upright else 0.5


def button(
    sketch: Sketch, box: Box, words: str, size: float, *, lit: bool = False, live: bool = True,
    under: str = "", under_colour: str | None = None, strong: bool = False,
) -> None:  # fmt: skip
    """Draw a button saying ``words`` (and ``under`` beneath, smaller)."""
    colours = sketch.colours
    if strong:
        fill, line, ink = colours.primary, colours.primary, colours.on_primary
    else:
        fill = colours.primary_soft if lit else colours.field
        line = colours.primary if lit else colours.border
        ink = colours.text if live else colours.muted
    sketch.box(box.left, box.top, box.width, box.height, fill=fill, line=line, radius=0.25)
    x, y = box.middle
    if under:
        sketch.text(x, y - size * 0.6, words, colour=ink, points=sketch.points(size), bold=True)
        sketch.text(x, y + size * 0.7, under, colour=under_colour or colours.muted,
                    points=sketch.points(size * 0.9))  # fmt: skip
    else:
        sketch.text(x, y, words, colour=ink, points=sketch.points(size), bold=strong or lit)


def header(sketch: Sketch, game: Siege) -> None:
    """Draw the coin and the wave above the roost."""
    size = _text_size(game) * 1.25
    layout = game.layout
    sketch.text(*layout.coin, f"Coin {game.coin:,}", points=sketch.points(size), bold=True,
                colour=sketch.colours.amber)  # fmt: skip
    wave = f"Wave {game.wave}/{LAST}" if game.wave else f"{LAST} waves"
    sketch.text(*layout.wave, wave, points=sketch.points(size), bold=True)


def roost(sketch: Sketch, game: Siege) -> None:
    """Draw a button for each kind of dragon: its name and price (or the level it hatches at)."""
    colours = sketch.colours
    size = _text_size(game)
    for box, kind in zip(game.layout.roost, KINDS, strict=True):
        if not game.princess.hatched(kind):
            button(sketch, box, kind.name, size, live=False, under=f"Level {kind.level}")
            continue
        dear = game.coin < kind.cost
        button(sketch, box, kind.name, size, lit=game.placing is kind, under=f"{kind.cost}",
               under_colour=colours.red if dear else colours.amber)  # fmt: skip


def _lines(sketch: Sketch, box: Box, top: float, words: str, size: float) -> None:
    chars = max(int((box.width - 0.6) / (size * LETTER)), 8)
    for n, line in enumerate(wrap(words, chars)):
        y = top + n * size * 1.35
        if y > box.bottom - size * 0.5:
            return
        sketch.text(
            box.middle[0], y, line, colour=sketch.colours.muted, points=sketch.points(size)
        )


def _frame(sketch: Sketch, box: Box) -> None:
    colours = sketch.colours
    sketch.box(box.left, box.top, box.width, box.height, fill=colours.surface,
               line=colours.border, radius=0.3)  # fmt: skip


def card(sketch: Sketch, game: Siege) -> None:
    """Draw the card: the dragon picked on the field, or the one to place, or a hint."""
    layout = game.layout
    box = layout.card
    if game.picked is not None:
        _frame(sketch, box)
        _dragon_card(sketch, game, game.picked)
    elif not layout.upright:
        _frame(sketch, box)
        _about(sketch, game, game.placing, box)


def roost_or_card(sketch: Sketch, game: Siege) -> None:
    """Draw the roost and the card: side by side wide, upright one in the other's place."""
    if game.layout.upright and game.picked is not None:
        card(sketch, game)
        return
    if game.layout.upright:
        _frame(sketch, game.layout.card)
        roost(sketch, game)
        _about(sketch, game, game.placing, game.layout.card, top=game.layout.roost[0].bottom)
        return
    roost(sketch, game)
    card(sketch, game)


def _about(sketch: Sketch, game: Siege, kind: Kind | None, box: Box, top: float = 0.0) -> None:
    size = _text_size(game)
    start = (top or box.top) + size * 1.4
    if kind is None:
        _lines(sketch, box, start, HINT, size)
        return
    if not top:
        sketch.text(*game.layout.title, kind.name, points=sketch.points(size * 1.3), bold=True)
        start += size * 1.2
    _lines(sketch, box, start, kind.words, size)


def _path_words(dragon: Dragon, path: int) -> tuple[str, str]:
    paths = dragon.kind.paths
    level = dragon.levels[path]
    tier = paths.next(dragon.levels, path)
    pips = "●" * level + "○" * (len(paths.paths[path]) - level)
    if tier is None:
        return pips, "Learnt" if level == len(paths.paths[path]) else "Shut"
    return tier.name, f"{tier.cost}  {pips}"


def _dragon_card(sketch: Sketch, game: Siege, dragon: Dragon) -> None:
    layout = game.layout
    size = _text_size(game)
    title = f"{dragon.kind.name}  ·  beaten {dragon.beaten:,}"
    sketch.text(*layout.title, title, points=sketch.points(size * 1.15), bold=True)
    for path, box in enumerate(layout.upgrades):
        name, under = _path_words(dragon, path)
        tier = dragon.kind.paths.next(dragon.levels, path)
        live = tier is not None
        dear = live and tier is not None and game.coin < tier.cost
        button(sketch, box, name, size, live=live, under=under,
               under_colour=sketch.colours.red if dear else None)  # fmt: skip
    aimed = dragon.kind.key in AIMED
    button(sketch, layout.aim, f"Aim: {dragon.aim.label}" if aimed else "No aim", size,
           live=aimed)  # fmt: skip
    selling = f"Sure? {dragon.worth}" if game.selling else f"Sell {dragon.worth}"
    button(sketch, layout.sell, selling, size, lit=bool(game.selling))


def buttons(sketch: Sketch, game: Siege) -> None:
    """Draw the next wave (or Auto, while one is on), the speed and the roar."""
    layout = game.layout
    size = _text_size(game)
    if game.over:
        button(sketch, layout.send, "That's that", size, live=False)
    elif game.fighting:
        button(sketch, layout.send, f"Auto: {'on' if game.auto else 'off'}", size, lit=game.auto)
    else:
        button(sketch, layout.send, f"Send wave {game.wave + 1}", size * 1.1, strong=True)
    button(sketch, layout.speed, "Fast" if game.fast else "Steady", size, lit=game.fast)
    if game.roar_ready:
        button(sketch, layout.roar, "Roar", size, lit=True)
    else:
        share = round(100 * game.roar_charge / game.roar_full)
        button(sketch, layout.roar, f"Roar {share}%", size, live=False)
