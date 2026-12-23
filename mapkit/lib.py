import os,re,json,math,random,subprocess,collections,hashlib
# where things are; see README.md. T holds everything setup.sh makes (catalog, links, caches).
H=os.path.expanduser('~'); E=os.environ.get
T=E('DD_WORK',os.path.dirname(os.path.abspath(__file__))+'/work'); OUT=E('DD_OUT',H+'/mnt/Dungeondraft Assets/_Maps/_TEST')
PCK=E('DD_INSTALL',H+'/mnt/Program Files--Dungeondraft'); BIN=E('DD_BIN',H)
os.makedirs(OUT,exist_ok=True); os.makedirs(T+'/plans',exist_ok=True)
A=collections.OrderedDict()
for l in open(T+'/cat.txt',encoding='utf-8'):
    p=[x.strip() for x in l.rstrip('\n').split(' | ')]
    if len(p)<2: continue
    m=re.search(r'\| ([\d.]+) x ([\d.]+) cells',l); tg=re.search(r'tags: (.*)$',l)
    A[p[0]]=dict(kind=p[1],size=(float(m[1]),float(m[2])) if m else None,tags=set(tg[1].split(', ')) if tg else set())
KIND=collections.defaultdict(list)
for k,v in A.items(): KIND[v['kind']].append(k)
packfile={}
import struct
for f in os.listdir(T+'/all'):
    with open(T+'/all/'+f,'rb') as h:
        h.seek(88); 
        for _ in range(4):
            n=struct.unpack('<I',h.read(4))[0]; q=h.read(n).rstrip(b'\0').decode(); h.read(32)
            m=re.match(r'res://packs/([^/.]+)',q)
            if m: packfile[m[1]]=f; break
def D(s): # default asset by unique tail
    c=[k for k in A if not k.startswith('res://packs') and k.endswith('/'+s+'.png')]
    assert c,'no default '+s; return c[0]
def find(*words,kind='objects',pack=None,default=False):
    r=[k for k,v in A.items() if v['kind']==kind and all(w.lower() in k.lower() for w in words)]
    if default: r=[k for k in r if not k.startswith('res://packs')]
    if pack: r=[k for k in r if pack in ' '.join(A[k]['tags'])]
    return r
def one(*w,i=0,**k):
    r=find(*w,**k); assert r,('nothing for',w,k); return r[i%len(r)]
R=lambda x,y,w,h:dict(type='rectangle',x=x,y=y,width=w,height=h)
def Poly(*p): return dict(type='polygon',points=[list(q) for q in p])
def Circ(x,y,r): return dict(type='circle',x=float(x),y=float(y),radius=float(r))
def Cham(x,y,r): return dict(type='chamber',x=float(x),y=float(y),radius=float(r))
def Tun(w,*p): return dict(type='tunnel',points=[[float(a),float(b)] for a,b in p],width=float(w))
def tv(v):
    if isinstance(v,bool): return 'true' if v else 'false'
    if isinstance(v,dict): return '{ '+', '.join(f'{k} = {tv(x)}' for k,x in v.items())+' }'
    if isinstance(v,(list,tuple)): return '['+', '.join(map(tv,v))+']'
    return json.dumps(v,ensure_ascii=False)
RES=T+'/results.json'
class M:
    def __init__(s,name,w,h,floor=None,wall=None,door=None,bg=None,amb=None,gen=None,note=''):
        s.name=name;s.w=w;s.h=h;s.note=note;s.items=[];s.idx=[]
        s.style={k:v for k,v in dict(floor=floor or D('tileset_concrete'),wall=wall or D('walls/concrete'),door=door or D('door_00'),background=bg or D('terrain_dirt'),ambient=amb).items() if v}; s.gen=gen
    def add(s,t,**k): s.items.append((t,{a:b for a,b in k.items() if b is not None})); return s
    def room(s,shape,floor=None,wall=None,pillars=None): return s.add('room',shape=shape,floor=floor,wall=wall,pillars=pillars)
    def prop(s,a,x,y,r=0,color=None): s.idx.append((round(x,1),round(y,1),a)); return s.add('prop',asset=a,at=[float(x),float(y)],rotation=float(r),color=color)
    def door(s,on,x,y,a=None): return s.add('door',on=on,at=[float(x),float(y)],asset=a)
    def light(s,x,y,range=5,color=None,intensity=None,a=None): return s.add('light',asset=a or D('lights/soft'),at=[float(x),float(y)],range=float(range),color=color,intensity=intensity)
    def path(s,a,pts,width=None,sharp=None,closed=None): return s.add('path',asset=a,points=[[float(x),float(y)] for x,y in pts],width=width and float(width),sharp=sharp,closed=closed)
    def pat(s,a,shape,color=None,outline=None): return s.add('pattern',asset=a,shape=shape,color=color,outline=outline)
    def toml(s):
        o=['[style]']+[f'{k} = {tv(v)}' for k,v in s.style.items()]
        o+=['[generate]']+[f'{k} = {tv(v)}' for k,v in s.gen.items()] if s.gen else ['[map]',f'width = {s.w}',f'height = {s.h}']
        for t,k in s.items: o+=[f'[[{t}]]']+[f'{a} = {tv(b)}' for a,b in k.items()]
        return '\n'.join(o)+'\n'
    def write(s,expect_fail=False):
        text=s.toml(); pf=f'{T}/plans/{s.name}.toml'; open(pf,'w',encoding='utf-8').write(text)
        ids=sorted(set(re.findall(r'res://packs/([^/]+)/',text))); lib=f'{T}/libs/'+hashlib.md5(','.join(ids).encode()).hexdigest()[:10]; os.makedirs(lib,exist_ok=True)
        for i in ids:
            if i in packfile and not os.path.exists(lib+'/'+packfile[i]): os.symlink(os.path.realpath(T+'/all/'+packfile[i]),lib+'/'+packfile[i])
        out=f'{OUT}/{s.name}.dungeondraft_map'; tmp=f'{T}/tmp{os.getpid()}.dungeondraft_map'
        if os.path.exists(tmp): os.remove(tmp)
        c=[BIN+'/dd-mapper','generate',pf,'--out',tmp,'--library',lib,'--packs',PCK,'--output',T+'/sz/'+os.path.basename(lib)]
        r=subprocess.run(c,capture_output=True,text=True); ok=r.returncode==0 and os.path.exists(tmp)
        msg=(r.stderr+r.stdout).strip(); warn=[]
        if ok:
            open(out,'wb').write(open(tmp,'rb').read()); warn=[x for x in msg.split('\n') if 'overlap' not in x and not x.startswith('Wrote')]
            d=json.load(open(tmp)); man={p['id'] for p in d['header']['asset_manifest']}
            if man!=set(ids): warn.append(f'manifest {man} vs used {ids}')
        res=json.load(open(RES)) if os.path.exists(RES) else {}
        res[s.name]=dict(ok=ok,packs=[packfile.get(i,i)[:-19] for i in ids],warn=warn[:12] if ok else msg[-600:],note=s.note,items=len(s.items)); json.dump(res,open(RES,'w'),indent=1)
        json.dump(s.idx,open(f'{T}/plans/{s.name}.idx.json','w'))
        print(('OK  ' if ok else 'FAIL'),s.name,len(s.items),'items',len(ids),'packs',(warn[:4] if ok else msg[-400:])); return ok
def flow(m,assets,x0=1.0,y0=1.0,gap=.6,maxw=None):
    x,y,row=x0,y0,0; W=(maxw or m.w)-1
    for a in assets:
        w,h=A[a]['size'] or (1,1)
        if x+w>W: x=x0; y+=row+gap; row=0
        m.prop(a,x+w/2,y+h/2); x+=w+gap; row=max(row,h)
    return y+row
