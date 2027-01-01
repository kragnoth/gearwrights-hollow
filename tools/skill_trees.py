"""The eight skill trees. Each one is laid out as a picture of what it stands for.

    python tools/skill_trees.py          check the layout
    python tools/skill_trees.py write    write kubejs/data/kskills/puffish_skills

Skills, costs and rewards are kept as they are in the pack's files; this tool decides which tree a skill is in, where it stands and what
it is tied to. A run of skills (`vigor`: a stem and two prongs) stays in its order, so small skills still lead to the big one at the end.
`line` spreads skills evenly along a path. Everything else of a tree (roots, roads, rings) is its trunk, used up in order by `n` skills.
"""
import json, math, re, sys
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
DATA = HERE / 'pack/overrides/kubejs/data/kskills/puffish_skills'
RUNS = dict(
    bulwark=dict(vigor=(65, 69, 73, 77), plate=(78, 82, 86, 90), dodge=(91, 95, 99, 103), fire=(104, 107, 111, 115), hold=(116, 119, 123, 127), air=(128, 134)),
    warpath=dict(might=(135, 139, 143, 147), tempo=(148, 152, 156, 160), crit=(161, 165, 169, 173), leech=(174, 177, 181, 185), heat=(186, 189, 193, 197), shred=(198, 205)),
    deadeye=dict(draw=(206, 210, 214, 218), dmg=(219, 223, 227, 231), stalk=(232, 235, 239, 243), crit=(244, 251)),
    pathfinder=dict(speed=(252, 256, 260, 264), jump=(265, 269, 273, 277), swim=(278, 285), glide=(286, 289, 292, 295), scale=(296, 298, 302, 306)),
    foreman=dict(dig=(307, 311, 315, 319), vein=(320, 324, 328, 332), gantry=(333, 339), luck=(340, 343, 347, 351), frag=(352, 354)),
    occult=dict(spell=(355, 359, 363, 367), ward=(368, 375), cd=(376, 383), blood=(384, 387, 391, 395)),
    industry=dict(till=(396, 399, 404, 408), tinker=(409, 412, 417, 421), build=(422, 425, 429, 433), haul=(434, 441), cook=(442, 445, 449, 453)),
    wheel=dict(h11=(454, 458, 462, 466), h16=(467, 471, 475, 479), h17=(480, 484, 488, 492), h23=(493, 497, 501, 505), h29=(506, 510, 514, 518), h34=(519, 523, 527, 531), h35=(532, 536, 540, 544)))
LETTER = dict(b='bulwark', w='warpath', d='deadeye', p='pathfinder', f='foreman', o='occult', i='industry')
LOOSE = ['hollowed_1', 'hollow_sight_1', 'lens_sight_1']     # given by the Hollow, tied to nothing
num = lambda i: int(i.rsplit('_', 1)[1])

def tree_of(i):
    if i == 'awakening_1' or i in LOOSE: return 'wheel'
    if i.startswith('p_thief'): return 'pathfinder'
    if 454 <= num(i) <= 544: return 'wheel'
    if i.startswith('arc_'): return LETTER[i.split('_')[1][0 if i.split('_')[2] == 'a' else 1]]
    if i.startswith('xo_'):
        a, b = re.findall(r'(?<=_)([bwdpfoi])(?=_)', i)[:1], i
        return LETTER[a[0]] if a else 'wheel'
    return LETTER[i[0]]

class Tree:
    def __init__(self, name, skills):
        self.name, self.pos, self.links, self.ends = name, {}, [], {}
        by = {num(i): i for i in skills if not i.startswith('p_thief') and i not in LOOSE and i != 'awakening_1'}
        self.runs = {}
        for k, r in RUNS[name].items():
            take = lambda a, b: [by.pop(n) for n in range(a, b + 1)]
            self.runs[k] = take(r[0], r[1])
            if len(r) == 4: self.runs[k + '.L'], self.runs[k + '.R'] = take(r[1] + 1, r[2]), take(r[2] + 1, r[3])
        if name == 'pathfinder': self.runs['speed.R'] += ['p_thief_1', 'p_thief_2', 'p_thief_3']
        kind = lambda i: ('_root_' not in i, '_spoke_' not in i, '_travel_' not in i, '_ring_' not in i, 'arc_' not in i, num(i))
        self.trunk = sorted(by.values(), key=kind)
        self.root = 'awakening_1' if name == 'wheel' else self.trunk.pop(0)
    def put(self, i, p): self.pos[i] = p
    def line(self, what, path, start=None, end=None, closed=False):
        """what: a run, or how many trunk skills. start, end: skills already standing that the line is tied to; path runs between them."""
        ids = self.runs.pop(what) if isinstance(what, str) else [self.trunk.pop(0) for _ in range(what)]
        pts = ([self.pos[start]] if start else []) + list(path) + ([self.pos[end]] if end else [])
        n = len(ids); first = 1 if start else 0; gaps = n + first - 1 + (1 if end or closed else 0)
        if closed: pts.append(pts[0])
        for k, i in enumerate(ids): self.pos[i] = walk(pts, (k + first) / max(1, gaps))
        chain = ([start] if start else []) + ids + ([end] if end else []) + ([ids[0]] if closed else [])
        self.links += list(zip(chain, chain[1:])); return ids
    def tie(self, a, b): self.links.append((a, b))
    def near(self, p): return min(self.pos, key=lambda i: math.dist(self.pos[i], p))

def walk(pts, t):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; d = sum(seg) * t
    for (a, b), s in zip(zip(pts, pts[1:]), seg):
        if d <= s + 1e-6: return (a[0] + (b[0] - a[0]) * d / (s or 1), a[1] + (b[1] - a[1]) * d / (s or 1))
        d -= s
    return pts[-1]
def arc(cx, cy, rx, a0, a1, ry=None, n=24):
    """degrees, 0 is up, clockwise"""
    ry = ry or rx; return [(cx + rx * math.sin(math.radians(a0 + (a1 - a0) * k / n)), cy - ry * math.cos(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
flip = lambda pts: [(-x, y) for x, y in pts]
turn = lambda pts: [(x, -y) for x, y in pts]

TILT = -33      # the sword
# ---- the pictures. x to the right, y down.
SHIELD_SIDE = [(-225, -295), (-228, -40), (-218, 40), (-190, 120), (-140, 195), (-75, 255), (0, 300)]
def bulwark(t):
    """a shield with a boss and a cross of iron"""
    t.put(t.root, (0, -25)); ring = t.line(8, arc(0, -25, 62, 0, 360)[:-1], closed=True)
    for k in (0, 2, 4, 6): t.tie(t.root, ring[k])
    up = t.line(6, [(0, -295)], ring[0]); left = t.line(5, [(-228, -25)], ring[6]); right = t.line(5, [(228, -25)], ring[2])
    for m, (a, b, side) in ((flip, ('plate', 'hold', right)), (lambda p: p, ('vigor', 'dodge', left))):
        s = t.line(a, m([(-225, -295)]), up[-1]); t.line(a + '.L', m([(-228, -66)]), s[-1]); 
        t.line(a + '.R', m([(-78, -118)]), s[-1])
        s = t.line(b, m([(-218, 40), (-190, 120), (-150, 183)]), side[-1]); t.line(b + '.L', m([(-75, 255), (-30, 283)]), s[-1]); t.line(b + '.R', m([(-62, 62)]), s[-1])
    t.line('air', [(0, 300)], ring[4])
    s = t.line('fire', [(0, -435)], up[-1]); t.line('fire.L', [(-45, -420), (-78, -365), (-140, -352)], s[-1]); t.line('fire.R', [(45, -420), (78, -365), (140, -352)], s[-1])
def warpath(t):
    """a greatsword with winged guard"""
    t.put(t.root, (-210, 0)); grip = t.line(5, [(-400, 0)], t.root); p = t.line(3, [(-440, -40), (-480, 0), (-440, 40)], grip[-1], grip[-1])
    up = t.line(4, [(-210, -150)], t.root); down = t.line(4, [(-210, 150)], t.root); ridge = t.line(len(t.trunk), [(70, 0)], t.root)
    for m, guard, edge, wing in ((lambda p: p, up, 'tempo', 'might'), (turn, down, 'leech', 'heat')):
        s = t.line(edge, m([(-165, -78), (60, -78)]), guard[1]); t.line(edge + '.L', m([(300, -78)]), s[-1]); t.line(edge + '.R', m([(110, -40), (236, -40)]), s[-1])
        s = t.line(wing, m([(-120, -180), (-60, -215)]), guard[-1]); t.line(wing + '.L', m([(30, -232), (110, -200)]), s[-1]); t.line(wing + '.R', m([(-20, -165), (90, -140)]), s[-1])
    s = t.line('crit', [(290, 0)], ridge[-1]); t.line('crit.L', [(330, -44), (440, -20)], s[-1]); t.line('crit.R', [(330, 44), (440, 20)], s[-1])
    t.line('shred', [(-560, -40), (-590, 40), (-560, 130), (-610, 190)], p[1])
    a = math.radians(TILT); t.pos = {i: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for i, (x, y) in t.pos.items()}
def deadeye(t):
    """a drawn bow with an arrow on the string"""
    t.put(t.root, (-250, 0)); n = len(t.trunk) - 12
    shaft = t.line(n, [(320, 0)], t.root); up = t.line(6, [(-120, -285)], t.root); down = t.line(6, [(-120, 285)], t.root)
    for m, string, limb in ((lambda p: p, up, 'draw'), (turn, down, 'stalk')):
        grip = min(shaft, key=lambda i: abs(t.pos[i][0] - 130))
        s = t.line(limb, m([(122, -70), (75, -165)]), grip); t.line(limb + '.L', m([(20, -225), (-75, -275)]), s[-1]);  t.line(limb + '.R', m([(118, -190), (70, -250), (10, -290)]), s[-1])
    s = t.line('dmg', [(500, 0)], shaft[-1]); t.line('dmg.L', [(395, -125)], s[-1]); t.line('dmg.R', [(395, 125)], s[-1])
    t.line('crit', [(-300, -50), (-389, -50), (-317, 0), (-389, 50), (-300, 50)], t.root)
    for i, p in zip([f'd_{n}' for n in ('crit_244', 'crit_245', 'crit_246', 'crit_n_247', 'head_248', 'head_249', 'head_250', 'head_k_251')], [(-290, -38), (-340, -52), (-390, -52), (-362, -17), (-362, 18), (-390, 53), (-340, 53), (-294, 45)]): t.put(i, p)
def pathfinder(t):
    """a compass on its chain"""
    t.put(t.root, (0, 0)); R = 262
    n, e, s, w = (t.line(5, [p], t.root) for p in ((0, -R), (R, 0), (0, R), (-R, 0)))
    loop = t.line(len(t.trunk), arc(0, -R - 50, 50, 180, 540)[1:-1], n[-1], n[-1])
    x = t.line('speed', arc(0, 0, R, 0, 50)[1:], n[-1]); t.line('speed.L', arc(0, 0, R, 50, 80)[1:], x[-1]); 
    t.line('speed.R', [*arc(0, 0, 206, 46, 15), (46, -150), (50, -84)], x[-1])
    x = t.line('jump', arc(0, 0, R, 90, 140)[1:], e[-1]); t.line('jump.L', arc(0, 0, R, 140, 170)[1:], x[-1]);  t.line('jump.R', [(62, 62)], x[-1])
    x = t.line('glide', arc(0, 0, R, 180, 232)[1:], s[-1]); t.line('glide.L', arc(0, 0, R, 232, 258)[1:], x[-1]);  t.line('glide.R', [(-62, 62)], x[-1])
    x = t.line('scale', arc(0, 0, R, 270, 309)[1:], w[-1]); t.line('scale.L', arc(0, 0, R, 309, 349)[1:], x[-1]);  t.line('scale.R', [(-62, -62)], x[-1])
    t.line('swim', [(95, -345), (190, -330), (270, -262), (330, -235)], t.near((45, -310)))
def foreman(t):
    """a pickaxe, a lantern on its handle"""
    t.put(t.root, (0, 330)); k = len(t.trunk) // 2
    l = t.line(k, [(-26, 290), (-26, -140)], t.root); r = t.line(len(t.trunk), [(26, 290), (26, -140)], t.root)
    for a in range(1, k, 3): t.tie(l[a], r[a])
    for m, run, rail in ((lambda p: p, 'dig', l), (flip, 'vein', r)):
        s = t.line(run, m([(-60, -190), (-180, -190)]), rail[-1]); t.line(run + '.L', m([(-225, -215), (-325, -165), (-395, -75)]), s[-1]); t.line(run + '.R', m([(-225, -160), (-300, -112), (-345, -48)]), s[-1])
    s = t.line('luck', [(0, -195), (0, -290)], l[-1]); t.tie(s[0], r[-1]); t.line('luck.L', [(-60, -282), (-175, -250)], s[-1]); t.line('luck.R', [(60, -282), (175, -250)], s[-1])
    hook = min(l, key=lambda i: abs(t.pos[i][1] - 40)); g = t.runs['gantry']; t.runs['gantry'], t.runs['lamp'] = g[:3], g[3:]
    s = t.line('gantry', [(-165, t.pos[hook][1])], hook); y = t.pos[hook][1]; t.line('lamp', [(-207, y + 50), (-165, y + 104), (-122, y + 50)], s[-1])
    chip = min(r, key=lambda i: abs(t.pos[i][1] - 150)); t.line('frag', [(80, 190), (160, 215)], chip)
def occult(t):
    """an open eye"""
    t.put(t.root, (0, 0)); W, H = 400, 215
    a = t.line(2, [(0, -84)], t.root); b = t.line(2, [(0, 84)], t.root); k = len(t.trunk) - 8
    iris = t.line(k, arc(0, 0, 132, 0, 360)[:-1], closed=True); t.tie(a[-1], t.near((0, -132))); t.tie(b[-1], t.near((0, 132)))
    l = t.line(4, [(-W, 0)], t.near((-132, 0))); r = t.line(4, [(W, 0)], t.near((132, 0)))
    lid = [(-W, 0), (-320, -78), (-245, -135), (-175, -172), (0, -H)]
    s = t.line('spell', lid[1:4], l[-1]); t.line('spell.L', [(-90, -203), (-20, -H)], s[-1]); t.line('spell.R', [(-210, -235), (-240, -310)], s[-1])
    s = t.line('blood', flip(lid[1:4]), r[-1]); t.line('blood.L', [(90, -203), (20, -H)], s[-1]); t.line('blood.R', [(210, -235), (240, -310)], s[-1])
    t.line('ward', [*turn(lid[1:4]), (-22, H)], l[-1]); t.line('cd', [*turn(flip(lid[1:4])), (22, H)], r[-1])
def gear_outline(teeth, r0, r1, a0=0):
    pts = []; w = 360 / teeth
    for k in range(teeth):
        a = a0 + k * w
        for d, r in ((-.27, r0), (-.17, r1), (.17, r1), (.27, r0)): pts += arc(0, 0, r, a + d * w, a + d * w, n=1)[:1]
    return pts
def industry(t):
    """a big gear driving a small one"""
    t.put(t.root, (0, 0)); out = gear_outline(8, 212, 292, 22.5); at = lambda a, r: arc(0, 0, r, a, a, n=1)[0]
    hub = t.line(12, arc(0, 0, 72, 0, 360)[:-1], closed=True)
    for q, run in enumerate(('till', 'tinker', 'build', 'cook')):
        h = hub[3 * q]; t.tie(t.root, h); arm = t.line(3, [at(90 * q, 178)], h); tooth, next_tooth = out[8 * q: 8 * q + 4], out[8 * q + 4: 8 * q + 8]
        if len(t.runs[run + '.L']) == 5: next_tooth.insert(2, at(90 * q + 67.5, 292))
        s = t.line(run, tooth, arm[-1]); far = t.line(run + '.L', next_tooth, s[-1])
        for i, p in zip(s + far, tooth + next_tooth): t.put(i, p)      # one skill on every corner of a tooth
        t.line(run + '.R', [at(90 * q + a, r) for a, r in ((36, 168), (50, 128), (68, 112))], s[-1])
    t.line('haul', arc(385, 60, 62, 250, 570)[:-1], t.near((285, 60)))
def wheel(t):
    """the old wheel: seven spokes, and the teeth of an escapement"""
    t.put(t.root, (0, 0)); w = 360 / 7
    for k, run in enumerate(RUNS['wheel']):
        a = k * w; p = lambda d, r: arc(0, 0, r, a + d, a + d, n=1)[0]
        s = t.line(run, [p(0, 205)], t.root); t.line(run + '.L', [p(-8, 235), p(-w / 2 + 5, 250), p(-w / 2 + 3.5, 345)], s[-1]); t.line(run + '.R', [p(8, 235), p(w / 2 - 5, 250), p(w / 2 - 3.5, 345)], s[-1])
    for g, i in zip((1, 5), t.trunk):
        a, b = (t.near(arc(0, 0, 205, w * k, w * k, n=1)[0]) for k in (g, g + 1)); t.put(i, arc(0, 0, 178, *(w * (g + .5),) * 2, n=1)[0]); t.tie(a, i); t.tie(i, b)
    t.trunk = []
    for k, i in enumerate(LOOSE): t.put(i, arc(0, 0, 125, *(w * (1.5 + 2 * k),) * 2, n=1)[0])

ORDER = ['bulwark', 'warpath', 'deadeye', 'pathfinder', 'foreman', 'occult', 'industry', 'wheel']
def load():
    S, D = {}, {}
    for c in json.loads((DATA / 'config.json').read_text())['categories']:
        S |= json.loads((DATA / f'categories/{c}/skills.json').read_text()); D |= json.loads((DATA / f'categories/{c}/definitions.json').read_text())
    return S, D
def build(S):
    out = {}
    for name in ORDER:
        t = Tree(name, [i for i in S if tree_of(i) == name]); globals()[name](t)
        assert not t.trunk and not t.runs, (name, len(t.trunk), list(t.runs))
        t.pos = {i: (round(x), round(y)) for i, (x, y) in t.pos.items()}; out[name] = t
    assert sum(len(t.pos) for t in out.values()) == len(S); return out
def faults(pos, links, close=32, line=18):
    def away(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; k = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1))); return math.dist(p, (a[0] + k * dx, a[1] + k * dy))
    side = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    f = [f'close {math.dist(pos[a], pos[b]):.0f}: {a} {b} {pos[a]}' for a, b in combinations(pos, 2) if math.dist(pos[a], pos[b]) < close]
    f += [f'through {away(pos[q], pos[a], pos[b]):.0f}: {a}-{b} over {q}' for a, b in links for q in pos if q not in (a, b) and away(pos[q], pos[a], pos[b]) < line]
    for (a, b), (c, d) in combinations(links, 2):
        if len({a, b, c, d}) == 4:
            A, B, C, D = (pos[x] for x in (a, b, c, d))
            if side(A, B, C) * side(A, B, D) < 0 and side(C, D, A) * side(C, D, B) < 0: f.append(f'cross: {a}-{b} {c}-{d}')
    return f
# ---- the files
ABOUT = dict(
    bulwark=('Bulwark', '#c8c8c8', 'minecraft:shield', 'Armour, health and standing your ground. Levels when you take hits and heal.', 20, 7),
    warpath=('Warpath', '#e05050', 'minecraft:netherite_sword', 'Blades, blows and blood. Levels when you fight up close.', 20, 7),
    deadeye=('Deadeye', '#7fd16b', 'minecraft:bow', 'Bows, crossbows and keeping out of sight. Levels when your shots land.', 18, 6),
    pathfinder=('Pathfinder', '#5fb8e8', 'minecraft:compass', 'Running, climbing, gliding and light fingers. Levels as you travel.', 20, 7),
    foreman=('Foreman', '#e0a040', 'minecraft:iron_pickaxe', 'Digging, ore and a good lamp. Levels as you mine.', 18, 6),
    occult=('Occult', '#b060e0', 'minecraft:ender_eye', 'Spells, wards and blood. Levels with rituals, sigils, enchanting and magic.', 16, 6),
    industry=('Industry', '#e0d060', 'create:cogwheel', 'Farms, kitchens, belts and machines. Levels as you craft, smelt and harvest.', 20, 7),
    wheel=('The Hollow Wheel', '#a98fd8', 'minecraft:nether_star', 'Skills for two trades at once, and what the Hollow leaves you. Levels slowly with everything you do.', 24, 8))
def var(*ops): return {'operations': [{'type': o} if isinstance(o, str) else {'type': 'puffish_skills:test', 'data': o} for o in ops], 'fallback': 0}
def source(kind, experience, limit=None, **v):
    d = {'variables': v, 'experience': experience}
    if limit: d['anti_farming_per_' + limit[0]] = {'limit_per_' + limit[0]: limit[1], 'reset_after_seconds': 300}
    return {'type': 'puffish_skills:' + kind, 'data': d}
def stat(name, k): return source('increase_stat', [{'condition': 'ok', 'expression': f'amt * {k:.7f}'.rstrip('0')}], ok=var('get_stat', {'stat': f'minecraft.custom:minecraft.{name}'}), amt=var('get_increase_amount'))
def crafts(name, k):
    raw = {n: var('get_crafted_item_stack', 'get_item', {'item': f'#c:{t}'}) for n, t in dict(ing='ingots', nug='nuggets', blk='storage_blocks', raw='raw_materials', gem='gems').items()}
    return source('craft_item', [{'condition': 'ok', 'expression': f'(1 - min(1, ing + nug + blk + raw + gem)) * {k} / max(n, 1)'}], ok=var('get_crafted_item_stack', 'get_item', {'item': f'#kskills:crafts/{name}'}), n=var('get_crafted_item_stack', 'get_count'), **raw)
def kill(k, kind=None):
    v = dict(hp=var('get_killed_living_entity', 'get_max_health'), xp=var('get_dropped_experience')); e = f'(xp + min(hp, 200) * 0.15) * {k}'
    if kind: v['ok'] = var('get_damage_source', 'get_type', {'damage_type': kind.lstrip('!')}); e = [{'condition': 'ok < 1' if kind[0] == '!' else 'ok > 0', 'expression': e}]
    return source('kill_entity', e, ('chunk', 15), **v)
def hit(k, kind):
    return source('deal_damage', [{'condition': 'ok < 1' if kind[0] == '!' else 'ok > 0', 'expression': f'min(dmg, 20) * {k}'}], ('entity', 20), dmg=var('get_dealt_damage'), ok=var('get_damage_source', 'get_type', {'damage_type': kind.lstrip('!')}))
def mine(ore, hard): return source('mine_block', [{'condition': 'hard > 0', 'expression': f'min(hard, 5) * {hard}'}, {'condition': 'ore > 0', 'expression': str(ore)}], hard=var('get_mined_block_state', 'get_block', 'get_hardness'), ore=var('get_mined_block_state', 'get_block', {'block': '#c:ores'}))
ROADS = dict(walk_one_cm=.0002, sprint_one_cm=.0004, swim_one_cm=.0006, climb_one_cm=.002, aviate_one_cm=.0001, jump=.05)
ARROW = '#minecraft:is_projectile'
def smelt(k): return source('smelt_item', f'n * {k}', n=var('get_smelted_item_stack', 'get_count'))
EARNS = dict(
    bulwark=lambda: [source('take_damage', 'min(dmg, 12) * 1.6', dmg=var('get_taken_damage')), source('heal', 'min(amt, 6) * 0.8', amt=var('get_heal_amount')), kill(.3)],
    warpath=lambda: [kill(1, '!' + ARROW), hit(.4, '!' + ARROW)], deadeye=lambda: [kill(1.5, ARROW), hit(.7, ARROW)],
    pathfinder=lambda: [stat(n, round(k * 1.5, 5)) for n, k in ROADS.items()], foreman=lambda: [mine(4, .2)],
    occult=lambda: [source('enchant_item', 'lv * 6', lv=var('get_levels')), crafts('occult', 2), kill(.4)] + [{'type': 'puffish_skills:criterion', 'data': {'criterion': {'trigger': f'neovitae:{n}'}, 'experience': e}} for n, e in (('ritual_activated', '25'), ('imperfect_ritual_activated', '10'), ('catalyst_transmute', '5'), ('blood_mending_crafted', '12'))],
    industry=lambda: [crafts('industry', 1), smelt(.4), source('fish_item', '4'), source('mine_block', [{'condition': 'crop > 0', 'expression': '0.25'}], crop=var('get_mined_block_state', 'get_block', {'block': '#minecraft:crops'}))],
    wheel=lambda: [kill(.35), mine(1, .05), smelt(.08)] + [stat(n, round(k * .35, 6)) for n, k in ROADS.items()] + [source('enchant_item', 'lv', lv=var('get_levels'))])
LEVELS = 40     # a tree costs 95 to 150 points, so nobody gets all of one: about three are a third full by the time the old tree was done
def write(S, D, T):
    import shutil
    dump = lambda p, o: (p.parent.mkdir(parents=True, exist_ok=True), p.write_text(json.dumps(o, indent='\t', ensure_ascii=False)))
    shutil.rmtree(DATA / 'categories'); dump(DATA / 'config.json', {'version': 3, 'categories': ORDER})
    for n, t in T.items():
        title, colour, icon, text, base, step = ABOUT[n]; xs, ys = zip(*t.pos.values()); d = DATA / 'categories' / n; h = max(ys) - min(ys) + 64
        skills = {}
        for i in S:
            if i in t.pos:
                s = {k: v for k, v in S[i].items() if k != 'root'}; s['x'], s['y'] = t.pos[i]
                if i == t.root: s['root'] = True
                skills[i] = s
        used = {s['definition'] for s in skills.values()}
        dump(d / 'skills.json', skills); dump(d / 'definitions.json', {k: v for k, v in D.items() if k in used}); dump(d / 'connections.json', {'normal': {'bidirectional': [list(l) for l in t.links]}})
        dump(d / 'experience.json', {'level_limit': LEVELS, 'experience_per_level': {'type': 'expression', 'data': {'expression': f'{base} + level * {step}'}}, 'sources': EARNS[n]()})
        dump(d / 'category.json', {'title': {'text': title, 'color': colour, 'bold': True}, 'description': {'text': text, 'color': 'gray'}, 'icon': {'type': 'item', 'data': {'item': icon}},
            'background': {'texture': f'gearwrights:textures/gui/skills/{n}.png', 'width': round(h * 2.4), 'height': h, 'position': 'fill_height'},
            'colors': {'connections': {k: {'fill': f, 'stroke': '#000000'} for k, f in dict(locked='#4a4a4a', available='#a8a8a8', affordable='#ffffff', unlocked=colour, excluded='#6b1010').items()}, 'points': {'fill': colour, 'stroke': '#000000'}},
            'unlocked_by_default': True, 'starting_points': 1})
if __name__ == '__main__':
    S, D = load(); T = build(S); bad = 0
    for n, t in T.items():
        f = faults(t.pos, t.links); bad += len(f); xs, ys = zip(*t.pos.values())
        print(f'{n}: {len(t.pos)} skills, cost {sum(D[S[i]["definition"]]["cost"] for i in t.pos)}, {min(xs)}..{max(xs)} by {min(ys)}..{max(ys)}, {len(f)} faults'); print(''.join(f'   {x}\n' for x in f), end='')
    if 'write' in sys.argv: assert not bad; write(S, D, T)
