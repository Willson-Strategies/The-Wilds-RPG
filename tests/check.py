"""Browser checks for Base Line: The Wilds.

Usage:  python3 tests/check.py            # checks the source game (index.html)
        python3 tests/check.py dist       # checks the bundled Claude version (run tools/build.py first)

Needs Python's playwright with Chromium. Serves the folder over local HTTP (sound needs a real web server),
then plays through the parts most likely to break. Exits non-zero if any check fails.
"""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = sys.argv[1] if len(sys.argv) > 1 else '.'
SERVE = os.path.join(ROOT, TARGET)
FAILS = []

def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f'  ({detail})' if detail else ''))
    if not ok: FAILS.append(name)

def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Quiet, directory=SERVE)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

async def new_quest(pg):   # since Build 119 a new quest opens on the prologue, then Raise Your Party
    await pg.click('[data-q-new]'); await pg.wait_for_timeout(300)
    await pg.click('#proSkip'); await pg.click('#proSkip'); await pg.wait_for_timeout(300)
    await pg.click('#begin'); await pg.wait_for_timeout(300)

async def main():
    page = 'preview.html' if TARGET.rstrip('/') == 'dist' else 'index.html'
    srv = serve(); url = f'http://127.0.0.1:{srv.server_address[1]}/{page}'
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 900})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        missing = []; pg.on('response', lambda r: r.status >= 400 and missing.append(r.url))
        await pg.goto(url); await pg.wait_for_timeout(1200)

        build = await pg.evaluate("typeof BUILD !== 'undefined' ? BUILD : null")
        title = await pg.text_content('header.bar')
        check('title screen loads and shows the build', bool(build) and f'Build {build}' in title, f'Build {build}')

        # Build 119: the prologue. A new quest opens on the storm scene (no party screen first) with Odran, Rhovik,
        # Veyra and Borska at level 5; the courtyard swaps two for the Elf and Cleric; then Raise Your Party at level 1. Its monsters never roam.
        await pg.click('[data-q-new]'); await pg.wait_for_timeout(400)
        P = await pg.evaluate("({scene: !!document.querySelector('.pro-stage .pro-cam img'), party: S.party.map(h => h.name + ':' + h.cls + ':' + h.level).join(), stage: S.prologue && S.prologue.stage})")
        check('a new quest opens on the prologue with the four guards at level 5', P['scene'] and P['stage'] == 0 and P['party'] == 'Odran:Fighter:5,Rhovik:Thief:5,Veyra:Magic User:5,Borska:Dwarf:5', str(P))
        for _ in range(3):
            await pg.click('#evSkip'); await pg.click('#proNext'); await pg.wait_for_timeout(1200)
        enc = await pg.evaluate("S.battle && S.battle.phase === 'encounter' && !!document.querySelector('.enc-art img') && !document.querySelector('#eFlee')")
        check('the prologue fights open on the Monsters approach panel, no fleeing', enc)
        await pg.click('#eFight'); await pg.wait_for_timeout(1300)
        B = await pg.evaluate("S.battle ? S.battle.foes.map(f => f.name).join() + (S.battle.noFlee ? ' noflee' : '') + (S.battle.phase ? ' ' + S.battle.phase : '') : ''")
        check('the gate battle is 3 Goblins and an Orc, no fleeing', B == 'Goblin,Goblin,Goblin,Orc noflee', B)
        # the dice show and sound in the prologue battle
        D = await pg.evaluate("""(async () => { S.prologue.noTips = true; const B = S.battle; const i = S.party.findIndex(h => h.equip.melee);
          B.cur = {side: 'p', i}; B.queue = []; INPUT_LOCK = 0; let snd = 0; const ds = diceSound; diceSound = (...x) => { snd++; return ds(...x); };
          heroAttack(S.party[i], B.foes[0], false); render(); let seen = 0;
          for (let k = 0; k < 20; k++) { await new Promise(r => setTimeout(r, 150)); seen = Math.max(seen, document.querySelectorAll('.fx-die').length); }
          diceSound = ds; return {seen, snd}; })()""")
        check('the prologue battle shows the dice and their sounds', D['seen'] >= 1 and D['snd'] >= 1, str(D))
        async def win():
            await pg.evaluate("S.battle.foes.forEach(f => { f.hp = 0; f.dead = true; }); checkEnd();")
            for _ in range(40):
                if await pg.locator('.modal [data-close]').count() or await pg.locator('#evScroll').count(): break
                await pg.wait_for_timeout(250)
            if await pg.locator('.modal [data-close]').count(): await pg.click('.modal [data-close]'); await pg.wait_for_timeout(400)
        await pg.evaluate("S.party[0].hp = 2; S.party[2].hp = 0; S.party[2].dead = true; S.party[2].used = S.party[2].used.map(() => 1);")
        await win()
        full = await pg.evaluate("S.party.every(h => !h.dead && h.hp === h.max && h.used.every(u => !u))")
        check('between the two fights everyone is revived with full HP and spells', full)
        # the courtyard: pick two to stay; Ithrel and Brother Hale take their places against the Giant Orc
        await pg.click('#evSkip'); await pg.wait_for_timeout(200)
        dis = await pg.evaluate("$('#proNext').disabled")
        await pg.click('[data-pick="1"]'); await pg.click('[data-pick="3"]'); await pg.click('#proNext'); await pg.wait_for_timeout(1300)
        await pg.click('#eFight'); await pg.wait_for_timeout(1300)
        Y = await pg.evaluate("({party: S.party.map(h => h.name + ':' + h.level).join(), foes: S.battle && S.battle.foes.map(f => f.name).join()})")
        check('two picked heroes are swapped for Ithrel and Brother Hale against the Giant Orc', dis and Y['party'] == 'Odran:5,Ithrel:5,Veyra:5,Brother Hale:5' and Y['foes'] == 'Giant Orc', str(Y))
        keep = await pg.evaluate("JSON.stringify(S.party.map(h => JSON.parse(S.prologue.l1[h.id])).map(h => [h.name, h.cls, h.st, h.max]))")
        old = await pg.evaluate("(() => { const f = S.battle.foes[0]; f.max = f.hp = 65; f.dmg = '2D6+4'; S.party[0].hp = 1; go(); const g = S.battle.foes[0]; return [g.max, g.dmg, S.party[0].hp === S.party[0].max]; })()")
        check('a saved courtyard fight with the old Giant Orc restarts with the new one', old == [40, '2D6+2', True], str(old))
        await pg.wait_for_timeout(300)
        if await pg.locator('#eFight').count(): await pg.click('#eFight'); await pg.wait_for_timeout(1300)
        await win()
        sink = await pg.evaluate("S.prologue && S.prologue.stage === 4 && !!document.querySelector('.pro-sinking')")
        check('the prologue ends with the castle sinking into the earth', sink)
        await pg.wait_for_timeout(4500); fall = await pg.evaluate("new DOMMatrix(document.querySelector('.pro-sinking').style.transform).f")
        check('the painted castle goes down behind the hill', fall > 15, f'{fall:.0f} pixels so far')
        await pg.click('#evSkip'); await pg.click('#proNext'); await pg.wait_for_timeout(400)
        back = await pg.evaluate("JSON.stringify(draft.map(h => [h.name, h.cls, h.st, h.max]))")
        check('after the prologue, Raise Your Party starts from the final four at level 1', back == keep and await pg.evaluate("!!document.querySelector('#begin') && draft.every(h => h.level === 1)"))
        await pg.click('#begin'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("(() => { let bad = 0; for (const reg of REGIONS) for (let i = 0; i < 3000; i++) if (pickMonsters(reg).some(m => SCRIPTED.includes(m.name))) bad++; return bad; })()")
        check('prologue monsters never appear in the wilds', r == 0, f'{r} encounters')
        await pg.evaluate("save(); leaveQuest(); screenTitle();"); await pg.wait_for_timeout(200)
        await new_quest(pg)
        check('a new quest starts at the castle', await pg.evaluate("S && S.loc === 'castle' && !S.prologue"))
        check('a new quest starts with enough supplies for 2 camps', await pg.evaluate("S.supplies") == 2)

        # every picture the game refers to must load
        bad = await pg.evaluate("""(async () => { const all = [...Object.values(ICON).flat(), ...Object.values(HEADS), ...Object.values(FULL), ...Object.values(MONS), ...Object.values(OVERWORLD), ...Object.values(PROLOGUE_ART), ...Object.values(HERO_WALK).map(w => w.src), ...CAMP];
          const r = await Promise.all(all.map(src => new Promise(ok => { const i = new Image(); i.onload = () => ok(null); i.onerror = () => ok(src); i.src = src; })));
          return {n: all.length, bad: r.filter(Boolean)}; })()""")
        check('every picture loads', not bad['bad'], f"{bad['n']} pictures, missing {bad['bad'][:3]}")

        # Party & Gear: cards render and drag reorders the party
        await pg.evaluate("castleTab = 'party'; screenCastle();"); await pg.wait_for_timeout(300)
        before = await pg.evaluate("S.party.map(h => h.name).join()")
        c0 = await pg.locator('.pcard').nth(0).bounding_box(); c1 = await pg.locator('.pcard').nth(1).bounding_box()
        x, y = c0['x'] + c0['width'] - 30, c0['y'] + 30
        await pg.mouse.move(x, y); await pg.mouse.down()
        for k in range(1, 21): await pg.mouse.move(x, y + (min(c1['y'] + c1['height'] * .75, 880) - y) * k / 20); await pg.wait_for_timeout(15)
        await pg.mouse.up(); await pg.wait_for_timeout(500)
        after = await pg.evaluate("S.party.map(h => h.name).join()")
        check('Party & Gear cards drag to reorder', before.split(',')[0] == after.split(',')[1], f'{before} -> {after}')

        # To-hit rule: force every d20 face through real attacks (heroes) and compare with the rules Doc
        r = await pg.evaluate("""(() => {
          const docDexHit = s => s < 8 ? 0 : s <= 12 ? 1 : s <= 17 ? 2 : s <= 20 ? 3 : s <= 24 ? 4 : 5;
          S.loc = 'wild'; startBattle(false, {foes: [DATA.monsters[0].name], direct: true});
          const real = Math.random; let q = []; Math.random = () => q.length ? q.shift() : .5;
          let n = 0, bad = 0;
          for (const h of S.party) for (const dex of [6, 12, 16, 20, 25]) for (const wn of ['Dagger', 'Sword', 'Sling']) {
            h.st.DEX = dex; const ranged = RANGED.includes(wn), it = newItem(wn); h.equip[ranged ? 'ranged' : 'melee'] = it;
            for (const m of [DATA.monsters[0], DATA.monsters[DATA.monsters.length - 1]]) {
              const f = makeFoe(m, 0); f.hp = f.max = 9999; S.battle.foes = [f];
              for (let nat = 1; nat <= 20; nat++) {
                q = ranged ? [(nat - .5) / 20] : [0, (nat - .5) / 20]; FXQ = []; const hp0 = f.hp;
                heroAttack(h, f, ranged); FXQ = []; delete h.status.RANGE;
                const hit = f.hp < hp0 || /twists away/.test(S.battle.log[0]);
                const bonus = docDexHit(dex) + (WPN[wn].hit || 0), keen = h.cls === 'Thief' && nat >= 15;
                n++; if (hit !== (nat !== 1 && (nat === 20 || keen || nat + bonus >= f.ac))) bad++;
              } } }
          Math.random = real; S.battle = null; return {n, bad}; })()""")
        check('to-hit rule matches the Doc', r['bad'] == 0, f"{r['n']} forced attacks, {r['bad']} wrong")

        # Build 117: the modifiers added to each die must add up to the real to-hit total and the damage dealt
        r = await pg.evaluate("""(() => {
          S.loc = 'wild'; startBattle(false, {foes: [DATA.monsters[0].name], direct: true});
          const h = S.party[0]; h.equip.melee = newItem('Sword'); h.st.STR = 16; h.st.DEX = 16;
          const f = makeFoe(DATA.monsters[0], 0); f.hp = f.max = 9999; f.ac = 2; S.battle.foes = [f];
          const last = d => d.mods && d.mods.length ? d.mods[d.mods.length - 1].to : d.val;
          let n = 0, bad = 0;
          for (let k = 0; k < 60; k++) {
            FXQ = []; const hp0 = f.hp; heroAttack(h, f, false); const dice = FXQ.filter(e => e.k === 'dice'); FXQ = [];
            dice.filter(d => !d.dmg).forEach(d => { n++; if (d.val !== 1 && last(d) !== d.val + weaponHit(h, h.equip.melee)) bad++; });
            const dd = dice.filter(d => d.dmg); if (dd.length && dd.reduce((a, d) => a + last(d), 0) !== hp0 - f.hp) bad++;
          }
          S.battle = null; return {n, bad}; })()""")
        check('dice modifiers add up to the real totals', r['bad'] == 0 and r['n'] > 0, f"{r['n']} rolls, {r['bad']} wrong")

        # Encounter mix: strays from deeper areas at 2% and 5%
        r = await pg.evaluate("""(() => { const reg = REGIONS[0], N = 40000; let up1 = 0, up2 = 0, bad = 0;
          for (let i = 0; i < N; i++) { const f = pickMonsters(reg);
            if (f.some(x => x.stray === 2)) { up2++; if (f.length !== 1) bad++; }
            if (f.some(x => x.stray === 1)) up1++;
            if (f.some(x => !x.stray && x.lvl > reg.lvl)) bad++; }
          return {up1: up1 / N * 100, up2: up2 / N * 100, bad}; })()""")
        check('stray monsters appear at about 2% and 5%', 1.6 < r['up2'] < 2.4 and 4.4 < r['up1'] < 5.6 and r['bad'] == 0, f"+2: {r['up2']:.2f}%, +1: {r['up1']:.2f}%")

        # A whole battle, clicking as fast as possible: no actions while dice roll, results only after the last die
        await pg.evaluate("""(() => { const w = DATA.weapons.find(w => /^D6/.test(w.dmg) && !RANGED.includes(w.name));
          S.party.forEach(h => { h.dead = false; h.hp = h.max; h.equip.melee = newItem(w.name); h.st.DEX = 20; h.st.STR = 18; });
          S.loc = 'wild'; startBattle(false, {foes: [DATA.monsters[0].name, DATA.monsters[1].name], direct: true});
          window.W = {clickWhileDice: 0, lastDie: 0, victoryAt: 0};
          const v = victory; victory = function () { W.victoryAt = performance.now(); W.dice = document.querySelectorAll('.fx-die').length; W.shownHP = [...document.querySelectorAll('[data-hpt^=m]')].map(x => x.textContent).join(); return v.apply(this, arguments); };
          setInterval(() => { const rolling = [...document.querySelectorAll('.fx-die')].filter(d => !d.classList.contains('settled')).length;
            if (document.querySelector('.fx-die')) W.lastDie = performance.now(); if (rolling && document.querySelector('#aMelee')) W.clickWhileDice++;}, 40); })()""")
        for _ in range(1500):   # dice add their modifiers slowly since Build 117
            if not await pg.evaluate("!!S.battle"): break
            if await pg.locator('#aMelee').count():
                try:
                    await pg.click('#aMelee', timeout=500)
                    t = pg.locator('.foe.targetable').first
                    if await t.count(): await t.click(timeout=500)
                except Exception: pass
            await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(500)
        W = await pg.evaluate("W")
        check('a full battle can be won', W['victoryAt'] > 0)
        check('no action is possible while dice are rolling', W['clickWhileDice'] == 0, f"{W['clickWhileDice']} times")
        check('victory waits for the last die', W['victoryAt'] >= W['lastDie'] - 50 and W.get('dice', 1) == 0 and set((W.get('shownHP') or '0').split(',')) == {'0'},
              f"victory {round(W['victoryAt'] - W['lastDie'])} ms after the last die")

        # Build 117: a Double Strike whose second blow kills: the card must not grey out while dice are still adding up
        await pg.evaluate("""(() => { S.loc = 'wild'; S.party.forEach(h => { h.dead = false; h.hp = h.max; h.status = {}; });
          startBattle(false, {foes: [DATA.monsters[0].name], direct: true}); delete S.battle.phase;
          const f = S.battle.foes[0]; f.hp = 1; f.ac = 15; const h = S.party[0]; h.equip.melee = newItem('Sword');
          S.battle.cur = {side: 'p', i: 0}; S.battle.queue = [];
          const real = Math.random; let q = [.99, .06]; Math.random = () => q.length ? q.shift() : .99;
          heroAttack(h, f, false); Math.random = real; render();
          window.G = {early: 0}; const t = setInterval(() => { const card = document.querySelector('.foe[data-foe="0"]');
            if (card && card.classList.contains('dead') && document.querySelector('.fx-die:not(.judged)')) G.early++; }, 30);
          setTimeout(() => clearInterval(t), 12000); })()""")
        await pg.wait_for_timeout(12500)
        G = await pg.evaluate("({early: G.early, dead: S.battle ? S.battle.foes[0].dead : true, grey: !!document.querySelector('.foe.dead')})")
        check('a monster killed by a Double Strike greys out only after the dice add up', G['early'] == 0 and G['dead'], f"{G['early']} early moments")
        await pg.evaluate("S.battle = null")

        # Build 120: Supplies for camp. 5% after the first win, +5% a win, certain on the 20th, back to 5% after a find;
        # no supplies means no rest; the first rest in a camp uses one; leaving camp while wounded asks first.
        R = await pg.evaluate("""(() => { const r = Math.random, out = {};
          S.supplies = 0; S.supplyN = 0; Math.random = () => .999; for (let i = 0; i < 19; i++) rollSupplies();
          out.n19 = S.supplyN; out.s19 = S.supplies; rollSupplies(); out.s20 = S.supplies; out.n20 = S.supplyN;
          Math.random = () => .04; rollSupplies(); out.first = S.supplies; Math.random = r;
          S.supplies = 0; S.battle = null; S.loc = 'wild'; S.party.forEach(h => { h.dead = false; h.hp = h.max; }); enterCamp();
          out.blocked = document.querySelector('#rest').disabled;
          S.supplies = 2; screenCamp(); document.querySelector('#rest').click(); out.after = [S.supplies, S.campLit, S.rest.on];
          S.rest.on = false; screenCamp(); S.party[0].hp = 1; document.querySelector('#leave').click();
          out.warn = !!document.querySelector('#wwGo'); document.querySelector('#wwGo').click();
          out.left = [S.loc, S.campLit]; S.party[0].hp = S.party[0].max; return out; })()""")
        check('Supplies for camp: 100% on the 20th win, then back to 5%', R['n19'] == 19 and R['s19'] == 0 and R['s20'] == 1 and R['n20'] == 0 and R['first'] == 2, str(R))
        check('no supplies means no rest; the first rest uses one; leaving while wounded warns first',
              R['blocked'] and R['after'] == [1, True, True] and R['warn'] and R['left'] == ['wild', False], str(R))
        await pg.evaluate("go()"); await pg.wait_for_timeout(300)
        S2 = await pg.evaluate("(() => { S.loc = 'castle'; S.supplies = 3; return partyGear(); })()")
        check('Party & Gear shows the supplies count', 'Enough supplies for 3 camps' in S2)

        # Build 121: the open world. Every place, spawn point and the way east can be walked to; walking up to a place opens its
        # scroll; touching a group starts its fight; beaten groups go, fled ones stay; the camp and the thorns follow the story.
        await pg.evaluate("document.querySelectorAll('.modal').forEach(m => m.remove()); S.battle = null; S.event = null; S.region = 'road'; S.loc = 'wild'; delete S.ow; S.owSeen = []; S.loreEver = []; S.events = {}; S.uniquesFound = []; S.party.forEach(h => { h.dead = false; h.hp = h.max; }); go(); OW.safe = 1e9")
        await pg.wait_for_timeout(700)
        F = await pg.evaluate("""(() => { const M = owMap(), seen = new Set(), st = 8, key = (x, y) => x + ',' + y, flood = () => { seen.clear(); const q = [[Math.round(S.ow.x / st), Math.round(S.ow.y / st)]]; seen.add(key(...q[0]));
            while (q.length) { const [x, y] = q.pop(); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = key(x + a, y + b); if (!seen.has(k) && !owBlocked((x + a) * st, (y + b) * st)) { seen.add(k); q.push([x + a, y + b]); } } } };
          const near = (px, py, r) => [...seen].some(k => { const [x, y] = k.split(',').map(Number); return Math.hypot(x * st - px, (y * st - py) * 1.2) < r; });
          flood(); const lost = M.places.filter(p => !near((p[1] + .5) * TILE, (p[2] + .8) * TILE, p[3] === 'exit' ? 58 : 36)).map(p => p[0]).concat(M.spawns.filter(p => !near((p[0] + .5) * TILE, (p[1] + .5) * TILE, 9)).map(p => 'spawn ' + p));
          const shut = !near(owEast() - 24, 35.5 * TILE, 9); S.events.beastcamp = true; flood(); const open = near(owEast() - 24, 35.5 * TILE, 12); S.events.beastcamp = false;
          return {lost, shut, open, gate: near(7.5 * TILE, 40.6 * TILE, 9), rows: M.rows.every(r => r.length === M.rows[0].length), ground: OW_IMG.ground.width === owEast() && OW_IMG.ground.height === M.rows.length * TILE}; })()""")
        check('every place on the Old Road can be walked to', not F['lost'] and F['gate'] and F['rows'] and F['ground'], str(F))
        check('the thorns block the way to Bramblewood until the camp is beaten', F['shut'] and F['open'])
        x0 = await pg.evaluate("S.ow.x"); await pg.keyboard.down('ArrowRight'); await pg.wait_for_timeout(700); await pg.keyboard.up('ArrowRight')
        x1 = await pg.evaluate("S.ow.x"); check('the arrow keys walk the party', x1 > x0 + 25, f'{x1 - x0:.0f} pixels')
        bx = await pg.locator('#owMap').bounding_box(); await pg.mouse.move(bx['x'] + 30, bx['y'] + bx['height'] * .55); await pg.mouse.down(); await pg.wait_for_timeout(500); await pg.mouse.up()
        check('press and hold on the map walks the party', await pg.evaluate("S.ow.x") < x1 - 15)
        put = lambda x, y: f"S.ow.foes = []; S.ow.x = {x} * TILE; S.ow.y = {y} * TILE; OW.near = null;"
        await pg.evaluate(put(28.5, 39.6)); await pg.wait_for_timeout(300)
        L = await pg.evaluate("({ev: S.event, scroll: !!$('#evScroll'), lore: S.loreEver.join()})")
        check('walking up to the milestone opens its scroll', L['scroll'] and L['ev'] == {'id': 'lore', 'n': 0} and L['lore'] == '0', str(L))
        await pg.click('#evSkip'); await pg.click('#evOn'); await pg.wait_for_timeout(300)
        check('Carry on returns to the same spot on the map', await pg.evaluate("!!OW && !S.event && Math.abs(S.ow.x - 28.5 * TILE) < 3"))
        await pg.evaluate(put(56.5, 45)); await pg.wait_for_timeout(250); c1 = await pg.evaluate("!S.event && $('#owSay').textContent")
        await pg.evaluate(put(79.5, 56.9)); await pg.wait_for_timeout(250)
        check('the burnt-out cart only opens its scroll the second time it is met', bool(c1) and await pg.evaluate("S.event && S.event.n === 7"), str(c1))
        await pg.evaluate("S.event = null; go(); OW.safe = 0; S.ow.x = 22 * TILE; S.ow.y = 40.5 * TILE; S.ow.foes = [owGroup([22, 40])]; window.GR = S.ow.foes[0].picked.map(f => f.name).join();"); await pg.wait_for_timeout(1500)
        E = await pg.evaluate("({ph: S.battle && S.battle.phase, same: S.battle && S.battle.foes.map(f => f.name).join() === GR})")
        check('touching a group opens Monsters approach with that same group', E['ph'] == 'encounter' and E['same'], str(E))
        FL = await pg.evaluate("(() => { const r = Math.random; Math.random = () => 0; tryFlee(S.party[0]); Math.random = r; document.querySelector('.modal [data-close]').click(); const a = [S.ow.foes.length, S.ow.foes[0] && S.ow.foes[0].calm > 0]; S.ow.fight = 0; go(); return [...a, S.ow.foes.length]; })()")
        check('a group the party fled from stays and loses the trail; a beaten group is gone', FL == [1, True, 0], str(FL))
        cold = await pg.evaluate("S.loreEver = [0,1,2,3,4,5]; S.party[0].level = 2; owCampReady()")
        await pg.evaluate("S.loreEver.push(6); go(); " + put(115.5, 33.3)); await pg.wait_for_timeout(300)
        check('the Beastman camp waits for 7 lore entries and a level 2 hero', not cold and await pg.evaluate("S.event && S.event.id === 'beastcamp'"))
        await pg.evaluate("S.event = null; S.events.beastcamp = true; go(); OW.safe = 1e9; " + put(122.8, 35.6)); await pg.keyboard.down('ArrowRight'); await pg.wait_for_timeout(1200); await pg.keyboard.up('ArrowRight')
        check('past the thorns the road leads into Bramblewood', await pg.evaluate("S.region === 'wood' && !!$('#explore')"))
        await pg.evaluate("S.region = 'road'; S.party[0].level = 1; go(); OW.safe = 1e9; " + put(7.5, 41.6)); await pg.keyboard.down('ArrowUp'); await pg.wait_for_timeout(900); await pg.keyboard.up('ArrowUp')
        check('walking through the gate goes home to the castle', await pg.evaluate("S.loc") == 'castle')
        # The pace Paul asked for on 25 Dec: chases at well under the party's speed, and a save from the first, smaller map starts again at the gate.
        PC = await pg.evaluate("(() => { S.loc = 'wild'; S.ow = {area: 'road', x: 900, y: 500, dir: 'down', foes: [], walked: 0}; go(); return [Math.max(OW_SPEED.chase, OW_SPEED.beast) <= OW_SPEED.hero * .6, S.ow.wide === owEast(), S.ow.foes.length > 5]; })()")
        check('monsters are far slower than the party, and saves from the smaller map restart at the gate', all(PC), str(PC))
        SO = await pg.evaluate("(() => { S.loc = 'wild'; S.region = 'road'; S.battle = null; S.event = null; go(); const seen = new Set(), was = CanvasRenderingContext2D.prototype.drawImage; CanvasRenderingContext2D.prototype.drawImage = function (i, ...a) { const k = Object.keys(OW_IMG).find(k => /^(hero|walk)-/.test(k) && OW_IMG[k] === i); if (k) seen.add(k); return was.call(this, i, ...a); }; owDraw(OW); CanvasRenderingContext2D.prototype.drawImage = was; const home = !!$('#home'); S.event = {id: 'lore', n: 0}; screenEvent(); const ev = !!$('#evHome'); S.event = null; S.region = 'wood'; go(); const wood = !!$('#home'); S.region = 'road'; return [[...seen].sort().join(), home, ev, wood]; })()")
        check('only the leader is on the map, with no castle button there; Bramblewood keeps its button', SO == ['walk-fighter', False, False, True], str(SO))
        LD = await pg.evaluate("(() => { const was = S.party.slice(), who = () => owSeenHeroes().map(h => h.cls).join(), D = was.find(h => h.cls === 'Dwarf'), F = was.find(h => h.cls === 'Fighter'); S.party = [D, F]; const a = who(); S.party = [F, D]; const b = who(); F.dead = true; const c = who(); F.dead = false; S.party = was; return [a, b, c]; })()")
        check('the Dwarf shows when he leads, the Fighter when he leads, and the next one up if the leader falls', LD == ['Dwarf', 'Fighter', 'Dwarf'], str(LD))
        O2 = await pg.evaluate("(() => { S.loc = 'wild'; delete S.ow; S.events = {stash: 2}; go(); return [owStashes().join(), !!OW, S.ow.foes.length]; })()")
        check('older quests land at the gate with their opened caches still open', O2[0] == '0,1' and O2[1] and O2[2] > 5, str(O2))

        # Build 118: a damage spell's cry and cast sound come after its dice have landed, never while they roll
        for sp in ['Magic Missile', 'Fireball', 'Lightning Bolt']:
            await pg.evaluate("""(sp) => { S.loc = 'wild'; S.party.forEach(h => { h.dead = false; h.hp = h.max; h.status = {}; });
              startBattle(false, {foes: [DATA.monsters[0].name, DATA.monsters[0].name], direct: true}); delete S.battle.phase;
              S.battle.foes.forEach(f => { f.hp = f.max = 9999; });
              const h = S.party[0]; window.SPC = {cls: h.cls, book: h.book, used: h.used}; h.cls = 'Magic User'; h.book = [sp]; h.used = {};
              S.battle.cur = {side: 'p', i: 0}; S.battle.queue = [];
              window.SP = {t0: performance.now(), cry: [], sfx: [], dice: 0};
              const g = grunt, p = playSfx, d = diceFx; window.SPR = {g, p, d};
              grunt = u => { SP.cry.push(performance.now() - SP.t0); };
              playSfx = (n, ...a) => { if (/missile|fireball_cast|lightning/.test(n)) SP.sfx.push(performance.now() - SP.t0); return p(n, ...a); };
              diceFx = e => { SP.dice = Math.max(SP.dice, performance.now() - SP.t0 + (e.tumble || 0)); return d(e); };
              castSpell(h, 0, S.battle.foes[0]); render(); }""", sp)
            await pg.wait_for_timeout(4000)
            C = await pg.evaluate("""(() => { grunt = SPR.g; playSfx = SPR.p; diceFx = SPR.d; Object.assign(S.party[0], SPC); S.battle = null; return SP; })()""")
            first = min(C['cry'] + C['sfx']) if C['cry'] + C['sfx'] else -1
            check(f'{sp}: the cry and cast sound wait for the dice', C['dice'] > 0 and len(C['cry']) == 1 and first >= C['dice'],
                  f"dice landed {C['dice']:.0f} ms, cry {C['cry']}, sound {C['sfx']}")

        check('no script errors', not errs, '; '.join(errs[:3]))
        real_missing = [u for u in missing if 'fonts.g' not in u]
        check('no missing files', not real_missing, ', '.join(real_missing[:3]))
        await b.close()
    srv.shutdown()
    print(f'\n{"ALL PASSED" if not FAILS else str(len(FAILS)) + " FAILED"}')
    sys.exit(1 if FAILS else 0)

asyncio.run(main())
