"""The Princess' Tower as an app of its own: arcadeshell's :class:`~arcadeshell.app.App`.

The window lays the grounds out wide (:data:`~princesstower.spec.SPEC`); the phone
stands them upright (:data:`PHONE_APP`, the same app with
:data:`~princesstower.spec.PHONE`).
"""

from __future__ import annotations

from dataclasses import replace

from alloengine.alone import alone

from princesstower.palette import DARK, LIGHT
from princesstower.progress import PROGRESSION
from princesstower.spec import PHONE, SPEC

APP = replace(
    alone(SPEC, LIGHT, DARK, size=(1280, 760), progression=PROGRESSION),
    records_tip="Each ground's best score and games won, and the waves held",
    back_tip="Close the tower (Esc)",
)
"""The Princess' Tower, standing alone on the desktop."""
PHONE_APP = replace(APP, spec=PHONE)
"""The same on the phone, the grounds upright."""
