"""Prepares Paul's five prologue paintings for the game (square pictures, in the order storm, duke, gate, yard, sink).

Usage:  python3 tools/make_prologue_art.py storm.png duke.png gate.png yard.png sink.png     (needs opencv and numpy)

Writes to art/prologue/: each painting; a "-glow" picture holding only its firelight, which the game makes flicker; and for
the last scene the castle cut out on its own, the hillside in front of it, and the empty sky left when it has gone.
The cut-out points below fit that one painting: a new "sink" picture needs new ones.
"""
import os, sys
import cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art', 'prologue')
save = lambda n, im, q=88: cv2.imwrite(os.path.join(OUT, n + '.webp'), im, [cv2.IMWRITE_WEBP_QUALITY, q])

def glow(im, keep=None):   # only the warm, bright parts, softened
    f = im.astype(np.float32); warm = np.clip((f[..., 2] - f[..., 0] - 45) / 110, 0, 1) * np.clip((f[..., 2] - 70) / 120, 0, 1)
    if keep is not None: warm = warm * keep
    g = cv2.resize((f * warm[..., None]).clip(0, 255).astype(np.uint8), (512, 512), interpolation=cv2.INTER_AREA); return cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), 3), .7, cv2.GaussianBlur(g, (0, 0), 18), .9, 0)
def sink(im):
    h, w = im.shape[:2]; m = np.full((h, w), cv2.GC_BGD, np.uint8)
    maybe = [[455, 190], [530, 190], [545, 270], [590, 230], [650, 205], [645, 130], [680, 70], [705, 70], [745, 130], [755, 300], [800, 330], [850, 330], [900, 520], [900, 690], [840, 720], [600, 680], [520, 600], [455, 470], [440, 330]]
    sure = [[480, 215], [512, 215], [520, 320], [600, 260], [665, 235], [675, 130], [715, 130], [735, 300], [790, 350], [830, 420], [870, 560], [870, 660], [640, 650], [560, 520], [500, 380], [482, 320]]
    cv2.fillPoly(m, [np.array(maybe)], cv2.GC_PR_FGD); cv2.fillPoly(m, [np.array(sure)], cv2.GC_FGD); cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    k = cv2.morphologyEx(np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(k); k = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
    soft = cv2.GaussianBlur(k, (0, 0), 1.2)
    # the sky behind it: grown in from the edges, then given the grain of the real clouds
    front = np.zeros((h, w), np.uint8); cv2.fillPoly(front, [np.array([[0, 425], [200, 372], [440, 345], [478, 440], [482, 520], [530, 590], [560, 645], [600, 672], [682, 688], [752, 684], [764, 652], [834, 652], [838, 716], [880, 688], [905, 676], [1024, 640], [1024, 1024], [0, 1024]])], 255); front[k > 0] = 0
    hole = cv2.dilate(k, np.ones((25, 25), np.uint8)); hole[(front > 0)] = 255; small = cv2.resize(im, (128, 128), interpolation=cv2.INTER_AREA); hs = cv2.dilate(cv2.resize(hole, (128, 128), interpolation=cv2.INTER_NEAREST), np.ones((3, 3), np.uint8)); hs[118:, 118:] = 0
    fill = cv2.GaussianBlur(cv2.resize(cv2.inpaint(small, hs, 6, cv2.INPAINT_TELEA), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 14).astype(np.float32)
    cloud = im[0:235, 790:1024].astype(np.float32); grain = cloud - cv2.GaussianBlur(cloud, (0, 0), 26); tile = np.vstack([np.hstack([grain, grain[:, ::-1]] * 3)[:, :w], np.hstack([grain[::-1], grain[::-1, ::-1]] * 3)[:, :w]] * 3)[:h]
    fill = np.clip(fill + tile * .8, 0, 255); a = cv2.GaussianBlur(hole, (0, 0), 7).astype(np.float32)[..., None] / 255; bg = (im * (1 - a) + fill * a).astype(np.uint8)
    save('sink-sky', bg); save('sink-castle', np.dstack([im, soft])); save('sink-front', np.dstack([im, cv2.GaussianBlur(front, (0, 0), 1.6)])); return 1 - k.astype(np.float32) / 255
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, path in zip(('storm', 'duke', 'gate', 'yard', 'sink'), sys.argv[1:]):
        im = cv2.imread(path); keep = sink(im) if name == 'sink' else save(name, im) and None
        save(name + '-glow', glow(im, keep), 80)
    print({f: os.path.getsize(os.path.join(OUT, f)) // 1024 for f in sorted(os.listdir(OUT))})
