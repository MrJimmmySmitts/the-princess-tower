"""The colours everything is drawn in, from the theme's own (no toolkit, and never a number).

Every colour here is one of the palette's, or two of them mixed, so the game draws
as well in an app's own theme as in its own. Frost has no colour of its own in a
palette: green and purple mixed make a cold blue.
"""

from __future__ import annotations

from sketchkit.palette import Palette, mix

from princesstower.knights import (
    BARON,
    CAVALIER,
    DUKE,
    KNIGHT,
    PAGE,
    PLATE,
    PRINCE,
    SQUIRE,
    TROUBADOUR,
)


def frost(colours: Palette) -> str:
    """Return frost's colour: a cold blue."""
    return mix(colours.green, colours.purple, 0.5)


def dragon(key: str, colours: Palette) -> str:
    """Return the colour of a dragon of kind ``key``."""
    shades = {
        "ember": colours.red,
        "frost": frost(colours),
        "moss": colours.green,
        "storm": colours.purple,
        "hearth": mix(colours.amber, colours.text, 0.6),
        "hoard": colours.amber,
    }
    return shades.get(key, colours.primary)


def knight(key: str, colours: Palette) -> str:
    """Return the colour of a knight of rank ``key``: its surcoat."""
    shades = {
        PAGE: colours.muted,
        SQUIRE: mix(colours.green, colours.muted, 0.35),
        KNIGHT: frost(colours),
        CAVALIER: colours.amber,
        TROUBADOUR: colours.purple,
        PLATE: colours.raised,
        BARON: colours.red,
        DUKE: mix(colours.red, colours.purple, 0.5),
        PRINCE: colours.primary,
    }
    return shades.get(key, colours.muted)


def lawn(colours: Palette) -> str:
    """Return the grass."""
    return mix(colours.surface, colours.green, 0.07)


def wing(colour: str, colours: Palette) -> str:
    """Return a wing of a creature drawn in ``colour``: paler, toward the grass."""
    return mix(colour, lawn(colours), 0.4)
