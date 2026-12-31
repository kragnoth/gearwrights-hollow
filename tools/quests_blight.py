#!/usr/bin/env python3
"""The Night Shift: quest chapter for Blightworks 1.3 (loam, Low Belts, Grinder Head), with goals that see the real deed.
Writes the chapter, its text and its advancements; the grinder kills are counted in kubejs/server_scripts/progression/80_night_shift.js.
usage: quests_blight.py     running it again changes nothing"""
import json, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../pack/overrides/'); Q = R + 'config/ftbquests/quests/'
ADV = R + 'kubejs/data/gearwrights/advancement/night_shift/'; CH = '2B1160A7D0B9F4A2'; B = 'blightworks:'

# ---- advancements
def adv(name, title, desc, icon, criteria):
    d = {'parent': 'minecraft:adventure/root',
         'display': {'icon': {'id': icon}, 'title': title, 'description': desc, 'show_toast': False, 'announce_to_chat': False, 'hidden': True},
         'criteria': criteria, 'requirements': [list(criteria)]}
    os.makedirs(ADV, exist_ok=True); open(ADV + name + '.json', 'w').write(json.dumps(d, indent=1) + '\n')
def used(items, location):
    """an item used on a block; the block is looked at after the use"""
    return {'trigger': 'minecraft:item_used_on_block', 'conditions': {'location': [location, {'condition': 'minecraft:match_tool', 'predicate': {'items': items}}]}}
at = lambda block, **k: {'condition': 'minecraft:location_check', 'predicate': {'block': {'blocks': block}, **k}}
beside = lambda x, z: {'condition': 'minecraft:location_check', 'offsetX': x, 'offsetZ': z, 'predicate': {'block': {'blocks': B + 'low_belt'}}}
ENDS = [B + 'low_shaft', B + 'low_gear']; SOIL = '#' + B + 'loam'
adv('blighted_soil', 'Make Grave Loam', 'Witherbile on dirt or grass', B + 'grave_loam', {'used': used(B + 'witherbile', at(B + 'grave_loam'))})
adv('lens', 'Read loam through a Blight Lens', 'Right-click loam with it', B + 'blight_lens', {'used': used([B + 'blight_lens', B + 'lensed_goggles'], at(SOIL))})
adv('belt', 'Connect a Low Belt', 'A connector on both ends', B + 'low_belt_connector', {'joined': used(B + 'low_belt_connector', {'condition': 'minecraft:all_of', 'terms': [at(ENDS), {'condition': 'minecraft:any_of', 'terms': [
    *(beside(x, z) for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1))), *({'condition': 'minecraft:location_check', 'predicate': {'block': {'blocks': ENDS, 'state': {k: 'true'}}}} for k in ('link_neg', 'link_pos'))]}]})})
KIND = {'slime': 'minecraft:slime_ball', 'magma': 'minecraft:magma_cream', 'frozen': 'minecraft:blue_ice', 'drowned': 'minecraft:kelp', 'ender': 'minecraft:chorus_fruit'}
turn = lambda k: used(KIND[k], at(f'{B}{k}_loam'))
adv('seasoned', 'Season some Grave Loam', 'Slimeball, magma cream, blue ice, kelp or chorus fruit', B + 'slime_loam', {k: turn(k) for k in KIND})
adv('drowned', 'Make Drowned Loam', 'Kelp on Grave Loam', B + 'drowned_loam', {'used': turn('drowned')})
adv('ender', 'Make Ender Loam', 'Chorus fruit on Grave Loam', B + 'ender_loam', {'used': turn('ender')})
adv('foundry', 'Make Grave Loam inside a Nether foundry', 'Bring your own dirt', 'minecraft:wither_skeleton_skull', {'used': used(B + 'witherbile', at(B + 'grave_loam', structures='#dying_world:nether_foundries'))})
code = {'code': {'trigger': 'minecraft:impossible'}}   # given by 80_night_shift.js
adv('first_shift', 'A Grinder Head kills a blighted mob near you', 'Within 48 blocks', B + 'grinder_head', code)
adv('quota', 'Grinder Heads kill 100 blighted mobs near you', 'Within 48 blocks', 'create:experience_nugget', code)

# ---- quests: key, place, needs, icon, goal, rewards, xp, title, subtitle, text
BRASS_CRATE = 684263201442110978
item = lambda i: ('item', i); deed = lambda a: ('adv', a)
FOUNDRY, BELTS, BRASS, GOGGLES, END = '35B1CCDBAD614213', '3424FB5E01665A34', '00E2BA4FA89B0FA6', '32E0A65FD167F57B', '244DF6AF8B1FC0A4'
QUESTS = [
 ('bile', 0, 0, [FOUNDRY], B + 'witherbile', item(B + 'witherbile'), [('minecraft:dirt', 32)], 80, "A Blight in a Bottle", "One wither skeleton in ten",
  ["&2Witherbile&r drops from about &eone wither skeleton in ten&r. It doesn't have to be your kill.", "The Nether foundries keep the only steady supply. Start with one bottle: it goes a long way.",
   "This chapter ends in a machine that fights the night for you and hands you what it was carrying."]),
 ('soil', 2, 0, ['bile'], B + 'grave_loam', deed('blighted_soil'), [('minecraft:tinted_glass', 8)], 80, "Spoil the Ground", "&cNot on your lawn",
  ["Use the bottle on dirt or grass and it turns to &2Grave Loam&r. The blight &cbursts outward at once&r, through all the dirt it can reach: a dozen blocks or so, even in daylight. In the dark it keeps creeping.",
   "&6Fence it first.&r It only crosses from dirt to touching dirt, corners included. A border of stone &eone block wide&r stops it, and so does a solid block on top.",
   "&6A good first plot:&r a room of stone, five by five, with a dirt floor and three blocks of air. Leave the door for last."]),
 ('lens', 4, -1.75, ['soil'], B + 'blight_lens', deed('lens'), [('create:powdered_obsidian', 8)], 80, "Looking Down on Soil", "The Blight Lens",
  ["Gold nuggets, a glass pane and a chain. Right-click loam and it tells you &ewhat can spawn there&r, how likely each one is, and what's in the way. Worn on your head, it shows a short version as you look.",
   "&6Loam wants:&r light &e4&r or less, and two free blocks above. Endermen and wither skeletons need three.", "&6It stops at&r ten blighted mobs within eight blocks. Clear them faster and more will come.",
   "&cBlighted mobs hit two and a half times as hard&r and run a fifth faster. They fade after 30 seconds. Standing outside is a fine plan."]),
 ('goggles', 6, -2.625, ['lens', GOGGLES], B + 'lensed_goggles', item(B + 'lensed_goggles'), [('create:experience_nugget', 8)], 60, "Second Opinion", "Two instruments, one head",
  ["Rivet the Lens to a pair of Engineer's Goggles. You keep Create's speed and stress readings and get the Lens's report on loam, in one slot."]),
 ('glass', 6, -1.75, ['lens'], B + 'blackout_glass', item(B + 'blackout_glass'), [('minecraft:lapis_lazuli', 8), ('minecraft:glowstone_dust', 8)], 60, "Watching the Dark", "Blackout Glass",
  ["Tinted glass and powdered obsidian. You see in, &eno light gets through&r, and no creeper or wither can break it.", "It comes as panes, a door and a trapdoor too. Those let light in only while they stand open, and zombies can't break them down."]),
 ('light', 8, -2.625, ['glass'], B + 'lapis_light', item(B + 'lapis_light'), [('minecraft:redstone', 16)], 60, "A Light That Lies", "Bright to you, dark to them",
  ["Glowstone dust and lapis. A &9Lapis Light&r is as bright as glowstone to your eyes, and spawning still sees darkness. Hang one in the farm and watch it work.",
   "With redstone around it, it becomes a lamp you can switch.", "&cDon't light your base with these.&r The monsters won't notice them there either."]),
 ('gloom', 8, -1.75, ['glass'], B + 'gloom_lantern', item(B + 'gloom_lantern'), [('minecraft:lantern', 2)], 100, "Night on a Hook", "The Gloom Lantern",
  ["A lantern, Blackout Glass and a bottle of Witherbile. Loam within &eeight blocks&r behaves as if it were midnight, even under the noon sun.", "Now the farm needs no roof. The light itself doesn't change, so nothing else spawns because of it."]),
 ('belt', 4, 0, ['soil', BELTS], B + 'low_belt_connector', deed('belt'), [('create:shaft', 8), ('create:cogwheel', 4)], 80, "Half a Step Up", "Low Belts",
  ["A belt half a block high, laid straight on the loam. &eMobs spawn on top of it&r and ride away.",
   "&6You need:&r a Low Shaft with Gear at one end, a plain Low Shaft at the other, both with their axle across the belt, up to 32 blocks apart. Use the Low Belt Connector on one end, then the other.",
   "&6Power&r comes in from below the geared end: a shaft or cogwheel under the floor. If it runs the wrong way, reverse the rotation.",
   "&6Mind the clock.&r Riders still fade after 30 seconds. At &e32 RPM&r a belt moves about 40 blocks in that time; at 16 RPM only 20."]),
 ('head', 6, 0, ['belt', BRASS], B + 'grinder_head', item(B + 'grinder_head'), [('create:cogwheel', 8), ('minecraft:hopper', 1)], 100, "The Grinder Head", "A saw with a long shift",
  ["A mechanical saw on brass. Set it at the end of the belt, turn it at &e16 RPM or more&r, and it cuts whatever touches the drum, twice a second. It leaves players alone.",
   "&6Speed is damage:&r 2 a hit at 16 RPM, 3 at 64, 7 at 256. It is hungry, though: 64 RPM takes 512 stress units, 256 takes 2048.", "Creepers don't light their fuse at it."]),
 ('shift', 8, 0, ['head'], 'create:mechanical_saw', deed('first_shift'), [(B + 'witherbile', 1), ('create:experience_nugget', 16)], 120, "First Shift", "Loam, belt, blade",
  ["Let a Grinder Head kill a blighted mob while you're within 48 blocks.", "&6Its kills count as a player's&r, so rare drops come too. Loot and experience, as nuggets, go &einto the head&r. Put a hopper, chute or funnel on it, or sneak and right-click with an empty hand.",
   "When the head is full, the rest falls on the floor. Give it a chest before you walk away.", "&6Nothing coming?&r Ask the Lens: too bright, too low, or too crowded."]),
 ('quota', 10, 0, ['shift'], 'create:experience_nugget', deed('quota'), [('table', BRASS_CRATE)], 200, "Making Quota", "One hundred by morning",
  ["A hundred blighted mobs through your grinders, with you nearby.", "&6To speed it up:&r more loam under more belt, and more RPM on the head, so the plot is never full. Two belts can feed one head from both sides.",
   "&dA blighted mob drops a weakened soul one time in fifty.&r Refined radiance and tar both want them, and nobody has to scrape soul sand.",
   "&6On the move:&r a Grinder Head also cuts on a bearing, a gantry or the front of a train. The loot goes into chests and vaults on the same contraption."]),
 ('season', 4, 1.75, ['soil'], B + 'slime_loam', deed('seasoned'), [('minecraft:slime_ball', 8)], 80, "Season to Taste", "Choose who turns up",
  ["Plain loam breeds what the biome breeds. Right-click it to add a guest; one item turns up to &e16&r blocks.", "&aSlimeball:&r slimes, without looking for a slime chunk.", "&6Magma cream:&r magma cubes, but only in the Nether.",
   "&bBlue ice:&r strays, with their slowing arrows.", "&3Kelp:&r drowned, on dry land.", "&dChorus fruit:&r endermen, and nothing else.", "Seasoned loam doesn't spread. Witherbile turns it back."]),
 ('drowned', 6, 1.75, ['season'], B + 'drowned_loam', deed('drowned'), [('minecraft:kelp', 16)], 80, "Dry-Land Divers", "Kelp on Grave Loam",
  ["In the Hollow the drowned went down with their gear on. About &eone in twenty&r drops a copper diving helmet, one in twenty the boots, and one in thirty a backtank.", "Drowned Loam brings them to your belt, no ocean needed. Soon there is a tank for everyone."]),
 ('ender', 6, 2.625, ['season', END], B + 'ender_loam', deed('ender'), [('minecraft:ender_pearl', 4)], 120, "Nowhere to Blink", "Chorus fruit on Grave Loam",
  ["&dEnder Loam&r breeds only endermen, in any dimension. These &ecan't teleport&r and don't carry blocks off.", "They need &ethree blocks&r of headroom above the loam; over a belt, build it a little higher still. Don't look them in the eye through the glass."]),
 ('foundry', 12, 0, ['quota'], 'minecraft:wither_skeleton_skull', deed('foundry'), [('minecraft:wither_skeleton_skull', 1), (B + 'witherbile', 1)], 250, "The Foundry's Own Stock", "Back where the bottle came from",
  ["Loam breeds what the &eplace&r breeds, not only the biome. Inside a Nether foundry that means blazes, piglins and &7wither skeletons&r.",
   "Carry dirt to the foundry, lay it &einside the walls&r and use Witherbile on it there. The Lens will tell you if you're standing in the right spot: about one guest in three should be a wither skeleton. In a derelict foundry it's better than half.",
   "Leave three blocks of headroom. Then bring the belt, the blade and a lot of patience: skulls, blaze rods, and more Witherbile than you'll ever need."]),
]
QID = {k[0]: f'2B1160A7D0B9{0xF501 + n:04X}' for n, k in enumerate(QUESTS)}
o = []
for n, (k, x, y, dep, icon, goal, rew, xp, *_) in enumerate(QUESTS):
    u = lambda j: f'0B1160A7{n + 1:02X}{j:06X}'
    r = ''
    for j, (a, c) in enumerate(rew, 1):
        r += f'\t\t\t\t{{\n\t\t\t\t\tid: "{u(j)}"\n\t\t\t\t\ttable_id: {c}L\n\t\t\t\t\ttype: "random"\n\t\t\t\t}}\n' if a == 'table' else f'\t\t\t\t{{\n\t\t\t\t\tcount: {c}\n\t\t\t\t\tid: "{u(j)}"\n\t\t\t\t\titem: {{ count: 1, id: "{a}" }}\n\t\t\t\t\ttype: "item"\n\t\t\t\t}}\n'
    r += f'\t\t\t\t{{\n\t\t\t\t\tid: "{u(0xFF)}"\n\t\t\t\t\ttype: "xp"\n\t\t\t\t\txp: {xp}\n\t\t\t\t}}\n'
    task = f'id: "{u(0xAA)}"\n\t\t\t\titem: {{ count: 1, id: "{goal[1]}" }}\n\t\t\t\ttype: "item"' if goal[0] == 'item' else f'advancement: "gearwrights:night_shift/{goal[1]}"\n\t\t\t\tcriterion: ""\n\t\t\t\tid: "{u(0xAA)}"\n\t\t\t\ttype: "advancement"'
    big = '\t\t\tshape: "hexagon"\n\t\t\tsize: 1.5d\n' if k in ('bile', 'foundry') else ''
    o.append('\t\t{\n\t\t\tdependencies: [' + ' '.join(f'"{QID.get(d, d)}"' for d in dep) + f']\n\t\t\ticon: {{\n\t\t\t\tid: "{icon}"\n\t\t\t}}\n\t\t\tid: "{QID[k]}"\n\t\t\trewards: [\n{r}\t\t\t]\n{big}\t\t\ttasks: [{{\n\t\t\t\t{task}\n\t\t\t}}]\n\t\t\tx: {float(x)}d\n\t\t\ty: {float(y)}d\n\t\t}}\n')
open(f'{Q}chapters/{CH.lower()}.snbt', 'w').write(f'{{\n\tdefault_hide_dependency_lines: false\n\tdefault_quest_shape: ""\n\tfilename: "{CH.lower()}"\n\tgroup: "1DC99C37467B3A92"\n\ticon: {{\n\t\tid: "{B}grinder_head"\n\t}}\n\tid: "{CH}"\n\timages: [ ]\n\torder_index: 4\n\tquest_links: [ ]\n\tquests: [\n' + ''.join(o) + '\t]\n}\n')

# ---- text
L = Q + 'lang/en_us.snbt'; lang = open(L, encoding='utf-8').read(); s = lambda x: json.dumps(x, ensure_ascii=False)
lang = re.sub(rf'\t(chapter\.{CH}|quest\.({"|".join(QID.values())}))\..*\n', '', lang)
new = f'\tchapter.{CH}.title: "The Night Shift"\n\tchapter.{CH}.chapter_subtitle: ["Blightworks: farm the dark, on rotation"]\n'
for k, *_, a, b, d in QUESTS: new += f'\tquest.{QID[k]}.title: {s(a)}\n\tquest.{QID[k]}.quest_subtitle: {s(b)}\n\tquest.{QID[k]}.quest_desc: [{", ".join(map(s, d))}]\n'
end = lang.rindex('}'); lang = lang[:end] + new + lang[end:]
# this pack has no Nether fortresses; the foundries took their place
lang = lang.replace('Wither skeletons in the fortress drop', 'Wither skeletons in the foundry drop'); open(L, 'w', encoding='utf-8').write(lang)
print(len(QUESTS), 'quests in The Night Shift')
