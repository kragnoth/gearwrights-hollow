#!/usr/bin/env python3
"""Can a player (0.6 x 1.8, step 0.6) walk through the Guild rooms and mineshaft pieces? Every opening to every other one, to each door and chest, and up whole shafts from the hall below to the hut on top.
walk_rooms.py <walk program> <shapes.txt> <data folder> [-v]"""
import collections, glob, json, os, re, struct, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbtio
A = [a for a in sys.argv[1:] if a[0] != '-']; PROG, SHAPES, DATA = A; VERB = '-v' in sys.argv; AIR = 'minecraft:air'; M = 3
D = {'n': (0, -1), 's': (0, 1), 'w': (-1, 0), 'e': (1, 0)}
THING = re.compile(r'(:chest|trapped_chest|barrel|crafting_table|lectern|smoker|furnace|loom|stonecutter|cauldron|brewing_stand|grindstone|smithing_table|vault|trial_spawner|:spawner)$')
DEF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(SHAPES)), 'defaults.json')))
def full(t):
    """a state with the properties it leaves out"""
    n, _, p = t.partition('['); d = DEF.get(n, n)
    if '[' not in d: return n
    q = dict(k.split('=') for k in d[d.index('[') + 1:-1].split(',')); q.update(k.split('=') for k in p[:-1].split(',') if k)
    return n + '[' + ','.join(f'{k}={v}' for k, v in sorted(q.items())) + ']'
def text(s): return s['Name'] + ('[' + ','.join(f'{k}={v}' for k, v in sorted(s['Properties'].items())) + ']' if s.get('Properties') else '')
def load(name):
    n = nbtio.load(f'{DATA}/dying_world/structure/{name}.nbt'); g = {}; j = []
    for b in n['blocks']:
        s = n['palette'][b['state']]; p = tuple(b['pos']); t = b.get('nbt')
        if s['Name'] == 'minecraft:jigsaw': j.append((p, s['Properties']['orientation'][0], t['name'].split(':')[1])); g[p] = full(t['final_state'])
        elif s['Name'] != 'minecraft:structure_void': g[p] = full(text(s))
    return g, j
def stack(names):
    G, J = load(names[0]); at = next(p for p, o, k in J if o == 'u'); out = [x for x in J if x[1] != 'u']
    for i, n in enumerate(names[1:]):
        g, j = load(n); dn = next(p for p, o, k in j if o == 'd'); off = [at[0] - dn[0], at[1] + 1 - dn[1], at[2] - dn[2]]; mv = lambda p: tuple(p[k] + off[k] for k in range(3))
        for p, s in g.items(): G[mv(p)] = s
        out += [(mv(p), o, k) for p, o, k in j if o not in 'ud']; up = next((p for p, o, k in j if o == 'u'), None); at = mv(up) if up else None; base = off[1]
    return G, out, base
def run(job):
    label, names = job; base = None
    if len(names) == 1: g, J = load(names[0])
    else: g, J, base = stack(names); base += -3 if 'head_' in names[-1] else 0  # a mine head stands on the ground, a hut three blocks in it
    lo = [min(p[i] for p in g) for i in range(3)]; hi = [max(p[i] for p in g) for i in range(3)]; nm = lambda p: g.get(p, AIR).split('[')[0]
    for p in list(g):
        if re.search('(door|gate)$', nm(p)) and 'iron_door' not in nm(p): g[p] = g[p].replace('open=false', 'open=true')
    W, H, Z = hi[0] - lo[0] + 1 + 2 * M, hi[1] - lo[1] + 5, hi[2] - lo[2] + 1 + 2 * M; pal = {}; body = bytearray()
    for y in range(H):
        for z in range(Z):
            for x in range(W):
                p = (x - M + lo[0], y + lo[1], z - M + lo[2]); inside = all(lo[i] <= p[i] <= hi[i] for i in (0, 2))
                # round a hut the ground goes on; round a room there is rock
                solid = p[1] <= base + 3 if base is not None else True
                if inside and p not in g and base is not None and solid: inside = False
                body += struct.pack('>H', pal.setdefault(g.get(p, AIR) if inside else 'minecraft:stone' if solid else AIR, len(pal)))
    bad = []; res = []
    sides = [x for x in J if x[1] in D] or [None]
    with tempfile.TemporaryDirectory() as t:
        open(t + '/v', 'wb').write(f'{lo[0] - M} {lo[1]} {lo[2] - M} {W} {H} {Z}\n\n'.encode() + ('\t'.join(pal) + '\n').encode() + body)
        def walk(s):
            for dy in (0, 1, -1, 2, .5):
                open(t + '/j', 'w').write(f'vox {t}/v\nshapes {SHAPES}\nstart {s[0] + .5} {s[1] + dy} {s[2] + .5}\n'); o = subprocess.run([PROG, t + '/j'], capture_output=True, text=True)
                if 'startblocked' not in o.stdout: break
            else: return None
            for l in sorted(set(o.stderr.splitlines())): bad.append(('NO SHAPE', l[9:]))
            r = collections.defaultdict(list)
            for l in o.stdout.splitlines(): r[l.split(' ')[0]].append(l.split(' ')[1:])
            return r
        near = lambda cells, p, up=2: any((p[0], p[1] + k, p[2]) in cells for k in range(-3, up + 1))
        if sides == [None]:
            fl = [p for p in g if p[1] <= hi[1] - 2 and nm(p) != AIR and nm((p[0], p[1] + 1, p[2])) == AIR and nm((p[0], p[1] + 2, p[2])) == AIR]; fl.sort(key=lambda p: (p[1], abs(p[0] - (lo[0] + hi[0]) / 2) + abs(p[2] - (lo[2] + hi[2]) / 2)))
            sides = [((p[0], p[1] + 1, p[2]), 'x', 'floor') for p in fl[:1]]
        allc = set()
        for s in sides:
            r = walk(s[0])
            if r is None: bad.append(('OPENING BLOCKED', s[0], s[2])); continue
            cells = {tuple(map(int, c[:3])): int(c[3]) for c in r['cell']}; allc |= set(cells); res.append(len(cells))
            for q in sides:
                if q is not s and not near(cells, q[0]): bad.append(('NO WAY', s[0], 'to', q[0]))
            trap = [k for k, v in cells.items() if not v & 2]
            if len(trap) > 6: bad.append(('NO WAY BACK', trap[0], len(trap)))
            for x, y, z, h, *b in r['low']:
                p = (int(x), int(y), int(z)); e = ('LOW OVER STAIRS', p, float(h))
                if float(h) < 2.25 and e not in bad: bad.append(e)
            if base is not None:
                top = [c for c in cells if c[1] >= base + 4 and (c[0] <= lo[0] or c[0] >= hi[0] or c[2] <= lo[2] or c[2] >= hi[2])]
                if not top: bad.append(('CANNOT LEAVE THE TOP', 'highest', max(c[1] for c in cells), 'ground', base + 4))
    import math
    for p in g:
        k = nm(p)
        if k.endswith('_door') and 'half=lower' in g[p] and p not in allc: bad.append(('DOOR', p, k))
        if THING.search(k) and not any(math.dist((c[0], c[2]), (p[0], p[2])) <= 3 and -3 <= c[1] - p[1] <= 2 for c in allc): bad.append(('THING', p, k))
    return label, bad, max(res or [0])
def names():
    B = f'{DATA}/dying_world/structure/'
    for d in ('station/proving', 'station/hollow', 'station/sunken', 'mineshaft'):
        for f in sorted(glob.glob(B + d + '/*.nbt')):
            n = f[len(B):-4]
            if not re.search(r'cap$|_boxes$|headframe|marker|/shaft_', n): yield n, [n]
    P, H, S = 'station/proving/', 'station/hollow/', 'mineshaft/shaft_'
    yield 'WHOLE proving hub to hut', [P + x for x in ('hub', 'shaft_1', 'shaft_2', 'shaft_3', 'headframe')]
    yield 'WHOLE hollow arena to hut', [H + x for x in ('arena', 'shaft_1', 'shaft_2', 'marker')]
    for h in ('head_1', 'head_2'):
        for c in ('cap_16', 'cap_8', 'cap_4'): yield f'WHOLE mineshaft {c} to {h}', [S + x for x in (c, 'branch_esw', 'plain_1', 'plain_2', 'upper_a1', 'upper_b1', 'upper_a2', 'upper_b2', 'collar_1', h)]
if __name__ == '__main__':
    c = collections.Counter()
    with ProcessPoolExecutor(3) as ex:
        for n, bad, cells in ex.map(run, list(names())):
            c['pieces'] += 1; c['with a fault'] += bool(bad); c.update(b[0] for b in bad)
            if VERB and bad: print(n, cells, *('\n    ' + ' '.join(map(str, b)) for b in bad[:8]))
    print(dict(c))
