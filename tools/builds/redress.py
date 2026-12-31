#!/usr/bin/env python3
"""Gives the Guild's rooms, the mineshafts and the concrete pads a thought-out palette in place of a random mix.

Every block of the old mix gets a job from where it sits, and the job decides the material:
  wall     dark at the foot, lighter towards the top, in ragged clumps (3 to 5 calm blocks close in colour; ramps from palette.py)
  pier     steel uprights at even distances, always beside a doorway; capital and foot in their own block
  service  plating only on the stretch of wall that carries pipes, pumps or furnaces
  floor    a dark border along the walls, a calm field, a tread-plate walkway from doorway to doorway
  ceiling  beams from pier to pier
  cornice  upside-down stairs under the ceiling, only where 3 blocks stay clear below (a player is 1.8 high)
  wear     cracked blocks or bare rebar, in clumps, never single dots
Furniture, machines, chests, signs, jigsaws and openings are not touched.

usage: redress.py [dying_world structure folder]     rerunning changes nothing: a marked file is skipped"""
import glob, math, os, re, sys, zlib
sys.dont_write_bytecode = True
import nbtio
from nbtio import Int, List
M, R, C = 'minecraft:', 'rustandrebar:', 'create:'
SIDES = {'north': (0, 0, -1), 'south': (0, 0, 1), 'west': (-1, 0, 0), 'east': (1, 0, 0)}
AIR = {M + 'air', M + 'cave_air'}
MACHINE = re.compile(r'(fluid_pipe|mechanical_pump|encased_cogwheel|rusted_casing|gas_cylinders|blast_furnace|:furnace|brewing_stand|sign_high_voltage)$')
SMALL = re.compile(r'(jigsaw|water|:tar|scaffolding|chest|barrel|crate|drum|pipe|pump|cogwheel|cylinders|bed|candle|lantern|lamp|bulb|batten|sign|chain|bars|cobweb|carpet|rail|track|ladder|girder|beam|grate|slab|stairs|'
                   r'pallet|puddle|skull|pot|stand|cauldron|lectern|table|vault|spawner|wall$|fence|doors?$|torch|anvil|grindstone|bundle|cage|floodlight|window|hook|sand)')

THEMES = {
    'proving': dict(mix=[M+x for x in ('tuff_bricks', 'polished_tuff', 'chiseled_tuff', 'tuff_tiles', 'weathered_cut_copper', 'oxidized_cut_copper', 'weathered_copper_grate')] + [R+x for x in ('salvaged_steel_block', 'tread_plate', 'rusted_plating', 'riveted_rusted_plating', 'sooty_brick')],
        wall=[M+'polished_deepslate', C+'cut_deepslate_bricks', C+'cut_tuff_bricks', M+'tuff_bricks', M+'polished_tuff'], top=M+'weathered_cut_copper',
        wear={C+'cut_tuff_bricks': C+'small_tuff_bricks', M+'tuff_bricks': C+'small_tuff_bricks'},
        pier=R+'salvaged_steel_block', foot=R+'riveted_rusted_plating', cap=R+'riveted_rusted_plating', service=R+'riveted_rusted_plating',
        border=M+'deepslate_tiles', field=C+'polished_cut_deepslate', worn=C+'cut_deepslate', walk=R+'tread_plate', ceil=M+'deepslate_tiles', beam=R+'salvaged_steel_block', cornice=M+'tuff_brick_stairs'),
    'hollow': dict(mix=[M+x for x in ('deepslate_tiles', 'deepslate_bricks', 'polished_deepslate', 'polished_andesite', 'cracked_deepslate_tiles', 'cracked_deepslate_bricks', 'stone_bricks', 'cracked_stone_bricks', 'cobbled_deepslate')] + [R+x for x in ('salvaged_steel_block', 'tread_plate', 'rusted_plating', 'riveted_rusted_plating', 'sooty_brick')],
        wall=[M+'polished_blackstone_bricks', M+'deepslate_tiles', M+'deepslate_bricks', C+'cut_deepslate_bricks', M+'deepslate_bricks', M+'deepslate_tiles', M+'polished_blackstone_bricks'], top=M+'polished_blackstone',  # the light band is at eye level; the hall fades into the dark above
        wear={M+'deepslate_tiles': M+'cracked_deepslate_tiles', M+'deepslate_bricks': M+'cracked_deepslate_bricks'},
        pier=M+'polished_deepslate', foot=M+'chiseled_deepslate', cap=M+'chiseled_deepslate', service=R+'riveted_rusted_plating',
        border=M+'polished_blackstone_bricks', field=M+'deepslate_tiles', worn=M+'cracked_deepslate_tiles', walk=M+'polished_deepslate', ceil=M+'deepslate_tiles', beam=M+'polished_blackstone_bricks', cornice=M+'deepslate_brick_stairs'),
    'sunken': dict(mix=[M+x for x in ('dark_prismarine', 'prismarine_bricks', 'prismarine')] + [R+x for x in ('industrial_blue_plating', 'tread_plate')],
        wall=[M+'dark_prismarine', M+'dark_prismarine', M+'prismarine_bricks', M+'prismarine_bricks', M+'prismarine'], top=M+'dark_prismarine', wear={M+'prismarine_bricks': M+'prismarine'},
        pier=R+'industrial_blue_plating', foot=R+'industrial_blue_plating', cap=R+'industrial_blue_plating', service=R+'industrial_blue_plating',
        border=M+'dark_prismarine', field=M+'prismarine_bricks', worn=M+'prismarine', walk=R+'tread_plate', ceil=M+'dark_prismarine', beam=R+'industrial_blue_plating', cornice=M+'dark_prismarine_stairs'),
    'mineshaft': dict(mix=[R+x for x in ('rebar_concrete', 'weathered_concrete', 'sooty_brick', 'rusted_plating', 'tread_plate', 'hazard_plating')],
        wall=[M+'gray_terracotta', M+'gray_terracotta', R+'breeze_block', R+'weathered_concrete', R+'weathered_concrete'], top=R+'weathered_concrete', wear={R+'breeze_block': R+'rebar_concrete', R+'weathered_concrete': R+'rebar_concrete'},
        pier=R+'salvaged_steel_block', foot=R+'riveted_rusted_plating', cap=R+'riveted_rusted_plating', service=R+'riveted_rusted_plating', kick=R+'riveted_rusted_plating',
        border=M+'gray_terracotta', field=R+'weathered_concrete', worn=R+'rebar_concrete', walk=R+'tread_plate', ceil=R+'weathered_concrete', beam=R+'salvaged_steel_block', cornice=None),
}

def noise(seed, x, y, z, size):
    """smooth 0..1 noise in clumps of about `size` blocks"""
    def h(i, j, k): return (zlib.crc32(f'{seed}/{i}/{j}/{k}'.encode()) & 0xffff) / 0xffff
    x, y, z = x / size, y / size, z / size; i, j, k = math.floor(x), math.floor(y), math.floor(z); s = lambda t: t * t * (3 - 2 * t); a, b, c = s(x - i), s(y - j), s(z - k)
    l = lambda p, q, t: p + (q - p) * t
    return l(l(l(h(i, j, k), h(i+1, j, k), a), l(h(i, j+1, k), h(i+1, j+1, k), a), b), l(l(h(i, j, k+1), h(i+1, j, k+1), a), l(h(i, j+1, k+1), h(i+1, j+1, k+1), a), b), c)

class Room:
    def __init__(self, n, theme, seed):
        self.n, self.t, self.seed = n, THEMES[theme], seed; self.mix = set(self.t['mix']); self.X, self.Y, self.Z = map(int, n['size'])
        self.g = {tuple(map(int, b['pos'])): [n['palette'][b['state']], b.get('nbt')] for b in n['blocks']}
        self.new = {}
    def name(self, p): e = self.g.get(p); return e[0]['Name'] if e else None
    def shell(self, p): return self.name(p) in self.mix
    def open(self, p):
        """a cell of the room: air, water or furniture"""
        n = self.name(p); return n is not None and n not in self.mix and (n in AIR or bool(SMALL.search(n)))
    def step(self, p, d): return p[0] + d[0], p[1] + d[1], p[2] + d[2]
    def span(self, q):
        """lowest and highest open layer above and below the open cell q"""
        x, y, z = q; a = b = y
        while self.open((x, a - 1, z)): a -= 1
        while self.open((x, b + 1, z)): b += 1
        return a, b
    def put(self, p, name, props=None): self.new[p] = {'Name': name, **({'Properties': props} if props else {})}
    def full(self, name):
        return {'axis': 'y'} if name == R + 'salvaged_steel_block' else None

    def walls(self):
        self.wall = {}
        for p in self.g:
            if not self.shell(p): continue
            ns = [d for d in SIDES if self.open(self.step(p, SIDES[d]))]
            if ns: self.wall[p] = ns
    def pier(self, p, d):
        """is this upright of the wall a pier? along: the axis the wall runs on"""
        ax = 0 if d in ('north', 'south') else 2; n = (self.X, self.Y, self.Z)[ax]; i = p[ax]
        def edge(j):  # the wall ends here: a doorway
            q = list(p); q[ax] = j; return 0 <= j < n and self.open(tuple(q))
        if edge(i - 1) or edge(i + 1): return True
        if edge(i - 2) or edge(i + 2): return False
        inner = self.step(p, SIDES[d])
        if any(self.name((inner[0], y, inner[2])) == R + 'rusted_girder' for y in range(p[1] - 1, p[1] + 2)): return True
        if self.t is THEMES['mineshaft']: return False  # there the girders decide
        return abs(2 * i - (n - 1)) % 8 in (4, 5)
    def service(self, p, d):
        """does this stretch of wall carry machinery?"""
        ax = 0 if d in ('north', 'south') else 2; q = self.step(p, SIDES[d])
        for i in range(-1, 2):
            for y in range(-2, 3):
                c = list(q); c[ax] += i; c[1] += y
                if MACHINE.search(self.name(tuple(c)) or '-'): return True
        return False

    def run(self):
        t = self.t; self.walls(); X, Y, Z = self.X, self.Y, self.Z
        doors = [(p, e[0]['Properties']['orientation'].split('_')[0]) for p, e in self.g.items() if e[0]['Name'] == M + 'jigsaw' and e[0].get('Properties', {}).get('orientation', '').split('_')[0] in SIDES]
        tracks = [p for p in self.g if self.name(p) == C + 'track']; axis = 2 if tracks and len({p[0] for p in tracks}) == 1 else 0
        cx, cz = X // 2, Z // 2
        walk = set()
        for (x, y, z), f in doors:
            d = SIDES[f]; k = 0; a, b = x, z
            while 0 <= a < X and 0 <= b < Z and k < max(X, Z):  # from the doorway to the middle of the room
                for w in (-1, 0, 1): walk.add((a + (w if d[0] == 0 else 0), b + (w if d[2] == 0 else 0)))
                if (d[0] and a == cx) or (d[2] and b == cz): break
                a -= d[0]; b -= d[2]; k += 1
        for p in list(self.g):
            if not self.shell(p): continue
            x, y, z = p; up, dn = self.open((x, y + 1, z)), self.open((x, y - 1, z)); ns = self.wall.get(p, [])
            damp = noise(self.seed, x, y, z, 2.6); clump = noise(self.seed + 'w', x, y, z, 2.2)
            if len(ns) >= 3 and not (up and y == 0):      # a free-standing column
                a, b = self.span(self.step(p, SIDES[ns[0]])); self.put(p, t['foot'] if y == a else t['cap'] if y == b else t['pier'], self.full(t['foot'] if y == a else t['cap'] if y == b else t['pier'])); continue
            if up and not dn and not (ns and y > 1 and not self.floorlike(p)):
                near = any(self.g.get(q) and not self.open(q) for q in ((x+1, y+1, z), (x-1, y+1, z), (x, y+1, z+1), (x, y+1, z-1)))
                if tracks:
                    off = abs((x if axis == 2 else z) - tracks[0][0 if axis == 2 else 2])
                    if off == 2: self.put(p, R + 'hazard_plating'); continue
                    if off < 2: self.put(p, t['walk']); continue
                ring = min(X, Z) >= 25 and max(abs(x - cx), abs(z - cz)) in (6, 11)   # a great hall: rings round what stands in the middle
                b = t['walk'] if (ring or (x, z) in walk) and not tracks else t['border'] if near else t['worn'] if clump > .7 else t['field']
                self.put(p, b, self.full(b)); continue
            if dn and not ns:
                beam = self.beam(p); b = t['beam'] if beam else t['wear'].get(t['ceil'], t['ceil']) if clump > .74 else t['ceil']
                self.put(p, b, {'axis': beam} if b == R + 'salvaged_steel_block' else None); continue
            if ns:
                d = ns[0]; a, b = self.span(self.step(p, SIDES[d])); h = max(1, b - a)
                if self.pier(p, d): k = t['foot'] if y == a else t['cap'] if y == b else t['pier']
                elif y == a and t.get('kick'): k = t['kick']
                elif self.service(p, d) and y <= a + 3: k = t['service']
                elif y >= b and h >= 3: k = t['top']
                else:
                    w = t['wall']; f = (y - a) / h * (len(w) - 1) + (damp - .5) * 1.7; k = w[max(0, min(len(w) - 1, round(f)))]
                    if clump > .72: k = t['wear'].get(k, k)
                self.put(p, k, self.full(k)); continue
            self.put(p, t['ceil'] if y > Y // 2 else t['border'])  # never seen: corners and backs
        if t['cornice']: self.cornice()
        return self
    def floorlike(self, p):
        """open above, and the room's floor lies at this height"""
        return self.span((p[0], p[1] + 1, p[2]))[0] == p[1] + 1 and p[1] <= 1 or p[1] == 0
    def beam(self, p):
        """ceiling beams join the piers of the two longer walls"""
        long = 0 if self.X > self.Z else 2; n = self.X if long == 0 else self.Z; i = p[long]
        if self.t is THEMES['mineshaft']: return None
        return ('z' if long == 0 else 'x') if abs(2 * i - (n - 1)) % 8 in (4, 5) else None
    def cornice(self):
        cells = []
        for p in self.g:
            if self.name(p) not in AIR and self.name(p) != M + 'water': continue
            x, y, z = p
            if not self.shell((x, y + 1, z)): continue
            a, b = self.span(p)
            if b - a < 3: continue   # under 4 blocks high the ceiling stays plain
            at = [d for d in SIDES if self.shell(self.step(p, SIDES[d]))]
            if not at or len(at) > 2 or at in (['north', 'south'], ['west', 'east']): continue
            cells.append((p, at))
        LEFT = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}
        for p, at in cells:
            f, shape = at[0], 'straight'
            if len(at) == 2: shape = 'inner_left' if LEFT[f] == at[1] else 'inner_right'
            self.put(p, self.t['cornice'], {'facing': f, 'half': 'top', 'shape': shape, 'waterlogged': 'true' if self.name(p) == M + 'water' else 'false'})
    def save(self):
        for p, s in self.new.items(): self.g[p] = [s, None if self.name(p) != s['Name'] else self.g[p][1]]
        return pack(self.n, self.g)

def pack(n, g, size=None):
    keys, pal, blocks = {}, [], []
    for p, (s, t) in sorted(g.items(), key=lambda e: (e[0][1], e[0][2], e[0][0])):
        k = (s['Name'], tuple(sorted((a, str(b)) for a, b in s.get('Properties', {}).items())))
        if k not in keys: keys[k] = len(pal); pal.append({'Name': k[0], **({'Properties': dict(k[1])} if k[1] else {})})
        b = {'pos': List([Int(v) for v in p], 3), 'state': Int(keys[k])}
        if t is not None: b['nbt'] = t
        blocks.append(b)
    n = dict(n); n['palette'] = List(pal, 10); n['blocks'] = List(blocks, 10); n.pop('palettes', None)
    if size: n['size'] = List([Int(v) for v in size], 3)
    return n

def pad(n, seed):
    """a concrete pad: one poured slab. It breaks up from the edges inwards: concrete, bare rebar, then dirt"""
    g = {tuple(map(int, b['pos'])): [n['palette'][b['state']], b.get('nbt')] for b in n['blocks']}; X, _, Z = n['size']
    old = {R+'rebar_concrete', R+'weathered_concrete', R+'tread_plate', R+'hazard_plating', R+'riveted_rusted_plating', M+'coarse_dirt', M+'andesite', M+'mossy_cobblestone'}
    for (x, y, z), e in g.items():
        if y or e[0]['Name'] not in old: continue
        edge = min(x, z, X - 1 - x, Z - 1 - z); v = noise(seed, x, 0, z, 2.4) - edge * .22
        b = M+'coarse_dirt' if v > .62 else R+'rebar_concrete' if v > .42 else R+'weathered_concrete'
        if edge >= 2 and abs(x - X // 2) <= 1 and z >= Z // 2 - 1: b = R+'tread_plate' if v < .3 else b   # the way in to the shelter
        g[(x, y, z)] = [{'Name': b}, None]
    return pack(n, g)

HAND = {'headframe', 'marker'}   # drawn by huts.py
if __name__ == '__main__':
    D = os.path.expanduser(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../pack/overrides/kubejs/data/dying_world/structure'); done = 0
    for g, theme in (('station/proving', 'proving'), ('station/hollow', 'hollow'), ('station/sunken', 'sunken'), ('mineshaft', 'mineshaft'), ('concrete_pad', None)):
        for f in sorted(glob.glob(f'{D}/{g}/*.nbt')):
            k = os.path.basename(f)[:-4]; n = nbtio.load(f)
            if k in HAND or n.get('gh_redressed'): continue
            m = Room(n, theme, k).run().save() if theme else pad(n, k)
            m['gh_redressed'] = nbtio.Byte(1); nbtio.save(f, m); done += 1
    print(done, 'pieces redressed')
