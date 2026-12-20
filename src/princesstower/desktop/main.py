"""The Princess' Tower's window: ``python -m princesstower`` (``--light``, ``--seed N``)."""

from __future__ import annotations

from arcadeshell.qt.app import main as run

from princesstower.app import APP


def main(arguments: list[str] | None = None) -> int:
    """Open the window and run until it's closed; return the exit status."""
    return run(APP, arguments)
