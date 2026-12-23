from kit import *
def bar(name,raid=False,seed=3):
    m=B(name,37,30,floor=D('tileset_concrete_slab'),wall=a('wall_1_2'),door=a('door_1_1_3_x2'),bg=D('terrain_gravel'),amb='908a9c' if not raid else '65607a',seed=seed); r=m.r
    IN,DK=a('wall_1_1'),a('wall_1_2')
    # ground: port apron outside, then floors room by room
    m.pat(a('floor_3_1_1_1'),R(0,0,37,30),'ff5d5a58'); m.pat(a('metal-grid_2_1_1_1'),R(0,26,37,4),'ff6a6a70')
    P=Poly((3,3),(33,3),(33,23),(21,23),(21,26),(15,26),(15,23),(3,23)); m.rm(P,fc='4a4540')
    m.pat(a('floor_3_1_1_1'),Poly((3,10),(33,10),(33,23),(21,23),(21,26),(15,26),(15,23),(3,23)),'ff8a7564')
    m.pat(a('metal-grid_2_1_1_1'),R(13,10,12,4),'ff7d6a5c'); m.pat(a('hole-grid_2_1'),R(15,23,6,3),'ff8f8a86')
    m.pat(a('floor_3_1_2_1'),R(14,3,11,7),'ffa9a596'); m.pat(a('floor_3_1_1_1'),R(25,3,3,7),'ffa8c4d2'); m.pat(a('metal-grid_2_2_2_1'),R(28,3,5,7),'ff6b6f78')
    m.pat(a('floor_3_1_2_1'),R(3,3,6,7),'ff6a5a52'); m.pat(a('floor_3_1_1_1'),R(9,3,5,7),'ff7b766e'); m.pat(a('floor_2_2_1_1'),R(3,18,5,5),'ff9aa39c')
    m.pat(a('floor-grid_1_1_2_1'),R(27,14,5,5),'ffb08d72')
    W0=m.wl((3,10),(33,10),wall=IN); W1=m.wl((9,3),(9,10),wall=IN); W2=m.wl((14,3),(14,10),wall=IN); W3=m.wl((25,3),(25,10),wall=IN); W4=m.wl((28,3),(28,10),wall=IN)
    W5=m.wl((3,18),(8,18),(8,23),wall=IN); W6=m.wl((15,23),(21,23),wall=IN)
    m.door('R0',18,26,a('security-door_1_3_x2')); m.door(W6,18,23,a('door_3_6_x2'))
    m.door(W0,19.5,10,a('door_1_1_1_x1')); m.door(W0,22.5,10,a('window_1_1_x1')); m.door(W0,16.5,10,a('window_1_1_x1')); m.door(W0,6.5,10,a('security-door_1_1_x1')); m.door(W2,14,5.5,a('door_1_1_1_x1')); m.door(W1,9,7.5,a('door_1_1_1_x1'))
    m.door(W3,25,7.5,a('door_4_1_x1')); m.door(W4,28,4.5,a('door_1_1_1_x1')); m.door('R0',11.5,3,a('security-door_1_1_x1')); m.door('R0',33,8,a('security-door_1_1_x1')); m.door(W5,8,20.5,a('door_1_1_1_x1')); m.door('R0',33,21,a('security-door_1_1_x1'))
    for x in (5.5,10.5,25.5,29.5): m.door('R0',x,23,a('window_1_1_x1'))
    m.path(a('signs_1_4_1_2'),[(15.4,25.6),(20.6,25.6)],.2,True); m.path(a('signs_1_4_1_2'),[(9.5,2.6),(13.5,2.6)],.2,True)
    m.path(a('signs_1_4_1_1'),[(27,14),(32,14),(32,19),(27,19)],.24,True,True)
    # --- the bar counter: a U of welded ship console casing, rail to the customers
    base,cor,end=a('modular-control-pult_1_1_1_2__BASE_x1'),a('modular-control-pult_1_1_1_5__BASE_corner_1'),a('modular-control-pult_1_1_1_1_BASE_end')
    for x in range(15,23): m.o(base,x+.5,13.2,180)
    m.o(cor,14.5,13.2,270); m.o(cor,23.5,13.2,180); m.o(base,14.5,12.2,270); m.o(base,23.5,12.2,90); m.o(base,23.5,11.2,90); m.o(base,23.5,10.55,90)
    for i,x in enumerate((15.5,16.5,17.5,18.5,19.5,20.5,21.5,22.5)):
        if raid and i in (2,5): m.o(s('Orange Bar Chair2'),x+.3,15.1,r.randrange(360),1.15)
        elif i!=3: m.o(s('Orange Bar Chair1'),x,14.15+r.uniform(-.05,.1),180+r.uniform(-25,25),1.1)
    for y in (11.3,12.4): m.o(s('Orange Bar Chair1'),24.6,y,90+r.uniform(-15,15),1.1)
    # back bar: shelving, bottles, glasses, till
    for x in (15.2,17.6,21.1): m.o(t(1574 if 0 else 1578),x,10.32,90,1)
    for x,c in ((14.8,'b03a8060'),(15.3,0),(15.7,'c04040a0'),(17.2,0),(17.6,'b0a04040'),(18.0,0),(20.7,'b0308080'),(21.1,0),(21.6,'c0a06020')): m.o(d('bottle'),x,10.32,0,.5,c or 'ff3f7f6a')
    for x,y in ((16.2,13.2),(19.3,13.15),(22.1,13.2)): m.o(d('cup'),x,y,r.randrange(360),.8)
    m.o(s('SF Tablet'),18.1,13.25,185,1.6); m.o(d('bottle'),17.1,13.2,0,.55,'ff8a5a20'); m.o(d('bottle'),20.6,13.3,0,.55,'ff2f6f8f'); m.o(s('Replicator'),22.6,10.5,0,.8)
    m.o(s('Barrel'),14.55,10.55,0,1.1); m.o(s('SF Fuel PumpH'),24.4,10.5,0,.8)
    # --- booths on the left, each a curved couch round its own table
    def booth(x,y,rot):
        m.o(a('couch_2_1_4'),x,y,rot); m.o(a('table_19_1_2_1'),x+.05,y+.05,0,1.15)
        for i in range(3): m.o(d(r.choice(['cup','plate_01','bottle'])),x+r.uniform(-.28,.28),y+r.uniform(-.28,.28),r.randrange(360),.55,None if i else None)
    booth(4.8,12.1,-45); booth(4.8,15.6,-45); booth(8.6,12.1,-45)
    # --- card table, cards mid-hand
    rt=t(1599); 
    def table(x,y,kind,n,seat,rad=.95,k=1.2,skip=(),st=0):
        m.around(seat,x,y,n,rad,90,1.15,st,skip); m.o(kind,x,y,r.randrange(0,90),k)
    ch=s('SF Chair1')
    if not raid:
        table(11.8,17.2,a('table_16_1_2_1'),4,ch,.95,1.35); m.o(d('cards_08'),11.6,17.0,20,.8); m.o(d('cards_04'),12.0,17.4,190,.6); m.o(d('cup'),12.1,16.95,0,.6)
        table(11.0,21.0,a('table_19_1_2_1'),4,ch,.95,1.35,(2,),45); m.o(d('plate_01'),11,20.8,0,.9); m.o(d('cup'),11.2,21.2,0,.7)
        table(15.8,18.2,a('table_19_1_2_1'),3,ch,.95,1.35,(),20); m.o(d('bottle'),15.7,18.1,0,.6,'ff8a5a20'); m.o(d('cup'),16,18.35,0,.6)
        table(21.6,17.4,a('table_16_1_2_1'),4,ch,.95,1.35,(1,)); m.o(d('plate_01'),21.5,17.5,0,.9); m.o(d('bottle'),21.8,17.2,0,.6,'ff2f6f8f')
        table(24.3,20.8,a('table_19_1_2_1'),4,ch,.95,1.35,(),30); m.o(d('cup'),24.4,20.6,0,.7); m.o(d('cup'),24.1,21,90,.7)
    else:
        for x,y,q in ((12.4,17.4,70),(16.3,19.3,15),(21.2,18.6,-35),(24.6,20.2,95),(10.6,20.8,-10)):
            m.o(a('table_2_1_2_1'),x,y,q,1.05)
        for x,y in ((11.2,16.4),(13.3,18.8),(17.4,17.4),(19.6,20.2),(22.6,17.2),(25.7,21.6),(9.6,19.4),(20.3,16.4),(15.0,20.9)): m.o(ch,x,y,r.randrange(360),1.15)
    # --- things regulars hide behind, and more seats
    if not raid:
        table(13.7,21.4,a('table_16_1_2_1'),3,ch,.95,1.35,(),60); m.o(d('cards_10'),13.7,21.4,30,.55)
        table(24.9,17.7,a('table_19_1_2_1'),2,ch,.9,1.2,(),110) if 0 else None
        table(18.6,17.9 if 0 else 21.0,a('table_16_1_2_1'),0,ch); m.o(d('cup'),18.4,20.9,0,.7); m.o(d('bottle'),18.8,21.1,0,.6,'ff8a5a20')
        table(29.4,21.6,a('table_19_1_2_1'),3,ch,.95,1.3,(),10); m.o(d('plate_01'),29.4,21.6,0,.9)
        for x,y in ((9.5,15.2),(24.6,15.9)): m.o(a('table_19_1_2_1'),x,y+.0,0,1.0); m.o(d('cup'),x+.1,y,40,.7)
    m.o(a('crate_5_1_2_5') if 0 else s('Fence Overturned'),19.5,16.4,82,.9) if raid else None
    m.o(a('table_2_1_2_1'),12.9,15.0,8,1.15); m.o(s('Fence Overturned'),21.0,19.6,-12,.85)      # tables welded on edge after the last fight
    m.o(s('SF Crate9'),12.0,14.95,90,.9); m.o(s('SF Container5'),9.3,19.2,0,.75); m.o(s('SF Crate3'),25.6,18.9,0,.95); m.o(s('SF Barrel A1'),26.2,19.6 if 0 else 18.3,0,1); m.o(s('Barrel Container Lid') if 0 else s('SF Tri Stand'),30.6,12.6,20,1.1)
    m.o(d('carpet_02'),18,16.2,90 if 0 else 0,1.0,'5a3a1c20') if 0 else None
    # weapons check in the entry
    m.o(s('Command Desk2'),15.95,24.2,90,.95); m.o(s('SF Monitor'),15.8,23.7,90,.7); m.o(t(1839),20.5,23.6,0,.95); m.o(t(1839),20.5,24.35,0,.95); m.o(t(1839),20.5,25.1,0,.95); m.o(s('SF Rifle2.1'),15.95,24.7,80,1.5); m.o(a('signs_13_13'),18,24.4,0,1.6)
    m.path(a('signs_1_5_1_2'),[(18,22.6),(18,17.6)],.35)
    # --- fight pit
    for x,y in ((27,14),(32,14),(27,19),(32,19)): m.o(a('wall_end_1_3'),x,y,0,2)
    m.blood(29.1,16.2,1.1); m.blood(30.4,17.6,.7); m.blood(28.2,17.4,.6); m.o(d('blood_water_stain_08'),30.8,15.2,40,1.2,'b04a1410')
    m.o(s('SF Trash Bin1'),31.4,18.4,0,1); m.o(d('floor_cloth_05'),27.6,14.6,20,1)
    for x in (27.3,28.6,29.9,31.2):
        m.o(s('SF Bench'),x,20.1,180,.95) if not raid else m.o(s('SF Bench'),x+r.uniform(-.2,.2),20.1+r.uniform(-.3,.4),180+r.uniform(-60,60),.95)
    for y in (15,17.6): m.o(s('SF Bench'),25.9,y,-90,.95)
    m.o(s('SF Monitor'),29.5,10.5,0,1.3); m.o(s('SF table'),27.9,11.3,0,1.1); m.o(ch,27.9,12.3,180,1.1); m.o(ch,26.8,11.4,-90,1.1); m.o(t(1863),32.3,11,0,1); m.o(t(1646),32.35,12.3,90,.8)
    # --- pillars and rough cover: bolted plate, a scarred column, crates
    m.o(s('SF Container1'),13.2,15.3 if 0 else 20.6,0,.0001) if 0 else None
    for x,y in ((9.5,15.6),(18.7,20.9),(24.9,16.0)):
        m.o(s('Barrel Container'),x,y,0,1.0)
    m.o(s('SF Crate6'),9.2,22.2,0,1); m.o(s('SF Crate3'),32.2,22.2,0,1); m.o(s('SF Barrel A1'),31.3,22.4,0,1)
    m.o(s('SF Trash Bin2'),12.2,22.5,0,1); m.o(s('SF Trash Bin1'),21.7,22.4,0,1); m.o(s('Lab Object8') if 0 else s('SF Lamp1'),8.6,17.3,0,1)
    # scars of earlier firefights
    for x,y,q in ((17.6,16.6,1.25),(13.6,19.6,.95),(23.1,19.1,1.1),(9.9,10.9,1.0),(20.2,22.3,1.0),(25.6,13.6,.9),(26.4,22.2,.8)): m.scorch(x,y,q)
    m.scorch(21.6,12.95,.6,False); m.o(a('panel_overlay_1_6_1'),14.8,16.9,4,.95) if 0 else None
    m.o(s('Floor Panel'),14.5,16.2,3,1.15); m.o(s('Floor Panel'),20.0,19.0,92,1.0)
    for x,y in ((12.2,10.25),(26.4,10.25),(8.2,21.8),(3.3,16.9),(19.6,22.75),(24.2,22.75),(32.7,16.2)): m.holes(x,y,5,.35)
    m.glass(18.9,15.2,.7); m.glass(12.7,21.9,.7)
    for x,y in ((6.7,16.9),(22.9,15.4),(16.9,21.6)): m.o(d('blood_water_stain_07'),x,y,r.randrange(360),.9,'70503a18')
    # restroom
    for y in (19.0,20.3,21.6): m.o(s('Embryo Chamber2') if 0 else d('toilet_04'),3.55,y,-90,1)
    m.wl((3,20),(5,20),wall=IN) ; m.wl((3,21),(5,21),wall=IN) if 0 else None
    m.o(t(1596),6.2,18.4,180,1.3); m.o(a('water-bubble_1_1_1'),5.6,20.6,30,1.8); m.o(d('smoke_06'),5.9,21.4,0,.8)
    # --- kitchen
    m.o(d('stove_01'),16.0,3.6,0,1.1); m.o(d('stove_01'),17.4,3.6,0,1.1); m.o(d('oven_01'),19.0,3.75,0,1); m.o(t(1596),21.3,3.45,0,1.55); m.o(t(1737),22.9,3.7,0,1.35); m.o(t(1737),23.8,3.7,0,1.35)
    m.o(d('pan'),16.0,3.6,30,.8); m.o(d('big_bowl_04'),17.3,3.6,0,.7); m.o(d('big_bowl_05'),21.6,3.4,0,.5)
    for x in (17.0,18.3,19.6,20.9): m.o(t(1612),x,6.6,0,1.0)
    m.os((d('cutting_boards'),16.8,6.6,90,1),(d('knife_02'),17.2,6.5,40,1),(d('food_meat_leg_03'),16.7,6.6,20,.7),(d('food_onion_07'),18.1,6.5,0,.8),(d('food_greens_04'),18.5,6.7,60,.7),(d('plate_01'),19.4,6.5,0,1),(d('plate_01'),19.8,6.7,0,1),(d('food_fish_01'),20.9,6.6,10,.9),(d('knife_01'),21.3,6.6,100,.5))
    m.o(t(1840),23.7,6.2,0,.9); m.o(t(1842),23.7,8.8,90,.9); m.o(t(1612),16.5,9.45,0,.9); m.o(t(1612),22.4,9.45,0,.9); m.os((d('plate'),16.3,9.45,0,.7),(d('plate'),16.8,9.45,0,.7),(d('plate'),22.3,9.45,0,.7))
    m.o(t(1739) if 0 else s('SF Trash Bin2'),14.6,9.4,0,1); m.o(d('grain-sack_02'),14.6,4.0,80,1); m.o(d('grain-sack_02'),14.65,3.6,95,1); m.o(d('blood_water_stain_12'),18.6,5.2,0,1.2,'80503a18')
    # walk-in freezer: hanging the only way through to the armory
    for y in (3.7,5.9,8.9): m.o(t(1578),25.4,y,0,1.0)
    m.os((d('pig_roast'),26.3,3.5,90,1),(d('food_meat_leg_03'),25.4,3.6,80,.8),(d('food_fish_01'),25.4,6,90,.8),(d('food_fish_01'),25.4,5.7,80,.8),(t(1501),27.3,8.9,0,1.2),(t(1499),26.4,9.3,0,1.2),(s('SF Blue Crate'),27.5,6.6,0,.9),(d('snow_10'),26.5,6.4,0,1.2),(d('snow_13'),27.2,5.6,40,1),(d('snow_03'),25.9,9.0,0,1))
    m.o(t(1578),27.65,4.5,0,1.05); m.path(d('rope'),[(27.45,5.1),(27.0,5.0),(26.6,4.6),(26.45,4.0)],.05); m.path(d('rope'),[(27.3,3.95),(26.9,3.9),(26.7,3.75)],.05)   # shelf swung aside, drag marks
    # --- the hidden armory
    m.os((t(1412),32.4,3.7,90,1),(s('SF Crate1'),32.3,5.2,0,.9),(t(126),29.2,9.0,0,.75),(t(1420),31.0,9.4,90,1),(t(1420),32.5,9.35,0,.9),(t(1454 if 0 else 119),30.4,9.3,0,.9),(t(121),32.4,6.5,90,1),(t(493),29.1,7.3,0,.8))
    m.o(t(1612),30.6,3.55,0,1.25); m.o(t(1612),30.6,6.2,90,1.35)
    for i,g in enumerate(('SF Rifle1.1','SF Rifle2.1','Sniper Rifle1.1','SF Gun2.1')): m.o(s(g),30.6,5.5+i*.42,r.uniform(-6,6),1.9)
    for i,g in enumerate(('SF Pistol 1','SF Pistol3.1','SF Pistol 1','SF Grenade1.1','SF Grenade1.2','SF Grenade1.1')): m.o(s(g),30.0+i*.24,3.55,90 if i<3 else 0,1.7)
    m.o(s('Plasma Cannon 1.1'),31.75,7.6,90,.95); m.o(s('SF Helmet1'),29.0,3.5,0,1.9); m.o(s('SF Helmet'),29.45,3.5,0,1.9); m.o(s('Machinegun1'),28.6,8.2,80,1.7)
    # back office
    m.os((s('Command Desk'),5.8,5.4,0,1),(ch,5.8,4.5,0,1.2),(ch,5.2,6.5,180,1.1),(ch,6.5,6.5,170,1.1),(s('SF Monitor'),5.2,5.3,0,.9),(s('Computer'),6.4,5.35,0,.75),(s('SF Crate5'),3.7,3.7,0,.95),(s('SF Container1'),8.2,3.9,0,.8),(a('couch_1_1_3_1'),3.55,8.2,-90,1),(a('couch_1_1_3_1'),3.55,9.2,-90,1),(d('carpet_02'),5.8,7.6,90,1,'ff5a2a2e'),(s('SF MedKit-Red1'),4.4,3.5,0,1.5),(d('small_chest_01'),7.2,3.5,0,1))
    # storeroom
    m.os((s('Yellow Barrel1'),9.6,3.6,0,1),(s('Yellow Barrel3'),10.2,3.55,0,1),(s('Cyberpunk Barrel2'),13.4,3.7,0,1.1),(s('Cyberpunk Barrel3'),13.4,4.4,0,1.1),(t(66),10.0,9.1,0,1),(t(100),11.4,9.1,0,1),(s('SF Crate Orange'),13.2,8.9,0,1),(s('SF Crate8'),9.6,5.6,0,1),(t(1535),12.0,6.9,20,1.1),(s('SF Crate'),12.0,6.8,20,1.0),(s('SF Barrel2'),13.4,7.6,0,1))
    # outside: bikes, trash, sign light, landing marks
    m.os((s('SF Motor'),23.2,24.8,70,1.1),(s('SF Motor2'),24.3,24.8,75,1.1),(s('SF Motor'),25.5,24.9,64,1.1),(s('Cyberpunk SUV'),30.4,26.6,95,1.5),(t(369),6.0,1.5,0,1.2),(t(491),7.1,1.9,0,1),(t(1791),4.4,1.8,0,1.1),(t(66),13.9,1.6,10,1),(t(365),24.0,1.4,0,.9),(s('SF Container2'),10.0,25.2,0,1),(s('SF Crate4'),11.7,25.4,12,1),(t(1785),13.4,24.2,0,1),(t(1793),22.0,24.2,0,1),(s('Industrial Battery2'),34.0,5.0,90,1),(s('L Pipe2'),34.4,12.0,0,.8),(s('Fuel') if 0 else s('SF Fuel Pump'),34.3,15.0,0,1),(a('signs_15_10'),18,27.6,180,2))
    m.path(a('stripes_1_2') if 0 else a('signs_1_4_1_1'),[(1,28.6),(36,28.6)],.3,True); m.path(a('cable_1_1_3'),[(34,5.6),(33.6,7.2),(34.2,9.5),(34.2,11.2)],.1)
    m.scorch(16.2,27.2,1.1); m.scorch(26.9,25.6,.8)
    # light
    al='ff3020'
    if not raid:
        for x in (16,19.5,22.5): m.l(x,11.6,4.2,'ffb469',.9)
        m.l(4.8,12.2,3.6,'ff3f9a',1.0); m.l(4.8,15.7,3.6,'ff3f9a',.9); m.l(8.6,12.2,3.4,'c050ff',.9); m.l(29.5,16.5,4.6,'fff0d8',1.05); m.l(11.8,17.2,3.2,'ffa050',.75); m.l(11,21,3,'ffa050',.7); m.l(15.8,18.2,3.2,'ffa050',.75); m.l(21.6,17.4,3.2,'ffa050',.75); m.l(24.3,20.8,3.2,'ffa050',.75)
        m.l(29.2,11.2,3,'40d8ff',1); m.l(18,24.5,3,'60c8ff',.9)
    else:
        for x,y,q in ((8.5,14,5),(18,17.5,6),(27,21,5),(18,11.5,4.5)): m.l(x,y,q,al,1.0)
        m.l(29.5,16.5,4,'fff0d8',.7); m.l(13.2,19.9,2.6,'ff9030',1.3); m.l(23,18.9,2.4,'ff9030',1.2)
    m.l(18.5,6.0,5,'eaf2ff',.95); m.l(22.6,5.6,4,'eaf2ff',.6); m.l(26.5,6.4,3.2,'8fd4ff',1.0); m.l(30.6,6.2,4.2,'ff5a40',1.05); m.l(5.8,5.6,4,'70ffc0',.6); m.l(11.5,6.4,3.5,'ffd9a0',.7); m.l(5.8,20.4,3,'c8ffe0',.75)
    m.l(18,27.6,5.5,'ff2f7a',1.15); m.l(12.8,27.2,4,'ff2f7a',.6); m.l(24.4,25.2,4,'50b8ff',.8); m.l(11.5,1.5,3.6,'ffb060',.8); m.l(34.6,7.8,3,'ffb060',.7); m.l(34.4,15,2.6,'ff5030',.8)
    if raid:
        for x,y,q in ((13.2,19.9,1),(23.2,18.8,.9)): m.o(d('fire_02'),x,y,r.randrange(360),q); m.o(d('fire_06'),x+.2,y+.1,r.randrange(360),q*.8)
        for x,y,q in ((16.4,16.0,1.1),(19.3,18.2,1.3),(11.3,18.7,1),(26.2,20.7,1),(17.9,22.0,1.2),(21.9,15.4,.8),(9.2,13.9,.9)): m.scorch(x,y,q)
        for x,y in ((14.9,18.3),(20.7,20.8),(9.1,16.7),(17.6,24.6)): m.blood(x,y,1)
        for x,y in ((18.6,13.9),(15.8,14.6),(22.7,14.9),(10.4,22.4),(25.4,22.6),(29.6,22.6),(12.5,16.0)): m.glass(x,y,1)
        for x,y in ((17.9,15.6),(22.1,20.6),(24.2,15.0)): m.o(d('broken_pottery_08') if 0 else d('chair_broken_02') if 0 else s('SF Rifle1.1'),x,y,r.randrange(360),1.8)
        m.os((s('Battle Droid'),19.9,17.3,150,1.1),(s('Battle Droid'),16.9,24.4,20,1.1),(d('corpse_01') if 0 else a('space-suit_2_1_2_1'),14.2,17.7,70,1.2),(s('SF Drone1'),20.8,16.0,30,1.3),(s('Security Fence Overturned'),18.2,24.2,12,.9))
    return m
if __name__=='__main__':
    bar('1 Spaceport Bar').write()
