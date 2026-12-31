#!/usr/bin/env python3
"""Finished buildings that a player could not walk through (found with walk_buildings.py), put right. Run before furnish.py; running it again changes nothing.
Nothing is added to a room but a doorway; nothing is lost but the blocks named here."""
import glob, os, re, sys
sys.dont_write_bytecode = True
import nbtio

DIR = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
AIR = 'minecraft:air'
def state(t):
    n, _, p = t.partition('['); s = {'Name': n}
    if p: s['Properties'] = dict(kv.split('=') for kv in p[:-1].split(','))
    return s

class T:
    def __init__(self, n): self.n = n; self.at = {tuple(b['pos']): b for b in n['blocks']}
    def s(self, p): b = self.at.get(p); return self.n['palette'][b['state']] if b else {'Name': AIR}
    def name(self, p): return self.s(p)['Name']
    def put(self, p, t):
        s = state(t) if isinstance(t, str) else t; pal = self.n['palette']
        i = next((i for i, q in enumerate(pal) if q == s), None)
        if i is None: pal.append(s); i = len(pal) - 1
        b = self.at[p]; b['state'] = type(b['state'])(i); b.pop('nbt', None)
    def swap(self, a, b): x, y = self.at[a], self.at[b]; x['pos'], y['pos'] = y['pos'], x['pos']; self.at[a], self.at[b] = y, x

def chapel(t):
    """the bell tower of the church was walled up all round: a doorway from the nave to its ladder"""
    for y in (5, 6): t.put((12, y, 15), AIR)
def mill(t):
    """a barrel stood in front of the door to the roof"""
    t.swap((4, 10, 4), (4, 10, 3))
def headroom(t):
    """an upper floor reached one block too far over its own stairs: 2.0 blocks clear, 3.0 now"""
    n = 0
    for p, b in list(t.at.items()):
        s = t.s(p); q = s.get('Properties', {})
        if not s['Name'].endswith('_stairs') or q.get('half') != 'bottom' or q.get('shape', 'straight') != 'straight': continue
        a, d = DIR[q['facing']]; x, y, z = p
        run = [r for r in ((x + a, y + 1, z + d), (x - a, y - 1, z - d)) if t.name(r).endswith('_stairs') and t.s(r)['Properties'].get('facing') == q['facing']]
        c, up = (x - a, y + 3, z - d), (x - a, y + 4, z - d)
        if run and re.search('(planks|_log|_wood)$', t.name(c)) and all(t.name((x, k, z)) == AIR for k in (y + 1, y + 2, y + 3)) and all(t.name((x - a, k, z - d)) == AIR or 'candle' in t.name((x - a, k, z - d)) for k in (y + 1, y + 2)):
            if t.name(up).endswith('barrel') and t.name((up[0] - 1, up[1], up[2])) == AIR: t.swap(up, (up[0] - 1, up[1], up[2]))
            if t.name(up) != AIR and not t.name(up).endswith(('_carpet', ':ash')): continue
            t.put(c, AIR); n += 1
            if t.name(up) != AIR: t.put(up, AIR)
    return n

if __name__ == '__main__':
    D = os.path.expanduser(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../pack/overrides/kubejs/data'); n = 0
    for f in sorted(glob.glob(D + '/dying_world/structure/*/*chapel_*.nbt')):
        t = T(nbtio.load(f)); ladder = 'ladder' in t.name((13, 5, 18)); shut = all(t.name((12, y, 15)) != AIR and (12, y, 15) in t.at for y in (5, 6))
        if ladder and shut: chapel(t); nbtio.save(f, t.n); n += 1
    f = D + '/gearwrights/structure/village/desert/watermill.nbt'
    if os.path.exists(f):
        t = T(nbtio.load(f))
        if t.name((4, 10, 4)).endswith('barrel'): mill(t); nbtio.save(f, t.n); n += 1
    print(n, 'buildings opened up')
