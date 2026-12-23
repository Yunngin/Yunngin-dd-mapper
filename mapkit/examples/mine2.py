from kit import *; from mine1 import *
def drowned():
    m=Mi('4A Smugglers Mine - Drowned Level',46,36,floor=D('tileset_wood_damaged'),wall=W,bg=D('terrain_rocky'),amb='7f8ea2',seed=16); r=m.r; w=a('floor_1_1_1_1')
    # a lake where the lower stope was, with dry galleries round it
    m.cave(Cham(23,18,9.2),.7,1); m.cave(Cham(16.5,21.5,5.4),.6,2); m.cave(Cham(30,14.5,5.2),.6,3)
    m.cave(Tun(3.6,(0,8.6),(7,8.2),(13.6,11.0)),.4,4); m.cave(Tun(3.4,(30,10.6),(33.6,6.4),(40,5.4)),.4,5); m.cave(Cham(40.6,5.8,2.9),.5,6)
    m.cave(Tun(3.2,(12,24),(7.6,28.4),(8,31.6)),.4,7); m.cave(Cham(8.2,31.4,2.7),.5,8); m.cave(Tun(3.4,(33.6,17.6),(38.6,21.6),(38.0,27.4)),.4,9); m.cave(Cham(37.4,29.2,4.4),.6,10)
    m.cave(Tun(1.5,(4,9.6),(3.6,14.6),(5.6,19.6),(10.4,21.6)),.35,11); m.cave(Cham(4.4,16.2,2.0),.4,12)
    m.cave(Tun(1.5,(20.2,12.2),(19.4,5.0),(23.6,3.0),(29.6,4.0)),.35,13); m.cave(Cham(23.4,3.8,2.2),.45,14)
    m.cave(Tun(1.5,(10.4,32.4),(17,33.2),(25,32.0),(33.4,30.6)),.35,15); m.cave(Tun(3.0,(23.6,26.6),(23.2,30.0),(21.4,32.6)),.3,16)
    # water in steps from the shallows to the black middle
    def lake(R_,c,dx=0): 
        P=[(23+dx,18.4,8.0),(17.0,21.6,4.8),(29.6,15.4,4.4)]
        for x,y,q in P: m.pat(w,Circ(x,y,max(.6,q-R_)),c)
    lake(0,'ff3c6a6c'); lake(1.3,'ff2f5a62'); lake(2.8,'ff234a56'); lake(4.2,'ff183844')
    m.pat(w,Circ(23.4,26.0,1.5),'ff3c6a6c'); m.pat(w,Circ(23.2,28.0,1.3),'ff3c6a6c')
    # islands and the old rails running under the surface
    m.rail((0,8.6),(6,8.3),(12.4,10.6),(16,14.0),(20,17.6),(26,18.4),(31.6,18.0),(37.4,21.0),(38.2,26))
    for x,y,n,sp in ((21.4,20.8,9,1.0),(26.6,14.0,7,.8),(15.0,19.6,5,.6)): m.o(d('rubble_08'),x,y,0,1.7); m.fallen(x,y,n,sp)
    # smugglers' quay, plank walk and boats
    for x in range(14,20): m.o(d('bridge07_middle'),x*1.0+.5,24.6,90,.5) if 0 else None
    m.path(d('wooden_bridge'),[(12.4,23.6),(16.4,24.2),(20.6,24.6)],1.5,True); m.path(d('wooden_bridge'),[(20.6,24.6),(24.4,22.6),(27.0,19.0),(29.4,17.6),(33.4,17.4)],1.2); m.path(d('wooden_bridge'),[(18.0,24.4),(18.0,21.4)],1.1,True)
    for x,y in ((13.4,23.1),(16.4,23.5),(18.7,21.4),(17.3,21.4),(20.4,24.0),(24.0,22.1),(26.6,18.8),(33.0,16.8)): m.o(d('pillar_wood_09'),x,y,0,1.6)
    m.o(d('rowboat_01'),19.9,22.4,5,1.3); m.o(d('rowboat_01'),16.2,22.2,-8,1.3); m.o(d('rowboat_02'),29.2,12.4,70,1.1); m.path(d('rope'),[(18.7,21.8),(19.6,21.6)],.07); m.path(d('rope'),[(17.3,21.8),(16.4,21.4)],.07); m.o(d('paddle'),20.4,23.6,60,1.2)
    m.os((d('crate_01'),14.2,24.4,5,1.0),(d('barrel_05'),15.2,24.6,0,1.2),(d('crate_03'),16.6,24.6,20,1.2),(d('sack_12'),14.9,23.7,0,1),(d('rope_01'),19.4,24.7,0,1.1),(d('barrel_04'),19.0,24.1,0,1.2))
    # drowned headgear
    m.o(d('mine_cart'),17.4,15.2,40,1.0); m.o(d('mine_cart_02'),4.4,8.4,86,1.0,'ff7a6a58'); m.o(d('mine_cart'),38.0,23.2,-8,1.0); m.o(d('gears_4'),30.4,10.9,0,1.3); m.path(d('chain'),[(30.4,11.0),(28.6,13.0),(27.0,14.0)],.22)
    m.prop_beams([(3.0,8.5,90,3.3),(7.4,8.4,95,3.3),(11.2,9.9,112,3.4),(34.6,6.4,60,3.2),(37.2,5.7,85,3.2),(38.6,22.0,0,3.2),(38.2,25.6,0,3.2),(9.6,26.2,45,3.0),(7.7,29.2,0,3.0)])
    for x,y in ((21.6,15.0),(25.6,16.2),(20.4,18.6),(28.4,16.6)): m.o(d('plank_02'),x,y,r.randrange(360),1.5)
    # honest store, pump room, and the contraband hall
    m.stash(39.2,4.6); m.os((d('barrel_02'),38.9,7.4,0,1.05),(d('bucket'),42.4,7.6,0,1.1),(d('gears_2'),41.6,7.4,0,.8),(d('pipe_08'),35.4,4.9,60,1),(d('blacksmith_tool_01'),40.4,7.8,30,1.2))
    m.stash(34.8,27.6); m.stash(38.6,30.2); m.os((d('small_table_08'),37.0,30.0,90,1.0),(d('chair_03'),36.4,28.9,0,1),(d('chair_03'),37.7,31.2,180,1),(d('weapon_shelf_01'),40.9,28.4,90,1),(d('chest_open_02'),36.0,32.2,170,1,'ffe0b040'),(d('chest_01'),34.7,30.6,-80,1),(d('lantern_02'),37.3,30.0,0,1),(d('small_chest_03'),36.6,30.1,0,1,'ff8a5a2a'),(d('hammock_01'),40.6,31.6 if 0 else 26.6,30,.95,'ff6a7a5a'))
    m.os((d('camp_bed_01'),7.2,31.4,0,1,'ff5d6a4a'),(d('camp_bed_02'),8.4,31.6,4,1,'ff6a4a3a'),(d('bucket'),9.6,30.4,0,1),(d('crate_03'),7.6,29.5,0,1.2))
    # SECRETS: lookout cell off the adit, a shelf above the lake, the drain crawl
    m.fallen(4.0,10.6,5,.4,.85); m.os((d('camp_mat_01'),4.6,16.6,0,1.4,'ff5d6a4a'),(d('crossbow'),3.4,15.6,40,1),(d('lantern_02'),5.3,15.4,0,.9),(d('sack_02'),3.6,17.4,0,1)); m.fallen(10.0,21.6,4,.35,.8)
    m.fallen(20.0,9.4,6,.45,.9); m.stash(22.4,3.2,'x'); m.o(d('weapon_shelf_02'),24.9,5.2,170,.9); m.fallen(30.3,4.2 if 0 else 4.4,5,.4,.8); m.lamp(24.7,2.5,3.2,.85,'ff9048')
    m.fallen(10.9,32.3,5,.4,.85); m.fallen(33.0,30.8,5,.35,.8); m.o(d('grate_08'),23.2,31.0 if 0 else 30.3,0,2.4); m.os((d('sack_11'),18.4,33.2,0,1),(d('crate_03'),26.8,31.6,10,1.2),(d('rope_02'),15.0,33.0,0,1))
    m.o(d('corpse_08'),24.9,20.0,130,1); m.o(d('corpse_03'),15.4,17.6,20,1)
    for i in range(30):
        q=r.uniform(0,6.28); m.o(d(r.choice(['stalagmites_01','stalagmites_03','stalagmites_04','boulder_17','boulder_18','rubble_09','rubble_11'])),23+8.9*math.cos(q),18+8.9*math.sin(q),r.randrange(360),r.uniform(.8,1.1)) if not(100<math.degrees(q)<150) else None
    for x,y in ((14.0,17.4),(28.0,9.9),(34.0,12.6),(12.4,19.4),(31.2,19.2)): m.o(d('magic_mushrooms_0%d'%r.choice((3,4,5))),x,y,r.randrange(360),1.0,'ff4fc0b0'); m.l(x,y,2.8,'50e8d0',.8)
    for x,y in ((5.6,7.2),(11.6,8.6),(33.0,8.4),(37.6,4.2),(39.4,23.4),(10.6,25.3)): m.lamp(x,y,3.9,.95)
    m.lamp(16.4,24.9,4.4,1.0); m.lamp(24.0,22.8,3.6,.9); m.lamp(33.0,18.1,3.4,.85); m.l(37.3,30,5,'ffb45a',.95); m.l(41,5.8,3.4,'ffb45a',.9); m.lamp(9.4,32.4,3.0,.8); m.l(.4,8.6,4.6,'cfe4ff',.9); m.l(23,18,9,'3a78a0',.45); m.l(18.6,33.2,2.4,'ffb45a',.5); m.l(5.2,15.6,2.4,'ffb45a',.7)
    return m
def broodvein():
    m=Mi('4B Smugglers Mine - Crystal Brood',44,36,floor=D('tileset_wood_damaged'),wall=W,bg=D('terrain_rocky'),amb='82789c',seed=26); r=m.r
    V='ff9a5fe0'; T_='ff48c8d8'
    m.cave(Tun(3.6,(22,36),(21.6,30),(23.4,25.4)),.4,1); m.cave(Cham(23,21.6,5.2),.65,2)
    m.cave(Tun(3.0,(18.6,20.6),(13.6,18.6),(9.6,13.6)),.45,3); m.cave(Cham(8.4,10.4,4.2),.65,4); m.cave(Tun(3.0,(27.4,20.6),(32.4,19.4),(35.4,14.6)),.45,5); m.cave(Cham(36.0,11.4,4.0),.65,6)
    m.cave(Tun(2.8,(23,17),(22.6,12.6),(23.0,8.6)),.45,7); m.cave(Cham(22.8,6.6,4.0),.6,8); m.cave(Cham(9.0,28.0,3.4),.55,9); m.cave(Tun(2.6,(19.0,24.4),(14.4,26.8),(11.4,27.6)),.4,10); m.cave(Cham(36.4,27.6,3.8),.55,11); m.cave(Tun(2.6,(27.0,24.0),(31.6,26.6),(33.6,27.2)),.4,12)
    # smuggler crawls link every chamber behind the walls
    m.cave(Tun(1.5,(11.8,8.6),(15.4,5.4),(19.4,5.6)),.35,13); m.cave(Tun(1.5,(26.4,5.4),(30.4,5.6),(33.4,8.6)),.35,14); m.cave(Tun(1.5,(6.0,13.6),(3.4,19.0),(6.6,25.6)),.35,15); m.cave(Cham(3.8,18.8,1.8),.4,16); m.cave(Tun(1.5,(38.6,14.6),(41.0,20.0),(38.4,24.4)),.35,17); m.cave(Cham(40.6,19.4,1.9),.4,18); m.cave(Tun(1.5,(11.6,30.4),(16.6,32.8),(20.2,31.4)),.35,19)
    m.rail((21.8,36),(21.4,30),(23.2,25),(23.0,21.0)); m.rail((22.0,20.4),(16.4,19.8),(12.0,16.8),(9.4,12.4)); m.rail((24.4,20.6),(31.6,19.8),(35,15.0),(35.6,12))
    m.prop_beams([(21.7,33.6,0,3.4),(21.7,30.4,0,3.4),(22.8,26.8,-15,3.4),(15.6,19.6,65,2.9),(11.6,16.4,-38,2.9),(29.8,20.3,-80,2.9),(33.8,17.2,33,2.9),(22.7,14.4,0,2.7),(22.8,11.2,0,2.7),(15.2,26.5,62,2.5),(30.4,26.0,-60,2.5)])
    # crystals: the seam runs violet west, blue east, and lights the place
    def seam(x,y,c,n,sp,lc,R_=4.2,k=1.3):
        for i in range(n): 
            q=r.uniform(0,6.28); z=sp*r.uniform(.75,1.05); m.o(d('cave_crystals_%02d'%r.choice((1,2,3,4,5,6,7))),x+z*math.cos(q),y+z*math.sin(q),r.randrange(360),k*r.uniform(.6,1.15),c)
        m.l(x,y,R_,lc,1.05)
    seam(8.4,10.4,V,15,3.7,'a060ff',5.6); seam(36,11.4,T_,14,3.5,'48d0f0',5.4); seam(22.8,6.6,V,8,3.5,'a060ff',5); seam(24.6,5.4,T_,5,2.4,'48d0f0',4)
    seam(36.4,27.6,T_,5,3.4,'48d0f0',4); seam(9.0,28.0,V,5,3.0,'a060ff',3.6)
    m.o(d('cave_crystals_01'),8.4,9.6,0,2.0,V); m.o(d('cave_crystals_01'),36.6,10.6,40,1.9,T_)
    # the brood: webs across the shaft hall, cocoons, eggs, the mother's lair in the north
    for x,y,k,n in ((23,21.4,1.2,'spiderweb_14'),(20.2,18.8,1.1,'spiderweb_13'),(26.2,24.6,1.0,'spiderweb_13'),(22.8,6.6,1.5,'spiderweb_14'),(20.4,4.4,1.1,'spiderweb_13'),(25.4,8.6,1.0,'spiderweb_13'),(22.8,12.6,1.0,'spiderweb_10'),(12.6,17.8,1.0,'spiderweb_10'),(31.8,19.4,1.0,'spiderweb_19'),(10.4,8.2,1.0,'spiderweb_13'),(15.4,5.6,.8,'spiderweb_05'),(30.4,5.8,.8,'spiderweb_08'),(3.8,20.6,.8,'spiderweb_11'),(21.6,28.6,1.0,'spiderweb_07')): m.o(d(n),x,y,r.randrange(360),k)
    for x,y in ((21.0,5.2),(24.9,4.6),(25.2,7.9),(20.6,8.6),(19.6,22.8),(26.6,19.0),(24.6,23.8),(10.8,12.9),(33.6,12.9)): m.o(d('cocoon_0%d'%r.choice((1,2))),x,y,r.randrange(360),1.05)
    for i in range(26): m.o(d('spider_egg_01'),22.6+r.uniform(-1.9,1.9),4.6+r.uniform(-.9,.9),r.randrange(360),r.uniform(.8,1.2),'ffd8ccb0')
    m.o(d('spider_02'),22.9,7.4,15,1.25,'ff6a3a8a'); m.o(d('spider_01'),20.4,20.2,200,.9,'ff6a3a8a'); m.o(d('spider_01'),26.0,22.0,80,.8,'ff6a3a8a'); m.o(d('spider_dead_01'),21.0,27.6,60,1); m.o(d('spider_01'),8.0,13.4,-30,.75,'ff6a3a8a')
    # the smugglers' last stand and what they left
    m.o(d('barried_wood_01'),20.6,25.2,20,1.1); m.o(d('barried_wood_01'),25.0,25.8,-10,1.1); m.o(d('mine_cart_02'),22.2,24.2,75,1.0,'ff9a5fe0'); m.o(d('mine_cart'),17.0,20.0,95,1.0); m.o(d('mine_cart_02'),32.4,19.2,60,1.0,'ff48c8d8')
    m.o(d('corpse_01'),24.2,26.6,40,1); m.o(d('corpse_08'),12.6,27.4,120,1); m.o(d('corpse_04'),30.0,25.2,-30,1); m.blood(24.2,26.6,.8); m.blood(30.0,25.2,.8); m.o(d('sword_02'),25.0,27.2,20,1); m.o(d('torch_01'),21.2,28.9,60,1.1); m.l(21.2,28.8,3.8,'ff8a30',1.0)
    m.stash(7.4,26.6); m.os((d('camp_bed_01'),9.8,29.6,80,1,'ff5d6a4a'),(d('camp_bed_03'),7.6,29.8,95,1,'ff6a4a3a'),(d('chest_01'),10.8,26.3,20,1))
    m.stash(35.0,26.2); m.stash(35.4,28.8); m.os((d('weapon_shelf_01'),38.8,28.0,90,1),(d('chest_open_02'),38.4,26.0,30,1,'ffb080f0'),(d('small_table_01'),37.9,29.8,20,.9),(d('lantern_02'),37.9,29.7,0,1)); m.l(37.4,28.6,3.8,'ffb45a',.95); m.lamp(9.0,27.9,3.2,.55)
    # SECRETS: cells in the crawls
    for x,y in ((12.0,8.2),(19.2,5.6),(26.6,5.2),(33.2,8.5),(6.0,14.0),(6.8,25.4),(38.8,14.8),(38.2,24.2),(11.8,30.5),(19.9,31.5)): m.fallen(x,y,4,.35,.8)
    m.os((d('chest_open_02'),3.4,18.4,-20,1,'ffe0b040'),(d('sack_02'),4.6,19.4,0,1),(d('bowl_lamp_01'),3.6,19.8,0,1.2),(d('weapon_shelf_02'),41.4,19.4,80,.8),(d('barrel_01'),40.2,18.6,0,.95),(d('barrel_01'),40.0,20.2,0,.95),(d('bowl_lamp_01'),41.0,20.6,0,1.2),(d('crate_03'),16.6,32.6,0,1.2),(d('sack_05'),17.4,32.9,20,1)); m.l(3.8,19.2,2.8,'ffb45a',.85); m.l(40.8,19.8,2.8,'ff9048',.85)
    for i in range(30):
        x,y=r.choice([(23+r.uniform(-4,4),21.6+r.uniform(-4,4)),(21.7+r.choice((-1.5,1.5)),r.uniform(27,35.5)),(36+r.uniform(-3,3),11.4+r.uniform(-3,3)),(8.4+r.uniform(-3,3),10.4+r.uniform(-3,3))]); m.o(d(r.choice(['stalagmites_04','stalagmites_05','boulder_17','boulder_19','rubble_11','rubble_12'])),x,y,r.randrange(360),r.uniform(.8,1.1))
    m.lamp(20.9,34.2,3.6,.85); m.l(22,35.8,4,'cfe4ff',.8); m.l(23,21.4,5.5,'8a78ff',.6); m.o(d('cave_hole_05'),25.2,21.2,0,.9)
    return m
def asteroid():
    m=Mi('4C Smugglers Mine - Asteroid Dig',48,36,floor=D('tileset_concrete_slab'),wall=a('wall_1_2'),bg=a('space-background_2_3'),amb='8e8ca8',seed=36); r=m.r; IN=a('wall_1_1'); DOOR,SEC=a('door_1_1_3_x2'),a('security-door_1_3_x2')
    # a rock adrift: cut from rough terrain, stars beyond
    for x,y,R_ in ((14,17,12),(24,18,14.5),(35,17,11.5),(20,9,8),(32,26,9),(10,24,7.5),(40,20,7)): m.add('terrain',asset=D('terrain_rocky'),shape=Cham(x,y,R_),falloff=.35,roughness=.7,seed=int(x))
    for x,y in ((2,3),(45,4),(46,33),(3,34)): m.o(a('star_1_1_2'),x,y,0,.8)
    m.cave(Tun(3.4,(11,18),(20,18.4),(29,17.6),(36,18.6)),.4,1); m.cave(Cham(23.6,18.2,4.6),.6,2); m.cave(Tun(3,(22.4,14),(20.0,9.4),(16.4,8.0)),.45,3); m.cave(Cham(15.0,8.4,3.2),.6,4); m.cave(Tun(3,(25.6,22),(27.4,26.4),(31.4,28.0)),.45,5); m.cave(Cham(32.4,28.0,3.4),.6,6); m.cave(Tun(2.8,(31.6,16.4),(33.6,11.6),(31.4,7.6)),.4,7); m.cave(Cham(30.8,7.8,2.8),.55,8)
    m.cave(Tun(1.5,(12.6,9.6),(8.8,12.4),(7.4,17.8) if 0 else (8.6,14.4)),.35,9); m.cave(Tun(1.5,(17.6,6.6),(22.6,4.8),(28.4,6.6)),.35,10); m.cave(Cham(22.8,5.4,1.9),.45,11); m.cave(Tun(1.5,(29.4,29.2),(22.0,30.4),(15.4,28.4),(12.6,25.6),(9.5,24.4),(9.5,22.4)),.35,12); m.cave(Cham(18.8,29.4,2.6),.5,13); m.cave(Tun(1.5,(35.4,27.6),(39.2,25.8),(39.8,23)),.35,14)
    # legitimate station modules bolted into the rock
    def mod(x,y,w_,h,c,pt=None): m.rm(R(x,y,w_,h),fc='4a4c54'); m.pat(pt or a('floor_3_1_1_1'),R(x,y,w_,h),c); return f'R{len([1 for q in m.items if q[0]=="room"])-1}'
    A_=mod(5,14,6,9,'ff8b95a2'); B_=mod(36,13,8,10,'ff9098a4',a('metal-grid_2_2_2_1')); 
    m.door(A_,11,18,DOOR); m.door(A_,5,18.5,SEC); m.door(A_,8.5,14,a('door_1_1_1_x1')); m.door(A_,9.5,23,a('door_1_1_1_x1')); m.door(B_,36,18.5,DOOR); m.door(B_,44,18,SEC); m.door(B_,40,23,a('security-door_1_1_x1'))
    m.pat(a('hull_1_2_1_3x3'),R(0,15,5,7),'ffb4b4c4'); m.pat(a('hull_1_2_1_3x3'),R(44,14,4,8),'ffb4b4c4'); C_=mod(0,17,5,3,'ff8890a0',a('metal-grid_2_2_2_1')) if 0 else None
    m.path(a('signs_1_4_1_1'),[(.6,16.6),(4.4,16.6)],.24,True); m.path(a('signs_1_4_1_1'),[(.6,20.4),(4.4,20.4)],.24,True); m.path(a('signs_1_4_1_1'),[(44.6,15.6),(47.4,15.6)],.24,True); m.path(a('signs_1_4_1_1'),[(44.6,20.4),(47.4,20.4)],.24,True)
    ship=[k for k in A if '/28A ' in k and '0002-shadowed' in k][0]; m.o(s('Spaceship'),46.2,18,0,1.0) if 0 else m.o(s('SF Spaceship'),46.2,18.0,90,1.35); m.o(s('Landing Pad'),2.4,18.5,0,1.7)
    # conveyor in place of rails
    belt=a('grid_2_2_2'); m.path(belt,[(12,18.6),(20,18.9),(28.6,18.2),(35.6,18.9)],1.0); m.path(belt,[(22.0,14.6),(20.0,10.6),(16.8,9.0)],.9); m.path(belt,[(26.0,21.2),(27.6,25.6),(31.2,27.6)],.9)
    for x,y,n in ((14.0,18.7,'SF Crate3'),(17.2,18.8,'SF Crate4'),(27.6,18.3,'SF Crate Orange'),(31.8,18.4,'SF Crate3'),(20.8,12.2,'SF Crate4'),(27.2,24.6,'SF Crate3')): m.o(s(n),x,y,r.randrange(-10,10),.8)
    # arched steel ribs
    for x,y,q,L in ((13.2,18.2,90,3.4),(17.0,18.4,90,3.4),(30.0,17.8,90,3.4),(33.6,18.2,90,3.4),(21.4,12.2,-28,3.0),(26.8,24.4,-18,3.0),(33.2,12.6,0,2.8)): 
        c,s_=math.cos(math.radians(q)),math.sin(math.radians(q)); m.path(a('outer-hull_line_2_1'),[(x-c*L/2,y-s_*L/2),(x+c*L/2,y+s_*L/2)],.28,True)
        for k in (-.5,.5): m.o(a('wall_end_1_3'),x+c*L*k,y+s_*L*k,q,2)
    # the borer in the middle hall
    m.pat(a('floor_1_1_1_1'),Circ(23.8,15.9 if 0 else 16.0,1.55),'ff101015'); m.path(a('signs_1_4_1_1'),[(23.8+1.85*math.cos(i/16*6.283),16.0+1.85*math.sin(i/16*6.283)) for i in range(16)],.22,None,True); m.o(s('Jet Engine'),23.8,16.0,0,1.25); m.o(s('SF Control Panel'),26.4,15.6,90,1.1); m.path(a('cable_1_1_3'),[(24.4,16.2),(25.4,16.8),(26.2,16.0)],.12)
    m.o(s('SF Container4'),20.6,20.9,10,.9); m.o(s('Container2'),26.2,20.4 if 0 else 21.0,-8,.8)
    # ore
    for x,y,c in ((12.8,7.0,'ffe07a3a'),(16.4,5.9,'ffe07a3a'),(13.0,10.6,'ffe07a3a'),(34.4,30.2,'ff48c8d8'),(31.0,30.6,'ff48c8d8'),(35.0,26.4,'ff48c8d8'),(29.0,6.2,'ff9a5fe0'),(32.6,9.6,'ff9a5fe0')): m.ore(x,y,c,4,1.2)
    m.l(14.6,8.0,4.4,'ff9a50',.9); m.l(33,28.4,4.6,'48d0f0',.95); m.l(30.8,7.8,4,'a060ff',.95)
    m.os((s('Robot Scorpio'),14.6,7.6,40,1.5),(s('Battle Droid'),16.8,10.6 if 0 else 6.9,0,1),(s('SF Element') if 0 else s('SF Fuel PumpH'),31.0,26.0,20,1),(s('SF Drone1'),33.4,28.8,60,1.5))
    m.os((s('SF Moon Runner'),30.4,8.4,30,1.1),(s('SF Crate8'),29.0,9.4,10,1),(s('SF Fuel Pump'),32.3,6.0,20,1),(s('SF Crate4'),32.6,7.4,-8,.9)); m.ore(30.2,5.6,'ff9a5fe0',4,1.6); m.ore(29.0,8.0,'ff9a5fe0',3,1.2)
    # assay office and crew quarters on the left; freight lock on the right
    m.os((s('Command Desk'),6.8,15.4,0,.95),(s('SF Chair'),6.8,16.4,180,1.1),(s('SF Monitor'),6.4,15.3,0,.85),(a('bed_1_1_1_1'),5.8,21.8,0,.95),(a('bed_1_1_2_1'),7.0,21.8,0,.95),(t(1839),10.4,14.7,0,.95),(t(1839),10.4,15.6,0,.95),(a('space-suit_2_1_1_1'),10.2,21.4,-90,1.2),(a('table_19_1_2_1'),8.4,19.2,0,1),(s('SF Chair1'),8.4,20.1,180,1.1))
    m.os((s('SF Container1'),37.4,14.4,0,1),(s('SF Container5'),39.6,14.4,0,1),(s('SF Crate3'),42.9,14.0,0,1),(s('SF Crate4'),42.9,15.1,0,1),(s('SF Storage'),37.0,21.8,90,1),(s('Container'),42.8,21.9,0,.9),(a('crate_5_1_2_5'),39.6,18.2,90,1),(a('crate_3_1_2_1'),42.4,18.8 if 0 else 20.4,0,.8),(s('SF Barrel2'),37.2,20.2,0,1),(s('Yellow Barrel1'),37.9,20.4,0,1)); m.path(a('signs_1_5_1_1'),[(36.6,18.5),(43.4,18.2)],.4)
    # SECRETS: blind cells full of contraband behind a slag pile, a dead locker and a floor plate
    for x,y in ((12.0,10.2),(17.9,6.7),(28.4,6.6),(29.0,29.1),(13.0,25.9),(35.7,27.5)): m.fallen(x,y,4,.35,.8)
    m.os((t(1420),22.2,5.0,0,1),(t(1420),23.4,4.8,8,1),(s('SF Crate1'),23.6,6.2,0,.85),(s('SF Rifle2.1'),22.2,6.3,10,1.8),(t(126),19.4,30.0,0,.8),(t(1420),18.0,28.4,80,1),(t(121),20.4,28.6,0,1),(s('SF Capsules'),17.4,30.2,0,1),(s('Plasma Cannon 1.1'),18.6,28.2,-10,.9),(s('SF Case'),20.6,30.2,20,1.4),(s('SF Trash Bin1') if 0 else s('Cryo Chamber 4'),16.9,29.2,10,.8)); m.l(22.8,5.4,3,'ff5a40',1.0); m.l(18.8,29.4,3.6,'ff5a40',1.05)
    m.o(s('Floor Panel'),40,22.4,0,1.1); m.o(t(1839),8.5,14.6 if 0 else 14.55,0,.9)
    for x,y,q in ((15.4,17.2,.9),(28.6,16.9,.9),(37.0,17.2,.9)): m.scorch(x,y,q)
    for i in range(34):
        x,y=r.choice([(r.uniform(12,35),18.2+r.choice((-1.5,1.6))),(15+r.uniform(-2.4,2.4),8.4+r.uniform(-2.2,2.2)),(32.4+r.uniform(-2.6,2.6),28+r.uniform(-2.6,2.6)),(23.6+r.uniform(-4,4),18.2+r.uniform(-4,4))]); m.o(d(r.choice(['boulder_17','boulder_18','boulder_19','boulder_20','rubble_11','rubble_12','rubble_09'])),x,y,r.randrange(360),r.uniform(.8,1.1))
    for i in range(26): q=r.uniform(0,6.28); m.o(d('boulder_%02d'%r.choice((2,4,5,6,9,10,11,12,13))),24+22.4*math.cos(q),18+16.6*math.sin(q),r.randrange(360),r.uniform(.6,1.4)) if abs(math.sin(q))>.34 else None
    for x,y in ((15.0,17.3),(18.6,17.4),(31.8,17.0),(28.4,20.0 if 0 else 19.3)): m.o(s('SF lamp'),x,y,0,1.3); m.l(x,y,3.8,'dce8ff',.8)
    m.l(23.8,18,5.2,'ffb060',.85); m.l(20.6,9.6,3.2,'dce8ff',.7); m.l(28,25,3.2,'dce8ff',.7); m.l(33.4,12,3,'dce8ff',.7); m.l(8,18.4,4.8,'e8f0ff',.85); m.l(40,18,5.4,'e8f0ff',.85); m.l(2.4,18.5,3.4,'60c8ff',.8); m.l(46,18,3.6,'60c8ff',.8)
    return m
if __name__=='__main__':
    mine().write(); drowned().write(); broodvein().write(); asteroid().write()
