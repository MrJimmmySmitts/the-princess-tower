"""How the siege looks: a :class:`TowerLook`, defensekit's look with this game's art (no toolkit).

A knight is a helmet seen from above in its rank's colour, its visor facing the way it walks: a
cavalier rides a horse, plate shines with a heavy rim, a troubadour is drawn faint (in disguise)
with a lute, and the nobles are big and crowned, with a bar for the hits their rank has left. A
slowed knight's rim is frost, and a stunned one has stars.

A dragon is a body and a head, wings swept back from the way it last breathed; Hearth has a
ring of glow round it. What's drawn the
engine's way: the pips for its tiers, its reach, one being placed, fireballs, brambles, bolts.
"""

from __future__ import annotations

import itertools
from typing import Any

from arcadekit.flashes import Flash
from arcadekit.vector import Vec
from defensekit.foes import Foe
from defensekit.look import DefenceLook
from defensekit.missiles import BURST
from defensekit.playing import DefenceGame
from defensekit.towers import Kind
from sketchkit.hud import gauge
from sketchkit.palette import Palette, mix
from sketchkit.sketch import Sketch

from princesstower.dragons import CHILL, HEARTH, ROAR
from princesstower.drawing import shades
from princesstower.drawing.keep import keep
from princesstower.knights import CAVALIER, NOBLES, PLATE, PRINCE, TROUBADOUR

HELM = {CAVALIER: 0.34, PLATE: 0.4, "baron": 0.6, "duke": 0.75, PRINCE: 0.9}
"""A rank's helmet size, where it isn't :data:`HELM_SIZE`."""
HELM_SIZE = 0.33
CROWN = ((-1, 0), (-1, -0.55), (-0.5, -0.25), (0, -0.7), (0.5, -0.25), (1, -0.55), (1, 0))
"""A noble's crown: points across and up, in shares of its helmet."""
BODY = 0.42
HEAD = 0.24


class TowerLook(DefenceLook):
    """The grounds, the tower, the knights and the dragons."""

    def of_kind(self, game: DefenceGame[Any], kind: Kind[Any], colours: Palette) -> str:
        """Return the colour of a ``kind`` of dragon."""
        del game
        return shades.dragon(kind.key, colours)

    def ground(self, sketch: Sketch, game: DefenceGame[Any]) -> None:
        """Draw the grass and the road across it, with a gate where the knights come in."""
        colours, field = sketch.colours, game.battle.field
        box = game.frame.field.sides
        sketch.box(*box, fill=self.grass(colours), line=colours.border, radius=0.3)
        edge = mix(colours.border, colours.amber, 0.2)
        for width, colour in ((field.road + 0.16, edge), (field.road, self.road(colours))):
            for a, b in itertools.pairwise(field.track.points):
                sketch.line(a, b, colour=colour, width=sketch.pixels(width))
        start = field.track.points[0]
        across = field.track.heading(0.0).perpendicular() * (field.road / 2 + 0.25)
        for post in (start + across, start - across):
            sketch.box(post.x - 0.18, post.y - 0.18, 0.36, 0.36, fill=colours.muted, radius=0.08)

    def keep(self, sketch: Sketch, game: DefenceGame[Any]) -> None:
        """Draw the tower, with the princess and her old dragon."""
        roars = game.power is not None and game.power.ready
        keep(sketch, game.battle.track.end, roars=roars)

    def shape(self, sketch: Sketch, kind: Kind[Any], spot: Vec, facing: Vec, colour: str) -> None:
        """Draw a dragon at ``spot``, facing ``facing``."""
        colours = sketch.colours
        if kind is HEARTH:  # (a ring of glow, so it's told from the rest by more than its colour)
            sketch.circle(spot, 0.72, fill=mix(colour, self.grass(colours), 0.8), line=colour)
        rim = mix(colour, colours.text, 0.35)
        back, side = -facing, facing.perpendicular()
        wing = shades.wing(colour, colours)
        for sign in (1, -1):
            tip = spot + side * (0.62 * sign) + back * 0.35
            root = spot + side * (0.12 * sign)
            sketch.shape([root + facing * 0.15, tip, root + back * 0.3], fill=wing, line=colour)
        sketch.line(spot + back * BODY, spot + back * 0.78 + side * 0.18, colour=colour,
                    width=sketch.pixels(0.11))  # fmt: skip
        sketch.circle(spot, BODY, fill=colour, line=rim)
        head = spot + facing * (BODY + 0.05)
        sketch.circle(head, HEAD, fill=colour, line=rim)
        for sign in (1, -1):
            sketch.circle(head + facing * 0.08 + side * (0.1 * sign), 0.05, fill=colours.bg)

    def foe(self, sketch: Sketch, game: DefenceGame[Any], foe: Foe) -> None:
        """Draw a knight where it walks."""
        colours, spot = sketch.colours, foe.position
        way = game.battle.track.heading(foe.distance)
        across = way.perpendicular()
        size = HELM.get(foe.key, HELM_SIZE)
        colour = shades.knight(foe.key, colours)
        if foe.key == CAVALIER:
            horse, coat = spot - way * 0.2, mix(colours.amber, colours.text, 0.35)
            sketch.circle(horse + way * 0.35, 0.2, fill=coat)
            sketch.circle(horse, 0.46, fill=coat)
        frost = shades.frost(colours) if foe.slowed else None  # (a slowed knight's rim)
        if foe.key == TROUBADOUR:
            faded = mix(colour, self.grass(colours), 0.55)
            sketch.circle(spot, size, fill=faded, line=frost or colour)
            lute = spot + across * (size + 0.1)
            sketch.circle(lute, 0.12, fill=colours.amber)
            sketch.line(lute, lute + way * 0.3, colour=colours.amber, width=sketch.pixels(0.05))
        else:
            rim = colours.text if foe.key == PLATE else mix(colour, colours.text, 0.4)
            sketch.circle(spot, size, fill=colour, line=frost or rim)
            if foe.key == PLATE:
                sketch.circle(spot, size + 0.02, line=rim)
                sketch.line(spot - way * size, spot + way * size, colour=rim,
                            width=sketch.pixels(0.09))  # fmt: skip
        visor = spot + way * (size * 0.55)
        sketch.line(visor - across * size * 0.5, visor + across * size * 0.5,
                    colour=colours.bg, width=sketch.pixels(0.07))  # fmt: skip
        if foe.key in NOBLES:
            _crown(sketch, spot, size)
            bar = (spot.x - size, spot.y - size - 0.4, size * 2, 0.18)
            gauge(sketch, *bar, value=foe.health, most=foe.rank.toughness,
                  fill=colours.red, words="")  # fmt: skip
        if foe.stunned:
            self.stars(sketch, game, spot, size)

    def flash(self, sketch: Sketch, game: DefenceGame[Any], flash: Flash) -> None:
        """Draw a chill, a burst or the roar, spreading as it ages (a bolt's the engine's)."""
        colours, spot, size, age = sketch.colours, flash.points[0], flash.size, flash.age
        if flash.look == CHILL:
            sketch.circle(spot, size * (0.5 + 0.5 * age), line=shades.frost(colours))
        elif flash.look == BURST:
            fill = mix(colours.amber, self.grass(colours), age)
            sketch.circle(spot, size / 2 * (0.6 + 0.4 * age), fill=fill, line=colours.red)
        elif flash.look == ROAR.key:
            sketch.circle(spot, 1.5 + size * age, line=colours.primary)
            sketch.circle(spot, 1.2 + size * age * 0.8, line=colours.primary)
        else:
            super().flash(sketch, game, flash)


def _crown(sketch: Sketch, spot: Vec, size: float) -> None:
    top = spot.y - size * 0.25
    half = size * 0.55
    points = [Vec(spot.x + dx * half, top + dy * size) for dx, dy in CROWN]
    sketch.shape(points, fill=sketch.colours.amber, line=sketch.colours.amber, width=1.0)
