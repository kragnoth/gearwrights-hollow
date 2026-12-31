#!/usr/bin/env python3
"""Slabs and stairs that leave a gap: something hangs under a top slab, stands on a bottom slab, or is fixed to the side of either.
usage: hang_check.py [--fix] [structure name part ...]
--fix turns the slab that should carry it into a double slab (its walking surface or underside at that one spot becomes the full block),
takes moss carpet off stairs, and joins a loose chain to what is two above it or takes it away."""
import collections, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import nbtio
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../pack/overrides/kubejs/data/')
D = {'north': (0, 0, 1), 'south': (0, 0, -1), 'west': (1, 0, 0), 'east': (-1, 0, 0)}   # a wall-fixed block faces away from its wall
STAND = re.compile(r'(lantern|candle|flower_pot|potted_\w+|carpet|chest|barrel|crafting_table|furnace|smoker|lectern|cauldron|brewing_stand|bookshelf|anvil|bell|composter|loom|grindstone|stonecutter|torch|pressure_plate|_bed|door|cake|campfire|jar|globe|urn|clock_block|pedestal|hourglass|statue|sack|table|desk|cabinet|crate|skull|head|sign|rail|_plate|basket|flower_box|planter|notice_board|book_pile\w*|goblet|decorated_pot|chair|stool|bench)$')
NOT = re.compile(r'(wall_|trapdoor|hanging|_ceiling|chain|slab|stairs|sea_lantern|jack_o_lantern|redstone_torch$)')
def kind(n, p):
    s = n.split(':')[1]
    if (s.endswith('lantern') and s not in ('sea_lantern', 'jack_o_lantern') and p.get('hanging') == 'true') or (s.endswith('chain') and p.get('axis', 'y') == 'y') or s in ('hanging_roots', 'spore_blossom') or (s.endswith('hanging_sign') and 'wall' not in s): return 'hangs'
    if p.get('face') == 'ceiling' or p.get('attachment') == 'ceiling': return 'hangs'
    if p.get('face') == 'wall' or 'wall_' in s and 'facing' in p and not s.endswith('_wall') or s == 'ladder' or p.get('attachment') == 'single_wall': return 'wall'
    if STAND.search(s) and not NOT.search(s) and p.get('half') != 'upper' and p.get('part') != 'x': return 'stands'
def slabby(n, p): return n.endswith('_slab') and p.get('type') in ('top', 'bottom') or n.endswith('_stairs')
def scan(d):
    P = d['palette'] if 'palette' in d else d['palettes'][0]; g = {tuple(b['pos']): b for b in d['blocks']}; out = []
    S = [(q['Name'], {k: str(v) for k, v in (q.get('Properties') or {}).items()}) for q in P]; K = [kind(*s) for s in S]
    for (x, y, z), b in g.items():
        k = K[b['state']]
        if not k: continue
        n, p = S[b['state']]
        if k == 'wall':
            if p.get('attachment'): o = D[p['facing']]; o = (-o[0], 0, -o[2])
            else: o = D.get(p.get('facing'))
        else: o = (0, 1, 0) if k == 'hangs' else (0, -1, 0)
        if not o: continue
        at = (x + o[0], y + o[1], z + o[2]); u = g.get(at)
        if u is None: continue
        un, up = S[u['state']]; bad = False
        if un.endswith('_slab'): bad = up.get('type') == 'top' if k == 'hangs' else up.get('type') == 'bottom' if k == 'stands' else up.get('type') in ('top', 'bottom')
        elif un.endswith('_stairs'): bad = up.get('half') == 'top' if k == 'hangs' else up.get('half') == 'bottom' if k == 'stands' else up.get('facing') != p.get('facing') and up.get('facing') != {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}.get(p.get('facing'))
        elif k == 'hangs' and un.endswith((':air', ':cave_air')):   # a chain may also stand on something, as a railing
            w = g.get((x, y - 1, z)); bad = w is not None and S[w['state']][0].endswith((':air', ':cave_air'))
        if bad: out.append((k, (x, y, z), n, at, un, up.get('type') or up.get('half') or ''))
    return out
def fix(d, found):
    P = d['palette']; g = {tuple(b['pos']): b for b in d['blocks']}; n = 0
    air = next((i for i, e in enumerate(P) if e['Name'] == 'minecraft:air'), None)
    for k, me, name, at, un, t in found:
        if not un.endswith('_slab'):
            if air is None: continue
            up = g.get((at[0], at[1] + 1, at[2]))
            if name.endswith('chain') and un.endswith('air') and up and not P[up['state']]['Name'].endswith('air'): g[at]['state'] = g[me]['state']; n += 1
            elif name.endswith(('chain', 'moss_carpet')): g[me]['state'] = type(g[me]['state'])(air); n += 1
            continue
        b = g[at]; q = P[b['state']]
        if str(q['Properties']['type']) == 'double': continue
        w = {'Name': q['Name'], 'Properties': {**q['Properties'], 'type': type(q['Properties']['type'])('double')}}
        if 'waterlogged' in w['Properties']: w['Properties']['waterlogged'] = type(q['Properties']['waterlogged'])('false')
        i = next((i for i, e in enumerate(P) if e == w), None)
        if i is None: P.append(w); i = len(P) - 1
        b['state'] = type(b['state'])(i); n += 1
    return n
if __name__ == '__main__':
    A = sys.argv[1:]; F = '--fix' in A; A = [a for a in A if a != '--fix']; tot = collections.Counter(); where = {}; n = 0
    for f in sorted(glob.glob(B + '*/structure/**/*.nbt', recursive=True)):
        r = os.path.relpath(f, B)
        if A and not any(a in r for a in A): continue
        d = nbtio.load(f); s = scan(d)
        if F and s and 'palette' in d:
            c = fix(d, s)
            if c: nbtio.save(f, d); n += c; s = scan(d)
        if s: where[r] = s
        for o in s: tot[(o[0], o[2], o[4], o[5])] += 1
    for k, v in tot.most_common(70): print(v, *k)
    print(sum(tot.values()), 'gaps in', len(where), 'structures;', n, 'repaired')
    for r, o in where.items(): print(' ', r, len(o), *o[0])
