#!/usr/bin/env python3
"""Gives quests that only showed their chapter's icon one of their own, by title. Nothing else of a quest changes; rerunning changes nothing."""
import re
import quest_places as P
from pathlib import Path
CH = Path(__file__).resolve().parent.parent / 'pack/overrides/config/ftbquests/quests/chapters'
ICON = {k.strip(): v.strip() for k, v in (e.split('=') for e in '''
Wake the Wheel = minecraft:experience_bottle; Hearth and Home = minecraft:red_bed; The Grafting Frame = cultivar:cutting; New Growth = minecraft:bone_meal; Field Notes = minecraft:writable_book; Derelict Conservatory = minecraft:glass
Coal from the Soil = minecraft:coal; Iron in the Roots = minecraft:raw_iron; Live Wire = minecraft:redstone; Gilded Garden = minecraft:raw_gold; Diamonds in the Rough = minecraft:diamond; Complete Herbarium = cultivar:seed_vault
Gone Quiet = minecraft:cobweb; Old Paths = minecraft:dirt_path; Landmarks = minecraft:filled_map; Ruined Chapel = minecraft:bell; The Plague House = minecraft:brewing_stand; Collapsed Minehead = minecraft:minecart; Proving Grounds = minecraft:trial_key; Pathfinder = minecraft:spyglass; The Lay of the Land = minecraft:map
Every Forged Thing = minecraft:iron_sword; Inlay = minecraft:amethyst_shard; Unappraised = minecraft:suspicious_sand; Set It Right = minecraft:netherite_chestplate
Through the Gate = minecraft:obsidian; The Foundry = minecraft:magma_block; Scavenger Hold = minecraft:gilded_blackstone; The Wither = minecraft:nether_star; The Stronghold = minecraft:end_portal_frame; The End = minecraft:end_stone; Dragonslayer = minecraft:dragon_head
Weakened Blaze = minecraft:blaze_powder; Beyond the Veil = minecraft:crying_obsidian; The Long Road = minecraft:lantern
'''.replace('\n', ';').split(';') if '=' in e)}
ONLY = {'The Foundry': '6a3d5b7fcab349ba'}  # two quests have this name
if __name__ == '__main__':
    done = set()
    for f in sorted(CH.glob('*.snbt')):
        t = f.read_text()
        for i, (span, name, *_) in sorted(P.quests(t).items(), key=lambda q: -q[1][0][0]):
            if name not in ICON or ONLY.get(name, f.stem) != f.stem: continue
            q = t[slice(*span)]; new = f'\n\t\t\ticon: {{\n\t\t\t\tid: "{ICON[name]}"\n\t\t\t}}'; old = re.search(r'\n\t\t\ticon: \{.*?\}(?=\n)', q, re.S); assert old, name
            t = t[:span[0]] + q.replace(old[0], new, 1) + t[span[1]:]; done.add(name)
        f.write_text(t)
    print(len(done), 'icons; not found:', set(ICON) - done)
