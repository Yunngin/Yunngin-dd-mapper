from kit import *
IN,DK=a('wall_1_1'),a('wall_1_2'); F1,F2,MG,MG2,HG,FG=a('floor_3_1_1_1'),a('floor_3_1_2_1'),a('metal-grid_2_1_1_1'),a('metal-grid_2_2_2_1'),a('hole-grid_2_1'),a('floor-grid_1_1_2_1')
class H(B):
    def hw(z,y,runs,wall=IN):  # broken wall along y; gaps are blown doorways and breaches
        for p,q in runs: z.wl((p,y),(q,y),wall=wall)
    def vw(z,x,runs,wall=IN):
        for p,q in runs: z.wl((x,p),(x,q),wall=wall)
    def slab(z,x,y,q,kind=0): # a door off its hinges
        z.o([a('table_2_1_2_1'),a('table_1_1_2_1')][kind%2],x,y,q,1.0); z.scorch(x+.25,y+.15,.55,False)
    def rub(z,x,y,n=6,sp=1.0,big=True):
        r=z.r
        if big: z.o(d(r.choice(['rubble_07','rubble_08','rubble_14'])),x,y,r.randrange(360),r.uniform(1.0,1.3))
        for i in range(n): z.o(d('rubble_%02d'%r.choice((2,3,4,5,9,10,11,12,13,15))),x+r.uniform(-sp,sp),y+r.uniform(-sp,sp),r.randrange(360),r.uniform(.7,1.2))
    def sparks(z,x,y,to,c='70d8ff'):
        z.path(a('cable_1_1_3'),[(x,y),((x+to[0])/2+.3,(y+to[1])/2-.2),to],.09); z.o(a('star_1_1_2'),to[0],to[1],20,1.2); z.o(a('star_1_1_1'),to[0],to[1],0,.9); z.l(to[0],to[1],2.4,c,1.1)
    def barr(z,x,y,q,k=1): z.o(s('Security Fence') if k==0 else t(1354),x,y,q,k)
    def flat(z,x,y,w,h,up,sty,wr=.6):
        # one flat; up: the corridor is below it. wr: how badly it was hit
        r=z.r; J=lambda v,j=.35:v+r.uniform(-j,j)*wr; Q=lambda q,j=35:q+r.uniform(-j,j)*wr
        fy=(lambda v:y+v) if up else (lambda v:y+h-v); fl=0 if up else 180
        mir=r.random()<.5
        def O(q,X,Y,rot=0,k=None,c=None): z.o(q,2*x+w-X if mir else X,Y,-rot if mir else rot,k,c)
        if sty=='family':
            O(a('bed_4_1_1_1'),x+1.1,fy(1.15),fl,1); O(a('table_nightstand_1_1_1'),x+2.2,fy(.6),fl,1); O(a('bed_1_1_1_1'),J(x+w-.8),fy(1.2),Q(fl,20),.95)
            O(a('couch_1_1_3_1'),J(x+2.1),J(fy(4.3)),Q(fl+180),1); O(a('couch_1_1_3_1'),J(x+3.1),J(fy(4.4)),Q(fl+180),1); O(a('table_16_1_4_2_1'),J(x+2.6),J(fy(3.3)),Q(0),1); O(d('toy_02'),x+w-1.9,fy(1.9),r.randrange(360),.9); O(d('carpet_02'),x+w-1.6,fy(3.2),0,.8,'b03c6a78')
            O(t(1737),x+w-.5,fy(4.6),90,1.2); O(t(1596),x+w-.45,fy(5.6),90,1.3)
        if sty=='bachelor':
            O(a('bed_1_1_2_1'),x+.75,fy(1.2),fl,1); O(a('armchair_1_5'),J(x+3.4),J(fy(2.2)),Q(200),1.2); O(s('SF Monitor'),x+3.4,fy(.5),fl,1.3); O(a('table_19_1_2_1'),J(x+4.6),J(fy(2.4)),0,1); O(d('bottle'),x+4.6,fy(2.3),0,.6,'ff3f7f6a')
            O(a('treadmill_1_1_1'),x+w-.8,J(fy(1.4)),Q(fl+180,15),1); O(t(1737),x+.6,fy(5.0),-90,1.2); O(a('table_3_1_4_1'),J(x+1.9),J(fy(4.6)),Q(90),1); O(s('SF Chair'),J(x+2.8),J(fy(4.6)),Q(90,90),1.1); O(d('floor_cloth_03'),x+1.8,fy(2.0),30,1.4)
        if sty=='office':
            O(s('Command Desk2'),J(x+2.0),fy(1.2),Q(fl,20),1); O(s('SF Chair'),J(x+2),J(fy(2.2)),Q(fl+180,80),1.15); O(s('SF Console'),x+w-1.3,fy(.5),fl,1); O(s('SF Console'),x+w-2.6,fy(.5),fl,1); O(t(1839),x+.5,fy(3.6),0,.95); O(t(1839),x+.5,fy(4.4),0,.95)
            O(a('couch_1_1_3_1'),J(x+w-1.2),J(fy(3.6)),Q(90),1); O(a('couch_1_1_3_1'),J(x+w-1.2),J(fy(4.5)),Q(90),1); O(a('holo-table_1_1_1_1'),J(x+3.4),J(fy(4.2)),0,1.1); O(s('Computer'),x+1.9,fy(1.15),fl,.8)
        if sty=='squat':
            for i in range(3): O(d('camp_mat_0%d'%r.choice((1,2))),J(x+1.2+i*1.3),J(fy(1.2)),Q(90,40),1.5,r.choice(['ff5b6a4a','ff6a4a4a','ff4a566a']))
            O(t(1791 if 0 else 1793),x+w-1,fy(1.0),0,1); O(s('Trash Bin Overturned'),x+w-1.8,fy(2.6),40,1.1); O(d('campfire_03'),x+2.6,fy(3.2),0,1); O(t(1785),x+w-.9,fy(3.8),0,1); O(t(1357 if (1357,0) in __import__('kit')._tdv else 1785),x+.9,fy(4.4),20,1); O(s('Cyberpunk Barrel2'),x+.6,fy(3.0),0,1.1)
        if sty=='med':
            O(s('Medical Bed'),x+1.0,fy(1.3),fl,1.1); O(s('Medical Bed'),J(x+2.6),J(fy(1.4)),Q(fl,40),1.1); O(s('SF MedKit-Red1'),x+1.8,fy(.6),0,1.6); O(s('SF Storage'),x+w-.7,fy(1.3),0,.95); O(t(1836),x+1.8,fy(1.5),0,1); O(a('table_2_1_2_1'),J(x+3.4),J(fy(3.8)),Q(0,20),1); O(s('SF MedKit'),x+3.2,fy(3.8),0,1.4); O(s('SF Capsules'),x+3.8,fy(3.8),0,.8); z.blood(x+2.4,fy(2.6),.9)
        # what each household left lying about
        ex=[lambda:O(a('table_1_1_2_1'),x+w*.62,fy(5.6),Q(0),.9),lambda:O(s('SF Crate6'),x+w*.5,fy(.8),0,.8),lambda:O(s('SF Trash Bin1'),x+.6,fy(6.2 if h>6 else 3.8),0,.9),lambda:O(d('rug_sheep') if 0 else d('carpet_06'),x+w*.5,fy(2.6),0,1.3,r.choice(['c05a4a6a','c06a4a3a','c03f6a5a'])),lambda:O(d('big_vase_01'),x+w*.44,fy(.6),0,.8),lambda:O(t(1785),x+w*.55,fy(5.2),20,1),lambda:O(a('chair_3_1_4_1'),x+w*.5,fy(3.6),r.randrange(360),1.2),lambda:O(a('chair_3_1_3_1'),x+w*.4,fy(2.9),r.randrange(360),1.2),lambda:O(s('SF Tri Stand'),x+w*.6,fy(.7),0,1)]
        for g in r.sample(ex,3): g()
        if w>8:
            X,Y=x+w*.5,fy(h*.68); O(a('table_2_1_2_1'),X,Y,Q(0),1.2)
            for u,v,q in ((-.6,-.8,0),(.6,-.8,0),(-.6,.8,180),(.6,.8,180)): O(s('SF Chair1'),J(X+u),J(Y+v),Q(q,60),1.1)
            O(s('SF Crate8'),x+w*.42,fy(.8),0,1)
        for i in range(int(1+3*wr)): O(d(r.choice(['rubble_10','rubble_12','rubble_13','rubble_11','broken_glass_05','broken_glass_07','broken_pottery_11'])),x+r.uniform(.8,w-.8),y+r.uniform(.8,h-.8),r.randrange(360),r.uniform(.6,1))
def hall(name,fire=False,seed=2):
    m=H(name,50,25,floor=D('tileset_concrete_slab'),wall=DK,bg=[v for n,v in __import__('kit')._ada.items() if n.startswith('space-background_1_0')][0] if 0 else D('terrain_gravel'),amb='9ca2b4' if not fire else '5a5058',seed=seed); r=m.r
    m.pat(a('floor_1_1_1_1'),R(0,0,50,25),'ff2a2c33'); m.pat(a('floor-grid_1_2_3_1'),R(0,0,50,3),'ff50535c'); m.pat(a('floor-grid_1_2_3_1'),R(0,22,50,3),'ff50535c')
    m.rm(R(2,3,46,19),fc='4a4c54')
    m.pat(F1,R(2,10,46,5),'ff8b929e'); m.pat(MG,R(2,12,46,1),'ff747c8a')
    top=[(2,8,'lift'),(8,16,'family'),(16,24,'bachelor'),(24,32,'office'),(32,40,'squat'),(40,48,'stair')]; bot=[(2,9,'med'),(9,17,'bachelor'),(17,25,'squat'),(25,33,'family'),(33,41,'office'),(41,48,'guard')]
    cols=['ffa9a294','ff8f9ba8','ffa8a08e','ff8e8a96','ff8c8478','ff7f8892']
    for i,(p,q,k) in enumerate(top): m.pat(F2 if k not in('lift','stair') else MG2,R(p,3,q-p,7),cols[i])
    for i,(p,q,k) in enumerate(bot): m.pat(F2 if k!='guard' else MG2,R(p,15,q-p,7),cols[-i-1])
    # corridor walls: every gap is a doorway without a door, or a hole someone made
    m.hw(10,[(2,3),(7,11),(13,18),(20,21),(24,27),(29,34),(36,38),(39,42),(46,48)]); m.hw(15,[(2,5),(6,12),(14,19),(21,27),(29,30),(33,36),(38,43),(45,48)])
    m.vw(8,[(3,10)]); m.vw(16,[(3,5),(8,10)]); m.vw(24,[(3,10)]); m.vw(32,[(3,6),(8,10)]); m.vw(40,[(3,10)])
    m.vw(9,[(15,22)]); m.vw(17,[(15,17),(19,22)]); m.vw(25,[(15,22)]); m.vw(33,[(15,18),(20,22)]); m.vw(41,[(15,22)])
    for x,q in ((4,'R0'),): m.door('R0',2,12.5,a('security-door_1_3_x2'))
    for x in (11.5,19.5,28,35.5): m.door('R0',x,3,a('window_1_1_x1'))
    for x in (12.5,20.5,29,36.5): m.door('R0',x,22,a('window_1_1_x1'))
    # structural ribs give corners to fight from
    for x,y,b in ((10,10,11),(17,14,15),(23,10,11),(30,14,15),(37,10,11),(43,14,15)): m.wl((x,y),(x,b),wall=DK)
    wr=.75 if not fire else 1.0
    for (p,q,k) in top[1:5]: m.flat(p,3,q-p,7,True,k,wr)
    for (p,q,k) in bot[:5]: m.flat(p,15,q-p,7,False,k,wr)
    # lift lobby: where the party steps out
    m.o(a('elevator_overlay_2_1_1') if 0 else [v for n,v in __import__('kit')._ada.items() if n.startswith('elevator_overlay_2')][0],3.6,4.6,0,1.1); m.o([v for n,v in __import__('kit')._ada.items() if n.startswith('elevator_overlay_1')][0],6.3,4.6,0,1.1)
    m.o(s('SF Trash Bin2'),2.6,9.4,0,1); m.o(s('SF Bench'),7.4,8.2,90,1); m.scorch(5,8.8,1.1); m.path(a('signs_1_4_1_2'),[(2.4,6.4),(7.6,6.4)],.2,True)
    # doors that used to be doors
    for x,y,q,k in ((12.4,11.0,12,0),(18.9,9.0,75,1),(28.3,11.2,-20,0),(35.3,8.6,60,1),(5.7,16.2,80,1),(13.3,14.1,8,0),(20.4,16.3,-65,1),(27.6,14.2,160,0),(37.0,16.4,25,1),(43.9,14.1,-14,0)): m.slab(x,y,q,k)
    # breaches between flats
    for x,y in ((16,6.6),(32,7),(17,18),(33,19),(22.4,10.1),(31.6,15.1),(38.6,10.2)): m.rub(x,y,5,.8)
    # corridor cover, never more than two or three squares apart
    m.o(t(1863),8.4,10.7,8,1.1); m.o(a('couch_1_1_3_1'),7.3,13.4,-80,1); m.o(a('couch_1_1_3_1'),7.2,14.3,-88,1)
    m.o(s('SF Container5'),11.6,13.3,14,.75); m.o(a('crate_5_1_2_5'),15.4,11.6,80,1); m.o(s('Fence Overturned'),14.6,10.8 if 0 else 13.6,-60,.8)
    for x,y,q in ((18.6,12.2,4),(18.9,13.6,-8)): m.o(t(1342),x,y,q,1.0)
    m.o(t(1737),21.6,11.1,20,1.35); m.o(s('SF Crate3'),22.4,13.9,10,1); m.o(s('SF Crate4'),23.3,13.5,-12,.95)
    m.o(t(224),25.6,12.4,86,.95); m.o(s('Battle Droid'),26.6,13.9,130,1.2); m.o(a('crate_3_1_2_1'),29.6,11.2,75,1); m.o(s('Barrel Container'),31.2,13.2,0,1); m.o(s('SF Barrel2'),31.9,13.7,0,1)
    m.o(t(1355),33.6,11.6,10,1); m.o(t(1354),33.5,13.7 if 0 else 13.6,-6,1.05); m.o(t(364),36.3,12.9,80,.6) if 0 else m.o(s('SF Crate Orange'),36.0,13.7,14,1); m.o(s('SF Container2'),38.4,12.7,-10,.72)
    # the last line: gun, sandbags, plates
    m.o(t(1336),41.2,11.1,2,1.1); m.o(t(1336),41.2,13.8,-3,1.1); m.o(t(398),42.6,12.4,3,1.7); m.o(t(494),43.4,12.4,90,1.0); m.o(t(119),44.4,11.2,20,1); m.o(t(121),44.8,13.6,80,1); m.o(s('Security Fence'),46.6,11.2,90,1)
    # guard flat and stairs up
    m.o(a('stairs_3_1_1_3_1x3'),46.4,5.4,0,1.15); m.o(a('stairs_3_1_1_3_1x3'),45.1,5.4,0,1.15); m.o(t(1336),42.6,7.6,85,1.1); m.o(s('SF Crate5'),41,3.8,0,1); m.o(s('SF Crate9'),41.0,5.0,0,1); m.rub(44.3,8.7,4,.8)
    m.os((s('SF table'),44.2,18.6,0,1.1),(s('SF Chair'),43.2,18.9,-80,1.1),(t(1420),46.9,16.2,0,1),(t(1420),46.2,16.1,8,1),(s('SF Crate1'),47.2,20.6,0,.9),(s('SF Rifle1.1'),44.2,18.5,20,1.8),(t(122),42.0,21.2,0,1),(s('SF Armchair1'),42.2,16.8,40,1.2),(s('SF MedKit-Red1'),46.4,21.3,0,1.6))
    # battle damage
    for x,y,q in ((9.6,12.4,1.3),(14.2,12.2,1.0),(20.6,12.7,1.5),(24.6,11.0,1.0),(28.4,13.0,1.2),(32.3,12.1,1.3),(35.2,11.2,1.0),(39.8,13.2,1.4),(12.8,6.2,1.1),(20.7,6.5,1.0),(29.2,6.2,1.0),(36.4,6.1,1.2),(13.0,18.6,1.1),(22.6,18.6,1.0),(29.2,18.8,1.2),(6.2,18.9,.9),(45.4,20.0,.9)): m.scorch(x,y,q)
    for x,y in ((9.3,10.2),(14.9,10.2),(25.6,10.2),(31.2,10.2),(40.4,10.2),(10.4,14.8),(16.2,14.8),(23.8,14.8),(34.6,14.8),(41.6,14.8)): m.holes(x,y,7,.5)
    for x,y in ((17.3,12.8),(24.6,13.7),(30.4,12.4),(37.2,11.4),(19.6,7.8),(11.0,17.6),(40.4,12.4)): m.blood(x,y,1)
    m.path(D('paths/blood_trail'),[(17.3,12.8),(18.2,11.6),(19.2,10.4),(19.8,8.4)],.28); m.path(D('paths/blood_trail'),[(30.4,12.4),(28.9,13.4),(28.2,15.6),(28.6,17.4)],.28)
    for x,y in ((11.4,3.8),(28.0,3.9),(12.6,21.2),(29.0,21.1),(35.6,4.0),(15.9,12.6),(34.7,12.8),(26.8,11.2)): m.glass(x,y,.9)
    for x,y,q in ((10.6,11.6,20),(23.6,12.0,70),(37.4,13.8,40),(13.8,8.6,10),(26.2,16.6,-30),(34.2,17.4,55)): m.o(s('Floor Panel'),x,y,q,1.0)
    m.o(a('space-suit_2_1_1_1'),16.6,12.9,60,1.25); m.o(a('space-suit_2_1_2_1'),28.8,16.6,200,1.25); m.o(s('Battle Droid'),39.4,11.4,20,1.2); m.o(s('SF Drone'),20.2,11.4,30,1.2)
    for x,y,q in ((17.3,12.1,40),(25.4,13.6,-20),(39.0,14.2,10)): m.o(s('SF Rifle2.1'),x,y,q,1.8)
    # a burst main in one flat floods into the hall
    w=a('floor_1_1_1_1')
    for x,y,R_ in ((23.6,18.4,1.5),(22.2,17.2,1.2),(20.4,15.8,1.0),(20.0,14.2,.9)): m.pat(w,Circ(x,y,R_),'705a94a8')
    m.path(a('cables_7_1') if 0 else d('chain'),[(24.6,20.2),(23.4,19.2)],.18)
    m.sparks(11.2,10.1,(12.0,12.6)); m.sparks(27.0,14.9,(26.2,12.0)); m.sparks(38.0,10.1,(37.0,12.0))
    if not fire:
        for x,c,i in ((4.6,'e8f0ff',.8),(16,'e8f0ff',.55),(33,'e8f0ff',.55)): m.l(x,12.5,5,c,i)
        for x in (22,41): m.l(x,12.5,5,'ff5038',.85)
        m.l(5,5.6,4,'e8f0ff',.75); m.l(12,6,4.5,'ffd8a8',.7); m.l(20,6,4,'c0b0ff',.55); m.l(28,6,4.5,'a8e0ff',.75); m.l(35,6.4,3.4,'ff9a48',.9); m.l(45,6,4,'ffd070',.7)
        m.l(5.6,18.6,4,'d0fff0',.8); m.l(13,18.6,4,'ffd8a8',.55); m.l(20,18.6,3.2,'ff9a48',.8); m.l(29,18.6,4.5,'ffd8a8',.75); m.l(37,18.6,4.4,'a8e0ff',.7); m.l(44.4,18.6,4,'ff6048',.95)
        for x,y in ((20.6,12.7),(39.8,13.2)): m.o(d('fire_03'),x,y,r.randrange(360),1.0); m.l(x,y,2.8,'ff8a30',1.0)
        m.o(d('fire_06'),34.6,5.7,0,.6)
    return m
if __name__=='__main__': hall('3 Apartment Hallway').write()
