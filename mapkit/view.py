# draws a .dungeondraft_map with its real art
import json,re,math,sys,os
import numpy as np, cv2
from PIL import Image
import art
nums=lambda s:[float(x) for x in re.findall(r'-?\d+\.?\d*(?:e-?\d+)?',s.split('(',1)[1])]
pts=lambda s:np.array(nums(s)).reshape(-1,2)/256
def col(c): c=c.rjust(8,'f'); return np.array([int(c[i:i+2],16) for i in (2,4,6)],float)/255, int(c[:2],16)/255
class V:
    def __init__(s,path,ppc=56):
        d=json.load(open(path,encoding='utf-8')); s.d=d; w=d['world']; s.w,s.h=w['width'],w['height']; s.p=ppc; s.l=w['levels']['0']
        s.W,s.H=s.w*ppc,s.h*ppc; s.im=np.zeros((s.H,s.W,3),np.float32)
    def tex(s,t,cells=None):
        k=('t',t,cells)
        if not hasattr(s,'c'): s.c={}
        if k not in s.c:
            im=np.asarray(art.img(t)).astype(np.float32)/255; f=s.p/256
            if cells: f=s.p*cells/im.shape[1]
            s.c[k]=cv2.resize(im,(max(1,round(im.shape[1]*f)),max(1,round(im.shape[0]*f))),interpolation=cv2.INTER_AREA)
        return s.c[k]
    def tiled(s,t,cells=None):
        x=s.tex(t,cells); return np.tile(x,(s.H//x.shape[0]+1,s.W//x.shape[1]+1,1))[:s.H,:s.W]
    def over(s,rgb,a,sl=(slice(None),slice(None))): s.im[sl]=s.im[sl]*(1-a[...,None])+rgb*a[...,None]
    def stamp(s,rgba,M,shadow=0):
        # rgba image placed by affine M (image px -> map px); only its bounding box is touched
        h,w=rgba.shape[:2]; c=(M@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1]],float)); x0,y0=np.floor(c.min(1)).astype(int)-8; x1,y1=np.ceil(c.max(1)).astype(int)+8
        x0,y0,x1,y1=max(x0,0),max(y0,0),min(x1,s.W),min(y1,s.H)
        if x1<=x0 or y1<=y0: return
        N=M.copy(); N[:,2]-=(x0,y0); pm=rgba.copy(); pm[...,:3]*=pm[...,3:]
        o=cv2.warpAffine(pm,N,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
        sl=(slice(y0,y1),slice(x0,x1))
        if shadow: 
            sh=cv2.GaussianBlur(o[...,3],(0,0),s.p*.05); sh=np.roll(sh,(int(s.p*.04),int(s.p*.03)),(0,1)); s.im[sl]*=(1-shadow*sh)[...,None]
        s.im[sl]=s.im[sl]*(1-o[...,3:])+o[...,:3]
    def recolor(s,im,c):
        rgb,a=col(c); r,g,b=im[...,0],im[...,1],im[...,2]; red=(r>.35)&(g<r*.45)&(b<r*.45); o=im.copy()
        base=r[...,None]; gl=((g+b)/2)[...,None]; o[...,:3]=np.where(red[...,None],base*rgb*(1-gl)+gl,im[...,:3]); o[...,3]=np.where(red,im[...,3]*a,im[...,3]); return o
    def obj(s,o):
        t=o['texture']; im=s.fit(t,o); 
        if o.get('custom_color'): im=s.recolor(im,o['custom_color'])
        x,y=[v/256*s.p for v in nums(o['position'])]; sx,sy=nums(o['scale']); f=s.p/256*s._k
        c,n=math.cos(o['rotation']),math.sin(o['rotation']); h,w=im.shape[:2]
        A=np.array([[c*sx*f,-n*sy*f],[n*sx*f,c*sy*f]]); M=np.c_[A,np.array([x,y])-A@np.array([w/2,h/2])]
        s.stamp(im,M,.45 if o.get('shadow') else 0)
    def fit(s,t,o):
        im=np.asarray(art.img(t)).astype(np.float32)/255; sc=abs(nums(o['scale'])[0])*s.p/256; s._k=1
        if sc<.7: # shrink first for clean sampling
            im2=im.copy(); im2[...,:3]*=im2[...,3:]; im2=cv2.resize(im2,(max(1,int(im.shape[1]*sc)),max(1,int(im.shape[0]*sc))),interpolation=cv2.INTER_AREA); s._k=im.shape[1]/im2.shape[1]
            im2[...,:3]/=np.maximum(im2[...,3:],1e-4); return im2
        return im
    def strip(s,t,P,width,tint=None,closed=False,shadow=0):
        im=np.asarray(art.img(t)).astype(np.float32)/255; th=width*s.p; k=th/im.shape[0]; L=im.shape[1]*k
        tx=cv2.resize(im,(max(2,round(L)),max(2,round(th))),interpolation=cv2.INTER_AREA)
        if tint: rgb,_=col(tint); tx=tx.copy(); tx[...,:3]*=rgb
        P=[np.array(p)*s.p for p in P]; P=P+[P[0]] if closed else P; off=0
        lay=np.zeros((s.H,s.W,4),np.float32)
        for a,b in zip(P,P[1:]):
            d=b-a; n=np.hypot(*d); 
            if n<.5: continue
            u=d/n; reps=int((n+off)//tx.shape[1])+2; seg=np.tile(tx,(1,reps,1))[:,int(off):int(off)+int(math.ceil(n))+1]; off=(off+n)%tx.shape[1]
            pm=seg.copy(); pm[...,:3]*=pm[...,3:]; A=np.array([[u[0],-u[1]],[u[1],u[0]]]); M=np.c_[A,a-A@np.array([0,seg.shape[0]/2])]
            o=cv2.warpAffine(pm,M,(s.W,s.H),flags=cv2.INTER_LINEAR); lay=lay*(1-o[...,3:])+o
        if shadow: s.im*=(1-shadow*np.clip(cv2.GaussianBlur(lay[...,3],(0,0),s.p*.14)*1.3,0,1))[...,None]
        s.im=s.im*(1-lay[...,3:])+lay[...,:3]
    def curve(s,P):
        if len(P)<3: return P
        o=[]; Q=[P[0]]+list(P)+[P[-1]]
        for i in range(1,len(Q)-2):
            for t in np.linspace(0,1,10,endpoint=False): o.append(.5*((2*Q[i])+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
        return o+[P[-1]]
    def draw(s,light=True,grid=True,axes=True):
        l=s.l; t=l['terrain']; sp=np.array(nums(t['splat']),np.float32).reshape(s.h*4,s.w*4,4)/255 if t['splat'] else None
        if sp is not None:
            sp=cv2.resize(sp,(s.W,s.H),interpolation=cv2.INTER_LINEAR); sp/=np.maximum(sp.sum(2,keepdims=True),1e-4)
            for i in range(4):
                if sp[...,i].max()>.01: s.im+=s.tiled(t[f'texture_{i+1}'])[...,:3]*sp[...,i:i+1]
        lk=l['tiles']['lookup']; cells=np.array(nums(l['tiles']['cells']),int).reshape(s.h,s.w); cs=l['tiles']['colors']
        for k,tx in lk.items():
            m=cells==int(k)
            if not m.any(): continue
            T=s.tiled(tx); tint=np.ones((s.h,s.w,3),np.float32)
            for y,x in zip(*np.nonzero(m)): tint[y,x]=col(cs[y*s.w+x])[0]
            big=lambda a:np.repeat(np.repeat(a,s.p,0),s.p,1); mm=big(m).astype(np.float32); al=np.maximum(T[...,3],0); s.over(T[...,:3]*big(tint),mm*np.maximum(al,.999))
        cv=l['cave']; bits=np.unpackbits(np.array(nums(cv['bitmap']),np.uint8),bitorder='little'); C=s.w*4+3; Rr=s.h*4+3; s.cave=None
        if bits.any():
            b=bits[:C*Rr].reshape(Rr,C).astype(np.float32); big=cv2.resize(b,(C*16,Rr*16),interpolation=cv2.INTER_LINEAR); big=cv2.GaussianBlur(big,(0,0),7); f=s.p/64
            big=cv2.warpAffine(big,np.array([[f,0,-16*f*1.0],[0,f,-16*f*1.0]],float),(s.W,s.H)); m=1/(1+np.exp(-(big-.5)*40)); s.cave=m>.5
            fl=s.tiled('res://textures/tilesets/simple/tileset_cave.png')[...,:3]*col(cv['ground_color'])[0]
            dist=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,3)/s.p; fl=fl*(1-.45*np.exp(-dist/.35))[...,None]
            s.over(fl.astype(np.float32),m); out=cv2.distanceTransform((m<=.5).astype(np.uint8),cv2.DIST_L2,3)/s.p
            rim=((out>0)&(out<.28)).astype(np.float32); s.over(np.full_like(s.im,.33)*col(cv['wall_color'])[0].astype(np.float32)*2.4,cv2.GaussianBlur(rim,(0,0),1)); edge=((out>0)&(out<.05)|(out>.25)&(out<.3)).astype(np.float32); s.over(np.zeros_like(s.im)+.05,cv2.GaussianBlur(edge,(0,0),.7))
        items=[(p['layer'],0,i,p) for i,p in enumerate(l['patterns'])]+[(p['layer'],1,i,p) for i,p in enumerate(l['paths'])]+[(p['layer'],2,i,p) for i,p in enumerate(l['objects'])]
        for _,k,_,p in sorted(items,key=lambda z:(z[0],z[1],z[2])):
            if k==0:
                P=(pts(p['points'])+np.array(nums(p['position']))/256)*s.p; m=np.zeros((s.H,s.W),np.uint8); cv2.fillPoly(m,[np.round(P*16).astype(np.int32)],255,cv2.LINE_AA,4); T=s.tiled(p['texture']); c,a=col(p['color']); s.over(T[...,:3]*c.astype(np.float32),m/255.*T[...,3]*a)
                if p['outline']: cv2.polylines(s.im,[np.round(P).astype(np.int32)],True,(.05,.05,.05),2,cv2.LINE_AA)
            elif k==1:
                P=[q+np.array(nums(p['position']))/256 for q in pts(p['edit_points'])]; q=[P[0]]
                for a in P[1:]:
                    if np.hypot(*(a-q[-1]))>1e-6: q.append(a)
                if p['smoothness']>0: q=s.curve(q)
                s.strip(p['texture'],q,p['width']/256,closed=p['loop'])
            else: s.obj(p)
        segs=[]
        for w in l['walls']:
            P=list(pts(w['points'])); 
            if w['loop']: P=P+[P[0]]
            holes=[]
            for q in w['portals']: holes.append((np.array(nums(q['position']))/256,q['radius']/256))
            runs=[]
            for a,b in zip(P,P[1:]):
                n=np.hypot(*(b-a)); u=(b-a)/max(n,1e-6); cut=[]
                for c,r in holes:
                    t=np.dot(c-a,u); 
                    if -.01<=t<=n+.01 and abs(np.cross(u,c-a))<.06: cut.append((t-r,t+r))
                x=0
                for c0,c1 in sorted(cut)+[(n,n)]:
                    if c0-x>.02: runs.append((a+u*x,a+u*c0))
                    x=max(x,c1)
            im=art.img(w['texture']); th=im.size[1]/256
            ch=[]
            for a,b in runs:
                if ch and np.hypot(*(ch[-1][-1]-a))<1e-3: ch[-1].append(b)
                else: ch.append([a,b])
                segs.append((a,b))
            for c in ch: s.strip(w['texture'],c,th,tint=w['color'],shadow=.5)
            for q in w['portals']:
                o=dict(texture=q['texture'],position=q['position'],rotation=q['rotation'],scale=q.get('scale','Vector2( 1, 1 )')); s.obj(o)
                if 'window' not in q['texture'] and 'force' not in q['texture']:
                    c=np.array(nums(q['position']))/256; r=q['radius']/256; u=np.array([math.cos(q['rotation']),math.sin(q['rotation'])]); segs.append((c-u*r,c+u*r))
        s.segs=segs
        if light:
            amb=col(l['environment']['ambient_light'])[0]; Lm=np.zeros((s.H//4,s.W//4,3),np.float32)+amb.astype(np.float32); q=s.p/4
            yy,xx=np.mgrid[0:s.H//4,0:s.W//4]; A=np.array([a for a,b in segs]) if segs else np.zeros((0,2)); B=np.array([b for a,b in segs]) if segs else np.zeros((0,2))
            cav=None if s.cave is None else cv2.resize(s.cave.astype(np.uint8),(s.W//4,s.H//4),interpolation=cv2.INTER_NEAREST)
            for g in l['lights']:
                x,y=np.array(nums(g['position']))/256; r=g['range']; tx=np.asarray(art.img(g['texture'])).astype(np.float32)/255; tx=cv2.resize(tx[...,:3].max(2)*tx[...,3],(max(2,int(2*r*q)),)*2,interpolation=cv2.INTER_AREA)
                n=tx.shape[0]; x0,y0=int((x-r)*q),int((y-r)*q); X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+n,Lm.shape[1]),min(y0+n,Lm.shape[0])
                if X1<=X0 or Y1<=Y0: continue
                N=1080; th=np.arange(N)*2*np.pi/N; D=np.c_[np.cos(th),np.sin(th)]; lim=np.full(N,1e9)
                if len(A):
                    E=B-A; F=A-np.array([x,y]); den=D[:,0:1]*E[None,:,1]-D[:,1:2]*E[None,:,0]; den=np.where(abs(den)<1e-9,1e-9,den)
                    tt=(F[None,:,0]*E[None,:,1]-F[None,:,1]*E[None,:,0])/den; uu=(F[None,:,0]*D[:,1:2]-F[None,:,1]*D[:,0:1])/den; tt=np.where((tt>.02)&(uu>=-.001)&(uu<=1.001),tt,1e9); lim=tt.min(1)
                if cav is not None and cav[min(int(y*q),cav.shape[0]-1),min(int(x*q),cav.shape[1]-1)]:
                    st=np.arange(0,r*1.1,.08); px=np.clip(((x+D[:,0:1]*st)*q).astype(int),0,cav.shape[1]-1); py=np.clip(((y+D[:,1:2]*st)*q).astype(int),0,cav.shape[0]-1); hit=cav[py,px]==0; lim=np.minimum(lim,np.where(hit.any(1),st[hit.argmax(1)]+.15,1e9))
                dx=xx[Y0:Y1,X0:X1]/q-x; dy=yy[Y0:Y1,X0:X1]/q-y; rr=np.hypot(dx,dy); an=((np.arctan2(dy,dx)%(2*np.pi))*N/(2*np.pi)).astype(int)%N
                vis=np.clip((lim[an]+.12-rr)*8,0,1); c,a=col(g['color']); Lm[Y0:Y1,X0:X1]+=(tx[Y0-y0:Y1-y0,X0-x0:X1-x0]*vis)[...,None]*c.astype(np.float32)*g['intensity']*a
            s.im*=cv2.resize(Lm,(s.W,s.H),interpolation=cv2.INTER_LINEAR)
        if grid:
            for x in range(s.w+1): s.im[:,min(x*s.p,s.W-1)]*=.72
            for y in range(s.h+1): s.im[min(y*s.p,s.H-1),:]*=.72
        o=(np.clip(s.im,0,1)*255).astype(np.uint8).copy()
        if axes:
            for x in range(0,s.w,2): cv2.putText(o,str(x),(x*s.p+2,12),0,.42,(255,255,0),1,cv2.LINE_AA)
            for y in range(2,s.h,2): cv2.putText(o,str(y),(1,y*s.p+13),0,.42,(255,255,0),1,cv2.LINE_AA)
        return Image.fromarray(o)
def show(name,ppc=48,box=None,out=None,**k):
    from lib import OUT
    PV=OUT+'/Previews/'; os.makedirs(PV,exist_ok=True)
    im=V(f'{OUT}/{name}.dungeondraft_map',ppc).draw(**k)
    if box: im=im.crop([int(b*ppc) for b in box])
    im.save(PV+(out or name)+'.jpg',quality=88); return im.size
if __name__=='__main__':
    p=V(sys.argv[1],int(sys.argv[3]) if len(sys.argv)>3 else 48).draw(); p.save(sys.argv[2],quality=88)
