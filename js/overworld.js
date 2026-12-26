/* ---------------- the open world (Build 121) ----------------
   Areas with a map in MAPS are walked in real time, seen from above; the others still use the Explore button.
   The party leader walks and the other living heroes follow in marching order. Monsters roam in sight: touching a group
   opens the usual "Monsters approach" panel. Places on the map open the scrolls in event-screens.js.
   Pictures are in art/overworld/ (listed in data/art.js) and the map is data/map-road.js, so either can be redrawn on its own. */
const MAPS = {road: MAP_ROAD};
const TILE = 24, HERO_W = 40, HERO_H = 52, TREE_W = 80, TREE_H = 104;
/* How busy the wilds are. Every number that decides how often the party has to fight is here. */
const OW_SPEED = {hero: 96, wander: 15, chase: 48, beast: 56};   // pixels a second: a chase comes at half the party's pace, beasts a little quicker
const OW_SEE = 5 * TILE, OW_LOSE = 7 * TILE;                      // how near a group notices the party, and how far before it gives up
const OW_GROUPS = 11, OW_RESPAWN = 60;                           // groups on the map at once, and seconds before a beaten one is replaced (always out of sight)
const OW_HIDDEN = [.003, 150];                                   // off the road: chance a step of something unseen, and the steps since the last one before it can happen
const OW_GAP = 13;   // how far behind each follower walks, in steps of 3 pixels
const owWho = h => h.cls.toLowerCase().replace(' ', '-');
// Who is seen on the map: the living heroes whose class has a walking sheet, in marching order. Until every class has one, the rest are there unseen.
const owSeenHeroes = () => { const up = S.party.filter(p => !p.dead), film = up.filter(p => HERO_WALK[owWho(p)]); return film.length ? film : up.slice(0, 1); };
const OW_IMG = {};
let OW = null;   // the running map: canvas, camera, keys, followers' trail. Everything worth saving is in S.ow
const owKeys = new Set();
function owLoad() {
  return Promise.all(Object.entries({...OVERWORLD, ...Object.fromEntries(Object.entries(HERO_WALK).map(([k, v]) => ['walk-' + k, v.src])), ...Object.fromEntries(Object.entries(MONS).map(([k, v]) => ['m:' + k, v]))}).map(([k, src]) => OW_IMG[k] || new Promise(ok => {
    const i = new Image(); i.onload = i.onerror = () => { OW_IMG[k] = i; ok(); }; i.src = src;
  })));
}
const owMap = () => MAPS[S.region];
const owHash = (x, y) => { const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return n - Math.floor(n); };
const owTile = (px, py) => { const r = owMap().rows[Math.floor(py / TILE)]; return (r && r[Math.floor(px / TILE)]) || 'T'; };
const owOpenEast = () => !!(S.events && S.events.beastcamp);   // the Beastmen's map shows the way through the thorns
const owCampReady = () => !(S.events && S.events.beastcamp) && (S.loreEver || []).length >= 7 && S.party.some(h => h.level >= 2);
// How far each thing on the ground blocks the way (half width, half depth in pixels); anything not listed can be walked over.
const OW_SOLID = {milestone: [8, 5], gibbet: [8, 5], shrine: [15, 8], skulls: [14, 7], splitstone: [15, 7], cart: [24, 9], gallows: [9, 6], signpost: [5, 4], thicket: [18, 8], oak: [32, 10], cairn: [15, 8], chest: [13, 7], camp: [18, 9],
  graves: [27, 8], boulder: [21, 9], ruin: [40, 10], stump: [14, 7], standing: [27, 8]};
// Is this place still on the map? Things that have been taken are gone.
function owHere([kind, , , what, n]) {
  const E = S.events || {};
  if (what === 'bandit') return !E.bandit;
  if (what === 'stash') return !owStashes().includes(n);
  if (what === 'chest') return !E.chest && !(S.uniquesFound || []).includes("Beggar's Guile") && S.party.some(h => !h.dead && h.cls === 'Thief');
  if (what === 'exit') return !owOpenEast();
  return true;
}
const owStashes = () => { const E = S.events = S.events || {}; if (!E.stashOpen) E.stashOpen = [0, 1, 2].slice(0, E.stash || 0); return E.stashOpen; };   // older quests only kept a count
const owEast = () => owMap().rows[0].length * TILE;
function owBlocked(x, y, foe) {
  for (const [dx, dy] of [[-7, -5], [7, -5], [-7, 3], [7, 3]]) if ('T#~C'.includes(owTile(x + dx, y + dy))) return true;
  if (x > owEast() - 3.6 * TILE && (foe || !owOpenEast())) return true;   // the thorns
  return owMap().places.concat(owMap().scenery).some(p => { const s = OW_SOLID[p[0]]; return s && owHere(p) && Math.abs(x - (p[1] + .5) * TILE) < s[0] + 6 && Math.abs(y - (p[2] + .8) * TILE) < s[1] + 4; });
}
function owGroup(at) {   // one roaming group, rolled by the same encounter rules as before (strays included)
  const picked = pickMonsters(region()); return {picked, x: (at[0] + .5) * TILE, y: (at[1] + .5) * TILE, hx: at[0], hy: at[1], calm: 0};
}
function owSpawn(far) {
  const O = S.ow, free = owMap().spawns.filter(([x, y]) => Math.hypot(x * TILE - O.x, y * TILE - O.y) > far * TILE && !O.foes.some(f => f.hx === x && f.hy === y));
  if (free.length) O.foes.push(owGroup(free[Math.floor(Math.random() * free.length)]));
}
function owEnter() {   // arriving from the castle (or an older save): at the gate, with the area freshly stocked
  const [x, y] = owMap().start; S.ow = {area: S.region, wide: owEast(), x: (x + .5) * TILE, y: (y + .5) * TILE, dir: 'down', foes: [], walked: 0, sinceAmbush: 0};
  for (let i = 0; i < OW_GROUPS; i++) owSpawn(16);
}
function screenMap() {
  const fresh = !S.ow || S.ow.area !== S.region || S.ow.wide !== owEast();   // a quest saved on an older, smaller map starts again at the gate
  if (fresh) owEnter();
  const O = S.ow; S.owSeen = S.owSeen || []; S.events = S.events || {};
  if (O.fight !== undefined) {   // back from a fight with a roaming group: beaten groups are gone; one the party fled from loses the trail for a while
    const f = O.foes[O.fight]; if (f && O.fled) { f.calm = 12; } else if (f) O.foes.splice(O.fight, 1);
    delete O.fight;
  }
  delete O.fled;
  $('#app').innerHTML = header() + `<div class="main ow-main"><div class="parch panel ow-panel">
    <div class="ow-stage"><canvas id="owMap" tabindex="0" aria-label="${esc(region().name)}, seen from above. Walk with the arrow keys or W A S D."></canvas>${fresh ? `<div class="ow-title">${esc(region().name)}</div>` : ''}<div class="ow-say" id="owSay" aria-live="polite"></div><button class="btn red small ow-look" id="owLook" hidden>Look closer</button></div>
    <div class="row ow-acts"><button class="btn" id="camp">Make camp</button>
      <span class="note">Walk home through the castle gate. Walk with the arrow keys or WASD, or press and hold on the map. Space looks closer.</span></div>
    ${S.lastResult ? `<div class="log" style="margin-top:10px">${S.lastResult}</div>` : ''}
  </div>${roster()}</div>`;
  wireSheets(); wireWildButtons();
  const cv = $('#owMap'), me = OW = {cv, g: cv.getContext('2d'), t: 0, last: 0, safe: 4, point: null, trail: [], step: 0, near: null, spawnIn: OW_RESPAWN, saveIn: 2, dark: document.createElement('canvas'), said: ''};
  const back = {down: [0, -3], up: [0, 3], left: [3, 0], right: [-3, 0]}[O.dir] || [0, 0]; let bx = O.x, by = O.y;   // the others start in line behind the leader, not on top of him
  for (let i = 0; i < 90; i++) { me.trail.push({x: bx, y: by, dir: O.dir}); if (!owBlocked(bx + back[0], by + back[1])) { bx += back[0]; by += back[1]; } }
  owKeys.clear();
  const at = e => { const r = cv.getBoundingClientRect(); return {x: (e.clientX - r.left) / r.width * cv.width, y: (e.clientY - r.top) / r.height * cv.height}; };
  cv.onpointerdown = e => { me.point = at(e); try { cv.setPointerCapture(e.pointerId); } catch (x) {} cv.focus({preventScroll: true}); e.preventDefault(); };
  cv.onpointermove = e => { if (me.point) me.point = at(e); };
  cv.onpointerup = cv.onpointercancel = () => { me.point = null; };
  cv.oncontextmenu = e => e.preventDefault();
  $('#owLook').onclick = () => owLook();
  owBuild(me); owSize(me);
  owLoad().then(() => { if (OW === me && cv.isConnected) { cv.focus({preventScroll: true}); requestAnimationFrame(t => { me.last = t; owFrame(me, t); }); } });
  if (owCampReady() && !S.events.smokeSaid) { S.events.smokeSaid = true; owSay('Woodsmoke drifts in on the wind from the far end of the road.', 6); }
}
function owSize(me) {   // whole-number zoom, so every pixel of the art stays square and sharp
  const w = me.cv.parentNode.clientWidth, dpr = window.devicePixelRatio || 1, phone = w < 600, h = Math.round(phone ? Math.min(w * 1.12, innerHeight * .62) : Math.min(w * .66, Math.max(380, innerHeight - 210)));
  const z = Math.max(1, Math.round(dpr * w / (phone ? 250 : 430)));
  me.cv.style.height = h + 'px'; me.cv.width = me.dark.width = Math.ceil(w * dpr / z); me.cv.height = me.dark.height = Math.ceil(h * dpr / z); me.w = w;
}
/* Everything that stands still, sorted once from back to front. y is where its foot touches the ground. */
function owBuild(me) {
  const M = owMap(), R = M.rows, W = R[0].length, still = [], solidT = (x, y) => !R[y] || !R[y][x] || 'T#'.includes(R[y][x]);
  for (let y = 0; y < R.length; y++) for (let x = 0; x < W; x++) if (R[y][x] === 'T') {
    const h = owHash(x, y), edge = !solidT(x - 1, y) || !solidT(x + 1, y) || !solidT(x, y - 1) || !solidT(x, y + 1);
    if (!edge && h > .55) continue;
    const northOpen = [1, 2, 3, 4].some(k => !solidT(x, y - k)), pick = Math.floor(owHash(y, x) * 97);   // only bare trees stand just south of open ground, so they don't hide it
    still.push({k: 'tree', n: northOpen ? [0, 3][pick % 2] : [0, 2, 4, 1, 2, 3, 4, 5, 2][pick % 9], x: (x + .5) * TILE + (h - .3) * 14, y: (y + .95) * TILE - owHash(x + 9, y) * 8, flip: h > .27});
  }
  if (M.castle) { const [x, y, w, h] = M.castle; still.push({k: 'castle', x: (x + w / 2) * TILE, y: (y + h) * TILE + 6}); }
  M.places.forEach((p, i) => still.push({k: 'place', p, i, x: (p[1] + .5) * TILE, y: (p[2] + 1) * TILE - (p[0] === 'ruts' || p[0] === 'bandit' ? 26 : 0)}));
  M.scenery.forEach(p => still.push({k: 'place', p, x: (p[1] + .5) * TILE, y: (p[2] + 1) * TILE}));
  me.still = still.sort((a, b) => a.y - b.y); me.W = W * TILE; me.H = R.length * TILE;
}
let owSayT = null;
function owSay(txt, secs = 3.5) { const el = $('#owSay'); if (!el) return; el.innerHTML = txt; el.classList.add('show'); clearTimeout(owSayT); owSayT = setTimeout(() => el.classList.remove('show'), secs * 1000); }
/* ---- walking, monsters and time ---- */
function owFrame(me, t) {
  if (OW !== me || !me.cv.isConnected || !S || S.battle) { if (OW === me) OW = null; return; }
  const dt = Math.min(.05, (t - me.last) / 1000); me.last = t;
  if (me.cv.parentNode.clientWidth !== me.w) owSize(me);
  if (!document.querySelector('.modal') && !document.hidden) { me.t += dt; owStep(me, dt); }
  if (OW !== me || !me.cv.isConnected) return;   // something opened a scroll or a fight
  owDraw(me); requestAnimationFrame(n => owFrame(me, n));
}
function owMove(o, dx, dy, foe) {   // slides along walls instead of sticking to them
  let ok = false;
  if (dx && !owBlocked(o.x + dx, o.y, foe)) { o.x += dx; ok = true; }
  if (dy && !owBlocked(o.x, o.y + dy, foe)) { o.y += dy; ok = true; }
  return ok;
}
function owStep(me, dt) {
  const O = S.ow, K = k => owKeys.has(k); let vx = (K('right') ? 1 : 0) - (K('left') ? 1 : 0), vy = (K('down') ? 1 : 0) - (K('up') ? 1 : 0);
  if (!vx && !vy && me.point && me.cam) { const dx = me.point.x + me.cam.x - O.x, dy = me.point.y + me.cam.y - O.y + 12; if (Math.hypot(dx, dy) > 9) { vx = dx; vy = dy; } }
  me.safe = Math.max(0, me.safe - dt); const wasWalking = me.walking; me.walking = false;
  if (vx || vy) {
    const L = Math.hypot(vx, vy), d = OW_SPEED.hero * dt, ox = O.x, oy = O.y, was = [Math.floor(O.x / TILE), Math.floor(O.y / TILE)];
    O.dir = Math.abs(vx) > Math.abs(vy) * .8 ? (vx > 0 ? 'right' : 'left') : vy > 0 ? 'down' : 'up';
    if (owMove(O, vx / L * d, vy / L * d)) {
      const gone = Math.hypot(O.x - ox, O.y - oy); me.walking = true; if (!wasWalking) me.step = 0; me.step += gone; O.walked += gone; me.gap = (me.gap || 0) + gone;
      while (me.gap >= 3) { me.gap -= 3; me.trail.unshift({x: O.x, y: O.y, dir: O.dir}); me.trail.length = 90; }
      while (O.walked >= 3 * TILE) { O.walked -= 3 * TILE; passTime(1); const c = $('#clock'); if (c) c.textContent = fmtClock(S.clock); }   // three tiles to the minute
      if (was[0] !== Math.floor(O.x / TILE) || was[1] !== Math.floor(O.y / TILE)) if (owNewTile(me)) return;
    }
  }
  if (owPlaces(me)) return;
  if (owFoes(me, dt)) return;
  if ((me.spawnIn -= dt) <= 0) { me.spawnIn = OW_RESPAWN; if (O.foes.length < OW_GROUPS) owSpawn(20); }
  if ((me.saveIn -= dt) <= 0) { me.saveIn = 3; save(); }
}
function owNewTile(me) {
  const O = S.ow, M = owMap(), c = owTile(O.x, O.y), tx = O.x / TILE, ty = O.y / TILE;
  if (M.castle) { const [x, y, w, h] = M.castle; if (ty < y + h + 1 && Math.abs(tx - (x + w / 2)) < .9 && O.dir === 'up') { S.loc = 'castle'; castleTab = 'square'; restAll(); S.lastResult = ''; save(); go(); return true; } }   // walked home, through the gate
  if (O.x > owEast() - 1.6 * TILE && owOpenEast()) { S.region = 'wood'; if (!S.visited.includes('wood')) S.visited.push('wood'); S.lastResult = '<div class="sys">Following the crude map, the party slips between the thorns and into Bramblewood.</div>'; delete S.ow; scheduleEnc(); save(); go(); return true; }
  // Off the road, something unseen may be lying in wait. The road itself is watched, but never hides anything.
  O.sinceAmbush = (O.sinceAmbush || 0) + 1;
  if ('.,'.includes(c) && O.sinceAmbush > OW_HIDDEN[1] && !me.safe && Math.random() < OW_HIDDEN[0]) { O.sinceAmbush = 0; save(); startBattle(); return true; }
  return false;
}
function owPlaces(me) {
  const O = S.ow, M = owMap(); let near = null, best = 1e9;
  M.places.forEach((p, i) => { if (!owHere(p)) return; const d = Math.hypot((p[1] + .5) * TILE - O.x, ((p[2] + .8) * TILE - O.y) * 1.2), r = p[3] === 'camp' ? 62 : p[0] === 'oak' ? 56 : p[3] === 'exit' ? 60 : 40; if (d < r && d < best) { best = d; near = i; } });
  if (near !== me.near) {
    me.near = near; const b = $('#owLook'), p = near === null ? null : M.places[near];
    if (p && p[3] === 'exit') { owSay('A wall of thorns has closed over the road. There must be a way through.'); if (b) b.hidden = true; return false; }
    if (p && p[3] === 'camp') { if (owCampReady()) return owOpen(near); owSay(owOpenEast() ? 'The Beastmen’s fire is cold. Their map points east, through the thorns.' : 'A ring of stones and cold ashes. Someone camps here, but not now.'); if (b) b.hidden = true; return false; }
    const first = p && !S.owSeen.includes(near); if (b) b.hidden = !p || first;
    if (first) return owOpen(near);
  }
  return false;
}
function owLook() { if (OW && OW.near !== null && !$('#owLook').hidden) owOpen(OW.near); }
function owOpen(i) {   // returns true when a scroll has taken over the screen
  const [kind, , , what, n] = owMap().places[i], fresh = !S.owSeen.includes(i); if (fresh) S.owSeen.push(i);
  if (what === 'twin' && fresh && !owMap().places.some((p, j) => j !== i && p[3] === 'twin' && p[4] === n && S.owSeen.includes(j))) {   // the first of the pair looks like nothing much
    owSay(kind === 'cart' ? 'A burnt-out cart, its axle snapped.' : 'A crow watches from a gallows tree as you pass.'); return false;
  }
  if (what === 'twin' && !owMap().places.every(p => p[3] !== 'twin' || p[4] !== n || S.owSeen.includes(owMap().places.indexOf(p)))) { owSay(kind === 'cart' ? 'A burnt-out cart, its axle snapped.' : 'The crow has not moved.'); return false; }
  owKeys.clear(); if (fresh) passTime(5);
  if (what === 'lore' || what === 'twin') { S.loreEver = S.loreEver || []; if (!S.loreEver.includes(n)) S.loreEver.push(n); S.event = {id: 'lore', n}; }
  else if (what === 'bandit') S.event = {id: 'bandit'};
  else if (what === 'stash') S.event = {id: 'stash', v: n};
  else if (what === 'chest') S.event = {id: 'chest'};
  else if (what === 'camp') S.event = {id: 'beastcamp'};
  save(); screenEvent(); return true;
}
function owFoes(me, dt) {
  const O = S.ow;
  for (let i = 0; i < O.foes.length; i++) {
    const f = O.foes[i], dx = O.x - f.x, dy = O.y - f.y, D = Math.hypot(dx, dy);
    f.calm = Math.max(0, (f.calm || 0) - dt); f.bang = Math.max(0, (f.bang || 0) - dt);
    if (!f.hunt && !f.calm && !me.safe && D < OW_SEE) { f.hunt = true; f.bang = .7; }
    if (f.hunt && (D > OW_LOSE || f.calm)) { f.hunt = false; f.gx = undefined; }
    let vx = 0, vy = 0, sp = OW_SPEED.wander;
    if (f.bang) continue;   // a moment's warning before it comes
    if (f.hunt) { vx = dx; vy = dy; sp = f.picked[0].type === 'Beast' ? OW_SPEED.beast : OW_SPEED.chase; }
    else {
      if (f.gx === undefined || (f.wait = (f.wait || 0) - dt) < -6) { const a = Math.random() * 6.28, r = Math.random() * 2.4; f.gx = (f.hx + .5 + Math.cos(a) * r) * TILE; f.gy = (f.hy + .5 + Math.sin(a) * r) * TILE; f.wait = Math.random() * 2.5; }
      if (f.wait <= 0) { vx = f.gx - f.x; vy = f.gy - f.y; if (Math.hypot(vx, vy) < 3) { f.gx = undefined; vx = vy = 0; } }
    }
    f.on = !!(vx || vy);
    if (f.on) { const L = Math.hypot(vx, vy), m = Math.min(L, sp * dt); owMove(f, vx / L * m, vy / L * m, true); if (Math.abs(vx) > 4) f.left = vx < 0; }
    if (D < 21 && !me.safe && !f.calm) { O.fight = i; O.fled = false; owKeys.clear(); f.hunt = false; f.gx = undefined; save(); startBattle(false, {picked: JSON.parse(JSON.stringify(f.picked))}); return true; }
  }
  return false;
}
/* ---- drawing ---- */
function owDraw(me) {
  const {g, cv, t} = me, O = S.ow, w = cv.width, h = cv.height, I = OW_IMG; g.imageSmoothingEnabled = false;
  const cx = Math.round(Math.max(0, Math.min(me.W - w, O.x - w / 2))), cy = Math.round(Math.max(0, Math.min(me.H - h, O.y - 22 - h / 2))); me.cam = {x: cx, y: cy};
  g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#070806'; g.fillRect(0, 0, w, h); g.translate(-cx, -cy);
  g.drawImage(I.ground, cx, cy, w, h, cx, cy, w, h);
  const list = me.still.filter(s => s.y > cy - 4 && s.y < cy + h + 330 && s.x > cx - 170 && s.x < cx + w + 170 && (s.k !== 'place' || owHere(s.p)));
  owSeenHeroes().forEach((hr, i) => { const p = i ? me.trail[Math.min(89, i * OW_GAP)] : O;
    // going up or down, followers step out to one side (left, right, left) so they aren't hidden behind the leader
    const F = me.flank = me.flank || [], to = i && (p.dir === 'up' || p.dir === 'down') ? (i % 2 ? -17 : 17) : 0; F[i] = F[i] === undefined ? to : F[i] + (to - F[i]) * (me.walking ? .07 : 0);
    list.push({k: 'hero', hr, i, x: p.x + F[i], y: p.y + .1 * (4 - i), dir: p.dir}); });
  O.foes.forEach(f => list.push({k: 'foe', f, x: f.x, y: f.y}));
  list.sort((a, b) => a.y - b.y);
  const shadow = (x, y, r) => { g.fillStyle = 'rgba(0,0,0,.5)'; g.beginPath(); g.ellipse(x, y, r, r * .38, 0, 0, 7); g.fill(); };
  const fire = owCampReady(), lights = [];
  for (const s of list) {
    const x = Math.round(s.x), y = Math.round(s.y);
    if (s.k === 'tree') {
      const hide = y > O.y && y - O.y < 98 && Math.abs(x - O.x) < 40; g.globalAlpha = hide ? .38 : 1;   // trees in front of the party thin out so it is never lost
      if (s.flip) { g.save(); g.translate(x, 0); g.scale(-1, 1); g.drawImage(I.trees, s.n * TREE_W, 0, TREE_W, TREE_H, -TREE_W / 2, y - TREE_H + 6, TREE_W, TREE_H); g.restore(); } else g.drawImage(I.trees, s.n * TREE_W, 0, TREE_W, TREE_H, x - TREE_W / 2, y - TREE_H + 6, TREE_W, TREE_H);
      g.globalAlpha = 1;
    } else if (s.k === 'castle') { const i = I.castle; g.drawImage(i, x - i.width / 2, y - i.height + 8); lights.push([x - 25, y - 66, 74], [x + 25, y - 66, 74]); }
    else if (s.k === 'place') {
      const kind = s.p[0];
      if (kind === 'camp') { const f = fire ? Math.floor(t * 7) % 2 : 2; g.drawImage(I.campfire, f * 48, 0, 48, 44, x - 24, y - 40, 48, 44); if (fire) lights.push([x, y - 16, 120]); }
      else if (kind === 'thorns') for (let k = -4; k < 5; k++) g.drawImage(I.thorns, x - 34 + (k & 1) * 14, y - 52 + k * 20);
      else { const i = I[kind]; if (i) g.drawImage(i, x - (i.width >> 1), y - i.height + 3); if (kind === 'shrine') lights.push([x, y - 10, 44]); }
    } else if (s.k === 'hero') {
      const who = owWho(s.hr), film = HERO_WALK[who], i = I[film ? 'walk-' + who : 'hero-' + who], row = s.dir === 'down' ? 0 : s.dir === 'up' ? 2 : 1, fr = me.walking ? Math.floor(me.step / 9 + s.i) % 4 : 1; shadow(x, y, film ? 15 : 11);
      if (me.safe && Math.floor(t * 9) % 2) g.globalAlpha = .6;   // a moment's grace after a fight or a scroll
      g.save(); g.translate(x, y); if (s.dir === 'left') g.scale(-1, 1); if (film) { const q = film.idle[row] + (me.walking ? me.step / film.stride * film.n : 0); g.drawImage(i, Math.floor(q) % film.n * film.w, row * film.h, film.w, film.h, -film.w / 2, -film.foot + 2, film.w, film.h); }   // sets off from the standing pose
        else g.drawImage(i, fr * HERO_W, row * HERO_H, HERO_W, HERO_H, -HERO_W / 2, -HERO_H + 5, HERO_W, HERO_H); g.restore(); g.globalAlpha = 1;
    } else {
      const f = s.f, show = f.picked.slice().sort((a, b) => b.lvl - a.lvl).slice(0, 3);   // up to three of the group, the toughest in front
      if (f.calm) g.globalAlpha = .65;
      for (let k = show.length - 1; k >= 0; k--) {
        const ox = [0, 17, -17][k], oy = [0, -8, -10][k], hop = f.on ? Math.abs(Math.sin(t * (f.hunt ? 11 : 6) + k * 1.7)) * 3 : Math.sin(t * 2 + k) > .6 ? 1 : 0; shadow(x + ox, y + oy, 13);
        g.save(); g.translate(x + ox, Math.round(y + oy - hop)); if (f.left) g.scale(-1, 1); const i = I['m:' + show[k].name]; if (i && i.width) g.drawImage(i, -24, -45, 48, 48); g.restore();
      }
      g.globalAlpha = 1;
      if (f.bang) { g.font = '700 22px Cinzel, Georgia, serif'; g.textAlign = 'center'; g.lineWidth = 4; g.strokeStyle = '#0a0605'; g.strokeText('!', x, y - 48); g.fillStyle = '#b3261a'; g.fillText('!', x, y - 48); }
    }
  }
  // cold mist drifting low over the ground
  for (let k = 0; k < 5; k++) { const mx = cx + ((k * 173 + t * (5 + k) - cx * .3) % (w + 320) + w + 320) % (w + 320) - 160, my = cy + ((k * 97 - cy * .3) % (h + 120) + h + 120) % (h + 120) - 60, m = g.createRadialGradient(mx, my, 4, mx, my, 120); m.addColorStop(0, 'rgba(130,140,135,.075)'); m.addColorStop(1, 'rgba(130,140,135,0)'); g.save(); g.translate(0, my * .55); g.scale(1, .45); g.fillStyle = m; g.fillRect(mx - 120, my - 120, 240, 240); g.restore(); }
  owLight(me, cx, cy, lights);
}
/* The light: a sunless grey day, and at night only what the party's torch, the castle's fires and a campfire can reach. */
function owNight() { const h = (S.clock % 1440) / 60; return h >= 21 || h < 5 ? 1 : h >= 18 ? (h - 18) / 3 : h < 8 ? 1 - (h - 5) / 3 : 0; }
function owLight(me, cx, cy, lights) {
  const {g, dark, t} = me, d = dark.getContext('2d'), w = dark.width, h = dark.height, n = owNight(), O = S.ow, fl = 1 + Math.sin(t * 9) * .018 + Math.sin(t * 23) * .014;
  d.globalCompositeOperation = 'source-over'; d.clearRect(0, 0, w, h); d.fillStyle = `rgba(${4 + 2 * n},${5 + 2 * n},${9 + 5 * n},${.5 + .42 * n})`; d.fillRect(0, 0, w, h);
  d.globalCompositeOperation = 'destination-out';
  const hole = (x, y, r, a) => { const m = d.createRadialGradient(x, y, r * .12, x, y, r); m.addColorStop(0, `rgba(0,0,0,${a})`); m.addColorStop(.45, `rgba(0,0,0,${a * .72})`); m.addColorStop(1, 'rgba(0,0,0,0)'); d.fillStyle = m; d.fillRect(x - r, y - r, r * 2, r * 2); };
  hole(O.x - cx, O.y - cy - 18, (235 - 75 * n) * fl, 1); lights.forEach(([x, y, r]) => hole(x - cx, y - cy, r * 1.35 * fl, .9));
  g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(dark, 0, 0);
  g.globalCompositeOperation = 'lighter';   // the warmth of the flames
  const warm = (x, y, r, a) => { const m = g.createRadialGradient(x, y, 0, x, y, r); m.addColorStop(0, `rgba(190,96,28,${a})`); m.addColorStop(1, 'rgba(120,40,8,0)'); g.fillStyle = m; g.fillRect(x - r, y - r, r * 2, r * 2); };
  warm(O.x - cx, O.y - cy - 14, 120 * fl, .1 + .12 * n); lights.forEach(([x, y, r]) => warm(x - cx, y - cy, r * fl, .3));
  g.globalCompositeOperation = 'source-over';
}
/* ---- keys ---- */
const OW_KEY = {ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', KeyW: 'up', KeyS: 'down', KeyA: 'left', KeyD: 'right'};
addEventListener('keydown', e => {
  if (!OW || !OW.cv.isConnected || e.ctrlKey || e.metaKey || e.altKey || document.querySelector('.modal') || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
  if (OW_KEY[e.code]) { owKeys.add(OW_KEY[e.code]); e.preventDefault(); }
  else if ((e.code === 'Space' || e.code === 'Enter') && !(e.target.closest && e.target.closest('button'))) { owLook(); e.preventDefault(); }
});
addEventListener('keyup', e => { if (OW_KEY[e.code]) owKeys.delete(OW_KEY[e.code]); });
addEventListener('blur', () => { owKeys.clear(); if (OW) OW.point = null; });
