#!/usr/bin/env python3
"""Quest pass: a reward that helps with the very next step instead of a little XP alone, a subtitle where there was none, and no goal that cannot be reached.
Ids, places, dependencies, XP and skill points stay. usage: quests_next_step.py     running it again changes nothing"""
import glob, hashlib, os, re
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../pack/overrides/config/ftbquests/quests/')
C, IE, V, F, NV, TB, CC = 'create:', 'immersiveengineering:', 'minecraft:', 'farmersdelight:', 'neovitae:', 'tarbound:', 'cultivar:'
# last six digits of the quest id: (reward item, how many, subtitle or None)
N = {
 # Awakening
 'B7F6CC': (None, 0, 'Everything starts on a table'), 'E6F3A4': (None, 0, 'Better than bare hands'), 'C98C1F': ('comforts:sleeping_bag_white', 1, None), '923606': (None, 0, 'Eight ingots and a plan'),
 'FB8871': (None, 0, 'A pot, a fire, a reason to come home'), 'AB3C58': (V+'iron_ingot', 4, 'Pickaxe, axe and shovel'),
 # Hearth & Harvest
 'B42AE6': (F+'tomato_seeds', 4, 'Chop it small'), 'CCB5EE': (V+'charcoal', 8, 'Six dinners at once'), 'DC6BC8': (F+'onion', 4, 'Cook with it, or swing it'), '8397C0': (F+'cooked_rice', 4, 'Wet feet, full bowls'),
 '757F79': (V+'wheat', 32, 'Dinner, and soon more of them'), 'DD2ED5': ('minersdelight:cave_carrot', 4, None), 'E96C9D': (V+'bone_meal', 16, None), '26A925': ('mynethersdelight:bullet_pepper', 4, None),
 # Marks of the Maker
 '24442A': ('hallmarked:smiths_scrap', 4, None), '83BCD1': ('hallmarked:smiths_stamp', 1, None), 'AEBEA8': (None, 0, 'The blank for every inlay'), '2EBFF5': (V+'obsidian', 4, None),
 '924FD5': (V+'emerald', 4, 'Small things that count'), '62767F': (V+'emerald', 16, None), 'DAF74B': (V+'echo_shard', 1, None),
 # Gears and Steam
 '1ECA7F': (None, 0, 'Rotation, and how to turn a corner'), '67F57B': (C+'andesite_alloy', 4, 'See what a machine is doing'), '6E9AD5': (C+'shaft', 8, 'Power from a stream'), '15421F': (C+'white_sail', 8, 'Power from a hill'),
 '691327': (C+'andesite_casing', 2, 'Flour, flint and dust'), '1B07DE': (C+'depot', 2, 'Flat is useful'), '665A34': (C+'andesite_funnel', 2, 'Let it travel by itself'), 'CF6943': (V+'soul_sand', 4, None),
 'E1D020': (C+'zinc_ingot', 8, 'Stir, then squeeze'), '87E60B': (V+'coal', 16, None), '9B0FA6': (C+'brass_funnel', 2, 'The body of a smart machine'), 'BB6732': (C+'polished_rose_quartz', 4, 'Parts that can decide'),
 'D5138B': (C+'golden_sheet', 4, None), 'C13269': (C+'brass_ingot', 4, 'A table as big as you need'), 'F0AA60': (C+'chute', 4, None), '493C97': (C+'copper_sheet', 8, 'Boil it, then use it'),
 'BF8B66': (C+'fluid_pipe', 8, 'Water where you want it'), '71B5C0': (C+'brass_hand', 1, 'Pick here, drop there'), '0F0C81': (C+'railway_casing', 4, None), '97455F': (C+'copper_diving_helmet', 1, 'Carry your own air'),
 'DECEE4': (C+'industrial_iron_block', 16, None),
 # Coke and Current
 '3EAA9E': (None, 0, 'Coal in, patience, coke out'), '68FE65': (IE+'treated_wood_horizontal', 8, 'Burns longer than coal'), '8B4584': (IE+'stick_treated', 8, 'Wood the weather cannot touch'), '9AFCBF': (IE+'blastbrick', 8, 'Two metals, one ingot'),
 '27D252': (IE+'coal_coke', 8, 'Your first steel'), 'A87C36': (IE+'wirecoil_copper', 4, 'Copper wire, small machines'), '9AE8C3': (IE+'component_iron', 2, None), '4BEBFE': (IE+'wirecoil_copper', 4, 'Save some for later'),
 'E8E625': (IE+'treated_wood_horizontal', 16, 'Power without fuel'), '8AD2CB': (V+'paper', 8, 'Where drawings become parts'), 'B98153': (None, 0, 'Joints and gears for big machines'), 'CC404E': (IE+'component_steel', 2, 'Frames for the next machines'),
 '058B66': (IE+'component_steel', 4, 'Frames for the biggest ones'), '67893A': (IE+'electron_tube', 2, None), 'FB9B18': (IE+'wirecoil_electrum', 4, 'Electrum carries more'), '7AF38C': (IE+'drillhead_iron', 1, 'A drill you carry'),
 '9D201F': (V+'bucket', 4, None), '6DBB58': (IE+'jerrycan', 1, 'Crude in, diesel out'), 'F88BC7': (IE+'stick_steel', 16, 'Steel rods, very fast'), '76CD65': (IE+'wirecoil_steel', 4, 'Keep your distance'),
 # Sparks and Sails
 '212C23': (V+'copper_ingot', 16, None), '93A5FF': (V+'iron_ingot', 8, None), '8AA3DE': ('create_new_age:copper_wire', 8, 'Turning becomes current'), '6CCBE0': (C+'brass_ingot', 4, 'Charge things with it'), 'A46723': ('create_new_age:copper_wire', 8, 'Current becomes turning'),
 '2940FB': (C+'electron_tube', 4, 'The same, with more push'), 'BD35A9': (C+'copper_sheet', 8, 'The sun does the boiling'), 'AFA114': (IE+'ingot_lead', 8, 'Respect it'), '057B01': (V+'experience_bottle', 8, None), '1E5793': (V+'book', 4, 'One book becomes many'),
 '66AFEA': (V+'blaze_powder', 8, None), '9200FB': (IE+'ingot_steel', 4, 'Thrust you can steer'), '996F30': (V+'coal', 32, None), '30228D': (IE+'component_iron', 2, None),
 # Crates and Conduits
 'D37B93': ('sophisticatedstorage:upgrade_base', 2, None), '79FEFF': ('sophisticatedstorage:upgrade_base', 1, 'Same barrel, more room'), '4833D6': ('sophisticatedstorage:storage_link', 1, 'One door to every chest'), 'DBE073': ('toms_storage:inventory_cable', 16, None),
 'C383A9': (V+'ender_pearl', 4, 'Your storage in your pocket'), '8FFD5E': (V+'hopper', 1, None), '341E16': ('sfm:labelgun', 1, None), '3BEEE8': (TB+'tallow', 8, None), '6C7564': (V+'hopper', 2, 'Junk out, drops in'),
 # Seed and Sprocket
 '54630A': (V+'bone_meal', 8, 'Every seed has parents'), 'E15640': (V+'glass_bottle', 4, None), '445B54': (C+'andesite_alloy', 4, None), '94BF06': (V+'paper', 4, 'Write down what works'), '8C7982': (V+'iron_nugget', 12, None), '071367': (V+'bone_meal', 8, 'The right tools for a small bed'),
 'F6F7F3': (V+'shears', 1, 'A copy, not a gamble'), '2FBD98': (V+'bone_meal', 16, None), 'D19093': (V+'glass', 4, 'A small greenhouse'), '2C420B': (C+'fluid_pipe', 4, None), 'C1F21E': (CC+'seed_meal', 8, None), 'E79AD3': (C+'andesite_casing', 2, 'A field that picks itself'),
 '61BE32': (CC+'seed_meal', 4, None), 'BE3DCC': (None, 0, 'A crop you can smelt'), 'EED7BF': (V+'redstone', 16, 'A crop that hums'), '516F61': (None, 0, 'Seven crosses to gold'), '56C9AA': (None, 0, 'Slow, and worth it'),
 # Wilds & Ruins
 'A15FCE': (V+'bread', 8, 'Find a kind of land'), 'BCD839': (V+'torch', 32, 'Find a kind of building'), '1DD9BC': (V+'candle', 8, 'The congregation left. The bell did not.'), 'E61BA6': (V+'golden_apple', 1, 'Someone nailed it shut'), '3C6B9D': (V+'scaffolding', 16, 'The way down gave out'),
 'C7FA2E': (V+'bone_meal', 8, None), 'D60EE3': (V+'bone_meal', 8, None), '33DDE5': (V+'honey_bottle', 2, None), '1A8009': (V+'cooked_beef', 8, None), '8BCBBD': ('caverns_and_chasms:silver_ingot', 4, None), '8FBC3B': ('caverns_and_chasms:spinel', 2, 'Small, blue and deep'),
 '299570': (None, 0, 'Follow the mast'),
 # Blood and Ritual
 'FA5E96': (V+'cooked_beef', 8, None), '7F41C9': (NV+'tabula_rasa', 4, None), '7123FE': (NV+'tabula_rasa', 4, None), 'D1ED8B': (NV+'tabula_rasa', 2, 'Read the altar, not your luck'), 'E654B9': (V+'redstone', 8, 'Water and lava on call'), '85CBCE': (NV+'rune_blank', 2, None),
 '884D37': (V+'redstone', 16, 'A second, deeper cup'), '5AABD0': (V+'coal_block', 2, None), '111BF1': (V+'iron_ingot', 4, 'Will needs somewhere to go'), '5F85BB': (V+'golden_carrot', 8, 'It grows as you feed it'), '730B68': (NV+'ritual_stone', 4, 'Stones in the right places'), '2F5DCB': (NV+'ritual_stone', 4, 'The key to every ritual'),
 '89D914': (V+'charcoal', 16, None), '3FBC04': (NV+'amethyst_dust', 8, 'Dust, salts and patience'), '057DBC': (V+'gold_ingot', 8, None), '5850C5': (V+'ender_pearl', 4, 'Trade two places'), 'EA04D2': (V+'gold_ingot', 2, None), '3719DC': (V+'iron_ingot', 4, None), '8F2976': (V+'glowstone_dust', 8, None),
 '79995D': (V+'leather', 4, None), 'F1E8AC': (V+'bone_meal', 16, None), 'FCCF0A': (NV+'ritual_stone', 4, None), 'A15350': (V+'quartz', 16, None), 'FA869C': (NV+'bloodstone_brick', 8, None), '9EC9AA': (V+'glowstone', 8, None), '50F73C': (V+'golden_apple', 2, None),
 # Tar and Spirits
 '91FB07': (V+'amethyst_shard', 2, None), '607708': (V+'candle', 4, 'Ask, and wait'), 'CFBB38': (TB+'tallow', 4, 'See what the tar keeps'), 'E5BA63': (V+'candle', 4, None), '78BCE6': (None, 0, 'Read it before you sign'), 'C13B60': (V+'candle', 8, 'A place to keep what you bound'), '2E0716': (TB+'tallow', 8, 'Someone to mind the pool'),
 '36EB13': (V+'copper_ingot', 8, 'The pool, from further off'), 'CAD67F': (V+'soul_sand', 4, None), 'D64487': (V+'flint_and_steel', 1, None), 'BDEA67': (V+'candle', 4, None), 'E5B2D2': (TB+'plant_wax', 8, None), '407A09': (TB+'votive_skull', 1, None), '014A22': (TB+'blank_contract', 1, None),
 'CE976A': (V+'copper_ingot', 8, None), '051EB9': (V+'ender_pearl', 4, None), '93C404': (V+'chorus_fruit', 8, None), '11BF6F': (TB+'tallow', 4, None), '620419': (V+'candle', 4, None), '80B619': (V+'copper_ingot', 8, None), '803CD3': (V+'bone', 12, None),
 # Into the Depths
 '2D4B6F': (V+'golden_boots', 1, None), '614213': (V+'fire_charge', 4, 'Kilns over the lava'), '3F27A2': (None, 0, 'A dead village with new owners'), '720E32': (None, 0, 'Eight fires to put out'), '228358': (V+'gold_ingot', 4, 'Deep, dark and blast-proof'), 'D29F30': (None, 0, 'Four scrap, four gold'), 'C314F1': (V+'soul_sand', 4, None),
 'C59E78': (V+'ender_eye', 2, 'Throw one. Follow it.'), '20D884': (V+'ender_eye', 2, 'The door is somewhere below'), '1FC0A4': (V+'glass_bottle', 8, 'Bring blocks and a bow'), 'C9FF46': (None, 0, 'What it was guarding is yours'),
 # The Incursion
 '754245': (V+'torch', 16, None), '9A0B1B': (V+'lantern', 1, None), 'DB7159': (V+'golden_apple', 1, None), 'BA9297': (V+'golden_carrot', 4, 'The crimson forest'), 'BEDC99': (V+'golden_carrot', 4, None), 'FDEDE0': (V+'echo_shard', 1, None), '9FAD3D': (V+'glowstone', 4, None), '279ED7': (V+'echo_shard', 1, None), '0682E5': (V+'lantern', 2, None),
 # Ender Engineering
 'E1E5E0': (V+'flint', 8, None), 'C6E8BD': (V+'iron_bars', 8, 'The shell of every machine'), 'E1717E': (V+'redstone', 8, 'Three slots, new metals'), '6E2372': (V+'coal', 32, 'Fire in, power out'), 'EA6AD7': (V+'flint', 8, None), '57F4C0': (None, 0, 'One alloy opens the next'), 'E1C0A9': ('enderio:conduit_binder', 8, 'Many lines, one block'),
 'A76C8C': ('enderio:energetic_alloy_ingot', 2, 'Faster, in small steps'), 'B8EAA1': (None, 0, 'Brighter metals'), '339A21': ('enderio:vibrant_alloy_ingot', 2, 'The fastest of the three'), 'ABD86B': (V+'soul_sand', 8, 'A metal that holds a soul'), '645A71': ('enderio:soul_vial', 2, 'A soul where you need one'), 'EE36A7': (V+'ender_pearl', 8, 'Look there, be there'),
 '187120': (V+'coal_block', 2, None), '0E7D35': (V+'diamond', 2, 'Clear, hard and hungry'), '68577E': (V+'chorus_fruit', 8, 'You can almost hear it'), 'A03951': (V+'nether_star', 1, 'Power with no end to it'),
 # Master of the Hollow
 '85364D': (V+'golden_carrot', 16, 'Five roads, one door'), '34DF69': (C+'brass_block', 4, 'Everything you built, turning'), '0CA8CD': (IE+'ingot_steel', 16, 'Everything you wired, humming'), '3B811D': (V+'golden_apple', 4, 'Everything you paid for'), 'F25F95': ('hallmarked:smiths_stamp', 4, 'Everything you forged'), '8BAFF7': (V+'ender_pearl', 16, 'Everything you brought back'),
}
GOAL = [('biome: "incision:eroded_yard"', 'biome: "minecraft:crimson_forest"')]  # that biome no longer generates here (config of kskills_perks); its creatures were moved to these
TEXT = {
 '1A3E1F30A5BA9297': ["Step into a &ccrimson forest&r in the Nether.", "Things with too many eyes crawl between the trees there now. As if the draught tore a wound Below and it healed wrong.", "Harrow's day book stops short of saying where her crew went."],
 '71AE846C5B761176': ["Put three &eskeleton cultists&r to rest. They walk the Nether wastes.", "They keep vigil with candles in their hands, and tend the wound like something sacred. Some of the Guild's crews never came back up."],
 '145E2E5CADBEDC99': ["Two &evile fangs&r on a stick make a burial knife. The seers of the crimson forest and the soul sand valley drop them.", "It is made for cutting away what the wound grows."],
}
lang = open(Q + 'lang/en_us.snbt').read(); done = set(); gave = named = goals = 0
for f in sorted(glob.glob(Q + 'chapters/*.snbt')):
    t = open(f).read(); o = t
    for a, b in GOAL: goals += t.count(a); t = t.replace(a, b)
    for q in re.findall(r'\n\t\t\tid: "([0-9A-F]{16})"\n', t):
        k = q[-6:]
        if k not in N: continue
        assert k not in done, k; done.add(k); item, n, sub = N[k]
        rid = '0' + hashlib.sha256(('next step ' + q).encode()).hexdigest()[:15].upper()
        if item and rid not in t:
            r = f'\n\t\t\t\t{{\n\t\t\t\t\tcount: {n}\n\t\t\t\t\tid: "{rid}"\n\t\t\t\t\titem: {{ count: 1, id: "{item}" }}\n\t\t\t\t\ttype: "item"\n\t\t\t\t}}'
            at = t.index(f'\n\t\t\tid: "{q}"\n'); end = t.index('\n\t\t}', at); b = t[at:end]
            m = re.search(r'\n\t\t\trewards: \[', b)
            if m: b = b[:m.end()] + r + '\n\t\t\t\t' + b[m.end():].lstrip()
            else: raise SystemExit('no rewards in ' + q)
            t = t[:at] + b + t[end:]; gave += 1
        if sub:
            line = f'\tquest.{q}.quest_subtitle: "{sub}"\n'; old = re.search(rf'\tquest\.{q}\.quest_subtitle: .*\n', lang)
            if old and old[0] != line: lang = lang.replace(old[0], line); named += 1
            elif not old: m = re.search(rf'\tquest\.{q}\.title: .*\n', lang); lang = lang[:m.end()] + line + lang[m.end():]; named += 1
    if t != o: open(f, 'w').write(t)
import json
for q, d in TEXT.items(): lang = re.sub(rf'(\tquest\.{q}\.quest_desc: ).*\n', lambda m: m[1] + '[' + ', '.join(json.dumps(x) for x in d) + ']\n', lang)
open(Q + 'lang/en_us.snbt', 'w').write(lang)
print(gave, 'rewards added,', named, 'subtitles written,', goals, 'goals repaired; not found:', sorted(set(N) - done))
