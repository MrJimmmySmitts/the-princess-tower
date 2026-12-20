"""The Princess' Tower as an app of its own: arcadeshell's :class:`~arcadeshell.app.App`.

The window lays the grounds out wide (:data:`~princesstower.spec.SPEC`); the phone
stands them upright (:data:`PHONE_APP`, the same app with
:data:`~princesstower.spec.PHONE`).
"""

from __future__ import annotations

from dataclasses import replace

from arcadeshell.app import App

from princesstower.keeper import Keeper, level_text, record_lines
from princesstower.palette import DARK, LIGHT
from princesstower.save import NAME, save_dir
from princesstower.spec import PHONE, SPEC

APP: App[Keeper] = App(
    title="The Princess' Tower",
    name="princesstower",
    spec=SPEC,
    light=LIGHT,
    dark=DARK,
    make_host=Keeper,
    save_path=lambda: save_dir() / NAME,
    level_text=level_text,
    record_lines=record_lines,
    records_tip="Each ground's best score and games won, and the waves held",
    size=(1280, 760),
    back_tip="Close the tower (Esc)",
)
"""The Princess' Tower, standing alone on the desktop."""
PHONE_APP: App[Keeper] = replace(APP, spec=PHONE)
"""The same on the phone, the grounds upright."""
