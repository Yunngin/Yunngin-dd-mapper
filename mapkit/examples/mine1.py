from kit import *; from camp1 import blob
W=D('walls/wood'); 
class Mi(B):
    def cave(z,shape,rough=.45,seed=1,fill=None): z.add('cave',shape=shape,roughness=rough,seed=seed,fill=fill)
    def rail(z,*p,w_=1.0): z.path(d('rail'),list(p),w_)
    def prop_beams(z,pts): # timber sets: post either side, cap across
        for x,y,q,L in pts:
            c,s_=math.cos(math.radians(q)),math.sin(math.radians(q)); z.o(d('plank_02'),x,y,q,L/1.61); 
            for k in (-.5,.5): z.o(d('pillar_wood_08'),x+c*L*k,y+s_*L*k,q,.75)
    def lamp(z,x,y,r=3.6,i=.95,c='ffb45a',lit=True): z.o(d('lantern_02' if lit else 'bowl_lamp_02'),x,y,0,1.05); lit and z.l(x,y,r,c,i)
    def fallen(z,x,y,n=10,sp=.9,k=1.0):
        r=z.r
        for i in range(n): z.o(d('boulder_%02d'%r.choice((2,4,5,6,7,9,10,11,12,13))),x+r.uniform(-sp,sp),y+r.uniform(-sp,sp),r.randrange(360),r.uniform(.8,1.3)*k)
        for i in range(n//2): z.o(d('rubble_%02d'%r.choice((1,6,9,11,12))),x+r.uniform(-sp,sp)*1.4,y+r.uniform(-sp,sp)*1.4,r.randrange(360),.9)
    def ore(z,x,y,c,n=3,k=1.0):
        for i in range(n): z.o(d('cave_crystals_%02d'%z.r.randint(4,10)),x+z.r.uniform(-.5,.5),y+z.r.uniform(-.4,.4),z.r.randrange(360),z.r.uniform(.8,1.2)*k,c)
    def stash(z,x,y,kit_='goods'):
        r=z.r
        for i,(n,dx,dy,k) in enumerate((('crate_01',0,0,1.1),('crate_02',.95,.1,1.05),('barrel_01',.1,.95,1.05),('crate_04',.95,1.05,1.0),('barrel_04',1.8,.2,1.2),('sack_05',1.8,1.0,1.1),('sack_12',2.3,.7,1.0))): z.o(d(n),x+dx+r.uniform(-.06,.06),y+dy+r.uniform(-.06,.06),r.uniform(-8,8),k)
def mine():
    m=Mi('4 Smugglers Mine',46,34,floor=D('tileset_wood_damaged'),wall=W,bg=D('terrain_rocky'),amb='8d8596',seed=6); r=m.r
    # honest workings: adit from the west, main haulage way, winze room, two stopes
    m.cave(Tun(4,(0,17),(8,16.6),(15,17.4),(22,16.4),(29,17.2),(35,16.4)),.4,1)
    m.cave(Cham(23,16.4,4.6),.5,2); m.cave(Tun(3,(23,13),(22,8),(17,5.6)),.45,3); m.cave(Cham(14.6,5.6,3.4),.6,4)
    m.cave(Tun(3,(24,20),(25.6,24.6),(22,28)),.45,5); m.cave(Cham(19.2,28.2,3.5),.6,6); m.cave(Cham(36.6,16.2,3.4),.55,7); m.cave(Tun(3,(37,13.6),(38.6,9.6),(37.6,6.6)),.45,8)
    m.cave(Cham(7.4,24.4,2.4),.5,9); m.cave(Tun(2,(8.4,18),(8.0,22.4)),.35,10)
    # the smugglers' ways: narrow, crooked, never meeting the main way in plain sight
    m.cave(Tun(1.5,(12,3.4),(6.6,3.6),(4.2,7.6),(5.4,11.4)),.35,11); m.cave(Cham(6.4,12.0,1.9),.4,12)
    m.cave(Tun(1.5,(17.6,6.8),(20,3.0),(27,2.8),(30.6,5.0)),.35,13); m.cave(Cham(31.8,6.4,2.7),.5,14)
    m.cave(Tun(1.5,(32.4,8.4),(32.2,11.4),(34.4,13.6)),.3,15)
    m.cave(Tun(1.5,(15.8,28.4),(11.6,30.4),(7.4,29.4),(7.2,26.2)),.35,16)
    m.cave(Tun(1.5,(22.4,29.6),(28,31.4),(33.4,29.6)),.35,17); m.cave(Cham(37.2,27.2,4.0),.55,18); m.cave(Tun(1.6,(37.4,19.4),(38.6,21.6),(37.6,24)),.3,19)
    m.cave(Tun(2.4,(40.6,27.6),(46,29.0)),.35,20)
    # daylight at the adit, sea-tunnel at the far end
    # rails
    m.rail((0,17),(8,16.7),(15,17.4),(20,16.6)); m.rail((26.2,17.0),(30,17.1),(34.4,16.6)); m.rail((22.8,13.6),(21.8,9.2),(17.6,6.2),(14.6,5.8)); m.rail((24.2,19.4),(25.3,23.8),(23.0,27.2),(19.6,28.2))
    m.o(d('stairs_round_08') if 0 else d('round_table_01'),0,0,0,.01) if 0 else None
    # the winze: headframe over an open shaft in the middle of everything
    m.pat(a('floor_1_1_1_1'),R(21,15,4,3),'ff14110f'); m.path(d('wooden_fence'),[(21,15),(25,15)],.35,True); m.path(d('wooden_fence'),[(21,18),(21,15)],.35,True); m.path(d('wooden_fence'),[(25,15),(25,18)],.35,True); m.path(d('wooden_fence'),[(21,18),(22,18)],.35,True); m.path(d('wooden_fence'),[(24,18),(25,18)],.35,True)
    m.o(d('bridge05'),23,17.2,90,1.5) if 0 else None
    for x in (21,25): 
        for y in (15,18): m.o(d('pillar_wood_08'),x,y,0,1.3)
    m.o(d('plank_02'),23,16.5,0,2.6); m.o(d('gears_4'),23,16.5,0,1.15); m.path(d('chain'),[(23,16.5),(23.1,17.7)],.22); m.o(d('small_bridge_01'),23,17.7,90,.9); m.o(d('gears_9'),26.0,14.5,0,1.1); m.path(d('rope_(thick)'),[(23.4,16.4),(25.9,14.7)],.12)
    # timbering
    m.prop_beams([(3.2,16.9,90,3.6),(6.4,16.7,90,3.6),(11.0,16.9,90,3.6),(14.2,17.3,90,3.6),(17.4,17.1,90,3.6),(29.4,17.1,90,3.6),(32.4,16.8,90,3.6),(22.2,11.2,5,2.9),(21.0,8.0,-38,2.9),(25.2,22.0,8,2.9),(24.7,25.4,42,2.9),(38.2,11.6,5,2.9),(8.1,20.2,0,2.0)])
    # carts and tools
    m.os((d('mine_cart_02'),9.0,16.7,88,1.0,'ff7a6a58'),(d('mine_cart'),12.6,17.1,96,1.0),(d('mine_cart_02'),31.0,17.0,92,1.0,'ff7a6a58'),(d('mine_cart'),18.6,6.6,124,1.0),(d('mine_cart'),25.2,23.0,172,1.0),(d('mine_cart'),21.0,18.9 if 0 else 19.3,40,1.0))
    m.os((d('blacksmith_tool_01'),13.2,4.0,30,1.3),(d('shovel'),14.0,3.6,-15,1.3),(d('blacksmith_tool_01'),17.4,29.8,70,1.3),(d('shovel'),18.4,30.2,20,1.3),(d('bucket'),16.6,4.6,0,1.1),(d('bucket'),20.9,26.4,0,1.1),(d('barrel_02'),27.0,18.6,0,1.05),(d('barrel_01'),28.1,18.3,0,1.05),(d('ladder_04'),24.2,17.2,0,1.0))
    # ore faces
    for x,y in ((12.2,4.2),(12.0,7.4),(16.9,3.8)): m.ore(x,y,'ffc98a3a',3)
    for x,y in ((16.4,26.4),(17.0,30.4),(21.9,30.0)): m.ore(x,y,'ff5f9ea0',3)
    for x,y in ((36.0,5.0),(39.2,6.6)): m.ore(x,y,'ffc98a3a',3)
    m.fallen(37.6,5.2,10,.9); m.o(d('hole_01') if 0 else d('cave_hole_04'),39.3,8.2,10,.9)
    # foreman's hut in the east chamber: planks, desk, stove, and a floor hatch nobody mentions
    m.rm(R(35,14,4,4),fc='8a6446',wc='6e5238'); m.door('R0',35,16.5,d('door_01')); m.door('R0',37.5,18,d('door_01')); m.door('R0',37,14,d('window_02'))
    m.os((d('desk_01'),36.2,14.6,0,.9,'ff5a3f2c'),(d('chair_02'),36.2,15.4,180,1),(d('stove_04_detail'),38.4,14.6,0,1),(d('camp_bed_01'),38.45,16.4,0,1.0,'ff5d6a4a'),(d('wardrobe_02'),35.7,17.7,180,.8),(d('carpet_05'),37.2,16.6,90,1.0,'ff7a3b32'),(d('lantern_02'),36.8,14.5,0,.9),(d('paper') if 0 else d('cards_04'),36.0,14.6,5,.6))
    # watch post and stores by the adit
    m.stash(6.4,23.4); m.o(d('bench_10'),7.0,26.0,0,1.1); m.o(d('barrel_05'),9.0,25.2,0,1.1); m.o(d('crate_03'),5.6,25.0,0,1.1)
    # SECRETS ---------------------------------------------------------
    # 1 behind the ore face in the north stope: loose boulders hide a crawl to the lookout cell
    m.fallen(11.3,3.7,6,.45,.9); m.os((d('camp_bed_03'),6.0,11.4,80,1,'ff6a5a48'),(d('bucket'),7.4,12.9,0,1),(d('chest_01'),5.3,12.9,-20,1),(d('crossbow'),7.2,11.2,30,1)); m.o(d('cave_hole_01'),6.6,13.75,0,1.5)
    # 2 the powder store: reached by the crawl from the stope, or the plank wall in the foreman's back passage
    m.o(d('fallen_door_02'),18.3,6.0,40,.9); m.fallen(18.9,4.9,4,.4,.8)
    m.stash(30.4,5.4); m.os((d('barrel_01'),33.4,5.3,0,1.05),(d('barrel_01'),33.6,6.3,0,1.05),(d('barrel_03'),33.2,7.3,90,1.0),(d('weapon_shelf_01'),31.6,4.4,0,1),(d('weapon_shelf_02'),30.0,8.0,-70,.9),(d('shield_01'),32.4,8.0,0,1.2),(d('sword_03'),31.6,7.9,40,1),(d('small_chest_01'),33.0,4.6,0,1.2))
    m.fallen(34.2,13.2,3,.3,.8); m.o(d('fallen_door_05'),33.6,12.7,40,.75)
    # 3 bunk crawl behind the south stope to the storeroom's false back
    m.fallen(15.4,28.2,6,.45,.9); m.o(d('wardrobe_01'),7.3,26.6 if 0 else 26.75,0,1.0); m.os((d('camp_mat_01'),11.4,30.4,10,1.4,'ff5d6a4a'),(d('rope_02'),9.6,30.2,0,1),(d('sack_02'),8.4,29.8,0,1.1))
    # 4 the hatch in the hut drops to the counting cave, and the sea tunnel beyond
    m.o(d('trap_door_01'),37.4,17.2 if 0 else 16.4,0,.95) ; m.o(d('ladder_05'),37.7,23.4,0,1.2)
    m.o(d('carpet_02'),37.8,27.0,90,1.0,'ff6a3236'); m.stash(34.4,25.6); m.stash(37.6,29.0); m.os((d('small_table_01'),37.6,26.8,0,1.1),(d('chair_03'),37.4,25.9,0,1),(d('chair_03'),38.3,27.7,180,1),(d('chest_open_02'),39.6,25.2,20,1,'ffe0b040'),(d('chest_01'),40.3,26.3,60,1),(d('small_chest_02'),37.3,26.8,0,.9,'ff8a5a2a'),(d('lantern_02'),38.0,26.7,0,.9),(d('weapon_shelf_01'),35.0,29.6,180,1),(d('cards_03'),37.9,27.0,20,.5))
    m.fallen(22.9,29.6,5,.4,.85); m.o(d('rowboat_01'),44.4,28.4,95,1.05); 
    for x,c in ((44.6,'a0355a66'),): m.pat(a('floor_1_1_1_1'),Poly((43,27),(46,27),(46,31),(43,30)),'c02f5560')
    m.o(d('rowboat_01'),44.4,28.5,95,1.1); m.path(d('rope'),[(43.6,28.4),(42.6,27.6)],.07); m.o(d('pillar_wood_01'),42.5,27.5,0,1.3)
    # wear and warnings
    for x,y,n,k in ((5.2,10.4,'spiderweb_12',.8),(27,2.3,'spiderweb_06',.6),(29.6,30.3,'spiderweb_13',.5),(33.6,20.2,'corpse_08',0),(12.8,29.4,'spiderweb_04',.8),(39.6,8.8,'spiderweb_01',1)): k and m.o(d(n),x,y,r.randrange(360),k)
    for x,y in ((10.4,18.0),(20.0,14.9),(28.3,15.6),(33.4,17.8),(16.4,16.0),(21.4,24.8 if 0 else 21.2),(13.4,7.2),(20.8,29.6),(2.0,15.8)): m.o(d('rubble_%02d'%r.choice((1,6,9,11))),x,y,r.randrange(360),.95)
    for i in range(26):
        x,y=r.choice([(r.uniform(1,34),16.9+r.choice((-1.6,1.7))),(14.6+r.uniform(-2.6,2.6),5.6+r.uniform(-2.4,2.4)),(19.2+r.uniform(-2.6,2.6),28.2+r.uniform(-2.4,2.4)),(37.2+r.uniform(-3,3),27.2+r.uniform(-3,3))]); m.o(d(r.choice(['stalagmites_04','stalagmites_05','stalagmites_06','boulder_17','boulder_19','boulder_20'])),x,y,r.randrange(360),r.uniform(.8,1.1))
    m.blood(20.4,20.0,.8,'a05a1410'); m.path(D('paths/blood_trail'),[(20.4,20.0),(21.4,19.0),(22.2,18.1)],.2)
    # light
    for x,y in ((4.8,15.3),(12.4,15.5),(19.2,15.2),(27.4,15.4),(31.2,18.4)): m.lamp(x,y,4.2,.95)
    for x,y in ((14.8,8.0),(23.7,9.6),(17.2,27.0),(26.4,24.2),(37.0,8.6)): m.lamp(x,y,4.0,.95)
    m.l(37,15.8,3.6,'ffb45a',1.0); m.lamp(8.6,23.4,3.4,.9); m.l(38,26.8,5,'ffb45a',1.0); m.lamp(32.0,5.4,3.4,.85,'ff9048'); m.lamp(6.8,10.8,2.6,.8); m.lamp(9.3,30.6,2.6,.75)
    m.l(.4,17,5,'cfe4ff',.9); m.l(45.4,29,4,'8fc8e0',.7)
    return m
if __name__=='__main__': mine().write()
