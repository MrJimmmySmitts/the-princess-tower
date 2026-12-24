"""What the player tells the game: clicks and taps on the field and the panel, and keys.

On the field, with a dragon picked from the roost, a click places it there (the
mouse shows where first); on a phone, the first tap shows where and its reach, and
a second tap on the same spot places it, so a thumb never drops one by mistake.
Without one picked, a click on a dragon opens its card, and anywhere else closes
it. Selling asks twice. The right button (or X) lets go of whatever is picked.

The keys: Enter sends the next wave, ← and → go through the roost, ↑ and ↓ buy the
picked dragon's next tier on its first and second path, T changes its aim, F the
speed and R roars.
"""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING

from arcadekit.core import Control, steps
from arcadekit.entities import in_reach, nearest
from arcadekit.vector import Vec
from defensekit.placing import blocked
from defensekit.tiers import Shut

from princesstower.dragon import Dragon
from princesstower.dragons import AIMED, KINDS, SIZE, Kind
from princesstower.drawing.panel import piece_at
from princesstower.grounds import ROAD
from princesstower.layout import AIM, PATHS, ROAR, ROOST, SELL, SEND, SPEED
from princesstower.words import (
    BLOCKED,
    NOT_HATCHED,
    ROAR_RESTING,
    SHUT,
    TAP_AGAIN,
    TAP_TO_SELL,
    TOO_DEAR,
    TOP,
)

if TYPE_CHECKING:
    from princesstower.siege import Siege

KEEP_ROOM = 2.1  # the room the tower and the old dragon curled round it take
SAME_SPOT = 0.9  # how near a second tap must be to the first to place the dragon there
SELL_WAIT = steps(3.0)


def let_go(game: Siege) -> None:
    """Let go of the dragon being placed, and close the card."""
    game.placing = None
    game.ghost = None
    game.picked = None
    game.selling = 0


def pick_kind(game: Siege, kind: Kind) -> None:
    """Pick ``kind`` from the roost to place (picked again: let it go)."""
    if not game.princess.hatched(kind):
        game.say(NOT_HATCHED.format(level=kind.level))
        return
    again = game.placing is kind
    let_go(game)
    if not again:
        game.placing = kind


def where_blocked(game: Siege, spot: Vec) -> str:
    """Return why the dragon being placed can't go at ``spot`` (``""``: it can)."""
    others = [(dragon.position, dragon.radius) for dragon in game.battle.dragons]
    others.append((game.tower, KEEP_ROOM))  # the tower, and the old dragon round it
    why = blocked(
        spot, SIZE, field=game.layout.area, roads=[game.battle.track], road_width=ROAD,
        others=others,
    )  # fmt: skip
    return "" if why is None else BLOCKED[why]


def place(game: Siege, spot: Vec) -> Dragon | None:
    """Place the dragon picked at ``spot``, if it can go there and is paid for; return it."""
    kind = game.placing
    if kind is None:
        return None
    why = where_blocked(game, spot)
    if why:
        game.say(why)
        return None
    if game.coin < kind.cost:
        game.say(TOO_DEAR)
        return None
    game.coin -= kind.cost
    game.placed += 1
    dragon = Dragon(kind, spot, game.placed)
    game.battle.add(dragon)
    game.placing = None
    game.ghost = None
    return dragon


def dragon_at(game: Siege, spot: Vec) -> Dragon | None:
    """Return the dragon at ``spot`` on the field (``None``: grass, or the road)."""
    return nearest(in_reach(game.battle.dragons, spot, 0.2), spot)


def buy(game: Siege, path: int) -> None:
    """Buy the picked dragon's next tier on ``path``, if it can learn it and it's paid for."""
    dragon = game.picked
    if dragon is None:
        return
    why = dragon.kind.paths.shut(dragon.levels, path)
    if why is not None:
        game.say(TOP if why is Shut.TOP else SHUT)
        return
    tier = dragon.kind.paths.paths[path][dragon.levels[path]]
    if game.coin < tier.cost:
        game.say(TOO_DEAR)
        return
    game.coin -= tier.cost
    dragon.buy(path, game.battle.track)


def change_aim(game: Siege) -> None:
    """Turn the picked dragon's aim to the next (only those that aim at one knight have one)."""
    dragon = game.picked
    if dragon is not None and dragon.kind.key in AIMED:
        dragon.aim = dragon.aim.next()


def sell(game: Siege) -> None:
    """Sell the picked dragon: the first time asks, the second (soon after) sells."""
    dragon = game.picked
    if dragon is None:
        return
    if not game.selling:
        game.selling = SELL_WAIT
        game.say(TAP_TO_SELL.format(coin=dragon.worth))
        return
    game.coin += dragon.worth
    game.battle.remove(dragon)
    let_go(game)


def send_or_auto(game: Siege) -> None:
    """Send the next wave; while one is on, turn Auto (the next coming by itself) on or off."""
    if game.fighting:
        game.auto = not game.auto
    else:
        game.send()


def roar(game: Siege) -> None:
    """Have the old dragon roar, or say she can't yet."""
    if game.roar_ready and game.fighting:
        game.roar()
    elif not game.roar_ready:
        game.say(ROAR_RESTING)


def _cycle(game: Siege, by: int) -> None:
    roost = game.princess.roost
    index = roost.index(game.placing) if game.placing in roost else (-1 if by > 0 else 0)
    pick_kind(game, roost[(index + by) % len(roost)])


def key(game: Siege, control: Control) -> None:
    """React to ``control`` (see the module's docstring for the keys)."""
    actions = {
        Control.ACTION: lambda: send_or_auto(game),
        Control.ALT: lambda: let_go(game),
        Control.BOOST: lambda: setattr(game, "fast", not game.fast),
        Control.USE: lambda: roar(game),
        Control.LEFT: lambda: _cycle(game, -1),
        Control.RIGHT: lambda: _cycle(game, 1),
        Control.UP: lambda: buy(game, 0),
        Control.DOWN: lambda: buy(game, 1),
        Control.DASH: lambda: change_aim(game),
    }
    action = actions.get(control)
    if action is not None:
        action()


def hover(game: Siege, spot: Vec) -> None:
    """Show where the dragon being placed would go, under the mouse (never on a phone)."""
    if game.placing is not None and not game.layout.upright:
        game.ghost = spot if game.layout.field.holds(spot) else None


def _on_field(game: Siege, spot: Vec) -> None:
    if game.placing is None:
        game.picked = dragon_at(game, spot)
        game.selling = 0
        return
    if not game.layout.upright:
        place(game, spot)
        return
    if game.ghost is not None and (spot - game.ghost).length <= SAME_SPOT:
        place(game, game.ghost)
        return
    game.ghost = spot
    game.say(where_blocked(game, spot) or TAP_AGAIN)


def _on_panel(game: Siege, spot: Vec) -> None:
    """Do what the piece of the panel at ``spot`` does, if there's one that does anything."""
    does: dict[str, Callable[[], None]] = {
        SEND: lambda: send_or_auto(game),
        SPEED: lambda: setattr(game, "fast", not game.fast),
        ROAR: lambda: roar(game),
        PATHS[0]: lambda: buy(game, 0),
        PATHS[1]: lambda: buy(game, 1),
        AIM: lambda: change_aim(game),
        SELL: lambda: sell(game),
        **{key: partial(pick_kind, game, kind) for key, kind in zip(ROOST, KINDS, strict=True)},
    }
    action = does.get(piece_at(game, spot) or "")
    if action is not None:
        action()


def point(game: Siege, spot: Vec, *, alt: bool) -> None:
    """React to a click or tap at ``spot``; ``alt`` (the right button) lets go of what's picked."""
    if alt:
        let_go(game)
    elif game.layout.field.holds(spot):
        _on_field(game, spot)
    else:
        _on_panel(game, spot)
