from lib import *
import random
_ada={k.split('/')[-1].rsplit('.',1)[0].replace('[ADA]24_',''):k for k in A if 'SF3YhCaj' in k and A[k]['kind']!='lights'}
_201={k.split('/')[-1][:-4]:k for k in A if '5tixl6Sv' in k}
_tdv={}
for k in A:
    m=re.match(r'TDV(\d+)_1_.*-CelShade-(\d\d)-',k.split('/')[-1])
    if m and 'Props - CelShade/' in k: _tdv[(int(m[1]),int(m[2]))]=k
def a(n): return _ada[n] if n in _ada else sorted(v for q,v in _ada.items() if q.startswith(n))[0]
def s(n): return _201[n if n in _201 else n.replace('SF ','Sci-Fi ')]
def t(n,v=0): return _tdv.get((n,v)) or _tdv[(n,0)]
def d(n): return D(n)
class B(M):
    def __init__(z,*q,seed=1,**k): super().__init__(*q,**k); z.r=random.Random(seed); z.nw=0
    def o(z,asset,x,y,r=0,k=None,c=None): z.idx.append((round(x,1),round(y,1),asset)); return z.add('prop',asset=asset,at=[float(x),float(y)],rotation=float(r),scale=None if k is None else float(k),color=c)
    def os(z,*L):  # many: (asset,x,y[,r[,k[,c]]])
        for q in L: z.o(*q)
    def rm(z,shape,floor=None,wall=None,fc=None,wc=None,pillars=None): return z.add('room',shape=shape,floor=floor,wall=wall,floor_color=fc,wall_color=wc,pillars=pillars)
    def wl(z,*p,wall=None,c=None): z.add('wall',points=[list(q) for q in p],wall=wall,color=c); z.nw+=1; return f'W{z.nw-1}'
    def l(z,x,y,r,c,i=1,tex=None): return z.light(x,y,r,c,float(i),tex)
    def scorch(z,x,y,k=1,rays=True):
        r=z.r; z.o(d('smoke_05'),x,y,r.randrange(360),1.5*k); z.o(d('smoke_04'),x+.1*k,y-.05*k,r.randrange(360),1.2*k)
        z.o(d('blood_water_stain_05' if r.random()<.5 else 'blood_water_stain_04'),x,y,r.randrange(360),.1+.9*k,'b0141210')
        if rays:
            for i in range(r.randint(3,5)):
                an=r.uniform(0,6.28); z.o(d('blood_water_stain_03'),x+math.cos(an)*.45*k,y+math.sin(an)*.45*k,math.degrees(an)+90,.75*k*r.uniform(.7,1.1),'90181412')
        z.o(d('ash_pile_0%d'%r.choice((1,2,3))),x,y,r.randrange(360),1.1*k)
    def holes(z,x,y,n=5,sp=.5):
        for i in range(n): z.o(d('blood_water_stain_02'),x+z.r.uniform(-sp,sp),y+z.r.uniform(-sp,sp),z.r.randrange(360),.22,'e0100e0c')
    def blood(z,x,y,k=1,c='c85a1410'): z.o(d('blood_water_stain_0%d'%z.r.choice((1,2,5,7))),x,y,z.r.randrange(360),k,c); z.o(d('blood_water_stain_09'),x+.4*k,y+.3*k,z.r.randrange(360),k,c)
    def glass(z,x,y,k=.8): z.o(d('broken_glass_0%d'%z.r.randint(1,7)),x,y,z.r.randrange(360),k)
    def jit(z,v,j=.08): return v+z.r.uniform(-j,j)
    def around(z,asset,x,y,n,rad,face=0,k=1,start=0,skip=(),j=6):  # chairs round a table; face: extra turn so the seat looks at the table
        for i in range(n):
            if i in skip: continue
            an=start+i*360/n; q=math.radians(an); z.o(asset,x+math.cos(q)*rad,y+math.sin(q)*rad,an+face+z.r.uniform(-j,j),k)
