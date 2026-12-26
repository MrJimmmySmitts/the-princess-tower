# The Princess' Tower

A tower defence game. You are a princess in a tower, with a dragon curled round it, and
the knights of the realm keep coming to rescue you. You would rather they didn't. Your
baby dragons see them off along the road; each knight who reaches the door costs your
patience, and with none left you are rescued. Hold thirty waves and they give up. For
Windows, Linux and Android. The design: [docs/design.md](docs/design.md).

## Play

With Python 3.11+: `python -m pip install -r requirements/app.txt -e .`, then
`python -m princesstower` (`--light` for the light theme).

| | Desktop | Phone |
| --- | --- | --- |
| Place a dragon | Click it in the roost, then the grass (the mouse shows where) | Tap it in the roost, tap the grass to see where, tap again to place |
| Its card | Click a dragon on the field | Tap a dragon on the field |
| Upgrades | Click a path on the card, or ↑ and ↓ | Tap a path on the card |
| Aim | Click Aim, or T: first, last, strongest, closest | Tap Aim |
| Sell | Click Sell twice | Tap Sell twice |
| Let go | Right-click, or X | Tap the grass |
| Next wave | Enter, or Send wave | Send wave |
| Auto (the next wave by itself) | Enter during a wave | Tap Auto during a wave |
| Fast | F | Fast |
| Roar | R, once she has her breath back | Roar |

Each ground can be played on Normal or Hard (faster knights, less coin), with records for each.
← and → go through the roost; Esc quits. Your progress is kept in `save.json`:
`%APPDATA%\ThePrincessTower` on Windows, `~/.local/share/princesstower` on Linux, the
app's own storage on Android.

## Work on it

The tasks are in `Taskfile.yml` ([taskfile.dev](https://taskfile.dev)): `task --list`.

| When | Task |
| --- | --- |
| Once | `task setup` (the game editable, the libraries at their tag, the tools) |
| Changing a library too | `task setup:kits` (alloworld-kits beside this repository, editable) |
| While working | `task fix`, `task test -- -k name`, `task preview` (a throwaway save), `task phone` (the phone's screen in a window), `task shots` (a few moments drawn to `.shots/`) |
| Changing code that should change nothing in play | `task record` before, `task record:check` after: 81 sieges, and which play or look different |
| After changing the controls, or what the game is made of | `task design` (AlloEngine renews its parts of [docs/design.md](docs/design.md); the rest is written by hand) |
| Before every commit | `task check` |
| Builds | `task build:desktop`, `task build:android` (on Windows, an administrator's PowerShell) |

### Layout of the `princesstower` package

Everything but `desktop/` and `phone/` is toolkit-free (`tests/test_layout.py` checks).

| Module | What's in it |
| --- | --- |
| `siege` | A game: defensekit's `DefenceGame` of all that's below, on Normal or Hard, wide (a computer) and upright (a phone) |
| `knights`, `waves` | The ranks of knight (defensekit's `Ladder`) and the thirty waves |
| `dragons` | The six kinds and their two upgrade paths each, described as defensekit `Kind`s, and the old dragon's roar |
| `grounds` | The three roads |
| `princess`, `words` | What her level brings, and what she says (aloofly) of what happens |
| `drawing/` | The game's art, in simple shapes: `look`, defensekit's `DefenceLook` with the knights and dragons drawn this game's way, `keep` and `shades` |
| `progress` | What's kept between games: the level, the records and the games won, in alloengine's save |
| `spec`, `app`, `palette`, `embed` | The game as arcadeshell shows it, standing alone, its colours, and what another app takes |
| `desktop/`, `phone/` | The Qt window and the Flet app |

The game is made of AlloEngine's parts, from
[alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits): `defensekit` plays the
siege and shows it (the battle, the towers, the coin and waves, the panel, clicks, taps and
keys), and `alloengine` keeps the save and stands the app alone. They're pinned by tag in `requirements/libs.txt`, by range in
`pyproject.toml`. Number Go Up brings the game in through `princesstower.embed`.

## Licence

Proprietary: AlloWorld, all rights reserved. See [LICENSE](LICENSE).
