"""The tower drawn: the keep, the princess, and her old dragon curled round it (no toolkit).

All of it is simple shapes. The tower is a round keep seen from above, its battlements
round the rim; the princess a face and a crown on its roof; her old dragon curled round
it, her head lifted (and ringed) while she has the breath to roar.
"""

from __future__ import annotations

import itertools
import math

from arcadekit.vector import Vec
from sketchkit.palette import mix
from sketchkit.sketch import Sketch

from princesstower.drawing import shades

KEEP = 1.25  # the tower's radius
CRENELS = 10
COILS = 8  # the old dragon's body, in pieces


def keep(sketch: Sketch, door: Vec, *, roars: bool) -> None:
    """Draw the keep at ``door``, the princess on top and her dragon round it, ready to roar."""
    colours = sketch.colours
    _old_dragon(sketch, door, roars=roars)
    sketch.circle(door, KEEP, fill=colours.raised, line=colours.muted)
    for n in range(CRENELS):
        angle = 2 * math.pi * n / CRENELS
        spot = door + Vec(math.cos(angle), math.sin(angle)) * (KEEP - 0.12)
        sketch.box(spot.x - 0.13, spot.y - 0.13, 0.26, 0.26, fill=colours.border, radius=0.04)
    sketch.circle(door, KEEP * 0.62, fill=colours.surface, line=colours.border)
    face = door + Vec(0, 0.12)
    sketch.circle(face, 0.3, fill=mix(colours.amber, colours.surface, 0.55), line=colours.muted)
    crown = [door + Vec(x, y) for x, y in
             ((-0.28, -0.2), (-0.28, -0.5), (-0.14, -0.33), (0, -0.56), (0.14, -0.33),
              (0.28, -0.5), (0.28, -0.2))]  # fmt: skip
    sketch.shape(crown, fill=colours.amber, line=colours.amber, width=1.0)


def _old_dragon(sketch: Sketch, door: Vec, *, roars: bool) -> None:
    """Draw the old dragon curled round the keep: a tapering body, wings, and her head."""
    colours = sketch.colours
    colour = colours.primary
    around = KEEP + 0.4
    start, sweep = math.pi * 0.3, math.pi * 1.35
    spine = [door + Vec(math.cos(a), math.sin(a)) * around
             for a in (start + sweep * n / COILS for n in range(COILS + 1))]  # fmt: skip
    wing = shades.wing(colour, colours)
    middle = spine[COILS // 2]
    out = (middle - door).normalised()
    along = out.perpendicular()
    for sign in (1, -1):
        root = middle + along * (0.45 * sign)
        sketch.shape([root, middle + out * 1.1 + along * (0.9 * sign), middle + out * 0.3],
                     fill=wing, line=colour)  # fmt: skip
    for n, (a, b) in enumerate(itertools.pairwise(spine)):
        thick = 0.62 - 0.45 * n / COILS
        sketch.line(a, b, colour=colour, width=sketch.pixels(thick))
    face = (spine[0] - spine[1]).normalised()
    head = spine[0] + face * 0.35
    side = face.perpendicular()
    for sign in (1, -1):
        horn = head - face * 0.15 + side * (0.25 * sign)
        sketch.shape([horn, horn - face * 0.4 + side * (0.12 * sign), horn + side * (0.1 * sign)],
                     fill=colours.amber, line=colours.amber, width=1.0)  # fmt: skip
    if roars:
        sketch.circle(head, 0.8, line=colour)
    sketch.circle(head, 0.48, fill=colour, line=mix(colour, colours.text, 0.35))
    for sign in (1, -1):
        sketch.circle(head + face * 0.18 + side * (0.17 * sign), 0.07, fill=colours.bg)
