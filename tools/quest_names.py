#!/usr/bin/env python3
"""Lists chapters, groups and quests without a name or icon of their own. usage: quest_names.py [quests folder]"""
import re, sys
from pathlib import Path
Q = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'pack/overrides/config/ftbquests/quests'
L = ''.join(f.read_text() for f in [*Q.glob('lang/en_us*.snbt'), *Q.glob('lang/en_us/**/*.snbt')])
name = {(k, i): v for k, i, v in re.findall(r'(\w+)\.([0-9A-F]{16})\.title: "(.*)"', L)}; n = 0
def say(*a):
    global n; n += 1; print(*a)
for i in re.findall(r'id: "(\w{16})"', (Q / 'chapter_groups.snbt').read_text()):
    if not name.get(('chapter_group', i), '').strip(): say('group without a name', i)
for f in sorted(Q.glob('chapters/*.snbt')):
    t = f.read_text(); c = re.search(r'\n\tid: "(\w+)"', t)[1]; cn = name.get(('chapter', c), '')
    if not cn.strip(): say('chapter without a name', f.name)
    if not re.search(r'\n\ticon: (\{[^}]*id: "[^"]+:|")', t): say('chapter without an icon', f.name, cn)
    quests = re.findall(r'\n\t\t\{.*?\n\t\t\}', t[t.index('\tquests: ['):], re.S) if '\tquests: [\n' in t else []
    if not quests: say('chapter without quests', f.name, cn)
    for q in quests:
        i = re.search(r'\n\t\t\tid: "(\w+)"', q)[1]; own = name.get(('quest', i), '').strip(); icon = re.search(r'\n\t\t\ticon: ', q)
        tasks = re.search(r'\n\t\t\ttasks: \[(.*?)(\n\t\t\t\]|\}\])', q, re.S); tasks = tasks[1] if tasks else ''
        if not own: say('quest without a name', cn, i)
        if not icon and not re.search(r'type: "(item|advancement|kill|fluid)"', tasks): say('quest that only has the default icon', cn, own or i, re.findall(r'type: "(\w+)"', tasks))
print(n, 'found')
