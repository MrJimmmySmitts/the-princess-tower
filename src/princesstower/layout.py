"""Where everything sits: the field, the roost, the dragon's card and the buttons (no toolkit).

A :class:`Layout` is worked out once for the computer (``wide``: the field on the
left, the panel down the right) or a phone (upright: the field on top, the panel
under it), as hudkit places: the panel (:mod:`princesstower.drawing.panel`) draws
each of its pieces in its own, and says which one a click is on. The field is the
grounds (:data:`~princesstower.grounds.ACROSS` by
:data:`~princesstower.grounds.DOWN`), turned on its side when upright.

The panel holds the coin and the wave, the roost (a button for each dragon), the
card (the dragon picked or placed, its two upgrade paths, its aim and its sale)
and three buttons: the next wave, the speed, and the old dragon's roar. Upright,
the roost and the card share one place: the card shows while a dragon on the field
is picked, the roost (and what the dragon to place does) otherwise.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache

from arcadekit.vector import Vec
from hudkit.place import Anchor, Box, Place, Screen

from princesstower.dragons import KINDS
from princesstower.grounds import ACROSS, DOWN

MARGIN = 0.5
GAP = 0.3

COIN, WAVE = "coin", "wave"
CARD, ABOUT = "card", "about"  # the dragon picked; and, upright, what the one to place does
PATHS = ("first path", "second path")
AIM, SELL = "aim", "sell"
SEND, SPEED, ROAR = "send", "speed", "roar"


def roost_key(kind: str) -> str:
    """Return the key of the roost's button for the dragon ``kind`` (its key)."""
    return f"roost {kind}"


ROOST = tuple(roost_key(kind.key) for kind in KINDS)
"""The roost's buttons, in its order."""


@dataclass(frozen=True)
class Layout:
    """The game's screen, and the place on it of the field and of each piece of the panel."""

    screen: Screen
    field: Box
    upright: bool  # on a phone: the roost and the card share their place, one at a time
    places: Mapping[str, Place]  # each piece's, by its key
    title: float  # how far down the card its title is
    banner_at: float  # how far down the play the shell's notes sit

    @property
    def origin(self) -> Vec:
        """Return the field's top left corner, where the road is drawn from."""
        return Vec(self.field.x, self.field.y)

    @property
    def area(self) -> tuple[float, float, float, float]:
        """Return the field as left, top, right, bottom, for placing a dragon in it."""
        return self.field.area


def _at(left: float, top: float, width: float, height: float) -> Place:
    """Return the place ``width`` by ``height``, from (``left``, ``top``)."""
    return Place(Anchor.TOP_LEFT, width, height, left, top)


def _row(left: float, top: float, width: float, height: float, count: int) -> list[Place]:
    """Return ``count`` places side by side across ``width``, a gap between each."""
    each = (width - GAP * (count - 1)) / count
    return [_at(left + n * (each + GAP), top, each, height) for n in range(count)]


def _wide() -> Layout:
    field = Box(MARGIN, MARGIN, ACROSS, DOWN)
    left = field.right + 0.8
    width = 31.5 - left
    roost = _row(left, 2.8, width, 1.8, 3) + _row(left, 4.9, width, 1.8, 2)
    paths = _row(left + 0.3, 8.5, width - 0.6, 2.0, 2)
    lower = _row(left + 0.3, 10.8, width - 0.6, 1.6, 2)
    extra = _row(left, 15.2, width, 1.3, 2)
    return Layout(
        screen=Screen(32.0, DOWN + 2 * MARGIN),
        field=field,
        upright=False,
        places={
            COIN: _at(left, 0.6, width, 0.9),
            WAVE: _at(left, 1.55, width, 0.9),
            **dict(zip(ROOST, roost, strict=True)),
            CARD: _at(left, 7.0, width, 6.0),
            **dict(zip((*PATHS, AIM, SELL), (*paths, *lower), strict=True)),
            SEND: _at(left, 13.4, width, 1.5),
            **dict(zip((SPEED, ROAR), extra, strict=True)),
        },
        title=0.75,
        banner_at=field.y + field.height * 0.82,
    )


def _upright() -> Layout:
    field = Box(MARGIN, MARGIN, DOWN, ACROSS)
    left, width = field.x, field.width
    top = field.bottom + 0.4
    card = top + 1.2
    roost = _row(left + 0.2, card + 0.2, width - 0.4, 2.2, len(KINDS))
    under = card + 0.2 + 2.2  # the roost, in the card's place
    paths = _row(left + 0.2, card + 1.4, width - 0.4, 1.7, 2)
    lower = _row(left + 0.2, card + 3.3, width - 0.4, 1.1, 2)
    bottom = card + 4.6 + 0.4
    return Layout(
        screen=Screen(width + 2 * MARGIN, bottom + 1.6 + MARGIN),
        field=field,
        upright=True,
        places={
            COIN: _at(left, top + 0.1, width / 2, 0.9),
            WAVE: _at(left + width / 2, top + 0.1, width / 2, 0.9),
            **dict(zip(ROOST, roost, strict=True)),
            CARD: _at(left, card, width, 4.6),
            ABOUT: _at(left, under, width, card + 4.6 - under),
            **dict(zip((*PATHS, AIM, SELL), (*paths, *lower), strict=True)),
            **dict(zip((SEND, SPEED, ROAR), _row(left, bottom, width, 1.6, 3), strict=True)),
        },
        title=0.7,
        banner_at=field.y + field.height * 0.88,
    )


@cache
def layout_for(*, upright: bool = False) -> Layout:
    """Return the layout for the computer (wide) or a phone (``upright``)."""
    return _upright() if upright else _wide()
