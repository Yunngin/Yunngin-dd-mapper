# finds floor that no door or gap reaches, and props sunk in the rock of cave maps. Props never block here.
import glob,os,re,warnings
import numpy as np,cv2
from lib import OUT
import view
from view import nums,pts
warnings.filterwarnings('ignore'); Q=8
for p in sorted(glob.glob(OUT+'/*.dungeondraft_map')):
    v=view.V(p,Q); l=v.l; W,H=v.w*Q,v.h*Q; block=np.zeros((H,W),np.uint8)
    tiles=np.array(nums(l['tiles']['cells']),int).reshape(v.h,v.w)>=0; floor=cv2.resize(tiles.astype(np.uint8),(W,H),interpolation=cv2.INTER_NEAREST)>0
    v.draw(light=False,grid=False,axes=False); cave=v.cave if v.cave is not None else np.zeros((H,W),bool)
    for w in l['walls']:
        P=list(pts(w['points'])); P=P+[P[0]] if w['loop'] else P; t=np.zeros((H,W),np.uint8)
        for a,b in zip(P,P[1:]): cv2.line(t,tuple(int(round(z*Q)) for z in a),tuple(int(round(z*Q)) for z in b),1,2)
        for d in w['portals']:
            if 'window' in d['texture']: continue
            c=np.array(nums(d['position']))/256*Q; cv2.circle(t,tuple(int(x) for x in c),max(3,int(d['radius']/256*Q)-1),0,-1)
        block|=t
    area=floor|cave; free=(area if cave.any() else np.ones((H,W),bool))&(block==0)
    n,lab,st,_=cv2.connectedComponentsWithStats(free.astype(np.uint8),connectivity=4); big=1+np.argmax(st[1:,4]) if n>1 else 0
    cut=cv2.morphologyEx((area&free&(lab!=big)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((6,6),np.uint8)); k,_,s,c=cv2.connectedComponentsWithStats(cut)
    iso=[tuple(round(float(z),1) for z in (c[i][0]/Q,c[i][1]/Q,s[i][4]/Q/Q)) for i in range(1,k) if s[i][4]>Q*Q*1.5]
    rock=[]
    if cave.any():
        for o in l['objects']:
            x,y=[z/256 for z in nums(o['position'])]; X,Y=int(min(max(x*Q,0),W-1)),int(min(max(y*Q,0),H-1))
            if not area[Y,X] and re.search('lantern|crate|barrel|chest|corpse|torch|cart|cocoon|mushroom|table|chair|bed',o['texture'],re.I): rock.append((o['texture'].split('/')[-1][:-4],round(x,1),round(y,1)))
    print(os.path.basename(p)[:-17],'| props per 100 squares:',round(100*len(l['objects'])/max(1,area.sum()/Q/Q if area.any() else v.w*v.h)),'| cut off (x, y, squares):',iso,'| in rock:',rock)
