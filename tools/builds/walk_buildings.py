#!/usr/bin/env python3
"""Can a player (0.6 x 1.8, step 0.6) walk through every village building? Runs walk.cpp (from the engine hall's tools) over each template on flat ground, from the road gate, all doors open.
buildings.py <walk program> <shapes.txt> <data folder>... [-v] [-only=text]     later folders win; shapes.txt holds the game's own collision boxes"""
import sys, os, glob, re, math, collections, subprocess, tempfile, struct, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbtio
def state(t):
    n, _, p = t.partition('['); s = {'Name': n}
    if p: s['Properties'] = dict(kv.split('=') for kv in p[:-1].split(','))
    return s
def text(s): return s['Name'] + ('[' + ','.join(f'{k}={v}' for k, v in sorted(s['Properties'].items())) + ']' if s.get('Properties') else '')
from concurrent.futures import ProcessPoolExecutor
A = [a for a in sys.argv[1:] if a[0] != '-']; PROG, SHAPES, DATA = A[0], A[1], A[2:]; VERB = '-v' in sys.argv
ONLY = next((a[6:] for a in sys.argv if a.startswith('-only=')), '')
THING = re.compile(r'(_bed|:chest|trapped_chest|barrel|crafting_table|lectern|smoker|:furnace|blast_furnace|loom|stonecutter|composter|cauldron|brewing_stand|grindstone|smithing_table|fletching_table|cartography_table|bell|waystone)$')
DIR = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
M = 4; AIR = 'minecraft:air'

DEF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(SHAPES)), 'defaults.json')))
def full(t):
    """a state with the properties it leaves out"""
    n, _, p = t.partition('['); d = DEF.get(n, n)
    if '[' not in d: return n
    q = dict(k.split('=') for k in d[d.index('[') + 1:-1].split(',')); q.update(k.split('=') for k in p[:-1].split(',') if k)
    return n + '[' + ','.join(f'{k}={v}' for k, v in sorted(q.items())) + ']'

def check(job):
    rel, path = job; n = nbtio.load(path); X, Y, Z = n['size']; g = {}; start = None
    for b in n['blocks']:
        s, t = n['palette'][b['state']], b.get('nbt')
        if s['Name'] == 'minecraft:jigsaw':
            if t['name'] == 'minecraft:building_entrance': start = tuple(b['pos'])
            s = state(t['final_state'])
        if s['Name'] == 'minecraft:structure_void': continue
        g[tuple(b['pos'])] = full(text(s))
    if start is None: return None
    name = lambda p: g.get(p, AIR).split('[')[0]
    for p, s in list(g.items()):
        k = name(p)
        if k.endswith(('_door', 'fence_gate')) and k != 'minecraft:iron_door' or k.endswith('trapdoor') and ('ladder' in name((p[0], p[1] - 1, p[2])) or 'ladder' in name(p)): g[p] = s.replace('open=false', 'open=true')
    ground = start[1] - 1; W, H, D = X + 2 * M, Y + 3, Z + 2 * M; pal = {}; body = bytearray()
    for y in range(H):
        for z in range(D):
            for x in range(W):
                p = (x - M, y, z - M); inside = 0 <= p[0] < X and 0 <= p[2] < Z
                body += struct.pack('>H', pal.setdefault(g.get(p, AIR) if inside else ('minecraft:stone' if y <= ground else AIR), len(pal)))
    with tempfile.TemporaryDirectory() as t:
        open(t + '/v', 'wb').write(f'{-M} 0 {-M} {W} {H} {D}\n\n'.encode() + ('\t'.join(pal) + '\n').encode() + body)
        open(t + '/j', 'w').write(f'vox {t}/v\nshapes {SHAPES}\nstart {start[0] + .5} {start[1]} {start[2] + .5}\nbox all 0 {ground} 0 {X - 1} {Y - 1} {Z - 1}\n')
        o = subprocess.run([PROG, t + '/j'], capture_output=True, text=True)
    r = collections.defaultdict(list)
    for l in o.stdout.splitlines(): k = l.split(' '); r[k[0]].append(k[1:])
    cells = {tuple(map(int, c[:3])): int(c[3]) for c in r['cell']}; bad = []; c = collections.Counter()
    if o.stderr: bad.append(('NO SHAPE', o.stderr.strip()[:200]))
    if r['startblocked']: bad.append(('GATE BLOCKED', start))
    solid = lambda p: p in g and re.search(r'(planks|bricks|_log|_wood|stone|terracotta|sandstone|deepslate|tiles|_slab|_stairs|copper|mud|tuff|andesite|granite|diorite|concrete|dirt|hay_block|wool|snow_block|packed_ice|brick)$', name(p))
    roofed = lambda x, y, z: any(solid((x, k, z)) for k in range(y + 2, Y))
    for p, s in g.items():
        k = name(p)
        if k.endswith('_door') and 'half=lower' in s:
            c['doors'] += 1
            if p not in cells: bad.append(('DOOR', p, k))
        elif THING.search(k) and not ('part=foot' in s and k.endswith('_bed')):
            c['things'] += 1
            if not any(math.hypot(x - p[0], z - p[2]) <= 2.3 and -3 <= y - p[1] <= 2 for x, y, z in cells): bad.append(('THING', p, k))
        elif k.endswith('ladder'):
            c['ladder'] += 1
            if p not in cells: bad.append(('LADDER', p, k))
    for x, y, z, h, *b in r['low']:
        p = (int(x), int(y), int(z)); f = re.search('facing=(\\w+)', g.get(p, '')); 
        if not f: continue
        a, d = DIR[f[1]]; up, dn = (p[0] + a, p[1] + 1, p[2] + d), (p[0] - a, p[1] - 1, p[2] - d)
        if not any(solid((q[0], p[1] + k, q[1])) for q in ((p[0], p[2]), (p[0] - a, p[2] - d)) for k in (1, 2, 3)): continue  # only low at the very side, where the box grazes the edge of the stairwell
        if any(name(q).endswith('_stairs') and f[0] in g[q] for q in (up, dn)): c['stairs'] += 1; bad.append(('LOW OVER STAIRS', p, float(h)))
    shell = re.compile(r'(planks|bricks|_log|_wood|stone|terracotta|sandstone|deepslate|tiles|_slab|_stairs|copper|mud|tuff|andesite|granite|diorite|concrete|dirt|grass_block|_wall|_fence|glass|_pane|:air|snow_block|packed_ice|trapdoor|brick|gravel|:sand|sail|wool|lantern|chain|_grate|shaft)$')
    for q in (q for q in r['island']):
        area, x, y, z = map(float, q[1:5]); p = (int(math.floor(x)), int(round(y)), int(math.floor(z)))
        what = q[5].split('[')[0]
        if area >= 2.5 and roofed(*p) and re.search(r'(planks|bricks|carpet|_slab|stone|terracotta|tiles|sandstone|grass_block|dirt|path|mud|deepslate|andesite|wool|_log|_wood)$', what) and p[1] <= Y - 3 and not any((p[0], p[1] + k, p[2]) in cells for k in (0, 1)):  # a ledge round a reached room has its middle in the room
            # a closed attic is no fault; one with something in it is
            R = max(1.5, math.sqrt(area) / 1.5); inside = sorted({name(q) for q in g if p[1] <= q[1] <= p[1] + 1 and math.hypot(q[0] - x, q[2] - z) <= R and not shell.search(name(q)) and roofed(*q)})
            if inside: bad.append(('FLOOR NOT REACHED', p, area, what, 'with', *inside[:5]))
            else: c['closed attics'] += 1
    c['buildings'] = 1; c['floor cells'] = len(cells)
    trap = [k for k, v in cells.items() if not v & 2]
    if len(trap) > 3: bad.append(('NO WAY BACK', trap[0], len(trap)))
    return rel, dict(c), bad

if __name__ == '__main__':
    files = {}
    for d in DATA:
        for f in glob.glob(d + '/**/structure/**/*.nbt', recursive=True): files[os.path.relpath(f, d)] = f
    jobs = [(k, f) for k, f in sorted(files.items()) if ONLY in k and not re.search(r'/(streets|street_ends|hamlet|beds|decor)/|signature_street|workshop_street', k)]
    tot = collections.Counter(); kinds = collections.Counter(); hit = collections.Counter(); out = []
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(check, jobs, chunksize=4):
            if r is None: continue
            tot.update(r[1]); out.append(r)
            for b in r[2]: kinds[b[0]] += 1
            for k in {b[0] for b in r[2]}: hit[k] += 1
            if r[2] and VERB: print(r[0], *('\n    %s %s' % (b[0], ' '.join(map(str, b[1:]))) for b in r[2]))
    print(dict(tot)); print('faults (in buildings):', {k: f'{n} ({hit[k]})' for k, n in kinds.most_common()}, 'buildings with a fault:', sum(bool(r[2]) for r in out))
