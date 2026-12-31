#!/usr/bin/env python3
"""Furnishes the lived-in village houses with Supplementaries and Amendments, each house for what goes on in it. From the Creative Intrusions villages,
with this pack's blocks. usage: furnish.py [data folder]     a furnished file is marked and skipped"""
import glob, os, random, re, sys, zlib
sys.dont_write_bytecode = True
import nbtio
from nbtio import Byte, Int, List
from plan import DIRS, OPP, Plan

STYLE = {  # wood of the shelves, rug colours, candles, flowers in the window boxes, what stands on the shelves, buntings
    'plains': dict(wood='oak', rug=('red', 'yellow'), candle='yellow', flowers=('cornflower', 'poppy', 'oxeye_daisy'),
                   food=('minecraft:bread', 'minecraft:apple', 'create:wheat_flour', 'minecraft:egg', 'minecraft:honey_bottle'), bunting=('red', 'yellow', 'white')),
    'desert': dict(wood='acacia', rug=('orange', 'cyan'), candle='orange', flowers=('orange_tulip', 'dandelion', 'orange_tulip'),
                   food=('minecraft:beetroot', 'minecraft:melon_slice', 'minecraft:glass_bottle', 'minecraft:clay_ball', 'minecraft:bread'), bunting=('orange', 'cyan', 'yellow')),
    'savanna': dict(wood='acacia', rug=('brown', 'orange'), candle='red', flowers=('red_tulip', 'allium', 'orange_tulip'),
                    food=('minecraft:baked_potato', 'minecraft:bowl', 'minecraft:leather', 'minecraft:melon_slice', 'minecraft:bone'), bunting=('orange', 'lime', 'red')),
    'snowy': dict(wood='spruce', rug=('light_blue', 'white'), candle='white', flowers=('azure_bluet', 'lily_of_the_valley', 'azure_bluet'),
                  food=('minecraft:cooked_cod', 'minecraft:rabbit_hide', 'minecraft:sweet_berries', 'minecraft:candle', 'minecraft:bread'), bunting=('light_blue', 'white', 'blue')),
    'taiga': dict(wood='spruce', rug=('green', 'brown'), candle='green', flowers=('lily_of_the_valley', 'poppy', 'lily_of_the_valley'),
                  food=('minecraft:glow_berries', 'minecraft:red_mushroom', 'minecraft:brown_mushroom', 'minecraft:sweet_berries', 'minecraft:spruce_sapling'), bunting=('green', 'brown', 'yellow')),
}
S = 'supplementaries:'
FURNITURE = re.compile(r'(barrel|_table|furnace|smoker|loom|hay_block|bookshelf|composter|cutter)$')

def items(ids): return List([{'Slot': Byte(i), 'id': x, 'count': Int(1)} for i, x in ids], 10)
def books(n, r):
    """a pile of n books"""
    return S + 'book_pile', {'books': n}, {'id': S + 'book_pile', 'Items': items([(i, 'minecraft:book') for i in range(n)])}

class Room:
    def __init__(self, nbt, biome, seed):
        self.p = Plan(nbt); self.biome = biome; self.s = STYLE[biome]; self.r = random.Random(zlib.crc32(seed.encode()))
        self.start = self.p.walk(); self.need = self.p.targets(self.start); self.log = []
        self.reserved = set()
        for (x, y, z), (b, _) in self.p.g.items():
            n = b['Name']
            if n.endswith('_door') or n.endswith('ladder'):
                for dx, dz in list(DIRS.values()) + [(0, 0)]: self.reserved |= {(x + dx, y + dy, z + dz) for dy in (-1, 0, 1)}
            elif n.endswith('jigsaw'): self.reserved |= {(x + dx, y + dy, z + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (0, 1, 2)}
        self.room = {q for q in self.start if self.p.indoor(q)}
        self.budget = max(1, len([q for q in self.room if self.isfloor(q)]) // 6)
        self.mats = set()

    def isfloor(self, q):
        below = self.p.n((q[0], q[1] - 1, q[2])) or ''
        return self.p.cube((q[0], q[1] - 1, q[2])) and not FURNITURE.search(below)
    def add(self, q, b, pr=None, t=None):
        """puts a block unless that cuts something off"""
        old = self.p.g[q]; self.p.put(q, b, pr, t)
        if not self.need <= self.p.targets(self.p.walk()): self.p.g[q] = old; return False
        self.log.append(b); return True
    def shuffled(self, it):
        l = sorted(it); self.r.shuffle(l); return l
    def blocked(self, old, cells):
        """would something become unreachable?"""
        now = self.p.walk()
        lost = {q for q in old - now if q not in cells and (self.isfloor(q) or not FURNITURE.search(self.p.n((q[0], q[1] - 1, q[2])) or 'x'))
                and not self.p.n((q[0], q[1] - 1, q[2])).endswith(('_stairs', '_slab', '_bed', '_trapdoor', '_slab'))}
        return bool(lost) or not self.need <= self.p.targets(now)
    def stand(self, stack, where, cost=1):
        """puts one block, or several on top of each other, on the first cell of `where` that doesn't get in the way"""
        if cost and self.budget < cost: return None
        for q in where:
            cells = [(q[0], q[1] + i, q[2]) for i in range(len(stack))]
            if q in self.reserved or q in self.mats or not all(self.p.air(c) for c in cells): continue
            old = {c: self.p.g[c] for c in cells}; walk = self.p.walk()
            for c, (b, pr, t) in zip(cells, stack): self.p.put(c, b, pr, t)
            if self.blocked(walk, set(cells)):
                self.p.g.update(old); continue
            self.budget -= cost; self.log += [b for b, _, _ in stack]
            return q
        return None

    # --- places
    def edges(self):
        """floor along the walls, corners first"""
        l = [q for q in self.shuffled(self.room) if self.isfloor(q) and self.p.walls(q)]
        return sorted(l, key=lambda q: -len(self.p.walls(q)))
    def tops(self):
        """free tops of barrels, workbenches and bookshelves"""
        return [(x, y + 1, z) for (x, y, z), (b, _) in sorted(self.p.g.items()) if re.search(r'(:barrel|:bookshelf|smithing_table|fletching_table|cartography_table)$', b['Name'])
                and self.p.air((x, y + 1, z)) and self.p.indoor((x, y, z))]
    def wall(self, high):
        """free wall cells: (cell, facing away from the wall). high: over head height, or above furniture, so that nobody bumps into it"""
        out = []
        for q in self.shuffled(self.room):
            if not self.isfloor(q): continue
            for d in self.p.walls((q[0], q[1] + (2 if high else 1), q[2])):
                c = (q[0], q[1] + (2 if high else 1), q[2])
                if self.p.air(c) and c not in self.reserved: out.append((c, d))
        if high:
            for (x, y, z), (b, _) in sorted(self.p.g.items()):
                if re.search(r'(:barrel|:chest|:loom|:smoker|:furnace|_table)$', b['Name']) and self.p.air((x, y + 1, z)) and self.p.indoor((x, y + 1, z)):
                    out[:0] = [((x, y + 1, z), d) for d in self.p.walls((x, y + 1, z))]
        return out
    def hang(self, make, high, count, apart=2):
        """make(facing) -> block"""
        done = []
        for c, d in self.wall(high):
            if len(done) == count: break
            if not self.p.air(c) or any(abs(c[0] - o[0]) + abs(c[2] - o[2]) < apart for o in done): continue
            b, pr, t = make(d)
            if self.add(c, b, pr, t): done.append(c)
        return done

    # --- furnishings
    def top(self, b, pr=None, t=None):
        for q in self.shuffled(self.tops()):
            if self.add(q, b, pr, t): return True
        return False
    def small(self, kind):
        r = self.r; f = r.choice(list(DIRS))
        if kind == 'candles': return S + 'candle_holder_' + self.s['candle'], {'face': 'floor', 'facing': f, 'candles': r.randint(1, 4), 'lit': 'true'}, None
        if kind == 'books': return books(r.randint(1, 4), r)
        if kind == 'jar': return S + 'jar', {'facing': f}, None
        if kind == 'basket': return S + 'lunch_basket', {'facing': f}, None
        if kind == 'plant': return f"minecraft:potted_{self.s['wood']}_sapling", None, None
        if kind == 'globe': return S + 'globe', {'facing': f}, None
        if kind == 'hourglass': return S + 'hourglass', {'facing': 'up'}, None
        if kind == 'pancakes': return S + 'pancake', {'pancakes': r.randint(2, 5), 'topping': 'honey'}, None
        if kind == 'wax': return 'minecraft:white_candle', {'candles': r.randint(2, 4), 'lit': 'true', 'waterlogged': 'false'}, None
        raise KeyError(kind)
    def table(self, on, chair=True):
        q = self.stand([(f"minecraft:{self.s['wood']}_slab", {'type': 'top', 'waterlogged': 'false'}, None), self.small(on)], self.edges())
        if q and chair:
            for d, (dx, dz) in DIRS.items():  # the back of the chair away from the table
                c = (q[0] + dx, q[1], q[2] + dz)
                if c in self.room and self.isfloor(c) and self.stand([(f"minecraft:{self.s['wood']}_stairs", {'facing': d, 'half': 'bottom', 'shape': 'straight', 'waterlogged': 'false'}, None)], [c]): break
        return q
    def floor(self, *ids):
        for i in ids:
            b = {'sack': (S + 'sack', None), 'urn': (S + 'urn', None), 'crate': ('rustandrebar:weathered_wooden_crate', None), 'drum': ('rustandrebar:rusted_drum', {'axis': 'y'}),
                 'cage': (S + 'cage', {'facing': 'south'}), 'flax': (S + 'flax_block', {'facing': 'up'})}[i]
            self.stand([(*b, None)], self.edges())
    def shelf(self, count):
        def make(d):  # this pack's shelf holds one thing
            return S + 'item_shelf', {'facing': d, 'waterlogged': 'false'}, {'id': S + 'item_shelf', 'Items': items([(0, self.r.choice(self.s['food']))])}
        self.hang(make, True, count)
    def candles(self, count):
        self.hang(lambda d: (S + 'candle_holder_' + self.s['candle'], {'face': 'wall', 'facing': d, 'candles': self.r.randint(1, 3), 'lit': 'true'}, None), False, count, 4)
    def sconces(self, count):
        self.hang(lambda d: (S + 'sconce_wall', {'facing': d, 'lit': 'true'}, None), False, count, 4)
    def hooks(self, *tools):
        l = list(tools)
        self.hang(lambda d: ('amendments:tool_hook', {'facing': d}, {'id': 'amendments:tool_hook', 'Items': items([(0, 'minecraft:' + l.pop())])}), False, len(tools))
    def clock(self):
        self.hang(lambda d: (S + 'clock_block', {'facing': d}, None), True, 1)
    def buntings(self, count):
        c = self.s['bunting']; n = [0]
        def make(d): n[0] += 1; return S + 'bunting_wall_' + c[n[0] % 3], {'facing': d}, None
        self.hang(make, True, count, 1)
    def blackboard(self):
        """two boards side by side, as near to the lectern as possible"""
        lec = next((q for q, (b, _) in self.p.g.items() if b['Name'].endswith('lectern')), None)
        w = {c: d for c, d in self.wall(True)}
        best = sorted((abs(c[0] - lec[0]) + abs(c[2] - lec[2]), c) for c in w) if lec else []
        for _, c in best:
            d = w[c]; side = (c[0] + 1, c[1], c[2]) if d in ('north', 'south') else (c[0], c[1], c[2] + 1)
            if w.get(side) == d:
                for q in (c, side): self.p.put(q, S + 'blackboard', {'facing': d}); self.log.append(S + 'blackboard')
                return
    def rug(self):
        free = {q for q in self.room if self.isfloor(q) and self.p.air(q) and q not in self.reserved}
        best = (0, None)
        for (x, y, z) in sorted(free):
            for w, d in ((3, 5), (5, 3), (3, 4), (4, 3), (3, 3), (2, 3), (3, 2), (2, 2), (1, 3), (3, 1)):
                c = [(x + i, y, z + j) for i in range(w) for j in range(d)]
                if all(q in free for q in c) and w * d > best[0]: best = (w * d, (c, w, d))
        if not best[1]: return
        c, w, d = best[1]; a, b = self.s['rug']
        for q in c:
            i, j = q[0] - c[0][0], q[2] - c[0][2]
            inner = 0 < i < w - 1 and 0 < j < d - 1 if min(w, d) > 2 else (i + j) % 2
            self.p.put(q, f'minecraft:{b if inner else a}_carpet'); self.mats.add(q)
        self.log.append('rug')
    def runner(self):
        """a carpet down the aisle"""
        door = next((q for q, (b, _) in sorted(self.p.g.items()) if b['Name'].endswith('_door')), None)
        if not door: return
        x, y, z = door; n = 0
        while (x, y, z - 1) in self.room and self.p.air((x, y, z - 1)):
            z -= 1; self.p.put((x, y, z), f"minecraft:{self.s['rug'][0]}_carpet"); self.mats.add((x, y, z)); n += 1
        if n: self.log.append('rug')
    def doormats(self):
        for (x, y, z), (b, _) in sorted(self.p.g.items()):
            if not b['Name'].endswith('_door') or b['Properties']['half'] != 'lower' or y != 5: continue
            for d, (dx, dz) in DIRS.items():
                q = (x + dx, y, z + dz)
                if d in (b['Properties']['facing'], OPP[b['Properties']['facing']]) and q not in self.room and self.p.air(q) and self.isfloor(q):
                    self.p.put(q, S + 'doormat', {'facing': OPP[d]}); self.log.append(S + 'doormat'); break
    def flowerboxes(self, count):
        for (x, y, z) in self.shuffled(q for q, (b, _) in self.p.g.items() if b['Name'].endswith('glass_pane')):
            if not count: return
            for d, (dx, dz) in DIRS.items():
                q = (x + dx, y, z + dz)
                if not (self.p.air(q) and self.p.open((x - dx, y, z - dz)) and self.p.indoor((x - dx, y - 1, z - dz)) and not self.p.indoor((q[0], y - 1, q[2]))) or q in self.reserved: continue
                old = self.p.g[q]; walk = self.p.walk()
                self.p.put(q, S + 'flower_box', {'face': 'wall', 'facing': d}, {'id': S + 'flower_box', 'Items': items(enumerate('minecraft:' + f for f in self.s['flowers']))})
                if self.blocked(walk, {q, (q[0], q[1] - 1, q[2])}): self.p.g[q] = old; continue
                self.log.append(S + 'flower_box'); count -= 1; break
    def fodder(self, count):
        for q in self.shuffled(self.room):
            if count and self.isfloor(q) and self.p.air(q) and q not in self.reserved and any('hay' in (self.p.n((q[0] + dx, q[1], q[2] + dz)) or '') or 'fence' in (self.p.n((q[0] + dx, q[1], q[2] + dz)) or '') for dx, dz in DIRS.values()):
                self.p.put(q, S + 'fodder', {'layers': self.r.randint(1, 3)}); self.mats.add(q); self.log.append(S + 'fodder'); count -= 1
    def bellows(self):
        for (x, y, z), (b, _) in sorted(self.p.g.items()):
            if b['Name'].endswith('blast_furnace'):
                for d, (dx, dz) in DIRS.items():
                    if self.stand([(S + 'bellows', {'facing': OPP[d], 'power': 0}, None)], [(x + dx, y, z + dz)]): return
    def yard(self, *ids):
        """outdoors, against a fence or a wall"""
        cells = [q for q in self.shuffled(self.start) if q[1] == 5 and self.p.air(q) and not SOFT_GROUND.search(self.p.n((q[0], 4, q[2])) or '') and 0 < q[0] < self.p.X - 1 and 0 < q[2] < self.p.Z - 2
                 and any(re.search(r'(_fence|bricks|composter|sandstone|barrel)$', self.p.n((q[0] + dx, 5, q[2] + dz)) or '') for dx, dz in DIRS.values())]
        for i in ids: self.stand([(S + i, None, None) if i != 'basket' else self.small('basket')], cells, 0)
    def ollas(self, count):
        """buried water pots at the edge of the beds"""
        for (x, y, z), (b, _) in self.shuffled_items():
            if not count: return
            if y == 4 and re.search(r'(dirt_path|coarse_dirt|grass_block)$', b['Name']) and self.p.air((x, 5, z)) and \
                    any((self.p.n((x + dx, 4, z + dz)) or '').endswith('farmland') for dx, dz in DIRS.values()):
                self.p.put((x, y, z), 'cultivar:olla', {'filled': 'true'}); self.log.append('cultivar:olla'); count -= 1
    def shuffled_items(self):
        l = sorted(self.p.g.items(), key=lambda e: e[0]); self.r.shuffle(l); return l
    def wallboxes(self, count):
        """flowers on top of the garden wall"""
        for (x, y, z), (b, _) in self.shuffled_items():
            if count and y == 5 and self.p.cube((x, y, z)) and self.p.air((x, 6, z)) and 0 < x < self.p.X - 1:
                self.p.put((x, 6, z), S + 'flower_box', {'face': 'floor', 'facing': 'south'}, {'id': S + 'flower_box', 'Items': items(enumerate('minecraft:' + f for f in self.s['flowers']))})
                self.log.append(S + 'flower_box'); count -= 1

SOFT_GROUND = re.compile(r'(farmland|water)$')

def home(o, rich=False):
    o.table(o.r.choice(('candles', 'pancakes', 'jar', 'basket')))
    o.floor(*o.r.sample(('sack', 'urn', 'sack', 'urn'), 2))
    o.shelf(3 if rich else 2); o.candles(4 if rich else 2)
    for k in o.r.sample(('jar', 'plant', 'books', 'basket'), 2): o.top(*o.small(k))
    if rich:
        o.clock(); o.top(*o.small('hourglass')); o.table('books')
    o.rug(); o.doormats(); o.flowerboxes(4 if rich else 2)
def chapel(o):
    o.runner(); o.table('wax', False); o.table('books', False); o.table('wax', False)
    o.floor('urn', 'urn'); o.buntings(8); o.candles(6); o.doormats()
def school(o):
    o.blackboard(); o.clock(); o.table('globe', False); o.table('hourglass', False); o.table('books', False)
    o.stand([o.small('basket')], o.edges()); o.stand([o.small('basket')], o.edges()); o.buntings(5); o.candles(3); o.doormats(); o.flowerboxes(2)
def barn(o):
    o.floor('sack', 'flax', 'sack', 'flax', 'cage', 'sack'); o.hooks('wooden_hoe', 'stone_shovel', 'shears'); o.top(*o.small('basket')); o.sconces(3); o.fodder(9)
def forge(o):
    o.bellows(); o.floor('sack', 'crate', 'sack'); o.hooks('stone_pickaxe', 'stone_axe', 'stone_shovel'); o.top(*o.small('candles')); o.sconces(2)
def sawmill(o):
    o.floor('crate', 'sack'); o.hooks('stone_axe', 'stone_axe'); o.top(*o.small('basket')); o.sconces(2)
def smokehouse(o):
    o.floor('sack', 'urn', 'sack', 'urn'); o.shelf(3); o.top(*o.small('jar')); o.top(*o.small('candles')); o.candles(2); o.doormats()
def garden(o):
    o.ollas(2); o.wallboxes(5); o.yard('sack', 'basket')
def orchard(o):
    o.ollas(2); o.yard('sack', 'basket', 'sack')
KINDS = {'creole_cottage': home, 'limestone_cottage': home, 'dogtrot': home, 'casita': home, 'courtyard_house': home, 'longhouse': lambda o: home(o, True),
         'planter_house': lambda o: home(o, True), 'chapel': chapel, 'schoolhouse': school, 'barn': barn, 'forge': forge, 'sawmill': sawmill,
         'smokehouse': smokehouse, 'kitchen_garden': garden, 'orchard': orchard}

def kind(name): return next((k for k in KINDS if name.endswith(k + '_lived')), None)
def furnish(nbt, biome, name):
    o = Room(nbt, biome, f'{biome}/{name}')
    KINDS[kind(name)](o)
    return o

if __name__ == '__main__':
    import collections
    D = os.path.expanduser(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../pack/overrides/kubejs/data'); used = collections.defaultdict(collections.Counter); done = 0
    for f in sorted(glob.glob(D + '/dying_world/structure/*/*_lived.nbt')):
        biome, name = f.split('/')[-2], os.path.basename(f)[:-4]; n = nbtio.load(f)
        if biome not in STYLE or not kind(name) or n.get('gh_furnished'): continue
        o = furnish(n, biome, name); m = o.p.save(); m['gh_furnished'] = Byte(1); nbtio.save(f, m); done += 1; used[kind(name)].update(o.log)
    for k, c in used.items(): print(k, dict(c.most_common()))
    print(done, 'houses furnished')
