#!/usr/bin/env python3
"""Builds the blended-biomes data: 1) drifts, plants shared between biomes of the same climate; 2) edges, each biome's own trees thinning out into its neighbours.
usage: blend_biomes.py <folder with the pack's mod jars> [output folder, default pack/overrides/kubejs/data/gearwrights]
Run it again after changing the lists below or updating a biome mod; it rewrites the two blend/ folders and nothing else."""
import json,sys,os,re,copy,shutil,glob,zipfile
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(HERE,'../../pack/overrides/kubejs/data')
OUT=sys.argv[2] if len(sys.argv)>2 else os.path.join(DATA,'gearwrights')
WANT=re.compile(r'/worldgen/(biome|placed_feature|configured_feature)/'); D={}
for j in sorted(glob.glob(sys.argv[1]+'/*.jar')):
    z=zipfile.ZipFile(j)
    for n in z.namelist():
        if n.startswith('data/') and n.endswith('.json') and WANT.search(n):
            try: D[n[5:]]=(json.loads(z.read(n)),j)
            except ValueError: pass
for q,_,fs in os.walk(DATA):                       # the pack's own copies win over the jars
    for f in fs:
        n=os.path.relpath(os.path.join(q,f),DATA)
        if n.endswith('.json') and WANT.search(n) and '/blend/' not in n: D[n]=(json.load(open(os.path.join(q,f))),'pack')
B={k.split('/')[0]+':'+k.split('/worldgen/biome/')[1][:-5]:v[0] for k,v in D.items() if '/worldgen/biome/' in k and '/tags/' not in k}
PF={k.split('/')[0]+':'+k.split('/worldgen/placed_feature/')[1][:-5]:v[0] for k,v in D.items() if '/worldgen/placed_feature/' in k and '/tags/' not in k}
CF={k.split('/')[0]+':'+k.split('/worldgen/configured_feature/')[1][:-5]:v[0] for k,v in D.items() if '/worldgen/configured_feature/' in k and '/tags/' not in k}
def L(p,s): return [p+':'+x for x in s.split()]
m,r,a,e,w,u='minecraft','regions_unexplored','atmospheric','environmental','windswept','autumnity'
G=dict(
 temperate=L(m,'forest flower_forest birch_forest old_growth_birch_forest dark_forest dappled_forest')+L(r,'deciduous_forest old_growth_forest silver_birch_forest temperate_grove maple_forest windswept_maple_forest willow_forest orchard shrubland magnolia_woodland autumnal_maple_forest')+L(e,'blossom_woods')+L(u,'maple_forest')+L(w,'chestnut_forest'),
 autumn=L(r,'maple_forest windswept_maple_forest temperate_grove autumnal_maple_forest pumpkin_fields golden_boreal_taiga old_growth_golden_boreal_taiga')+L(u,'maple_forest pumpkin_fields')+L(w,'chestnut_forest')+L(m,'dappled_forest'),
 meadow=L(m,'plains sunflower_plains meadow')+L(r,'grassland prairie barley_fields clover_plains flower_fields highland_fields poppy_fields rocky_meadow shrubland chalk_cliffs pumpkin_fields')+L(w,'lavender_fields lavender_hills')+L(e,'blossom_valleys')+L(u,'pumpkin_fields'),
 blossom=L(m,'cherry_grove')+L(r,'magnolia_woodland wisteria_grove mauve_hills rocky_meadow')+L(e,'blossom_woods blossom_valleys')+L(w,'lavender_hills'),
 conifer=L(m,'taiga old_growth_pine_taiga old_growth_spruce_taiga windswept_forest windswept_hills')+L(r,'pine_taiga boreal_taiga golden_boreal_taiga old_growth_boreal_taiga old_growth_golden_boreal_taiga blackwood_taiga redwoods sparse_redwoods pine_slopes mountains towering_cliffs')+L(e,'pine_barrens old_growth_pine_barrens pine_slopes')+L(w,'pine_barrens')+L(a,'hot_springs'),
 snow=L(m,'snowy_taiga grove snowy_plains')+L(r,'cold_boreal_taiga frozen_pine_taiga cold_deciduous_forest icy_heights frozen_tundra tundra')+L(e,'snowy_pine_barrens snowy_old_growth_pine_barrens')+L(w,'snowy_pine_barrens snowy_chestnut_forest tundra')+L(a,'kousa_jungle'),
 wet=L(m,'swamp mangrove_swamp')+L(r,'fen marsh bayou old_growth_bayou fungal_fen')+L(e,'marsh'),
 bank=L(m,'river')+L(r,'muddy_river cold_river')+L(m,'swamp')+L(r,'willow_forest'),
 desert=L(m,'desert badlands eroded_badlands wooded_badlands')+L(r,'joshua_desert saguaro_desert outback dry_bushland arid_mountains')+L(a,'dunes flourishing_dunes rocky_dunes petrified_dunes scrubland spiny_thicket'),
 savanna=L(m,'savanna savanna_plateau windswept_savanna')+L(r,'baobab_savanna steppe dry_bushland')+L(w,'flowering_savanna')+L(a,'aspen_parkland laurel_forest grimwoods'),
 tropic=L(m,'jungle bamboo_jungle sparse_jungle')+L(r,'rainforest sparse_rainforest tropics eucalyptus_forest bamboo_forest')+L(a,'rainforest rainforest_basin sparse_rainforest sparse_rainforest_basin'))
for g in G.values():
    for b in g: assert b in B or b.startswith('minecraft:'),b
# how thick. 'lo'/'hi': only where the land's own slow noise is low/high, so plants come in drifts and leave gaps; 'thin': anywhere, seldom
OPEN={'environmental:marsh','regions_unexplored:marsh','minecraft:snowy_plains','regions_unexplored:tundra','regions_unexplored:frozen_tundra','windswept:tundra'}   # open ground: plants only, no borrowed trees
def dens(k):
    k,n=k.split(':'); n=int(n)
    if k=='hi': return [{'type':'minecraft:noise_threshold_count','noise_level':0.25,'below_noise':0,'above_noise':n}]
    if k=='lo': return [{'type':'minecraft:noise_threshold_count','noise_level':-0.25,'below_noise':n,'above_noise':0}]
    if k=='mid':return [{'type':'minecraft:rarity_filter','chance':2},{'type':'minecraft:noise_threshold_count','noise_level':0.0,'below_noise':n,'above_noise':1}]
    return [{'type':'minecraft:rarity_filter','chance':n}]
COUNT={'minecraft:count','minecraft:rarity_filter','minecraft:noise_threshold_count','minecraft:noise_based_count','minecraft:biome'}
def surv(s): return {'type':'minecraft:block_predicate_filter','predicate':{'type':'minecraft:would_survive','state':{'Name':s}}}
def tree(cf,sap,d,*g): return ('tree',cf,sap,d,g)
def plant(pf,d,*g): return ('plant',pf,None,d,g)
oak,spr,bir,aca,jun='minecraft:oak_sapling','minecraft:spruce_sapling','minecraft:birch_sapling','minecraft:acacia_sapling','minecraft:jungle_sapling'
E=[
 # temperate woodland: chestnut, maple, plum, holly and birch mingle instead of stopping at a line
 tree('windswept:chestnut_bees',oak,'hi:1','temperate'), tree('autumnity:maple_tree_bees_0002',oak,'lo:1','temperate'), tree('windswept:holly',oak,'thin:4','temperate'),
 tree('regions_unexplored:tree/oak_tall',oak,'lo:1','temperate'), tree('regions_unexplored:tree/silver_birch',bir,'hi:1','temperate'), tree('environmental:plum_bees_0002',oak,'thin:6','temperate'),
 plant('environmental:flower_violet','lo:1','temperate'), plant('windswept:foxglove','thin:8','temperate'), plant('windswept:bluebells','thin:14','temperate'), plant('environmental:flower_bluebell','thin:14','temperate'),
 plant('windswept:ferns','mid:1','temperate'), plant('autumnity:flower_maple_forest','thin:8','temperate'), plant('windswept:wild_berry_bush','thin:10','temperate','conifer'),
 # autumn country: three maple woods become one
 tree('autumnity:orange_maple_tree_fallen_leaves_bees_0002',oak,'hi:2','autumn'), tree('autumnity:red_maple_tree_fallen_leaves_bees_0002',oak,'lo:2','autumn'), tree('autumnity:yellow_maple_tree_fallen_leaves_bees_0002',oak,'thin:2','autumn'),
 tree('regions_unexplored:tree/red_maple',oak,'hi:1','autumn'), tree('regions_unexplored:tree/orange_maple',oak,'lo:1','autumn'), plant('autumnity:patch_foul_berry_bush','thin:12','autumn'), plant('regions_unexplored:patch/purple_coneflower','thin:4','autumn'),
 # meadows and field country
 plant('windswept:large_white_rose','thin:24','meadow'), plant('environmental:flower_cornflower','lo:1','meadow'), plant('environmental:flower_dianthus','thin:12','meadow'), plant('environmental:patch_delphiniums','thin:16','meadow'),
 plant('windswept:lavender','thin:9','meadow'), plant('regions_unexplored:patch/barley_sparse','hi:1','meadow'), plant('regions_unexplored:patch/daisies','thin:6','meadow'), plant('regions_unexplored:patch/clover','thin:4','meadow'),
 plant('windswept:yellow_rose','thin:30','meadow'), plant('windswept:red_rose','thin:30','meadow','temperate'), tree('windswept:chestnut_bees',oak,'thin:24','meadow'), tree('regions_unexplored:tree/apple_oak',oak,'thin:20','meadow'), plant('environmental:patch_giant_tall_grass_plains','thin:10','meadow'),
 # blossom country: cherry, plum, wisteria, magnolia
 tree('environmental:cheerful_plum_bees_0002',oak,'hi:1','blossom'), tree('environmental:moody_plum_bees_0002',oak,'lo:1','blossom'), tree('environmental:pink_wisteria_bees_002',oak,'thin:3','blossom'), tree('environmental:white_wisteria_bees_002',oak,'thin:4','blossom'),
 tree('minecraft:cherry',oak,'lo:1','blossom'), tree('regions_unexplored:tree/pink_magnolia',oak,'hi:1','blossom'), plant('environmental:flower_white_lotus','thin:10','blossom'), plant('regions_unexplored:patch/tsubaki','thin:5','blossom'), plant('environmental:bamboo_light_blossom_woods','thin:6','blossom'),
 # conifers: every pine and spruce in one northern forest
 tree('environmental:tall_pine',spr,'hi:1','conifer'), tree('environmental:pine',spr,'thin:2','conifer'), tree('windswept:pine',spr,'lo:1','conifer'), tree('regions_unexplored:tree/pine_tall',spr,'hi:1','conifer'), tree('regions_unexplored:tree/larch',spr,'lo:1','conifer'), tree('regions_unexplored:tree/spruce_tall',spr,'lo:1','conifer'),
 plant('windswept:dry_moss_rock','thin:12','conifer'), plant('environmental:dwarf_spruce_sparse','thin:3','conifer'), plant('environmental:patch_cup_lichen','thin:20','conifer','snow'), plant('windswept:lupine','thin:10','conifer','meadow'), plant('windswept:tall_ferns','thin:4','conifer'), plant('windswept:ginger_patch','thin:40','conifer'), plant('regions_unexplored:patch/salmonberry_bush','thin:9','conifer'), plant('environmental:fallen_pine_tree','thin:24','conifer','snow'),
 # snow country
 tree('windswept:pine',spr,'lo:1','snow'), tree('environmental:pine',spr,'hi:1','snow'), tree('windswept:holly',spr,'thin:8','snow'), tree('regions_unexplored:tree/spruce_shrub',spr,'thin:4','snow'), plant('regions_unexplored:patch/snowy_flowers','thin:4','snow'), plant('regions_unexplored:single/snowbelle','thin:5','snow'), plant('windswept:snowy_sprouts','thin:2','snow'), plant('windswept:dry_moss_patch_small','thin:16','snow'),
 # wetlands and river banks
 tree('environmental:willow',oak,'hi:1','wet'), tree('environmental:weeping_willow',oak,'thin:3','wet'), tree('regions_unexplored:tree/willow_swamp',oak,'lo:1','wet'), tree('regions_unexplored:tree/cypress',oak,'thin:4','wet'),
 plant('environmental:cattails_dense','thin:5','wet'), plant('environmental:cattails','thin:6','bank'), plant('environmental:patch_duckweed','thin:6','wet'), plant('regions_unexplored:patch/flowering_lily_pad','thin:4','wet'), plant('environmental:flower_blue_orchid','thin:10','wet'), plant('regions_unexplored:patch/elephant_ear_sparse','thin:4','wet'), plant('environmental:patch_giant_tall_grass_marsh','thin:3','wet'), tree('environmental:willow',oak,'thin:6','bank'),
 # dry country
 tree('atmospheric:yucca_with_flowers','atmospheric:yucca_sapling','thin:6','desert'), plant('atmospheric:patch_arid_sprouts','thin:2','desert'), plant('atmospheric:patch_barrel_cactus_scrubland','thin:6','desert'), plant('atmospheric:patch_aloe_vera','thin:14','desert'), plant('atmospheric:patch_yucca_flower','thin:12','desert'), plant('windswept:desert_lilies','thin:12','desert'), plant('windswept:brittlebushes','thin:12','desert'), plant('windswept:sandy_sprouts','thin:3','desert'), plant('regions_unexplored:patch/desert_shrub_on_sand','thin:3','desert'), plant('atmospheric:dune_rock','thin:20','desert'),
 tree('regions_unexplored:tree/joshua_small','minecraft:dead_bush','lo:1','desert'), tree('regions_unexplored:tree/saguaro_cactus','minecraft:cactus','thin:5','desert'),
 # savanna and parkland
 tree('windswept:flowering_acacia_bees',aca,'hi:1','savanna'), tree('atmospheric:aspen_bees_0002',oak,'lo:1','savanna'), tree('atmospheric:rosewood_bees_0002',oak,'thin:5','savanna'), tree('regions_unexplored:tree/acacia_shrub',aca,'thin:2','savanna'), plant('atmospheric:patch_golden_growths','thin:3','savanna'), plant('windswept:common_lions_tail','thin:14','savanna'), plant('windswept:rare_yellow_petals','thin:6','savanna'), plant('atmospheric:single_agave','thin:5','savanna'), plant('environmental:patch_giant_tall_grass_savanna','thin:5','savanna'), plant('regions_unexplored:patch/grass_sprouts','thin:2','savanna'),
 # tropics
 tree('atmospheric:rosewood_bees_0002',jun,'hi:2','tropic'), tree('atmospheric:morado_bees_0002',jun,'lo:1','tropic'), tree('regions_unexplored:tree/kapok',jun,'thin:5','tropic'), tree('regions_unexplored:tree/palm_shrub',jun,'thin:2','tropic'), plant('atmospheric:monkey_brush','thin:8','tropic'), plant('environmental:hibiscus_bush','thin:8','tropic'), plant('environmental:flower_bird_of_paradise','thin:12','tropic'), plant('regions_unexplored:patch/hibiscus','thin:3','tropic'), plant('atmospheric:passion_vines','thin:2','tropic'), plant('regions_unexplored:patch/elephant_ear_sparse','thin:3','tropic'), plant('environmental:patch_large_fern_jungle','thin:5','tropic'), plant('atmospheric:patch_water_hyacinth_sparse','thin:6','tropic'),
]
def flat(b):
    fs=B.get(b,{}).get('features',[]); o=set()
    for s in fs:
        for x in ([s] if isinstance(s,str) else s): o.add(x if isinstance(x,str) else json.dumps(x))
    return o
def refs(x,seen=None):
    seen=seen if seen is not None else set()
    for i in re.findall(r'"([a-z_]+:[a-z0-9_/]+)"',json.dumps(x)):
        if i in seen: continue
        if i in PF: seen.add(i); refs(PF[i],seen)
        elif i in CF: seen.add(i); refs(CF[i],seen)
    return seen
NAT={b:refs(sorted(flat(b))) for b in B}
for s in ('worldgen/placed_feature/blend','neoforge/biome_modifier/blend'): shutil.rmtree(os.path.join(OUT,s),ignore_errors=True)
def wr(p,j):
    p=os.path.join(OUT,p+'.json'); os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(j,open(p,'w'),indent=2); open(p,'a').write('\n')
n=0; links=0; miss=[]
for i,(kind,src,sap,d,gs) in enumerate(E):
    if kind=='tree':
        if src not in CF and not src.startswith('minecraft:'): miss.append(src); continue
        base=src; pl=[{'type':'minecraft:in_square'},{'type':'minecraft:surface_water_depth_filter','max_water_depth':0},{'type':'minecraft:heightmap','heightmap':'OCEAN_FLOOR'},{'type':'minecraft:biome'},surv(sap)]
    else:
        if src not in PF: miss.append(src); continue
        base=PF[src]['feature']; pl=[x for x in copy.deepcopy(PF[src]['placement']) if x['type'] not in COUNT]+[{'type':'minecraft:biome'}]
    bs=[]
    for g in gs:
        for b in G[g]:
            nat=NAT.get(b,set())
            if kind=='tree' and b in OPEN: continue
            if b not in bs and src not in nat and not (isinstance(base,str) and base in nat): bs.append(b)
    if not bs: continue
    nm='%s/%s'%(gs[0],src.split(':')[0][:2]+'_'+src.split(':')[1].replace('/','_'))
    wr('worldgen/placed_feature/blend/'+nm,{'feature':base,'placement':dens(d)+pl})
    wr('neoforge/biome_modifier/blend/'+nm,{'type':'neoforge:add_features','biomes':bs,'features':'gearwrights:blend/'+nm,'step':'vegetal_decoration'})
    n+=1; links+=len(bs)
# edges: trees placed WITHOUT the biome check. The game runs a biome's plants for every chunk touching it, so these reach up to a chunk or two past the border and fade out.
SKIP=re.compile(r'alpha|ashen|inferno|yard|pale_garden|cave|deep|ocean|dark$|prisma|scorch|reef|mushroom|end|nether|void|basin$|river|beach|desert|badlands|dunes')
ed={}
for b in sorted(set(sum(G.values(),[]))):
    if SKIP.search(b) or b not in B: continue
    ts=[f for f in flat(b) if f.startswith('gearwrights:trees/') and f in PF and 'on_stone' not in f]
    if ts: ed[b]=sorted(ts)
use={}
for b,ts in ed.items():
    for t in ts[:3]: use.setdefault(t,[]).append(b)
for t,bs in sorted(use.items()):
    pl=[x for x in copy.deepcopy(PF[t]['placement']) if x['type'] not in COUNT]
    if not any(x['type']=='minecraft:block_predicate_filter' for x in pl):
        pl.append(surv(oak))
    nm='edge/'+t.split('gearwrights:trees/')[1].replace('/','_')
    wr('worldgen/placed_feature/blend/'+nm,{'feature':PF[t]['feature'],'placement':[{'type':'minecraft:rarity_filter','chance':5}]+pl})
    wr('neoforge/biome_modifier/blend/'+nm,{'type':'neoforge:add_features','biomes':bs,'features':'gearwrights:blend/'+nm,'step':'vegetal_decoration'})
print('drifts',n,'biome links',links,'edges',len(use),'over',len(ed),'biomes; missing',miss)
