"""Draws a building with the real block models and textures, seen from the south-east (the entrance side is the lower left).

    import render
    render.render(nbt, 'house.png', biome='plains')         # from outside; nbt as from nbtio.load or Build.nbt()
    render.render(nbt, 'inside.png', biome='plains', cut=7) # only up to layer 7, to look inside (floor is layer 4, second floor 8)
    render.sheet([(name, nbt), ...], 'sheet.png', biome='plains', columns=4, cuts=(None, 7))  # contact sheet: outside and inside
    render.MISSING                                          # names it had no model for (drawn magenta)
or  python3 tools/render.py house.nbt out.png [biome] [cut]
Both also return the picture (PIL). Needs numpy and PIL. The models are read from the jars once and cached (28 MB) in $RENDER_CACHE."""
import glob, io, json, math, os, pickle, re, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw
HOME=os.path.expanduser('~')+'/.local/share/PrismLauncher/'
PACK=os.environ.get('RENDER_PACK',HOME+'instances/Gearwrights_Hollow_1.0.0_Beta_Test/minecraft')
CLIENT=os.environ.get('RENDER_CLIENT',HOME+'libraries/net/minecraft/client/1.21.1-20240808.144430/client-1.21.1-20240808.144430-extra.jar')
CACHE=os.environ.get('RENDER_CACHE',os.path.expanduser('~/.cache/gearwrights-builds/assets.pkl'))
def assets():
    if os.path.exists(CACHE): return pickle.load(open(CACHE,'rb'))
    r={}
    packs=[]  # the resource packs the player has switched on, the strongest first
    try:
        on=json.loads(re.search(r'^resourcePacks:(.*)$',open(PACK+'/options.txt').read(),re.M)[1])
        packs=[PACK+'/resourcepacks/'+n[5:] for n in reversed(on) if n.startswith('file/') and n.endswith('.zip')]
    except (OSError,TypeError): pass
    for jar in packs+[CLIENT]+sorted(glob.glob(PACK+'/mods/*.jar')):
        try: z=zipfile.ZipFile(jar)
        except zipfile.BadZipFile: continue
        for q in [z]+[zipfile.ZipFile(io.BytesIO(z.read(n))) for n in z.namelist() if n.startswith('META-INF/jarjar/') and n.endswith('.jar')]:
            for n in q.namelist():
                if re.match(r'assets/[^/]+/((blockstates|models|items)/.*\.json|textures/(block|blocks|entity)/.*\.png)$',n): r.setdefault(n,q.read(n))
    os.makedirs(os.path.dirname(CACHE),exist_ok=True); t=CACHE+str(os.getpid()); pickle.dump(r,open(t,'wb')); os.replace(t,CACHE)
    return r
A=assets()
def rl(s,k='minecraft'): return s.split(':',1) if ':' in s else (k,s)
tex={}
def texture(t):
    if t not in tex:
        ns,p=rl(t); raw=A.get(f'assets/{ns}/textures/{p}.png')
        if raw is None: a=np.full((16,16,4),255,np.float32); a[...,:3]=(230,0,230)
        else:
            im=Image.open(io.BytesIO(raw)).convert('RGBA'); w,h=im.size
            if '/entity/' not in p and h>w: im=im.crop((0,0,w,w))
            a=np.asarray(im,np.float32)
        tex[t]=a
    return tex[t]
def model(m,seen=0):
    ns,p=rl(m); raw=A.get(f'assets/{ns}/models/{p}.json')
    if raw is None: return {'textures':{},'elements':[]}
    j=json.loads(raw); t={}; e=j.get('elements')
    if 'parent' in j and seen<12:
        q=model(j['parent'],seen+1); t.update(q['textures']); e=e or q['elements']
    t.update({k:(v if isinstance(v,str) else v.get('sprite','')) for k,v in j.get('textures',{}).items()})
    return {'textures':t,'elements':e or []}
def match(c,pr):
    if 'OR' in c: return any(match(x,pr) for x in c['OR'])
    if 'AND' in c: return all(match(x,pr) for x in c['AND'])
    return all(str(pr.get(k)) in str(v).lower().split('|') for k,v in c.items())
def parts(name,pr):
    name={'minecraft:chain':'minecraft:iron_chain'}.get(name,name)
    ns,p=rl(name); raw=A.get(f'assets/{ns}/blockstates/{p}.json')
    if raw is None: return []
    j=json.loads(raw); out=[]
    f=lambda a:a[0] if isinstance(a,list) else a
    if 'variants' in j:
        for k,v in j['variants'].items():
            if all('=' not in kv or pr.get(kv.split('=')[0],kv.split('=')[1])==kv.split('=')[1] for kv in k.split(',')): out.append(f(v)); break
    for q in j.get('multipart') or []:
        if match(q.get('when',{}),pr): out.append(f(q['apply']))
    return out
a_=11
D=np.array([-1,-0.82,-1.0]); D/=np.linalg.norm(D)
RIGHT=np.array([1,0,-1])/math.sqrt(2); UP=np.cross(RIGHT,D)
PX=a_*math.sqrt(2)
def proj(p): return np.dot(p,RIGHT)*PX, -np.dot(p,UP)*PX, np.dot(p,D)
W=2*a_+4; H=int(2*a_*1.0+a_*1.4)+8
sprites={}
SH={'up':1.0,'down':.5,'north':.8,'south':.82,'east':.62,'west':.62}
def rot(M,ax,deg):
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg))
    R={'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax]
    return M@np.array(R)
def el_hits(col,dep,O,d,el,tx,tint):
    fr=np.array(el['from'],float)/16; to=np.array(el['to'],float)/16
    r=el.get('rotation')
    if r and 'axis' in r and r.get('angle'):
        R=rot(np.eye(3),r['axis'],r['angle']); o=np.array(r['origin'])/16
        O=(O-o)@R+o; d=d@R
        if r.get('rescale'): pass
    with np.errstate(divide='ignore',invalid='ignore'):
        inv=1/np.where(np.abs(d)<1e-9,1e-9,d); t0=(fr-O)*inv; t1=(to-O)*inv
    tn=np.minimum(t0,t1); tf=np.maximum(t0,t1); near=tn.max(1); far=tf.min(1); ok=near<=far+1e-7
    names=(('west','east'),('down','up'),('north','south'))
    for t,ax,front in ((near,tn.argmax(1),1),(far,tf.argmin(1),0)):
        P=O+t[:,None]*d
        for i in range(3):
            fn=names[i][int((d[i]<0)==bool(front))]; f=el.get('faces',{}).get(fn)
            if not f and front==0: continue
            if not f: continue
            m=ok&(ax==i)&(t<dep-1e-6)
            if not m.any(): continue
            T=f['texture']; n=0
            while T.startswith('#') and n<9: T=tx.get(T[1:],'minecraft:block/none'); n+=1
            im=texture(T); q=P[m]*16; x,y,z=q.T
            uvp={'up':(x,z),'down':(x,16-z),'north':(16-x,16-y),'south':(x,16-y),'west':(z,16-y),'east':(16-z,16-y)}[fn]
            uv=f.get('uv')
            F,TT=fr*16,to*16
            df={'up':(F[0],F[2],TT[0],TT[2]),'down':(F[0],16-TT[2],TT[0],16-F[2]),'north':(16-TT[0],16-TT[1],16-F[0],16-F[1]),'south':(F[0],16-TT[1],TT[0],16-F[1]),'west':(F[2],16-TT[1],TT[2],16-F[1]),'east':(16-TT[2],16-TT[1],16-F[2],16-F[1])}[fn]
            u=(uvp[0]-df[0])/max(1e-6,df[2]-df[0]); v=(uvp[1]-df[1])/max(1e-6,df[3]-df[1])
            k=int(f.get('rotation',0))//90
            for _ in range(k): u,v=v,1-u
            uv=uv or df; u=uv[0]+u*(uv[2]-uv[0]); v=uv[1]+v*(uv[3]-uv[1])
            h,w=im.shape[:2]; px=im[np.clip((v*h/16).astype(int),0,h-1),np.clip((u*w/16).astype(int),0,w-1)]
            vis=px[:,3]>20; idx=np.nonzero(m)[0][vis]
            c=px[vis,:3].copy()
            if 'tintindex' in f: c*=np.array(tint)/255
            col[idx,:3]=c*(SH[fn] if el.get('shade',True) else 1); col[idx,3]=255; dep[idx]=t[idx]
FB=[('_bed',None),]
def boxes(name,pr):
    """things the game draws in code"""
    c=lambda *b:b
    if name.endswith('_bed') or 'sleeping_bag' in name:
        cl={'red':(160,30,30),'white':(230,230,230),'blue':(50,60,160),'light_blue':(60,170,210),'green':(80,110,30),'brown':(115,70,40),'orange':(235,115,20),'yellow':(245,195,40),'cyan':(20,135,145),'gray':(65,70,75),'light_gray':(145,145,135),'purple':(120,40,170),'lime':(110,185,25),'black':(25,25,30),'pink':(235,140,170),'magenta':(190,70,180)}
        col=cl[re.sub(r'.*sleeping_bag_|.*:|_bed$','',name)]; hh=9 if 'bed' in name and 'bag' not in name else 3
        o=[((0,3 if hh==9 else 0,0,16,hh,16),col)]
        if hh==9: o.append(((0,0,0,16,3,16),(120,90,50)))
        if pr.get('part')=='head':
            o.append(({'north':(1,hh,1,15,hh+1,7),'south':(1,hh,9,15,hh+1,15),'west':(1,hh,1,7,hh+1,15),'east':(9,hh,1,15,hh+1,15)}[pr['facing']],(240,240,240)))
        return o
    if name.endswith('chest'):
        f=pr.get('facing','south'); k={'north':(7,8,0,9,11,1),'south':(7,8,15,9,11,16),'west':(0,8,7,1,11,9),'east':(15,8,7,16,11,9)}[f]
        return [((1,0,1,15,10,15),(150,105,45)),((1,10,1,15,14,15),(170,120,55)),(k,(200,200,200))]
    if name.endswith('water'): return [((0,0,0,16,14,16),(50,90,200))]
    if name.endswith('lava'): return [((0,0,0,16,14,16),(230,110,20))]
    if name.endswith('jigsaw') : return [((0,0,0,16,16,16),(134,96,67))]
    if name.endswith('banner'): return [((2,0,6,14,16,8),(200,60,60))]
    if name.endswith('decorated_pot'): return [((1,0,1,15,16,15),(150,75,55)),((4,16,4,12,19,12),(120,60,45))]
    if name.endswith('flower_box'): return [((0,0,5,16,6,11),(120,80,45)),((1,6,6,5,12,10),(70,90,200)),((6,6,6,10,13,10),(210,50,40)),((11,6,6,15,12,10),(235,235,225))]
    if name.endswith('book_pile'): return [((3,0,3,13,2.5,12),(130,50,40)),((4,2.5,4,13,5,13),(50,80,120))][:max(1,int(pr.get('books',2))//2)]
    if name.endswith('tool_hook'): return [((5,1,5,11,15,11),(120,90,60))]
    if name.endswith('bell'): return [((5,4,5,11,13,11),(230,190,60))]
    return [((4,0,4,12,10,12),(230,0,230))]
def sprite(st,tint):
    name=st['Name']; pr=st.get('Properties',{})
    k=(name,tuple(sorted(pr.items())))
    if k in sprites: return sprites[k]
    ys,xs=np.mgrid[0:H,0:W]; cx,cy=W//2,H//2
    r=(xs.ravel()-cx+.5)/PX; u=-(ys.ravel()-cy+.5)/PX
    O=np.array([.5,.5,.5])+r[:,None]*RIGHT+u[:,None]*UP-3*D
    col=np.zeros((W*H,4),np.float32); dep=np.full(W*H,1e9)
    n=0
    for p in parts(name,pr):
        R=np.eye(3)
        # local->world: first x, then y
        R=rot(np.eye(3),'y',-p.get('y',0))@rot(np.eye(3),'x',-p.get('x',0))
        o=np.array([.5]*3); O2=(O-o)@R+o; d2=D@R; m=model(p['model']) if isinstance(p.get('model'),str) else {'textures':{},'elements':[]}
        for el in m['elements']: el_hits(col,dep,O2,d2,el,m['textures'],tint); n+=1
    if not n:
        for b,cc in boxes(name,pr):
            tex['c%s'%(cc,)]=np.full((1,1,4),255,np.float32); tex['c%s'%(cc,)][0,0,:3]=cc
            el={'from':b[:3],'to':b[3:],'faces':{f:{'texture':'c%s'%(cc,)} for f in SH}}
            el_hits(col,dep,O,D,el,{},tint)
        if boxes(name,pr)[0][1]==(230,0,230): MISSING.add(name)
    sprites[k]=(col.reshape(H,W,4),(dep-3).reshape(H,W)); return sprites[k]
MISSING=set()
OCC=re.compile(r'(planks|bricks|_log|_wood|cobblestone|:stone|terracotta|sandstone|dirt|_wool|snow_block|_tiles|hay_block|packed_mud|concrete|grass_block|podzol|andesite|diorite|_ice|deepslate)$')
TINT={'plains':(145,189,89),'desert':(191,183,85),'savanna':(191,183,85),'snowy':(128,180,151),'taiga':(134,183,131)}
bio=[None]
def render(nbt,png=None,biome='plains',cut=None,lo=3,bg=(226,232,240)):
    """cut=(y range) shows only layers lo..cut"""
    if bio[0]!=biome: sprites.clear(); bio[0]=biome
    pal=[dict(b) for b in nbt['palette']]; X,Y,Z=nbt['size']
    for b in nbt['blocks']:  # jigsaws turn into something else
        t=b.get('nbt')
        if t and t.get('id')=='minecraft:jigsaw':
            f=t['final_state'].split('[')[0]; pal[b['state']]={'Name':f}
    cut=Y if cut is None else cut
    g={tuple(b['pos']):b['state'] for b in nbt['blocks'] if lo<=b['pos'][1]<=cut and pal[b['state']]['Name'].split(':')[1] not in('air','structure_void','cave_air')}
    g={p:s for p,s in g.items() if not(pal[s]['Name'].endswith('jigsaw') and p[1]>=5)}
    solid={p for p,s in g.items() if OCC.search(pal[s]['Name'])}
    top=max([p[1] for p in g]+[5])+1
    cs=[proj(np.array(c,float)) for c in [(0,lo,0),(X,lo,0),(0,lo,Z),(X,lo,Z),(0,top,0),(X,top,0),(0,top,Z),(X,top,Z)]]
    x0=min(c[0] for c in cs)-6; y0=min(c[1] for c in cs)-6; w=int(max(c[0] for c in cs)-x0)+8; h=int(max(c[1] for c in cs)-y0)+8
    im=np.zeros((h+H*2,w+W*2,3),np.float32); im[:]=bg; zb=np.full(im.shape[:2],1e9)
    for (x,y,z),s in g.items():
        if (x+1,y,z) in solid and (x,y+1,z) in solid and (x,y,z+1) in solid: continue
        col,dep=sprite(pal[s],TINT[biome]); sx,sy,sd=proj(np.array([x+.5,y+.5,z+.5]))
        ix=int(round(sx-x0))-W//2+W; iy=int(round(sy-y0))-H//2+H
        m=(col[...,3]>0)&(dep+sd<zb[iy:iy+H,ix:ix+W])
        im[iy:iy+H,ix:ix+W][m]=col[...,:3][m]; zb[iy:iy+H,ix:ix+W][m]=(dep+sd)[m]
    im=Image.fromarray(im[H-4:h+H,W-4:w+W].clip(0,255).astype(np.uint8))
    if png: im.save(png)
    return im

def sheet(items,png=None,biome='plains',columns=4,cuts=(None,7)):
    cells=[(n,[render(d,None,biome,c) for c in cuts if c is None or c<d['size'][1]]) for n,d in items]
    w=max(sum(i.width for i in l) for _,l in cells)+8; rows=[cells[i:i+columns] for i in range(0,len(cells),columns)]
    hs=[max(i.height for _,l in r for i in l)+18 for r in rows]
    o=Image.new('RGB',(w*columns,sum(hs)),(226,232,240)); d=ImageDraw.Draw(o); y=0
    for r,h in zip(rows,hs):
        for k,(n,l) in enumerate(r):
            x=k*w; d.text((x+4,y+3),n,fill=(20,20,20))
            for i in l: o.paste(i,(x,y+h-i.height)); x+=i.width
        y+=h
    if png: o.save(png)
    return o
if __name__=='__main__':
    sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    import nbtio
    render(nbtio.load(sys.argv[1]),sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'plains',int(sys.argv[4]) if len(sys.argv)>4 else None)
    if MISSING: print('no model:',sorted(MISSING))
