"""What the princess says, when she can be bothered to (no toolkit).

She is not in need of rescue, and finds the whole business tiresome: a line as
each wave sets off (:func:`wave_line`), a word when a dragon can't go where it's
put (:data:`BLOCKED`), and a verdict when it's all over (:func:`ending`). The engine tells
:func:`says` what has happened, and she puts it in her own words.
"""

from __future__ import annotations

from typing import Any

from defensekit.defence import Defence
from defensekit.news import News
from defensekit.panel import Labels
from defensekit.placing import Blocked

from princesstower.waves import LAST

WAVE_LINES = (
    "A page. They have sent a page.",
    "More pages. How tiresome.",
    "Squires now. Someone tell them I'm reading.",
    "Do they never send a letter first?",
    "Knights. In armour. In this heat.",
    "I did not ask to be rescued. I asked for tea.",
    "They are trampling the lawn again.",
    "A troubadour. In disguise. Singing.",
    "They are all singing now. Wonderful.",
    "Horses, now. On the gravel.",
    "Do keep the noise down, darlings.",
    "Plate armour. Fireproof, apparently. How clever of them.",
    "My dragons are not impressed, and neither am I.",
    "That is a great many pages.",
    "If one more of them calls me 'fair maiden'...",
    "They have brought banners. Embroidered ones.",
    "One of them wrote me a poem. It did not scan.",
    "The Baron. He has been warned before.",
    "Is it Tuesday? It feels like a Tuesday.",
    "They keep coming. Like a rash.",
    "Two Barons. One was quite enough.",
    "I suppose they think this is romantic.",
    "Do try not to set the roses alight.",
    "The Duke. He owes Mother money.",
    "Barons, plural. Again.",
    "I have finished my book. Do hurry.",
    "Two Dukes. Someone is showing off.",
    "They will be telling stories about this. Inaccurate ones.",
    "Nearly done. I can feel it in my bones.",
    "Oh no. It's the Prince. He will want to talk.",
)
"""A line for each wave, as it sets off."""

BLOCKED = {
    Blocked.ROAD: "Not on the road, darling.",
    Blocked.OUTSIDE: "Inside the grounds, if you please.",
    Blocked.CROWDED: "Too close to another dragon.",
}
"""Why a dragon can't go where it's put."""
TOO_DEAR = "We can't afford that."
NOT_HATCHED = "That one hasn't hatched yet: level {level}."
TAP_AGAIN = "Tap there again to place it."
TAP_TO_SELL = "Again to sell, for {coin}."
ROAR_RESTING = "She's getting her breath back."
SHUT = "Only one path goes that far."
TOP = "It can't learn any more."
LEAK = "One got to the door. I've sent it away, but really."
READY = "Place a dragon, then send the first wave"
HINT = "Pick a dragon from the roost, then a spot on the grass."
LABELS = Labels(hint=HINT, over="That's that", learnt="Learnt")
"""The panel's own words, where they're hers."""
SHOWN_LEAKS = 3  # leak lines said in a game, at most (after that, she sighs quietly)


def wave_line(number: int) -> str:
    """Return what she says as wave ``number`` sets off."""
    return WAVE_LINES[min(max(number, 1), len(WAVE_LINES)) - 1]


def ending(*, won: bool, wave: int) -> str:
    """Return her verdict on a game won, or lost at ``wave``."""
    if won:
        return "They've all gone home. Finally, some peace."
    if wave >= LAST - 2:
        return "Rescued, at the very last. How dreadfully romantic."
    if wave <= 3:
        return "Rescued by a page. I shall never live it down."
    return "Rescued. Against my will, and in poor taste."


PLAIN = {
    News.DEAR: TOO_DEAR,
    News.TOP: TOP,
    News.SHUT: SHUT,
    News.AGAIN: TAP_AGAIN,
    News.RESTING: ROAR_RESTING,
}
"""What she always says the same."""


def says(news: News, about: Any, game: Defence[Any]) -> str:
    """Return what she says of ``news`` (``""``: nothing)."""
    if news is News.SENT:
        return wave_line(about)
    if news in (News.WON, News.LOST):
        return ending(won=news is News.WON, wave=about)
    if news is News.LEAKED:
        return LEAK if game.leaks <= SHOWN_LEAKS else ""
    if news is News.BLOCKED:
        return BLOCKED[about]
    if news is News.LOCKED:
        return NOT_HATCHED.format(level=about.level)
    if news is News.SURE:
        return TAP_TO_SELL.format(coin=about)
    return PLAIN[news]
