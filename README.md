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
| Changing code that should change nothing in play | `task record` before, `task record:check` after: 68 sieges, and which play or look different |
| Before every commit | `task check` |
| Builds | `task build:desktop`, `task build:android` (on Windows, an administrator's PowerShell) |

### Layout of the `princesstower` package

Everything but `desktop/` and `phone/` is toolkit-free (`tests/test_layout.py` checks).

| Module | What's in it |
| --- | --- |
| `siege` | A game: the arcadekit game holding the coin, patience, waves, Auto, Fast and the roar |
| `battle` | The fight, step by step: the horde on the road, the dragons ready to breathe, fireballs and brambles |
| `breaths` | What each kind of dragon does, an arcadekit `Action` each, and a dragon as they see it |
| `orders` | What the player does: clicks and taps on the field and the panel, and the keys |
| `knights`, `waves` | The ranks of knight (defensekit's `Ladder`) and the thirty waves |
| `dragons`, `dragon` | The five kinds, their two upgrade paths each, and one placed on the field |
| `missiles` | Fireballs, brambles, and the marks drawn for a bolt, a chill, a burst or a roar |
| `grounds`, `layout` | The three roads, and where everything sits (hudkit places) wide (a computer) and upright (a phone) |
| `princess`, `words` | What her level brings, and what she says (aloofly) |
| `drawing/` | The game drawn in simple shapes through sketchkit's `Sketch`: `grounds`, `creatures`, `shades`, `game`, and `panel`, a hudkit `Hud` of a piece for each button (what shows is what can be clicked) |
| `save`, `keeper` | The save file (checked as it's read), and the host arcadeshell's screens are given over it |
| `spec`, `app`, `palette`, `embed` | The game as arcadeshell shows it, standing alone, its colours, and what another app takes |
| `desktop/`, `phone/` | The Qt window and the Flet app |

The libraries are from [alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits)
(`defensekit` was made for this game: roads, hordes in layers, waves, aims, upgrade
paths and placing), pinned by tag in `requirements/libs.txt`, by range in
`pyproject.toml`. Number Go Up brings the game in through `princesstower.embed`.

## Licence

Proprietary: AlloWorld, all rights reserved. See [LICENSE](LICENSE).
