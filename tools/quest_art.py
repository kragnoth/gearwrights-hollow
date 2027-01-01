"""The scenes behind the quest chapters: python tools/quest_art.py [write]

Twelve dots are one quest step. Every chapter has its scene (`SCENES`) and, in steps from its top left corner, where its quests stand in it
(quest_places.py). `write` puts the picture into the chapter file, under everything else, and moves the quests; nothing else of a quest changes.
"""
import math, re, sys
from pathlib import Path
from pixel import Pic, R, arc, gear, spin
HERE = Path(__file__).resolve().parent.parent
OUT, CH = HERE / 'pack/overrides/kubejs/assets/gearwrights/textures/gui/quests', HERE / 'pack/overrides/config/ftbquests/quests/chapters'
U = 12
class Scene(Pic):
    def __init__(self, box, ramp='night', step=1, seed=1):
        self.x0, self.y0, x1, y1 = box; super().__init__(round((x1 - self.x0) * U), round((y1 - self.y0) * U), ramp, step, seed)
    def X(self, u): return (u - self.x0) * U
    def all(self): return self.rect(0, 0, self.w, self.h)
    def sky(self, steps, ramp=None):
        """flat bands with an uneven edge, top to bottom"""
        for k, s in enumerate(steps):
            r, s = s if isinstance(s, tuple) else (ramp, s); y = self.h * k / (len(steps) + .4)
            self.flat(self.poly([(0, self.h), (0, y)] + [(x, y + 3 * math.sin(x / 31 + k * 2)) for x in range(0, self.w + 16, 16)] + [(self.w, self.h)]), r, s)
    def hills(self, y, ramp, step, amp=10, wave=44, seed=0, rough=0, f=None):
        f = f or (lambda x: 0); pts = [(x, self.h * y + f(x) + amp * math.sin(x / wave + seed) + amp * .5 * math.sin(x / wave * 2.3 + seed * 3) + (self.rnd.uniform(-rough, rough) if rough else 0)) for x in range(0, self.w + 8, 8)]
        m = self.poly([(0, self.h + 9)] + pts + [(self.w + 9, self.h + 9)]); self.flat(m, ramp, step); self.flat(self.stroke(pts, 2), ramp, min(4, step + 1)); return m
    def peak(self, x, y, s, ramp='slate', cap=None):
        self.flat(self.poly([(x - s, y + s), (x - s * .2, y - s * .35), (x, y - s * .6), (x + s * .35, y - s * .1), (x + s, y + s)]), ramp, 1); self.flat(self.poly([(x - s, y + s), (x - s * .2, y - s * .35), (x, y - s * .6), (x - s * .1, y), (x - s * .3, y + s)]), ramp, 2)
        if cap: self.flat(self.poly([(x - s * .32, y - s * .2), (x, y - s * .6), (x + s * .27, y - s * .22), (x + s * .1, y - s * .28), (x - s * .05, y - s * .12)]), cap, 2)
    def tree(self, x, y, s, ramp='leaf', step=1):
        self.flat(self.rect(x - 1, y - s * .2, 3, s * .2 + 2), 'bark', 2)
        for k in range(3): w = s * (.42 - k * .1); self.flat(self.poly([(x - w, y - s * (.15 + k * .25)), (x, y - s * (.55 + k * .22)), (x + w, y - s * (.15 + k * .25))]), ramp, step + (k > 0))
    def bare(self, x, y, s, ramp='tar', step=3):
        for a, b, w in (((0, 0), (0, -.55), .09), ((0, -.5), (-.3, -.9), .06), ((0, -.5), (.25, -1), .06), ((-.16, -.7), (-.42, -.68), .04), ((.13, -.75), (.4, -.8), .04)): self.flat(self.stroke([(x + a[0] * s, y + a[1] * s), (x + b[0] * s, y + b[1] * s)], max(2, w * s)), ramp, step)
    def moon(self, x, y, r, ramp='snow'): self.glow(x, y, r * 2.4, ramp, (.08, .08, .08)); self.flat(self.disc(x, y, r), ramp, 3); self.flat(self.disc(x + r * .35, y + r * .2, r * .25) | self.disc(x - r * .35, y - r * .3, r * .18), ramp, 2)
    def stars(self, n, below=.5):
        for _ in range(n): self.flat(self.rect(self.rnd.uniform(3, self.w - 5), self.rnd.uniform(3, self.h * below), 2, 2), 'snow', self.rnd.choice((1, 2, 3)))
    def flame(self, x, y, s=1, glow=24): self.glow(x, y - 3 * s, glow * s); self.flat(self.poly([(x - 5 * s, y), (x - 4 * s, y - 7 * s), (x, y - 13 * s), (x + 4 * s, y - 6 * s), (x + 5 * s, y)]), 'ember', 2); self.flat(self.poly([(x - 2 * s, y), (x, y - 7 * s), (x + 2 * s, y)]), 'ember', 4)
    def cog(self, x, y, r, ramp='brass', step=2, teeth=8, a=0, hole=.5): m = self.poly(gear(x, y, r * .76, r, teeth, a)) & ~self.disc(x, y, r * hole); m |= self.stroke([(x - r * .6, y), (x + r * .6, y)], r * .2) | self.stroke([(x, y - r * .6), (x, y + r * .6)], r * .2) | self.disc(x, y, r * .2); self.solid(m, ramp, step, 2)
    def crate(self, x, y, s, ramp='wood'): self.solid(self.rect(x, y, s, s), ramp, 2, 2); self.flat(self.stroke([(x + 3, y + s - 4), (x + s - 4, y + 3)], 3), ramp, 3); self.flat((self.rect(x + 2, y + 2, s - 4, 2) | self.rect(x + 2, y + s - 4, s - 4, 2)), ramp, 1)
    def smoke(self, x, y, n=5, lean=7, ramp='slate', r=5):
        for k in range(n): self.flat(self.disc(x + lean * k, y - 8 * k, r + k * 1.8, (r + k * 1.8) * .7), ramp, 2 if k % 2 else 3)
def awakening(c):
    c.sky([('night', 1), ('night', 2), ('violet', 1), ('violet', 2), ('flesh', 2), ('flesh', 3)]); c.stars(26, .35); c.flat(c.disc(c.w * .80, c.h * .58, 15), 'ember', 3); c.glow(c.w * .80, c.h * .58, 42)
    c.hills(.66, 'violet', 1, 9, 50, 1); c.hills(.77, 'leaf', 1, 7, 38, 2); g = c.h * .89; c.hills(.88, 'leaf', 2, 3, 60, 0)
    for x in (.03, .08, .14, .34, .39, .55, .96): c.tree(c.w * x, g + 2, 34 + 10 * (x * 50 % 2), 'leaf', 1)
    x = c.w * .12; c.flat(c.stroke([(x - 8, g + 4), (x + 8, g)], 3) | c.stroke([(x - 8, g), (x + 8, g + 4)], 3), 'wood', 3); c.flame(x, g, 1, 30)
    x = c.w * .86; c.solid(c.rect(x, g - 22, 34, 24), 'wood', 2, 2); c.solid(c.poly([(x - 5, g - 21), (x + 17, g - 38), (x + 39, g - 21)]), 'cloth', 2, 2); c.flat(c.rect(x + 20, g - 15, 7, 8), 'ember', 4); c.cog(x - 9, g - 8, 15, 'wood', 3, 8, 10, .6)
def hearth(c):
    c.boards(c.all(), 'wood', 9, (1, 1, 2)); g = c.h * .86; c.solid(c.rect(0, g, c.w, c.h), 'stone', 2, 2, outline=True)
    for x in range(0, c.w, 22): c.flat(c.rect(x, g + 3, 2, c.h), 'stone', 1)
    for k, x in enumerate((.06, .58)):
        x *= c.w; y = c.h * .13; c.solid(c.rect(x, y + 14, 66, 4), 'bark', 3, 1)
        for i, r in enumerate(('copper', 'moss', 'sand', 'cloth', 'blue')): w = 8 + (i + k) % 2 * 3; c.solid(c.rect(x + 4 + i * 12, y + 14 - w, 8, w), r, 2 + (r in ('moss', 'blue')), 2); c.flat(c.rect(x + 5 + i * 12, y + 12 - w, 6, 2), 'sand', 3)
    x, y = c.w * .40, c.h * .07; c.solid(c.rect(x, y, 36, 28), 'wood', 3, 2); c.flat(c.rect(x + 4, y + 4, 28, 20), 'blue', 3); c.flat(c.poly([(x + 4, y + 24), (x + 4, y + 18), (x + 16, y + 14), (x + 32, y + 19), (x + 32, y + 24)]), 'moss', 2); c.flat(c.rect(x + 17, y + 4, 2, 20) | c.rect(x + 4, y + 13, 28, 2), 'wood', 3)
    x = c.w * .79; c.solid(c.rect(x, g - 30, 38, 31), 'iron', 2, 2); c.flat(c.rect(x + 8, g - 20, 22, 14), 'ember', 1); c.flame(x + 15, g - 7, .7, 34); c.flame(x + 24, g - 7, .6, 10); c.solid(c.rect(x + 6, g - 41, 24, 11), 'copper', 2, 2); c.solid(c.rect(x + 28, 0, 8, g - 30), 'iron', 1, 2)
    for i, x in enumerate((.18, .24, .30, .66, .71)): x *= c.w; c.flat(c.rect(x, 0, 2, 7), 'iron', 2); c.flat(c.disc(x + 1, 11, 4, 6), ('cloth', 'moss', 'sand')[i % 3], 2)
    x = c.w * .05; c.solid(c.rect(x, g - 18, 84, 5), 'wood', 4, 2); c.solid(c.rect(x + 5, g - 13, 5, 14), 'wood', 2, 1); c.solid(c.rect(x + 74, g - 13, 5, 14), 'wood', 2, 1); c.solid(c.disc(x + 25, g - 23, 10, 5), 'sand', 3, 2); c.solid(c.rect(x + 46, g - 23, 20, 4), 'bark', 3, 1); c.flat(c.poly([(x + 52, g - 24), (x + 68, g - 32), (x + 70, g - 29), (x + 58, g - 23)]), 'steel', 4)
def crop(c, x, g, s, ramp, fruit=None, step=3):
    c.flat(c.rect(x, g - s, 2, s), 'moss', 2)
    for k in range(max(1, int(s // 7))): y = g - 4 - k * 6; c.flat(c.poly([(x, y), (x - 6, y - 5), (x - 7, y - 2)]) | c.poly([(x + 1, y), (x + 7, y - 5), (x + 8, y - 2)]), 'moss', 3)
    if fruit: c.solid(c.poly([(x - 3, g - s), (x + 1, g - s - 6), (x + 5, g - s), (x + 1, g - s + 4)]), fruit, step, 1)
def seed(c):
    c.sky([1, 2, 2, 3, 3], 'teal'); c.hills(.72, 'moss', 1, 8, 50, 1); g = c.h * .86
    for x in range(0, c.w + 1, 56): c.solid(c.rect(x - 2, 8, 5, g), 'iron', 3, 1)
    for y in (8, c.h * .30): c.solid(c.rect(0, y, c.w, 4), 'iron', 3, 1)
    for x in range(14, c.w, 56): c.flat(c.stroke([(x, c.h * .27), (x + 13, c.h * .14)], 2) | c.stroke([(x + 6, c.h * .27), (x + 12, c.h * .2)], 2), 'teal', 4)
    for x in range(28, c.w, 112): c.flat(c.rect(x, 10, 2, 14), 'iron', 2); c.solid(c.poly([(x - 8, 30), (x - 4, 23), (x + 6, 23), (x + 10, 30)]), 'brass', 2, 1); c.glow(x + 1, 32, 22, 'gold')
    c.solid(c.rect(0, g, c.w, c.h), 'earth', 2, 3)
    for x in range(8, c.w, 12): c.flat(c.rect(x, g + 6 + x % 3 * 4, 6, 2), 'earth', 1)
    kinds = [None, None, 'sand', 'sand', 'tar', 'tar', 'steel', 'steel', 'cloth', 'cloth', 'gold', 'gold', 'ice', 'ice']
    n = c.w // 15
    for k in range(n): f = k / n; r = kinds[min(len(kinds) - 1, int(f * len(kinds)))]; crop(c, 9 + k * 15, g, 7 + 17 * min(1, f * 1.5), 'moss', r, 4 if r in ('tar',) else 3)
def wilds(c):
    c.sky([('blue', 1), ('blue', 2), ('teal', 2), ('teal', 3), ('teal', 3)]); c.moon(c.w * .82, c.h * .13, 10)
    for x, y, s in ((.10, .50, 40), (.30, .44, 54), (.56, .52, 42), (.78, .47, 50), (.97, .54, 36)): c.peak(c.w * x, c.h * y, s, 'slate', 'snow')
    c.hills(.66, 'leaf', 1, 8, 30, 2); g = c.h * .84; c.hills(.83, 'leaf', 2, 4, 40, 1)
    for k in range(9): x = (k + .4) * c.w / 9; 0 if .30 < x / c.w < .74 else c.tree(x, g + 4, 36 + k % 3 * 8, 'leaf', 1)
    x = c.w * .40
    for dx, hh in ((0, 42), (18, 30), (54, 46), (72, 20)): c.solid(c.rect(x + dx, g - hh, 9, hh + 3), 'stone', 3, 2); c.solid(c.rect(x + dx - 2, g - hh - 3, 13, 4), 'stone', 3, 1) if hh > 25 else 0
    c.solid(c.poly([(x - 3, g - 45), (x + 32, g - 41), (x + 30, g - 35), (x - 3, g - 39)]), 'stone', 2, 1)
    c.hills(.93, 'leaf', 1, 3, 26, 4)
    for dx in (20, 62, 88, 30): c.solid(c.poly([(x + dx, g + 12), (x + dx + 4, g + 6), (x + dx + 13, g + 7), (x + dx + 15, g + 13)]), 'stone', 2, 2)
def marks(c):
    c.bricks(c.all(), 'stone', 26, 11, (0, 0, 1)); g = c.h * .86; c.cells(c.rect(0, g, c.w, c.h), 'stone', 90, (1, 2)); m = c.w / 2
    x = c.w * .05; c.solid(c.rect(x, g - 54, 54, 56), 'slate', 3, 3); c.flat(c.poly([(x + 9, g), (x + 9, g - 26), (x + 27, g - 40), (x + 45, g - 26), (x + 45, g)]), 'ember', 0); [c.flame(x + 17 + k * 10, g - 1, .9, 40 if k == 1 else 8) for k in range(3)]; c.solid(c.rect(x + 14, 0, 26, g - 54), 'slate', 2, 3)
    x = m - 30; c.solid(c.poly([(x - 14, g - 33), (x + 4, g - 35), (x + 58, g - 35), (x + 58, g - 24), (x + 42, g - 20), (x + 39, g - 10), (x + 48, g - 3), (x + 48, g + 2), (x + 8, g + 2), (x + 8, g - 3), (x + 17, g - 10), (x + 14, g - 20), (x, g - 25)]), 'steel', 2, 3); c.solid(c.stroke([(x + 64, g - 58), (x + 38, g - 42)], 4), 'wood', 3, 1); c.solid(c.poly(spin([(x + 26, g - 46), (x + 42, g - 46), (x + 42, g - 36), (x + 26, g - 36)], -31, (x + 38, g - 42))), 'iron', 3, 2)
    x = c.w * .80; c.solid(c.poly([(x - 4, g - 22), (x + 42, g - 22), (x + 36, g - 14), (x + 36, g + 2), (x + 2, g + 2), (x + 2, g - 14)]), 'tar', 4, 2); c.flat(c.rect(x + 2, g - 24, 34, 3), 'ender', 3); c.solid(c.rect(x + 8, g - 30, 6, 6), 'paper', 4, 1); c.solid(c.rect(x + 22, g - 29, 5, 5), 'gold', 3, 1)
    for k in range(3): c.flat(c.disc(x + 19 + (k - 1) * 9, g - 40 - k * 9, 2, 3), 'ember', 3)
    for k, t in enumerate((.30, .37, .63, .70)): X = c.w * t; c.flat(c.rect(X, 12, 30, 2), 'iron', 3) if k % 2 == 0 else 0; c.solid(c.rect(X + 2, 14, 3, 20 + k % 3 * 5), 'wood', 3, 1); c.solid(c.poly([(X - 3, 34 + k % 3 * 5), (X + 10, 34 + k % 3 * 5), (X + 8, 42 + k % 3 * 5), (X - 1, 42 + k % 3 * 5)]), 'steel', 2, 1)
def depths(c):
    c.sky([1, 2, 1, 2], 'blood'); m = c.w * .56; right = c.rect(m, 0, c.w, c.h); c.flat(right, 'night', 0); c.flat(c.poly([(m, 0), (m + 14, 0), (m + 5, c.h * .3), (m + 18, c.h * .55), (m + 4, c.h * .8), (m + 12, c.h), (m, c.h)]), 'blood', 1); g = c.h * .87
    roof = c.poly([(0, 0)] + [(x, 12 + 9 * math.sin(x / 13) + 6 * math.sin(x / 5)) for x in range(0, int(m), 6)] + [(m, 0)]); c.cells(roof, 'flesh', 90, (1, 1, 2))
    for x in (.14, .33): c.flat(c.rect(c.w * x, 0, 9, g), 'ember', 1); c.flat(c.rect(c.w * x + 2, 0, 4, g), 'ember', 2)
    for k in range(4): x = c.w * (.03 + k * .135); c.solid(c.rect(x, c.h * .58, 12, c.h), 'cloth', 1, 2)
    c.solid(c.rect(0, c.h * .56, m * .94, 8), 'cloth', 1, 2); [c.solid(c.rect(x, c.h * .56 - 6, 6, 6), 'cloth', 1, 1) for x in range(3, int(m * .9), 14)]
    c.flat(c.rect(0, g, m + 6, c.h), 'ember', 2); [c.flat(c.rect(x, g + 3 + x % 5 * 2, 14, 2), 'ember', 3) for x in range(4, int(m) - 12, 25)]; c.flat(c.rect(0, g, m + 6, 2), 'ember', 4)
    for _ in range(26): c.flat(c.rect(c.rnd.uniform(m + 16, c.w - 4), c.rnd.uniform(3, c.h * .7), 2, 2), 'violet', c.rnd.choice((2, 3, 4)))
    for x, y, s in ((m + 50, c.h * .86, 34), (c.w - 42, c.h * .80, 46), (m + 24, c.h * .30, 11)): c.solid(c.poly([(x - s, y), (x - s * .5, y - 5), (x + s * .6, y - 4), (x + s, y + 1), (x + s * .4, y + s * .4), (x - s * .1, y + s * .62), (x - s * .6, y + s * .34)]), 'sand', 3, 3)
    for x, hh in ((c.w - 66, 44), (c.w - 42, 60), (c.w - 20, 36)): y = c.h * .80 - 2; c.solid(c.rect(x, y - hh, 9, hh), 'tar', 4, 2); c.flat(c.rect(x + 2, y - hh - 6, 5, 5), 'flesh', 4)
    x, y = c.w - 74, c.h * .15; c.solid(c.poly([(x - 34, y + 6), (x - 14, y - 9), (x - 4, y + 1), (x + 4, y + 1), (x + 14, y - 9), (x + 34, y + 6), (x + 14, y + 2), (x + 3, y + 8), (x - 3, y + 8), (x - 14, y + 2)]), 'tar', 3, 1); c.flat(c.rect(x - 2, y + 8, 2, 2) | c.rect(x + 1, y + 8, 2, 2), 'violet', 4)
def gears(c):
    c.boards(c.all(), 'bark', 12, (1, 1, 2), upright=True); g = c.h * .86
    for x in range(0, c.w, 96): c.solid(c.rect(x, 0, 9, c.h), 'wood', 2, 2)
    c.solid(c.rect(0, 6, c.w, 7), 'wood', 2, 2); c.solid(c.rect(0, 22, c.w, 4), 'steel', 2, 1)
    for x, r, ramp, t in ((.10, 15, 'wood', 8), (.24, 19, 'wood', 10), (.43, 15, 'brass', 8), (.62, 20, 'brass', 10), (.80, 15, 'copper', 8), (.93, 19, 'brass', 10)): c.cog(c.w * x, 24, r, ramp, 2, t, x * 90)
    c.solid(c.rect(0, g, c.w, c.h), 'stone', 2, 2); x = c.w * .07; c.cog(x, g - 12, 27, 'wood', 3, 12, 6, .72); c.flat(c.rect(0, g + 7, x + 40, c.h), 'blue', 2); c.flat(c.rect(0, g + 7, x + 40, 2), 'blue', 4)
    a, b = c.w * .24, c.w * .58; c.solid(c.stroke([(a, g - 9), (b, g - 9)], 13) & ~c.rect(a, g - 12, b - a, 7), 'tar', 4, 1); [c.solid(c.disc(q, g - 9, 4), 'steel', 2, 1) for q in (a, (a + b) / 2, b)]
    for k, r in enumerate(('copper', 'copper', 'brass', 'brass')): X = a + 12 + k * (b - a) / 4; c.solid(c.poly([(X, g - 16), (X + 3, g - 21), (X + 13, g - 21), (X + 16, g - 16)]), r, 3, 1)
    x = c.w * .70; c.solid(c.rect(x, g - 34, 62, 35), 'copper', 2, 4); [c.rivet(x + 6 + k * 10, g - 29, 'brass') for k in range(6)]; c.flat(c.rect(x + 20, g - 14, 22, 10), 'ember', 1); c.flame(x + 31, g - 4, .7, 26); c.solid(c.rect(x + 46, g - 52, 8, 18), 'copper', 2, 2); c.smoke(x + 52, g - 58, 3, 8, 'slate', 4)
    x = c.w * .92; c.solid(c.stroke([(x, g), (x - 8, g - 22), (x + 8, g - 38)], 5), 'brass', 2, 1); c.solid(c.rect(x + 5, g - 42, 9, 7), 'brass', 3, 1); c.solid(c.rect(x - 9, g - 5, 20, 6), 'brass', 2, 2)
def coke(c):
    c.sky([('slate', 1), ('slate', 2), ('slate', 2), ('earth', 3), ('copper', 1)]); g = c.h * .86
    for x, w, hh in ((.0, 60, 34), (.2, 44, 46), (.36, 70, 30), (.58, 50, 50), (.74, 64, 36), (.9, 50, 52)): c.flat(c.rect(c.w * x, g - hh, w, hh), 'slate', 1); [c.flat(c.rect(c.w * x + 8 + k * 12, g - hh + 9, 4, 5), 'ember', 1) for k in range(int(w // 14))]
    c.solid(c.rect(0, g, c.w, c.h), 'earth', 2, 2)
    for k in range(3): x = c.w * .03 + k * 27; c.bricks(c.rect(x, g - 28, 25, 29), 'copper', 9, 5, (1, 2)); c.flat(c.poly([(x + 6, g), (x + 6, g - 11), (x + 12, g - 16), (x + 19, g - 11), (x + 19, g)]), 'ember', 1 + k % 2); c.smoke(x + 12, g - 34, 3, 5, 'slate', 4)
    xs = [c.w * f for f in (.36, .56, .76)]; top = c.h * .12
    for x in xs: [c.flat(c.stroke(p, 2), 'steel', 2) for p in ([(x - 11, g), (x - 3, top), (x + 3, top), (x + 11, g)], [(x - 9, g - 18), (x + 7, g - 36)], [(x + 9, g - 18), (x - 7, g - 36)], [(x - 7, g - 40), (x + 5, g - 58)], [(x + 7, g - 40), (x - 5, g - 58)], [(x - 20, top + 8), (x + 20, top + 8)])]; c.flat(c.rect(x - 20, top + 9, 3, 5) | c.rect(x + 18, top + 9, 3, 5), 'copper', 4)
    pts = [-20, *xs, c.w + 20]
    for a, b in zip(pts, pts[1:]):
        for o in (-19, 19): c.flat(c.stroke([(a + o + (b - a) * t / 12, top + 14 + 13 * (1 - (t / 6 - 1) ** 2)) for t in range(13)], 2), 'copper', 3)
    x = c.w * .86; c.bricks(c.poly([(x, g), (x + 5, c.h * .22), (x + 17, c.h * .22), (x + 22, g)]), 'copper', 9, 5, (1, 2)); c.smoke(x + 11, c.h * .17, 3, 9, 'slate', 6); c.solid(c.rect(x - 24, g - 22, 24, 23), 'steel', 2, 2); c.flat(c.rect(x - 18, g - 16, 12, 8), 'gold', 3); c.glow(x - 12, g - 12, 24, 'gold')
def cloud(c, x, y, s, ramp='snow', step=1): c.flat(c.disc(x, y, s, s * .42) | c.disc(x + s * .8, y + s * .12, s * .8, s * .32) | c.disc(x - s * .8, y + s * .15, s * .7, s * .26), ramp, step); c.flat(c.disc(x - s * .1, y - s * .1, s * .7, s * .25), ramp, step + 1)
def sparks(c):
    c.sky([1, 2, 2, 3, 3], 'blue'); c.flat(c.disc(c.w * .88, c.h * .20, 12), 'gold', 3); c.glow(c.w * .88, c.h * .2, 34, 'gold')
    for x, y, s in ((.12, .16, 22), (.52, .10, 18), (.74, .36, 15), (.03, .56, 20), (.97, .66, 24), (.44, .74, 22)): cloud(c, c.w * x, c.h * y, s)
    c.hills(.92, 'leaf', 1, 5, 40, 1); x, y = c.w * .30, c.h * .17
    c.solid(c.disc(x, y, 40, 15), 'cloth', 2, 3); [c.flat(c.disc(x, y, 40, 15) & c.rect(x + d, 0, 4, c.h), 'sand', 2) for d in (-24, -4, 16)]; c.flat(c.stroke([(x - 18, y + 14), (x - 13, y + 23)], 2) | c.stroke([(x + 18, y + 14), (x + 13, y + 23)], 2), 'sand', 3); c.solid(c.poly([(x - 20, y + 23), (x + 20, y + 23), (x + 14, y + 33), (x - 14, y + 33)]), 'wood', 3, 2); c.cog(x - 27, y + 27, 7, 'brass', 3, 6)
    x, y = c.w * .68, c.h * .84; c.solid(c.poly([(x - 30, y - 1), (x + 18, y - 4), (x + 24, y + 1), (x + 18, y + 6), (x - 26, y + 4)]), 'copper', 2, 2); c.solid(c.rect(x - 9, y - 13, 26, 3) | c.rect(x - 9, y + 6, 26, 3), 'sand', 3, 1); c.flat(c.rect(x - 5, y - 10, 2, 16) | c.rect(x + 11, y - 10, 2, 16), 'wood', 4); c.solid(c.poly([(x - 30, y - 1), (x - 36, y - 11), (x - 28, y - 10), (x - 23, y)]), 'copper', 2, 1); c.flat(c.rect(x + 25, y - 8, 2, 17), 'steel', 4)
    x = c.w * .08; g = c.h * .93; c.solid(c.stroke([(x, g), (x, c.h * .68)], 4), 'wood', 3, 1); c.solid(c.disc(x, c.h * .67, 6), 'copper', 3, 2); pts = [(x + 5, c.h * .66), (x + 16, c.h * .71), (x + 22, c.h * .66), (x + 34, c.h * .73), (x + 42, c.h * .69)]; c.flat(c.stroke(pts, 2), 'gold', 4)
def crates(c):
    c.boards(c.all(), 'slate', 14, (1, 1, 2), upright=True); g = c.h * .90; c.solid(c.rect(0, g, c.w, c.h), 'stone', 2, 2)
    for y in (c.h * .24, c.h * .90): c.solid(c.rect(0, y, c.w, 4), 'wood', 3, 1)
    for x in range(6, c.w, 62): c.solid(c.rect(x, 0, 5, g), 'wood', 2, 1)
    r = c.rnd; x = 14
    while x < c.w - 16:
        for y in (c.h * .24, c.h * .90):
            s = r.choice((13, 15, 18))
            if r.random() < .68: c.crate(x, y - s, s, r.choice(('wood', 'wood', 'bark')))
            elif r.random() < .6: c.solid(c.disc(x + 7, y - 9, 7, 9), 'copper', 2, 2); c.flat(c.rect(x, y - 13, 15, 2) | c.rect(x, y - 6, 15, 2), 'iron', 3)
            else: c.solid(c.rect(x, y - 11, 11, 11), 'brass', 2, 2)
        x += 21
    for y, a, b in ((.36, -6, .30), (.70, .62, 1.1)): pts = [(c.w * a if a < 0 else c.w * a, c.h * y), (c.w * b, c.h * y), (c.w * b, c.h * (y - .24 if y < .5 else y + .3))] if y < .5 else [(c.w + 9, c.h * y), (c.w * a, c.h * y), (c.w * a, c.h * .9)]; c.solid(c.stroke(pts, 7), 'copper', 2, 2); [c.solid(c.disc(*p, 6), 'brass', 2, 2) for p in pts[1:2]]
def blood(c):
    c.bricks(c.all(), 'flesh', 28, 12, (0, 0, 1)); g = c.h * .88; c.moon(c.w * .5, c.h * .13, 11, 'cloth'); c.cells(c.rect(0, g, c.w, c.h), 'tar', 80, (2, 3))
    for k in range(9): x = c.w * (k + .5) / 9; 0 if k == 4 else c.solid(c.rect(x - 6, 0, 12, g), 'flesh', 1, 3)
    for f, n in ((.11, 1), (.39, 2), (.61, 3), (.89, 4)):
        x = c.w * f; w = 12 + n * 4; c.solid(c.rect(x - w * 1.5, g - 5, w * 3, 7), 'stone', 2, 2); c.solid(c.rect(x - w, g - 12 - n, w * 2, 8 + n), 'stone', 2, 2); c.solid(c.poly([(x - w * .7, g - 22 - n), (x + w * .7, g - 22 - n), (x + w * .45, g - 11 - n), (x - w * .45, g - 11 - n)]), 'stone', 3, 2); c.flat(c.disc(x, g - 23 - n, w * .55, 3), 'blood', 4); c.glow(x, g - 24, 16 + n * 5, 'blood')
        for s in (-1, 1): X = x + s * (w * 1.5 + 7); c.solid(c.rect(X - 2, g - 9 - n * 2, 5, 10 + n * 2), 'paper', 4, 1); c.flame(X, g - 10 - n * 2, .45, 26)
    for f in (.22, .78, .30, .70): x = c.w * f; c.flat(c.rect(x, 0, 3, 14 + f * 20) | c.disc(x + 1, 15 + f * 20, 2, 4), 'blood', 3)
def tar(c):
    c.sky([('night', 1), ('night', 2), ('ender', 1), ('ender', 2), ('ender', 2)]); c.moon(c.w * .70, c.h * .15, 12); c.hills(.66, 'tar', 3, 6, 44, 1); g = c.h * .84
    x = c.w * .42; c.flat(c.rect(x, c.h * .44, 30, 40) | c.poly([(x - 3, c.h * .45), (x + 15, c.h * .32), (x + 33, c.h * .45)]) | c.poly([(x + 9, c.h * .36), (x + 15, c.h * .12), (x + 21, c.h * .36)]), 'tar', 2); c.flat(c.rect(x + 12, c.h * .52, 6, 9), 'ember', 2)
    c.hills(.83, 'tar', 2, 3, 30, 2)
    for f, s in ((.04, 48), (.24, 40), (.62, 44), (.95, 52)): c.bare(c.w * f, g + 4, s)
    for k, f in enumerate((.11, .16, .31, .36, .52, .57, .76, .82, .87)): x = c.w * f; h = 13 + k % 3 * 3; c.solid(c.rect(x, g - h + 4, 9, h) | c.disc(x + 4, g - h + 4, 4, 4), 'stone', 3, 2) if k % 4 != 2 else c.solid(c.rect(x + 3, g - h, 3, h + 4) | c.rect(x - 1, g - h + 4, 11, 3), 'stone', 3, 1)
    for f, w in ((.19, 24), (.47, 34), (.70, 26), (.99, 30)): x, y = c.w * f, c.h * .93; c.flat(c.disc(x, y, w, 5), 'tar', 0); c.flat(c.disc(x - w * .3, y - 1, w * .3, 2), 'tar', 4); c.flat(c.disc(x + w * .4, y, 3, 2), 'tar', 4)
    for f, y in ((.14, .60), (.55, .66), (.80, .62)): x, y = c.w * f, c.h * y; c.glow(x, y, 15, 'ender', (.25, .25, .25)); c.flat(c.disc(x, y, 4, 5) | c.poly([(x - 4, y), (x + 4, y), (x + 5, y + 9), (x + 2, y + 6), (x, y + 10), (x - 2, y + 6), (x - 5, y + 9)]), 'ender', 4); c.flat(c.rect(x - 2, y - 1, 2, 2) | c.rect(x + 1, y - 1, 2, 2), 'ender', 0)
def ender(c):
    c.flat(c.all(), 'night', 0)
    for _ in range(50): c.flat(c.rect(c.rnd.uniform(3, c.w - 5), c.rnd.uniform(3, c.h * .8), 2, 2), 'violet', c.rnd.choice((1, 2, 3)))
    g = c.h * .85; c.cells(c.poly([(0, c.h)] + [(x, g + 3 * math.sin(x / 21)) for x in range(0, c.w + 12, 12)] + [(c.w, c.h)]), 'sand', 110, (2, 3)); roof = c.poly([(0, 0)] + [(x, 9 + 5 * math.sin(x / 17) + 3 * math.sin(x / 6)) for x in range(0, c.w + 6, 6)] + [(c.w, 0)]); c.cells(roof, 'sand', 110, (1, 2))
    for ramp, y, s in (('ember', 0, 3), ('ender', 5, 4), ('violet', 10, 4)):
        pts = [(0, c.h * .26 + y), (c.w * .22 - y, c.h * .26 + y), (c.w * .22 - y, c.h * .74 + y), (c.w * .48 + y, c.h * .74 + y), (c.w * .48 + y, c.h * .24 + y), (c.w * .76 - y, c.h * .24 + y), (c.w * .76 - y, c.h * .76 + y), (c.w, c.h * .76 + y)]; c.flat(c.stroke(pts, 4), ramp, 1); c.flat(c.stroke(pts, 2), ramp, s - 1)
    for f, l in ((.10, 'ember'), (.34, 'ender'), (.62, 'violet'), (.90, 'ice')): x = c.w * f; c.solid(c.rect(x - 15, g - 27, 30, 29), 'iron', 2, 3); c.flat(c.rect(x - 9, g - 21, 18, 13), 'tar', 0); c.flat(c.disc(x, g - 15, 5), l, 3); c.flat(c.disc(x - 1, g - 16, 2), l, 4); c.glow(x, g - 15, 26, l); [c.rivet(x + a, g - 3, 'iron') for a in (-11, 0, 11)]
    for f, s in ((.22, 9), (.48, 12), (.76, 10), (.98, 13)): x = c.w * f; c.solid(c.poly([(x - s * .5, g + 2), (x - s * .6, g - s), (x, g - s * 1.9), (x + s * .5, g - s * .9), (x + s * .5, g + 2)]), 'violet', 3, 2)
def master(c):
    c.bricks(c.all(), 'slate', 24, 11, (0, 1, 1)); g = c.h * .90; c.cells(c.rect(0, g, c.w, c.h), 'stone', 60, (2, 3)); c.solid(c.rect(0, 0, c.w, 9), 'stone', 3, 2)
    for f in (.03, .97): x = c.w * f; c.solid(c.rect(x - 6, 9, 12, g), 'stone', 3, 3)
    for f, ramp in ((.14, 'brass'), (.34, 'blue'), (.66, 'cloth'), (.86, 'violet')):
        x = c.w * f; c.solid(c.rect(x - 10, 13, 20, 3), 'brass', 3, 1); c.solid(c.poly([(x - 8, 16), (x + 8, 16), (x + 8, 48), (x, 42), (x - 8, 48)]), ramp, 2, 2)
        s = dict(brass=lambda: c.cog(x, 29, 6, 'gold', 3, 6), blue=lambda: c.flat(c.poly([(x + 2, 21), (x - 4, 31), (x, 31), (x - 2, 39), (x + 5, 27), (x + 1, 27)]), 'gold', 4), cloth=lambda: c.flat(c.disc(x, 31, 4, 5) | c.poly([(x - 4, 30), (x, 21), (x + 4, 30)]), 'blood', 1), violet=lambda: (c.flat(c.disc(x, 29, 5), 'ender', 4), c.flat(c.disc(x, 29, 2), 'ender', 0)))[ramp]; s()
    x = c.w * .5; c.glow(x, c.h * .30, 48, 'gold'); c.cog(x, c.h * .30, 25, 'gold', 2, 10, 0, .6)
    c.solid(c.rect(x - 22, g - 6, 44, 8), 'stone', 3, 2); c.solid(c.rect(x - 15, g - 11, 30, 6), 'stone', 3, 2)
    c.solid(c.rect(x - 10, g - 38, 20, 28), 'wood', 2, 3); c.flat(c.rect(x - 6, g - 33, 12, 14), 'cloth', 2); c.solid(c.rect(x - 13, g - 20, 26, 10), 'wood', 3, 2); [c.solid(c.disc(x + s * 9, g - 40, 3), 'gold', 3, 1) for s in (-1, 1)]
    for f in (.22, .78): x = c.w * f; c.solid(c.poly([(x - 7, g - 20), (x + 7, g - 20), (x + 3, g - 13), (x - 3, g - 13)]), 'iron', 3, 1); c.solid(c.rect(x - 2, g - 13, 4, 15), 'iron', 2, 1); c.flame(x, g - 20, .9, 34)
def incursion(c):
    c.sky([('blood', 0), ('blood', 1), ('blood', 2), ('ember', 0), ('ember', 1)]); c.hills(.62, 'tar', 3, 7, 52, 1); g = c.h * .84; w = c.w
    c.flat(c.poly([(w * .93, 0), (w * .955, c.h * .12), (w * .94, c.h * .26), (w * .965, c.h * .4), (w * .95, c.h * .6), (w * .975, c.h * .42), (w * .955, c.h * .25), (w * .975, c.h * .1), (w * .96, 0)]), 'violet', 4); c.glow(w * .955, c.h * .25, 40, 'violet', (.2, .2, .2))
    for f, hh in ((.05, 20), (.12, 30), (.50, 24), (.56, 34)): x = w * f; c.flat(c.poly([(x, g), (x, g - hh), (x + 8, g - hh + 6), (x + 14, g - hh - 5), (x + 22, g - hh + 9), (x + 22, g)]), 'tar', 2); c.flame(x + 12, g - hh + 3, .8, 26); c.smoke(x + 12, g - hh - 14, 3, 7, 'tar', 5)
    x = w * .235; c.solid(c.rect(x, g - 40, 16, 42) | c.rect(x + 44, g - 40, 16, 42), 'stone', 1, 3); c.solid(c.rect(x + 10, g - 32, 40, 12), 'stone', 1, 2); [c.solid(c.rect(x + k, g - 46, 5, 6), 'stone', 1, 1) for k in (0, 11, 44, 55)]; [c.flat(c.rect(x + 18 + k * 6, g - 20, 2, 22), 'iron', 3) for k in range(5)]; c.flat(c.rect(x + 6, g - 30, 4, 7) | c.rect(x + 50, g - 30, 4, 7), 'ember', 3)
    x = w * .74; c.solid(c.rect(x, g - 26, 44, 28), 'iron', 1, 3); c.solid(c.rect(x + 6, g - 52, 8, 26) | c.rect(x + 22, g - 44, 8, 18), 'iron', 1, 2); c.smoke(x + 11, g - 57, 3, 7, 'tar', 5); [c.flat(c.rect(x + 6 + k * 12, g - 16, 7, 8), 'violet', 3) for k in range(3)]
    c.cells(c.poly([(0, c.h)] + [(k, g + 3 * math.sin(k / 23)) for k in range(0, w + 12, 12)] + [(w, c.h)]), 'tar', 150, (2, 3))
    for f in (.17, .42, .66, .88): x = w * f; c.flat(c.stroke([(x, g + 1), (x + 9, g + 8), (x + 5, g + 13), (x + 16, c.h)], 3), 'violet', 3); c.flat(c.rect(x - 20, g - 20, 2, 22), 'wood', 2); c.solid(c.poly([(x - 18, g - 20), (x - 6, g - 17), (x - 9, g - 13), (x - 5, g - 9), (x - 18, g - 10)]), 'cloth', 2, 1)
def night(c):
    c.sky([('night', 0), ('night', 1), ('night', 2), ('violet', 1)]); c.stars(34, .5); c.moon(c.w * .10, c.h * .16, 10); g = c.h * .85; c.hills(.70, 'tar', 2, 6, 46, 2)
    x = c.w * .76; c.solid(c.rect(x, g - 58, 52, 60), 'iron', 1, 3); [c.flat(c.rect(x + 7 + k % 3 * 15, g - 50 + k // 3 * 14, 8, 7), 'ender' if k in (1, 3, 5) else 'tar', 4 if k in (1, 3, 5) else 1) for k in range(6)]; c.cog(x + 26, g - 8, 15, 'steel', 2, 8, 0, .5); c.solid(c.rect(x + 56, g - 72, 9, 74), 'iron', 1, 2); c.smoke(x + 60, g - 77, 3, 6, 'ender', 5)
    c.solid(c.rect(0, g, c.w, c.h), 'earth', 1, 2); [c.flat(c.disc(c.w * f, g + 7, w, 4), 'violet', 2) for f, w in ((.13, 16), (.34, 24), (.55, 20), (.72, 14))]
    for f in (.22, .46, .66): x = c.w * f; beam = c.poly([(x + 9, g - 52), (x + 16, g - 52), (x + 30, g), (x - 5, g)]); c.a[beam] = (c.a[beam] * .8 + [34, 27, 10]).clip(0, 255).astype('uint8'); c.solid(c.rect(x, g - 56, 3, 57) | c.rect(x, g - 58, 15, 3), 'iron', 3, 1); c.solid(c.poly([(x + 7, g - 52), (x + 10, g - 56), (x + 16, g - 56), (x + 19, g - 52)]), 'brass', 3, 1)
    for f, y in ((.05, .76), (.335, .74), (.57, .76), (.965, .74), (.40, .78)): x, y = c.w * f, c.h * y; c.flat(c.disc(x + 3, y + 5, 7, 9), 'tar', 0); c.flat(c.rect(x, y, 2, 2) | c.rect(x + 5, y, 2, 2), 'flesh', 4)
SCENES = {'3fe9005c244de407': awakening, '4a323720b3ea4178': hearth, '17ef47503a06bf01': seed, '10e207a2a56a7ab6': wilds, '5ab79dc7fad446f7': marks, '6a3d5b7fcab349ba': depths, '5bf0e4e55baa45e5': gears, '123c69407b30874b': coke,
    '156f61f3859c6d15': sparks, '2ae42626ce7638a4': crates, '003226919cf36109': blood, '629bfe84ad23c816': tar, '1596da5ced2f4715': ender, '047b3beda87cb20d': master, '6e5c1a7d0b9f4a21': incursion, '2b1160a7d0b9f4a2': night}
STEP = 7 / 6  # the quest book leaves a gap between quests but not in pictures: a step is this much of a picture's unit, at every zoom
if __name__ == '__main__':
    import quest_places as P
    for cid, draw in SCENES.items():
        n = draw.__name__; W, H = P.SIZE[n]; c = Scene((0, 0, W, H), seed=7); draw(c); c.edge(w=.05); c.save(OUT / f'{n}.png')
        if 'write' in sys.argv:
            f = CH / f'{cid}.snbt'; text = f.read_text(); text = re.sub(r'\timages: \[\{.*?\n\t\}\]\n|\timages: \[ \]\n', '', text, flags=re.S)
            img = f'\timages: [{{\n\t\theight: {H * STEP:.4f}d\n\t\timage: "gearwrights:textures/gui/quests/{n}.png"\n\t\torder: -10\n\t\tposition_locked: true\n\t\trotation: 0.0d\n\t\twidth: {W * STEP:.4f}d\n\t\tx: 0.0d\n\t\ty: 0.0d\n\t}}]\n'
            k = re.search(r'\n\torder_index:|\n\tquest', text).start() + 1; text = text[:k] + img + text[k:]; f.write_text(P.move(text, n, W, H))
        print(n, c.w, c.h, (OUT / f'{n}.png').stat().st_size // 1024, 'KB')
