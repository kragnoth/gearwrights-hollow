#!/usr/bin/env python3
"""Palette picker: measures the real textures (resource packs included) and picks blocks that sit well together.

  palette.py near <block> [n]             the n blocks closest in colour, calm ones first
  palette.py ramp <dark> <light> [steps]  a gradient between two blocks, one block per step
  palette.py sheet out.png <block>...     swatches side by side
Colours are compared in Lab, where equal distances look equally different. "busy" is how much a texture varies within itself:
calm blocks carry big walls, busy ones are for small doses."""
import json, os, pickle, re, sys
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image
import render
MODS = ('minecraft', 'create', 'rustandrebar', 'createdeco', 'supplementaries', 'caverns_and_chasms')
NOT = re.compile(r'(_ore|command_block|structure_block|jigsaw|spawner|shulker|infested|glazed|_leaves|_wool|coral|slime|bedrock|barrier|glass|grass_block|podzol|mycelium|'
                 r'casing|_lamp|lantern|crate|hay|melon|pumpkin|sponge|furnace|table|shipping|hull|mushroom|_block_of|tnt|farmland|_ice|snow|sand$|gravel|shelf|note|target|bee|dirt|raw_|budding|froglight|magma|door|present)')

def lab(rgb):
    c = np.asarray(rgb, float) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / np.array([.9505, 1, 1.089])
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def side(name):
    """the texture on the side of a full, solid block, or None"""
    ps = render.parts(name, {'axis': 'y', 'facing': 'north', 'lit': 'false', 'type': 'double', 'half': 'bottom', 'shape': 'straight', 'north': 'false', 'south': 'false', 'east': 'false', 'west': 'false'})
    if len(ps) != 1 or not isinstance(ps[0].get('model'), str): return None
    m = render.model(ps[0]['model'])
    if len(m['elements']) < 1: return None
    e = m['elements'][0]
    if [round(v) for v in e['from']] != [0, 0, 0] or [round(v) for v in e['to']] != [16, 16, 16]: return None
    t = (e.get('faces', {}).get('south') or {}).get('texture', ''); n = 0
    while t.startswith('#') and n < 9: t = m['textures'].get(t[1:], ''); n += 1
    if not t: return None
    im = render.texture(t)
    return None if (im[..., 3] < 250).any() else im[..., :3]

def table():
    out = {}
    for k in render.A:
        r = re.match(r'assets/([^/]+)/blockstates/(.+)\.json$', k)
        if not r or r[1] not in MODS or re.search(r'(_slab|_stairs|_wall|_fence)$', r[2]) or NOT.search(r[2]): continue
        n = f'{r[1]}:{r[2]}'; im = side(n)
        if im is None: continue
        l = lab(im); out[n] = (l.reshape(-1, 3).mean(0), float(l[..., 0].std()))
    return out

def near(T, b, n=12): return sorted(((float(np.linalg.norm(T[b][0] - c)), k, q) for k, (c, q) in T.items() if k != b), key=lambda e: e[0] + .3 * e[2])[:n]
def ramp(T, a, b, steps=5, calm=.35):
    A, B = T[a][0], T[b][0]; out = [a]
    for i in range(1, steps - 1):
        want = A + (B - A) * i / (steps - 1)
        out.append(min((k for k in T if k not in out and k != b), key=lambda k: np.linalg.norm(T[k][0] - want) + calm * T[k][1]))
    return out + [b]
def sheet(T, names, png, size=48):
    from PIL import ImageDraw  # names that are not full solid blocks are left out
    names = [n for n in names if n in T]
    o = Image.new('RGB', (len(names) * (size * 2 + 8), size * 2 + 26), (226, 232, 240)); d = ImageDraw.Draw(o)
    for i, n in enumerate(names):
        im = Image.fromarray(side(n).astype(np.uint8)).resize((size, size), Image.NEAREST)
        for x in (0, size):
            for y in (0, size): o.paste(im, (i * (size * 2 + 8) + x, y))
        d.text((i * (size * 2 + 8), size * 2 + 2), n.split(':')[1][:17], fill=0); d.text((i * (size * 2 + 8), size * 2 + 13), 'L%.0f busy %.0f' % (T[n][0][0], T[n][1]), fill=0)
    o.save(png)

if __name__ == '__main__':
    T = table(); a = sys.argv[1:]; f = lambda n: n if ':' in n else 'minecraft:' + n
    if a[0] == 'near':
        for d, k, q in near(T, f(a[1]), int(a[2]) if len(a) > 2 else 12): print(f'{d:5.1f}  busy {q:4.1f}  L {T[k][0][0]:3.0f}  {k}')
    elif a[0] == 'ramp': print('\n'.join(f'L {T[k][0][0]:3.0f} busy {T[k][1]:4.1f}  {k}' for k in ramp(T, f(a[1]), f(a[2]), int(a[3]) if len(a) > 3 else 5)))
    elif a[0] == 'sheet': sheet(T, [f(x) for x in a[2:]], a[1])
