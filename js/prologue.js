/* ---------------- prologue (Build 119) ----------------
   Every new quest opens on the night the orcs came, before the party is raised. Four of the Duke's guard (Odran,
   Rhovik, Veyra and Borska) fight at the gate at level 5 (3 Goblins and an Orc, level 4). Then the player picks two of
   them to swap for Ithrel (Elf) and Brother Hale (Cleric), who are fighting a Giant Orc in the courtyard. Tutorial
   windows explain the screen, TO HIT, damage, the stats behind each bonus, and the Elf and Cleric. At the end the castle
   is swallowed by the earth, and Raise Your Party starts from the final four at level 1.
   S.prologue = {stage, fight, l1: each hero at level 1 by id, pre: the party as the current fight began (for a retry),
   tips: windows already seen}. Stages: 0 storm, 1 Duke, 2 gate, 3 courtyard (pick two), 4 the castle sinks. */
const PRO_PARTY = [['Fighter', 'Odran'], ['Thief', 'Rhovik'], ['Magic User', 'Veyra'], ['Dwarf', 'Borska']];
const PRO_HELP = [['Elf', 'Ithrel'], ['Cleric', 'Brother Hale']];
function newQuestPrologue(n) {   // a new quest: straight into the prologue, no party screen first
  QUEST = n; DRAFT_ST = {};
  const party = PRO_PARTY.map(([c, nm]) => makeHero(c, nm));
  S = {party, gold: startGold(party), inv: [], clock: 8 * 60, loc: 'castle', region: 'road', visited: ['road'], nextEnc: 0, log: [], battle: null, wildHours: 0, quest: QUEST, b79: true, b80: true, supplies: 2};   // Build 120: every new quest sets out with supplies for 2 camps
  beginPrologue(); save(); go(); window.scrollTo({top: 0});
}
const PRO_FOES = ['Goblin', 'Goblin', 'Goblin', 'Orc'];
/* Spellbooks filled for the night with spells that work against orcs (no Undead Ward). */
const PRO_SPELL = {'Magic User': ['Magic Missile'], Thief: ['Magic Missile'], Elf: ['Magic Missile', 'Cure Light Wounds'], Cleric: ['Cure Light Wounds', 'Cure Light Wounds', 'Protection against Evil', 'Cure Light Wounds', 'Cure Light Wounds']};
function veteran(h) {   // level 5 for the prologue
  while (h.level < 5) levelUp(h);
  h.xp = XP_CUM[5]; h.hp = h.max;
  const sp = PRO_SPELL[h.cls];
  if (sp) { h.book = h.book.map((_, j) => sp[j % sp.length]); sp.forEach(x => { if (!h.known.includes(x)) h.known.push(x); }); }
  h.used = h.book.map(() => false);
}
function beginPrologue() {
  const help = PRO_HELP.map(([c, nm]) => makeHero(c, nm)), l1 = {};
  [...S.party, ...help].forEach(h => { l1[h.id] = JSON.stringify(h); veteran(h); });
  S.prologue = {stage: 0, fight: 1, l1, help: JSON.stringify(help), tips: []};
}
function endPrologue() {   // on to Raise Your Party, starting from the heroes who finished the prologue, at level 1
  const P = S.prologue;
  S.party = S.party.map(h => JSON.parse(P.l1[h.id])); S.prologue = null; S.battle = null; S.raising = true; S.lastResult = ''; save(); go();
}
/* ---- the scenes ---- */
const PRO_SCENES = [
  {title: 'The Night of the Storm', art: 'storm', text: `<p class="lead">Rain hammers the castle so hard you can barely see the far side of the courtyard. Thunder rolls over the battlements, and every flash of lightning turns the world white for a heartbeat.</p>
    <p>In the stables the horses are whinnying and stamping, kicking at their stalls. They have smelt something on the wind.</p>`, btn: 'Go on'},
  {title: 'The Duke', art: 'duke', text: `<p class="lead">The Duke stands on the steps above the courtyard, his cloak streaming in the wind, shouting to a group of his elite guard over the storm.</p>
    <p>"Orcs! A war band, out of the dark, and almost at the castle! Too many to count. If they take the gate, we will surely be overrun!"</p>
    <p>His guard draw steel. So do you.</p>`, btn: 'Run for the gate'},
  {title: 'The Main Gate', art: 'gate', text: `<p class="lead">You run for the main gate, boots sliding on the wet stones, and find you are already too late. Ladders and ropes hang from the walls, and orcs and goblins are swarming up them.</p>
    <p>Some lose their grip and fall screaming to their deaths. But three goblins drop from the wall and rush towards you, and behind them comes a hulking orc.</p>
    <p>You raise your weapons.</p>`, btn: 'Raise your weapons'},
  {title: 'The Courtyard', art: 'yard', text: `<p class="lead">The gate holds, but behind you the courtyard has become a battlefield. Through the rain you see Ithrel, an elf of the Duke's guard, and Brother Hale, a cleric of the castle chapel, fighting back to back against a giant orc.</p>
    <p>It stands half again the height of any man and swings a club made from a whole tree. They cannot hold it alone.</p>
    <p>Choose two of your party to stay and hold the gate. Ithrel and Brother Hale will take their places.</p>`, btn: 'Charge the giant orc'},
  {title: 'The Earth Opens', art: 'sink', text: `<p class="lead">The giant orc crashes down, and for a moment the courtyard is silent but for the rain.</p>
    <p>Then the ground begins to shake. The cobbles split beneath your feet, and a roar rises from somewhere deep below the castle. The great keep lurches like a ship in a storm.</p>
    <p>You run for the broken gate as the walls, the towers and the keep sink into the earth, swallowed whole. The ground closes over the last of the battlements with a long, grinding sigh.</p>
    <p>When the dust settles, the castle is gone.</p>
    <p class="note">The prologue is over. Now raise the party who will set out on the quest. Every hero begins at level 1.</p>`, btn: 'Raise your party'},
];
let PRO_PICK = [], PRO_LOADED = false;
function screenPrologue() {
  const P = S.prologue, sc = PRO_SCENES[P.stage], yard = P.stage === 3;
  const picks = yard ? `<div class="pro-picks">${S.party.map((h, i) => `<button class="pro-pick${PRO_PICK.includes(i) ? ' on' : ''}" data-pick="${i}"><img src="${HEADS[h.cls]}" alt=""><span><b>${esc(h.name)}</b><i>${h.cls} · Level ${h.level}</i></span><em>Stays at the gate</em></button>`).join('')}</div>
    <p class="note pro-picknote">Choose two to stay behind.</p>` : '';
  $('#app').innerHTML = `<header class="bar"><h1>Base Line</h1><div class="meta"><span>Prologue</span><span>Night</span></div><button class="btn small" id="musicbtn" style="margin-left:auto" aria-pressed="${musicOn}">♪ Sound ${musicOn ? 'on' : 'off'}</button><button class="btn small" id="questsbtn">Quests</button></header>
  <div class="pro parch panel"><div class="pro-stage pro-${sc.art}">${proArt(sc.art)}<canvas class="pro-rain"></canvas><div class="pro-flash"></div></div>
    <div class="scroll" id="evScroll"><h2>${sc.title}</h2><div class="type">${sc.text}</div><button class="ev-skip" id="evSkip">Skip</button></div>
    <div class="ev-acts" style="margin-top:14px">${picks}<div class="row" style="gap:10px"><button class="btn red" id="proNext" ${yard && PRO_PICK.length !== 2 ? 'disabled' : ''}>${sc.btn}</button>${P.stage < 4 ? '<button class="btn" id="proSkip">Skip the prologue</button>' : ''}</div></div></div>`;
  proSky(P.stage);
  if (!PRO_LOADED) { PRO_LOADED = true; Object.values(PROLOGUE_ART).forEach(u => { new Image().src = u; }); }   // the later scenes are ready before they are needed
  startScroll();
  if (P.stage === 4) proQuake();
  document.querySelectorAll('[data-pick]').forEach(b => b.onclick = () => {
    const i = +b.dataset.pick; PRO_PICK = PRO_PICK.includes(i) ? PRO_PICK.filter(x => x !== i) : [...PRO_PICK.slice(-1), i];
    document.querySelectorAll('[data-pick]').forEach(x => x.classList.toggle('on', PRO_PICK.includes(+x.dataset.pick)));
    $('#proNext').disabled = PRO_PICK.length !== 2;
  });
  if ($('#proSkip')) $('#proSkip').onclick = () => {
    const b = $('#proSkip'); if (!b.dataset.armed) { b.dataset.armed = 1; b.textContent = 'Sure? Skip to the party'; return; }
    endPrologue();
  };
  $('#proNext').onclick = () => {
    if (P.stage === 4) return endPrologue();
    if (P.stage === 2 || P.stage === 3) {
      if (yard) {   // the two picked stay at the gate; Ithrel and Brother Hale take their places in the marching order
        const help = JSON.parse(P.help); PRO_PICK.sort((a, b) => a - b).forEach((i, k) => { S.party[i] = help[k]; });
        PRO_PICK = []; P.fight = 2;
      }
      const st = $('.pro-stage'); st.classList.add('pro-go'); proThunder(.9, 0); setTimeout(proBattle, 900); return;
    }
    P.stage++; save(); screenPrologue(); window.scrollTo({top: 0});
  };
}
const PRO_FIGHTS = {1: {foes: PRO_FOES, where: 'The Castle Gate', intro: ['Three goblins and a hulking orc!', 'They drop from the wall and rush straight at you through the rain.']},
  2: {foes: ['Giant Orc'], where: 'The Courtyard', intro: ['A giant orc!', 'It turns from the elf and the cleric, lifts its club of a whole tree, and roars.']}};
/* Each fight opens on the usual "Monsters approach" panel: the party leader, then the red slash when Fight is pressed. */
function proBattle() {
  const F = PRO_FIGHTS[S.prologue.fight]; S.prologue.pre = JSON.stringify(S.party);
  startBattle(false, {foes: F.foes, noFlee: true, boss: 'prologue', intro: F.intro});
}
function prologueWon() {
  tutClear(); S.battle = null;
  if (S.prologue.fight === 2) { S.prologue.stage = 4; save(); return go(); }
  S.prologue.stage = 3; proRestore(); save();
  modal(`<h2>The Gate Holds</h2><p>The orc crashes to the cobbles and does not rise. Along the walls, the rest of the war band breaks and flees into the storm.</p><div class="row"><button class="btn red" data-close>Onward</button></div>`, () => go());
}
function prologueLost() {
  tutClear(); S.battle = null; S.party = JSON.parse(S.prologue.pre); S.party.forEach(h => { h.dead = false; h.hp = h.max; h.status = {}; h.used = h.book.map(() => false); }); save();
  const yard = S.prologue.fight === 2;
  modal(yard ? `<h2>Not Yet</h2><p>The giant orc's club sends you sprawling across the cobbles. Brother Hale drags you into the chapel doorway and prays over you until your eyes open. The orc is still in the courtyard.</p><div class="row"><button class="btn red" data-close>Back into the fight</button></div>`
    : `<h2>Not Yet</h2><p>You go down beneath the goblins' blades, but the Duke's guard drag you back behind their shields and pour wine down your throats. The gate still stands, just. The orc is coming again.</p><div class="row"><button class="btn red" data-close>Raise your weapons</button></div>`, () => proBattle());
}
/* Between the two fights everyone is quietly back on their feet, with full HP and every spell. */
function proRestore() { S.party.forEach(h => { h.dead = false; h.hp = h.max; h.status = {}; h.used = h.book.map(() => false); delete h.fellInBattle; }); }
/* A courtyard fight saved with an older Giant Orc (65 HP, 2D6+4) starts again with today's numbers, everyone restored. */
const _goPro = go;
go = function () {
  const B = S && S.prologue && S.battle, f = B && B.boss === 'prologue' && S.prologue.fight === 2 && B.foes.find(x => x.name === 'Giant Orc'), m = DATA.monsters.find(x => x.name === 'Giant Orc');
  if (f && (f.max !== m.hp || f.dmg !== m.dmg)) { S.party = JSON.parse(S.prologue.pre); proRestore(); S.battle = null; save(); proBattle(); return; }
  return _goPro.apply(this, arguments);
};
/* The battle and its result screens go to the prologue's own endings while it lasts. */
const _victory = victory, _defeat = defeat;
victory = function () { return S && S.battle && S.battle.boss === 'prologue' ? prologueWon() : _victory.apply(this, arguments); };
defeat = function () { return S && S.battle && S.battle.boss === 'prologue' ? prologueLost() : _defeat.apply(this, arguments); };

/* ---- the art: Paul's paintings (Build 122), filmed by a slow camera. ----
   Each picture is square; the camera looks at part of it and drifts from one framing to another.
   from/to: [centre x, centre y, zoom] as fractions of the picture (zoom 1 = the whole width). bolt: the stretch of open sky lightning may strike in. */
const PRO_CAM = {
  storm: {from: [.46, .33, 1.22], to: [.54, .72, 1.02], secs: 26, bolt: [.05, .33], fire: .8},
  duke:  {from: [.42, .74, 1.3], to: [.5, .42, 1.03], secs: 22, bolt: [.04, .24], fire: .9},
  gate:  {from: [.5, .32, 1.18], to: [.5, .66, 1.12], secs: 16, fire: 1, embers: 34},
  yard:  {from: [.36, .72, 1.5], to: [.52, .53, 1.02], secs: 18, bolt: [.46, .62], fire: .8, embers: 12},
  sink:  {from: [.6, .36, 1.22], to: [.52, .5, 1.02], secs: 9, fire: 1, embers: 40},
};
function proArt(k) {
  const pic = (n, c = '') => `<img class="${c}" src="${PROLOGUE_ART[n]}" alt="" draggable="false">`;
  return `<div class="pro-cam">${k === 'sink' ? pic('sink-sky') + pic('sink-castle', 'pro-sinking') + pic('sink-front') : pic(k)}${pic(k + '-glow', 'pro-glow')}</div>`;
}
const proEase = t => t * t * (3 - 2 * t);
/* Runs the camera, the firelight and (in the last scene) the castle's fall. Returns where a point of the painting is on screen, for the bolts and dust. */
function proFilm(st, k) {
  const C = PRO_CAM[k], cam = st.querySelector('.pro-cam'), glow = st.querySelector('.pro-glow'), castle = st.querySelector('.pro-sinking'), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const t0 = performance.now(), F = {k, C, x: 0, y: 0, side: 1, fall: 0}; let go = 0, fl = .6;
  const frame = now => {
    if (!cam.isConnected) return;
    const w = st.clientWidth, h = st.clientHeight, s = (now - t0) / 1000, e = still ? 1 : proEase(Math.min(1, s / C.secs)), mix = i => C.from[i] + (C.to[i] - C.from[i]) * e;
    if (!go && st.classList.contains('pro-go')) go = now;
    let z = mix(2) + (still ? 0 : Math.sin(s * .5) * .006) + (go ? ((now - go) / 900) ** 2 * .7 : 0), sx = 0, sy = 0;   // charging in
    if (k === 'sink' && !still) {
      F.fall = Math.max(0, Math.min(1, (s - 2.6) / 10.5)) ** 1.6; const sh = s < 1 ? 0 : s < 13 ? 1 : Math.max(0, 1 - (s - 13) / 2);
      sx = Math.sin(now * .071) * 3.2 * sh; sy = Math.sin(now * .093) * 2.6 * sh; castle.style.transform = `translate(${Math.sin(now * .06) * 2 * (F.fall < 1 ? 1 : 0) - F.fall * 14}px,${F.fall * 660}px) rotate(${-F.fall * 2.2}deg)`;
    }
    F.side = Math.max(w, h) * z;
    F.x = Math.min(0, Math.max(w - F.side, w / 2 - mix(0) * F.side + sx)); F.y = Math.min(0, Math.max(h - F.side, h / 2 - mix(1) * F.side + sy));
    cam.style.transform = `translate(${F.x}px,${F.y}px) scale(${F.side / 1024})`;
    fl += (.35 + Math.random() * .65 - fl) * .14; glow.style.opacity = still ? .4 : (fl * C.fire).toFixed(3);
    if (!still || s < .5) requestAnimationFrame(frame);
  };
  frame(t0); return F;
}
/* Sparks from the fires, drifting smoke, and the dust the castle throws up as it goes down. */
function proAir(F) {
  const sparks = Array.from({length: F.C.embers || 0}, () => ({x: Math.random(), y: Math.random(), v: .05 + Math.random() * .09, p: Math.random() * 7, r: .6 + Math.random()})), puffs = [];
  return (ctx, W, H, now, dt) => {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    sparks.forEach(p => { p.y -= p.v * dt; p.x += Math.sin(now / 700 + p.p) * .03 * dt; if (p.y < 0) { p.y = 1.02; p.x = Math.random(); } const a = Math.min(1, p.y * 1.6) * (.5 + .5 * Math.sin(now / 130 + p.p)); ctx.fillStyle = `rgba(255,${120 + 60 * a | 0},50,${.75 * a})`; const r = p.r * W / 620; ctx.fillRect(p.x * W, p.y * H, r, r * 1.5); });
    ctx.restore();
    if (F.k !== 'sink' || !F.fall) return;
    if (F.fall < 1 && puffs.length < 90 && Math.random() < .55) puffs.push({x: .47 + Math.random() * .42, y: .66 + Math.random() * .05, s: .05 + Math.random() * .05, t: 0, dx: (Math.random() - .5) * .02, life: 6 + Math.random() * 6});
    for (let i = puffs.length - 1; i >= 0; i--) { const p = puffs[i]; p.t += dt; if (p.t > p.life) { puffs.splice(i, 1); continue; }
      const k = p.t / p.life, d = devicePixelRatio > 1 ? Math.min(2, devicePixelRatio) : 1, X = (F.x + (p.x + p.dx * p.t) * F.side) * d, Y = (F.y + (p.y - p.t * .022) * F.side) * d, r = (p.s + k * .13) * F.side * d, a = Math.sin(Math.min(1, k * 1.15) * Math.PI) * .2;
      const g = ctx.createRadialGradient(X, Y, 0, X, Y, r); g.addColorStop(0, `rgba(74,82,92,${a})`); g.addColorStop(.6, `rgba(52,58,68,${a * .55})`); g.addColorStop(1, 'rgba(40,46,56,0)'); ctx.fillStyle = g; ctx.fillRect(X - r, Y - r, r * 2, r * 2); }
  };
}
/* Rain on a canvas over the scene, and lightning: a jagged bolt, a white flash, the scene lit up, thunder after. */
let PRO_RAF = null, PRO_BOLT = null;
function proRain(cv, o) {
  const ctx = cv.getContext('2d'), drops = [];
  const size = () => { const r = cv.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); cv.width = r.width * d; cv.height = r.height * d; };
  size(); const N = o.n || 260;
  for (let i = 0; i < N; i++) drops.push({x: Math.random(), y: Math.random(), v: .9 + Math.random() * .7, l: .5 + Math.random() * .8});
  let last = performance.now(), sz = 0;
  const step = now => {
    if (!cv.isConnected) return;
    if (++sz % 60 === 0) size();
    const dt = Math.min(50, now - last) / 1000; last = now; const W = cv.width, H = cv.height;
    ctx.clearRect(0, 0, W, H); ctx.strokeStyle = o.col || 'rgba(170,190,215,.42)'; ctx.lineWidth = Math.max(1, W / 900); ctx.beginPath();
    drops.forEach(d => { d.y += d.v * dt * 1.6; d.x -= d.v * dt * .25; if (d.y > 1) { d.y -= 1.05; d.x = Math.random() * 1.2; } if (d.x < -.05) d.x += 1.1;
      const x = d.x * W, y = d.y * H, len = d.l * H * .045; ctx.moveTo(x, y); ctx.lineTo(x - len * .16, y + len); });
    ctx.stroke();
    if (o.air) o.air(ctx, W, H, now, dt);
    if (PRO_BOLT && PRO_BOLT.cv === cv) { const b = PRO_BOLT, a = Math.max(0, 1 - (now - b.t) / 260); if (!a) PRO_BOLT = null; else {
      ctx.strokeStyle = `rgba(235,240,255,${a})`; ctx.lineWidth = W / 300; ctx.shadowColor = '#a8c4ff'; ctx.shadowBlur = 18; b.pts.forEach((line, n) => { ctx.lineWidth = W / (n ? 900 : 380); ctx.beginPath(); line.forEach(([x, y], i) => i ? ctx.lineTo(x * W, y * H) : ctx.moveTo(x * W, y * H)); ctx.stroke(); }); ctx.shadowBlur = 0; } }
    requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
function proStrike(cv, flashEl, litEl, big, F) {
  if (cv && F && F.C.bolt) {   // a forked bolt in the open sky of the painting, if the camera can see it
    const [a, b] = F.C.bolt, w = cv.clientWidth, h = cv.clientHeight, sx = u => (F.x + u * F.side) / w, x0 = sx(a + Math.random() * (b - a)), end = (F.y + .3 * F.side) / h, lines = [];
    const run = (x, y, to, sp) => { const p = [[x, y]]; while (y < to) { y += .02 + Math.random() * .03; x += (Math.random() - .5) * sp; p.push([x, y]); if (lines.length < 5 && Math.random() < .16) { const n = lines.length + 1; lines[n] = null; lines[n] = run(x, y, y + .08 + Math.random() * .1, sp * 1.5); } } return p; };
    if (end > .15 && x0 > 0 && x0 < 1) { lines[0] = null; lines[0] = run(x0, 0, end, .035); PRO_BOLT = {cv, pts: lines.filter(Boolean), t: performance.now()}; }
  }
  if (flashEl) { flashEl.classList.remove('go'); void flashEl.offsetWidth; flashEl.classList.add('go'); }
  if (litEl) { litEl.classList.add('lit'); setTimeout(() => litEl.classList.remove('lit'), 140); setTimeout(() => litEl.classList.add('lit'), 220); setTimeout(() => litEl.classList.remove('lit'), 330); }
  proThunder(big ? 1 : .55 + Math.random() * .4, 250 + Math.random() * 1300);
}
let PRO_T = null;
function proSky(stage) {
  clearTimeout(PRO_T);
  const cv = $('.pro-rain'), st = $('.pro-stage'); if (!cv) return;
  const F = proFilm(st, PRO_SCENES[stage].art);
  proRain(cv, {n: stage === 4 ? 150 : 280, air: proAir(F)});
  if (stage === 4) return;   // the castle sinks: no lightning, only the rumble
  const loop = first => { PRO_T = setTimeout(() => { if (!cv.isConnected) return; proStrike(cv, $('.pro-flash'), st, first, F); if (stage === 0 && Math.random() < .55) setTimeout(proNeigh, 900 + Math.random() * 1500); loop(); }, first ? 700 : 3500 + Math.random() * 5500); };
  loop(true);
  if (stage === 0) setTimeout(proNeigh, 2600);
}
/* ---- storm sounds, made in the browser: rain, thunder and frightened horses ---- */
let STORM = null;
function stormOn(level) {
  if (!AC || AC.state !== 'running') return;
  if (!STORM) {
    const len = 4, b = AC.createBuffer(1, AC.sampleRate * len, AC.sampleRate), d = b.getChannelData(0); let br = 0;
    for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; br = (br + .02 * w) / 1.02; d[i] = w * .6 + br * 3; }
    const src = AC.createBufferSource(); src.buffer = b; src.loop = true;
    const hp = AC.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 500;
    const lp = AC.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 7000;
    const g = AC.createGain(); g.gain.value = 0; src.connect(hp); hp.connect(lp); lp.connect(g); g.connect(sfxBus); src.start();
    STORM = {src, g, level: 0};
  }
  if (STORM.level !== level) { STORM.level = level; ramp(STORM.g, level, 1.5); }
}
function stormOff() { if (!STORM) return; const s = STORM; STORM = null; ramp(s.g, 0, 1.5); setTimeout(() => { try { s.src.stop(); } catch (e) {} }, 1700); }
function proThunder(power, delay) {
  if (!AC || AC.state !== 'running') return;
  const t = AC.currentTime + delay / 1000, dur = 2.5 + power * 2.5;
  const b = AC.createBuffer(1, AC.sampleRate * dur, AC.sampleRate), d = b.getChannelData(0); let br = 0;
  for (let i = 0; i < d.length; i++) { br = (br + .03 * (Math.random() * 2 - 1)) / 1.03; d[i] = br * 6 * (1 + .6 * Math.sin(i / AC.sampleRate * (3 + Math.random()))); }
  const src = AC.createBufferSource(); src.buffer = b;
  const lp = AC.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.setValueAtTime(1400 * power, t); lp.frequency.exponentialRampToValueAtTime(110, t + dur * .6);
  const g = AC.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.9 * power, t + .05); g.gain.setValueAtTime(.9 * power, t + .25);
  g.gain.exponentialRampToValueAtTime(.35 * power, t + .9); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  src.connect(lp); lp.connect(g); g.connect(sfxBus); src.start(t); src.stop(t + dur);
}
function proQuake() {
  if (!AC || AC.state !== 'running') return;
  const t = AC.currentTime + .05, dur = 11, b = AC.createBuffer(1, AC.sampleRate * dur, AC.sampleRate), d = b.getChannelData(0); let br = 0;
  for (let i = 0; i < d.length; i++) { br = (br + .02 * (Math.random() * 2 - 1)) / 1.02; d[i] = br * 9; }
  const src = AC.createBufferSource(); src.buffer = b;
  const lp = AC.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 140;
  const g = AC.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(1.1, t + 2.5); g.gain.setValueAtTime(1.1, t + 8); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  src.connect(lp); lp.connect(g); g.connect(sfxBus); src.start(t); src.stop(t + dur);
  [1500, 3200, 4600, 6200, 8000].forEach((ms, i) => proThunder(.55 + (i % 2) * .3, ms));   // stone breaking and falling
}
function proNeigh() {   // a frightened whinny: a voice that leaps up and shudders down, through a horse-like throat
  if (!AC || AC.state !== 'running' || !S || !S.prologue || S.prologue.stage > 0) return;
  const t = AC.currentTime + .02, dur = 1.3 + Math.random() * .4, f0 = 380 + Math.random() * 120;
  const o = AC.createOscillator(); o.type = 'sawtooth';
  o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f0 * 2.6, t + .16); o.frequency.exponentialRampToValueAtTime(f0 * 1.9, t + .45); o.frequency.exponentialRampToValueAtTime(f0 * .8, t + dur);
  const vib = AC.createOscillator(), vg = AC.createGain(); vib.frequency.value = 11 + Math.random() * 4; vg.gain.value = f0 * .16; vib.connect(vg); vg.connect(o.frequency);
  const out = AC.createGain(); out.gain.setValueAtTime(.0001, t); out.gain.exponentialRampToValueAtTime(.2, t + .06); out.gain.setValueAtTime(.2, t + dur * .55); out.gain.exponentialRampToValueAtTime(.0001, t + dur);
  const trem = AC.createOscillator(), tg = AC.createGain(); trem.frequency.value = 22; tg.gain.value = .07; trem.connect(tg); tg.connect(out.gain);
  [[900, 4], [1800, 6], [2900, 8]].forEach(([f, q]) => { const bp = AC.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = f; bp.Q.value = q; o.connect(bp); bp.connect(out); });
  const pan = AC.createStereoPanner ? AC.createStereoPanner() : null; if (pan) { pan.pan.value = -.6 + Math.random() * .4; out.connect(pan); pan.connect(sfxBus); } else out.connect(sfxBus);
  [o, vib, trem].forEach(x => { x.start(t); x.stop(t + dur + .05); });
  for (let k = 0; k < 3 + R(3); k++) clack(t + dur + .15 + k * (.12 + Math.random() * .1), .5, 70 + Math.random() * 30, true);   // stamping hooves
}
/* The storm keeps going under the tutorial battle too, quieter, with the rain falling over the screen. */
setInterval(() => {
  const pro = S && S.prologue, inBattle = pro && S.battle && S.battle.boss === 'prologue';
  const rolling = !!document.querySelector('.fx-die');
  if (pro && S.prologue.stage < 4) stormOn(inBattle ? (rolling ? .02 : .06) : .3); else stormOff();   // the rain drops away under the dice
  let ov = document.getElementById('proRainOver');
  if (inBattle && !ov) { ov = document.createElement('canvas'); ov.id = 'proRainOver'; document.body.appendChild(ov); proRain(ov, {n: 160, col: 'rgba(150,170,200,.28)'}); }
  else if (!inBattle && ov) ov.remove();
  if (inBattle && !rolling && Math.random() < .03 && !document.querySelector('.pro-tut')) { const f = document.createElement('div'); f.className = 'pro-flash pro-flash-page go'; document.body.appendChild(f); setTimeout(() => f.remove(), 900); proThunder(.6, 400 + Math.random() * 900); }
}, 500);

/* ---- the tutorial: windows that point at what's on screen ---- */
let TUT_EL = null, TUT_ATK = null, TUT_CAST = null, TUT_HURT = null;
const tutOn = () => S && S.prologue && S.battle && S.battle.boss === 'prologue' && !S.prologue.noTips;
const tutSeen = id => S.prologue.tips.includes(id);
const _heroAttack = heroAttack;
heroAttack = function (h, f, ranged) {   // the dice of the party's first blows give the tutorial its real numbers
  const n0 = FXQ.length, r = _heroAttack.apply(this, arguments);
  if (tutOn()) { const wn = (ranged ? h.equip.ranged : h.equip.melee).name, dice = FXQ.slice(n0).filter(e => e.k === 'dice'); const d20 = dice.find(e => e.sides === 20 && !e.dmg), dmg = dice.find(e => e.dmg);
    if (d20 && !TUT_ATK && !tutSeen('damage')) TUT_ATK = {h: h.name, f: f.label || f.name, w: wn, nat: d20.val, mods: d20.mods || [], ac: foeAC(f), hit: !d20.miss, dmg: dmg && {face: dmg.val, expr: String(WPN[wn].dmg).replace(/^\+/, ''), mods: dmg.mods || []}}; }
  return r;
};
const _castSpell = castSpell;
castSpell = function (h, slot) {   // the first damage spell's dice explain the INT bonus
  const sp = h.book[slot], n0 = FXQ.length, r = _castSpell.apply(this, arguments);
  if (tutOn() && SPELLS[sp].kind === 'dmg' && !TUT_CAST && !tutSeen('magic')) { const d = FXQ.slice(n0).find(e => e.k === 'dice' && e.dmg); TUT_CAST = {h: h.name, sp, face: d ? d.val : 0, expr: SPELLS[sp].dice, mods: d ? d.mods || [] : []}; }
  return r;
};
const _monsterAttack = monsterAttack;
monsterAttack = function (f, h) {   // the first time a hero is hurt: DEX for AC, CON for HP
  const hp0 = h.hp, r = _monsterAttack.apply(this, arguments);
  if (tutOn() && h.hp < hp0 && !TUT_HURT && !tutSeen('hurt')) TUT_HURT = {h: h.name, f: nameOf(f), ac: heroAC(h)};
  return r;
};
/* A roll written out as it appears on the dice: the face, then each bonus with the picture of where it came from. */
const tutChip = m => `<span class="tut-mod">${m.ico || ''}<b>${m.txt}</b></span>`;
const tutSum = (start, mods) => `<span class="tut-roll"><span class="tut-face">${start}</span>${mods.map(tutChip).join('')}${mods.length ? `<span class="tut-eq">= ${mods[mods.length - 1].to}</span>` : ''}</span>`;
const tutIco = k => `<span class="tut-ico">${modIco.stat(k)}</span>`;
const hasStat = (mods, k) => mods.some(m => m.ico === modIco.stat(k));
function tutNext() {   // the window that should show now, if any
  const B = S.battle, cur = B.cur, h = cur && cur.side === 'p' && !B.over ? S.party[cur.i] : null, T = [];
  if (TUT_ATK) {
    const a = TUT_ATK;
    if (!tutSeen('tohit')) T.push(['tohit', '.foes', 'TO HIT', `<p>Every attack starts with a d20. Then the hero's bonuses fly in and are added to it, each one shown with the picture of where it comes from:</p>
      <ul class="tut-list"><li>${tutIco('DEX')} <b>This icon shows any DEX bonus</b>, from the hero's Dexterity. The higher you raise a hero's DEX, the better their chance to hit, and the higher their natural armour class, so they are harder to hit as well.</li>
      <li><span class="tut-ico">${modIco.item(a.w)}</span> <b>This icon</b> is the weapon's own to-hit bonus. Some weapons are more accurate than others.</li></ul>
      <p>If the total equals or beats the enemy's AC, the blow lands.</p>
      <p class="tut-eg">${esc(a.h)} rolled ${tutSum(a.nat, a.mods)} against the ${esc(a.f)}'s AC ${a.ac}: <b>${a.hit ? 'a hit' : 'a miss'}</b>.${hasStat(a.mods, 'DEX') ? '' : ` (${esc(a.h)}'s DEX is too low to add a bonus yet.)`}</p>
      <p>A natural 20 always hits and is a critical hit. A natural 1 always misses.</p>`]);
    else if (tutSeen('damage') || !a.hit || !a.dmg) TUT_ATK = null;   // a miss: the damage window waits for the first hit
    else T.push(['damage', '.foes', 'Damage', `<p>When an attack hits, the weapon's damage dice are rolled, then its bonuses fly in:</p>
      <ul class="tut-list"><li>${tutIco('STR')} <b>This icon shows any STR bonus</b>, from the hero's Strength. The more you raise a hero's STR, the harder every weapon blow lands.</li>
      <li><span class="tut-ico">${modIco.item(a.w)}</span> Weapons also have their own damage characteristics.</li></ul>
      <p class="tut-eg">${/'s /.test(a.w) ? '' : 'The '}${esc(a.w)}'s ${a.dmg.expr} rolled ${tutSum(a.dmg.face, a.dmg.mods)} damage.${hasStat(a.dmg.mods, 'STR') ? '' : ` (${esc(a.h)}'s STR is too low to add a bonus yet.)`}</p>
      <p>The enemy loses that many HP, and falls when it reaches 0. A critical hit deals half as much again.</p>`]);
  }
  if (TUT_HURT && !tutSeen('hurt')) T.push(['hurt', '.roster', `${esc(TUT_HURT.h)} is hit!`, `<p>The ${esc(TUT_HURT.f)} rolled ${esc(TUT_HURT.h)}'s AC (${TUT_HURT.ac}) or higher. Two stats keep your heroes standing:</p>
      <ul class="tut-list"><li>${tutIco('DEX')} <b>Dexterity (DEX)</b> raises a hero's armour class, so fewer blows land, and also their chance to hit.</li>
      <li>${tutIco('CON')} <b>Constitution (CON)</b> raises the HP a hero gains every time they level up.</li></ul>
      <p>Armour and shields add to AC too.</p>`]);
  if (TUT_CAST && !tutSeen('magic')) { const c = TUT_CAST; T.push(['magic', '.foes', 'Magic never misses', `<p>A damage spell skips the to-hit roll. Its damage dice are rolled straight away, then the bonuses fly in:</p>
      <ul class="tut-list"><li>${tutIco('INT')} <b>This icon shows any INT bonus</b>, from the caster's Intelligence. The higher you raise a caster's INT, the harder every damage spell hits, and the more often Sleep and Entangle take hold.</li>
      <li><span class="tut-ico">${modIco.item(c.sp)}</span> The spell's own bonus.</li></ul>
      ${c.face ? `<p class="tut-eg">${esc(c.h)}'s ${esc(c.sp)} (${c.expr}) rolled ${tutSum(c.face, c.mods)} damage.</p>` : ''}
      <p>Each spell in a spellbook can be cast once, then it is spent until the party rests.</p>`]); }
  if (h && !B.mode && S.prologue.fight === 2) {   // the courtyard: the giant orc, then the Elf and the Cleric on their first turns
    if (!tutSeen('giant')) T.push(['giant', '.foes', 'The Giant Orc', `<p>One huge foe with a lot of HP. Its club sweeps through two heroes at once: the one it aims at and the hero standing beside them in the marching order.</p><p>Keep your heroes' HP up, and wear it down together.</p>`]);
    else if (h.cls === 'Elf' && !tutSeen('elf')) T.push(['elf', '.actions', `${esc(h.name)}, the Elf`, `<p>Elves are blade and spell in one. An Elf fights well with weapons up to Standard, such as swords, axes and bows, and can wear chain mail and carry a shield.</p>
      <p>An Elf also casts from both spellbooks: Magic User spells like Magic Missile, and Cleric spells like Cure Light Wounds. But an Elf never masters magic as a true Magic User or Cleric does:</p>
      <ul class="tut-list"><li>${tutIco('INT')} Only half the INT bonus is added to an Elf's spell damage.</li><li>${tutIco('WIS')} Only half the WIS bonus is added to an Elf's healing.</li></ul>
      <p>An Elf also has fewer spellbook slots, so fewer spells between rests.</p>`]);
    else if (h.cls === 'Cleric' && !tutSeen('cleric')) T.push(['cleric', '.actions', `${esc(h.name)}, the Cleric`, `<p>Clerics are the party's healers. <b>Cure Light Wounds</b> restores D6 HP to one ally, plus the Cleric's full WIS bonus:</p>
      <ul class="tut-list"><li>${tutIco('WIS')} <b>This icon shows the WIS bonus</b>, from the Cleric's Wisdom. The higher you raise a Cleric's WIS, the more every healing spell restores.</li></ul>
      <p><b>Protection against Evil</b> halves the damage one ally takes for 2 turns, and Undead Ward spells burn the undead. Clerics fight with Basic and Light weapons and wear up to chain mail, but no shield. Out of battle, a Cleric's care heals the party faster while they rest.</p>`]);
  }
  if (h && !B.mode) {
    if (!tutSeen('foes')) T.push(['foes', '.foes', 'Your enemies', `<p>Three goblins and an orc. Each card shows the enemy's level, its HP, and its AC: the number on the shield.</p><p>AC is armour class. The higher it is, the harder that enemy is to hit.</p>`]);
    else if (!tutSeen('party')) T.push(['party', '.roster', 'Your party', `<p>Your heroes, a group of veterans of the Duke's guard. The glowing card is the hero whose turn it is.</p><p>Each card shows HP, AC, and the <b>To hit</b> and <b>Damage</b> of their weapons. Monsters typically target the front two party members more often when attacking.</p>`]);
    else if (!tutSeen('actions')) T.push(['actions', '.actions', 'Choose an action', `<p><b>Attack</b> swings the hero's melee weapon. <b>Shoot</b> uses their ranged weapon. <b>Cast</b> opens their spellbook. <b>Wait</b> skips the turn.</p><p>There is no fleeing from this fight. ${h.equip.melee ? 'Choose <b>Attack</b>.' : 'Choose <b>Cast</b>.'}</p>`]);
  }
  if (h && (B.mode === 'melee' || B.mode === 'ranged') && !tutSeen('target')) T.push(['target', '.foe.targetable', 'Choose a target', `<p>Hover over an enemy to see details about the enemy and how your hit may affect it.</p><p>Then click the enemy to attack it.</p>`]);
  if (h && B.mode === 'cast' && !tutSeen('cast')) T.push(['cast', '.spellpick', 'The spellbook', `<p>Pick a spell, then its target. Spent spells are greyed out until the party rests.</p>`]);
  if (cur && cur.side === 'm' && !B.over && !tutSeen('enemy') && tutSeen('tohit')) T.push(['enemy', '.roster', "The enemy's turn", `<p>Monsters attack the same way: a d20 plus their own to-hit bonus, against your hero's AC. Armour, a shield and good DEX all make their blows miss more often.</p>`]);
  return T[0] || null;
}
function tutClear() { if (TUT_EL) TUT_EL.remove(); TUT_EL = null; TUT_ATK = null; TUT_CAST = null; TUT_HURT = null; }
function tutCheck() {
  if (TUT_EL && (!tutOn() || S.battle.over)) tutClear();
  if (!tutOn() || TUT_EL || Date.now() < INPUT_LOCK || !$('.foes')) return;
  const t = tutNext(); if (!t) return;
  if (['tohit', 'damage', 'hurt', 'magic'].includes(t[0]) && document.querySelector('.fx-die')) return;   // a card about a roll waits for the dice to finish their whole show
  const [id, sel, title, html] = t, target = document.querySelector(sel);
  const el = document.createElement('div'); el.className = 'pro-tut'; TUT_EL = el;
  el.innerHTML = `<div class="tut-block"></div><div class="tut-ring"></div><div class="tut-card parch panel"><h3>${title}</h3>${html}<div class="row"><button class="btn red" id="tutOk">Got it</button><button class="btn small" id="tutOff">Skip the tutorial</button></div></div>`;
  document.body.appendChild(el);
  const place = () => {
    const ring = el.querySelector('.tut-ring'), card = el.querySelector('.tut-card');
    if (!target || !target.isConnected) { ring.style.display = 'none'; card.style.cssText = 'left:50%;top:50%;transform:translate(-50%,-50%);position:fixed'; return; }
    const r = target.getBoundingClientRect(), pad = 6;
    Object.assign(ring.style, {left: r.left - pad + 'px', top: r.top - pad + 'px', width: r.width + pad * 2 + 'px', height: r.height + pad * 2 + 'px'});
    const cw = Math.min(380, innerWidth - 24), ch = card.offsetHeight, below = r.bottom + 14 + ch < innerHeight, above = r.top - 14 - ch > 0;
    card.style.width = cw + 'px';
    card.style.left = Math.max(12, Math.min(innerWidth - cw - 12, r.left + r.width / 2 - cw / 2)) + 'px';
    card.style.top = (below ? r.bottom + 14 : above ? r.top - 14 - ch : Math.max(12, innerHeight - ch - 12)) + 'px';
  };
  if (target) target.scrollIntoView({block: 'center', behavior: 'instant'});
  place(); requestAnimationFrame(place); el.onscroll = place; addEventListener('resize', place); el._place = place;
  const close = () => { el.remove(); removeEventListener('resize', place); TUT_EL = null; S.prologue.tips.push(id); if (id === 'damage') TUT_ATK = null; if (id === 'magic') TUT_CAST = null; if (id === 'hurt') TUT_HURT = null; save(); setTimeout(tutCheck, 60); };
  el.querySelector('#tutOk').onclick = close;
  el.querySelector('#tutOff').onclick = () => { S.prologue.noTips = true; tutClear(); save(); };
}
addEventListener('scroll', () => TUT_EL && TUT_EL._place && TUT_EL._place(), {passive: true});
/* While a window is open, or one is waiting for the dice to finish, the monsters hold their turn. */
const tutHold = () => tutOn() && (TUT_EL || tutNext());
const _runMonster = runMonster;
runMonster = function (i) { if (tutHold()) { scheduleMonster(i, 400); tutCheck(); return; } return _runMonster.apply(this, arguments); };
const _render = render;
render = function () { const r = _render.apply(this, arguments); tutCheck(); return r; };
setInterval(tutCheck, 500);   // in case the dice finish between renders
