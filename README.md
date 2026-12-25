# Base Line: The Wilds

A browser RPG built on **Base Line**, Paul Willson's homebrew tabletop rules. Raise a party of four, set out from the castle, explore the wilds, fight with dice you can watch roll, and work through the story of the Old Road and Bramblewood.

**Play it:** https://willson-strategies.github.io/The-Wilds-RPG/

Nothing to install. It runs in any modern browser on a computer or phone. Each player's five quest slots save automatically in their own browser.

## What's in here

| Folder | What it holds |
| --- | --- |
| `index.html` | The page itself. It loads the stylesheet and the scripts in order. |
| `css/style.css` | All the styling. |
| `js/` | The game, one file per area: `battle-engine.js` (attacks, spells, ailments), `dice.js`, `castle.js`, `party-gear.js`, `events.js`, `bosses.js` and so on. |
| `data/game-data.js` | Classes, monsters and weapons: the numbers from the rules Sheet. |
| `data/art.js` | Where each picture lives. |
| `data/map-road.js` | The Old Road's map: one letter per tile, and where each place and monster group stands. |
| `art/overworld/` | The open world's pictures: the ground, scenery, castle and walking heroes. Replace any PNG with one of the same size and layout to change the look. |
| `art/` | Item and spell icons (with wear stages), class portraits, full-body art, monsters, camp scenes. |
| `audio/` | Music and sound effects. |
| `tests/check.py` | Automatic checks run before every change. |
| `tools/make_walk_sheet.py` | Turns three green-screen walking clips into a hero's walking sheet for the map. |
| `tools/make_prologue_art.py` | Prepares the prologue paintings in `art/prologue/` (firelight, and the castle cut out so it can sink). |
| `tools/make_overworld_art.py` | Draws the starter overworld pictures and map. Running it again overwrites them. |
| `tools/build.py` | Bundles everything into one page for the Claude preview. |

## Rules

The rules are written up in the Google Doc **"RPG Base line"**. The Doc is the source of truth; the game follows it, and rule changes are made in both.

## How changes are made

1. Paul, or a collaborator such as Tom, describes a change to their own Claude in plain English (for example "make Sleep last 3 turns").
2. Claude makes it on its own branch, bumps the build number, runs the checks and publishes a playable preview. It then opens a **pull request** describing what changed and why, with the preview link.
3. Paul reviews it and clicks **Merge**, and the website updates within a minute or two. Or he closes it, and the change stays saved on its branch without touching the game.

Collaborators' Claude never edits the rules Doc. Any rule change they propose is listed in the pull request for Paul to approve.

Every build is in [CHANGELOG.md](CHANGELOG.md), and every change can be seen line by line in the repository's history.
