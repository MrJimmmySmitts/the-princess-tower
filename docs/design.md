# The Princess' Tower

A tower defence told from the tower: the princess doesn't want rescuing, and her baby dragons see
the knights off.

## What it is

A road winds through the grounds to a door, waves of knights walk it, and the player places
dragons beside it that breathe on what passes, buying each one's upgrades along one of two paths.
The rules are the classic ones. The twist is whose side you're on. Built December 2026.

It's free and offline: no accounts, servers or tracking. It runs on Windows, Linux and Android,
and inside Number Go Up as one of its Side Quests.

## The world

The princess in the tower does not want rescuing. The knights coming to rescue her are the enemy,
her baby dragons are the towers, and the old dragon curled round the tower is hers.

She's aloof, and finds the whole business tiresome. Every line she says is short, dry and a little
bored (`words.py`): a line as each wave sets off, a word when a dragon can't go where it's put, a
verdict at the end. Nothing is shouted, nothing flashes for joy.

## How it plays

- **Coin**: 650 to start (25 more each level of hers, up to level 11). Each layer of a knight
  beaten is a coin and a point. A wave held pays 100 and its number, and scores 25.
- **Patience**: 100. A knight at the door costs a point for each of its layers; with none left
  she's rescued and it's over. Hold all thirty waves and the patience left scores ten a point.
- **Waves** are sent by the player. While one is on, **Auto** sends the next by itself once it's
  held; **Fast** plays twice as quick.
- **The roar**: the old dragon's breath comes back over 45 seconds of waves (32 from her level 7).
  It knocks a layer off every knight and stuns them all for two seconds.
- **Selling** gives back 70% of what was spent; it asks twice.
- **On a phone**, placing takes two taps (where, then the same spot again), so a thumb never drops
  a dragon by mistake.

<!-- engine: controls -->
### Controls

- Click a dragon in the roost, then the grass, to place it
- Click a dragon to see its card: upgrades, aim, sale
- Right-click or X lets go
- Enter sends the next wave
- ← → pick a dragon, ↑ ↓ buy its upgrades, T aims, F speeds up, R roars
- On Hard, faster knights and less coin

| Control | Keys |
| --- | --- |
| Action | Enter |
| Alt | X |
| Left | Left, A |
| Right | Right, D |
| Up | Up, W |
| Down | Down, S |
| Dash | T |
| Boost | F |
| Use | R |
| Pause | Space |

Variants: The Moat, The Rose Garden, The Switchback.

Modes: Normal, Hard.
<!-- engine: end -->

## What's in it

### The knights

Each layer beaten leaves the rank beneath it (defensekit's `Ladder`), a little behind.

| Rank | Speed | Takes | Leaves | Note |
| --- | --- | --- | --- | --- |
| Page | 2.4 | 1 | | |
| Squire | 2.9 | 1 | a page | |
| Knight | 3.3 | 1 | a squire | |
| Cavalier | 4.6 | 1 | a knight | on horseback |
| Troubadour | 3.0 | 1 | a squire | disguised: only keen eyes aim at one |
| Plate | 2.0 | 4 | two knights | fireproof, but for White heat |
| The Baron | 1.5 | 40 | two cavaliers and plate | |
| The Duke | 1.2 | 100 | two barons | |
| The Prince | 0.9 | 300 | two dukes | wave 30 |

### The dragons

Two upgrade paths each, three tiers on each: either path may take its first tier, but
only one goes further (defensekit's `Paths`).

| Dragon | Cost | Hatches | Does | Path one | Path two |
| --- | --- | --- | --- | --- | --- |
| Ember | 200 | level 1 | spits fireballs at one knight | Quick spit, Twin flame, Wildfire | Keen eyes, Burst, White heat |
| Frost | 300 | level 1 | chills every knight near it | Deep chill, Hoarfrost, Deep freeze | Wide breath, Long frost, Blizzard |
| Moss | 380 | level 1 | drops brambles on the road | More thorns, Briar, Thicket | Long roots, Snares, Rose wall |
| Storm | 550 | level 3 | bolts that leap knight to knight; keen | Forked, Thunder, Tempest | Far sight, Jolt, Eye of the storm |
| Hearth | 450 | level 4 | makes the dragons near it breathe more often; fights no one | Warmer, Stoked, Bonfire | Wide glow, Lantern, Beacon |
| Hoard | 650 | level 5 | coin after each wave | Deeper hoard, Gilded, Trove | Interest, Glint, Tithe |

Ember and Storm aim (first, last, strongest, closest); the others breathe round them.

**Hearth** is a defensekit `AidStats`: every dragon in its reach but Hoard and other Hearths is
helped (an arrowhead over it shows it), and help doesn't add up, so two Hearths side by side
are no better than the best of each.

### The grounds

**The Moat** (a long road spiralling in, gentlest), **The Rose Garden** (an S) and
**The Switchback** (short and sharp, hardest).

### Normal and Hard

Picked beside the ground. On Hard every knight walks a quarter faster, and there's a quarter less
coin to start and for each wave held (the coin for each layer beaten is the same). Each has its own
records; waves held count towards the princess's level on both.

### The princess's level

On its own the game raises her level from the waves held (five for level 2, ten more for 3, and so
on, to 12). Inside Number Go Up it's the character's level instead. The level only helps: it
hatches Storm (3), Hearth (4) and Hoard (5), brings a little coin, and a quicker roar (7).

## What it's made of

<!-- engine: roles -->
### Entity: what's there

The engine's own: `Foe`.

### Behaviour: where they go next

None of its own.

### Action: what's done

Each a `Sweep`: Roar.

The engine's own: `Bolt`, `Lay`, `Pulse`, `Shoot`, `Sweep`.

### Effect: what's on someone for a while

None of its own.

### Rule: what's in force, told of each moment

None of its own.

### Piece: what's on the screen

None of its own.
<!-- engine: end -->

Nearly all of it is the engine's own: the field and the road, the dragons' ways of fighting, the
match, the panel, the save and the level. The game describes its knights, waves, dragons and grounds,
and brings its words and its art.

## How it looks and sounds

Simple shapes, coloured only from the palette's roles (`palette.py`, `drawing/shades.py`), so an
app's own theme draws it as well. Knights are circles with a helmet's visor; a cavalier rides a
horse; plate has a thick rim; a troubadour is faded and carries a lute; nobles are big, crowned,
and have a bar of their own. Dragons are a body, two wings, horns and eyes, tinted by kind; Hearth
has a ring of glow, and each dragon she warms an arrowhead over it. The tower is a keep with
crenels, the princess at its window, and the old dragon round it. There's no sound.

The field is on one side (on a phone, on top), and one panel has the rest: the coin and the wave,
the roost (a button each kind), the card (the dragon picked or being placed: its two paths, aim and
sale), and three buttons (the next wave, the speed, the roar). On a phone the roost and the card
share one place, so the screen is never crowded.

## What was decided

- **The princess is on the dragons' side.** The knights are the enemy, and she's bored by it all.
- **The same thirty waves every game**, written by hand, so a player learns each rank in turn.
- **One upgrade path goes further than the other.** Either may take its first tier, but only one
  goes past it.
- **A level only helps.** It never makes the knights harder.
- **Made of the engine alone** (December 2026). The first version was the game's own code. The
  defence is now a description the engine plays, and played the same as the old game in 92 matches
  side by side. Hard mode and Hearth were the test: each is a few lines.
- **Hearth strengthens her neighbours** (December 2026), the one kind of dragon the engine had to
  learn something new for.

## Where it stands

The whole siege plays, on the computer and the phone: three grounds, each on Normal and Hard, six
dragons, nine ranks of knight and thirty waves. Version 0.2.0 adds Hard and Hearth, and plays the
rest as 0.1.1 did. Inside Number Go Up it's still the old game.

<!-- engine: kits -->
Made with: AlloEngine, arcadekit, sketchkit, arcadeshell, defensekit.
<!-- engine: end -->

## What's next

- Tuning, from playing it: prices, waits and the waves. A simple computer player held about 20 to 24
  waves of the old game at level 1, and about 28 at level 5.
- A ground or two more.
