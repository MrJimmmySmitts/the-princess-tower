"""The Princess' Tower inside another app (Number Go Up): all it takes, in one place (no toolkit).

The game itself, without the standalone save, its progress or its keeper
(:mod:`princesstower.keeper`, :mod:`princesstower.save`) and without the apps
(:mod:`princesstower.desktop`, :mod:`princesstower.phone`): the host app keeps its
own player, save and menus.

- :data:`SPEC` (the grounds wide, for a computer) and :data:`PHONE` (upright).
- :class:`Princess` (who's in the tower: her level).
- :func:`make` and :func:`make_upright` (a game on a ground), :data:`VARIANTS` (the
  grounds, gentlest first).
- :class:`Siege` (the game).

``tests/test_embed.py`` checks that none of this brings in the standalone app.
"""

from __future__ import annotations

from princesstower.grounds import VARIANTS
from princesstower.princess import Princess
from princesstower.siege import Siege
from princesstower.spec import PHONE, SPEC, make, make_upright

__all__ = ["PHONE", "SPEC", "VARIANTS", "Princess", "Siege", "make", "make_upright"]
