"""Draws the starter overworld art for the Old Road: the map itself, its ground picture, scenery and the walking heroes.

Usage:  python3 tools/make_overworld_art.py          (needs Pillow, numpy and scipy)

This is only how the first set of pictures was made. The game does not need it: it reads the PNG files in
art/overworld/ and the map in data/map-road.js. To change the look, simply replace a PNG with another of the same size
and layout. Running this script again overwrites everything in art/overworld/ and data/map-road.js.
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, distance_transform_edt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'art', 'overworld')
T, W, H = 24, 126, 76          # tile size in pixels, map size in tiles
rnd = random.Random(121); nr = np.random.RandomState(121)
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

# ---------------------------------------------------------------- the map
K = 1.58                      # the first sketch was 80 x 48 tiles; the map is that sketch spread out 1.58 times each way, 2.5 times the ground
at = lambda p: (round(p[0] * K, 1), round(p[1] * K, 1))
GATE = (8, 41)
ROADS = [[GATE] + [at(p) for p in [(17, 26.4), (24, 21), (31, 17)]],                                       # castle to the crossroads
         [at(p) for p in [(31, 17), (35, 10), (42, 7), (50, 9), (56, 14), (61, 19)]],                      # north way round
         [at(p) for p in [(31, 17), (33, 24), (38, 32), (46, 35), (53, 32), (57, 25), (61, 19)]],          # south way round: it meets the north way again
         [at(p) for p in [(61, 19), (67, 16), (72, 21)]] + [(125, 35)]]                                    # on to the camp, and the thorns
TRAILS = [[at(p) for p in t] for t in ([(38, 32), (32, 37), (27, 41)], [(17, 26.4), (22, 32), (25, 34)], [(67, 16), (66, 11), (68, 8)], [(46, 35), (47, 40), (51, 42)],
          [(57, 25), (63, 28), (66, 30)], [(24, 21), (21, 14), (17, 11)], [(17, 11), (26, 9), (35, 10)], [(25, 34), (32, 37)], [(66, 30), (60, 35), (53, 32)], [(33, 24), (39, 22), (41, 26)])] + [[(95, 16), (91, 20), (88, 24)], [(44, 42), (40, 41), (36, 43)]]
RIVER = [at(p) for p in [(47, 0), (45, 6), (46, 13), (43, 19), (44, 26), (42, 33), (44, 40), (42, 48)]]
# kind, tile x, tile y, what it opens. Lore numbers follow ROAD_LORE in js/events.js.
PLACES = [('milestone', 28, 38, 'lore', 0), ('gibbet', 41, 28, 'lore', 1), ('shrine', 59, 11, 'lore', 2), ('ruts', 52, 35, 'lore', 3),
          ('skulls', 47, 24, 'lore', 4), ('boots', 84, 17, 'lore', 5), ('splitstone', 86, 45, 'lore', 6),
          ('cart', 56, 43, 'twin', 7), ('cart', 79, 55, 'twin', 7), ('gallows', 62, 15, 'twin', 8), ('gallows', 100, 24, 'twin', 8),
          ('signpost', 93, 31, 'lore', 9), ('bandit', 105, 48, 'bandit', 0), ('thicket', 41, 54, 'stash', 0), ('oak', 41, 65, 'stash', 1),
          ('cairn', 109, 12, 'stash', 2), ('chest', 82, 67, 'chest', 0), ('camp', 115, 31, 'camp', 0), ('thorns', 124, 35, 'exit', 0)]
SPAWNS = [(36, 43), (27, 18), (44, 42), (54, 20), (76, 20), (57, 57), (77, 44), (86, 30), (101, 37), (83, 60), (95, 16), (108, 19), (48, 60), (62, 35), (39, 36), (65, 9), (96, 33), (72, 57), (118, 36), (52, 40)]
MEADOWS = [(31, 20, 5), (62, 35, 5), (77, 46, 5), (22, 47, 4), (52, 13, 4), (95, 55, 5), (70, 63, 4), (88, 24, 4), (113, 24, 4), (39, 50, 4)]   # open ground to wander in: x, y, how wide

def spline(pts, n=40):
    out = []; P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        a, b, c, d = map(np.array, P[i - 1:i + 3])
        for k in range(n):
            t = k / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [np.array(pts[-1], float)]
def stamp(grid, pts, r):
    for x, y in pts:
        for j in range(int(y - r - 1), int(y + r + 2)):
            for i in range(int(x - r - 1), int(x + r + 2)):
                if 0 <= i < W and 0 <= j < H and (i - x) ** 2 + (j - y) ** 2 <= r * r: grid[j, i] = True

road, trail, water, open_ = (np.zeros((H, W), bool) for _ in range(4))
for r in ROADS: stamp(road, spline(r, 80), .95); stamp(open_, spline(r, 80), 4)
for r in TRAILS: stamp(trail, spline(r, 80), .5); stamp(open_, spline(r, 80), 2.5)
stamp(water, spline(RIVER, 80), 1.5)
for k, x, y, *_ in PLACES: stamp(open_, [(x, y)], 5 if k == 'camp' else 3)
for p in SPAWNS: stamp(open_, [p], 3.4)
stamp(open_, [(15, 40)], 4)
for x, y, r in MEADOWS: stamp(open_, [(x, y)], r)
noise = gaussian_filter(nr.rand(H, W), 1.6); noise = (noise - noise.min()) / np.ptp(noise)
d_open = distance_transform_edt(~open_)
forest = (d_open > 0) & (d_open + noise * 2.2 > 1.7)
cliff = np.zeros((H, W), bool)
for cx, cy, rx, ry in [(31, 7, 13, 4), (94, 5, 12, 4), (115, 60, 8, 7), (17, 64, 11, 6), (61, 25, 5, 3.4), (84, 37, 3.4, 3.6), (12, 20, 7, 5), (66, 71, 4, 2.5), (100, 68, 5, 4)]:
    yy, xx = np.mgrid[:H, :W]; cliff |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
cliff &= ~open_ & ~water
for _ in range(2):   # no one-tile nubs: a cliff needs height for its face
    up, dn = np.roll(cliff, 1, 0), np.roll(cliff, -1, 0); cliff &= up | dn
bridge = water & (road | trail)
G = np.full((H, W), '.')
G[forest] = 'T'; G[cliff] = '#'; G[trail] = '-'; G[water] = '~'; G[road] = '='; G[bridge] = 'B'
for near in ((0, 32), (32, H)):     # square each bridge off, with solid road at both ends
    ys, xs = np.where(G[near[0]:near[1]] == 'B'); ys = ys + near[0]; box = G[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; box[:] = 'B'
    G[ys.min():ys.max() + 1, xs.min() - 1] = '='; G[ys.min():ys.max() + 1, xs.max() + 1] = '='
tall = (G == '.') & (noise > .56) & (nr.rand(H, W) < .8); G[tall] = ','
G[:, 0] = np.where(G[:, 0] == '~', '~', 'T'); G[:, -1] = np.where(np.isin(G[:, -1], ['=']), '=', 'T')
G[0] = np.where(G[0] == '~', '~', 'T'); G[-1] = np.where(G[-1] == '~', '~', 'T')
CASTLE = (1, 32, 13, 8)      # tiles the castle stands on; the gate is in the middle of its south wall
for y in range(CASTLE[1], CASTLE[1] + CASTLE[3] ):
    for x in range(CASTLE[0], CASTLE[0] + CASTLE[2]): G[y, x] = 'C'
for y in range(40, 43):
    for x in range(1, 15):
        if G[y, x] != 'C': G[y, x] = '=' if 4 < x or y < 42 else '.'
G[:, 0] = 'T'
def scatter():   # ruins, graves and stones on the open ground, well clear of the road, the places and each other
    out, taken = [], [(p[1], p[2], 4.5) for p in PLACES] + [(x, y, 2) for x, y in SPAWNS]; spots = [(x, y) for y in range(3, H - 3) for x in range(15, W - 6) if np.isin(G[y - 1:y + 2, x - 1:x + 2], ['.', ',']).all()]
    rnd.shuffle(spots); kinds = ['graves', 'boulder', 'ruin', 'stump', 'standing', 'boulder', 'bones', 'graves', 'stump']
    for x, y in spots:
        if len(out) < 46 and all(math.hypot(x - a, y - b) > r for a, b, r in taken): out.append((kinds[len(out) % len(kinds)], x, y)); taken.append((x, y, 5))
    return out
SCENERY = scatter()
def write_map():
    js = '''/* The Old Road, one letter per tile (24 x 24 pixels). The ground picture (art/overworld/road-ground.png) is painted over this same grid.
     .  grass      ,  long grass    =  the road    -  a trail
     T  trees      #  cliff         ~  water       B  bridge     C  the castle
   Trees, cliffs, water and the castle can't be walked through.
   places: [picture, tile x, tile y, what it opens, which one]. Lore numbers follow ROAD_LORE in js/events.js; "twin" places need both
   of the pair to be seen before the scroll opens. spawns: where monsters can appear. */
const MAP_ROAD = {
  start: [%d, %d],
  castle: %s,
  places: [
%s
  ],
  scenery: %s,   // only there to be looked at (and walked round)
  spawns: %s,
  rows: [
%s
  ],
};
''' % (GATE[0], GATE[1], json.dumps(CASTLE), ',\n'.join('    ' + json.dumps(list(p)) for p in PLACES), json.dumps(SCENERY), json.dumps(SPAWNS), ',\n'.join("    '" + ''.join(r) + "'" for r in G))
    open(os.path.join(ROOT, 'data', 'map-road.js'), 'w').write(js)

# ---------------------------------------------------------------- the ground picture
def big(mask, blur=7, wob=.16, seed=1):
    m = gaussian_filter(np.kron(mask.astype(np.float32), np.ones((T, T), np.float32)), blur)
    n = gaussian_filter(np.random.RandomState(seed).rand(H * T, W * T).astype(np.float32), 3); n = (n - n.mean()) / n.std()
    return m + n * wob * .35 > .5
RAMP = {k: np.array([hexc('#' + c) for c in v.split()], np.uint8) for k, v in dict(   # every surface is a short ramp from near-black up: sickly olive, wet earth, cold stone
  grass='0c0e0a 14170e 1c2013 262a18 32341e 404026 524e30 655e3c', wood='070806 0b0d09 11130c 181a10 212114 2b2919 37331f 443d27',
  mud='110d0a 1a140f 261d15 35291d 453627 574532 6b5740 82705a', water='040607 070b0c 0b1112 111a1b 192526 26363a 40504f 6b7a74',
  rock='0b0b0d 141416 1f1f22 2d2c2f 3e3c3e 54514f 706b64 928b80').items()}
def octaves(seed, base=48, n=5, fall=.62):   # rough cloudy noise, -1 to 1 or so
    hh, ww = H * T, W * T; out = np.zeros((hh, ww), np.float32); amp = 1.; q = np.random.RandomState(seed); s_ = base
    for _ in range(n):
        g = q.rand(int(hh / s_) + 3, int(ww / s_) + 3).astype(np.float32); im = Image.fromarray(g).resize((int(g.shape[1] * s_), int(g.shape[0] * s_)), Image.BICUBIC)
        out += amp * (np.asarray(im)[:hh, :ww] - .5) * 2; amp *= fall; s_ = max(1.5, s_ / 2.2)
    return out
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .5
def paint_ground():
    hh, ww = H * T, W * T; dith = np.tile(BAYER, (hh // 4, ww // 4)) * .55; px = np.zeros((hh, ww, 3), np.uint8)
    A, B2, rough = octaves(5), octaves(6, 90, 6), octaves(7, 14, 4, .8)
    hill = lambda f, k: np.clip((f - np.roll(np.roll(f, 2, 0), 2, 1)) * k, -1.6, 1.6)      # light falls from the top left
    def lay(mask, ramp, v): px[mask] = RAMP[ramp][np.clip(np.round(v + dith), 0, 7).astype(int)][mask]
    M = lambda ch, blur, wob, seed: big(np.isin(G, ch), blur, wob, seed)
    R, TR = M(['=', 'B'], 9, .5, 3), M(['-'], 7, .5, 8); WA, CL = M(['~', 'B'], 9, .3, 4), M(['#'], 8, .35, 9); TR &= ~R
    lay(np.ones((hh, ww), bool), 'grass', 2.7 + A * .9 + B2 * .5 + hill(rough, 1.5))
    near = gaussian_filter(np.kron(np.isin(G, ['T']).astype(np.float32), np.ones((T, T), np.float32)), 16)   # the light dies towards the trees
    lay(near > .08, 'grass', 2.7 + A * .9 + B2 * .5 + hill(rough, 1.5) - near * 2.6)
    lay(M(['T'], 12, .4, 2), 'wood', 1.8 + A * .8 + hill(rough, 1.4))
    bare = (B2 > .75) & ~R; lay(bare & (near < .5), 'mud', 2.2 + A * .7 + hill(rough, 1.6) - near * 2)
    for m, lift in ((TR, 2.5), (R, 3.2)):
        inn = distance_transform_edt(m); lay(m, 'mud', lift + A * .7 + hill(rough, 1.9) - np.clip(5 - inn, 0, 5) * .32)
    # ruts worn along the road, and black puddles in the low places
    rut = Image.new('L', (ww, hh)); d = ImageDraw.Draw(rut)
    for r in ROADS:
        s = spline(r, 95)
        for o in (-.4, .42): 
            pts = []
            for i in range(1, len(s) - 1): v = s[i + 1] - s[i - 1]; L = math.hypot(*v) or 1; pts.append(((s[i][0] + .5 - v[1] / L * o) * T + rnd.random() * 2, (s[i][1] + .5 + v[0] / L * o) * T + rnd.random() * 2))
            d.line(pts, fill=255, width=4)
    rt = gaussian_filter(np.asarray(rut) / 255., 1.1); gap = A > -.35; lay(R & (rt > .4) & gap, 'mud', 1.4 + A * .5 + hill(rough, 1.4)); lit = np.roll(rt, 3, 0) > .5; lay(R & lit & (rt < .3) & gap, 'mud', 4.6 + A * .6 + hill(rough, 1.2))
    pud = R & (A + rough * .25 < -.95) & (distance_transform_edt(R) > 7); lay(pud, 'water', 2 + A * .3); lay(pud & ~np.roll(pud, 1, 0), 'mud', np.full((hh, ww), .8)); lay(pud & ~np.roll(pud, -2, 0), 'water', np.full((hh, ww), 5.6))
    # the river: black water between steep mud banks
    out = distance_transform_edt(~WA); lay((out > 0) & (out < 11) & ~R, 'mud', 2.6 - (out < 4) * 1.6 + hill(rough, 1.8)); shore = distance_transform_edt(WA)
    flow = octaves(12, 26, 4); flow = np.repeat(flow[::3], 3, 0)[:hh]; lay(WA, 'water', 1.7 + flow * .9 + np.clip(4 - shore, 0, 4) * .5); lay(WA & (flow > 1.05), 'water', np.full((hh, ww), 5.))
    # cliffs: a dead heath on top, a broken rock face to the south
    FACE = 40; below = np.zeros_like(CL); below[:-FACE] = CL[FACE:]; face = CL & ~below; lay(CL & below, 'rock', 2.2 + A * .8 + hill(rough, 1.7)); lay(CL & below & (B2 > .1), 'grass', 2.1 + A * .8 + hill(rough, 1.5))
    depth = np.zeros((hh, ww), np.float32); run = np.zeros(ww)
    for y in range(hh): run = np.where(face[y], run + 1, 0); depth[y] = run
    cr = octaves(14, 15, 4, .8); cr = np.repeat(cr[::7], 7, 0)[:hh]; cr = cr * .7 + np.repeat(octaves(15, 10, 3)[:, ::1][::23], 23, 0)[:hh] * .6
    lay(face, 'rock', 3.2 + hill(cr, 1.9) + cr * .8 - depth / FACE * 2.4 + (depth < 3) * 2.2); sh = np.zeros((hh, ww), np.float32); sh[12:] = CL[:-12]; sh = gaussian_filter(sh, 4) * ~CL
    px[:] = (px * (1 - sh * .6)[..., None]).astype(np.uint8)
    im = Image.fromarray(px); d = ImageDraw.Draw(im); wd = [hexc(x) for x in ('#0f0b08', '#221811', '#35271b', '#4a3828', '#614c37')]
    for y in range(H):   # rotten plank bridges
        xs_ = [x for x in range(W) if G[y, x] == 'B']
        if not xs_: continue
        x0, x1, top_, bot = min(xs_) * T - 12, (max(xs_) + 1) * T + 12, y * T, y * T + T; x = x0
        while x < x1:
            w_ = rnd.choice([5, 6, 7]); c = rnd.choice([1, 2, 2, 3]); d.rectangle([x, top_, x + w_ - 1, bot], fill=wd[c]); d.line([x, top_, x, bot], fill=wd[0]); d.line([x + 1, top_, x + 1, bot], fill=wd[min(4, c + 1)])
            for _ in range(3): q = rnd.randrange(top_, bot); d.line([x + 3, q, x + 3, q + 5], fill=wd[c - 1])
            x += w_
        for edge, yy in ((G[y - 1, xs_[0]] != 'B', top_ - 4), (G[y + 1, xs_[0]] != 'B', bot - 2)):
            if edge: d.rectangle([x0 - 3, yy, x1 + 3, yy + 5], fill=wd[2], outline=wd[0]); d.line([x0 - 2, yy + 1, x1 + 2, yy + 1], fill=wd[4])
    g_ = [tuple(c) for c in RAMP['grass'].tolist()]; m_ = [tuple(c) for c in RAMP['mud'].tolist()]; k_ = [tuple(c) for c in RAMP['rock'].tolist()]
    for y in range(H):   # dead grass, stones, roots, the odd bone
        for x in range(W):
            X, Y, c = x * T, y * T, G[y, x]
            for _ in range(9 if c == ',' else 3 if c == '.' else 1 if c == '-' else 0):
                gx, gy = X + rnd.randrange(22), Y + 6 + rnd.randrange(18); L = rnd.choice([4, 6, 8] if c == ',' else [3, 4])
                for k in range(3): d.line([gx + k * 2, gy, gx + k * 2 + rnd.choice([-2, -1, 1, 2]), gy - L + rnd.randrange(3)], fill=rnd.choice([g_[0], g_[4], g_[6], m_[6]] if c == ',' else [g_[1], g_[4], g_[5]]))
            if c in '.,=-' and rnd.random() < .16:
                fx, fy, r = X + rnd.randrange(16), Y + 4 + rnd.randrange(14), rnd.choice([2, 3, 4, 6]); d.ellipse([fx, fy, fx + r + 2, fy + r], fill=k_[3], outline=k_[0]); d.line([fx + 1, fy + 1, fx + r, fy + 1], fill=k_[5])
            if c in '.,-' and rnd.random() < .018:
                fx, fy = X + 4 + rnd.randrange(12), Y + 6 + rnd.randrange(12); bone = hexc('#8f866c'); d.line([fx, fy, fx + 7, fy + 3], fill=bone); d.point([(fx, fy - 1), (fx - 1, fy + 1), (fx + 8, fy + 2), (fx + 7, fy + 4)], fill=bone)
    im = im.point(lambda v: min(255, int(v * 1.22 + 2)))
    im.quantize(96, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE).save(os.path.join(OUT, 'road-ground.png'), compress_level=9)

# ---------------------------------------------------------------- scenery
INK = (6, 5, 5, 255)
def new(w, h): im = Image.new('RGBA', (w, h)); return im, ImageDraw.Draw(im)
def outline(im, col=INK):
    a = np.array(im); m = a[..., 3] > 0; p = np.pad(m, 1)
    o = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m; a[o] = col; return Image.fromarray(a)
def grim(im, seed=1, dark=.6, sat=.5):   # drains the colour, roughens every surface and sinks it into shadow; flames keep their glow
    a = np.array(im).astype(np.float32); rgb = a[..., :3]; q = np.random.RandomState(seed); h_, w_ = rgb.shape[:2]
    glow = ((rgb[..., 0] > 195) & (rgb[..., 0] - rgb[..., 2] > 110) & (rgb[..., 1] < 235))[..., None]; lum = rgb.mean(2, keepdims=True)
    n = gaussian_filter(q.rand(h_, w_), .7); n = ((n - n.mean()) / n.std())[..., None]; big_ = gaussian_filter(q.rand(h_, w_), 4); big_ = ((big_ - big_.mean()) / (big_.std() + 1e-6))[..., None]
    streak = gaussian_filter(q.rand(h_, w_), (5, .6)); streak = ((streak - streak.mean()) / streak.std())[..., None]; fall = 1.12 - .45 * (np.arange(h_)[:, None, None] / h_)
    v = (lum + (rgb - lum) * sat) * dark * fall * (1 + .13 * n + .1 * big_ + .09 * streak) * np.array([1.03, .98, .92]); a[..., :3] = np.where(glow, rgb * .97, np.clip(v, 5, 255)); return Image.fromarray(a.astype(np.uint8))
def put(im, name, grimy=True):
    if grimy: im = grim(im, len(name) * 7)
    im.save(os.path.join(OUT, name + '.png'), optimize=True); return im
def blob(d, cx, cy, r, cols, seed):   # a ragged clump of dead leaves
    q = random.Random(seed)
    for _ in range(int(r * r * .9)):
        a, k = q.random() * 6.28, q.random() ** .5 * r; x, y = cx + math.cos(a) * k, cy + math.sin(a) * k; d.line([x, y, x + q.randint(-2, 2), y + q.randint(1, 3)], fill=cols[min(3, max(0, int(2 - (y - cy) / r * 1.6 + q.random() - .3)))])
BARK = [hexc(x) for x in ('#0b0908', '#17120f', '#261e18', '#3a2f26', '#54463a')]
def dead(seed, w=80, h=104, leaves=None):   # a gnarled, bare tree grown branch by branch
    im, d = new(w, h); q = random.Random(seed); tips = []
    def limb(x, y, a, L, th):
        steps = max(2, int(L / 4))
        for _ in range(steps):
            a += q.uniform(-.26, .26); nx, ny = x + math.cos(a) * 4, y - math.sin(a) * 4
            r = th / 2; d.line([x, y, nx, ny], fill=BARK[1], width=max(1, round(th))); d.line([x - r * .5, y, nx - r * .5, ny], fill=BARK[3 if th > 2 else 2], width=max(1, round(th * .4)))
            if th > 4: d.line([x - r + 1, y, nx - r + 1, ny], fill=BARK[4]); d.line([x + r - 1, y, nx + r - 1, ny], fill=BARK[0])
            x, y = nx, ny; th *= .95
        if th < .9 or L < 7: tips.append((x, y)); return
        for sgn in (-1, 1) if q.random() < .85 else (q.choice((-1, 1)),): limb(x, y, a + sgn * q.uniform(.3, .85), L * q.uniform(.6, .82), th * q.uniform(.55, .72))
    cx = w / 2
    for a in (-.35, -2.7, -1.2, -2.0): d.line([cx, h - 9, cx + math.cos(a) * 11, h - 9 - math.sin(a) * 6], fill=BARK[1], width=4)
    limb(cx, h - 8, 1.57 + q.uniform(-.15, .15), h * .3, w * .12)
    if leaves:
        for x, y in tips: blob(d, x, y, q.randint(3, 7), leaves, q.random())
    return outline(im)
def pine(seed, w=80, h=104):   # a black, half-dead pine
    im, d = new(w, h); q = random.Random(seed); cx = w // 2; d.rectangle([cx - 3, 20, cx + 2, h - 5], fill=BARK[1]); d.line([cx - 2, 24, cx - 2, h - 5], fill=BARK[3]); c = [hexc(x) for x in ('#060907', '#0c120d', '#151d14', '#232c1d', '#37402a')]
    for y in range(6, h - 16, 3):
        L = (y / h) ** .85 * w * .46 * q.uniform(.55, 1.05)
        for sg in (-1, 1):
            l = L * q.uniform(.6, 1.1)
            for k in range(int(l)): x = cx + sg * k; yy = y + k * .42 + math.sin(k * .5) * .8; d.line([x, yy, x + q.randint(-1, 1), yy + q.randint(2, 6)], fill=c[min(4, max(0, (3 if sg < 0 else 1) + q.randint(-1, 1) - (k < 4)))])
    return outline(im)
def trees():   # 6 trees in a row, each 80 x 104
    rust = [hexc(x) for x in ('#120b08', '#24140d', '#3a2114', '#55331c')]; moss_ = [hexc(x) for x in ('#0a0d08', '#141a0e', '#212816', '#333a20')]
    s, _ = new(80 * 6, 104)
    for i, t in enumerate([dead(3), dead(11, leaves=moss_), pine(4), dead(21), pine(9), dead(34, leaves=rust)]): s.paste(t, (i * 80, 0))
    put(s, 'trees', False)
stone = [hexc(x) for x in ('#5a5a58', '#7d7d78', '#a09f95', '#c8c6b8')]
def slab(d, box, seed=0):
    x0, y0, x1, y1 = box; d.rectangle(box, fill=stone[1]); d.rectangle([x0, y0, x0 + (x1 - x0) * .55, y1], fill=stone[2]); d.line([x0, y0, x1, y0], fill=stone[3]); d.line([x1, y0, x1, y1], fill=stone[0])
def moss(d, pts):
    for x, y in pts: d.rectangle([x, y, x + 2, y + 1], fill=hexc('#5f8a3e'))
def crow(d, x, y): d.ellipse([x, y, x + 9, y + 6], fill=hexc('#2a2836')); d.ellipse([x + 6, y - 4, x + 11, y + 1], fill=hexc('#2a2836')); d.line([x + 11, y - 1, x + 14, y], fill=hexc('#b89a50')); d.line([x, y + 3, x - 5, y + 6], fill=hexc('#2a2836'), width=2); d.point((x + 9, y - 2), fill=hexc('#e8d060')); d.line([x + 2, y + 1, x + 6, y + 2], fill=hexc('#4c4a62'))
def skull(d, x, y, s=3): d.ellipse([x, y, x + s * 2, y + s * 2 - 1], fill=hexc('#ddd4b8')); d.rectangle([x + 1, y + s + 1, x + s * 2 - 1, y + s * 2], fill=hexc('#c2b898')); d.point((x + s - 1, y + s), fill=INK); d.point((x + s + 2, y + s), fill=INK)
def scenery():
    im, d = new(24, 30); slab(d, (6, 6, 17, 27)); d.rectangle([7, 3, 16, 6], fill=stone[2]); 
    for y in (10, 13, 16): d.line([8, y, 14, y], fill=stone[0])
    moss(d, [(5, 25), (13, 26), (7, 22)]); put(outline(im), 'milestone')
    im, d = new(36, 26); d.polygon([(3, 22), (7, 5), (16, 8), (13, 24)], fill=stone[2]); d.line([7, 5, 16, 8], fill=stone[3]); d.polygon([(17, 24), (21, 12), (33, 17), (32, 24)], fill=stone[1]); d.line([21, 12, 33, 17], fill=stone[3]); d.line([8, 11, 12, 12], fill=stone[0]); d.line([8, 15, 11, 16], fill=stone[0]); moss(d, [(4, 21), (22, 21), (28, 22)]); put(outline(im), 'splitstone')
    im, d = new(48, 72); w, wl = hexc('#5a4028'), hexc('#85643e'); d.rectangle([9, 4, 14, 69], fill=w); d.line([9, 4, 9, 69], fill=wl, width=2); d.rectangle([9, 4, 40, 9], fill=w); d.line([9, 4, 40, 4], fill=wl); d.line([14, 22, 27, 9], fill=w, width=4); d.rectangle([5, 66, 19, 70], fill=hexc('#4a3420'))
    d.line([35, 9, 35, 18], fill=hexc('#8a8a88')); iron = hexc('#6e6a68'); d.arc([27, 17, 43, 31], 180, 360, fill=iron, width=2)
    for x in (27, 31, 35, 39, 43): d.line([x, 24, x - (x - 35) // 4, 52], fill=iron)
    for y in (24, 36, 48): d.line([27, y, 43, y], fill=iron, width=2)
    skull(d, 32, 27); d.line([35, 34, 35, 44], fill=hexc('#cfc4a4'), width=2); d.line([31, 37, 39, 37], fill=hexc('#cfc4a4')); d.rectangle([20, 5, 26, 8], fill=hexc('#6f9a78')); put(outline(im), 'gibbet')
    im, d = new(36, 46); slab(d, (5, 16, 30, 43)); d.polygon([(2, 17), (17, 3), (33, 17)], fill=stone[1]); d.polygon([(2, 17), (17, 3), (17, 17)], fill=stone[2]); d.line([2, 17, 17, 3], fill=stone[3]); d.rectangle([11, 21, 24, 40], fill=hexc('#2b2526')); d.pieslice([11, 15, 24, 28], 180, 360, fill=hexc('#2b2526'))
    d.rectangle([15, 25, 20, 38], fill=stone[2]); d.ellipse([15, 19, 20, 26], fill=stone[1])
    for x in (12, 22): d.rectangle([x, 35, x + 1, 40], fill=hexc('#efe6c8')); d.rectangle([x, 32, x + 1, 34], fill=hexc('#ffc24a'))
    moss(d, [(4, 41), (26, 40), (6, 18), (27, 15)]); put(outline(im), 'shrine')
    im, d = new(48, 44)
    for o in (0, 22): d.polygon([(8 + o, 1), (14 + o, 1), (20 + o, 42), (11 + o, 42)], fill=hexc('#5d452a')); d.line([9 + o, 2, 12 + o, 41], fill=hexc('#3d2c1a'), width=2); d.line([14 + o, 2, 20 + o, 41], fill=hexc('#c4a672'))
    d.ellipse([12, 20, 18, 30], fill=hexc('#4d7486')); d.ellipse([33, 9, 38, 17], fill=hexc('#4d7486')); put(im, 'ruts')
    im, d = new(36, 32)
    for x, y in ((6, 22), (13, 23), (20, 23), (26, 22), (9, 16), (16, 16), (23, 16), (13, 10), (19, 10), (16, 4)): skull(d, x, y)
    put(outline(im), 'skulls')
    im, d = new(24, 20)
    for x in (4, 13): d.rectangle([x + 1, 3, x + 5, 12], fill=hexc('#6d4527')); d.line([x + 1, 3, x + 1, 12], fill=hexc('#9a6a3e')); d.rectangle([x - 1, 12, x + 5, 16], fill=hexc('#5a371e')); d.line([x + 1, 6, x + 5, 8], fill=hexc('#d8c89a')); d.line([x + 1, 9, x + 5, 11], fill=hexc('#d8c89a'))
    put(outline(im), 'boots')
    im, d = new(56, 44); ch, cl = hexc('#2e2622'), hexc('#4c3c32'); d.polygon([(6, 14), (44, 7), (50, 24), (12, 33)], fill=ch)
    for k in range(5): d.line([8 + k, 17 + k * 4, 46 + k, 10 + k * 4], fill=cl)
    for x, y in ((10, 6), (20, 9), (31, 2), (42, 3)): d.rectangle([x, y, x + 3, y + 12], fill=ch); d.line([x, y, x, y + 11], fill=hexc('#6a5444'))
    d.ellipse([34, 20, 54, 41], fill=hexc('#3b2e26')); d.ellipse([38, 24, 50, 37], fill=(0, 0, 0, 0)); d.line([44, 21, 44, 40], fill=ch, width=2); d.line([35, 30, 53, 30], fill=ch, width=2); d.ellipse([42, 28, 46, 33], fill=hexc('#6a5444')); d.line([1, 38, 24, 28], fill=cl, width=3); d.ellipse([3, 33, 21, 42], outline=hexc('#3b2e26'), width=3)
    for x, y in ((14, 24), (27, 20), (33, 14)): d.point((x, y), fill=hexc('#e07a30')); d.point((x + 1, y), fill=hexc('#a8401c'))
    put(outline(im), 'cart')
    g = dead(5, 80, 104); d = ImageDraw.Draw(g); d.line([(40, 58), (56, 46), (72, 43)], fill=BARK[2], width=5); d.line([(40, 56), (56, 44), (72, 42)], fill=BARK[4]); d.line([66, 44, 66, 66], fill=hexc('#8a7450')); d.ellipse([62, 66, 70, 78], outline=hexc('#8a7450'), width=2); crow(d, 52, 38); put(outline(g), 'gallows', False)
    im, d = new(36, 44); d.rectangle([15, 4, 20, 41], fill=w); d.line([15, 4, 15, 41], fill=wl, width=2); d.polygon([(3, 11), (8, 7), (30, 7), (30, 15), (8, 15)], fill=wl); d.polygon([(33, 23), (28, 19), (6, 19), (6, 27), (28, 27)], fill=hexc('#74563a'))
    for y in (11, 23): d.line([11, y, 25, y], fill=hexc('#4a3420'))
    put(outline(im), 'signpost')
    b = Image.open(os.path.join(ROOT, 'art/monsters/bandit.png')).convert('RGBA').rotate(90, expand=True); im, d = new(56, 40); d.ellipse([8, 24, 48, 37], fill=(94, 26, 20, 255)); b = b.resize((48, 34), Image.NEAREST); im.alpha_composite(b, (4, 2))   # the game's own bandit, laid low
    for x, y in ((6, 30), (12, 35), (44, 33), (50, 28), (38, 36), (3, 24)): d.ellipse([x, y, x + 3, y + 2], fill=hexc('#ecc348'), outline=hexc('#7a5512'))
    put(im, 'bandit', False)
    def coffer(d, x, y, w_, h_, a='#7a4e28'):
        d.rectangle([x, y + 5, x + w_, y + h_], fill=hexc(a)); d.pieslice([x, y - 2, x + w_, y + 12], 180, 360, fill=hexc('#96653a')); d.line([x, y + 5, x + w_, y + 5], fill=hexc('#3c2614'))
        for k in (x + 2, x + w_ - 4): d.rectangle([k, y, k + 2, y + h_], fill=hexc('#7c7f7c'))
        d.rectangle([x + w_ // 2 - 1, y + 4, x + w_ // 2 + 2, y + 8], fill=hexc('#e0b440'))
    im, d = new(40, 34); coffer(d, 13, 14, 16, 14); G4 = [hexc(x) for x in ('#23461f', '#34632b', '#4b8238', '#77a94c')]; blob(d, 8, 23, 9, G4, 1); blob(d, 32, 23, 9, G4, 2); blob(d, 20, 30, 5, G4, 3)
    for x in (4, 10, 30, 36): d.line([x, 18, x + 2, 14], fill=hexc('#8a5a4a'))
    put(outline(im), 'thicket')
    im, d = new(72, 42); d.polygon([(4, 18), (58, 10), (62, 26), (8, 36)], fill=hexc('#5a4028')); d.polygon([(4, 18), (58, 10), (59, 15), (5, 24)], fill=hexc('#85643e')); d.ellipse([52, 8, 68, 30], fill=hexc('#a8845a')); d.ellipse([56, 13, 64, 25], outline=hexc('#6d4f30'))
    for L in ([(8, 30), (1, 38)], [(6, 20), (0, 10)], [(14, 33), (12, 41)], [(10, 18), (12, 4)]): d.line(L, fill=hexc('#4a3420'), width=3)
    coffer(d, 22, 24, 13, 13, '#6a4426'); moss(d, [(20, 15), (30, 14), (40, 17), (47, 12)]); put(outline(im), 'oak')
    im, d = new(36, 32)
    for x, y, r in ((3, 20, 5), (12, 21, 5), (22, 21, 5), (8, 13, 5), (18, 13, 5), (28, 25, 3), (13, 6, 4)): d.ellipse([x, y, x + r * 2, y + r * 2 - 2], fill=stone[1], outline=stone[0]); d.arc([x + 1, y + 1, x + r * 2 - 2, y + r], 180, 300, fill=stone[3])
    coffer(d, 21, 5, 11, 11); put(outline(im), 'cairn')
    im, d = new(34, 30); d.ellipse([1, 20, 32, 29], fill=hexc('#5d482c')); coffer(d, 6, 4, 21, 20); d.ellipse([4, 21, 30, 28], fill=hexc('#6b5434')); put(outline(im), 'chest')
    # things that open nothing: they make the wide country feel old
    im, d = new(60, 40)
    for x, y, h_, lean in ((6, 10, 20, 0), (24, 5, 22, 2), (43, 13, 18, -2)):
        d.ellipse([x - 3, y + h_ - 3, x + 15, y + h_ + 6], fill=hexc('#5d482c')); d.polygon([(x + lean, y + 4), (x + 5 + lean, y), (x + 10 + lean, y + 4), (x + 10, y + h_), (x, y + h_)], fill=stone[1]); d.line([(x + lean, y + 4), (x, y + h_)], fill=stone[3]); d.line([x + 5 + lean, y + 5, x + 5 + lean, y + 13], fill=stone[0]); d.line([x + 2 + lean, y + 8, x + 8 + lean, y + 8], fill=stone[0])
    moss(d, [(7, 28), (26, 25), (45, 29)]); put(outline(im), 'graves')
    im, d = new(48, 36); d.polygon([(3, 30), (6, 14), (17, 5), (31, 3), (42, 13), (45, 29), (30, 34), (12, 34)], fill=stone[1]); d.polygon([(6, 14), (17, 5), (31, 3), (24, 14), (11, 20)], fill=stone[2]); d.line([(6, 14), (17, 5), (31, 3)], fill=stone[3]); d.line([(24, 14), (27, 24), (22, 33)], fill=stone[0]); d.line([(31, 3), (35, 16), (44, 24)], fill=stone[0]); moss(d, [(9, 27), (13, 30), (34, 29), (19, 9)]); put(outline(im), 'boulder')
    im, d = new(88, 62)      # the corner of a house nobody has lived in for a long time
    for x in range(4, 82, 10):
        t = [8, 14, 22, 30, 38, 34, 26, 40][(x // 10) % 8]
        for r, y in enumerate(range(t, 56, 8)): x0 = x + (r % 2) * 4; d.rectangle([x0, y, min(84, x0 + 9), y + 7], fill=stone[1 + (r + x) % 2], outline=stone[0]); d.line([x0 + 1, y + 1, min(83, x0 + 8), y + 1], fill=stone[3])
    d.rectangle([48, 42, 60, 57], fill=hexc('#221c18')); d.rectangle([46, 38, 62, 42], fill=hexc('#6d4a2a')); moss(d, [(6, 54), (20, 52), (34, 54), (66, 54), (78, 53), (10, 12)]); put(outline(im), 'ruin')
    im, d = new(36, 30); d.polygon([(7, 10), (28, 9), (31, 25), (35, 28), (1, 28), (5, 24)], fill=hexc('#5a4028')); d.ellipse([6, 4, 29, 15], fill=hexc('#a8845a')); d.ellipse([11, 6, 24, 13], outline=hexc('#6d4f30')); d.line([17, 9, 22, 12], fill=hexc('#4a3420'))
    for x in (10, 16, 23): d.line([x, 15, x - 1, 26], fill=hexc('#85643e'))
    d.rectangle([24, 21, 28, 23], fill=hexc('#b9a27c')); put(outline(im), 'stump')
    im, d = new(64, 66)
    for x, y, w_, h_ in ((4, 26, 13, 34), (24, 8, 15, 48), (46, 20, 13, 40)): d.polygon([(x + 2, y + 3), (x + w_ - 4, y), (x + w_, y + h_), (x, y + h_)], fill=stone[1]); d.polygon([(x + 2, y + 3), (x + w_ // 2, y + 1), (x + w_ // 2, y + h_), (x, y + h_)], fill=stone[2]); d.line([(x + 2, y + 3), (x, y + h_)], fill=stone[3]); d.arc([x + 3, y + 10, x + w_ - 3, y + 17], 0, 300, fill=stone[0]); moss(d, [(x + 1, y + h_ - 4), (x + 6, y + h_ - 2)])
    put(outline(im), 'standing')
    im, d = new(52, 30); bn, bl = hexc('#a89c7c'), hexc('#d8ceb0'); d.arc([12, 14, 46, 34], 185, 350, fill=bn, width=2)
    for x in range(16, 44, 5): d.arc([x - 6, 6, x + 6, 28], 200, 330, fill=bl, width=2)
    d.polygon([(1, 18), (8, 12), (16, 14), (17, 21), (8, 24)], fill=bl); d.ellipse([8, 15, 11, 18], fill=INK); d.line([(10, 12), (6, 4)], fill=bn, width=2); d.line([(14, 13), (16, 4)], fill=bn, width=2); put(outline(im), 'bones')
    # the Beastmen's camp: a fire with a boar on the spit (3 frames; the last is cold ashes)
    s, _ = new(48 * 3, 44)
    for f in range(3):
        im, d = new(48, 44); d.ellipse([10, 30, 38, 42], fill=hexc('#3a322c'))
        for a in range(9): x, y = 24 + math.cos(a * .7) * 14, 36 + math.sin(a * .7) * 5.5; d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=stone[1], outline=stone[0])
        if f < 2:
            for c, k in (('#c8421c', 1), ('#f08a2a', .68), ('#ffd860', .36)): h_ = (19, 23)[f] * k; w2 = 9 * k; d.polygon([(24 - w2, 37), (24 - w2 * .7 - f, 37 - h_ * .6), (24 + (2, -3)[f] * k, 37 - h_), (24 + w2 * .8, 37 - h_ * .5), (24 + w2, 37)], fill=hexc(c))
        for x in (5, 43): d.line([x, 12, x, 38], fill=w, width=2); d.line([x - 2, 9, x, 13], fill=w); d.line([x + 3, 9, x, 13], fill=w)
        d.line([3, 13, 45, 13], fill=wl, width=2)
        if f < 2: d.ellipse([12, 7, 34, 19], fill=hexc('#8a4a26')); d.ellipse([14, 8, 28, 13], fill=hexc('#b56c38')); d.ellipse([31, 8, 39, 17], fill=hexc('#7a3e20')); d.line([38, 14, 41, 11], fill=hexc('#ece2c4')); d.line([15, 18, 13, 23], fill=hexc('#7a3e20'), width=2)
        s.paste(outline(im), (f * 48, 0))
    put(s, 'campfire')
    im, d = new(48, 76); q = random.Random(3)
    for _ in range(26):
        x, y = q.randint(2, 40), q.randint(4, 70); c = hexc(q.choice(['#4d3a2c', '#5e4434', '#3c4a28'])); a = q.random() * 360; d.arc([x - 8, y - 9, x + 16, y + 12], a, a + 190, fill=c, width=3)
        for k in range(3): tx, ty = x + q.randint(-6, 12), y + q.randint(-7, 9); d.line([tx, ty, tx + 2, ty - 3], fill=hexc('#a88a66'))
    for _ in range(20): x, y = q.randint(2, 42), q.randint(6, 70); d.ellipse([x, y, x + 3, y + 2], fill=hexc(q.choice(['#3f6a2c', '#55803a'])))
    put(outline(im), 'thorns')

def castle():   # a black gothic pile, 300 x 330
    w, h = 300, 330; im, d = new(w, h); S = [hexc(x) for x in ('#1c1b1e', '#2c2b2f', '#403e42', '#565356', '#716c69')]; q = random.Random(8)
    def wall(x0, y0, x1, y1):
        wd = x1 - x0
        for x in range(x0, x1 + 1): k = (x - x0) / wd; d.line([x, y0, x, y1], fill=S[3 if k < .22 else 2 if k < .6 else 1 if k < .88 else 0])      # rounded shading, lit from the left
        for r, y in enumerate(range(y0 + 5, y1, 6)):
            d.line([x0, y, x1, y], fill=S[0] if r % 3 == 0 else S[1])
            for x in range(x0 + (r % 2) * 5, x1 - 2, 10):
                d.line([x, y, x, min(y1, y + 5)], fill=S[1] if (x - x0) / wd < .6 else S[0])
                if q.random() < .16: d.rectangle([x + 1, y + 1, min(x1, x + 8), min(y1, y + 4)], fill=S[q.choice((0, 1, 3, 4))] if (x - x0) / wd < .5 else S[0])
    def teeth(x0, x1, y, k=10):
        d.rectangle([x0 - 3, y, x1 + 3, y + 5], fill=S[2]); d.line([x0 - 3, y, x1 + 3, y], fill=S[4]); d.line([x0 - 3, y + 6, x1 + 3, y + 6], fill=INK[:3], width=2)
        for x in range(x0 - 3, x1, k):
            if q.random() < .12: continue      # some have fallen
            e = q.randint(0, 2); d.rectangle([x, y - 7 + e, x + k - 5, y], fill=S[2]); d.line([x, y - 7 + e, x, y], fill=S[4]); d.line([x + k - 5, y - 7 + e, x + k - 5, y], fill=S[0])
    def slit(x, y, lit=False):
        d.rectangle([x, y, x + 3, y + 13], fill=(8, 7, 8)); d.line([x, y - 1, x + 3, y - 1], fill=S[4])
        if lit: d.rectangle([x + 1, y + 3, x + 2, y + 11], fill=hexc('#d8842c')); d.line([x + 1, y + 7, x + 1, y + 10], fill=hexc('#ffc860'))
    def spire(x0, x1, y, hh):
        m = (x0 + x1) / 2
        for k in range(hh): t = k / hh; l, r = m - (m - x0 + 4) * t ** 1.15, m + (x1 - m + 4) * t ** 1.15; yy = y - hh + k; d.line([l, yy, r, yy], fill=hexc('#17171d')); d.line([l, yy, l + (r - l) * .35, yy], fill=hexc('#2f3038') if k % 5 else hexc('#1e1f26')); d.point((l, yy), fill=hexc('#4c4d56'))
        d.line([m, y - hh - 9, m, y - hh], fill=S[3]); d.line([m - 2, y - hh - 6, m + 2, y - hh - 6], fill=S[3])
    wall(112, 92, 188, 240); teeth(112, 188, 92); wall(136, 56, 164, 96); spire(136, 164, 56, 44); slit(148, 68, True)
    for x in (126, 148, 170): slit(x, 116, x == 148); slit(x, 148, x == 170)
    wall(50, 98, 82, 244); spire(50, 82, 98, 62); slit(64, 118, True); slit(64, 158); wall(218, 116, 250, 244); spire(218, 250, 116, 54); slit(232, 136); slit(232, 172, True)
    wall(92, 130, 110, 240); spire(92, 110, 130, 34); wall(190, 122, 208, 240); spire(190, 208, 122, 38)
    wall(22, 184, 278, 309); teeth(22, 278, 184)
    for x0 in (6, 256): wall(x0, 156, x0 + 38, 312); teeth(x0, x0 + 38, 156); slit(x0 + 17, 182, x0 > 99); slit(x0 + 17, 222)
    for x0 in (104, 166): wall(x0, 164, x0 + 30, 318); teeth(x0, x0 + 30, 164); slit(x0 + 13, 186)
    wall(134, 198, 166, 318); d.polygon([(134, 318), (134, 262), (141, 248), (150, 242), (159, 248), (166, 262), (166, 318)], fill=(7, 6, 6))
    d.line([(133, 262), (140, 247), (150, 240), (160, 247), (167, 262)], fill=S[4], width=2)
    for x in range(137, 166, 5): d.line([x, 247, x, 276], fill=hexc('#3c3630')); d.polygon([(x - 1, 276), (x + 1, 276), (x, 280)], fill=hexc('#5a5148'))
    for y in (256, 266): d.line([135, y, 165, y], fill=hexc('#3c3630'))
    for x in (74, 212):   # torn banners
        d.polygon([(x, 204), (x + 16, 204), (x + 16, 252), (x + 12, 244), (x + 9, 260), (x + 5, 246), (x, 254)], fill=hexc('#3f0f0c')); d.line([x + 2, 205, x + 2, 248], fill=hexc('#5e1a14'), width=2); d.line([x + 8, 212, x + 8, 236], fill=hexc('#8a7038'), width=2); d.line([x + 4, 219, x + 12, 219], fill=hexc('#8a7038'), width=2)
    for x in (124, 174): d.rectangle([x, 262, x + 2, 274], fill=hexc('#241a12')); d.polygon([(x - 3, 262), (x - 2, 254), (x + 1, 246), (x + 4, 254), (x + 5, 262)], fill=hexc('#e0701c')); d.polygon([(x - 1, 262), (x + 1, 252), (x + 3, 262)], fill=hexc('#ffd070'))
    a = np.array(im); v = np.random.RandomState(4); n = gaussian_filter(v.rand(h, w), (7, 1.2)); n = (n - n.mean()) / n.std(); f = gaussian_filter(v.rand(h, w), .8); f = (f - f.mean()) / f.std()
    glow = (a[..., 0].astype(int) - a[..., 2] > 110) & (a[..., 0] > 190); k = np.where(glow, 1, 1 + n * .13 + f * .08 - np.clip((np.arange(h)[:, None] - 250) / 68, 0, 1) * .35)
    a[..., :3] = np.clip(a[..., :3] * k[..., None], 0, 255); put(outline(Image.fromarray(a)), 'castle', False)

# ---------------------------------------------------------------- the heroes, made from the game's own full-body paintings
# One sheet per class: 4 columns (step, stand, step, stand) by 3 rows (facing us, facing right, seen from behind), each frame 40 x 52.
# The game mirrors the "right" row for walking left.
FW, FH = 40, 52
HERO = {   # height in pixels, does the painting face left?, what covers the head and back when seen from behind
  'fighter': (47, 0, '#2a2220', '#6e3216'), 'dwarf': (38, 0, '#77736c', '#4a4742'), 'elf': (47, 0, '#7a1e1c', '#3a1416'),
  'cleric': (46, 0, '#8d7c4c', '#2c3f58'), 'magic-user': (45, 0, '#561417', '#4c1416'), 'thief': (46, 0, '#1d1818', '#40362c')}
def shrink(name, hgt):
    src = Image.open(os.path.join(ROOT, 'art/full-body', name + '.webp')).convert('RGBA'); src = src.crop(src.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox())
    a = np.array(src).astype(np.float32); al = a[..., 3:] / 255; pm = np.concatenate([a[..., :3] * al, al * 255], 2)      # shrink without the background bleeding in
    sw = max(1, round(src.width * hgt / src.height)); ch = [np.asarray(Image.fromarray(pm[..., i]).resize((sw, hgt), Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3] / 255, 0, 1); rgb = np.stack(ch[:3], 2) / np.maximum(al, .05)[..., None]; soft = gaussian_filter(rgb, (1, 1, 0)); rgb = np.clip(rgb + (rgb - soft) * .7, 0, 255)
    lum = rgb.mean(2, keepdims=True); rgb = (lum + (rgb - lum) * .72); rgb = np.clip((rgb / 255) ** 1.12 * 255 * (.7 if name == 'dwarf' else .86), 0, 235); out = np.dstack([rgb, (al > .46) * 255]).astype(np.uint8)
    flat = Image.fromarray(out[..., :3]).quantize(28, dither=Image.Dither.NONE).convert('RGB'); return np.dstack([np.array(flat), out[..., 3]])
def from_behind(a, head, back):   # same silhouette, but hair or hood and a cloak where the face and chest were
    a = a.copy(); hh, ww = a.shape[:2]; m = a[..., 3] > 0; lum = a[..., :3].mean(2) / 90; e = distance_transform_edt(m); cut = int(hh * .17); q = np.random.RandomState(3)
    cx = int(np.average(np.arange(ww), weights=m[: int(hh * .5)].sum(0)))
    for y in range(int(hh * .8)):
        for x in range(ww):
            if not m[y, x]: continue
            if y < cut: c, k = hexc(head), .75 + .35 * min(1, e[y, x] / 4) + (.25 if x < cx - 1 else -.1)
            elif abs(x - cx) < ww * (.13 + .2 * y / hh): c, k = hexc(back), .78 + .24 * (math.sin((x - cx) * 1.25 + y * .06) > .25) - (.25 if x > cx + 4 else 0) - .25 * (y / hh)
            else: continue
            a[y, x, :3] = [min(255, int(v * k * (.8 + .25 * min(1.4, lum[y, x])))) for v in c]
    return a
def stride(a, f):   # legs move by lifting one side of the lower body while the other plants; the shoulders sway against them
    hh, ww = a.shape[:2]; out = np.zeros((FH, FW, 4), np.uint8); st = (1, 0, -1, 0)[f]; ox, oy = (FW - ww) // 2, FH - 2 - hh; m = a[..., 3] > 0; cx = int(np.average(np.arange(ww), weights=m[int(hh * .6):].sum(0) + 1e-3)); hip = int(hh * .62)
    for y in range(hh - 1, -1, -1):
        for x in range(ww):
            if not m[y, x]: continue
            dx, dy = 0, (1 if st else 0)
            if y >= hip:
                k = (y - hip) / max(1, hh - hip); up = (x < cx) == (st > 0); dy = (-round(3 * k) if up else 0) if st else 0; dx = (round(1.4 * k) if x < cx else -round(1.4 * k)) * (1 if up else 0) if st else 0
            elif y < hh * .5: dx = 0
            X, Y = ox + x + dx, oy + y + dy
            if 0 <= X < FW and 0 <= Y < FH: out[Y, X] = a[y, x]
    if st:   # close any one-pixel seam left at the hips
        for X in range(FW):
            for Y in range(1, FH - 1):
                if not out[Y, X, 3] and out[Y - 1, X, 3] and out[Y + 1, X, 3]: out[Y, X] = out[Y - 1, X]
    return outline(Image.fromarray(out))
def heroes():
    for name, (hgt, _, head, back) in HERO.items():
        a = shrink(name, hgt)
        if a.shape[1] > FW - 2: c = (a.shape[1] - FW + 2) // 2; a = a[:, c:c + FW - 2]
        side = np.array(Image.fromarray(a).resize((max(8, round(a.shape[1] * .8)), hgt), Image.NEAREST)); s, _ = new(FW * 4, FH * 3)
        for r, v in enumerate((a, side, from_behind(a, head, back))):
            for f in range(4): s.paste(stride(v, f), (f * FW, r * FH))
        put(s, 'hero-' + name, False)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); [os.remove(os.path.join(OUT, f)) for f in os.listdir(OUT)]; write_map(); paint_ground(); trees(); scenery(); castle(); heroes()
    print('\n'.join(''.join(r) for r in G)); print({f: os.path.getsize(os.path.join(OUT, f)) for f in sorted(os.listdir(OUT))})
