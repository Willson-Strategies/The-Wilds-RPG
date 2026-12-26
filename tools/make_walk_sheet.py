"""Turns three green-screen walking clips of one hero into the sheet the open world walks with.

Usage:  python3 tools/make_walk_sheet.py fighter front.mp4 side.mp4 behind.mp4 --side-faces left --height 60 --tone .93     (needs ffmpeg, opencv and numpy)

Each clip: the figure walks on the spot, whole body in shot, plain green behind, camera still. For each one this removes the
green (and the green shadow), finds the stretch that loops best over one full stride, evens out any drift, and shrinks it.
Writes art/overworld/walk-<class>.png (rows: front, right, behind) and prints the line for HERO_WALK in data/art.js.
"""
import argparse, os, subprocess, tempfile, glob
import cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('hero'); ap.add_argument('clips', nargs=3); ap.add_argument('--side-faces', default='left'); ap.add_argument('--height', type=int, default=60); ap.add_argument('--frames', type=int, default=16)
ap.add_argument('--tone', type=float, default=.93, help='lower for pale outfits, which glare in the dark')
ap.add_argument('--calm-front', default='', help='tames a front view whose arms swing too far: first,last,belt,x0,x1,hand,x2,x3 (see calm)')
A = ap.parse_args(); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(path):
    d = tempfile.mkdtemp(); subprocess.run(['ffmpeg', '-v', 'error', '-i', path, d + '/%04d.png'], check=True); return [cv2.imread(f) for f in sorted(glob.glob(d + '/*.png'))]
def cut(im):   # how much greener than anything else: the backdrop and its shadow are, cloth, skin and steel are not
    f = im.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]; green = (g - np.maximum(r, b)) / (g + 12) * np.clip((g - 62) / 34, 0, 1)   # dark leather can look greenish; the backdrop and its shadow are never that dark
    a = 1 - np.clip((green - .10) / .12, 0, 1); hard = (a > .5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(hard)
    body = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 120]);   # everything but specks: a boot can be cut off from the body by the cloak's hem
    a = a * cv2.dilate(body.astype(np.uint8), np.ones((3, 3), np.uint8)); f[..., 1] = np.minimum(g, np.maximum(r, b) * 1.02)   # no green left on the edges
    return f, a
def stride(al):   # the start and length of the best loop: the frame a full stride later must match, and so must its neighbours
    s = np.stack([cv2.resize(a[a.shape[0] // 2:], (62, 50), interpolation=cv2.INTER_AREA) for a in al]); n = len(s); D = ((s[:, None] - s[None]) ** 2).mean((2, 3))
    prof = {L: np.mean([D[i, i + L] for i in range(n - L)]) for L in range(16, 72)}; print('   likeness by length', {k: round(float(v), 4) for k, v in prof.items() if k % 4 == 0})
    lens = [L for L in range(20, 70) if prof[L] == min(prof[m] for m in range(max(16, L - 4), min(71, L + 4) + 1))]
    if not lens: return 0, n - 1   # no repeat inside the clip: it is one slow stride, and the clip itself is the loop
    low = min(prof[L] for L in lens); L0 = min(L for L in lens if prof[L] < low * 1.35)
    edge = np.array([max(a[:, 0].mean(), a[:, -1].mean()) for a in al])   # keep away from frames where the cloak leaves the shot
    best = min(((D[i, i + L] + .5 * D[min(n - 1, i + 1), min(n - 1, i + L + 1)] + .25 * edge[i:i + L].mean(), i, L) for L in range(L0 - 2, L0 + 3) for i in range(n - L)))
    return best[1], best[2]
def calm(fr, i0, L, spec):
    """The legs keep their own frames; head, arms and cloak rock gently between frames first and last, a stretch where the arms hang low.
    Legs are what lies below y=belt and between x0 and x1, widening to x2-x3 below y=hand, where the hands end."""
    first, last, belt, x0, x1, hand, x2, x3 = spec; new = {}
    def helm(a): ys = np.where(a.max(1) > .5)[0][0]; return ys, np.average(np.arange(a.shape[1]), weights=a[ys:ys + 40].sum(0))
    for j in range(i0, i0 + L):
        u = int(round((first + last) / 2 - (last - first) / 2 * np.cos(2 * np.pi * (j - i0) / L))); (f, a), (g, b) = fr[j], fr[u]; (y1, c1), (y2, c2) = helm(a), helm(b)
        M = np.float32([[1, 0, c1 - c2], [0, 1, y1 - y2]]); size = (a.shape[1], a.shape[0]); g, b = cv2.warpAffine(g, M, size, borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(b, M, size)
        legs = np.zeros_like(a); legs[belt:hand, x0:x1] = 1; legs[hand:, x2:x3] = 1; new[j] = (f * legs[..., None] + g * (1 - legs[..., None]), a * legs + b * (1 - legs))
    return [new.get(j, x) for j, x in enumerate(fr)]
rows = []
for name, path in zip(('front', 'side', 'behind'), A.clips):
    fr = [cut(i) for i in load(path)]; al = [a for _, a in fr]; i0, L = stride(al); print(name, 'stride: frames', i0, 'to', i0 + L)
    if name == 'front' and A.calm_front: fr = calm(fr, i0, L, [int(v) for v in A.calm_front.split(',')]); al = [a for _, a in fr]
    cx = np.array([np.average(np.arange(a.shape[1]), weights=a[: a.shape[0] // 2].sum(0)) for a in al]); drift = (cx[i0 + L] - cx[i0]) / L
    ys = [np.where(al[k].max(1) > .5)[0] for k in range(i0, i0 + L)]; top, foot = np.median([y[0] for y in ys]), np.percentile([y[-1] for y in ys], 80); rows.append((name, fr, i0, L, drift, np.mean(cx[i0:i0 + L]), top, foot))
FW, FH, FOOT = 84, A.height + 12, A.height + 6; sheet = np.zeros((FH * 3, FW * A.frames, 4), np.uint8); idle, spans = [], []
for r, (name, fr, i0, L, drift, mid, top, foot) in enumerate(rows):
    k = A.height / (foot - top); gap = []
    for n in range(A.frames):
        j = i0 + int(round(n * L / A.frames)); f, a = fr[j]; s = 1 / k
        pm = np.dstack([f * a[..., None], a * 255]); ox, oy = mid + drift * (j - i0) - FW / 2 * s, foot - FOOT * s     # shrink with the colour weighted by coverage, so edges stay clean
        M = np.float32([[4 * k, 0, -ox * 4 * k], [0, 4 * k, -oy * 4 * k]]); big = cv2.warpAffine(pm, M, (FW * 4, FH * 4), flags=cv2.INTER_AREA if 4 * k < 1 else cv2.INTER_LINEAR); q = cv2.resize(big, (FW, FH), interpolation=cv2.INTER_AREA)
        ca = q[..., 3:] / 255; rgb = q[..., :3] / np.maximum(ca, .05); rgb = rgb + (rgb - cv2.GaussianBlur(rgb, (0, 0), .9)) * .55; lum = rgb.mean(2, keepdims=True); rgb = np.clip((lum + (rgb - lum) * .84) * A.tone, 4, 245)
        on = ca[..., 0] > .45; edge = (cv2.dilate(on.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) > 0) & ~on; out = np.dstack([rgb, on * 255.]).astype(np.uint8); out[edge] = (7, 6, 6, 255)
        if name == 'side' and A.side_faces == 'left': out = out[:, ::-1]
        sheet[r * FH:(r + 1) * FH, n * FW:(n + 1) * FW] = out; low = on[FOOT - 9:FOOT + 2]; xs = np.where(low.any(0))[0]; gap.append(xs[-1] - xs[0] if len(xs) else 99)
    idle.append(int(np.argmin(gap))); spans.append(int(max(gap)))
from PIL import Image
im = Image.fromarray(sheet[..., [2, 1, 0, 3]]); al = im.getchannel('A'); im = im.convert('RGB').quantize(96, dither=Image.Dither.NONE).convert('RGB'); im.putalpha(al); p = os.path.join(ROOT, 'art', 'overworld', f'walk-{A.hero}.png'); im.save(p, compress_level=9)
print(f'{os.path.getsize(p) // 1024} KB; feet apart at most {spans};  "{A.hero}": {{src: "art/overworld/walk-{A.hero}.png", w: {FW}, h: {FH}, foot: {FOOT}, n: {A.frames}, idle: {idle}, stride: 60}}')
