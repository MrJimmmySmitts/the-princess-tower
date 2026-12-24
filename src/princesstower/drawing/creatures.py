"""The knights and the dragons drawn, and what flies between them (no toolkit).

A knight is a helmet seen from above in its rank's colour, its visor facing the
way it walks: a cavalier rides a horse, plate shines with a heavy rim, a
troubadour is drawn faint (in disguise) with a lute, and the nobles are big and
crowned, with a bar for the hits their rank has left. A slowed knight's rim is
frost, and a stunned one has stars.

A dragon is a body and a head, wings swept back from the way it last breathed,
its tiers as pips beneath. Fireballs, brambles, bolts, chills, bursts and the
roar are circles and lines.
"""

from __future__ import annotations

import math

from arcadekit.vector import Vec
from defensekit.foes import Foe
from sketchkit.hud import gauge
from sketchkit.palette import mix
from sketchkit.sketch import Sketch

from princesstower.dragon import Dragon
from princesstower.dragons import SIZE, Kind
from princesstower.drawing import shades
from princesstower.knights import CAVALIER, NOBLES, PLATE, PRINCE, TROUBADOUR
from princesstower.missiles import Fireball, Look, Mark, Pile
from princesstower.siege import Siege

HELM = {CAVALIER: 0.34, PLATE: 0.4, "baron": 0.6, "duke": 0.75, PRINCE: 0.9}
"""A rank's helmet size, where it isn't :data:`HELM_SIZE`."""
HELM_SIZE = 0.33
CROWN = ((-1, 0), (-1, -0.55), (-0.5, -0.25), (0, -0.7), (0.5, -0.25), (1, -0.55), (1, 0))
"""A noble's crown: points across and up, in shares of its helmet."""
BODY = 0.42
HEAD = 0.24
PIP = 0.08


def _size(foe: Foe) -> float:
    return HELM.get(foe.key, HELM_SIZE)


def knight(sketch: Sketch, game: Siege, foe: Foe) -> None:
    """Draw one knight where it walks."""
    colours = sketch.colours
    spot = foe.position
    way = game.battle.track.heading(foe.distance)
    across = way.perpendicular()
    size = _size(foe)
    colour = shades.knight(foe.key, colours)
    if foe.key == CAVALIER:
        horse = spot - way * 0.2
        sketch.circle(horse + way * 0.35, 0.2, fill=mix(colours.amber, colours.text, 0.35))
        sketch.circle(horse, 0.46, fill=mix(colours.amber, colours.text, 0.35))
    frost = shades.frost(colours) if foe.slowed else None  # (a slowed knight's rim)
    if foe.key == TROUBADOUR:
        faded = mix(colour, shades.lawn(colours), 0.55)
        sketch.circle(spot, size, fill=faded, line=frost or colour)
        lute = spot + across * (size + 0.1)
        sketch.circle(lute, 0.12, fill=colours.amber)
        sketch.line(lute, lute + way * 0.3, colour=colours.amber, width=sketch.pixels(0.05))
    else:
        rim = colours.text if foe.key == PLATE else mix(colour, colours.text, 0.4)
        thick = sketch.pixels(0.09 if foe.key == PLATE else 0.04)
        sketch.circle(spot, size, fill=colour, line=frost or rim)
        if foe.key == PLATE:
            sketch.circle(spot, size + 0.02, line=rim)
            sketch.line(spot - way * size, spot + way * size, colour=rim, width=thick)
    visor = spot + way * (size * 0.55)
    sketch.line(visor - across * size * 0.5, visor + across * size * 0.5,
                colour=colours.bg, width=sketch.pixels(0.07))  # fmt: skip
    if foe.key in NOBLES:
        _crown(sketch, spot, size)
        bar = size * 2
        gauge(sketch, spot.x - bar / 2, spot.y - size - 0.4, bar, 0.18,
              value=foe.health, most=foe.rank.toughness, fill=colours.red, words="")  # fmt: skip
    if foe.stunned:
        for n in range(3):
            angle = game.ticks * 0.08 + n * 2 * math.pi / 3
            star = spot + Vec(math.cos(angle), math.sin(angle)) * (size + 0.12)
            sketch.circle(star, 0.06, fill=colours.amber)


def _crown(sketch: Sketch, spot: Vec, size: float) -> None:
    top = spot.y - size * 0.25
    half = size * 0.55
    points = [Vec(spot.x + dx * half, top + dy * size) for dx, dy in CROWN]
    sketch.shape(points, fill=sketch.colours.amber, line=sketch.colours.amber, width=1.0)


def dragon_shape(
    sketch: Sketch, kind: Kind, spot: Vec, facing: Vec, *, tiers: int = 0, faint: bool = False
) -> None:
    """Draw a dragon of ``kind`` at ``spot`` facing ``facing`` (``faint``: one not placed yet)."""
    colours = sketch.colours
    colour = shades.dragon(kind.key, colours)
    if faint:
        colour = mix(colour, shades.lawn(colours), 0.5)
    back = -facing
    side = facing.perpendicular()
    wing = shades.wing(colour, colours)
    for sign in (1, -1):
        tip = spot + side * (0.62 * sign) + back * 0.35
        root = spot + side * (0.12 * sign)
        sketch.shape([root + facing * 0.15, tip, root + back * 0.3], fill=wing, line=colour)
    sketch.line(spot + back * BODY, spot + back * 0.78 + side * 0.18, colour=colour,
                width=sketch.pixels(0.11))  # fmt: skip
    sketch.circle(spot, BODY, fill=colour, line=mix(colour, colours.text, 0.35))
    head = spot + facing * (BODY + 0.05)
    sketch.circle(head, HEAD, fill=colour, line=mix(colour, colours.text, 0.35))
    for sign in (1, -1):
        sketch.circle(head + facing * 0.08 + side * (0.1 * sign), 0.05, fill=colours.bg)
    for n in range(tiers):
        x = spot.x + (n - (tiers - 1) / 2) * PIP * 2.6
        sketch.circle(Vec(x, spot.y + SIZE + 0.1), PIP, fill=colours.primary)


def dragon(sketch: Sketch, game: Siege, placed: Dragon) -> None:
    """Draw a dragon on the field (its reach too, while its card is open)."""
    if placed is game.picked:
        sketch.circle(placed.position, placed.stats.reach, line=sketch.colours.primary)
    dragon_shape(sketch, placed.kind, placed.position, placed.facing, tiers=placed.tiers)


def ghost(sketch: Sketch, game: Siege, spot: Vec, *, fits: bool) -> None:
    """Draw the dragon being placed where it would go: its reach, green if it fits, red if not."""
    kind = game.placing
    if kind is None:
        return
    colours = sketch.colours
    reach = kind.base.reach
    sketch.circle(spot, reach, line=colours.green if fits else colours.red)
    if not fits:
        sketch.circle(spot, SIZE, line=colours.red)
    dragon_shape(sketch, kind, spot, Vec(0.0, 1.0), faint=True)


def fireball(sketch: Sketch, ball: Fireball) -> None:
    """Draw a fireball in flight."""
    colours = sketch.colours
    size = 0.2 if ball.burst else 0.15
    sketch.circle(ball.spot, size, fill=colours.amber, line=colours.red)


def pile(sketch: Sketch, brambles: Pile) -> None:
    """Draw a pile of brambles on the road, thinner as its thorns go."""
    colours = sketch.colours
    spot = brambles.spot
    sketch.circle(spot, 0.3, fill=shades.wing(colours.green, colours), line=colours.green)
    spikes = min(brambles.thorns, 6)
    for n in range(spikes):
        angle = n * 2 * math.pi / max(spikes, 1)
        way = Vec(math.cos(angle), math.sin(angle))
        sketch.line(spot + way * 0.12, spot + way * 0.38, colour=colours.green,
                    width=sketch.pixels(0.06))  # fmt: skip


def mark(sketch: Sketch, now: int, flash: Mark) -> None:
    """Draw a flash: a bolt, a chill, a burst or the roar, fading as it ages."""
    colours = sketch.colours
    age = flash.age(now)
    first = flash.points[0]
    if flash.look is Look.BOLT:
        for a, b in zip(flash.points, flash.points[1:], strict=False):
            sketch.line(a, b, colour=colours.purple, width=sketch.pixels(0.16))
            sketch.line(a, b, colour=colours.text, width=sketch.pixels(0.05))
    elif flash.look is Look.CHILL:
        sketch.circle(first, flash.size * (0.5 + 0.5 * age), line=shades.frost(colours))
    elif flash.look is Look.BURST:
        fill = mix(colours.amber, shades.lawn(colours), age)
        sketch.circle(first, flash.size / 2 * (0.6 + 0.4 * age), fill=fill, line=colours.red)
    else:
        sketch.circle(first, 1.5 + flash.size * age, line=colours.primary)
        sketch.circle(first, 1.2 + flash.size * age * 0.8, line=colours.primary)
