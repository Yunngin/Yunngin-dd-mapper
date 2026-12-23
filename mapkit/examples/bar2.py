from kit import *; from bar1 import bar
def ngon(cx,cy,r,n=16,ph=0): 
    o=[]
    for i in range(n):
        q=(round(cx+r*math.cos(2*math.pi*(i+ph)/n)),round(cy+r*math.sin(2*math.pi*(i+ph)/n)))
        if not o or q!=o[-1]: o.append(q)
    return o
def orbital():
    m=B('1B Spaceport Bar - Orbital Ring',40,40,floor=D('tileset_concrete_slab'),wall=a('wall_1_2'),bg=a('space-background_2_3_1_3x3') if 0 else [v for n,v in __import__('kit')._ada.items() if n.startswith('space-background_2_3')][0],amb='8c8ca6',seed=11); r=m.r
    IN=a('wall_1_1'); ch=s('SF Chair1'); st=s('Orange Bar Chair1')
    m.o(a('planet_1_1'),36,4.5,20,1.5); 
    for x,y in ((3,6),(36,31),(5,35),(31,37),(2,24)): m.o(a('star_1_1_2'),x,y,0,.8)
    hull=a('hull_1_2_1_3x3')
    m.pat(hull,Poly(*ngon(20,20,17)),'ffb4b4c4'); m.pat(hull,R(17,35,6,5),'ffb4b4c4'); m.pat(hull,R(0,17,5,6),'ffb4b4c4'); m.pat(hull,R(35,17,5,6),'ffb4b4c4')
    ring=ngon(20,20,15)
    m.rm(Poly(*ring),fc='4a4a55'); m.rm(R(18,34,4,6),fc='4a4a55'); m.rm(R(0,18,6,4),fc='4a4a55'); m.rm(R(34,18,6,4),fc='4a4a55')
    m.pat(a('floor_3_1_1_1'),Poly(*ring),'ff77707c'); m.pat(a('metal-grid_2_1_1_1'),Poly(*ngon(20,21,10)),'ff8a7468'); m.pat(a('hole-grid_2_1'),Poly(*ngon(20,21,6)),'ffa48a78')
    for q in (R(18,34,4,6),R(0,18,6,4),R(34,18,6,4)): m.pat(a('metal-grid_2_2_2_1'),q,'ff8890a0')
    # galley across the top, hidden armory behind its cold store
    xs=sorted(p for p in ring); 
    W0=m.wl((7,12),(33,12),wall=IN); W1=m.wl((13,12),(13,7),wall=IN); W2=m.wl((25,12),(25,6),wall=IN); W3=m.wl((29,12),(29,8),wall=IN)
    m.pat(a('floor_3_1_2_1'),R(13,6,12,6),'ffb0ada0'); m.pat(a('floor_3_1_1_1'),R(25,8,4,4),'ffa8c4d2')
    m.door(W0,17,12,a('door_1_1_1_x1')); m.door(W0,20.5,12,a('window_1_1_x1')); m.door(W0,22.5,12,a('window_1_1_x1')); m.door(W2,25,10,a('door_4_1_x1')); m.door(W3,29,10,a('door_1_1_1_x1')); m.door(W1,13,10,a('door_1_1_1_x1'))
    m.door(W0,10.5,12,a('security-door_1_1_x1'))
    m.door('R0',20,40,a('security-door_1_3_x2')); m.door('R0',0,20,a('security-door_1_3_x2')); m.door('R0',40,20,a('security-door_1_3_x2'))
    W4=m.wl((18,35),(22,35),wall=IN); m.door(W4,20,35,a('door_3_6_x2')); W5=m.wl((5,18),(5,22),wall=IN); m.door(W5,5,20,a('door_3_6_x2')); W6=m.wl((35,18),(35,22),wall=IN); m.door(W6,35,20,a('door_3_6_x2'))
    for x,y in ((17,35),(23,35)): pass
    # round bar: counter ring, bottle column
    C=lambda R_,n=28,s0=0,s1=360:[(20+R_*math.cos(math.radians(s0+(s1-s0)*i/n)),21.5+R_*math.sin(math.radians(s0+(s1-s0)*i/n))) for i in range(n+1)]
    m.path(a('outer-hull_line_2_1'),C(4.3,36,-68,248),.95); m.o(a('holo-table_2_1_1_1'),20,21.5,0,1.35)
    for i in range(12): q=math.radians(i*30); m.o(d('bottle'),20+1.75*math.cos(q),21.5+1.75*math.sin(q),0,.6,['ff3f7f6a','ff8a5a20','ff7a2f5f','ff2f6f8f'][i%4])
    m.o(s('Barrel'),17.6,19.9,0,1); m.o(s('Barrel'),22.4,19.9,0,1); m.o(s('Replicator'),20,24.4 if 0 else 24.0,0,.8)
    for i in range(19):
        an=-50+i*15.5; q=math.radians(an)
        if i in (4,11,15): continue
        m.o(st,20+5.45*math.cos(q),21.5+5.45*math.sin(q),an+90+r.uniform(-15,15),1.15)
        if i%2: m.o(d('cup'),20+4.3*math.cos(q),21.5+4.3*math.sin(q),r.randrange(360),.75)
        elif i%4==0: m.o(d('bottle'),20+4.3*math.cos(q),21.5+4.3*math.sin(q),0,.55,'ff8a5a20')
    # window booths round the rim
    for n,an in enumerate((20,47,133,160,204,336)):
        q=math.radians(an); x,y=20+11.8*math.cos(q),20+11.8*math.sin(q); m.o(a('couch_2_1_4'),x,y,an+45,.95); m.o(a('table_19_1_2_1'),x,y,0,1.1); m.o(d('cup'),x+.2,y,r.randrange(360),.7); m.o(d('plate_01'),x-.15,y+.15,0,.8)
        m.l(x,y,3.6,['ff3f9a','40c8ff','ff7a30','c050ff'][n%4],1.0)
    for x,y in ((28.7,24.6),(11.3,24.6),(24.4,30.4),(15.6,30.4),(12.2,15.4),(27.8,15.4)):
        m.around(ch,x,y,4,.95,90,1.15,r.randrange(90)); m.o(a(r.choice(['table_16_1_2_1','table_19_1_2_1'])),x,y,r.randrange(90),1.35); m.o(d('cup'),x-.2,y+.1,30,.7); m.o(d('bottle'),x+.2,y-.1,0,.55,'ff8a5a20'); m.l(x,y,3,'ffb469',.75)
    for x,y in ((17.2,13.6),(24.6,13.6),(12.4,20.0) if 0 else (12.3,18.4),(27.7,18.4),(18.2,32.4),(21.8,32.4)): m.o(s('Barrel Container'),x,y,0,1.0)
    for x,y in ((12.3,18.4),(27.7,18.4)): m.o(a('table_19_1_2_1'),x,y,0,.9); m.o(d('cup'),x+.1,y,0,.7)
    m.os((s('Fence Overturned'),13.4,27.8 if 0 else 21.9,85,.9),(s('Fence Overturned'),24.1,28.2,20,.9),(s('SF Crate3'),7.0,16.6 if 0 else 22.6,0,.95),(s('SF Container5'),31.9,22.7 if 0 else 12.95 if 0 else 22.7,0,.0+.75) if 0 else (s('SF Crate4'),33.2,22.5,0,.95),(s('SF Barrel2'),33.3,17.4,0,1),(s('SF Barrel2'),6.7,17.4,0,1),(t(1863),14.9,12.6,0,1),(t(1646),29.6,12.6,0,.8),(s('SF Trash Bin1'),16.6,33.4,0,1),(s('SF Trash Bin2'),23.4,33.4,0,1),(s('SF Crate9'),12.9,28.9 if 0 else 33.0,20,1),(s('SF Barrel A1'),27.0,32.9,0,1),(s('SF Container2'),20.0,29.0,12,.85))
    for x,y,q in ((15.0,26.9,1.2),(25.6,26.0,1.0),(9.4,20.0,1.1),(30.4,20.6,.9),(20.6,33.6,1.1),(21.6,13.0,.9),(19.9,16.6 if 0 else 31.2,.9)): m.scorch(x,y,q)
    m.scorch(16.2,23.4,.55,False)
    for x,y in ((11.8,12.25),(27,12.25),(18.4,34.2),(6.2,16.6),(33.2,24.2)): m.holes(x,y,5,.3)
    for x,y in ((18.9,27.6),(26.2,23.1),(9.8,21.3)): m.glass(x,y,.8)
    for x,y in ((13.9,20.7),(22.6,30.2)): m.blood(x,y,.8,'80501810')
    m.o(s('Floor Panel'),8.6,18.7,4,1.1); m.o(s('Floor Panel'),31.2,19.0,90,1.0)
    # galley
    for i,(q,x,k) in enumerate(((d('stove_01'),15.6,1.1),(d('stove_01'),17.0,1.1),(d('oven_01'),18.7,1),(t(1596),21.0,1.5),(t(1737),22.7,1.3),(t(1737),23.6,1.3))): m.o(q,x,6.75,0,k)
    for x in (16.6,17.9,19.2,20.5): m.o(t(1612),x,9.4,0,1)
    m.os((d('pan'),15.6,6.75,30,.8),(d('cutting_boards'),16.4,9.4,90,1),(d('knife_02'),16.8,9.3,40,1),(d('food_meat_leg_03'),16.3,9.4,20,.7),(d('food_greens_04'),18.1,9.4,60,.7),(d('plate_01'),19.0,9.3,0,1),(d('plate_01'),19.5,9.5,0,1),(d('food_fish_01'),20.5,9.4,10,.9),(t(1840),23.7,9.5,0,.9),(t(1612),21.5,11.4,0,1),(d('plate'),21.2,11.4,0,.7),(d('plate'),21.8,11.4,0,.7),(s('SF Trash Bin2'),14.0,11.4,0,1),(d('grain-sack_02'),14.2,8.0,80,1))
    m.os((t(1578),25.45,8.9,0,.95),(d('food_meat_leg_03'),25.45,8.8,80,.8),(t(1501),27.0,11.4,0,1.2),(t(1499),26.2,11.45,0,1.2),(d('pig_roast'),27.2,8.6,90,1),(t(1578),28.65,10.0,0,1.05),(d('snow_10'),27.1,9.9,0,1.1),(d('snow_03'),26.3,10.6,0,.9))
    m.path(d('rope'),[(28.4,10.6),(27.9,10.5),(27.5,10.1),(27.4,9.5)],.05)
    m.os((t(1612),30.0,11.35,0,1.1),(s('SF Rifle1.1'),29.9,11.2,5,1.8),(s('SF Rifle2.1'),30.0,11.5,-4,1.8),(t(1420),31.6,11.3,0,.9),(s('SF Crate1'),30.7,9.6,20,.85),(t(121),29.6,8.9,90,.9),(s('SF Grenade1.1'),30.5,11.2,0,1.6),(s('SF Grenade1.2'),30.65,11.3,0,1.6),(s('SF Helmet1'),31.0,10.6,0,1.8))
    # office / store on the left wedge
    m.os((s('Command Desk'),10.6,9.4,-30,.9),(ch,10.2,8.6,-30,1.1),(s('SF Monitor'),10.4,9.4,-30,.8),(s('SF Crate5'),12.3,8.4,0,.85),(s('Yellow Barrel1'),12.5,11.4,0,1),(s('SF Barrel A1'),11.8,11.5,0,1))
    # docking arms
    for x,y,q in ((18.6,37,90),(21.4,37,-90)): m.o(t(1839),x,y,q,.9)
    m.o(a('signs_13_13'),20,37,0,1.7); m.path(a('signs_1_4_1_1'),[(18.3,39.4),(21.7,39.4)],.22,True); m.path(a('signs_1_4_1_1'),[(.6,18.3),(.6,21.7)],.22,True); m.path(a('signs_1_4_1_1'),[(39.4,18.3),(39.4,21.7)],.22,True)
    m.o(s('SF Crate4'),2.3,18.7,8,.9); m.o(s('SF Crate3'),37.4,21.2,0,.95); m.o(s('SF Blue Crate'),3.6,21.4,90,.9); m.o(s('SF Barrel2'),38.2,18.6,0,1)
    m.l(20,21.5,8,'50e8dc',1.0); 
    for an in (0,120,240): m.l(20+4.6*math.cos(math.radians(an)),21.5+4.6*math.sin(math.radians(an)),4.5,'ffb469',.7)
    m.l(19,9,6,'eaf2ff',.95); m.l(27,10,2.8,'8fd4ff',1); m.l(30.6,10.2,3,'ff5a40',1.1); m.l(11,9.6,3.2,'70ffc0',.7)
    for x,y in ((20,37.5),(2.5,20),(37.5,20)): m.l(x,y,3.4,'60c8ff',.9)
    return m
def scrap():
    m=B('1C Spaceport Bar - Scrapyard Cantina',42,32,floor=D('tileset_concrete_slab'),wall=a('wall_2_2'),bg=D('terrain_cracked_earth'),amb='9a8478',seed=21); r=m.r
    for q,f in ((Tun(9,(0,28),(14,25),(28,27),(42,24)),1.6),(Cham(8,6,6),2),(Cham(36,8,7),2)): m.add('terrain',asset=D('terrain_sandstone'),shape=q,falloff=f)
    m.add('terrain',asset=D('terrain_gravel'),shape=dict(type='rectangle',x=9.0,y=8.0,width=25.0,height=17.0) if 0 else Cham(21,16,11),falloff=2.0)
    ch=s('SF Chair1'); st=s('Orange Bar Chair1')
    # container rooms: galley, cold store + blind end = armory, office, toilet
    rust=a('floor_2_2_1_1')
    def cont(x,y,w,h,c,fc=None): m.rm(R(x,y,w,h),fc='4a4038'); m.pat(rust if h<w else a('metal-grid_2_1_1_1'),R(x,y,w,h),c)
    cont(13,3,12,4,'ffa88870'); cont(25,3,9,4,'ff8a9a9c'); cont(5,8,4,9,'ff7f9a86'); cont(34,12,4,9,'ffa07a5a')
    W0=m.wl((25,3),(25,7)); W1=m.wl((29,3),(29,7)); W2=m.wl((5,13),(9,13))
    # rooms at x13..34 share one outline
    m.door('R0',16,7,a('door_1_1_1_x1')); m.door('R0',19.5,7,a('window_1_1_x1')); m.door('R0',20.5,7,a('window_1_1_x1')); m.door('R0',21.5,7,a('window_1_1_x1')); m.door(W0,25,5.5,a('door_4_1_x1')); m.door(W1,29,4.5,a('door_1_1_1_x1')); m.door('R1',9,10.5,a('door_1_1_1_x1')); m.door('R1',9,15,a('door_1_1_1_x1')); m.door('R2',34,16.5,a('security-door_1_3_x2'))
    # yard fence of dead containers, with one gate
    C=[(t(57),3.2,20.9,0),(t(59),2.9,4.0,0),(t(1628),38.8,6.0,0),(t(20) if 0 else t(1634),39.9,25.0,12),(t(50),9.4,28.0,3),(t(53),29.8,28.2,-4),(t(48),34.9,27.6,80),(t(29) if 0 else t(26) if 0 else t(283),4.6,27.0,38),(t(405) if 0 else t(11),8.6,2.0,90),(t(1705),36.4,2.2,90)]
    for q in C: m.o(*q,1.0)
    m.path(D('paths/wooden_fence'),[(13.5,28.2),(17.2,28.4)],.35) ; m.path(D('paths/wooden_fence'),[(23.4,28.4),(27.6,28.3)],.35)
    m.path(d('chain'),[(17.2,28.4),(17.6,30.4)],.2)
    # decks: scaffold boards make the floor
    for x in (13.0,15.0,17.0,19.0,21.0,23.0,25.0,27.0): 
        for y in (8.2,10.1): m.o(t(1769),x+r.uniform(-.05,.05),y,0,1.0)
    for x,y,q in ((14.4,19.4,3),(16.4,19.5,2),(14.5,21.3,2),(16.5,21.4,3),(26.4,18.8,-4),(28.4,18.7,-3),(26.6,20.7,-4),(28.6,20.6,-2)): m.o(t(1769),x,y,q,1.0)
    # bar: a line of steel casing under the hatch
    base,cor=a('modular-control-pult_1_1_1_2__BASE_x1'),a('modular-control-pult_1_1_1_5__BASE_corner_1')
    for x in range(18,24): m.o(base,x+.5,9.4,180)
    m.o(cor,17.5,9.4,270); m.o(cor,24.5,9.4,180); m.o(base,24.5,8.4,90); m.o(base,17.5,8.4,270)
    for x in (18,19,20.1,21,22.9,23.8): m.o(st,x,10.45,180+r.uniform(-25,25),1.1)
    for x in (18.6,20.2,22.4): m.o(d('cup'),x,9.4,r.randrange(360),.75)
    for x in (19.2,21.4,23.3): m.o(d('bottle'),x,9.4,0,.55,r.choice(['ff8a5a20','ff2f6f8f','ff3f7f6a']))
    m.o(s('Yellow Barrel1'),18.0,7.6,0,1.1); m.o(s('Barrel'),24.3,7.6,0,1.1)
    # fire pit and seating
    m.o(d('campfire_07'),21,15.6,0,1.5)
    for i in range(11): q=i/11*6.283; m.o(d('boulder_%d'%r.randint(12,20)),21+1.15*math.cos(q),15.6+1.15*math.sin(q),r.randrange(360),1.1)
    for an in (20,75,140,200,265,320):
        q=math.radians(an); m.o(r.choice([t(112) if 0 else t(113),s('SF Crate9'),s('SF Bench')]),21+2.7*math.cos(q),15.6+2.7*math.sin(q),an+90,1.1)
    def table(x,y,n=4,big=False):
        m.around(ch,x,y,n,1.0,90,1.15,r.randrange(90)); m.o(r.choice([t(1612),s('Barrel Container Lid')]) if not big else t(1617),x,y,r.randrange(360),1.0); m.o(d('cup'),x-.2,y,20,.7); m.o(d('bottle'),x+.2,y+.1,0,.55,'ff8a5a20'); m.l(x,y,3,'ffa050',.75)
    table(15.4,20.4); table(27.4,19.8); table(13.4,14.3); table(29.0,14.0,3); table(20.8,21.8)
    # wreck in the yard doubles as cover
    m.o([k for k in A if '/28A ' in k and '0001-shadowed' in k][0],32.4,22.6 if 0 else 23.4,0,.9) if 0 else None
    m.o(t(369),11.3,18.0,90,1); m.o(s('SF Container2'),24.9,24.3,20,1); m.o(s('SF Container1'),12.2,24.4,-8,1); m.o(s('Jet Engine'),31.2,17.0 if 0 else 23.2,40,1.2); m.o(s('Fence Overturned'),17.8,17.6,60,.95); m.o(s('Fence Overturned'),24.6,18.2,-30,.95); m.o(s('Security Fence Overturned'),32.6,10.4,15,1)
    m.o(t(204),23.0,24.9,60,.8) if 0 else None
    for x,y,q in ((21.8,24.8,0),(18.6,25.2,0),(11.4,12.4,0),(31.0,11.6,0),(32.3,19.4,0),(10.6,21.2,0)): m.o(s(r.choice(['Cyberpunk Barrel1','Cyberpunk Barrel2','Yellow Barrel1','Cyberpunk Barrel3'])),x,y,0,1.1); m.o(s(r.choice(['Cyberpunk Barrel3','SF Barrel2'])),x+.55,y+.2,0,1.05)
    m.os((t(113),30.2,24.6,0,1.1),(t(113),30.7,25.0,0,1.1),(t(112),29.6,25.2,20,1),(s('SF Motor2'),19.6,30.2,80,1.1),(s('SF Motor'),21.4,30.3,95,1.1),(s('SF Moon Runner'),25.6,30.4,100,1.1),(t(1535),12.4,26.3,20,1),(t(1785),33.2,18.0,0,1),(t(66),31.5,8.8,0,1),(t(100),32.6,8.6,0,1),(s('SF Crate4'),10.4,8.9,10,1),(t(1791),10.8,6.4,0,1))
    m.o(s('Satellite Dish'),3.6,14.6,0,1.1); m.o(t(1529),11.4,4.2,0,1); m.path(a('cable_1_1_3'),[(11.6,4.8),(12.4,5.6),(12.9,5.2)],.09)
    # galley inside
    m.os((d('stove_01'),14.0,3.55,0,1.05),(d('oven_01'),16.0,3.65,0,.95),(t(1596),18.2,3.4,0,1.4),(t(1737),19.8,3.65,0,1.25),(t(1612),21.4,3.7,0,1),(t(1612),22.7,3.7,0,1),(d('cutting_boards'),21.2,3.7,90,1),(d('knife_02'),21.7,3.6,40,1),(d('food_meat_leg_03'),21.1,3.7,20,.7),(d('food_fish_01'),22.7,3.7,10,.9),(t(1612),20.5,6.45,0,1),(d('plate'),20.2,6.45,0,.7),(d('plate'),20.8,6.45,0,.7),(d('grain-sack_02'),13.6,6.3,80,1),(t(1840),23.9,6.1,0,.85))
    m.os((t(1578),25.45,4.0,0,.95),(d('pig_roast'),27.0,3.6,90,1),(t(1501),26.4,6.5,0,1.2),(t(1578),28.65,4.5,0,1),(d('snow_10'),27.2,5.2,0,1),(d('snow_03'),26.1,5.8,0,.9)); m.path(d('rope'),[(28.4,5.1),(27.9,5.0),(27.5,4.6),(27.4,4.1)],.05)
    m.os((t(1612),31.2,3.65,0,1.2),(s('SF Rifle1.1'),30.9,3.55,5,1.8),(s('SF Rifle2.1'),31.5,3.8,-4,1.8),(s('Sniper Rifle1.1'),31.2,3.4,0,1.8),(t(126),33.1,5.7,90,.8),(t(1420),30.0,6.4,90,.95),(t(119),31.5,6.3,0,.85),(s('SF Crate1'),33.2,3.8,0,.85),(s('SF Grenade1.1'),31.8,3.5,0,1.6),(s('Plasma Cannon 1.1'),31.0,5.0,8,.9))
    # office + bunk
    m.os((s('Command Desk3'),6.4,9.1,0,.85),(ch,6.5,9.9,180,1.1),(s('SF Monitor'),6.3,9.0,0,.8),(s('SF Crate5'),8.3,8.6,0,.8),(a('bed_1_1_2_1'),5.6,11.9,0,.95),(d('toilet_04'),5.5,14.0,-90,1),(d('toilet_04'),5.5,16.0,-90,1),(t(1596),7.6,16.6,0,1))
    m.os((s('SF Crate3'),37.2,12.8,0,1),(s('SF Crate4'),37.3,14.0,0,1),(t(1535),35.2,19.9,0,1),(s('Yellow Barrel3'),37.4,20.3,0,1),(s('Yellow Barrel1'),36.8,20.4,0,1),(s('SF Crate Orange'),35.0,13.0,0,1),(s('Container1'),37.3,16.6,0,.9))
    for x,y,q in ((16.8,13.0,1.2),(23.6,20.4,1.2),(26.4,12.6,1.0),(11.8,15.9,1.0),(19.4,26.4,1.3),(22.2,8.0 if 0 else 11.6,.8),(33.0,14.7,.9)): m.scorch(x,y,q)
    for x,y in ((14.6,7.25),(23.6,7.25),(9.25,12.6),(33.7,19.6)): m.holes(x,y,5,.3)
    for x,y in ((18.4,12.4),(25.4,22.2)): m.glass(x,y,.8)
    m.blood(24.8,14.8,.8,'90501810')
    for i in range(12): m.o(d('rubble_%02d'%r.choice((1,6,9,11))),r.choice([r.uniform(.8,4),r.uniform(36,41)]) if i%2 else r.uniform(4,38),r.uniform(29,31) if i%2==0 else r.uniform(9,30),r.randrange(360),.8)
    m.path(a('lightning-strip_6_1_2') if 0 else d('rope'),[(13,7.6),(17,12.0),(21,12.6),(25,12.0),(33.6,12.4)],.06); m.path(d('rope'),[(9.2,14),(13,16.8),(17,17.2)],.06)
    for x,y in ((15,9.8),(17,12.0),(21,12.6),(25,12.0),(29.3,12.2),(13,16.8)): m.o(a('lamp_1_3'),x,y,0,1); m.l(x,y,3.2,'ffc070',.55)
    m.l(21,15.6,5.5,'ff8a30',1.25); m.l(21,8.2,4,'ffb469',.8); m.l(19,5,5,'eaf2ff',.9); m.l(27,5,2.4,'8fd4ff',1.1); m.l(31.4,5,3.2,'ff5a40',1.1); m.l(7,10.4,2.8,'70ffc0',.7); m.l(7,15,2.6,'c8ffe0',.8); m.l(36,16.5,4.2,'ffd9a0',.8); m.l(20.4,29.6,4.5,'ff2f7a',1.1)
    return m
if __name__=='__main__':
    bar('1 Spaceport Bar').write(); m=bar('1A Spaceport Bar - Mid-Raid',True); m.write(); orbital().write(); scrap().write()
