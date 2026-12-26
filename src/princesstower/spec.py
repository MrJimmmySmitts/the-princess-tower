"""The game as arcadeshell's screens show it: :data:`SPEC` and :data:`PHONE` (no toolkit).

One :class:`~arcadeshell.spec.GameSpec` for the computer (the grounds laid out
wide, the panel beside them) and a copy for the phone (upright, the panel
beneath): alloengine's for a tower defence, with the three grounds and how to play. An app that
brings the game into its own (with its own key, name or level) makes a copy with
:func:`dataclasses.replace`.
"""

from __future__ import annotations

from dataclasses import replace

from alloengine.defence import defence_spec
from arcadeshell.spec import GameSpec, split_variant

from princesstower.grounds import VARIANTS
from princesstower.princess import Princess
from princesstower.siege import CHALLENGES, UPRIGHT, WIDE, Siege
from princesstower.words import READY


def make(seed: int, variant: str, princess: Princess | None = None) -> Siege:
    """Return a new game on the grounds of ``variant``, as hard as it says, laid out wide."""
    ground, challenge = split_variant(variant)
    return Siege(seed, ground, princess, challenge=challenge)


def make_upright(seed: int, variant: str, princess: Princess | None = None) -> Siege:
    """Return a new game on the grounds of ``variant``, as hard as it says, upright for a phone."""
    ground, challenge = split_variant(variant)
    return Siege(seed, ground, princess, challenge=challenge, upright=True)


CONTROLS = (
    "Click a dragon in the roost, then the grass, to place it  ·  click a dragon to see its"
    " card: upgrades, aim, sale  ·  right-click or X lets go  ·  Enter sends the next wave"
    "  ·  ← → pick a dragon, ↑ ↓ buy its upgrades, T aims, F speeds up, R roars"
    "  ·  on Hard, faster knights and less coin"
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
    " brambles on the road. Storm's bolts leap from knight to knight. Hearth"
    " makes the dragons near it breathe more often. Hoard brings coin"
    " after each wave.",
    "Troubadours are knights in disguise: only keen eyes aim at them (Ember's Keen eyes,"
    " and every Storm), though a chill, a burst or a thorn finds them all the same.",
    "Send each wave when you're ready, or turn on Auto during one and the next follows by"
    " itself. Fast plays twice as quick. Roar, once your old dragon has her breath back,"
    " stuns every knight and knocks one layer off each.",
    "On Hard the knights are a quarter faster, and there's a quarter less coin to start and for"
    " each wave held. Its records are its own.",
    "Hold thirty waves and they give up. Your level hatches dragons (Storm at 3, Hearth"
    " at 4, Hoard at 5), brings a little more coin to start, and at 7 a quicker roar.",
)
"""How to play, on the phone."""

SPEC: GameSpec[Siege] = defence_spec(
    "princesstower",
    "The Princess' Tower",
    make,
    WIDE,
    icon="🏰",
    ready=READY + " (Enter)",
    touch_ready=READY,
    variants=VARIANTS,
    challenges=CHALLENGES,
    status_caption="PATIENCE",
    controls=CONTROLS,
    touch_help=TOUCH_HELP,
)
"""The grounds laid out wide, the Moat first."""
PHONE: GameSpec[Siege] = replace(SPEC, make=make_upright, banner_at=UPRIGHT.banner_at)
"""The same, upright, to fill a phone held the usual way."""
