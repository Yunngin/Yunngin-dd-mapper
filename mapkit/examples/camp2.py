from kit import *; from camp1 import *
def night():
    m=camp('2A Desert Camp - Raiders at Night',True,9); r=m.r
    scatter(m,45,lambda x,y:((x-20.5)/11.6)**2+((y-15)/11)**2>1 and math.hypot(x-7.6,y-8.6)>5.4 and math.hypot(x-30.6,y-5.4)>4,7)
    # the healer's tent is burning, a trap is sprung, and the wire is cut on the south side
    m.scorch(25.6,19.8,2.0); 
    for x,y,q in ((25.0,19.3,1.3),(26.1,20.2,1.1),(25.7,18.8,.9),(24.7,20.4,.8)): m.o(d('fire_0%d'%r.choice((2,3,5,6))),x,y,r.randrange(360),q)
    for x,y,q in ((26.8,18.2,2.2),(28.2,16.6,1.8)): m.o(d('smoke_0%d'%r.choice((3,5))),x,y,r.randrange(360),q)
    for x,y,n in ((23.9,25.9,'corpse_03'),(17.6,24.0,'corpse_08'),(29.6,20.6,'corpse_01')): m.blood(x,y,1.0); m.o(d(n),x,y,r.randrange(360),1.0)
    m.path(D('paths/blood_trail'),[(23.9,25.9),(22.2,24.4),(21.7,22.4)],.3)
    for x,y,q in ((22.6,24.2,-30),(16.8,22.7,200),(27.9,17.6,80),(14.2,23.0,15),(24.5,16.9,120)): m.o(d('arrow_01'),x,y,q,1.0)
    m.o(d('sword_02'),22.3,24.9,50,1); m.o(d('sword_05'),17.0,24.6,120,1); m.o(d('torch_01'),20.9,27.3,30,1.1); m.o(d('torch_01'),13.4,26.6,-40,1.1); m.o(d('torch_01'),32.6,24.0,70,1.1)
    for i,x in enumerate((9.6,10.6,11.7)): m.o(d('horse_0%d'%(1+i%3)),x,27.6+i*.3,[100,86,160][i],1.1)
    # light: fires, lanterns, torches out in the dark, moon on the dunes
    m.l(20.5,15.6,8,'ff9a40',1.3); m.l(25.5,19.6,7,'ff6a20',1.35); m.l(27.3,12,3.6,'ffc070',.9); m.l(6.6,9.3,3.4,'ffc070',.8); m.l(15.6,7.6,3,'ffc070',.7)
    for x,y in ((20.9,27.1),(13.4,26.4),(32.6,23.8)): m.l(x,y,3.6,'ff8a30',1.0)
    m.o(d('lantern_01'),17.2,9.2,0,1.1); m.l(17.2,9.2,2.6,'ffc070',.6)
    return m
def canyon():
    m=B('2B Desert Camp - Slot Canyon Oasis',40,28,bg=D('terrain_sandstone'),amb='f0dcc4',seed=5); r=m.r
    # canyon floor: sand winding between rock walls
    top=[(0,7.5),(5,6.4),(10,4.6),(15,3.4),(21,4.2),(26,3.0),(31,4.6),(35,7.4),(40,8.4)]; bot=[(0,16.4),(5,18.6),(9,22.6),(15,24.6),(21,23.4),(26,24.4),(31,22.2),(35,18.4),(40,17.2)]
    m.add('terrain',asset=D('terrain_rocky'),shape=dict(type='rectangle',x=0,y=0,width=40,height=5) if 0 else Tun(6,*[(x,max(0,y-3.2)) for x,y in top]),falloff=2,roughness=.5); m.add('terrain',asset=D('terrain_rocky'),shape=Tun(6,*[(x,min(28,y+3.2)) for x,y in bot]),falloff=2,roughness=.5,seed=3)
    m.add('terrain',asset=D('terrain_sand'),shape=Tun(9,(0,12),(8,12.4),(16,13.6),(24,13.4),(32,13),(40,12.8)),falloff=2.0); m.add('terrain',asset=D('terrain_sand'),shape=Cham(19,14,8.6),falloff=2)
    m.path(d('cliff'),top,1.7); m.path(d('cliff'),bot[::-1],1.7)
    m.path(d('cliff'),[(8,2.4),(13,1.3),(20,2.0),(27,.9),(33,2.4)],1.0); m.path(d('cliff'),[(33,25.0),(27,26.8),(20,25.9),(13,27.0),(7,25.2)],1.0)
    rock(m,blob(31.6,13.4,2.2,1.5,8,random.Random(4),.15,.4),1.0); rock(m,blob(7.6,13.8,1.7,1.2,8,random.Random(6),.15,-.3),.95)
    # spring under the north wall
    w=a('floor_1_1_1_1')
    for x,y,R_,c in ((16.4,8.0,2.9,'ff4f7f86'),(19.0,8.4,2.3,'ff4f7f86'),(14.4,8.9,1.6,'ff4f7f86')): m.pat(w,Circ(x,y,R_+.18),'ff8a6a48')
    for x,y,R_ in ((16.4,8.0,2.9),(19.0,8.4,2.3),(14.4,8.9,1.6)): m.pat(w,Circ(x,y,R_),'ff4d8a90')
    for x,y,R_ in ((16.6,7.8,2.1),(18.8,8.1,1.5)): m.pat(w,Circ(x,y,R_),'ff3a6f7e')
    m.pat(w,Circ(17.2,7.7,1.2),'ff2c566a')
    for i in range(30):
        q=i/30*6.283; x=17+4.7*math.cos(q)+r.uniform(-.2,.2); y=8.2+3.0*math.sin(q)+r.uniform(-.2,.2)
        if y<5.6: continue
        m.o(d(r.choice(['grass_01','grass_03','grass_04','grass_22','boulder_%d'%r.randint(12,19),'grass_24','bush_green_simple_04'])),x,y,r.randrange(360),r.uniform(.9,1.4))
    for x,y,n,k in ((12.2,7.0,1,1.0),(21.6,6.6,2,1.05),(22.9,9.2,3,.9),(11.4,10.3,3,.9),(18.0,11.6,1,.75)): m.o(d('palm_tree_0%d'%n),x,y,r.randrange(360),k)
    m.o(d('bucket'),17.4,11.0,0,1.1); m.o(d('bucket'),16.7,11.2,0,1); m.o(d('rope_02'),18.2,10.8 if 0 else 11.1,0,.9) if 0 else None
    # the camp hugs the south wall
    fx,fy=20.4,16.8
    m.add('terrain',asset=D('terrain_rocky'),shape=Cham(fx,fy,1.4),falloff=1.2)
    for i in range(9): q=i/9*6.283; m.o(d('boulder_%d'%r.randint(12,16)),fx+.85*math.cos(q),fy+.85*math.sin(q),r.randrange(360),1)
    m.o(d('campfire_07'),fx,fy,0,1.15); m.o(d('campfire_08') if 0 else d('big_bowl_05'),fx-1.3,fy+.7,0,1.1); m.o(d('log_01'),fx+2.0,fy-.4,150,1.2); m.o(d('camp_mat_01'),fx-.2,fy-1.9,4,1.5,'ff77784e'); m.o(d('camp_mat_02'),fx-2.2,fy-.5,95,1.5,'ff8c4a3c')
    C=('ff8a4436','ff48607a','ff6f7348','ffc49a5c')
    m.os((d('tent_06'),14.2,18.6,-20,1.05),(d('tent_06'),17.4,21.2,10,1.05),(d('tent_06'),22.7,21.0,-15,1.05),(d('tent_06'),26.0,18.6,30,1.05))
    for (x,y,q),c in zip(((15.4,17.4,45),(17.9,19.4,5),(22.2,19.2,-10),(24.6,17.5,-50)),C): m.o(d('carpet_05'),x,y,q,1.05,c)
    m.os((d('weapon_shelf_02'),12.0,19.9,60,1),(d('shield_02'),12.7,17.2,20,1.2),(d('chest_01'),15.9,22.2 if 0 else 19.6,-30,1),(d('design_table_02'),20.3,21.4,0,1.1),(d('round_chair_02'),20.3,20.5,0,.9),(d('lantern_02'),20.9,21.3,0,1),(d('crossbow'),24.4,20.4,-40,1),(d('small_chest_01'),27.7,17.6,40,1.3),(d('bow_01'),27.4,20.3,120,1))
    m.os((d('barrel_01'),10.6,17.2,0,1.05),(d('barrel_02'),10.2,18.1,0,1.05),(d('crate_01'),11.4,18.2 if 0 else 18.6,10,1.05),(d('crate_04'),10.6,19.2,-8,1),(d('sack_05'),12.2,18.9 if 0 else 21.2,0,1.1),(d('sack_06'),12.9,21.6,20,1.1))
    # clothesline between palms, animals in the shade of the bend
    m.path(D('paths/rope'),[(22.0,7.0),(24.4,7.9),(27.4,6.2)],.07); m.o(d('floor_cloth_03'),24.0,7.9,10,1.5); m.o(d('floor_cloth_01'),25.3,7.6,-10,1.5); m.o(d('pillar_wood_02'),27.4,6.2,0,1)
    m.path(D('paths/rope_(thick)'),[(26.6,9.2),(30.2,8.8)],.12)
    for x,h,q in ((27.0,'horse_01',90),(28.1,'horse_02',94),(29.2,'horse_01',87),(30.2,'horse_03',92)): m.o(d(h),x,10.3,q,1.1)
    m.o(d('hay_pile'),25.7,10.2,0,.85); m.o(d('trough_barn_04'),27.6,8.4 if 0 else 7.9,-4,1)
    # both mouths of the canyon are held
    m.path(D('paths/rope'),[(4.2,8.0),(4.0,12.0),(4.6,17.0)],.09); m.path(D('paths/rope'),[(36.6,9.4),(36.2,13.0),(36.4,17.0)],.09)
    for x,y in ((4.1,10),(4.2,14.4),(36.4,11.2),(36.2,15.2)): m.o(d('metal_bar'),x,y,20,.35,'ffc9a040'); m.o(d('pillar_wood_02'),x,y-.4,0,.8)
    for x,y,q in ((5.6,10.6,85),(5.8,16.0,100),(34.4,11.0,92),(34.2,16.6,75)): m.o(d('barried_wood_01'),x,y,q,1.0)
    for x,y in ((2.6,11.6),(2.4,14.6),(38.0,12.4),(38.2,14.8)): m.o(d('bear_trap_02'),x,y,r.randrange(360),1)
    for x,y in ((9.4,11.4),(9.8,12.3),(30.0,17.0),(30.6,18.0),(24.8,13.0)): m.o(d('boulder_%02d'%r.choice((2,4,7,10))),x,y,r.randrange(360),1.2)
    # sniper's ledge and the shelter cut in the wall
    m.o(d('ladder_05'),29.6,21.9 if 0 else 21.6,10,1.4); m.o(d('camp_mat_01'),28.9,25.0,0,1.4,'ff6f7348'); m.o(d('crossbow'),30.0,24.6,0,1.05); m.o(d('cave_hole_05'),11.6,4.9,20,1.2); m.o(d('skeleton') if 0 else d('spiderweb_01'),11.2,5.2,0,.8)
    scatter(m,46,lambda x,y:(y<1.6 or y>26.6 or 8.6<y<16.5 and (x<9 or x>31)) or (x>34 or x<6) ,9,True)
    m.l(fx,fy,4.5,'ff9a40',.45)
    return m
def expedition():
    m=B('2C Desert Camp - Off-World Expedition',44,32,bg=D('terrain_sand'),amb='e8d4c8',seed=15); r=m.r
    dunes(m,8,seed=8,slope=.28); m.add('terrain',asset=D('terrain_cracked_earth'),shape=Cham(33.5,10.5,5.2),falloff=2.5)
    rock(m,blob(5.4,6.4,3.8,2.6,10,random.Random(12),.16,.2),1.2); rock(m,blob(5.0,28.2,3.2,1.9,9,random.Random(13),.16,-.2),1.15); rock(m,blob(41.0,26.6,2.0,2.6,8,random.Random(14),.14),1.1)
    # what they came for: a downed ship, half swallowed, ringed by the dig
    m.scorch(33.2,10.4,3.6,False); 
    ship=[k for k in A if '/28A ' in k and '0003-shadowed' in k][0]; m.o(ship,33.4,10.2,0,1.75)
    P=blob(33.4,10.4,6.6,5.2,13,random.Random(3),.08); m.add('path',asset=d('cliff'),points=[list(p) for p in P],width=.8,closed=True)
    for i in range(18): q=r.uniform(0,6.28); m.o(d('rubble_%02d'%r.choice((1,6,7,9,15))),33.4+5.4*math.cos(q),10.4+4.2*math.sin(q),r.randrange(360),.9)
    m.os((s('Jet Engine'),28.0,14.0 if 0 else 13.0,70,1.2),(s('SF Battery1.1'),38.0,13.3,30,1.4),(s('Floor Panel'),29.2,7.9,25,1.3),(s('Fence Overturned'),37.6,7.6,-40,1.1),(s('Cylinder Engine'),30.0,14.1 if 0 else 14.3,15,1.2))
    m.o(s('Stairs') if 0 else a('stairs_3_1_1_1_1x1'),28.0,16.0 if 0 else 14.9,35,1.2)
    for x,y in ((29.4,12.4),(36.8,14.2),(38.6,9.6),(31.0,5.8)): m.o(s('SF lamp'),x,y,r.randrange(360),1.7)
    m.o(s('Analyzer'),31.6,13.0,0,1.2); m.o(s('SF Drone1'),35.0,7.6,20,1.5)
    # four shelters: two modules a side, plated decks between
    dk=a('metal-grid_2_1_1_1')
    m.pat(dk,Poly((13,11),(20,11),(20,13),(22,13),(22,19),(20,19),(20,21),(13,21),(13,19),(11,19),(11,13),(13,13)),'ffb5a894'); m.pat(a('floor-grid_1_1_2_1'),Poly((14,13),(18,13),(18,19),(14,19)),'ffb9ad98')
    m.path(a('signs_1_4_1_2'),[(13,11),(20,11),(20,13),(22,13),(22,19),(20,19),(20,21),(13,21),(13,19),(11,19),(11,13),(13,13)],.18,True,True)
    H=[(10,6,5,4),(17,6,5,4),(10,22,5,4),(17,22,5,4)]
    for i,(x,y,w_,h) in enumerate(H):
        m.rm(R(x,y,w_,h),wall=a('wall_1_1'),fc='77736c'); m.pat(a('floor_3_1_2_1'),R(x,y,w_,h),['ffc9b8a8','ffb4bcc4','ffb9bda6','ffc8bda0'][i]); up=y<11
        m.door(f'R{i}',x+2.5,y+h if up else y,a('door_3_1_x1')); m.door(f'R{i}',x if i%2==0 else x+w_,y+2,a('window_1_1_x1'))
        m.o(a('bed_1_1_1_1'),x+.75,y+1.15 if up else y+h-1.15,0 if up else 180,.95); m.o(a('table_nightstand_1_1_1') if 0 else s('SF Case'),x+1.7,y+.55 if up else y+h-.55,0,1.4)
        m.l(x+2.5,y+2,3.2,['ffd0a0','b0d8ff','c8ffc0','ffe0a0'][i],.65)
    m.os((s('SF Rifle2.1'),13.6,6.5,0,1.8),(s('SF Armchair1'),14.2,8.6,40,1.2),(s('SF Crate6'),14.3,7.0 if 0 else 6.7,0,.8), (s('SF table'),20.6,7.0,0,1),(s('SF Chair'),20.6,8.0,180,1.1),(s('SF Monitor'),21.4,8.8,-90,.9), (s('Medical Bed'),14.2,24.2,0,1.05),(s('SF MedKit-Red1'),13.2,25.4,0,1.6),(s('SF MedKit-Red2'),13.8,25.5,20,1.6),(s('Embryo Chamber3') if 0 else s('Lab Object4'),11.0,22.9,0,.8),(s('SF Crate2'),21.2,25.2,0,.85),(s('SF Gun2.1'),20.2,25.5,5,1.8),(s('SF Crate9'),21.3,23.2,0,.85))
    ch2=s('SF Chair')
    # mess table and stove on the deck
    m.o(a('table_1_1_2_1'),16,15.4,90,1.2); m.o(a('table_1_1_2_1'),16,17.4,90,1.2) if 0 else None
    m.around(s('SF Chair'),16,15.4,4,1.15,90,1.1,45); m.o(d('cup'),15.9,15.0,0,.8); m.o(d('plate_01'),16.1,15.8,0,1); m.o(s('Industrial Battery1'),12.0,13.6,90,1.1); m.o(s('Replicator'),19.0,11.7,0,1.2); m.o(t(1612),14.2,11.7,0,1.05); m.o(s('SF Tablet'),14.0,11.7,10,1.6); m.o(s('SF Capsules'),14.6,11.65,0,.9); m.o(s('SF Crate1'),20.9,14.0,0,.95); m.o(s('Command Desk3'),20.9,16.4,90,1); m.o(s('SF Monitor'),21.1,16.0,90,.85); m.o(ch2,20.0,16.4,-90,1.1); m.o(s('SF Crate8'),11.9,17.6,0,1); m.o(s('SF Crate7'),11.9,16.4,0,1); m.o(s('Container1'),14.0,20.0,90,.95); m.o(a('crate_7_1_1_4'),16.4,20.3,0,1); m.o(s('SF Barrel2'),12.0,15.2,0,1); m.o(a('space-suit_2_1_1_1'),14.0,18.0,30,1.2); m.o(s('SF Fuel PumpH'),11.6,18.6,0,.9); m.o(s('Barrel Container1'),19.5,19.9,0,.9); m.o(s('Water Filter'),18.6,20.2,0,.9); m.o(s('SF Lamp2'),16,18.2,0,1.6)
    # power, water, comms
    for x,y,q in ((24.2,24.6,0),(26.6,24.8,3),(24.3,27.0,-2),(26.7,27.2,2)): m.o(s('Solar Panel'),x,y,q,1.25)
    m.o(s('Satellite Dish'),24.0,7.2,-20,1.25); m.o(s('Industrial Battery2'),22.6,22.0 if 0 else 21.6,90,1.1); m.path(a('cable_1_1_3'),[(24.0,24.0),(23.0,22.4),(22.6,21.9)],.1); m.path(a('cable_1_1_3'),[(22.6,21.0),(21.6,19.0),(21.0,18.0)],.1); m.path(a('cable_1_1_3'),[(23.4,7.9),(22.6,9.6),(21.0,12.0)],.1)
    m.path(a('cable_1_1_3'),[(21.0,14.4),(24.4,14.8),(27.6,12.8),(29.2,12.4)],.1)
    # vehicles
    rover=[k for k in A if '/Scifi&Military Vehicles/' in k and '/Shadowed/' in k]; 
    m.o(s('Cyberpunk SUV'),30.6,20.4,70,2.0); m.o(s('Cyberpunk SUV'),34.2,21.4,82,2.0); m.o(s('SF Moon Runner'),27.6,20.2 if 0 else 21.4,15,1.3); m.o(s('SF Fuel Pump'),37.0,20.0,0,1.3); m.o(t(1511),38.0,20.6,0,1.1); m.o(s('Yellow Barrel1'),37.9,21.6,0,1.2); m.o(s('Yellow Barrel3'),37.2,21.9,0,1.2)
    m.path(D('paths/wagon_trail'),[(43.9,18.6),(38,18.4),(32,19.0),(26,18.6),(21.6,16.4)],1.7); m.path(D('paths/wagon_trail'),[(29,20.6),(29.6,17.6),(31.8,15.8)],1.5)
    # cargo
    m.os((s('SF Container4'),7.2,13.2,0,1),(s('SF Container5'),7.4,15.3,4,1),(s('SF Crate4'),9.0,13.0,8,1),(s('SF Crate3'),8.9,14.2,0,1),(s('SF Crate Orange'),9.0,16.4,-6,1),(s('SF Storage'),7.0,17.6,90,1),(s('SF Crate8'),9.1,18.0,0,1))
    m.o(s('Landing Pad'),25.6,10.6,0,1.5) if 0 else None
    # defences: sentry guns, light fence, sandbag nests on the approaches
    for x,y,q in ((4.0,20.6,-60),(27.6,28.9,170),(41.2,14.8,80),(15.8,2.8,0)):
        m.o(t(404),x,y,q,3.0) if 0 else m.o(t(396),x+.0,y,q,2.4); m.o(t(495),x,y+.15,q+ (0),1.0)
    fence=s('Security Fence')
    for i in range(6): m.o(fence,9.6+i*2.0,29.2+.12*i,3,1.1)
    for i in range(5): m.o(fence,3.1,10.6+i*2.0,90,1.1) if i!=2 else None
    for i in range(5): m.o(fence,11.0+i*2.0,3.6,-2,1.1) if i not in (2,) else None
    for x,y in ((21.8,29.8),(3.0,22.6),(22.8,3.8),(42.6,16.6)): m.o(s('Ground Light1'),x,y,0,1.6)
    m.o(s('Battle Droid'),24.2,17.4,-60,1.1); m.o(s('Battle Droid'),10.6,19.9 if 0 else 28.0,180,1.1)
    m.o(d('camp_mat_01'),5.2,6.4,20,1.4,'ff8c8276'); m.o(s('Sniper Rifle1.1'),6.2,5.8,-20,2.0); m.o(s('SF Lamp4'),4.4,5.6,0,1.4)
    def free(x,y): return not(8<x<23 and 3<y<28.5) and not(22<x<40 and 4<y<29) and math.hypot(x-5.4,y-6.4)>4.6 and math.hypot(x-7,y-27)>4 and not(4<x<11 and 11<y<20)
    scatter(m,52,free,17)
    m.l(16,16,5,'ffd9a0',.55)
    for x,y in ((29.4,12.4),(36.8,14.2),(38.6,9.6),(31.0,5.8)): m.l(x,y,3.6,'a8e0ff',.45)
    return m
if __name__=='__main__':
    camp('2 Desert Camp').write(); night().write(); canyon().write(); expedition().write()
