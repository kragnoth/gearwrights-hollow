"""Pixel art by rule, for pictures that lie behind something else.

Shape first, lightness second, hue third. Five steps per material, dark and cool to light and warm, and one accent. Light from the top left.
Flat clusters: no dithering, no anti-aliasing, no lone dots, no shading that only follows the outline. Everything stays dark and calm, so
what lies on top (skills, quests) is the brightest thing there.
"""
import colorsys, math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
R = {k: [rgb(c) for c in v.split()] for k, v in dict(
    night='#0c0d14 #12141d #181b27 #1f2331 #282d3d', stone='#121419 #1b1e25 #252932 #313640 #3f4550', slate='#0e1218 #151b24 #1d2530 #27313e #33404f',
    steel='#14181f #2a313c #414b59 #5b6776 #7d8a99', iron='#101318 #1f242c #2f363f #424a55 #58616d', brass='#1e1208 #452c12 #6b481c #916829 #ba9040',
    copper='#1f0d08 #47200f #6e351b #934f2b #b87045', wood='#160d08 #2c1a0f #422918 #5a3a22 #74502f', bark='#0f0b09 #1c1511 #2a201a #392c23 #4a3a2e',
    leather='#170c0a #2e1813 #47271d #613829 #7d4d38', cloth='#1a080b #3a0f15 #5a181f #7b242a #9c3836', blue='#0b1020 #141f3a #1d2f54 #29426f #3a5a8c',
    leaf='#08120c #0f2014 #17301d #224329 #315937', moss='#0c120c #182116 #253221 #34452d #47593b', earth='#120c09 #1f1611 #2d2119 #3d2e22 #4f3d2d',
    paper='#1a140d #2b2217 #3c3122 #4f422f #64553d', sand='#1e160d #36291a #4f3e28 #6a5537 #866e49', violet='#100a1a #1e1232 #2e1c4b #412a66 #583d84',
    flesh='#1c0a12 #371322 #541f33 #713047 #8f465e', blood='#140507 #2d0a0e #4a1015 #6a181c #8c2626', ember='#2a0d05 #5c1e08 #96380d #cf6a1c #f2a640',
    teal='#07141a #0d2530 #143846 #1e4f5e #2d6a78', ice='#0d1622 #1a2c40 #294560 #3d6080 #5980a0', ender='#06110f #0c231e #13382f #1c5143 #2a6f5b',
    snow='#1a2230 #2c384a #435266 #5f7084 #8091a3', tar='#08080a #101014 #18181e #22222a #2f2f39', gold='#231605 #543a0c #86611a #b98d2b #e0b94a').items()}

class Pic:
    def __init__(self, w, h, ramp='night', step=1, seed=1):
        self.w, self.h, self.rnd = w, h, random.Random(seed); self.a = np.zeros((h, w, 3), np.uint8); self.a[:] = R[ramp][step]
    # -- shapes give masks
    def _m(self, f): im = Image.new('1', (self.w, self.h)); f(ImageDraw.Draw(im)); return np.array(im)
    def poly(self, pts): return self._m(lambda d: d.polygon([(round(x), round(y)) for x, y in pts], fill=1))
    def rect(self, x, y, w, h): return self._m(lambda d: d.rectangle([round(x), round(y), round(x + w) - 1, round(y + h) - 1], fill=1))
    def disc(self, x, y, r, ry=None): ry = ry or r; return self._m(lambda d: d.ellipse([round(x - r), round(y - ry), round(x + r), round(y + ry)], fill=1))
    def ring(self, x, y, r, w, ry=None): ry = ry or r; return self.disc(x, y, r, ry) & ~self.disc(x, y, r - w, ry - w)
    def stroke(self, pts, w):
        w = max(1, round(w))
        def f(d):
            p = [(round(x), round(y)) for x, y in pts]; d.line(p, fill=1, width=w)
            if w > 2:
                for x, y in p: d.ellipse([x - w / 2 + .5, y - w / 2 + .5, x + w / 2 - .5, y + w / 2 - .5], fill=1)
        return self._m(f)
    # -- masks become things
    def flat(self, m, ramp, step): self.a[m] = R[ramp][step]
    def solid(self, m, ramp, step=2, bevel=2, outline=True, cut=None):
        """A lit body: a light edge towards the top left, a dark one away from it, the middle flat, a dark line round it."""
        if not m.any(): return m
        if outline: self.a[ndimage.binary_dilation(m, np.ones((3, 3))) & ~m] = R[ramp][0]
        self.a[m] = R[ramp][step]
        d = ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]; near = m & (d <= bevel)
        gy, gx = np.gradient(ndimage.gaussian_filter(np.pad(m, 4).astype(float), 1.6)); lit = (gx + gy)[4:-4, 4:-4] * .707
        self.a[near & (lit > .05)] = R[ramp][min(4, step + 1)]; self.a[near & (lit < -.05)] = R[ramp][max(0, step - 1)]
        return m
    def shade(self, m, k):
        """darker (k < 1) or lighter, hue kept"""
        self.a[m] = np.clip(self.a[m] * k, 0, 255).astype(np.uint8)
    def glow(self, x, y, r, ramp='ember', k=(.10, .09, .08)):
        """light in three flat rings"""
        for n, a in enumerate(k):
            m = self.disc(x, y, r * (1 - n * .3)); self.a[m] = np.clip(self.a[m] * (1 - a) + np.array(R[ramp][3]) * a, 0, 255).astype(np.uint8)
    def cells(self, m, ramp, n, steps=(1, 2), seed=3, gap=True, tall=1.0):
        """stones: every cell flat in one step, dark joints, light on the upper left edge"""
        r = random.Random(seed); pts = np.array([(r.uniform(0, self.w), r.uniform(0, self.h)) for _ in range(n)]); yy, xx = np.mgrid[0:self.h, 0:self.w]; best = np.full((self.h, self.w), 1e9); own = np.zeros((self.h, self.w), int)
        for k, (px, py) in enumerate(pts): d = np.hypot(xx - px, (yy - py) / tall); c = d < best; best[c] = d[c]; own[c] = k
        tone = np.array([r.choice(steps) for _ in range(n)]); col = np.array(R[ramp], np.uint8)[tone[own]]; self.a[m] = col[m]
        if gap:
            right, down = np.zeros_like(m), np.zeros_like(m); right[:, :-1] = own[:, 1:] != own[:, :-1]; down[:-1] = own[1:] != own[:-1]; e = right | down
            self.a[m & e] = R[ramp][0]; l = np.roll(np.roll(e, 1, 0), 1, 1) & ~e; self.a[m & l] = np.array(R[ramp], np.uint8)[np.minimum(4, tone[own] + 1)][m & l]
    def bricks(self, m, ramp, bw, bh, steps=(1, 1, 2), seed=4):
        r = random.Random(seed); t = np.zeros((self.h, self.w, 3), np.uint8); t[:] = R[ramp][0]
        for j in range(self.h // bh + 1):
            for i in range(-1, self.w // bw + 2):
                x, y, s = i * bw + (j % 2) * (bw // 2), j * bh, r.choice(steps); a, b = max(0, x), max(0, x + bw - 1)
                t[y:y + bh - 1, a:b] = R[ramp][s]; t[y:y + 1, a:b] = R[ramp][s + 1]
        self.a[m] = t[m]
    def boards(self, m, ramp, h, steps=(1, 2), seed=5, upright=False):
        r = random.Random(seed); n, l = (self.w, self.h) if upright else (self.h, self.w); t = np.zeros((n, l, 3), np.uint8)
        for y in range(0, n, h):
            s = r.choice(steps); t[y:y + h] = R[ramp][s]; t[y:y + 1] = R[ramp][min(4, s + 1)]; t[y + h - 1:y + h] = R[ramp][0]
            for _ in range(max(1, l // 40)):
                x = r.randrange(l); k = r.randint(6, 18); t[min(n - 1, y + r.randint(2, max(2, h - 3))), x:x + k] = R[ramp][max(0, s - 1)]
        self.a[m] = (t.transpose(1, 0, 2) if upright else t)[m]
    def rivet(self, x, y, ramp='steel'): x, y = round(x), round(y); self.flat(self.rect(x - 1, y - 1, 3, 3), ramp, 1); self.flat(self.rect(x - 1, y - 1, 2, 2), ramp, 4)
    def edge(self, k=(.82, .68, .55), w=.07):
        """the picture darkens towards its rim in flat steps"""
        yy, xx = np.mgrid[0:self.h, 0:self.w]; d = np.minimum(np.minimum(xx, self.w - 1 - xx) / self.h, np.minimum(yy, self.h - 1 - yy) / self.h * 1.4)
        for n, f in enumerate(k): self.a[(d < w * (len(k) - n) / len(k)) & (d >= w * (len(k) - n - 1) / len(k))] = (self.a[(d < w * (len(k) - n) / len(k)) & (d >= w * (len(k) - n - 1) / len(k))] * k[n]).astype(np.uint8)
    def save(self, path): path.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(self.a).quantize(128, dither=Image.Dither.NONE).save(path, optimize=True)
# ---- shapes as points
def arc(cx, cy, r, a0, a1, ry=None, n=32): ry = ry or r; return [(cx + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), cy - ry * math.cos(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
def gear(cx, cy, r0, r1, teeth, a0=0, lo=.29, hi=.19):
    w = 360 / teeth; return [(cx + r * math.sin(math.radians(a0 + (k + d) * w)), cy - r * math.cos(math.radians(a0 + (k + d) * w))) for k in range(teeth) for d, r in ((-lo, r0), (-hi, r1), (hi, r1), (lo, r0))]
def spin(pts, a, c=(0, 0)):
    a = math.radians(a); return [(c[0] + (x - c[0]) * math.cos(a) - (y - c[1]) * math.sin(a), c[1] + (x - c[0]) * math.sin(a) + (y - c[1]) * math.cos(a)) for x, y in pts]
