"""The drawing: the grounds, every knight and dragon, the panel, the card, and the end."""

from __future__ import annotations

import unittest
from typing import Any

from arcadekit.vector import Vec
from defensekit.towers import Kind
from games import beside, calm_wave, stood
from sketches import Recorder

from princesstower.dragons import EMBER, HEARTH, HOARD, KINDS
from princesstower.drawing import shades
from princesstower.drawing.look import TowerLook
from princesstower.knights import LADDER
from princesstower.princess import Princess
from princesstower.siege import Siege
from princesstower.spec import SPEC

SPOTS = (
    Vec(5.5, 4.5),
    Vec(10.5, 4.5),
    Vec(14.5, 4.5),
    Vec(10.5, 8.5),
    Vec(8.2, 4.5),
    Vec(14.5, 8.5),
)


def drawn(game: Siege) -> Recorder:
    sketch = Recorder()
    SPEC.draw(sketch, game)  # type: ignore[arg-type]
    return sketch


def busy(*, upright: bool = False) -> Siege:
    """Return a game in the thick of it: every dragon, every knight, and everything flying."""
    game = Siege(1, princess=Princess(5), upright=upright)
    for kind, spot in zip(KINDS, SPOTS, strict=True):
        stood(game, kind, (0, 2), Vec(spot.y, spot.x) if upright else spot)
    calm_wave(game)
    for tower in list(game.battle.towers):
        beside(game, tower, "duke")
    for n, key in enumerate(LADDER.ranks):
        foe = game.battle.horde.add(key, 2.0 + n * 3)
        foe.slow_down(0.5, 1000 * (n % 3 == 1))
        foe.stun(1000 * (n % 3 == 2))
    for _ in range(30):
        game.step()
    return game


def foe_drawn(rank: str, *, slowed: bool = False, stunned: bool = False) -> Recorder:
    """Return one knight, drawn."""
    game, sketch = Siege(1), Recorder()
    foe = game.battle.horde.add(rank, 5.0)
    foe.slow_down(0.5, 100 * slowed)
    foe.stun(100 * stunned)
    TowerLook().foe(sketch, game, foe)  # type: ignore[arg-type]
    return sketch


class DrawingTests(unittest.TestCase):
    def test_ready_it_shows_the_roost_coin_and_the_first_wave(self) -> None:
        words = drawn(Siege(1)).words()
        self.assertIn("650", " ".join(words))
        self.assertIn("Send wave 1", words)
        for kind in KINDS[:3]:
            self.assertIn(kind.name, words)

    def test_in_the_thick_of_it_everything_is_drawn(self) -> None:
        for upright in (False, True):
            with self.subTest(upright=upright):
                game = busy(upright=upright)
                looks = {flash.look for flash in game.battle.flashes}
                self.assertLessEqual({"chill", "bolt"}, looks)
                self.assertTrue(game.battle.traps)
                sketch = drawn(game)
                self.assertGreater(sketch.kinds().count("circle"), 40)
                self.assertIn("Roar", " ".join(sketch.words()))

    def test_a_knight_s_rank_and_state_show(self) -> None:
        plain = len(foe_drawn("page").calls)
        for rank in ("cavalier", "troubadour", "plate", "baron", "duke", "prince"):
            self.assertGreater(len(foe_drawn(rank).calls), plain, rank)
        self.assertEqual(len(foe_drawn("page", stunned=True).calls), plain + 3, "stars")
        frost = shades.frost(Recorder().colours)
        self.assertIn(frost, repr(foe_drawn("page", slowed=True).calls))
        self.assertNotIn(frost, repr(foe_drawn("page").calls))

    def test_her_old_dragon_lifts_her_head_to_roar(self) -> None:
        game = Siege(1)
        resting = drawn(game).kinds().count("circle")
        assert game.power is not None
        game.power.held = game.power.full
        self.assertGreater(drawn(game).kinds().count("circle"), resting)

    def test_a_picked_dragon_shows_its_card(self) -> None:
        for upright in (False, True):
            with self.subTest(upright=upright):
                game = busy(upright=upright)
                game.picked = stood(game, EMBER, (3, 1))
                words = " ".join(drawn(game).words())
                for word in ("Ember", "Sell", "First", "Learnt"):
                    self.assertIn(word, words)
                game.picked = next(t for t in game.battle.towers if t.kind is HOARD)
                self.assertIn("Hoard", " ".join(drawn(game).words()))

    def test_a_dragon_being_placed_shows_where(self) -> None:
        for upright in (False, True):
            game = Siege(1, upright=upright)
            before = len(drawn(game).calls)
            game.pick_kind(EMBER)
            game.ghost = game.battle.track.at(3.0)
            self.assertGreater(len(drawn(game).calls), before)

    def test_hearth_glows_and_a_warmed_dragon_is_marked(self) -> None:
        def shapes(*kinds: Kind[Any]) -> int:
            game = Siege(1, princess=Princess(5))
            for kind, spot in zip(kinds, (SPOTS[1], SPOTS[4]), strict=False):
                stood(game, kind, (0, 0), spot)
            return len(drawn(game).calls)

        alone, ember, hoard = shapes(HEARTH), shapes(EMBER), shapes(HOARD)
        self.assertEqual(alone, hoard + 1, "her ring of glow")
        marked = shapes(EMBER, HEARTH) - alone - (ember - shapes())
        self.assertEqual(marked, 2, "an arrowhead over the one she warms")

    def test_over_her_verdict_is_written_with_the_score(self) -> None:
        game = Siege(1)
        calm_wave(game)
        game.score, game.lives = 1234, 1
        game.battle.horde.add("plate", game.battle.track.length - 0.01)
        game.step()
        words = " ".join(drawn(game).words())
        for part in ("That's that", "1,234", "Rescued"):
            self.assertIn(part, words)


if __name__ == "__main__":
    unittest.main()
