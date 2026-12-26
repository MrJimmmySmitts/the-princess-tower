# The Princess' Tower: design

## The idea

A tower defence game in the classic shape: a road winds through the grounds to a door,
waves of enemies walk it, and the player places towers beside it that attack what passes,
buying each tower's upgrades along one of two paths. The twist is the point of view. The
princess in the tower does not want rescuing. The knights coming to rescue her are the
enemy, her baby dragons are the towers, and the old dragon curled round the tower is hers.

**Tone**: aloof. She finds the whole business tiresome. Every line she says is short, dry
and a little bored (`words.py`): a line as each wave sets off, a word when a dragon can't
go where it's put, a verdict at the end. Nothing is shouted, nothing flashes for joy.

**Art**: simple shapes only, styled by colour. Knights are circles with a helmet's visor;
a cavalier rides a horse (an ellipse); plate has a thick rim; a troubadour is faded and
carries a lute; nobles are big, crowned, and have a bar of their own. Dragons are a body,
two wings, horns and eyes, tinted by kind. The tower is a keep with crenels, the princess's
face and crown at its window, and the old dragon a tapering arc of circles round it.
Colours come only from the palette's roles (`palette.py`, `drawing/shades.py`).

**UI**: clean and clear. The field on one side (on a phone, on top), and one panel: the
coin and the wave, the roost (a button each kind), the card (the dragon picked or being
placed: its two paths, aim and sale), and three buttons (the next wave, the speed, the
roar). On a phone the roost and the card share one place, so the screen is never crowded,
and placing takes two taps (where, then the same spot again), so a thumb never drops a
dragon by mistake.

## The rules

- **Coin**: 650 to start (25 more each level of hers, up to level 11). Each layer of a
  knight beaten is a coin and a point. A wave held pays 100 and its number, and scores 25.
- **Patience**: 100. A knight at the door costs a point for each of its layers; with none
  left she's rescued and it's over. Hold all thirty and the patience left scores ten a
  point.
- **Waves** are sent by the player; while one is on, **Auto** sends the next by itself
  once it's held; **Fast** plays twice as quick.
- **The roar**: the old dragon's breath comes back over 45 seconds of waves (32 from her
  level 7). It knocks a layer off every knight and stuns them all for two seconds.
- **Selling** gives back 70% of what was spent; it asks twice.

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

The game's variants: **The Moat** (a long road spiralling in, gentlest), **The Rose
Garden** (an S), **The Switchback** (short and sharp, hardest).

### How hard

Each ground can be played on **Normal** or **Hard**, picked beside it: on Hard every knight
walks a quarter faster, and there's a quarter less coin to start and for each wave held (the
coin for each layer beaten is the same). Each has its own records; waves held count towards
the princess's level on both. It's a defensekit `Challenge`, described in `siege.py`.

## The level

On its own, the game raises her level from the waves held (five for level 2, ten more
for 3, and so on, to 12). Inside Number Go Up it's the character's level instead. The level
only helps: it hatches Storm (3), Hearth (4) and Hoard (5), brings a little coin, and a quicker roar (7).

## Balance

Checked by a bot playing a sensible plan from seed (embers early, a frost, upgrades, a
moss on the corners, storms and hoards once hatched). At level 1 it reaches about wave
20 on the Moat and the Switchback and 24 in the Garden; at level 5, about 28. Holding all
thirty takes thought, which is the point.

Hard was picked with a simpler bot, at levels 1, 5 and 12: it holds 2 to 8 fewer waves than on
Normal on the Moat and the Garden, and 1 to 3 fewer on the Switchback, but still 13 or more.

Hearth's price was set by the hits a huddle of dragons deals in a minute, with the coin spent on
one or on more Embers: worse than Embers beside three dragons, about even beside five, and far
better beside seven or more late on, where a crowd is there to hit and spots by the road are few.

## Built on

AlloEngine, and nothing else (alloworld-kits): `defensekit` for all of the siege (the field,
the towers and what they do, the match, the panel), `alloengine` for the save, the level and
the app alone, over `arcadekit` (fixed steps, seeded chance), `sketchkit` (the drawing) and
`arcadeshell` (the screens on both). The game itself is only its knights, waves, dragons,
grounds, words and art.

## Build order

1. **The siege** (done): three grounds, six dragons with their paths, nine ranks, thirty
   waves, Auto, Fast, the roar, wide and upright, the save, and Number Go Up's cabinet.
   Playtest: a game on each ground, on the computer and a phone.
2. **Tuning**, from the playtest: prices, waits, the waves.
3. **More**: a harder mode (done: Hard), a sixth dragon (done: Hearth), a ground or two more.
