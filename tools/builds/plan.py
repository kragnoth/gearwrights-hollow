"""Reads a building: which cells are floor, wall, indoors, and where a villager can walk."""
import re
DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
OPP = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
AIR = ('minecraft:air', 'minecraft:cave_air', 'minecraft:structure_void')
WORK = ('smoker', 'furnace', 'blast_furnace', 'loom', 'stonecutter', 'composter', 'lectern', 'cauldron', 'water_cauldron', 'brewing_stand',
        'grindstone', 'smithing_table', 'fletching_table', 'cartography_table', 'barrel')
KEEP = re.compile(r'(_bed|_door|:chest|jigsaw|:ladder|:bell|:campfire|' + '|'.join(':' + w for w in WORK) + ')$')
CUBE = re.compile(r'(planks|bricks|_log|_wood|cobblestone|:stone|terracotta|andesite|concrete|sandstone|:bookshelf|hay_block|:barrel|packed_mud|'
                  r'mud_bricks|_wool|smooth_stone|granite|diorite|dirt|:sand|grass_block|gravel|podzol|snow_block|packed_ice|:clay|_table|'
                  r':furnace|:smoker|:blast_furnace|:loom|deepslate|deepslate_tiles|tuff|andesite_casing|weathered_wooden_crate|cut_copper)$')
SOFT = re.compile(r'(_carpet|pressure_plate|grass|:fern|dead_bush|poppy|daisy|cornflower|_sapling|:wheat|:carrots|:potatoes|:beetroots|_stem|'
                  r'doormat|candle_holder(_[a-z_]+)?|sconce_wall|bunting_[a-z_]+|tool_hook|:snow|torch|:vine|_banner|dandelion|tulip|allium|bluet|orchid)$')
TALL = re.compile(r'(_fence|_wall|_fence_gate)$')

def name(b): return b['Name'] if b else None

class Plan:
    def __init__(self, nbt):
        self.nbt = nbt
        self.X, self.Y, self.Z = nbt['size']
        self.pal = nbt['palette']
        self.g = {tuple(b['pos']): (self.pal[b['state']], b.get('nbt')) for b in nbt['blocks']}

    def b(self, p):
        v = self.g.get(p); return v[0] if v else None
    def n(self, p): return name(self.b(p))
    def air(self, p): return self.n(p) in ('minecraft:air', 'minecraft:cave_air')
    def open(self, p):
        """a body fits through"""
        n = self.n(p)
        if n is None or n in AIR or SOFT.search(n): return True
        if n == 'minecraft:jigsaw': return self.g[p][1]['final_state'].split('[')[0] in AIR
        if n.endswith(('_door', '_fence_gate')): return True
        if n.endswith('fodder'): return int(self.b(p)['Properties']['layers']) <= 3
        if n.endswith('ladder'): return True
        return n.endswith('trapdoor') and self.b(p)['Properties'].get('open') == 'true'
    def cube(self, p):
        n = self.n(p); return bool(n and CUBE.search(n) and not TALL.search(n))
    def ground(self, p):
        """something to stand on at the top of this cell"""
        n = self.n(p)
        if n is None or n in AIR or SOFT.search(n) or TALL.search(n) or 'water' in n or n.endswith(('_door', 'ladder')): return False
        if n.endswith('trapdoor'): return self.b(p)['Properties'].get('open') == 'false' and self.b(p)['Properties'].get('half') == 'top'
        return self.cube(p) or n.endswith(('_stairs', '_slab', 'dirt_path', 'farmland')) or 'jigsaw' in n
    def node(self, p):
        x, y, z = p
        return 0 <= x < self.X and 0 <= z < self.Z and 0 < y < self.Y and self.open(p) and self.open((x, y + 1, z)) and \
            (self.ground((x, y - 1, z)) or (self.n(p) or '').endswith('ladder') or (self.n((x, y - 1, z)) or '').endswith('ladder'))
    def walk(self):
        """every cell that can be walked to from the front of the building"""
        start = [(x, y, z) for (x, y, z), (b, t) in self.g.items() if b['Name'] == 'minecraft:jigsaw' and t['name'] == 'minecraft:building_entrance']
        seen = set(p for p in start if self.node(p)); todo = list(seen)
        while todo:
            x, y, z = todo.pop()
            nxt = [(x + dx, y + dy, z + dz) for dx, dz in DIRS.values() for dy in (-1, 0, 1)]
            if 'ladder' in (self.n((x, y, z)) or '') or 'ladder' in (self.n((x, y - 1, z)) or ''): nxt += [(x, y + 1, z), (x, y - 1, z)]
            if 'ladder' in (self.n((x, y + 1, z)) or ''): nxt.append((x, y + 1, z))
            for q in nxt:
                if q in seen or not self.node(q): continue
                if q[1] > y and not self.open((x, y + 2, z)): continue
                if q[1] < y and not self.open((q[0], y + 1, q[2])): continue
                seen.add(q); todo.append(q)
        return seen
    def targets(self, walk):
        """beds, workstations, chests and doors with a cell next to them that can be walked to"""
        r = set()
        for (x, y, z), (b, _) in self.g.items():
            if KEEP.search(b['Name']) and any((x + dx, y + dy, z + dz) in walk for dx, dz in list(DIRS.values()) + [(0, 0)] for dy in (-1, 0, 1)): r.add((x, y, z))
        return r
    def indoor(self, p):
        x, y, z = p
        if not any(self.n((x, yy, z)) not in (None,) + AIR for yy in range(y + 2, self.Y)): return False
        hit = 0
        for dx, dz in DIRS.values():
            i = 1
            while 0 <= x + dx * i < self.X and 0 <= z + dz * i < self.Z:
                if self.cube((x + dx * i, y, z + dz * i)) and self.cube((x + dx * i, y + 1, z + dz * i)) or 'door' in (self.n((x + dx * i, y, z + dz * i)) or ''): hit += 1; break
                i += 1
        return hit >= 3
    def walls(self, p):
        """directions facing away from a solid wall next to this cell"""
        return [OPP[d] for d, (dx, dz) in DIRS.items() if self.cube((p[0] + dx, p[1], p[2] + dz))]
    def put(self, p, block, props=None, nbt=None):
        st = {'Name': block}
        if props: st['Properties'] = {k: str(v) for k, v in sorted(props.items())}
        self.g[p] = (st, nbt)
    def save(self):
        """back to nbt: the same order of blocks, new palette entries at the end"""
        keys = {}
        for i, b in enumerate(self.pal): keys.setdefault(repr((b['Name'], sorted(b.get('Properties', {}).items()))), i)
        old = {tuple(b['pos']): b for b in self.nbt['blocks']}
        for p, (st, t) in self.g.items():
            o = old.get(p)
            if o is not None and self.pal[o['state']] is st and o.get('nbt') is t: continue
            k = repr((st['Name'], sorted(st.get('Properties', {}).items())))
            if k not in keys: keys[k] = len(self.pal); self.pal.append(st)
            if o is None: o = {'pos': list(p)}; self.nbt['blocks'].append(o)
            o['state'] = keys[k]
            o.pop('nbt', None)
            if t is not None: o['nbt'] = t
        return self.nbt
