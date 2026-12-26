# Working on The Princess' Tower

For anyone, person or coding agent, changing this repository. README.md describes the
game and its layout; docs/design.md, its design (`task design` renews the parts AlloEngine
writes). The tasks are in `Taskfile.yml`.

## The project

A standalone game (the desktop with Qt, Android with Flet): a tower defence game,
thirty waves of knights. Free and offline-only: no accounts, servers or tracking.

- `src/princesstower/`: the game. Everything but `desktop/` (Qt) and `phone/` (Flet) is
  toolkit-free; `tests/test_layout.py` checks it.
- The game is made with AlloEngine alone: the engine holds every mechanic, and what's here is
  content (numbers, words, art, waves) and how it's put together. When something new doesn't
  fit a part, the engine grows; it isn't written here.
- The libraries are alloworld-kits' (`alloengine`, `defensekit`, `arcadekit`, `sketchkit`,
  `arcadeshell`): `pyproject.toml` asks for each by version range, and
  `requirements/libs.txt` pins the tag the game is tested on. Code general enough for another game goes there, not here:
  don't write what the kits (or a well-known library) already do.
- The numbers that make the game (prices, reaches, waits, the waves, the knights' speeds)
  sit at the top of their modules (`dragons.py`, `knights.py`, `waves.py`, `siege.py`); the
  princess's words in `words.py`. Art is simple shapes only, coloured from the palette's
  roles (`drawing/shades.py`).
- `mobile/`: the Android project. `mobile/src/princesstower` and the libraries there are copies
  made by the build: never edit them.
- A run replays exactly from its seed and inputs: everything moves in arcadekit's fixed
  steps. Keep it so (`random` is fine here, from the game's own; it's a game).

## Standards (as alloworld-kits and Number Go Up)

- **One module per concern**, under about 400 lines.
- **Style**: PEP 8 at 99 columns, Google-style docstrings on every public module, class
  and function. Run `task fix`, then `task check` before every commit: lint, types (the
  tests too), dead code (vulture, with a checked allow-list), dependencies, bandit, and
  the tests with coverage (at least 90%).
- **Suppressions say why**: `# noqa: N802 - Qt's name`.
- **Data from outside is hostile until checked**: the save file is read by
  alloengine's keeper, as `progress.py` describes it, which refuses anything of another
  shape or size; test it with something hostile.
- **No secrets in the repository**: signing keys and passwords stay in Actions secrets.
- **Tests** for every change, at the level where it can break: the rules, the grounds,
  what's kept (`progress.py`), the drawing, the desktop window (Qt offscreen) and the phone
  screen (a stand-in page).
- **Versions** have three parts, [Full Release].[Major Update].[Minor Update] (`0.12.3`),
  and never a fourth. Full Release stays 0 until the game is finished: 1.0.0 is the
  final version. A feature release (something new to play) bumps the Major Update and
  resets the Minor (`0.12.3` to `0.13.0`); fixes, tuning and small changes bump the Minor
  Update (`0.12.3` to `0.12.4`). Each part goes up to 99. A release bumps `pyproject.toml` and
  `mobile/pyproject.toml` together; push the tag only when asked.

## Playtesting

The tests prove the rules; only playing proves the feel. Each stage of the build order
(the design document, and its quest on Number Go Up's Quest Board) ends with a playtest.

**When**

1. **While building** (the coding agent): the automated tests, at the level where it can
   break, and a rendered frame of anything new on screen. These gate every commit.
2. **Before merging the kits pull request**, only if the feel decides the design (a
   movement, a new enemy): play the uncommitted game against the kits branch.
3. **After each stage lands** (pushed, CI green): the stage's playtest, before its
   checkpoint is ticked and before the next stage starts. Tuning from it is a small
   follow-up commit, not a new stage.
4. **On a real phone** when a stage adds a control, a piece of the HUD or a screen: an
   APK built and installed, never released.

**How**

| What | Command |
| --- | --- |
| The desktop game, a throwaway save in `.preview/` | `task preview` |
| The phone's screen, in a window | `task phone` |
| A real phone | `task build:android`, then install the APK |
| Against an unreleased kits branch | `task setup:kits KITS=<path to that alloworld-kits checkout>`; afterwards `task setup` puts the pinned tag back |
| A fresh start | delete `.preview/` |

**What**

Each stage's own list is in the design document's build order. Every playtest also
covers:

- **The new thing** does what the help text says, on the keyboard and mouse and on the
  phone's buttons.
- **The numbers**: too strong, too weak, too slow? Name the constant to change (they sit
  at the top of their module, such as `dragons.py`) and a guess at the new value.
- **The HUD** reads at a glance, and the help text matches.
- **Nothing else broke**: placing (and refused on the road), the card, both upgrade
  paths, aim, selling, Send, Auto, Fast, the roar, a leak, losing, and holding wave 30.
- **The save**: a finished game's waves count towards her level, the ground picked is
  remembered, and the records show it.

Notes from a playtest go back to the coding agent as they are ("the frost feels weak");
it changes the named numbers, re-runs `task check` and pushes.

## Commits

One sensible commit per piece of work: a short summary line, then what changed and why.
Write the message to a file and use `git commit -F <file>` (on Windows, never a
PowerShell here-string or a pipe). Asking for a commit includes pushing it.
