"""Where the quests stand in their scenes. `a name: x, y` in steps from the picture's top left corner; quests are found by their title.

`settle` moves them a little apart where a line would run through a quest or two stand too close. It always gives the same answer.
"""
import math, random, re
from pathlib import Path
LANG = Path(__file__).resolve().parent.parent / 'pack/overrides/config/ftbquests/quests/lang/en_us.snbt'
SIZE = dict(awakening=(20, 11), hearth=(20, 11), seed=(26, 13), wilds=(24, 13), marks=(24, 12), depths=(22, 12), gears=(28, 13), coke=(28, 13), sparks=(22, 12), crates=(20, 11), blood=(32, 13), tar=(28, 13), ender=(26, 12), master=(18, 11), incursion=(28, 13), night=(22, 12))
PLACES = dict(
awakening='''Awaken: 2.4, 7.2; Wake the Wheel: 4.4, 4.6; Workbench: 5.4, 8.2; Stone Age: 7.8, 7.0; Hearth and Home: 7.6, 9.4; Pack Mule: 7.2, 5.0; Iron Resolve: 10.4, 7.0; Something Warm: 12.8, 9.3; One Tool to Dig Them All: 13.2, 5.0; Waystone: 11.6, 3.4; The Hum of Gears: 16.4, 9.0''',
hearth='''Kitchen Knife: 6.0, 6.9; Cutting Board: 3.1, 7.2; Hot Stove: 17.3, 8.4; Spice of Life: 4.6, 3.6; Skillet: 16.0, 5.4; Rich Soil: 7.6, 4.6; Miner's Lunch: 14.2, 7.0; Rustic Fare: 1.5, 5.2; Cooking in Hell: 18.6, 5.4; Paddy Field: 9.5, 2.2; Market Day: 11.6, 4.2; Feeding Trough: 14.3, 3.4; Head Chef: 11.8, 6.6''',
seed='''Something to Climb: 1.5, 9.8; A Seed with a Story: 4.0, 8.0; Derelict Conservatory: 1.4, 7.4; The Grafting Frame: 7.0, 7.6; Botanical Ledger: 7.4, 5.6; Iron Trellis: 5.8, 10.0; Gardener's Kit: 1.8, 5.0; Seed Satchel: 3.8, 3.4; Sprinkler: 8.4, 3.4; Mechanical Harvest: 5.8, 1.9; New Growth: 9.6, 6.8; Assaying Engine: 11.0, 4.8; Take a Cutting: 1.6, 2.8; Bell Cloche: 7.8, 9.6; Pollinators: 5.6, 5.6; The Cull Loop: 3.6, 1.3; Field Notes: 13.6, 5.4; Coal from the Soil: 10.0, 8.8; Self-Tending: 14.0, 2.8; Iron in the Roots: 13.0, 8.3; Live Wire: 16.6, 9.6; Gilded Garden: 20.4, 8.1; Diamonds in the Rough: 23.8, 7.6; Complete Herbarium: 23.0, 4.0''',
wilds='''The Lay of the Land: 2.0, 9.6; Nature's Compass: 4.6, 6.4; Gone Quiet: 5.6, 8.7; Silver Underground: 1.8, 11.9; Proving Grounds: 5.4, 10.8; Explorer's Compass: 10.6, 3.2; Old Paths: 7.4, 7.2; Landmarks: 10.3, 8.5; Giants of the Coast: 1.7, 5.2; Rosewood and Dunes: 2.9, 3.0; Maple Season: 5.2, 2.4; Frostbitten: 7.2, 4.0; Spinel: 4.3, 12.2; Ruined Chapel: 12.0, 6.5; The Plague House: 14.4, 7.0; Collapsed Minehead: 9.6, 6.2; Pathfinder: 19.8, 9.8''',
marks='''Every Forged Thing: 3.5, 4.6; The Gear Handbook: 1.5, 2.6; Assay Anvil: 11.8, 6.7; Smith's Stamp: 7.2, 7.7; Baubles: 6.2, 2.8; The Mountebank: 3.6, 10.9; Smith's Scrap: 10.0, 4.6; Inlay: 9.6, 9.0; Unappraised: 15.6, 6.0; Sworn Parcel: 6.4, 11.0; Set It Right: 12.8, 4.3; Ashen Altar: 20.9, 7.1; Gearwright's Seal: 16.6, 8.9; Two Slots, One Tool: 11.8, 10.9; Dressed for the Job: 14.6, 11.0; Into the Ash: 21.8, 4.4; Under Seal: 18.0, 11.0''',
depths='''Through the Gate: 1.7, 5.4; The Foundry: 4.7, 3.8; Scavenger Hold: 4.9, 5.9; Ancient Debris: 3.8, 9.0; Blaze Hunter: 7.6, 2.6; Netherite: 6.8, 9.2; Three Skulls: 7.8, 5.2; The Wither: 10.6, 5.4; Eyes of Ender: 10.6, 2.6; The Stronghold: 13.5, 5.4; The End: 17.6, 8.4; Dragonslayer: 15.9, 2.1''',
gears='''The Wrench: 2.0, 5.2; Shafts and Cogs: 4.6, 6.4; Engineer's Goggles: 1.6, 7.6; Andesite Casing: 7.0, 7.3; Turn the Water: 2.6, 10.0; Catch the Wind: 5.0, 4.0; Belts: 6.6, 11.0; Millstone: 9.4, 8.8; Press On: 9.4, 6.2; Bulk Processing: 11.6, 8.6; Mixing: 11.6, 5.0; Blaze Burner: 14.0, 5.8; Brass Age: 16.0, 4.6; Steam Power: 22.2, 9.5; Brass Casing: 18.2, 6.0; Electron Tubes: 17.8, 3.4; Deployer: 20.2, 3.0; Mechanical Crafters: 20.6, 5.0; Plumbing: 19.9, 7.1; Make It Pretty: 17.4, 9.4; Precision Mechanism: 22.8, 2.8; Crushing Wheels: 23.0, 5.0; Backtank: 21.8, 7.0; Mechanical Arm: 26.0, 7.2; All Aboard: 25.6, 1.8; Master Engineer: 25.8, 4.3''',
coke='''Engineer's Hammer: 1.6, 5.6; Coke Oven: 2.8, 8.4; Alloy Kiln: 4.2, 6.0; Iron Components: 3.6, 2.8; Coal Coke: 5.2, 8.6; Treated Wood: 8.8, 11.2; Low Voltage: 6.8, 6.5; Blast Furnace: 7.6, 8.8; Kinetic Dynamo: 10.1, 5.3; Steel: 10.0, 8.8; Wind and Water: 11.8, 7.2; Engineer's Workbench: 13.0, 11.6; Steel Components: 12.6, 8.7; Light Engineering: 15.7, 5.0; Mining Drill: 15.4, 11.0; Accumulator: 17.6, 2.6; Heavy Engineering: 18.2, 6.6; Vacuum Tubes: 19.8, 9.0; Medium Voltage: 21.3, 4.4; Petroleum: 22.9, 8.9; Refined Fuels: 25.2, 10.0; Railgun: 23.6, 6.6; Tesla Coil: 23.8, 2.4; Chief Engineer: 26.0, 5.0''',
sparks='''Second Tier: 1.9, 5.2; Copper Wire: 1.9, 8.0; Blaze Enchanter: 5.4, 6.4; Thrusters: 4.6, 4.4; Biplane: 15.2, 9.9; On the Road: 8.6, 11.0; Generator: 4.9, 8.5; Printer: 8.6, 6.0; Vectored Thrust: 7.0, 2.1; Energiser: 8.2, 7.8; Electric Motor: 8.0, 9.5; Advanced Motor: 11.8, 7.6; Solar Heat: 19.3, 2.4; Fission: 15.4, 6.2; Electrified: 19.2, 7.6''',
crates='''A Place for Everything: 2.3, 6.2; Upgraded Barrel: 6.2, 1.9; Terminal Access: 7.0, 5.4; Pipes: 4.2, 4.1; Tar Storage: 5.0, 9.0; Odds and Ends: 8.6, 8.9; Storage Controller: 10.4, 1.9; Wireless Terminal: 11.0, 6.4; Factory Manager: 11.4, 4.2; Quartermaster: 15.4, 4.8''',
blood='''Beyond the Veil: 1.9, 5.6; Scriptura Vitae: 1.9, 2.9; Ara Vitae: 3.5, 8.3; First Blood: 6.0, 6.8; Tabula Rasa: 6.4, 8.9; Tabula Vitae: 8.4, 5.2; Tier One: 9.0, 8.0; Hellfire Forge: 8.6, 10.6; Divination: 10.4, 3.6; Discipulus Orb: 12.5, 8.0; Petty Spiritus Gem: 11.4, 10.2; Incense Altar: 10.4, 6.3; Throwing Daggers: 10.6, 12.0; Elemental Sigils: 13.0, 3.2; Sentient Sword: 14.6, 10.0; Master Ritual: 14.9, 6.6; Blood Lantern: 12.0, 5.8; Sigil of Holding: 15.4, 4.0; Activation Crystal: 17.2, 5.4; Athanor: 17.0, 9.8; Aspectum Omnia: 14.0, 11.9; Sigil of the Green Grove: 14.6, 1.6; Ritual Awakening: 19.5, 4.6; Veneficus Orb: 19.5, 8.1; A Crack in the Veil: 22.0, 5.0; Teleposer: 22.0, 10.3; Lex Vitae: 22.6, 8.4; Forged in the Pit: 23.8, 2.8; Bloodstone: 24.4, 5.0; Deus Inscription: 25.0, 9.4; Magus Orb: 26.2, 6.6; Dominus Orb: 28.5, 8.0; Crystal Cluster: 30.2, 5.8; Divinus Orb: 29.2, 3.3''',
tar='''A Weakened Soul: 3.9, 7.2; Black Tar: 5.6, 9.2; Someone Was Here: 3.2, 10.6; A Coin for the Box: 7.4, 11.2; Dead Air: 9.4, 10.9; The Sexton's Count: 11.0, 11.8; Bottled Void: 6.4, 6.0; Spirit Board: 8.2, 7.7; Scrying Font: 9.8, 6.0; Weakened Blaze: 10.5, 8.8; Feeding Time: 9.8, 3.6; Blank Contract: 12.3, 5.6; Scorched Earth: 13.0, 9.6; Reliquary: 13.6, 7.4; Work Order: 16.4, 4.8; Steward: 17.0, 7.0; Votive Skull: 16.9, 9.6; Sixteen Candles: 15.0, 10.9; Someone's Watching: 19.5, 2.6; Tar Antenna: 19.6, 5.8; Bone Library: 20.2, 8.6; Can You Hear Me Now?: 22.5, 6.6; Here and Not: 25.4, 5.6''',
ender='''Grains of Infinity: 2.6, 6.6; Void Chassis: 4.9, 5.6; Alloy Smelter: 8.8, 7.1; Stirling Generator: 7.4, 4.6; SAG Mill: 5.9, 3.0; The Alloy Ladder: 10.8, 5.4; Conduits: 12.9, 3.1; Capacitors: 12.9, 7.0; Energetic and Vibrant: 15.0, 5.6; Octadic Capacitor: 17.4, 4.0; Soularium: 17.6, 5.8; Crude Steel: 16.3, 7.6; Soul Binder: 19.8, 4.6; Staff of Travelling: 21.4, 2.8; Crystalline Alloy: 19.8, 7.6; Melodic Alloy: 21.6, 6.0; Stellar Alloy: 23.5, 7.4; Stellar Infinity Generator: 24.2, 4.2''',
master='''The Long Road: 9.0, 8.4; Gears: 2.5, 4.8; Current: 5.7, 5.8; Mark: 9.0, 6.1; Blood: 12.3, 5.8; Void: 15.5, 4.8; Master of the Hollow: 9.0, 3.3''',
incursion='''Smoke on the Horizon: 2.0, 5.6; The Penitent: 4.6, 4.0; Quarantine: 5.0, 5.8; The Apprentice: 4.4, 7.8; What the Foundry Leaves: 4.6, 10.2; The Gatehouse: 9.1, 6.8; Requisitions: 11.6, 4.4; Station Below: 12.0, 8.2; The Wound Below: 11.9, 10.3; Those Who Stayed: 9.4, 11.7; Burial Knife: 14.2, 11.7; The Tidewell: 14.6, 2.8; The Listening Post: 15.0, 5.0; The Foundry: 20.0, 8.9; Far Station: 14.6, 6.9; Draught Condensate: 22.5, 8.0; Steeped in the Beyond: 24.0, 6.2; Fired from Below: 24.4, 9.8; The Guild's Own Mark: 25.9, 7.8; What They Opened: 26.2, 4.4; The Escapement: 26.3, 1.6''',
night='''A Blight in a Bottle: 2.2, 8.2; Spoil the Ground: 4.9, 8.4; Looking Down on Soil: 6.6, 6.2; Half a Step Up: 7.6, 8.4; Season to Taste: 6.5, 10.4; Second Opinion: 7.8, 3.8; Watching the Dark: 9.9, 5.3; The Grinder Head: 10.7, 8.4; Dry-Land Divers: 9.4, 10.7; Nowhere to Blink: 11.8, 10.8; A Light That Lies: 12.4, 3.4; Night on a Hook: 14.4, 5.3; First Shift: 13.8, 8.4; Making Quota: 16.4, 8.4; The Foundry's Own Stock: 18.9, 8.0''')
def quests(text):
    """{id: (span in the file, title, what it needs, size)}"""
    title = dict(re.findall(r'quest\.([0-9A-F]{16})\.title: "(.*)"', LANG.read_text())); out = {}
    for m in re.finditer(r'\n\t\t\{.*?\n\t\t\}', text[text.index('\tquests: ['):], re.S):
        q = m[0]; i = re.search(r'\n\t\t\tid: "(\w+)"', q)[1]; d = re.search(r'\n\t\t\tdependencies: \[(.*?)\]', q, re.S); s = re.search(r'\n\t\t\tsize: ([\d.]+)', q); o = text.index('\tquests: [')
        out[i] = ((m.start() + o, m.end() + o), title[i], re.findall(r'\w{16}', d[1]) if d else [], float(s[1]) if s else 1)
    return out
def away(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; k = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1))); return math.hypot(p[0] - a[0] - k * dx, p[1] - a[1] - k * dy)
def cost(i, pos, goal, lines, size, W, H):
    p = pos[i]; c = .12 * math.dist(p, goal[i]) ** 2 * (1 + 2 * (size[i] > 1)); c += 40 * sum(max(0, lo - v) + max(0, v - hi) for v, lo, hi in ((p[0], 1, W - 1), (p[1], 1, H - 1)))
    for j in pos:
        if j != i: c += 30 * max(0, .9 + .55 * (size[i] + size[j]) / 2 * 1.1 - math.dist(p, pos[j]))
    for a, b in lines:
        if i not in (a, b): c += 25 * max(0, .42 + .36 * size[i] - away(p, pos[a], pos[b]))
        else: c += sum(25 * max(0, .42 + .36 * size[j] - away(pos[j], pos[a], pos[b])) for j in pos if j not in (a, b))
    return c
def settle(goal, lines, size, W, H):
    r = random.Random(3); pos = dict(goal)
    for n in range(260):
        step = .9 * (1 - n / 260) + .05
        for i in pos:
            old, c = pos[i], cost(i, pos, goal, lines, size, W, H)
            for _ in range(3):
                keep = pos[i]; pos[i] = (old[0] + r.uniform(-step, step), old[1] + r.uniform(-step, step)); k = cost(i, pos, goal, lines, size, W, H)
                if k < c: c = k; old = pos[i]
                else: pos[i] = keep
    return pos
def move(text, name, W, H):
    Q = quests(text); want = {k.strip(): tuple(float(v) for v in p.split(',')) for k, p in (e.rsplit(':', 1) for e in PLACES[name].split(';'))}; by = {q[1]: i for i, q in Q.items()}
    assert set(by) == set(want), (name, set(by) ^ set(want)); goal = {by[k]: p for k, p in want.items()}; size = {i: q[3] for i, q in Q.items()}; lines = [(d, i) for i, q in Q.items() for d in q[2] if d in Q]
    pos = settle(goal, lines, size, W, H); bad = [(Q[i][1], Q[a][1], Q[b][1]) for a, b in lines for i in pos if i not in (a, b) and away(pos[i], pos[a], pos[b]) < .3 + .3 * size[i]]; near = [(Q[a][1], Q[b][1]) for a in pos for b in pos if a < b and math.dist(pos[a], pos[b]) < 1.15]
    print(f'   {name}: furthest from its place {max(math.dist(pos[i], goal[i]) for i in pos):.1f}, lines over a quest {bad}, too close {near}')
    for i, (span, *_) in sorted(Q.items(), key=lambda q: -q[1][0][0]):
        q = text[slice(*span)]; x, y = (round(v * 8) / 8 for v in (pos[i][0] - W / 2, pos[i][1] - H / 2)); q = re.sub(r'\n\t\t\tx: [^\n]*', f'\n\t\t\tx: {x}d', q); q = re.sub(r'\n\t\t\ty: [^\n]*', f'\n\t\t\ty: {y}d', q); text = text[:span[0]] + q + text[span[1]:]
    return text
