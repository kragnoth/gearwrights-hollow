#!/usr/bin/env python3
"""Marks of the Maker (Hallmarked) and Seed and Sprocket (Cultivar): quest text that matches the mods' current versions, four more
Hallmarked quests, and goals that see the real deed (an inlay set, a piece tempered) through advancements instead of a tick box.
usage: quests_marks.py     running it again changes nothing"""
import itertools, json, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../pack/overrides/')
Q = R + 'config/ftbquests/quests/'; ADV = R + 'kubejs/data/gearwrights/advancement/marks/'
I = 'hallmarked.inlay.'
# what fits together on one piece: material name, and its group (one of each group)
KIND = {'tool': {'copper_wound': 'binding', 'quartz_honed': 'edge', 'flint_edged': 'edge', 'geared': 'mechanism', 'lapis_inlaid': 'fortune', 'resonant': 'reach', 'far_reaching': 'reach'},
        'bow': {'copper_wound': 'binding', 'restrung': 'string'}, 'shield': {'copper_wound': 'binding', 'riveted': 'plate'},
        'armor': {'copper_wound': 'binding', 'riveted': 'plate', 'padded': 'padding', 'protective_lacquer': 'ward', 'ember_tempered': 'ember', 'feathered': 'fall', 'sprung': 'fall', 'tide_etched': 'tide'},
        'bauble': {'gilt': 'gilt'}}
ALL = sorted({i for k in KIND.values() for i in k})
PAIRS = sorted({p for k in KIND.values() for p in itertools.permutations(k, 2) if k[p[0]] != k[p[1]]} - {p for p in itertools.permutations(('feathered', 'sprung', 'tide_etched'), 2)})  # boots against helmet or leggings

def adv(name, title, desc, icon, tests):
    """any one of the tests: a dict of item components that a piece in the inventory has"""
    d = {'parent': 'minecraft:adventure/root',
         'display': {'icon': {'id': icon}, 'title': title, 'description': desc, 'show_toast': False, 'announce_to_chat': False, 'hidden': True},
         'criteria': {k: {'trigger': 'minecraft:inventory_changed', 'conditions': {'items': [{'components': c}]}} for k, c in tests.items()},
         'requirements': [list(tests)]}
    os.makedirs(ADV, exist_ok=True); open(ADV + name + '.json', 'w').write(json.dumps(d, indent=1) + '\n')
inl = lambda *n: {'hallmarked:inlays': [I + x for x in n]}
adv('inlaid', 'Set an inlay', 'Smith\'s Stamp, gear and a material at a smithing table', 'hallmarked:smiths_stamp', {**{i: inl(i) for i in ALL}, **{'-'.join(p): inl(*p) for p in PAIRS}})
adv('two_inlays', 'Two inlays on one piece', 'Common gear has two slots', 'minecraft:smithing_table', {'-'.join(p): inl(*p) for p in PAIRS})
adv('lacquered', 'Armour with a honeycomb inlay', 'Lacquered: +1 Protection', 'minecraft:honeycomb', {**{'protective_lacquer': inl('protective_lacquer')}, **{'-'.join(p): inl(*p) for p in PAIRS if 'protective_lacquer' in p}})
adv('unappraised', 'Find an Unappraised piece', 'Its affixes are still asleep', 'hallmarked:assay_anvil', {'unappraised': {'hallmarked:unappraised': True}})
adv('tempered', 'Temper a piece at the Ashen Altar', 'Put a piece and an offering in the altar and strike it', 'hallmarked:ashen_altar', {'tempered': {'hallmarked:tempered': True}})
adv('sealed', 'Set an inlay with a Gearwright\'s Seal', 'It ignores slots and never comes off', 'hallmarked:gearwrights_seal', {i: {'hallmarked:sealed_inlay': I + i} for i in ALL})

F = Q + 'chapters/5ab79dc7fad446f7.snbt'; t = open(F).read()
goal = lambda i, a='': f'id: "{i}"\n\t\t\t\ttype: "checkmark"', lambda i, a: f'advancement: "{a if ":" in a else "gearwrights:marks/" + a}"\n\t\t\t\tcriterion: ""\n\t\t\t\tid: "{i}"\n\t\t\t\ttype: "advancement"'
for i, a in (('5C76E3B849A51F73', 'inlaid'), ('1634C5FACBE6184A', 'unappraised')):   # same task ids, so finished quests stay finished
    old, new = goal[0](i, a), goal[1](i, a); assert old in t or new in t, i; t = t.replace(old, new)
item = lambda i, id, n: f'\t\t\t\t{{\n\t\t\t\t\tcount: {n}\n\t\t\t\t\tid: "{i}"\n\t\t\t\t\titem: {{ count: 1, id: "{id}" }}\n\t\t\t\t\ttype: "item"\n\t\t\t\t}}\n'
if '0A11E5AA00000001' not in t:   # two blanks to go with the quartz and lapis the inlay quest already gives
    at = t.index('id: "6F66978E8F499CC8"'); k = t.index('rewards: [\n', at) + len('rewards: [\n'); t = t[:k] + item('0A11E5AA00000001', 'hallmarked:smiths_stamp', 2) + t[k:]
def quest(q, dep, icon, a, x, y, rew, xp, shape=''):
    global t
    if f'id: "{q}"' in t: return
    r = ''.join(item(f'0A11E5{q[-6:]}{n:04X}', id, c) for n, (id, c) in enumerate(rew, 1)) + f'\t\t\t\t{{\n\t\t\t\t\tid: "0A11E5{q[-6:]}00FF"\n\t\t\t\t\ttype: "xp"\n\t\t\t\t\txp: {xp}\n\t\t\t\t}}\n'
    b = (f'\t\t{{\n\t\t\tdependencies: ["{dep}"]\n\t\t\ticon: {{\n\t\t\t\tid: "{icon}"\n\t\t\t}}\n\t\t\tid: "{q}"\n\t\t\trewards: [\n{r}\t\t\t]\n{shape}'
         f'\t\t\ttasks: [{{\n\t\t\t\t{(goal[1] if a else goal[0])("0A11E5" + q[-6:] + "00AA", a)}\n\t\t\t}}]\n\t\t\tx: {x}d\n\t\t\ty: {y}d\n\t\t}}\n')
    end = t.rindex('\t]\n}'); t = t[:end] + b + t[end:]
TWO, ARM, ASH, SEAL = '2A11E5C0A1B2C301', '2A11E5C0A1B2C302', '2A11E5C0A1B2C303', '2A11E5C0A1B2C304'
quest(TWO, '6F66978E8F499CC8', 'minecraft:smithing_table', 'two_inlays', 6.0, -2.625, [('minecraft:honeycomb', 4), ('hallmarked:smiths_stamp', 2)], 60)
quest(ARM, TWO, 'minecraft:honeycomb', 'lacquered', 8.0, -2.625, [('minecraft:amethyst_shard', 8)], 60)
quest(ASH, '5D4DCC74CEDAF74B', 'minecraft:echo_shard', 'tempered', 8.0, -0.875, [('minecraft:ghast_tear', 2), ('hallmarked:smiths_scrap', 8)], 150)
quest(SEAL, '5286E4BAFA2210CD', 'minecraft:lapis_lazuli', 'sealed', 8.0, 0.875, [('minecraft:echo_shard', 2)], 200)
BOOK, RIGHT = '2A11E5C0A1B2C305', '2A11E5C0A1B2C306'
quest(BOOK, '6CFFD5378624442A', 'minecraft:writable_book', '', 0.0, -2.625, [('hallmarked:smiths_scrap', 2)], 20)
quest(RIGHT, '3995CD72FD8FED13', 'hallmarked:assay_anvil', 'hallmarked:set_right', 4.0, -4.375, [('hallmarked:smiths_stamp', 1), ('hallmarked:smiths_scrap', 4)], 60)
open(F, 'w').write(t)

TEXT = {  # quest: (title, subtitle, paragraphs); None keeps what is there
 # ---- Marks of the Maker
 '6CFFD5378624442A': (None, None, ["&6Every forged thing bears a mark.&r The first time a weapon, tool or piece of armour reaches your hands it may roll a &equality&r (Keen, Rusted, Masterful, Forsaken...) and a &egrade&r: Shoddy, Common, Journeyman, Masterwork or &6Gearwrought&r.",
   "&6Affixes&r come with the grade: none on Common, 1-2 on Journeyman, 3-4 on Masterwork, 5-6 on Gearwrought.",
   "&6Workmanship&r, 1 to 10, is how well the piece itself was made: its own damage, armour or draw. A fine iron sword can beat a poor diamond one. Hold &eShift&r on gear for the details.",
   "Got a &cForsaken&r or Shoddy one? Don't throw it away: a &eSmith's Stamp&r sets it right at the Assay Anvil."]),
 '3995CD72FD8FED13': (None, None, ["An anvil, a crafting table, obsidian and smooth stone. Set gear on top with &e2 Smith's Scrap&r, its repair material or obsidian, and strike the hammer to re-roll its mark.",
   "Workmanship stays as it was. So look for a well-made piece first, then strike it until the mark suits it.", "To be rid of a bad mark for certain, use a &eSmith's Stamp&r instead."]),
 '1786F1158583BCD1': (None, None, ["Put a piece of gear with no enchantments and no inlays in a &egrindstone&r and it salvages into scrap: 1 for Common, 2 for Journeyman, 4 for Masterwork, 8 for Gearwrought. Fine work gives a little more, poor work a little less.",
   "&e2 scrap&r re-roll a mark at the Assay Anvil. &e4 scrap&r press into a Smith's Stamp, enough to set one ruined piece right.", "Keep a well-made Common piece or two. They take the most inlays."]),
 '798301FF34AEBEA8': (None, None, ["Copper and paper make two (or press one from four scrap). Every inlay uses one up, and so does setting a ruined piece right at the Assay Anvil.", "They also turn up in village smithies, dungeons, mineshafts and pillager outposts."]),
 '6F66978E8F499CC8': ("Inlay", "Choose it, don't roll for it", ["At a &esmithing table&r: a Smith's Stamp, the gear, then a common material. The same material always gives the same bonus, so an inlay is never a gamble.",
   "&6Slots:&r Common 2, Journeyman 1, Masterwork 1. Shoddy and Gearwrought have none.",
   "&6Good first picks:&r quartz on a weapon (+1 Sharpness), lapis on a pickaxe or sword (+1 Fortune and Looting), honeycomb on armour (+1 Protection).",
   "The levels go on top of real enchantments, even past the usual limit: Fortune III with lapis works as Fortune IV.",
   "Changed your mind? A &egrindstone&r scrapes inlays off and leaves enchantments alone. The stamp and the material are lost."]),
 TWO: ("Two Slots, One Tool", "Why Common gear is worth keeping", ["Put &etwo inlays&r on one Common piece. They have to be different kinds: quartz and flint both make an edge, so only one of them fits.",
   "&6Sword or axe:&r quartz (+1 Sharpness) and lapis (+1 Looting).", "&6Pickaxe:&r lapis (+1 Fortune) and redstone (+8% digging speed).",
   "&6Bow:&r string (+4% arrow damage) and copper (+1 Unbreaking).", "&6Shield:&r iron nugget (+1 armour) and copper.", "JEI lists every inlay: press &eU&r on a Smith's Stamp."]),
 BOOK: ("The Gear Handbook", "Everything is written down in JEI", ["Point at an &eAssay Anvil&r in JEI and press &eU&r. The tabs along the top are the handbook: how marks, grades and appraisal work, then every mark, grade, affix, charm, gear set and unique with its numbers.",
   "&eU&r on a &egrindstone&r shows what gear salvages for.", "&eU&r on an &eAshen Altar&r shows each offering's odds.", "&eU&r on a &eMountebank's Coffer&r shows his parcels, their contents and what he pays.",
   "&eU&r on a &eSmith's Stamp&r lists the inlays.", "Tick this once you've had a look."]),
 RIGHT: ("Set It Right", "No more Forsaken netherite", ["Did good material come out &cForsaken&r, Rusted or Shoddy? Put it in the &eAssay Anvil&r with &eone Smith's Stamp&r and strike the hammer.",
   "A bad mark becomes one that isn't bad, and a Shoddy piece becomes Common or better. Both are fixed in one strike.",
   "&6One stamp for anything:&r a wooden sword, a netherite paxel, armour, bows, shields and trinkets. Enchantments and inlays stay.",
   "Gear that needs it says so in its tooltip. A stamp does nothing to sound gear, and nothing can change a piece the Ashen Altar has sealed."]),
 ARM: ("Dressed for the Job", "Pick by where you're going", ["Start with &ehoneycomb&r on any piece of armour: +1 Protection. It works on all four.",
   "&6Second slot, by journey:&r", "Into the Nether: blaze powder, 15% less time on fire.", "Against heavy hitters: iron nugget (+1 armour) or leather (4% less knockback).",
   "Climbing and mines: on boots, feather (15% less fall damage) or slime ball (two more blocks of safe fall).", "Under water: prismarine shard, for breath on a helmet or faster swimming on leggings."]),
 '67F3C299352EBFF5': (None, None, ["Masterwork and better gear found in ruins and on monsters arrives &eUnappraised&r, its affixes asleep. A loot beam marks it. Pick one up.",
   "Strike it at the &eAssay Anvil&r to wake it. That's free, and the Ashen Altar won't take it before you do.", "The ruins of the &2Wilds&r and the champions that walk them are the place to look."]),
 '7535F0144D924FD5': (None, None, ["Emerald and gold. Rings and amulets carry bauble qualities of their own.", "A &egold nugget&r inlay adds +0.25 luck, and luck improves the grade and workmanship of what you find."]),
 '5D4DCC74CEDAF74B': (None, None, ["Crying obsidian, polished blackstone and candles. It gambles a graded piece for a better one, and it takes each piece &conly once&r.",
   "&6What you offer sets the odds&r (better grade / forbidden affix / flaw / nothing):", "&d8 amethyst shards:&r 10 / 5 / 15 / 70%. Cheap, and mostly harmless.", "&64 blaze powder:&r 20 / 15 / 45 / 20%. For gear you wouldn't miss.",
   "&f2 ghast tears:&r 15 / 40 / 30 / 15%. The way to a forbidden affix.", "&31 echo shard:&r 40 / 25 / 20 / 15%. The best there is; keep it for the piece that matters.", "A &cforbidden affix&r is strong and has a price. A flaw is only a flaw."]),
 ASH: ("Into the Ash", "Finish it first. Then let go.", ["&cAfterwards the piece is sealed&r: no more inlays, no Seal, no re-rolled mark. So do things in this order:",
   "&e1.&r Appraise it, and re-roll the mark until you like it.", "&e2.&r Set the inlays, and the Gearwright's Seal if you have one. They stay on, whatever the ash decides.", "&e3.&r Then the altar: put in the piece and an offering. It shows the odds for that piece before you strike.",
   "&6Workmanship tips the odds.&r With an echo shard, a piece at 1 goes well half the time; at 10, three times in four.",
   "&6Worth knowing:&r a Common piece with two inlays that goes up a grade keeps both, though Journeyman only has one slot. A new grade re-rolls affixes and workmanship, so a piece with a mark you love may be better left alone.",
   "Echo shards lie in the ancient cities and in the Guild's digs in the deep dark. Shadow steel wants them too."]),
 '5286E4BAFA2210CD': (None, None, ["A Smith's Stamp with a Nether Star or the Dragon Egg. Or do it the Guild's way: with shadow steel and refined radiance.", "It sets &eone extra inlay&r on any grade, even Gearwrought, which has no slots of its own."]),
 SEAL: ("Under Seal", "One per piece, for good", ["Use the Seal at the smithing table in place of a stamp.", "It ignores slots and it may &erepeat&r an inlay: lapis twice is +2 Fortune and +2 Looting.",
   "&cOne per piece, and no grindstone takes it off.&r So give it to gear you'll keep: a Gearwrought find, a set piece, or the blade you're about to take to the Ashen Altar.",
   "&6Suggestions:&r lapis on the pickaxe that mines your diamonds, quartz on your best sword, honeycomb on a chestplate."]),
 # ---- Seed and Sprocket, for Cultivar 0.2.28
 '4AF_A': None}
TAIL = {  # by the last six digits, for chapters whose ids are looked up
 '54630A': ["Grow a crop on a trellis and harvest it (right-click when mature). You get Cultivar Seeds, each with its own genome. The higher its &cStrength&r, the more seeds.", "A seed's stats stay &ehidden&r until it's assayed. Seedlings of two assayed parents show theirs at once. For a growing crop, wear Create's &6Engineer's Goggles&r."],
 '681B89': ["Right-click the &eside&r of an empty trellis with another trellis to make a &6grafting frame&r.", "Set it between plants. With one mature neighbour it may &aclone&r; with two it &acrosses&r them, mixing their alleles. If a second parent is still growing, the frame waits for it.", "Right-click the seedling to take its seed. The frame stays, ready for the next one.", "Parents and frame share light, so every cross has a light level all three can live with. Tick this once your first frame is set."],
 'E15640': ["A book, a brass nugget and a wheat seed. The Ledger records every species you study and the mutations that link them. Once you know &eboth parents&r, JEI shows what they can become.", "Knowledge belongs to &eyou&r and survives death. Carrying or reading a Ledger merges it both ways, so a shared Ledger teaches its reader."],
 '445B54': ["Glass panes, an electron tube, a shaft and brass casing. Turn it with a cogwheel beside it or a shaft below, load seeds and it &ereveals their stats&r: faster with more RPM.", "It also reads the &ehidden value&r behind each stat, which the children can inherit. Two seeds that both show 8 can hide a 7 or a 2.", "Load a Ledger as well, and every species that passes through is recorded. Assayed seeds can be sorted by Create filters."],
 '2FBD98': ["A satchel holds one species, sorted by genome, and picks up matching seeds. Hold it in either hand while you harvest and the &eseeds go straight in&r: more of them with Strength.", "Fit a &6Brass Dial&r and the satchel plants the best seed for the dial's stat and can cull the worst into a composter. Sneak-right-click cycles the stat."],
 'D19093': ["A glass bell for one trellis. The crop grows a little faster and its soil counts as one step wetter. A blaze burner, campfire or magma block beside the soil dries it a step.", "&aLucky weeds&r (rust-rot, bog-rot, sour moss and six more) turn up now and then beside a crop. They do no harm: let one ripen and right-click it for a gift. &6Weedbane&r keeps a tidy field free of them."],
 '23E223': ["A beehive within 5 blocks of your frames boosts crossing and mutation rates. The fuller the hive's honey, the stronger the effect.", "Harvesting the honey resets it, so you can have honey or pollination, not both at once."],
 '61BE32': ["Broken iron-frame glasshouses and lean-tos, overgrown with weeds. Their chests hold Ledgers, gardening tools, cloches, brass scraps and seeds for crops that are hard to find: torchflower, pitcher pods, nether wart, cocoa."],
 'F16BE5': ["The resource line starts with stepping-stone blooms: Bonecap (wheat × red mushroom, light 12 or less) and Inkcap (brown mushroom × sugar cane, on wet soil). &8Coalroot&r is Inkcap × Bonecap in dim light (10 or less).", "Bone meal and seed meal speed these plants up, but only growth the plant did &eby itself&r yields metals and gems.", "Once you know both parents, JEI's Crossbreeding page shows the cross."],
 'BE3DCC': ["&7Ferrous Bloom&r: Rustwort × Coalroot, in dim light (10 or less). It drops &ecrushed raw iron&r straight into Create's washing chain.", "Rustwort is Coalroot × Flintwort on watery soil; Flintwort is Bonecap × Cactus on dry ground."],
 'EED7BF': ["&cRedstone Fern&r: Brimstone Puff × Madder Root, in dim light (10 or less). Brimstone Puff needs Coalroot × Nether Wart on dry ground."],
 '516F61': ["&6Aurum Thistle&r, seven crosses deep: Brassleaf (crushed zinc) × Silkweed, on dry soil.", "Brassleaf is Verdigris Vine (crushed copper) × Ferrous Bloom."],
 'F45826': ["&6Planter Beds&r (andesite) are pipe-fed growing stations. Touching beds form one plot. Feed soil, seeds, fertilizer, trellises and water, and they plant, water, harvest and swap in better seeds. Under a grafting frame a bed becomes a &ebreeder&r that banks every newborn.", "Beds breed a stat up to &e8&r. For a 9 or 10, cross by hand on a grafting frame; the beds will keep and copy it.", "&6Trial Beds&r (brass) are research plots: feed them seeds and a Ledger and they record every mutation they find. A full 9×9 also turns up bonus discoveries."],
}
del TEXT['4AF_A']
L = Q + 'lang/en_us.snbt'; lang = o = open(L, encoding='utf-8').read()
for k, d in TAIL.items():
    q = set(re.findall(rf'quest\.([0-9A-F]{{10}}{k})\.title', lang)); assert len(q) == 1, (k, q); TEXT[q.pop()] = (None, None, d)
def put(key, val, after):
    global lang
    line = f'\t{key}: {val}\n'; m = re.search(rf'\t{re.escape(key)}: .*\n', lang)
    if m: lang = lang[:m.start()] + line + lang[m.end():]
    else: lang = lang[:after] + line + lang[after:]
    return lang.index(line) + len(line)
s = lambda x: json.dumps(x, ensure_ascii=False); at = lang.index('\tchapter.6A3D5B7FCAB349BA.title')
for q, (a, b, d) in TEXT.items():
    if a: at2 = put(f'quest.{q}.title', s(a), at)
    else: at2 = re.search(rf'\tquest\.{q}\.title: .*\n', lang).end()
    if b: at2 = put(f'quest.{q}.quest_subtitle', s(b), at2)
    put(f'quest.{q}.quest_desc', '[' + ', '.join(map(s, d)) + ']', at2); at = lang.index('\tchapter.6A3D5B7FCAB349BA.title')
open(L, 'w', encoding='utf-8').write(lang)
# kelp asked for exactly flooded ground; Cultivar's own water crosses now take watery or wetter
K = R + 'kubejs/data/minecraft/cultivar/mutation/kelp.json'; d = json.load(open(K))
for c in d['conditions']:
    if c['type'] == 'cultivar:humidity' and c['value'] == 'flooded': c['value'], c['comparison'] = 'watery', 'at_least'; json.dump(d, open(K, 'w'), indent=2)
print(len(TEXT), 'quests written,', len(ALL), 'inlays,', len(PAIRS), 'pairs')
