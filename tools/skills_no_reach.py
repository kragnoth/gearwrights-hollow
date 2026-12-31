#!/usr/bin/env python3
"""Takes reach out of the skill tree and puts a felt, themed effect in its place. Ids, places, costs and links stay, so nobody loses a point.
Rules (from the Jaffa design notes): a skill changes how you move, build or fight; its text says exactly what it does; no stat that does nothing for its branch.
usage: skills_no_reach.py     rerunning changes nothing"""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../pack/overrides/kubejs/data/kskills/puffish_skills/categories/skill_tree/definitions.json')
A, X, M, N = 'apothic_attributes:', 'puffish_attributes:', 'minecraft:', 'neovitae:'
# short name -> attribute, operation, text
E = {'melee': (X+'melee_resistance', 'multiply_base', '{:+g}% Melee Resistance'), 'ranged': (X+'ranged_resistance', 'multiply_base', '{:+g}% Ranged Resistance'), 'reflect': (X+'damage_reflection', 'multiply_base', '{:+g}% Damage Reflected'),
     'aspeed': (M+'generic.attack_speed', 'multiply_base', '{:+g}% Attack Speed'), 'vel': (A+'arrow_velocity', 'add', '{:+g}% Arrow Velocity'), 'draw': (A+'draw_speed', 'add', '{:+g}% Draw Speed'), 'pdmg': (A+'projectile_damage', 'add', '{:+g}% Projectile Damage'),
     'stealth': ('caverns_and_chasms:stealth', 'add', '{:+g}% Stealth'), 'mount': (X+'mount_speed', 'multiply_base', '{:+g}% Mount Speed'), 'regen': (X+'natural_regeneration', 'multiply_base', '{:+g}% Natural Regeneration'), 'eat': (X+'consuming_speed', 'multiply_base', '{:+g}% Eating Speed'),
     'kbres': (M+'generic.knockback_resistance', 'add', '{:+g}% Knockback Resistance'), 'shovel': (X+'shovel_speed', 'multiply_base', '{:+g}% Shovel Speed'), 'axe': (X+'axe_speed', 'multiply_base', '{:+g}% Axe Speed'), 'pick': (X+'pickaxe_speed', 'multiply_base', '{:+g}% Pickaxe Speed'),
     'sneak': (M+'player.sneaking_speed', 'add', '{:+g}% Sneaking Speed'), 'fortune': (X+'fortune', 'add', '{:+g} Fortune'), 'fall': (M+'generic.safe_fall_distance', 'add', '{:+g} Safe Fall Distance'), 'step': (M+'generic.step_height', 'add', '{:+g} Step Height'),
     'move': (M+'generic.movement_speed', 'multiply_base', '{:+g}% Movement Speed'), 'eff': (M+'generic.movement_efficiency', 'add', '{:+g}% Movement Efficiency'), 'sigil': (N+'sigil_cost_reduction', 'add', '{:+g} Sigil Cost Reduction')}
FLAT = {'fall', 'step', 'fortune', 'sigil'}
# id: (new name or None, new flavour line or None, icon or None, what replaces the reach)
NEW = {
 'w_reach': ('Parry Drills', None, 'shield', dict(melee=.03)),
 'w_reach_n': ('Riposte', 'Every blow they land costs them.', 'iron_sword', dict(reflect=.15, melee=.04)),
 'w_sweep_k': (None, None, None, dict(aspeed=.05)),
 'x_seam_11': (None, None, None, dict(ranged=.04)), 'h11_n': (None, None, 'crossbow', dict(ranged=.06)),
 'd_root': (None, None, None, dict(vel=.05)), 'd_travel': (None, None, None, dict(vel=.04)), 'd_spoke': (None, None, None, dict(vel=.06)), 'd_gate': (None, None, None, dict(vel=.08)),
 'arc_wd_b': (None, None, None, dict(draw=.06)), 'arc_dp_a': (None, None, None, dict(stealth=.06)),
 'x_seam_16': (None, None, None, dict(fall=2)), 'h16_n': (None, None, None, dict(pdmg=.04)),
 'x_seam_17': (None, None, 'saddle', dict(mount=.08)), 'h17_n': (None, None, None, dict(mount=.12)),
 'p_scale': ('Metabolism', None, 'honey_bottle', dict(regen=.08)), 'p_scale_n': (None, None, None, dict(regen=.12, eat=.15)), 'p_big_k': (None, None, None, dict(kbres=.15)),
 'f_reach': ('Spadework', None, 'iron_shovel', dict(shovel=.1)), 'f_reach_n': ('Groundworks', 'Clear the site before you raise the wall.', 'golden_shovel', dict(shovel=.15, axe=.1)),
 'f_gantry': ('Catwalk Nerves', None, 'chain', dict(sneak=.1, fall=1)), 'f_gantry_k': ('Steeplejack', 'Walk up a full block, work the edge at a brisk pace, and land on your feet.', 'scaffolding', dict(step=.5, sneak=.3, fall=4)),
 'f_mspeed_m': (None, None, None, dict(pick=.05)), 'f_ring_c': ('Timber Crew', 'The next beam is always the lighter one.', 'iron_axe', dict(axe=.05)),
 'h23_k2': ("Surveyor's Stride", 'Pace it out first. Dig it later.', 'filled_map', dict(move=.08, eff=.3)),
 'xo_w_heat_w_reach': ('Heated Blade × Parry Drills', None, None, dict(melee=.015)), 'xo_w_reach_h11_a': ("Parry Drills × Hunter's Stride", None, None, dict(melee=.015)),
 'xo_p_glide_p_scale': ('Updraft × Metabolism', None, None, dict(regen=.04)), 'xo_p_scale_h23_a': ("Metabolism × Prospector's Road", None, None, dict(regen=.04)),
 'xo_f_vein_f_reach': ('Seam Sense × Spadework', None, None, dict(shovel=.05)), 'xo_f_reach_f_luck': ("Spadework × Prospector's Luck", None, None, dict(shovel=.05)),
}
# not reach, but a stat its branch cannot feel: luck does nothing for crops, and little for a mage
WEAK = {'i_till': dict(fortune=.05), 'xo_i_till_i_tinker': dict(fortune=.03), 'xo_h35_a_i_till': dict(fortune=.03), 'o_travel': dict(sigil=2), 'o_spoke': dict(sigil=3),
 'f_ring_d': dict(fortune=.03), 'f_frag': dict(fortune=.05), 'f_frag_n': dict(fortune=.1), 'x_seam_29': dict(fortune=.04), 'h29_n': dict(fortune=.06),
 'o_root': dict(sigil=2), 'o_gate': dict(sigil=4), 'x_seam_34': dict(sigil=2), 'h34_n': dict(sigil=3), 'x_seam_35': dict(sigil=2), 'h35_n': dict(sigil=3), 'arc_oi_a': dict(sigil=4)}
# two skills with one name each
NAME = {'w_ring_d': 'Red Edge', 'd_ring_e': 'Flat Flight'}

def swap(v, gone, fx, words):
    rs = v['rewards']; at = next((i for i, r in enumerate(rs) if gone(r['data'].get('attribute', ''))), None)
    if at is None: return False
    v['rewards'] = [r for r in rs if not gone(r['data'].get('attribute', ''))]
    line = []
    for k, x in fx.items():
        a, op, t = E[k]; same = next((r for r in v['rewards'] if r['data'].get('attribute') == a and r['data'].get('operation') == op), None)
        assert same is None, (a, v['title'])
        v['rewards'].insert(at, {'type': 'puffish_skills:attribute', 'data': {'attribute': a, 'value': x, 'operation': op}}); at += 1
        line.append(t.format(x if k in FLAT else round(x * 100, 3)))
    d = v['description']; i = next(i for i, p in enumerate(d) if isinstance(p, dict) and any(w in p['text'] for w in words)); end = '\n' if d[i]['text'].endswith('\n') else ''
    d[i]['text'] = '\n'.join(line) + end
    return True

d = json.load(open(P)); n = 0
for k, (name, flavour, icon, fx) in NEW.items():
    v = d[k]
    if not swap(v, lambda a: a.endswith('_interaction_range'), fx, ('Entity Reach', 'Block Reach')): continue
    n += 1
    if name: v['title']['text'] = name
    if icon: v['icon']['data']['item'] = M + icon
    if flavour:
        e = v['extra_description']; q = next((p for p in e if isinstance(p, dict) and p.get('italic')), None)
        q['text'] = flavour + '\n'
for k, fx in WEAK.items(): n += swap(d[k], lambda a: a == M + 'generic.luck', fx, ('Luck',))
for k, t in NAME.items():
    if d[k]['title']['text'] != t: d[k]['title']['text'] = t; n += 1
s = json.dumps(d)
assert '_interaction_range' not in s and 'Reach' not in s.replace("Reaching", ''), 'reach left over'
raw = open(P).read(); ind = '\t' if '\n\t' in raw else 2 if '\n  "' in raw else None
if n: open(P, 'w').write(json.dumps(d, indent=ind, ensure_ascii='\\u' in raw) + ('\n' if raw.endswith('\n') else ''))
print(n, 'skills changed')
