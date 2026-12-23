from kit import *
def blob(cx,cy,rx,ry,n,r,j=.18,rot=0):
    o=[]
    for i in range(n):
        q=2*math.pi*i/n; k=1+r.uniform(-j,j); x,y=rx*k*math.cos(q),ry*k*math.sin(q); c,s_=math.cos(rot),math.sin(rot); o.append((round(cx+x*c-y*s_,2),round(cy+x*s_+y*c,2)))
    return o
def rock(m,P,w=1.0,top='terrain_rocky'):
    # a raised outcrop: rocky top, cliff edge, boulders fallen at its foot
    cx=sum(p[0] for p in P)/len(P); cy=sum(p[1] for p in P)/len(P); rad=sum(math.hypot(p[0]-cx,p[1]-cy) for p in P)/len(P)
    Q=[p for p in P]
    for x,y in Q: m.add('terrain',asset=D(top),shape=Cham(round((x+cx*1.0)/2,2),round((y+cy)/2,2),round(max(.6,math.hypot(x-cx,y-cy)*.5),2)),falloff=.3)
    m.add('path',asset=d('cliff'),points=[[a_,b] for a_,b in P[::-1]],width=float(w),closed=True)
    for i in range(int(rad*2.2)):
        q=m.r.uniform(0,6.28); x=cx+(rad+m.r.uniform(.3,1.1))*math.cos(q); y=cy+(rad+m.r.uniform(.3,1.1))*math.sin(q)
        if .5<x<m.w-.5 and .5<y<m.h-.5: m.o(d('boulder_%02d'%m.r.randint(9,20)),x,y,m.r.randrange(360),m.r.uniform(.8,1.4))
def dunes(m,n=7,tex='terrain_sandstone',slope=.32,wd=(.5,1.3),fall=1.6,seed=0):
    r=random.Random(seed)
    for i in range(n):
        y0=(i+.5)*(m.h+8)/n-6+r.uniform(-1,1); P=[(x,round(y0+slope*x*.5+1.3*math.sin(x/5.5+i),2)) for x in range(0,m.w+1,4)]; P=[(min(max(x,0),m.w),min(max(y,0),m.h)) for x,y in P]
        if len({p[1] for p in P})>2: m.add('terrain',asset=D(tex),shape=Tun(round(r.uniform(*wd),2),*P),falloff=fall,roughness=.2,seed=i)
def scatter(m,n,free,seed=5,plants=True):
    r=random.Random(seed); c=0
    while c<n:
        x,y=r.uniform(.6,m.w-.6),r.uniform(.6,m.h-.6)
        if not free(x,y): continue
        c+=1; q=r.random()
        if q<.45: m.o(d('boulder_%02d'%r.randint(12,20)),x,y,r.randrange(360),r.uniform(.7,1.3))
        elif q<.6: m.o(d('rubble_%02d'%r.choice((1,6,9,10,11,12))),x,y,r.randrange(360),.9)
        elif q<.7: m.o(d('boulder_%02d'%r.choice((2,4,5,6,7,10,11))),x,y,r.randrange(360),r.uniform(.9,1.4))
        elif plants and q<.93: m.o(d('grass_%02d'%r.choice((6,7,9,10,11,12,13))),x,y,0,r.uniform(1.1,1.6))
        elif plants: m.o(d('thorns_%02d'%r.choice((10,11,13,14,15,17))),x,y,r.randrange(360),1.3)
        else: m.o(d('boulder_%02d'%r.randint(12,20)),x,y,r.randrange(360),1)
def camp(name,night=False,seed=4):
    m=B(name,40,30,bg=D('terrain_sand'),amb='fff2dc' if not night else '5a6690',seed=seed); r=m.r
    dunes(m,8,seed=3); m.add('terrain',asset=D('terrain_cracked_earth'),shape=Cham(34.5,25.5,3.4),falloff=2.2); m.add('terrain',asset=D('terrain_cracked_earth'),shape=Cham(5,3.2,2.4),falloff=2)
    rock(m,blob(7.6,8.6,4.9,3.3,11,random.Random(2),.16,.5),1.3); rock(m,blob(30.6,5.4,3.3,2.3,9,random.Random(5),.16,-.3),1.2); rock(m,blob(33.8,16.8,1.9,2.6,8,random.Random(8),.14),1.1); rock(m,blob(7.4,24.2,2.4,1.7,8,random.Random(9),.15),1.1)
    fx,fy=20.5,15.6
    m.add('terrain',asset=D('terrain_rocky'),shape=Cham(fx,fy,1.7),falloff=1.4)
    # trails in and out
    m.path(D('paths/wagon_trail'),[(39.9,22.6),(33,21.6),(28,22.4),(25.4,21.4)],1.6)
    # ring of the camp: tripwire with bells, two gaps with stakes, traps on the soft approaches
    ring=[(20.6+10.3*math.cos(q),15.2+9.9*math.sin(q)) for q in [math.radians(x) for x in range(78,184,15)]]; ring2=[(20.6+10.3*math.cos(q),15.2+10.4*math.sin(q)) for q in [math.radians(x) for x in range(249,336,14)]]
    m.path(D('paths/rope'),ring,.09); m.path(D('paths/rope'),ring2,.09)
    for i,(x,y) in enumerate(ring+ring2): 
        m.o(d('pillar_wood_02'),x,y,0,.8)
        if i%2: m.o(d('metal_bar'),x+.18,y+.12,30,.35,'ffc9a040')
    for x,y,q in ((28.6,18.9,70),(27.6,20.9,48),(29.2,11.8,110)): m.o(d('barried_wood_01'),x,y,q+90,1.0)
    for x,y in ((31.2,20.4),(30.4,23.6),(24.0,26.0),(15.2,25.4),(30.9,12.9)): m.o(d('bear_trap_0%d'%r.choice((1,2))),x,y,r.randrange(360),1.0)
    # low windbreak of stacked stones on the weather side
    for i in range(12): m.o(d('boulder_%02d'%r.choice((2,4,5,7,11))),12.6+i*.62+r.uniform(-.12,.12),21.9+math.sin(i/3.2)*.5,r.randrange(360),r.uniform(.8,1.05))
    for i in range(8): m.o(d('boulder_%02d'%r.choice((2,4,5,7,11))),25.4+i*.6,8.4+i*.22+r.uniform(-.1,.1),r.randrange(360),r.uniform(.8,1.05))
    # fire
    for i in range(9): q=i/9*6.283; m.o(d('boulder_%d'%r.randint(12,16)),fx+.85*math.cos(q),fy+.85*math.sin(q),r.randrange(360),1.0)
    m.o(d('campfire_07'),fx,fy,0,1.15); m.o(d('spit_roast_01'),fx,fy,90,1.25); m.o(d('big_bowl_04'),fx+1.5,fy+.55,0,1); m.o(d('burned_wood_01'),fx-1.35,fy+.9,0,.9)
    for an,c in ((205,'ff8c4a3c'),(290,'ff4a6076'),(20,'ff77784e'),(120,'ffb08a54')):
        q=math.radians(an); m.o(d('camp_mat_0%d'%r.choice((1,2))),fx+2.15*math.cos(q),fy+2.15*math.sin(q),an+90,1.5,c)
    m.o(d('log_01'),fx-.3,fy+2.4,75,1.2); m.o(d('cup'),fx+1.75,fy-.9,0,.8); m.o(d('plate_01'),fx-1.8,fy-.3,0,1); m.o(d('bottle_01'),fx+2.3,fy+.95,70,.9)
    # four tents, four owners
    c1,c2,c3,c4=('ff8a4436','ff48607a','ff6f7348','ffc49a5c')
    m.o(d('carpet_05'),16.4,12.7,40,1.3,c1); m.o(d('tent_03'),15.4,11.2 if 0 else 11.6,-45,1.2,c1)        # the fighter
    m.o(d('weapon_shelf_01'),13.0,13.4,-90,1.05); m.o(d('shield_01'),14.0,13.9,20,1.3); m.o(d('sword_03'),17.7,11.3,30,1); m.o(d('chest_01'),17.6,10.5,-20,1)
    m.o(d('carpet_05'),23.7,12.9,-40,1.3,c2); m.o(d('tent_03'),24.7,11.6,45,1.2,c2)      # the scholar
    m.o(d('design_table_02'),27.2,13.0,80,1.15); m.o(d('stool') if 0 else d('round_chair_01'),26.3,13.2,0,.9); m.o(d('small_chest_01'),22.4,10.6,10,1.3); m.o(d('lantern_02'),27.3,12.0,0,1.1)
    m.o(d('carpet_05'),16.1,18.6,140,1.3,c3); m.o(d('tent_03'),14.9,19.4,225,1.2,c3)     # the scout
    m.o(d('bow_01'),12.6,18.3,75,1.0); m.o(d('crossbow'),13.0,17.3,30,1.1); m.o(d('rug_wolf'),17.4,20.0,70,1.0); m.o(d('sack_02'),13.4,21.0,0,1.1)
    m.o(d('carpet_05'),24.4,18.9,-140,1.3,c4); m.o(d('tent_03'),25.5,19.7,135,1.2,c4)    # the healer / quartermaster
    m.o(d('chest_open_01'),23.4,20.8,10,1.1); m.o(d('sack_11'),22.6,20.4,0,1); m.o(d('basket') if 0 else d('sack_12'),22.7,21.1,0,1)
    # supply awning in the lee of the big rock
    for x,y in ((14.4,6.2),(18.4,6.2),(14.4,9.0),(18.4,9.0)): m.o(d('pillar_wood_01'),x,y,0,1.1)
    m.path(D('paths/rope'),[(14.4,6.2),(13.4,5.2)],.07); m.path(D('paths/rope'),[(18.4,6.2),(19.5,5.2)],.07); m.path(D('paths/rope'),[(18.4,9.0),(19.6,9.8)],.07)
    m.os((d('barrel_01'),15.0,6.7,0,1.1),(d('barrel_02'),15.95,6.65,0,1.1),(d('barrel_01'),14.95,7.65,0,1.1),(d('crate_01'),17.6,6.8,3,1.15),(d('crate_04'),17.7,7.8,-4,1.1),(d('crate_02'),16.7,6.7,-3,1.1),(d('sack_05'),16.0,8.4,20,1.2),(d('sack_06'),16.5,8.5,-10,1.2),(d('rope_01'),17.0,8.0,0,1.1),(d('fruit_box_01'),15.6,7.9,0,1))
    m.o(d('carpet_04'),16.4,7.6,0,1.45,'88ecd6a4')
    # horses at the line, cart, fodder
    m.path(D('paths/rope_(thick)'),[(28.7,14.4),(31.6,14.0)],.12); 
    for x,y,q,h in ((29.0,15.5,92,'horse_01'),(30.0,15.4,88,'horse_02'),(31.0,15.4,94,'horse_01')): m.o(d(h),x,y,q,1.15)
    m.o(d('horse_03'),27.6,16.5,170,1.1); m.o(d('trough_barn_04'),30.1,13.4,-6,1.0); m.o(d('hay_pile'),32.0,13.0 if 0 else 14.6,0,.85); m.o(d('hay_floor_01'),31.6,16.6,0,1.1); m.o(d('cart_01'),25.2,23.2,68,1.05,'ffb08a54')
    m.o(d('bucket'),28.7,13.5,0,1)
    # lookout on the big outcrop
    m.o(d('ladder_04'),10.9,11.0,52,1.5); m.o(d('camp_mat_01'),7.2,8.3,25,1.5,'ff6f7348'); m.o(d('crossbow'),8.4,7.5,-40,1.1); m.o(d('bowl_lamp_02') if not night else d('bowl_lamp_01'),6.6,9.3,0,1.2); m.o(d('sack_02'),6.5,7.5,0,1)
    for x,y,q in ((8.9,6.9,20),(9.6,8.2,60),(5.0,7.3,-60),(7.4,6.2,0)): m.o(d('boulder_%02d'%r.choice((2,4,7))),x,y,q,1.05)
    # latrine, cache, refuse pit: the marks of people who have done this before
    m.o(d('toilet_01'),35.4,8.0,30,1.1); m.o(d('shovel'),36.3,8.4,40,1.2); m.o(d('dirt_pile_06'),34.6,8.9,0,1.2)
    m.o(d('trap_door_01'),11.3,15.9,12,1.0); m.o(d('grass_13'),11.8,15.4,0,1.5); m.o(d('boulder_04'),10.8,15.2,0,.9); m.o(d('dirt_pile_05'),12.0,16.5,0,1.1)
    m.o(d('shovel'),20.6,22.9,10,1.1); m.o(d('pickaxe') if 0 else d('blacksmith_tool_01'),21.3,22.8,-15,1.2); m.o(d('plank_01'),18.7,23.1,5,1.3)
    if night: return m
    scatter(m,58,lambda x,y:((x-20.5)/11.6)**2+((y-15)/11)**2>1 and math.hypot(x-7.6,y-8.6)>5.4 and math.hypot(x-30.6,y-5.4)>4,7)
    m.l(fx,fy,5,'ff9a40',.35)
    return m
if __name__=='__main__': camp('2 Desert Camp').write()
