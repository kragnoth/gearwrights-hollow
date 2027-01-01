"""The pictures behind the skill trees: python tools/skill_art.py. Two units of the tree are one dot; the thing drawn lies exactly under the skills."""
import math
from pathlib import Path
import skill_trees as T
from pixel import Pic, R, arc, gear, spin
OUT = T.HERE / 'pack/overrides/kubejs/assets/gearwrights/textures/gui/skills'
DOT, WIDE, GROW = 2, 2.4, 32
class Sheet(Pic):
    def __init__(self, tree, ramp, step=1, seed=1):
        xs, ys = zip(*tree.pos.values()); self.cx = (min(xs) + max(xs)) / 2; self.top = min(ys) - GROW; h = round((max(ys) + GROW - self.top) / DOT); super().__init__(round(h * WIDE), h, ramp, step, seed)
    def p(self, pts): return [((x - self.cx) / DOT + self.w / 2, (y - self.top) / DOT) for x, y in pts]
    def all(self): return self.rect(0, 0, self.w, self.h)
def pillar(c, x, w, ramp='stone'):
    c.solid(c.rect(x, 0, w, c.h), ramp, 2, 3); c.solid(c.rect(x - 5, 0, w + 10, 14), ramp, 2); c.solid(c.rect(x - 5, c.h - 18, w + 10, 18), ramp, 2)
def banner(c, x, y, w, h, ramp, sign=None):
    c.solid(c.rect(x - 5, y - 4, w + 10, 4), 'brass', 2, 1); c.solid(c.poly([(x, y), (x + w, y), (x + w, y + h), (x + w / 2, y + h - w * .45), (x, y + h)]), ramp, 2, 3)
    if sign: sign(x + w / 2, y + h * .4)
def torch(c, x, y):
    c.glow(x, y, 46); c.solid(c.rect(x - 3, y + 8, 6, 24), 'wood', 2, 1); c.solid(c.rect(x - 6, y + 6, 12, 5), 'iron', 2, 1); c.flat(c.poly([(x - 6, y + 5), (x - 4, y - 6), (x, y - 15), (x + 5, y - 5), (x + 6, y + 5)]), 'ember', 2); c.flat(c.poly([(x - 3, y + 5), (x, y - 6), (x + 3, y + 5)]), 'ember', 4)
def candle(c, x, y, h):
    c.glow(x, y - 6, 26, k=(.08, .08, .07)); c.solid(c.rect(x - 4, y, 9, h), 'paper', 3, 2); c.flat(c.rect(x - 4, y + 4, 3, 7), 'paper', 4); c.flat(c.poly([(x - 2, y - 2), (x, y - 10), (x + 2, y - 2)]), 'ember', 4)
def bulwark(t):
    c = Sheet(t, 'slate'); c.bricks(c.all(), 'stone', 34, 16); m = c.w / 2
    for s in (-1, 1): pillar(c, m + s * 250 - 20, 40); torch(c, m + s * 205, c.h * .36); banner(c, m + s * 330 - 27, 30, 54, 190, 'blue', lambda x, y: c.solid(c.poly([(x - 14, y - 14), (x + 14, y - 14), (x + 12, y + 6), (x, y + 20), (x - 12, y + 6)]), 'steel', 2))
    k = lambda f: [(x * f, (y + 20) * f - 20) for x, y in T.SHIELD_SIDE + T.flip(T.SHIELD_SIDE[::-1])]
    c.shade(c.poly(c.p([(x + 22, y + 26) for x, y in k(1.16)])), .55)
    for s in (-1, 1): c.solid(c.poly(c.p([(s * x, y) for x, y in [(0, -330), (20, -452), (60, -448), (104, -388), (168, -376), (172, -330), (100, -322), (40, -340)]])), 'cloth', 2, 3)
    c.solid(c.poly(c.p(k(1.15))), 'steel', 2, 4); c.solid(c.poly(c.p(k(.93))), 'blue', 1, 4); half = c.poly(c.p(k(.93)))
    c.flat(half & c.rect(c.w / 2, 0, 400, c.h * .565), 'blue', 2); c.flat(half & c.rect(0, c.h * .565, c.w / 2, 400), 'blue', 2)
    c.solid((c.rect(m - 13, 0, 26, c.h) | c.stroke(c.p([(-250, -25), (250, -25)]), 26)) & half, 'iron', 2, 2); x, y = c.p([(0, -25)])[0]; c.solid(c.disc(x, y, 44), 'brass', 2, 4); c.solid(c.disc(x, y, 22), 'brass', 1, 3)
    for a in range(0, 360, 45): c.rivet(x + 37 * math.cos(math.radians(a)), y + 37 * math.sin(math.radians(a)), 'gold')
    return c
def warpath(t):
    c = Sheet(t, 'blood', 1); m, h = c.w / 2, c.h; q = lambda pts: c.p(spin(pts, T.TILT))
    for k, (y, s) in enumerate(((.30, 2), (.47, 1))): c.flat(c.poly([(0, h * y)] + [(x, h * y + 12 * math.sin(x / 47 + k * 2) + 7 * math.sin(x / 19)) for x in range(0, c.w + 24, 24)] + [(c.w, h), (0, h)]), 'blood', s)
    c.glow(m + 250, h * .30, 130, k=(.10, .10, .10)); c.flat(c.disc(m + 250, h * .30, 44), 'ember', 1)
    c.cells(c.poly([(0, h * .80)] + [(x, h * .80 + 9 * math.sin(x / 33)) for x in range(0, c.w + 24, 24)] + [(c.w, h), (0, h)]), 'tar', 420, (1, 2))
    for x, a, l in ((-390, 12, 150), (-345, -14, 120), (-300, 6, 170), (330, -10, 130), (385, 14, 165), (270, 22, 80)):
        b = (m + x, h * .86); tip = spin([(b[0], b[1] - l)], a, b)[0]; c.solid(c.stroke([b, tip], 4), 'bark', 2, 1); c.solid(c.poly(spin([(b[0] - 7, b[1] - l), (b[0], b[1] - l - 26), (b[0] + 7, b[1] - l)], a, b)), 'iron', 3, 1)
    b = (m + 360, h * .86); c.solid(c.poly([(b[0] + 30, h * .5), (b[0] + 78, h * .47), (b[0] + 70, h * .55), (b[0] + 84, h * .62), (b[0] + 34, h * .64)]), 'cloth', 2)
    blade = [(-205, -112), (330, -112), (392, -84), (505, -6), (505, 6), (392, 84), (330, 112), (-205, 112)]; c.shade(c.poly(q([(x + 10, y + 30) for x, y in blade])), .6)
    c.solid(c.stroke(q([(-480, 0), (-560, -40), (-590, 40), (-560, 130), (-612, 196)]), 17), 'cloth', 2, 3)
    c.solid(c.poly(q(blade)), 'steel', 2, 4); c.flat(c.poly(q([(-205, 0), (500, 0), (505, 6), (392, 78), (330, 106), (-205, 106)])), 'steel', 1); c.solid(c.stroke(q([(-205, 0), (300, 0)]), 20), 'iron', 2, 2)
    c.solid(c.stroke(q([(-430, 0), (-215, 0)]), 27), 'leather', 2, 3)
    for x in range(-410, -230, 24): c.flat(c.stroke(q([(x, -24), (x + 12, 24)]), 3), 'leather', 1)
    for s in (1, -1): c.solid(c.poly(q([(x, y * s) for x, y in [(-244, 0), (-246, -165), (-214, -192), (-120, -222), (-50, -254), (40, -264), (142, -226), (150, -190), (120, -112), (60, -108), (-40, -140), (-130, -142), (-176, -120), (-176, 0)]])), 'brass', 2, 4)
    x, y = q([(-440, 0)])[0]; c.solid(c.disc(x, y, 38), 'brass', 2, 4); c.solid(c.disc(x, y, 15), 'cloth', 3, 3); return c
def deadeye(t):
    c = Sheet(t, 'leaf', 0); m, h = c.w / 2, c.h; r = c.rnd
    c.flat(c.all(), 'leaf', 1)
    for s, n, w in ((0, 16, 15), (1, 11, 26)):
        for k in range(n):
            x = (k + r.uniform(.2, .8)) * c.w / n
            if s and abs(x - m) < 250: continue
            c.flat(c.poly([(x - w / 2, 0), (x + w / 2, 0), (x + w * .6, h * .8), (x + w, h), (x - w, h), (x - w * .6, h * .8)]), 'leaf' if not s else 'bark', 0 if not s else 1)
            if s: c.flat(c.rect(x - w / 2, 0, 6, h * .8), 'bark', 2)
    for s, y in ((1, .86), (2, .93)): c.flat(c.poly([(0, h)] + [(x, h * y + 8 * math.sin(x / 26 + s) + (x // 12 % 2) * 5) for x in range(0, c.w + 12, 12)] + [(c.w, h)]), 'leaf', s)
    for x, y, rr in ((40, 10, 70), (150, -8, 60), (c.w - 60, 6, 76), (c.w - 170, -10, 58), (m - 120, -26, 60), (m + 110, -30, 64)): c.flat(c.disc(x, y, rr, rr * .6), 'leaf', 2); c.flat(c.disc(x - 8, y - 8, rr * .7, rr * .36), 'leaf', 3)
    tx, ty = m + 352, c.p([(0, 0)])[0][1]; c.solid(c.stroke([(tx, ty), (tx - 44, h - 14)], 9), 'wood', 2, 2); c.solid(c.stroke([(tx, ty), (tx + 44, h - 14)], 9), 'wood', 2, 2)
    for rr, ramp, s in ((74, 'sand', 2), (58, 'cloth', 2), (41, 'sand', 2), (25, 'cloth', 2), (10, 'gold', 2)): c.solid(c.disc(tx, ty, rr), ramp, s, 2, outline=rr == 74)
    limb = [(-98, -300), (-70, -278), (20, -226), (80, -165), (126, -70), (132, 0)]; limb += T.turn(limb[:-1][::-1]); out = [(6, -296), (70, -254), (122, -190)]
    c.flat(c.stroke(c.p([(-120, -290), (-250, 0), (-120, 290)]), 3), 'sand', 3)
    c.solid(c.stroke(c.p([(-122, -288), *limb, (-122, 288)]), 19) | c.stroke(c.p([*out, (96, -130)]), 16) | c.stroke(c.p(T.turn([*out, (96, -130)])), 16), 'wood', 2, 3); c.solid(c.stroke(c.p([(130, -52), (134, 0), (130, 52)]), 25), 'leather', 2, 3)
    c.solid(c.stroke(c.p([(-250, 0), (460, 0)]), 15), 'sand', 2, 2); c.solid(c.poly(c.p([(536, 0), (392, -158), (416, -42), (416, 42), (392, 158)])), 'steel', 2, 4)
    for s in (1, -1): c.solid(c.poly(c.p([(-262, s * 4), (-300, s * 76), (-438, s * 76), (-400, s * 4)])), 'cloth', 2, 3)
    return c
def pathfinder(t):
    c = Sheet(t, 'paper', 1); m, h = c.w / 2, c.h; c.cells(c.all(), 'paper', 26, (1, 2), gap=False)
    for k in (1, 2, 3, 4, 5): c.flat(c.rect(c.w * k / 6, 0, 2, h), 'paper', 1); c.flat(c.rect(0, h * k / 6, c.w, 2), 'paper', 1) if k < 6 else 0
    river = [(x, h * .70 + 26 * math.sin(x / 70)) for x in range(-10, 330, 14)]; c.flat(c.stroke(river, 13), 'blue', 1); c.flat(c.stroke(river, 7), 'blue', 2)
    for x, y, s in ((70, .34, 42), (118, .38, 54), (172, .33, 38), (m + 340, .74, 50), (m + 398, .79, 40)):
        y *= h; c.solid(c.poly([(x - s, y + s * .7), (x, y - s * .7), (x + s, y + s * .7)]), 'bark', 2, 2); c.flat(c.poly([(x - s * .32, y - s * .24), (x, y - s * .7), (x + s * .32, y - s * .24), (x + 6, y - s * .1), (x - 5, y - s * .22)]), 'snow', 2)
    for x, y in ((250, .2), (272, .24), (236, .26), (40, .88), (64, .91), (m + 250, .92), (m + 278, .9), (m + 412, .5)): y *= h; c.solid(c.rect(x - 2, y + 8, 5, 8), 'bark', 2, 1); c.solid(c.poly([(x - 13, y + 9), (x, y - 16), (x + 13, y + 9)]), 'moss', 2, 2)
    way = [(m + 178, h * .36), (m + 236, h * .30), (m + 272, h * .42), (m + 226, h * .52), (m + 196, h * .62), (m + 246, h * .68)]
    from math import dist
    for a, b in zip(way, way[1:]):
        n = int(dist(a, b) // 15)
        for k in range(n): f = (k + .2) / n; g = (k + .7) / n; c.flat(c.stroke([(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), (a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g)], 4), 'cloth', 2)
    x, y = way[-1]; c.flat(c.stroke([(x - 11, y + 4), (x + 11, y + 26)], 6) | c.stroke([(x + 11, y + 4), (x - 11, y + 26)], 6), 'cloth', 3)
    o = c.p([(0, 0)])[0]; Rr = 131; c.shade(c.disc(o[0] + 9, o[1] + 11, Rr + 26), .6)
    c.solid(c.stroke(c.p([(50, -312), (110, -345), (190, -345), (270, -290), (335, -250)]), 13), 'brass', 1, 2); ly = c.p([(0, -310)])[0][1]; c.solid(c.ring(o[0], ly, 37, 17), 'brass', 2, 3)
    c.solid(c.disc(*o, Rr + 20), 'brass', 2, 4); c.solid(c.disc(*o, Rr - 17), 'teal', 1, 3)
    for a in range(0, 360, 15): p = arc(0, 0, 1, a, a, n=1)[0]; c.flat(c.stroke([(o[0] + p[0] * 108, o[1] + p[1] * 108), (o[0] + p[0] * (101 if a % 45 else 94), o[1] + p[1] * (101 if a % 45 else 94))], 3), 'brass', 2)
    for base, L, w, ramps in ((45, 74, 17, ('teal', 3, 2)), (0, 106, 21, ('sand', 3, 1))):
        for k in range(4):
            a = base + 90 * k; tip = arc(*o, L, a, a, n=1)[0]; l, rr = arc(*o, w, a - 45, a - 45, n=1)[0], arc(*o, w, a + 45, a + 45, n=1)[0]; red = base == 0 and k == 0
            c.flat(c.poly([o, l, tip]), 'cloth' if red else ramps[0], 3 if red else ramps[1]); c.flat(c.poly([o, rr, tip]), 'cloth' if red else ramps[0], 2 if red else ramps[2])
    c.solid(c.disc(*o, 9), 'brass', 3, 2); return c
def foreman(t):
    c = Sheet(t, 'earth', 1); m, h = c.w / 2, c.h; c.cells(c.all(), 'slate', 150, (1, 1, 2), seed=8); r = c.rnd
    c.cells(c.poly([(0, h * .8)] + [(x, h * .82 + 8 * math.sin(x / 29)) for x in range(0, c.w + 20, 20)] + [(c.w, h), (0, h)]), 'earth', 320, (1, 2), seed=5)
    for x, y, ramp in ((60, .24, 'gold'), (120, .58, 'copper'), (250, .18, 'ice'), (m + 255, .60, 'gold'), (m + 380, .30, 'copper'), (m + 300, .17, 'ice'), (200, .76, 'gold')):
        for dx, dy, s in ((0, 0, 12), (17, 8, 8), (-14, 11, 9), (5, -15, 7)): X, Y = x + dx, y * h + dy; c.solid(c.poly([(X - s, Y), (X - s * .3, Y - s * .8), (X + s * .8, Y - s * .4), (X + s, Y + s * .5), (X - s * .2, Y + s * .8)]), ramp, 2, 2)
    for s in (-1, 1): c.solid(c.rect(m + s * 285 - 13, 20, 26, h - 20), 'wood', 2, 3); c.solid(c.poly([(m + s * 272, 84), (m + s * 272, 104), (m + s * 216, 30), (m + s * 236, 30)]), 'wood', 1, 2)
    c.solid(c.rect(m - 350, 10, 700, 24), 'wood', 2, 3)
    for x in range(10, c.w, 44): c.solid(c.rect(x, h - 24, 26, 8), 'bark', 2, 1)
    c.solid(c.rect(0, h - 32, c.w, 6), 'iron', 2, 1)
    c.solid(c.stroke(c.p([(0, 355), (0, -205)]), 46), 'wood', 2, 4)
    for y in (-60, 60, 190, 300): c.flat(c.stroke(c.p([(-20, y), (-14, y + 46)]), 2), 'wood', 1); c.flat(c.stroke(c.p([(16, y - 40), (20, y + 10)]), 2), 'wood', 3)
    head = [(0, -330), (90, -318), (195, -288), (255, -250), (350, -195), (440, -52), (420, -36), (350, -16), (318, -36), (270, -95), (205, -142), (110, -152), (58, -140), (0, -140)]; head += [(-x, y) for x, y in head[::-1]]
    c.solid(c.poly(c.p(head)), 'steel', 2, 5); c.solid(c.rect(m - 27, c.p([(0, -338)])[0][1], 54, 106), 'iron', 2, 4)
    for x, y in ((-19, -318), (19, -318), (-19, -152), (19, -152)): c.rivet(*c.p([(x * 2, y)])[0])
    y = t.pos['f_reach_335'][1]; gx, gy = c.p([(-165, y + 52)])[0]; c.glow(gx, gy, 96); c.solid(c.stroke(c.p([(-26, y), (-165, y)]), 7), 'iron', 2, 2)
    c.solid(c.rect(gx - 33, gy - 31, 66, 66), 'iron', 2, 3); c.flat(c.rect(gx - 25, gy - 23, 50, 50), 'ember', 1); c.flat(c.rect(gx - 17, gy - 13, 34, 36), 'ember', 2); c.solid(c.poly([(gx - 39, gy - 31), (gx - 15, gy - 48), (gx + 15, gy - 48), (gx + 39, gy - 31)]), 'iron', 2, 2)
    X, Y = c.p([(110, 205)])[0]; c.solid(c.poly([(X - 34, Y - 8), (X - 10, Y - 24), (X + 30, Y - 14), (X + 42, Y + 10), (X + 14, Y + 26), (X - 24, Y + 18)]), 'copper', 2, 4); return c
def occult(t):
    c = Sheet(t, 'violet', 0); m, h = c.w / 2, c.h; o = c.p([(0, 0)])[0]; c.bricks(c.all(), 'violet', 42, 20, (0, 0, 1))
    c.flat(c.ring(*o, 205, 4) | c.ring(*o, 184, 3), 'blood', 2); tri = [arc(*o, 184, a, a, n=1)[0] for a in range(0, 720, 144)]; c.flat(c.stroke(tri + tri[:1], 3), 'blood', 2)
    for a in range(0, 360, 30):
        x, y = arc(*o, 194, a + 15, a + 15, n=1)[0]; c.flat(c.rect(x - 2, y - 6, 4, 12) | c.rect(x - 5, y - (a // 30 % 3) * 3, 10, 3), 'blood', 3)
    for x, k in ((-250, 62), (-232, 34), (-212, 46), (-320, 80), (250, 52), (231, 72), (211, 30), (330, 60)): candle(c, m + x, h - k, k)
    for x, l in ((-248, 60), (-228, 34), (-206, 74), (208, 40), (232, 84), (252, 50)): c.flat(c.rect(m + x, 0, 5, l) | c.disc(m + x + 2, l, 5, 8), 'blood', 2); c.flat(c.rect(m + x, 0, 2, l), 'blood', 3)
    lid = [(-400, 0), (-320, -78), (-245, -135), (-175, -172), (-90, -203), (0, -215)]; up = lid + T.flip(lid[:-1][::-1]); low = T.turn(up[::-1]); g = lambda f, pts: c.p([(x * (f + .02), y * f) for x, y in pts])
    for s in (1, -1): c.solid(c.stroke(c.p([(s * x, y) for x, y in ((-175, -172), (-210, -235), (-243, -318))]), 19), 'flesh', 1, 3)
    c.solid(c.poly(g(1.17, up + low)), 'flesh', 2, 5); c.solid(c.poly(g(.89, up + low)), 'snow', 1, 5); ball = c.poly(g(.89, up + low))
    for s in (1, -1): c.flat(ball & (c.stroke(c.p([(s * 370, 12), (s * 290, 44), (s * 220, 30)]), 3) | c.stroke(c.p([(s * 300, 40), (s * 250, 80)]), 2) | c.stroke(c.p([(s * 340, -30), (s * 260, -62), (s * 215, -52)]), 3)), 'blood', 3)
    c.solid(c.disc(*o, 83) & ball, 'violet', 3, 4); c.flat(c.ring(*o, 76, 15), 'violet', 2)
    for a in range(0, 360, 24): p, q = arc(*o, 58, a, a, n=1)[0], arc(*o, 36, a, a, n=1)[0]; c.flat(c.stroke([p, q], 4), 'violet', 4)
    c.flat(c.poly([(o[0], o[1] - 60), (o[0] + 19, o[1]), (o[0], o[1] + 60), (o[0] - 19, o[1])]), 'violet', 0); c.flat(c.poly([(o[0] - 36, o[1] - 44), (o[0] - 20, o[1] - 50), (o[0] - 24, o[1] - 32), (o[0] - 38, o[1] - 30)]), 'snow', 4); return c
def pipe(c, pts, w, ramp='copper'):
    c.solid(c.stroke(pts, w), ramp, 2, w // 3)
    for x, y in pts[1:-1]: c.solid(c.disc(x, y, w * .72), ramp, 2, 3)
def industry(t):
    c = Sheet(t, 'iron', 1); m, h = c.w / 2, c.h; c.flat(c.all(), 'iron', 1)
    for j in range(3):
        for i in range(-1, 8):
            x, y, w, k = i * 128 + (j % 2) * 64, j * h / 3, 128, h / 3; c.solid(c.rect(x + 1, y + 1, w - 2, k - 2), 'iron', 1, 2, outline=False)
            for a in (10, w - 10):
                for b in (10, k - 10): c.rivet(x + a, y + b, 'iron')
    pipe(c, [(m - 400, -9), (m - 400, h * .42), (m - 300, h * .42), (m - 300, h + 9)], 24); pipe(c, [(m - 352, -9), (m - 352, h * .2), (m - 440, h * .2), (-20 if m < 440 else m - 440, h + 9)], 15, 'brass'); pipe(c, [(m + 400, h + 9), (m + 400, h * .72), (m + 300, h * .72), (m + 300, h + 9)], 24); pipe(c, [(m + 330, -9), (m + 330, h * .16), (m + 440, h * .16)], 17, 'brass')
    gx, gy = m + 226, h * .19; c.solid(c.disc(gx, gy, 44), 'brass', 2, 4); c.solid(c.disc(gx, gy, 33), 'paper', 3, 2)
    for a in range(-120, 121, 30): p, q = arc(gx, gy, 29, a, a, n=1)[0], arc(gx, gy, 22, a, a, n=1)[0]; c.flat(c.stroke([p, q], 3), 'cloth' if a > 60 else 'paper', 2 if a > 60 else 0)
    c.flat(c.stroke([(gx, gy), arc(gx, gy, 24, 48, 48, n=1)[0]], 4), 'cloth', 3); c.solid(c.disc(gx, gy, 5), 'brass', 3, 1)
    o = c.p([(0, 0)])[0]; k = c.p([(385, 60)])[0]; c.shade(c.poly(gear(o[0] + 10, o[1] + 12, 122, 164, 8, 22.5)), .55)
    small = c.poly(gear(*k, 42, 56, 9, 8)); c.solid(small, 'steel', 2, 3); c.solid(c.disc(*k, 15), 'iron', 1, 3)
    c.solid(c.poly(gear(*o, 122, 164, 8, 22.5)) & ~c.ring(*o, 82, 0), 'brass', 2, 5); hole = c.disc(*o, 104) & ~c.disc(*o, 52) & ~c.stroke([(o[0], o[1] - 130), (o[0], o[1] + 130)], 34) & ~c.stroke([(o[0] - 130, o[1]), (o[0] + 130, o[1])], 34)
    c.solid(hole, 'iron', 0, 2, outline=False); c.solid(c.ring(*o, 106, 3), 'brass', 1, 1, outline=False); c.solid(c.disc(*o, 50), 'brass', 2, 4); c.solid(c.disc(*o, 20), 'steel', 2, 3); return c
def wheel(t):
    c = Sheet(t, 'night', 0); m, h = c.w / 2, c.h; o = c.p([(0, 0)])[0]; r = c.rnd
    for k, (f, s) in enumerate(((1.45, 0), (1.15, 1))): c.flat(c.poly([(o[0] + (190 + 42 * math.sin(a / 11 + k) + 26 * math.sin(a / 5)) * f * 1.25 * math.sin(math.radians(a)), o[1] - (190 + 30 * math.sin(a / 9 + k)) * f * math.cos(math.radians(a))) for a in range(0, 360, 6)]), 'violet', s)
    for _ in range(70):
        x, y = r.uniform(8, c.w - 8), r.uniform(8, h - 8); c.flat(c.rect(x, y, 2, 2), 'snow', r.choice((1, 2, 3)))
        if r.random() < .12: c.flat(c.rect(x - 4, y, 10, 2) | c.rect(x, y - 4, 2, 10), 'snow', 3)
    for x, y, s in ((-252, .22, 30), (-230, .66, 20), (256, .30, 32), (236, .80, 22), (-290, .90, 26), (380, .6, 18)):
        X, Y = m + x, h * y; c.solid(c.poly([(X - s, Y), (X - s * .4, Y - s * .5), (X + s * .7, Y - s * .4), (X + s, Y + s * .2), (X + s * .2, Y + s * 1.1), (X - s * .5, Y + s * .8)]), 'stone', 2, 4); c.flat(c.poly([(X - s * .9, Y), (X - s * .4, Y - s * .45), (X + s * .6, Y - s * .36), (X + s * .2, Y - s * .1)]), 'stone', 4)
    w = 360 / 7; tooth = []
    for k in range(7): a = (k + .5) * w; tooth += [arc(*o, rr, a + d, a + d, n=1)[0] for d, rr in ((-25, 138), (-15, 148), (-8, 186), (8, 186), (15, 148), (25, 138))]
    body = c.poly(tooth) & ~c.disc(*o, 92); 
    for k in range(7): body |= c.stroke([o, arc(*o, 118, k * w, k * w, n=1)[0]], 30)
    c.shade(c.disc(*o, 96), .6); c.solid(body | c.disc(*o, 30), 'iron', 3, 5); c.solid(c.disc(*o, 25), 'brass', 2, 4); c.solid(c.disc(*o, 11), 'violet', 3, 2)
    for k, i in enumerate(T.LOOSE): x, y = c.p([t.pos[i]])[0]; c.glow(x, y, 26, 'violet', (.3, .3, .3)); c.solid(c.disc(x, y, 14), 'violet', 1, 2)
    return c
if __name__ == '__main__':
    import sys
    trees = T.build(T.load()[0])
    for n, t in trees.items():
        if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
        c = globals()[n](t); c.edge(); c.save(OUT / f'{n}.png'); print(n, c.w, c.h, (OUT / f'{n}.png').stat().st_size // 1024, 'KB')
