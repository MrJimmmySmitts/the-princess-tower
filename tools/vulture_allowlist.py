"""Names vulture thinks unused, each checked by hand: what calls them, it can't see.

arcadekit calls a game's ``update``, ``pressed`` and ``pointed``; arcadeshell's
screens call the keeper's host methods. Rewrite with
``python -m vulture src --min-confidence 60 --make-whitelist``, only after checking.
"""

_.player  # unused method (src\princesstower\keeper.py): arcadeshell's screens call it
_.remember_variant  # unused method (src\princesstower\keeper.py): arcadeshell's screens call it
_.finished  # unused method (src\princesstower\keeper.py): arcadeshell's screens call it
_.prize_earned  # unused method (src\princesstower\keeper.py): arcadeshell's screens call it
_.update  # unused method (src\princesstower\siege.py): arcadekit calls it each step
_.pressed  # unused method (src\princesstower\siege.py): arcadekit calls it
_.pointed  # unused method (src\princesstower\siege.py): arcadekit calls it
_.armed  # arcadekit's Action asks it of whoever does one (breaths.Breather)
_.loose  # arcadekit's Shoot asks it of whoever does one (breaths.Breather)
