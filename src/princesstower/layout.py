"""Where everything sits: the field, the roost, the dragon's card and the buttons (no toolkit).

A :class:`Layout` is worked out once for the computer (``wide``: the field on the
left, the panel down the right) or a phone (upright: the field on top, the panel
under it), and both the rules (which button a click is on) and the drawing read
it. The field is the grounds (:data:`~princesstower.grounds.ACROSS` by
:data:`~princesstower.grounds.DOWN`), turned on its side when upright.

The panel holds the coin and the wave, the roost (a button for each dragon), the
card (the dragon picked or placed, its two upgrade paths, its aim and its sale)
and three buttons: the next wave, the speed, and the old dragon's roar. Upright,
the roost and the card share one place: the card shows while a dragon on the field
is picked, the roost (and what the dragon to place does) otherwise.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache

from arcadekit.vector import Vec

from princesstower.dragons import KINDS
from princesstower.grounds import ACROSS, DOWN

MARGIN = 0.5
GAP = 0.3


@dataclass(frozen=True)
class Box:
    """A rectangle in the game's units: where it starts, and how big it is."""

    left: float
    top: float
    width: float
    height: float

    @property
    def right(self) -> float:
        """Return its right edge."""
        return self.left + self.width

    @property
    def bottom(self) -> float:
        """Return its bottom edge."""
        return self.top + self.height

    @property
    def middle(self) -> tuple[float, float]:
        """Return its middle."""
        return self.left + self.width / 2, self.top + self.height / 2

    def holds(self, x: float, y: float) -> bool:
        """Return whether (``x``, ``y``) is in it."""
        return self.left <= x <= self.right and self.top <= y <= self.bottom


def _row(left: float, top: float, width: float, height: float, count: int) -> tuple[Box, ...]:
    """Return ``count`` boxes side by side across ``width``, a gap between each."""
    each = (width - GAP * (count - 1)) / count
    return tuple(Box(left + n * (each + GAP), top, each, height) for n in range(count))


@dataclass(frozen=True)
class Layout:
    """The game's size, and the place of each of its parts."""

    width: float
    height: float
    field: Box
    upright: bool  # on a phone: the roost and the card share their place, one at a time
    coin: tuple[float, float]  # where the coin is written
    wave: tuple[float, float]  # and the wave
    roost: tuple[Box, ...]  # a button for each kind of dragon, in the roost's order
    card: Box  # the dragon picked, or being placed
    title: tuple[float, float]  # its name, on the card
    upgrades: tuple[Box, Box]  # its two paths
    aim: Box
    sell: Box
    send: Box  # the next wave
    speed: Box
    roar: Box
    banner_at: float  # how far down the play the shell's notes sit

    @property
    def origin(self) -> Vec:
        """Return the field's top left corner, where the road is drawn from."""
        return Vec(self.field.left, self.field.top)

    @property
    def area(self) -> tuple[float, float, float, float]:
        """Return the field as left, top, right, bottom, for placing a dragon in it."""
        field = self.field
        return field.left, field.top, field.right, field.bottom


def _wide() -> Layout:
    field = Box(MARGIN, MARGIN, ACROSS, DOWN)
    left = field.right + 0.8
    width = 31.5 - left
    roost = _row(left, 2.8, width, 1.8, 3) + _row(left, 4.9, width, 1.8, 2)
    card = Box(left, 7.0, width, 6.0)
    paths = _row(left + 0.3, 8.5, width - 0.6, 2.0, 2)
    lower = _row(left + 0.3, 10.8, width - 0.6, 1.6, 2)
    send = Box(left, 13.4, width, 1.5)
    extra = _row(left, 15.2, width, 1.3, 2)
    return Layout(
        width=32.0,
        height=DOWN + 2 * MARGIN,
        field=field,
        upright=False,
        coin=(left + width / 2, 1.05),
        wave=(left + width / 2, 2.0),
        roost=roost,
        card=card,
        title=(card.middle[0], card.top + 0.75),
        upgrades=(paths[0], paths[1]),
        aim=lower[0],
        sell=lower[1],
        send=send,
        speed=extra[0],
        roar=extra[1],
        banner_at=field.top + field.height * 0.82,
    )


def _upright() -> Layout:
    field = Box(MARGIN, MARGIN, DOWN, ACROSS)
    width = field.width
    left = field.left
    top = field.bottom + 0.4
    card = Box(left, top + 1.2, width, 4.6)
    roost = _row(left + 0.2, card.top + 0.2, width - 0.4, 2.2, len(KINDS))
    paths = _row(left + 0.2, card.top + 1.4, width - 0.4, 1.7, 2)
    lower = _row(left + 0.2, card.top + 3.3, width - 0.4, 1.1, 2)
    bottom = card.bottom + 0.4
    send, speed, roar = _row(left, bottom, width, 1.6, 3)
    return Layout(
        width=field.width + 2 * MARGIN,
        height=bottom + 1.6 + MARGIN,
        field=field,
        upright=True,
        coin=(left + width * 0.25, top + 0.55),
        wave=(left + width * 0.75, top + 0.55),
        roost=roost,
        card=card,
        title=(card.middle[0], card.top + 0.7),
        upgrades=(paths[0], paths[1]),
        aim=lower[0],
        sell=lower[1],
        send=send,
        speed=speed,
        roar=roar,
        banner_at=field.top + field.height * 0.88,
    )


@cache
def layout_for(*, upright: bool = False) -> Layout:
    """Return the layout for the computer (wide) or a phone (``upright``)."""
    return _upright() if upright else _wide()
