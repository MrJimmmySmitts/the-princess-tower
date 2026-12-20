"""The knights come to rescue the princess, rank by rank (no toolkit).

Each rank is a defensekit :class:`~defensekit.foes.Rank`, and beating one leaves
what's under it, walking on: a cavalier unhorsed is a knight, a knight a squire,
a squire a page, and a page goes home. Each layer is a coin and a point; a knight
who reaches the tower costs the princess's patience a point for each of its layers
(:meth:`~defensekit.foes.Ladder.harm`).

Two marks change who can touch them: a **troubadour** is in disguise
(:data:`DISGUISED`), so only a dragon with keen eyes aims at one (though fire,
frost and thorns that land near one still harm it); **plate** is
:data:`FIREPROOF`, shrugging off every flame but the hottest. The three nobles at
the top take many hits each, and :data:`NOBLES` get a bar of their own over them.
"""

from __future__ import annotations

from defensekit.foes import Ladder, Rank

DISGUISED = "disguised"
FIREPROOF = "fireproof"

PAGE = "page"
SQUIRE = "squire"
KNIGHT = "knight"
CAVALIER = "cavalier"
TROUBADOUR = "troubadour"
PLATE = "plate"
BARON = "baron"
DUKE = "duke"
PRINCE = "prince"

RANKS = (
    Rank(PAGE, 2.4),
    Rank(SQUIRE, 2.9, becomes=(PAGE,)),
    Rank(KNIGHT, 3.3, becomes=(SQUIRE,)),
    Rank(CAVALIER, 4.6, becomes=(KNIGHT,)),
    Rank(TROUBADOUR, 3.0, becomes=(SQUIRE,), tags=frozenset({DISGUISED})),
    Rank(PLATE, 2.0, toughness=4, becomes=(KNIGHT, KNIGHT), tags=frozenset({FIREPROOF})),
    Rank(BARON, 1.5, toughness=40, becomes=(CAVALIER, CAVALIER, PLATE)),
    Rank(DUKE, 1.2, toughness=100, becomes=(BARON, BARON)),
    Rank(PRINCE, 0.9, toughness=300, becomes=(DUKE, DUKE)),
)
LADDER = Ladder(RANKS)
"""Every rank, weakest first."""
NOBLES = frozenset({BARON, DUKE, PRINCE})
"""The ranks drawn big, with a bar of their own."""
