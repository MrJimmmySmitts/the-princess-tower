"""The panel: the coin and the wave, the roost, the dragon's card, and the three buttons.

It's a hudkit HUD, a piece for each (:func:`panel_for`), so what shows is said once: a piece is
drawn, and can be clicked (:func:`piece_at`), only while it does. What a click on one does is
:mod:`princesstower.orders`'.

A button is a rounded box: filled in the theme's soft accent while it's lit (the
dragon picked, a wave to send, the roar ready), plain while it can be pressed,
and its words muted while it can't. The card shows the dragon picked on the field
(its paths, aim and sale), or what the one picked from the roost does, or a hint.
No toolkit.
"""

from __future__ import annotations

from functools import cache, partial
from typing import TYPE_CHECKING

from arcadekit.vector import Vec
from hudkit.hud import Hud, Piece
from hudkit.place import Box
from sketchkit.hud import wrap
from sketchkit.sketch import Sketch

from princesstower import layout as at
from princesstower.dragon import Dragon
from princesstower.dragons import AIMED, KINDS, Kind
from princesstower.layout import layout_for
from princesstower.waves import LAST
from princesstower.words import HINT

if TYPE_CHECKING:
    from princesstower.siege import Siege

LETTER = 0.55  # a letter's width, as a share of its height


def drawn(sketch: Sketch, game: Siege) -> None:
    """Draw ``game``'s panel."""
    panel_for(upright=game.layout.upright).draw(sketch, game.layout.screen, game)


def piece_at(game: Siege, spot: Vec) -> str | None:
    """Return the key of the piece showing at ``spot`` (``None``: there's none)."""
    return panel_for(upright=game.layout.upright).at(spot, game.layout.screen, game)


@cache
def panel_for(*, upright: bool = False) -> Hud[Siege]:
    """Return the panel for the computer (wide) or a phone (``upright``).

    Wide, the roost and the card are one over the other. Upright, they take turns in the card's
    place: the roost, and what the dragon to place does under it, till one on the field's picked.
    """
    places = layout_for(upright=upright).places

    def picked(game: Siege) -> bool:
        return game.picked is not None

    def none_picked(game: Siege) -> bool:
        return game.picked is None

    roost = [
        Piece(key, places[key], partial(_kind, kind=kind),
              shown=none_picked if upright else _always)
        for key, kind in zip(at.ROOST, KINDS, strict=True)
    ]  # fmt: skip
    if upright:
        middle = [
            Piece("behind the roost", places[at.CARD], _frame, shown=none_picked),
            *roost,
            Piece(at.ABOUT, places[at.ABOUT], _under_roost, shown=none_picked),
            Piece(at.CARD, places[at.CARD], _card, shown=picked),
        ]
    else:
        middle = [*roost, Piece(at.CARD, places[at.CARD], _card)]
    return Hud((
        Piece(at.COIN, places[at.COIN], _coin),
        Piece(at.WAVE, places[at.WAVE], _wave),
        *middle,
        *(Piece(key, places[key], partial(_path, path=n), shown=picked)
          for n, key in enumerate(at.PATHS)),
        Piece(at.AIM, places[at.AIM], _aim, shown=picked),
        Piece(at.SELL, places[at.SELL], _sell, shown=picked),
        Piece(at.SEND, places[at.SEND], _send),
        Piece(at.SPEED, places[at.SPEED], _speed),
        Piece(at.ROAR, places[at.ROAR], _roar),
    ))  # fmt: skip


def _always(game: Siege) -> bool:
    del game
    return True


def _text_size(game: Siege) -> float:
    return 0.62 if game.layout.upright else 0.5


def _button(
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
    sketch.box(*box.sides, fill=fill, line=line, radius=0.25)
    x, y = box.centre
    if under:
        sketch.text(x, y - size * 0.6, words, colour=ink, points=sketch.points(size), bold=True)
        sketch.text(x, y + size * 0.7, under, colour=under_colour or colours.muted,
                    points=sketch.points(size * 0.9))  # fmt: skip
    else:
        sketch.text(x, y, words, colour=ink, points=sketch.points(size), bold=strong or lit)


# ----- over the roost -----


def _coin(sketch: Sketch, box: Box, game: Siege) -> None:
    size = _text_size(game) * 1.25
    sketch.text(*box.centre, f"Coin {game.coin:,}", points=sketch.points(size), bold=True,
                colour=sketch.colours.amber)  # fmt: skip


def _wave(sketch: Sketch, box: Box, game: Siege) -> None:
    size = _text_size(game) * 1.25
    wave = f"Wave {game.wave}/{LAST}" if game.wave else f"{LAST} waves"
    sketch.text(*box.centre, wave, points=sketch.points(size), bold=True)


# ----- the roost -----


def _kind(sketch: Sketch, box: Box, game: Siege, kind: Kind) -> None:
    """Draw the button for ``kind``: its name and price (or the level it hatches at)."""
    size = _text_size(game)
    if not game.princess.hatched(kind):
        _button(sketch, box, kind.name, size, live=False, under=f"Level {kind.level}")
        return
    colour = sketch.colours.red if game.coin < kind.cost else sketch.colours.amber
    _button(sketch, box, kind.name, size, lit=game.placing is kind, under=f"{kind.cost}",
            under_colour=colour)  # fmt: skip


def _under_roost(sketch: Sketch, box: Box, game: Siege) -> None:
    """Write what the dragon to place does, or a hint."""
    words = HINT if game.placing is None else game.placing.words
    size = _text_size(game)
    _lines(sketch, box, box.y + size * 1.4, words, size)


# ----- the card -----


def _frame(sketch: Sketch, box: Box, game: Siege) -> None:
    del game
    colours = sketch.colours
    sketch.box(*box.sides, fill=colours.surface, line=colours.border, radius=0.3)


def _card(sketch: Sketch, box: Box, game: Siege) -> None:
    """Draw the card: the dragon picked on the field, or the one to place, or a hint."""
    _frame(sketch, box, game)
    size = _text_size(game)
    x, title = box.centre.x, box.y + game.layout.title
    start = box.y + size * 1.4
    if game.picked is not None:
        said = f"{game.picked.kind.name}  ·  beaten {game.picked.beaten:,}"
        sketch.text(x, title, said, points=sketch.points(size * 1.15), bold=True)
    elif game.placing is not None:
        name = game.placing.name
        sketch.text(x, title, name, points=sketch.points(size * 1.3), bold=True)
        _lines(sketch, box, start + size * 1.2, game.placing.words, size)
    else:
        _lines(sketch, box, start, HINT, size)


def _lines(sketch: Sketch, box: Box, top: float, words: str, size: float) -> None:
    chars = max(int((box.width - 0.6) / (size * LETTER)), 8)
    for n, line in enumerate(wrap(words, chars)):
        y = top + n * size * 1.35
        if y > box.bottom - size * 0.5:
            return
        sketch.text(box.centre.x, y, line, colour=sketch.colours.muted, points=sketch.points(size))


def _path_words(dragon: Dragon, path: int) -> tuple[str, str]:
    paths = dragon.kind.paths
    level = dragon.levels[path]
    tier = paths.next(dragon.levels, path)
    pips = "●" * level + "○" * (len(paths.paths[path]) - level)
    if tier is None:
        return pips, "Learnt" if level == len(paths.paths[path]) else "Shut"
    return tier.name, f"{tier.cost}  {pips}"


def _path(sketch: Sketch, box: Box, game: Siege, path: int) -> None:
    """Draw the button for the picked dragon's next tier on ``path``."""
    dragon = game.picked
    if dragon is None:
        return
    name, under = _path_words(dragon, path)
    tier = dragon.kind.paths.next(dragon.levels, path)
    dear = tier is not None and game.coin < tier.cost
    _button(sketch, box, name, _text_size(game), live=tier is not None, under=under,
            under_colour=sketch.colours.red if dear else None)  # fmt: skip


def _aim(sketch: Sketch, box: Box, game: Siege) -> None:
    dragon = game.picked
    if dragon is None:
        return
    aimed = dragon.kind.key in AIMED
    words = f"Aim: {dragon.aim.label}" if aimed else "No aim"
    _button(sketch, box, words, _text_size(game), live=aimed)


def _sell(sketch: Sketch, box: Box, game: Siege) -> None:
    dragon = game.picked
    if dragon is None:
        return
    words = f"Sure? {dragon.worth}" if game.selling else f"Sell {dragon.worth}"
    _button(sketch, box, words, _text_size(game), lit=bool(game.selling))


# ----- the three buttons -----


def _send(sketch: Sketch, box: Box, game: Siege) -> None:
    """Draw the next wave (or Auto, while one is on)."""
    size = _text_size(game)
    if game.over:
        _button(sketch, box, "That's that", size, live=False)
    elif game.fighting:
        _button(sketch, box, f"Auto: {'on' if game.auto else 'off'}", size, lit=game.auto)
    else:
        _button(sketch, box, f"Send wave {game.wave + 1}", size * 1.1, strong=True)


def _speed(sketch: Sketch, box: Box, game: Siege) -> None:
    _button(sketch, box, "Fast" if game.fast else "Steady", _text_size(game), lit=game.fast)


def _roar(sketch: Sketch, box: Box, game: Siege) -> None:
    if game.roar_ready:
        _button(sketch, box, "Roar", _text_size(game), lit=True)
        return
    share = round(100 * game.roar_charge / game.roar_full)
    _button(sketch, box, f"Roar {share}%", _text_size(game), live=False)
