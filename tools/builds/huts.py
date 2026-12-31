#!/usr/bin/env python3
"""The two surface huts over the Guild's shafts: the proving grounds' headframe and the Hollow's marker.
Both were plain boxes with a flat lid. Now: a stone foot, steel or stone piers that stand proud of the wall, recessed barred windows, a pitched
roof with an edge of its own and an overhang, a porch, and one job inside (hoisting crews down the shaft).
usage: huts.py [dying_world structure folder]"""
import json, os, sys
sys.dont_write_bytecode = True
import nbtio
from nbtio import Byte, Int, List
from redress import M, R, C, noise, pack
X, Y, Z, F, MID = 13, 17, 13, 3, 6        # F: the floor layer, level with the ground outside. The shaft is in the middle
W = lambda: {'waterlogged': 'false'}

STYLE = {
    'proving': dict(foot=M+'deepslate_bricks', wall=[C+'cut_deepslate_bricks', C+'cut_tuff_bricks', M+'tuff_bricks', M+'polished_tuff'], pier=R+'salvaged_steel_block', but='minecraft:deepslate_brick_stairs',
        floor=C+'polished_cut_deepslate', walk=R+'tread_plate', roof=M+'weathered_cut_copper_stairs', ridge=M+'weathered_cut_copper_slab', edge=M+'deepslate_tile_stairs', eslab=M+'deepslate_tile_slab', lamp=M+'lantern', sill=M+'tuff_brick_stairs',
        sign=('GEARWRIGHTS', 'PROVING GROUNDS', 'Crews only.', 'Keys by requisition.'), rail=M+'iron_bars', down='dying_world:station/proving/shaft_1'),
    'hollow': dict(foot=M+'polished_blackstone_bricks', wall=[M+'polished_blackstone_bricks', M+'deepslate_tiles', M+'deepslate_bricks', M+'deepslate_bricks'], pier=M+'polished_deepslate', but='minecraft:polished_blackstone_brick_stairs',
        floor=M+'deepslate_tiles', walk=M+'polished_deepslate', roof=M+'deepslate_tile_stairs', ridge=M+'deepslate_tile_slab', edge=M+'polished_blackstone_brick_stairs', eslab=M+'polished_blackstone_brick_slab', lamp=M+'soul_lantern', sill=M+'deepslate_brick_stairs',
        sign=('GEARWRIGHTS', 'THE HOLLOW', 'First gate.', 'SEALED BY ORDER.'), rail=M+'chain', down='dying_world:station/hollow/shaft_1')}

def hut(kind, old):
    s = STYLE[kind]; g = {}
    def put(x, y, z, n, p=None, t=None): g[(x, y, z)] = [{'Name': n, **({'Properties': p} if p else {})}, t]
    steel = lambda n: {'axis': 'y'} if n == R+'salvaged_steel_block' else None
    stair = lambda n, f, half='bottom', shape='straight': (n, {'facing': f, 'half': half, 'shape': shape, **W()})
    lo, hi = 2, 10                                    # the walls; one block of room outside them for depth
    for x in range(lo, hi + 1):
        for z in range(lo, hi + 1):
            for y in range(F): put(x, y, z, s['foot'])
            put(x, F, z, s['walk'] if abs(x - MID) <= 1 and z >= MID - 1 else s['floor'])
            for y in range(F + 1, Y): put(x, y, z, M+'air')
    for i in range(lo, hi + 1):                       # walls, 4 high, lighter towards the top
        for x, z in ((i, lo), (i, hi), (lo, i), (hi, i)):
            corner = x in (lo, hi) and z in (lo, hi)
            for y in range(F + 1, F + 5):
                f = (y - F - 1) + (noise(kind, x, y, z, 2.3) - .5) * 1.6; n = s['pier'] if corner else s['foot'] if y == F + 1 else s['wall'][max(0, min(3, round(f)))]
                put(x, y, z, n, steel(n))
    for x, z, f in ((lo, lo - 1, 'south'), (hi, lo - 1, 'south'), (lo, hi + 1, 'north'), (hi, hi + 1, 'north')):      # buttresses at the corners
        put(x, F + 1, z, s['foot']); put(x, F + 2, z, *stair(s['but'], f))
        for y in range(F + 1): put(x, y, z, s['foot'])
    for x, z, f in ((lo - 1, lo, 'east'), (lo - 1, hi, 'east'), (hi + 1, lo, 'west'), (hi + 1, hi, 'west')):
        put(x, F + 1, z, s['foot']); put(x, F + 2, z, *stair(s['but'], f))
        for y in range(F + 1): put(x, y, z, s['foot'])
    for i in (MID - 1, MID, MID + 1):                 # barred windows on three sides, a sill below and a lintel above, both outside the wall
        for x, z, f, ax in ((lo, i, 'east', 'z'), (hi, i, 'west', 'z'), (i, lo, 'south', 'x')):
            bars = {'north': 'true' if ax == 'z' else 'false', 'south': 'true' if ax == 'z' else 'false', 'east': 'true' if ax == 'x' else 'false', 'west': 'true' if ax == 'x' else 'false', **W()}
            for y in (F + 2, F + 3): put(x, y, z, M+'iron_bars', bars)
            o = (x - 1, z) if x == lo and ax == 'z' else (x + 1, z) if ax == 'z' else (x, z - 1)
            put(o[0], F + 1, o[1], *stair(s['sill'], f, 'top'))
    for k in range(5):                                # the roof: ridge from the door to the back
        y = F + 4 + k
        for z in range(lo - 1, hi + 2):
            e = s['edge'] if z in (lo - 1, hi + 1) or k == 0 else s['roof']
            put(lo - 1 + k, y, z, *stair(e, 'east')); put(hi + 1 - k, y, z, *stair(e, 'west'))
        if k:
            for x in range(lo - 1 + k + 1, hi + 1 - k):   # gables
                for z in (lo, hi): put(x, y, z, s['wall'][-1] if (x + k) % 5 else s['wall'][-2])
    for z in range(lo - 1, hi + 2): put(MID, F + 9, z, s['eslab'] if z in (lo - 1, hi + 1) else s['ridge'], {'type': 'bottom', **W()})
    for z in (lo, hi):                                # a vent high in each gable
        put(MID, F + 6, z, M+'iron_bars', {'east': 'true', 'west': 'true', 'north': 'false', 'south': 'false', **W()})
    for x, z in ((lo, MID), (hi, MID)): put(x, F + 4, z, s['pier'], steel(s['pier']))
    for x in range(lo + 1, hi): put(x, F + 5, MID, M+'spruce_log', {'axis': 'x'})                        # the hoist beam, resting on the walls
    put(MID, F + 4, MID, M+'chain', {'axis': 'y', **W()})
    for y in (F + 1, F + 2, F + 3): put(MID, y, hi, M+'air')                                            # doorway, 3 high
    for x in (MID - 1, MID + 1):
        for y in (F + 1, F + 2, F + 3): put(x, y, hi, s['pier'], steel(s['pier']))
    for x in (MID - 2, MID + 2):                       # porch
        for y in range(F): put(x, y, hi + 1, s['foot'])
        put(x, F, hi + 1, s['foot'])
        for y in (F + 1, F + 2, F + 3): put(x, y, hi + 1, M+'spruce_fence', {'north': 'false', 'south': 'false', 'east': 'false', 'west': 'false', **W()})
    for x in range(MID - 2, MID + 3):
        put(x, F + 4, hi + 1, s['eslab'], {'type': 'bottom', **W()})
    for x in range(MID - 1, MID + 2):
        put(x, F, hi + 1, s['walk']); put(x, F, hi + 2, M+'gravel')
        for y in (F + 1, F + 2, F + 3): put(x, y, hi + 1, M+'air'); put(x, y, hi + 2, M+'air')
    # the shaft and its rail, open towards the door
    for y in range(1, F + 1): put(MID, y, MID, M+'scaffolding', {'bottom': 'false', 'distance': '0', **W()})
    g[(MID, 0, MID)] = old
    ring = [(MID + a, MID + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and not (a == 0 and b == 1)]
    for x, z in ring:
        if s['rail'].endswith('chain'): put(x, F + 1, z, M+'chain', {'axis': 'y', **W()})
        else: put(x, F + 1, z, s['rail'], {**{d: 'true' if (x + a, z + b) in ring else 'false' for d, (a, b) in dict(north=(0, -1), south=(0, 1), west=(-1, 0), east=(1, 0)).items()}, **W()})
    # inside
    put(3, F + 1, 3, M+'chest', {'facing': 'south', 'type': 'single', **W()}, {'id': M+'chest', 'LootTable': 'dying_world:chests/research_proving_archive'}) if kind == 'proving' else put(3, F + 1, 3, M+'candle', {'candles': '4', 'lit': 'false', **W()})
    if kind == 'proving':
        put(9, F + 1, 3, M+'barrel', {'facing': 'up', 'open': 'false'}); put(9, F + 1, 4, R+'weathered_wooden_crate'); put(9, F + 2, 3, 'supplementaries:jar', {'facing': 'west', **W()})
        put(3, F + 1, 6, R+'rusted_encased_cogwheel', {'axis': 'x', 'top_shaft': 'true', 'bottom_shaft': 'true'}); put(3, F + 1, 5, 'supplementaries:sack', W())
        put(9, F + 1, 6, M+'cartography_table')
    else:
        put(9, F + 1, 3, M+'cobweb'); put(3, F + 4, 9, M+'cobweb'); put(9, F + 1, 8, 'supplementaries:urn', W())
    for x, z in ((3, 8), (9, 8)): put(x, F + 4, z, s['lamp'], {'hanging': 'true', **W()}); put(x, F + 5, z, M+'spruce_log', {'axis': 'z'}); put(x, F + 5, 9, M+'spruce_log', {'axis': 'z'}); put(x, F + 5, 7, M+'spruce_log', {'axis': 'z'})
    msg = lambda *l: {'messages': List([json.dumps({'text': t}) for t in l], 8), 'color': 'black', 'has_glowing_text': Byte(0)}
    put(MID - 2, F + 2, hi - 1, M+'spruce_wall_sign', {'facing': 'north', **W()}, {'id': M+'sign', 'front_text': msg(*s['sign']), 'back_text': msg('', '', '', ''), 'is_waxed': Byte(1)})
    # the mast: seen from a distance
    put(MID, F + 9, MID, s['pier'], steel(s['pier']))
    for y in (F + 10, F + 11, F + 12): put(MID, y, MID, M+'iron_bars', {'north': 'false', 'south': 'false', 'east': 'false', 'west': 'false', **W()})
    put(MID, F + 13, MID, s['lamp'], {'hanging': 'false', **W()})
    return g

if __name__ == '__main__':
    D = os.path.expanduser(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../pack/overrides/kubejs/data/dying_world/structure')
    for kind, f in (('proving', 'headframe'), ('hollow', 'marker')):
        p = f'{D}/station/{kind}/{f}.nbt'; n = nbtio.load(p)
        jig = next([n['palette'][b['state']], b['nbt']] for b in n['blocks'] if n['palette'][b['state']]['Name'] == M+'jigsaw')
        m = pack(n, hut(kind, jig), (X, Y, Z)); m['gh_redressed'] = Byte(1); nbtio.save(p, m); print(p.split('/')[-1], len(m['blocks']))
