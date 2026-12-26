# Changelog

Newest first. One short entry per build: what changed for the player, and why when it matters.
Rule changes are also made in the "RPG Base line" Google Doc. The repository history has every line-by-line change.

## Build 125 · 26 Dec 2026
- **Heroes no longer flash on the map.** They blinked for a few seconds after every fight or scroll while monsters couldn't touch them. The few safe seconds are still there, without the blinking.
- **Only the party leader is seen on the map:** the Fighter or the Dwarf, whichever is further forward in the marching order.
- The Dwarf's arms swing less when he walks towards us.

## Build 124 · 26 Dec 2026
- **The Dwarf walks the map too**, made from Paul's three video clips, following the Fighter in marching order. He stands properly short: 48 pixels to the Fighter's 60. Whichever of them is further forward in the marching order leads.
- Followers now start in line behind the leader instead of on top of him, and step out to one side when the party walks up or down the map. The other classes stay unseen on the map until they have walking art.

## Build 123 · 25 Dec 2026
- **The Fighter walks for real.** His map figure is made from Paul's three video clips: 16 frames to a stride, seen from the front, side and back, with a swinging cloak and steps matched to the ground he covers. He is also bigger on the map (60 pixels tall, from 47).
- **Only the Fighter walks the map for now**, while the walking art is being made. The whole party still fights, rests and earns XP. If no Fighter is standing, the party leader is shown.
- **"Return to the castle" is gone from the Old Road**, both under the map and on its scrolls. The party walks home through the castle gate, so distance matters. Bramblewood and beyond keep the button until they have maps.

## Build 122 · 25 Dec 2026
- **The opening is painted.** Paul's five paintings replace the drawn silhouettes. A slow camera moves across each one: down from the castle to the frightened horse, up the steps to the Duke, down the ladders to the charging orcs. Lightning lights up the painting itself, with forked bolts in the open sky, and the firelight flickers with sparks rising from it.
- **The castle sinks for real** in the last scene: it shakes, drops behind the hillside and is gone, leaving dust and empty sky.
- On phones the paintings are shown square, so more of each picture is seen. The story text, sounds and tutorial battles are unchanged.

## Build 121 · 25 Dec 2026
- **The Old Road is now an open world.** Instead of pressing Explore, the party walks a dark, top-down map from the castle gate to the far end of the road: arrow keys or WASD, or press and hold on the map (phones too). The leader walks and the other living heroes follow in marching order. Bramblewood and beyond still use the Explore button for now.
- **Dark fantasy look:** dead woods, wet mud, black water and a gothic castle, seen by torchlight. The clock moves as the party walks, and night closes in until only the torch, the castle's fires and a campfire show anything. The heroes on the map are made from their full-body paintings, and the monsters are the same ones met in battle.
- **A wide country** (126 by 76 tiles) with side trails, meadows, ruins, graves and standing stones, so there is room to explore between the places that matter.
- **Every Old Road event is now a real place:** the milestone, the gibbet, the shrine, the skulls, the boots, the slain bandit, the three hidden caches and the rest. Walking up to one opens its scroll. The burnt-out cart and the crow's gallows tree each stand in two places, and their scroll opens at the second.
- **Monsters roam in sight** and give chase if the party comes close, but at little more than half the party's pace, so a fight can usually be avoided (after Paul's playtest: they were too fast and fights came too often; now about a quarter as often). Touching a group opens "Monsters approach" as usual. Groups follow the same rules for numbers, levels and strays. Off the road there is a small chance of something unseen; on the road there is none.
- **The Beastman Encampment** waits at the far end once 7 lore entries have been found and a hero is level 2 (no more 15% roll); woodsmoke on the wind is the sign. Beating it opens the thorns, and the road leads on into Bramblewood.
- The party can walk home through the castle gate. "Return to the castle" still works, with a 25% chance of a fight on the way from the Old Road (50% elsewhere).
- Quests already under way carry on, starting at the castle gate.

## Build 120 · 13 Nov 2026
- **Supplies for camp.** Resting in camp now needs supplies (resting made the game too easy). They are rolled after every won battle, separately from loot: 5% after the first win, +5% for each further win without a find (certain on the 20th), then back to 5%. Fled battles don't count. About one find every 5 wins on average.
- New quests start with enough supplies for 2 camps. The party can carry any number. Party & Gear (and the Camp screen) shows "Enough supplies for X camps". The first rest in a camp uses one, and that fire lasts until the party breaks camp, so resting again after an ambush or waking is free. With no supplies, "Rest by the fire" is greyed out. The Inn and the Clerics are unchanged.
- **Wounded warning.** Breaking camp, breaking off a rest or waking the party while anyone is hurt now asks first: "Stay and rest" or carry on anyway. No warning if the party has no way to rest.

## Build 119 · 29 Oct 2026
- **A prologue opens every new quest**, before the party is raised. Drawn scenes on a stormy night at the castle, with falling rain, lightning that lights up the picture, thunder, and frightened horses in the stables. The Duke warns his elite guard that orcs are almost at the walls; at the main gate orcs and goblins are scaling the walls, some falling to their deaths, and three goblins and a hulking orc rush the party. The storm sounds are made in the browser; there is no music until the fights, and the rain drops away whenever dice are rolling.
- **Two tutorial battles**, each opening on the usual "Monsters approach" panel with the party leader and the red slash when Fight is pressed. No fleeing.
  - **The Castle Gate:** Odran (Fighter), Rhovik (Thief), Veyra (Magic User) and Borska (Dwarf), at level 5, against 3 Goblins and an Orc (new level 4 monsters).
  - **The Courtyard:** the elf Ithrel and the cleric Brother Hale are fighting a Giant Orc (new, level 5: 40 HP, AC 12, +5, 2D6+2, its club sweeps two heroes). The player picks two of the party to stay at the gate, and Ithrel and Brother Hale take their places. Between the fights everyone is quietly revived with full HP and spells.
- **Tutorial windows** explain the enemy cards and AC, the party, the actions, choosing a target, TO HIT and damage with the party's own rolls and the icon of every bonus (DEX, the weapon, STR, INT), what DEX and CON do the first time a hero is hit, the Giant Orc, the Elf (weapons and both spellbooks, but only half the INT and WIS bonuses and fewer spell slots) and the Cleric (healing with the full WIS bonus). Cards about a roll wait until the dice have finished. "Skip the tutorial" turns them off.
- If the party falls, they are pulled back and the fight starts again. After the Giant Orc falls, the ground shakes and the castle is swallowed by the earth. Then comes **Raise Your Party**, starting from the four who finished the prologue, at level 1 (names and classes can still be changed).
- "Skip the prologue" goes straight to Raise Your Party. Quests already under way are not affected.

## Build 118 · 29 Oct 2026
- **Spell cries wait for the dice.** When a Magic User or Cleric casts a damage spell (Magic Missile, Fireball, Lightning Bolt, Undead Ward, Undead Abyss), their cry of effort now sounds as the spell is fired, after the damage dice have rolled and added up. Before, the cry played the moment the spell was chosen, during the roll. Fireball's cry comes as the fireball leaves the caster's hands. Healing, Sleep, Entangle and other spells with no damage roll are unchanged.

## Build 117 · 29 Oct 2026
- **Dice with drama** (Tom's feedback). Each die rolls, then every modifier appears under it with where it comes from (the weapon's picture, the DEX, STR or INT icon, or the monster's face), flies into the die and adds to the number. The to-hit die then shows the AC it had to reach and HIT or MISS. Weapons with no damage dice (most starting weapons) show a round damage token that adds up the same way. Dice are bigger, roll more slowly, and the screen darkens behind them while they roll.
- Damage spells roll and add up their dice before the spell flies.
- **No more flat weapon damage.** The Staff, Dagger, Spear, Bow and Sling roll a D2 (+1 and +0 before), the Mace a D3 (was +2), and the starting weapons roll too: the Fighter's Sword a D3, the Elf's Spear a D2. A D2 is rolled on a d4 marked 1, 2, 1, 2. The rules Doc is updated to match.
- A hero with no weapon and no spells can no longer attack bare-handed: they can only wait or flee.
- A monster (or hero) brought down by the second blow of a Double Strike no longer greys out while the dice are still adding up; its card and ailment icons stay until the killing blow lands.
- Dice sounds: each modifier lands with a soft breath and hum instead of a pop, and a to-hit roll that falls short ends on a dull thud. A hit makes no sound: every die of a hit glows gold instead (crits glow orange, as before).
- After a win, each hero's XP bar fills gradually. On a level up the bar flashes, a chime plays, and the card glows gold until the victory screen is closed.

## Build 116 · 28 Oct 2026
- **Moved to GitHub.** The game is split from one large file into folders (`js/`, `css/`, `data/`, `art/`, `audio/`), with automatic checks (`tests/check.py`) and a bundler for the Claude preview (`tools/build.py`). No change to gameplay.

## Build 115 · 28 Oct 2026
- POISON, BURN and SHOCK icons appear on a card only when the hit that caused them lands, together with their effect. Before, they showed up as soon as the player clicked, even during a missed first swing of a Double Strike.

## Build 114 · 28 Oct 2026
- **Strays from deeper areas.** Each encounter: 2% for a single monster from 2 levels above the area (always alone); otherwise 5% for one monster from the next level up (half the time alone, half mixed into a normal group). The "Monsters approach" panel warns the party.

## Builds 104–113 · 27 Oct 2026 · Party & Gear clean-up
- Each hero has their own card. Drag a card by its empty space to change the marching order (Front 1–2, Rear 3–4).
- Each card shows AC, HP, then **To hit D20+X** and **Damage** for melee and ranged. Hover or tap any of them, or a stat box, to see where the numbers come from.
- Stat icons: STR crossed swords, DEX feather, CON heart, WIS candle, INT head giving off magic, CHA mask. Each stat has a tooltip with a line of lore.
- The character sheet (click a portrait) shows the stats and **Character Abilities** for each class.
- Spellbook tooltips show each spell's damage or healing roll, including the INT or WIS bonus.
- Movement is hidden everywhere for now (still kept in the rules).
- Sleep and Entangle lower AC by 15% and 25%, as the Doc says (the game had used a flat −3 and −5).

## Builds 99–103 · 27 Oct 2026 · Combat polish
- Raising a fallen hero at the Clerics takes 8 hours: the party rests and every spell slot is restored.
- The to-hit die caption shows the total and the AC it needs, e.g. "+3 = 6 vs (shield) 9".
- A slash sound plays with the red strike when the party chooses to fight.
- "DOUBLE STRIKE!" appears above the first blow of a double strike, like "CRITICAL HIT!".

## Builds 95–98 · 27 Oct 2026 · Dice
- The d20 rolls first; the damage die rolls only if the attack will deal damage; then the attacker lunges and the blow lands.
- Dice roll a little slower, differently every time, with a rattle sound, and stay on screen longer.
- Each class rolls its own colour of d20; damage dice stay in the red family. Monsters roll charred, sooty dice.
- The next turn waits until the dice and blows have finished, and victory or defeat only shows after the last die.

## Builds 87–94 · 27 Oct 2026 · Clearer combat
- AC shows as a shield icon everywhere, with tooltips.
- The game rolls every hero's starting stats; there is no reroll button.
- Hovering an enemy shows **Roll needed** on a d20, damage as dice plus bonuses, crit and Double Strike chances, and ailment chances.
- Placeholder dice appear for every attack and damage roll.

## Builds 82–86 · 16 Oct 2026
- Five quest slots that save continuously, with no manual saving.
- Bramblewood: lore entries 1–12, "being followed" scenes, the Beastman Warlord boss and Marmillian the Sage.
- Monster AC −15% across the board; ranged attacks give +2 AC until the hero's next turn; resting and ambush odds reworked.
- A developer cheat gem in the Clerics tab (double XP, 10,000 GP, free spells). Remove before release.

## Up to 15 Oct 2026
- The Old Road boss (Beastman Encampment), hidden caches, the trapped chest, road lore written out by a quill.
- Spell animations and sounds, class grunts and injury cries, item wear, initiative, fleeing, uniques.
- Balance passes on Sleep, Fireball, Lightning Bolt, Magic User damage and level-up HP.
