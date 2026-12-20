"""The game as arcadeshell's screens show it: :data:`SPEC` and :data:`PHONE` (no toolkit).

One :class:`~arcadeshell.spec.GameSpec` for the computer (the grounds laid out
wide, the panel beside them) and a copy for the phone (upright, the panel
beneath): the three grounds, the drawing, the keys and how to play. An app that
brings the game into its own (with its own key, name or level) makes a copy with
:func:`dataclasses.replace`.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace

from arcadekit.core import Control
from arcadeshell.spec import GameSpec

from princesstower.drawing.game import draw_game
from princesstower.grounds import VARIANTS
from princesstower.layout import layout_for
from princesstower.princess import Princess
from princesstower.siege import Siege
from princesstower.words import READY


def make(seed: int, variant: str, princess: Princess | None = None) -> Siege:
    """Return a new game on the grounds ``variant``, laid out wide."""
    return Siege(seed, variant, princess)


def make_upright(seed: int, variant: str, princess: Princess | None = None) -> Siege:
    """Return a new game on the grounds ``variant``, laid out upright for a phone."""
    return Siege(seed, variant, princess, upright=True)


def says(game: Siege) -> str:
    """Return what the princess is saying, for the banner."""
    return game.words()


def patience(game: Siege) -> str:
    """Return the patience she has left, for the score bar."""
    return str(game.patience)


KEYS: Mapping[str, Control] = {
    "Return": Control.ACTION,  # the next wave (once it's over, a new game)
    "Enter": Control.ACTION,
    "X": Control.ALT,
    "Left": Control.LEFT,
    "A": Control.LEFT,
    "Right": Control.RIGHT,
    "D": Control.RIGHT,
    "Up": Control.UP,
    "W": Control.UP,
    "Down": Control.DOWN,
    "S": Control.DOWN,
    "T": Control.DASH,
    "F": Control.BOOST,
    "R": Control.USE,
}
"""Enter sends a wave; the arrows (or WASD) pick a dragon and buy its tiers."""

CONTROLS = (
    "Click a dragon in the roost, then the grass, to place it  ·  click a dragon to see its"
    " card: upgrades, aim, sale  ·  right-click or X lets go  ·  Enter sends the next wave"
    "  ·  ← → pick a dragon, ↑ ↓ buy its upgrades, T aims, F speeds up, R roars"
)
"""How to play, on the desktop."""
TOUCH_HELP = (
    "Knights keep coming to rescue you. You would rather they didn't. Your baby dragons"
    " see them off; a knight who reaches the door costs your patience, and with none left"
    " you are rescued.",
    "Tap a dragon in the roost, then tap the grass to see where it would go and how far it"
    " reaches. Tap the same spot again to place it. Not on the road.",
    "Tap a dragon on the field for its card: buy its upgrades, change what it aims at"
    " (the first knight, the last, the strongest or the closest), or sell it (tap Sell"
    " twice). Tap the grass to close it.",
    "Each dragon has two upgrade paths. Either may take its first tier, but only one goes"
    " further.",
    "Ember spits fire, which plate shrugs off. Frost slows everything near it. Moss drops"
    " brambles on the road. Storm's bolts leap from knight to knight. Hoard brings coin"
    " after each wave.",
    "Troubadours are knights in disguise: only keen eyes aim at them (Ember's Keen eyes,"
    " and every Storm), though a chill, a burst or a thorn finds them all the same.",
    "Send each wave when you're ready, or turn on Auto during one and the next follows by"
    " itself. Fast plays twice as quick. Roar, once your old dragon has her breath back,"
    " stuns every knight and knocks one layer off each.",
    "Hold thirty waves and they give up. Your level hatches dragons (Storm at 3, Hoard at"
    " 5), brings a little more coin to start, and at 7 a quicker roar.",
)
"""How to play, on the phone."""

SPEC: GameSpec[Siege] = GameSpec(
    key="princesstower",
    name="The Princess' Tower",
    make=make,
    draw=draw_game,
    icon="🏰",
    ready=READY + " (Enter)",
    variants=VARIANTS,
    status_caption="PATIENCE",
    status=patience,
    over_banner=False,
    banner_at=layout_for().banner_at,
    says=says,
    controls=CONTROLS,
    keys=KEYS,
    follows_mouse=True,
    touch_help=TOUCH_HELP,
    touch_ready=READY,
    taps=True,
)
"""The grounds laid out wide, the Moat first."""
PHONE: GameSpec[Siege] = replace(
    SPEC, make=make_upright, banner_at=layout_for(upright=True).banner_at
)
"""The same, upright, to fill a phone held the usual way."""
