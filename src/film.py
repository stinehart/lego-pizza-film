"""The film: every shot, posed frame by frame at 12 fps like stop-motion.
usage: film.py [--shots a,b] [--still] [--out DIR]"""
import sys, os, time, argparse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from world import *
from bpy_extras.object_utils import world_to_camera_view as w2c
from PIL import Image, ImageFilter
FPS=12
bpy.ops.wm.read_factory_settings(use_empty=True)
for n,c,k in(('tyre','#111214',dict(rough=.55,coat=0)),('steel','#B9BDC0',dict(metal=1,rough=.2)),('goldm','#D9A520',dict(metal=1,rough=.2)),('grip','#202124',dict(rough=.5))): mat(n,c,**k)
cam=setup_render(1280,720,8); sc=bpy.context.scene; cy=sc.cycles
cy.adaptive_min_samples=4; cy.max_bounces=3; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.use_fast_gi=True; cy.fast_gi_method='REPLACE'; cy.ao_bounces_render=1; cy.denoising_quality='FAST'; cy.denoising_prefilter='FAST'
S=build_set(); lights(S); sc.world.light_settings.distance=4
bob=make_bob(); amy=make_amy(); mar=make_martin(); bike=Bike(); pbox=pizza_box(); keys,keyl=keys_prop(); bill=bills(7); coin=coins(8); shp=shades_prop(); ufos=[ufo(i) for i in range(4)]
def B1(name,t,m): b=Batch(name); b.add(t,m); return b.build()
puffs=[B1('puff',tcyl(.42,.42,16,.06),mat('white')) for i in range(16)]
ball=B1('ball',tlathe([(.02,-.2),(.14,-.14),(.2,0),(.14,.14),(.02,.2)],16),mat('fire','#FF7A10',emit=30)); trail=[B1('tr',tcyl(.1,.12,10,.02),mat('fire2','#FF5A08',emit=10)) for i in range(10)]
tag=B1('tag',tbox(.42,.08,.7,.04),mat('steel'))
# a loose hand for the radio close-up
harm=empty('harm'); 
_a=bob.arms[1].copy(); _h=bob.hands[1].copy(); link(_a); link(_h); _a.parent=harm; _a.location=(0,0,0); _h.parent=_a
def desc(o):
    out=[];st=[o]
    while st: q=st.pop(); out.append(q); st+=list(q.children)
    return out
def vis(o,v):
    for q in desc(o):
        if q.hide_render==v: q.hide_render=not v
DYN=[bob.root,amy.root,mar.root,bike.root,pbox,keys,shp,ball,tag,harm]+bill+coin+puffs+trail+ufos
def par(o,p,loc=(0,0,0),rot=(0,0,0)): o.parent=p; o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]
def show(*o):
    for q in o: vis(q.root if hasattr(q,'root') else q,True)
    if bob in o: vis(bob.helmet,False); vis(bob.cig,False); vis(bob.shades,False)
    if amy in o: vis(amy.jaw,False)
fill=S.warmfill
def setfill(e,loc=(0,0,0),tgt=(0,0,0),col=(1,.85,.7),size=3):
    fill.data.energy=e; fill.data.color=col; fill.data.size=size; fill.location=loc; fill.rotation_euler=(Vector(loc)-Vector(tgt)).to_track_quat('Z','Y').to_euler()
def reset():
    for o in DYN: vis(o,False)
    for f in(bob,mar,amy): f.pose(); f.at(0,0); f.root.parent=None
    for o in(pbox,keys,shp,harm): o.parent=None; o.scale=(1,1,1); o.rotation_euler=(0,0,0)
    eyes(0); amy.neck.scale=(1,1,1); amy.neck.location=(0,0,1.74); bob.body.scale=(1,1,1); amy.jaw.location=(0,0,0)
    par(amy.hair,amy.neck); bob.face('smirk'); mar.face('neutral'); par(bob.helmet,bob.neck); bob.helmet.scale=(1,1,1); par(bob.shades,bob.neck,(0,0,.56)); par(bob.cig,bob.neck,(.17,-.66,.3))
    bike.at(*BK,z=G); bike.wiggle(0,0); bike.radio('r4'); S.door.rotation_euler=(0,0,0); setfill(0); S.dusk(.12)
    S.bg.inputs[1].default_value=.8
    for i,c in enumerate(S.curt): c.scale=(1,1,1); c.location.x=-6.6+(-.05,.05)[i]
    S.hall.data.energy=220
G=.12                  # height of path / drive tiles
PX,PY,PZ,PR=-3.9,-5.1,.2,14   # where the pizza lands, up on the grass studs
BK=(9.8,-4.6,204,-7)   # parked bike
ease=lambda t:t*t*(3-2*t)
cl=lambda t,a=0,b=1:max(a,min(b,t))
def seg(t,a,b): return cl((t-a)/(b-a))
sin=lambda x:math.sin(x)
def walk(f,ph,A=32,arm=22,limp=0,carry=False,run=False):
    s=sin(ph); l=A*s; r=-A*s*(1-limp*.45)
    kw=dict(ll=l,lr=r,twist=-6*s,hr=0)
    if not carry: kw.update(al=-arm*s,ar=arm*s)
    f.pose(**kw); f.root.location.z+= .10*abs(math.cos(ph)); f.body.rotation_euler[1]=math.radians((limp*7 if s<0 else -1.5)*abs(s)); return kw
def carrybox(f,drop=0):
    f.arms[0].rotation_euler=(-math.radians(52),0,0); f.arms[1].rotation_euler=(-math.radians(52),0,0)
def boxon(f): par(pbox,f.torso,(0,-2.4,.6),(0,0,0)); 
def riding():
    bob.root.parent=bike.tilt; bob.root.location=(0,.62,.82); bob.root.rotation_euler=(0,0,0); bob.body.rotation_euler=(0,0,0)
    bob.pose(ll=58,lr=58,al=52,ar=52,bend=20,hp=-14); bob.legs[0].rotation_euler[1]=math.radians(10); bob.legs[1].rotation_euler[1]=math.radians(-10)
    vis(bob.helmet,True); vis(bob.hair,False); vis(bob.shades,True)
SHOTS={}; ORDER=[]
def shot(name,dur,movers=None,full=False,pad=26,zoom=(1,1,.5,.5)):
    def deco(cls): SHOTS[name]=dict(n=int(round(dur*FPS)),mk=cls,mov=movers,full=full,pad=pad,zoom=zoom,dur=dur); ORDER.append(name); return cls
    return deco
# ---------------------------------------------------------------- opening logo
LOGO=[]
def build_logo():
    pat={'7':['11111','00001','00010','00100','01000','01000','01000'],'2':['01110','10001','00001','00110','01000','10000','11111'],'1':['00100','01100','00100','00100','00100','00100','01110']}
    ox,oy=0,600; k=0; cols=dict(zip('721',('red','yellow','blue')))
    for d,ch in enumerate('721'):
        for r,row in enumerate(pat[ch]):
            for c,v in enumerate(row):
                if v=='1':
                    b=Batch('lb'); b.box((.97,.9,.97),(0,0,0),mat(cols[ch]),bev=.05); b.add(tstud(20),mat(cols[ch]),(0,-.45,0),rx(90)); o=b.build()
                    LOGO.append((o,(ox-8.5+d*6+c+.5,oy,8.6-r)))
    b=Batch('lfl'); b.box((90,60,.4),(ox,oy+10,-.2),mat('floorb','#050507',rough=.12),bev=0); fl=b.build()
    im=Image.new('RGB',(1536,192),'#0a0a0c'); from PIL import ImageDraw,ImageFont; d=ImageDraw.Draw(im); f=ImageFont.truetype(ROOT+'/assets/Bungee-Regular.ttf',150)
    for i,ch in enumerate('STUDIOS'): d.text((110+i*219,96),ch,font=f,fill='#EFEFEA',anchor='mm')
    im.save(TEX+'studios.png'); st=plane_img('stud',17,2.125,mat('studiosm',tex=TEX+'studios.png',emit=.9),None,(ox,oy-1.0,1.15)); b=Batch('lb2'); b.box((17.3,.8,2.3),(ox,oy-.55,1.15),mat('black')); 
    extra=[fl,st,b.build()]; ls=[]
    for nm,e,c,loc,t in(('L1',2600,(1,.8,.6),(-10,588,14),(0,600,5)),('L2',5200,(1,.35,.12),(9,612,12),(0,600,4)),('L3',4200,(.2,.45,1),(-10,612,10),(0,600,4)),('L4',0,(1,1,1),(-20,592,7),(0,600,5))):
        l=D.lights.new(nm,'AREA'); l.energy=e; l.color=c; l.size=4; o=link(D.objects.new(nm,l)); o.location=loc; o.rotation_euler=(Vector(loc)-Vector(t)).to_track_quat('Z','Y').to_euler(); o.hide_render=True; ls.append(o)
    for o in extra+[o for o,_ in LOGO]: o.hide_render=True
    return extra,ls
LX,LL=build_logo()
@shot('00_logo',5.5,full=False,pad=60)
def s00():
    S.bg.inputs[1].default_value=0; S.key.data.energy=0; random.seed(2); order=sorted(range(len(LOGO)),key=lambda i:LOGO[i][1][2]+random.random()*2.2)
    for o in LX+LL+[o for o,_ in LOGO]: o.hide_render=False
    LL[3].hide_render=True
    aim(cam,(0,574,5.2),(0,600,4.7),44,blur=.2); N=len(LOGO)
    def up(t,i):
        for k,q in enumerate(order):
            o,p=LOGO[q]; a=cl((t-.15-k/N*2.6)/.42); h=(1-a)**2; o.location=(p[0]+h*4*sin(q),p[1]-h*6,p[2]+h*11); o.rotation_euler=(h*4,h*3*sin(q),h*2)
            if a>=1: o.location=p; o.rotation_euler=(0,0,0)
    return up,[o for o,_ in LOGO]
# ---------------------------------------------------------------- scene 1
@shot('01_wide',4,zoom=(1,1.10,.55,.55))
def s01():
    show(amy); aim(cam,(-15,-30,5.5),(3,2,6.6),30,blur=.05); vis(amy.root,False)
    return (lambda t,i:None),[]
@shot('02_radio',6.5,pad=16)
def s02():
    show(bike,harm); par(harm,bike.dash,(-1.05,1.3,.75)); harm.rotation_euler=(0,0,0); bike.at(-22,-18,90)
    M=bike.dash.matrix_world; bpy.context.view_layer.update(); M=bike.dash.matrix_world
    p=M@Vector((.2,2.15,.85)); q=M@Vector((0,-.05,.58)); aim(cam,p,q,27,focus=M@Vector((0,-.05,.3)),blur=.035); L=M@Vector((.7,2.2,1.9)); setfill(26,L,q,size=.6); S.dusk(.25)
    st=[(0,'r0'),(1.5,'r1'),(2.8,'r2'),(3.8,'r3'),(4.6,'r4')]
    def up(t,i):
        k=[s for a,s in st if t>=a][-1]; bike.radio(k); tw=0
        for a,_ in st[1:]: tw+=ease(seg(t,a-.5,a))*70
        on=t<4.9; bike.knob.rotation_euler[1]=math.radians(tw); _a.rotation_euler=(math.radians(-52),math.radians(12*sin(tw/20)),0)
        harm.location=(-1.05,1.3+(0 if on else ease(seg(t,4.9,5.4))*1.5),.75+(0.02*(i%2) if on else -seg(t,4.9,5.4)*.6)); bike.wiggle(t,.12 if t<4.6 else 1.25)
        bike.tilt.location.z=.012*(i%2)
    return up,[bike.dash,harm]
@shot('03_arrive',4.5,pad=30)
def s03():
    show(bike,bob); riding(); aim(cam,(11.2,2.2,1.2),(7.2,-12.5,3.9),21,focus=8,blur=.12); setfill(500,(12,2,8),(9,-5,2),size=4); P=[(-34,-18.5,90),(-8,-18.5,90),(3.5,-17.5,100),(8.6,-13,150),(10.0,-8,196),(9.8,-4.9,238),(9.8,-4.6,204)]; T=[0,1.0,1.45,1.9,2.25,2.6,3.0]
    random.seed(4); off=[(random.uniform(-1.6,1.6),random.uniform(-1,1.2),random.uniform(.2,1.8)) for _ in puffs]
    def up(t,i):
        k=0
        while k<len(T)-2 and t>T[k+1]: k+=1
        a=cl((t-T[k])/(T[k+1]-T[k])); p=[lerp(P[k][j],P[k+1][j],a) for j in range(3)]
        roll=(0 if t<1.2 else 16*seg(t,1.2,1.6) if t<2 else lerp(16,-20,seg(t,2,2.5)) if t<2.6 else lerp(-20,-7,seg(t,2.6,3)))
        bike.at(p[0],p[1],p[2],roll,pitch=(5*sin(math.pi*seg(t,2.6,3.05))),z=-.4*(1-seg(t,1.6,1.9))+G*seg(t,1.9,2.1)+.03*(i%2),spin=t*9 if t<2.6 else 0); bike.wiggle(t,1.3)
        bob.torso.rotation_euler[0]=math.radians(20-22*sin(math.pi*seg(t,2.5,3.1))); bob.neck.rotation_euler[2]=math.radians(-30*ease(seg(t,3.3,3.8)))
        for j,q in enumerate(puffs):
            b=t-2.0-j*.05; on=0<b<1.5; vis(q,on)
            if on: q.location=(lerp(9.4,10.4,j/16)+off[j][0]*(b+.4),-7.6+j*.18+off[j][1]*b,off[j][2]*b*.9+.2); s=max(.05,min(1.2,b*4)*(1-b/1.5)); q.scale=(s,s,s); q.rotation_euler=(j,j*2,0)
    return up,[bike.root]+puffs
@shot('04_boot',2.6,zoom=(1,1.05,.5,.6))
def s04():
    show(bike,bob); aim(cam,(5.6,-8.9,.75),(8.3,-4.7,1.15),42,focus=(8.0,-5.4,.6),blur=.2)
    def up(t,i):
        a=ease(seg(t,.35,.75)); bob.at(8.0,-5.4,-25,z=G+1.5*(1-a)+(.1 if 0.75<=t<.84 else 0)); bob.pose(ll=lerp(50,0,a),lr=lerp(20,0,a)); 
        if t>1.7: bob.pose(ll=14*sin(math.pi*seg(t,1.7,2.1)))
        bike.wiggle(t,1.2*(1-seg(t,.6,1.2)))
    return up,[bob.root,bike.dash]
def helmet_on_bar(): par(bob.helmet,bike.tilt,(0,2.35,4.42),(0,0,14)); vis(bob.helmet,True)
@shot('05_shades',6,zoom=(1,1.12,.52,.38))
def s05():
    show(bike,bob); helmet_on_bar(); vis(bob.cig,True); vis(bob.shades,True); bob.at(7.6,-6.2,-18,z=G); aim(cam,(5.2,-13.4,3.95),(7.7,-6.2,4.1),51,blur=.22); setfill(260,(2,-13,6),(7.6,-6,3.5))
    # hand carries the shades from t=1.1
    def up(t,i):
        a=ease(seg(t,.5,1.1)); b=ease(seg(t,1.5,2.3)); c=ease(seg(t,3.3,3.8)); d=seg(t,4.5,4.67)
        ar=lerp(0,142,a)-lerp(0,132,b)+lerp(0,128,c)-lerp(0,60,d)
        al=8*sin(t*3)
        bob.pose(ar=ar,al=al,aro=lerp(0,20,a)*(1-b)+16*c*(1-d),hy=lerp(0,-16,ease(seg(t,2.6,3.1)))+lerp(0,30,ease(seg(t,4.4,4.7))),hp=-5*sin(math.pi*seg(t,1.3,2.2)),bend=-4*a+3*d)
        if t<1.45: par(bob.shades,bob.neck,(0,0,.56))
        else: par(bob.shades,bob.hands[1],(-.3,.1,.55),(90,0,40))
        if t<4.0: par(bob.cig,bob.neck,(.17,-.66,.3))
        elif t<4.6: par(bob.cig,bob.hands[1],(0,0,.5),(0,0,180))
        else: vis(bob.cig,False)
        bob.face('blink' if t<2.4 or 2.9<t<3.05 or 5.3<t<5.42 else 'smirk')
        k=t-4.58; on=0<k<.5; vis(ball,on)
        if on: ball.location=(8.4+k*14,-7.6-k*4,4.2+k*5); ball.scale=(1,1,1)
        for j,q in enumerate(trail):
            kk=k-j*.03; o2=0<kk and k<.7; vis(q,o2)
            if o2: q.location=(8.4+kk*14,-7.6-kk*4,4.2+kk*5); s=1-j*.09; q.scale=(s,s,s)
        bike.wiggle(t,.5)
    return up,[bob.root,bob.shades,bike.dash,ball]+trail
@shot('06_flick',2.6,pad=40)
def s06():
    show(bike,bob); helmet_on_bar(); aim(cam,(2.6,-3.6,3.1),(22,-26,5.2),28,blur=.08,focus=9); S.dusk(.3); bob.at(7.6,-6.2,60,z=G); bob.pose(ar=78,al=-5)
    a=Vector((8.8,-7.2,4)); b=Vector((66,-54,17))
    pos=lambda k:a.lerp(b,k)+Vector((0,0,9*4*k*(1-k)*.6))
    def up(t,i):
        k=ease(seg(t,.1,1.5)); on=.1<t<1.5; vis(ball,on); s=1.3+k*2.5
        if on: ball.location=pos(k); ball.scale=(s,s,s)
        if 1.5<=t<2.0: vis(ball,True); ball.location=pos(1); e=(3,9,16,12,6,2)[min(5,int((t-1.5)*12))]; ball.scale=(e,e,e)
        for j,q in enumerate(trail):
            kk=k-(j+1)*.022; o2=kk>0 and on; vis(q,o2)
            if o2: q.location=pos(kk); z=s*(1-j*.09); q.scale=(z,z,z)
        if t>1.6: bob.pose(ar=78*(1-seg(t,2,2.4)),al=-5,hp=-4)
    return up,[bob.root,ball]+trail
@shot('07_peek',3.4,zoom=(1.02,1.12,.5,.5))
def s07():
    show(mar); aim(cam,(-7.6,-3.2,4.0),(-6.6,8,4.25),50,focus=11.5,blur=.12); setfill(120,(-8,2,5),(-6.6,8.5,4))
    def up(t,i):
        a=ease(seg(t,.4,.9))*(1-ease(seg(t,2.95,3.15)))
        for sx,c in zip((-1,1),S.curt): c.scale=(1-.52*a,1,1); c.location.x=-6.6+sx*(.05+1.15*a)
        mar.at(-6.6,9.1,0,z=lerp(-.9,.42,ease(seg(t,.55,1.0)))); mar.face('neutral' if t<1.3 else 'left' if t<1.9 else 'right' if t<2.4 else 'puzzled'); mar.pose(hy=0 if t<1.3 else -14 if t<1.9 else 14 if t<2.4 else 0)
    return up,[mar.root]+S.curt
@shot('08_money',5,zoom=(1,1.08,.5,.55))
def s08():
    show(mar,*bill[:6]); vis(coin[0],True); vis(coin[1],True); vis(coin[2],True); ox,oy=S.room; aim(cam,(ox-1.7,oy-2.4,2.6),(ox+.1,oy+4,1.35),46,focus=(ox,oy+3.7,.5),blur=.12)
    S.key.data.energy=0; S.bg.inputs[1].default_value=.25; mar.at(ox,oy+5.9,0,z=-2.0)
    for j in range(3): coin[j].location=(ox-1.5+.42*j,oy+3.0+.25*(j%2),.09)
    def up(t,i):
        n=t/.75; k=int(n); f=n-k
        mar.pose(bend=16,hp=10,ar=62+20*sin(f*math.pi) if k<6 else 62,al=66,aro=18-26*f if k<6 else 0,hr=-8*seg(t,4.4,4.7)); mar.face('count' if f<.5 and k<6 else 'count2'); 
        if t>4.4: mar.face('puzzled')
        random.seed(3)
        for j,o in enumerate(bill[:6]):
            r=random.uniform(-14,14); 
            if j<k: o.location=(ox+.72+random.uniform(-.08,.08),oy+3.7,.09+j*.062); o.rotation_euler=(0,0,math.radians(r))
            elif j==k: o.location=(ox+lerp(-.8,.72,f),oy+3.7,.1+(5-j)*.062*(1-f)+j*.062*f+1.0*sin(f*math.pi)); o.rotation_euler=(0,.5*sin(f*6.28),math.radians(r*f))
            else: o.location=(ox-.8,oy+3.7,.09+(5-j)*.062); o.rotation_euler=(0,0,math.radians(-r*.5))
    return up,[mar.root]+bill[:6]
@shot('09_keys',2.6)
def s09():
    show(bob,bike,keys); helmet_on_bar(); par(keys,bob.hands[1],(0,0,.42)); bob.at(6.6,-6.0,-35,z=G); aim(cam,(4.0,-10.6,2.35),(6.65,-6.9,2.05),66,focus=(7.0,-7.3,2.1),blur=.17); keys.rotation_mode='XYZ'
    def up(t,i):
        w=t*13; bob.pose(ar=34+7*sin(w),al=6,hy=10); keys.rotation_euler=(math.radians(215+40*sin(w)),0,.3*sin(w*1.3))
        for j,k in enumerate(keyl): k.rotation_euler=(.5*sin(w+j*1.4),.55*sin(w*.9+j*2.1),0)
    return up,[bob.root]
@shot('10_walk',4)
def s10():
    show(bob,bike,pbox); helmet_on_bar(); aim(cam,(-.6,-16.5,2.7),(3.9,-4.4,2.9),38,focus=12.5,blur=.12)
    def up(t,i):
        x=lerp(7.4,.9,seg(t,.1,4)); bob.at(x,-4.4,-90+ -12,z=G if x>5.9 or x<2 else .03); walk(bob,t*7.4,30,limp=1,carry=True); carrybox(bob); boxon(bob); bob.face('smirk'); bike.wiggle(t,.5)
    return up,[bob.root,bike.dash]
@shot('11_feet',3.4,pad=34)
def s11():
    show(amy); aim(cam,(-4.2,-18.4,.5),(-5.0,-11,.8),64,focus=(-5,-11,.6),blur=.22); S.dusk(.3)
    def up(t,i): amy.at(lerp(-8.6,-1.8,t/3.4),-11,90); walk(amy,t*3.7+1,30); ponyt(t*3.7)
    return up,[amy.root]
def eyes(g):
    amy.glow.default_value=g; m=amy.lit if g>0 else amy.blank
    if amy.head.data.materials[0]!=m: amy.head.data.materials[0]=m
def ponyt(ph,A=1): amy.pony.rotation_euler=(A*(.05+.07*sin(ph*2)),.13*A*sin(ph+.6),.1*A*sin(ph+.2))
@shot('12_behind',5.5,zoom=(1,1.06,.5,.5))
def s12():
    show(amy,bike); helmet_on_bar(); vis(bob.helmet,True); aim(cam,(-19.0,-12.6,2.9),(-3,-10.6,2.75),44,focus=15,blur=.3); S.dusk(.3)
    def up(t,i): amy.at(lerp(-5.6,-2.2,t/5.5),-11,90); walk(amy,t*3.7,26,arm=20); amy.body.rotation_euler[1]=math.radians(3.5*sin(t*3.7)); ponyt(t*3.7,1.2)
    return up,[amy.root]
@shot('13_love',5,zoom=(1,1.22,.5,.34))
def s13():
    show(bob,pbox); bob.at(.4,-2.6,0,z=G); aim(cam,(-.6,-10.6,3.6),(.35,-2.6,3.95),50,blur=.2); setfill(420,(-4,-10,6),(.4,-2.6,3.4)); boxon(bob)
    def up(t,i):
        a=ease(seg(t,3.5,3.75)); bob.pose(hy=lerp(-30,24,ease(seg(t,.2,3.4))),hp=4*seg(t,1,3),bend=6*seg(t,.5,3)); bob.face('smirk' if t<.5 else 'blink' if t<.6 else 'love' if t<3.5 else 'shock'); carrybox(bob)
        for s_,arm in zip((-1,1),bob.arms): arm.rotation_euler[0]=-math.radians(52+10*a); arm.rotation_euler[1]=math.radians(-s_*22*a)
        if t<3.6: boxon(bob); pbox.rotation_euler[0]=math.radians(5*seg(t,1.5,3.5))
        else: k=t-3.6; par(pbox,None,(.4-.7*k,-5.0,G+2.4-1.5*k*k-.4*k),(8+12*k,-14*k,0))
        bob.root.scale=(1,1,1)
    return up,[bob.root,pbox]
@shot('14_drop',4.2,pad=30)
def s14():
    show(bob,pbox); bob.at(.4,-2.6,0,z=G); bob.pose(al=62,ar=62); bob.face('shock'); aim(cam,(-6.6,-11.6,1.25),(-2.3,-3.8,1.6),33,focus=(-3,-5,1),blur=.2)
    random.seed(8); O=[(random.uniform(-1.6,1.6),random.uniform(-1.4,1.),random.uniform(1,2.2)) for _ in puffs]
    def up(t,i):
        k=seg(t,0,2.7); z=lerp(3.9,PZ,k*k); a=(1-k)
        if k<1: par(pbox,None,(lerp(.1,PX,k),PY,z+1.3*sin(k*math.pi)*.35),(-26*a*1.0+10*sin(k*6)*a,34*a*sin(k*4+.5),lerp(-40,PR,k)))
        else:
            b=t-2.7; h=.55*abs(sin(b*5.2))*max(0,1-b/.95) if b<1.2 else 0; par(pbox,None,(PX,PY,PZ+h),(7*h*sin(b*9),9*h,PR))
        for j,q in enumerate(puffs):
            b=t-2.7; on=0<=b<.9; vis(q,on)
            if on: q.location=(PX+1.35*O[j][0]*(1+b*1.3),PY+1.35*O[j][1]*(1+b*1.3),.15+O[j][2]*b*(1-b)); s=.55*(1-b/.9)+.02; q.scale=(s,s,s)
    return up,[pbox]+puffs
# ---------------------------------------------------------------- scene 2
def door(a): S.door.rotation_euler=(0,0,math.radians(a))
def ground_box(): vis(pbox,True); par(pbox,None,(PX,PY,PZ),(0,0,PR))
@shot('15_door',3.2,zoom=(1,1.08,.5,.45))
def s15():
    show(mar); aim(cam,(1.5,-3.6,2.5),(0,7.2,3.35),42,focus=11,blur=.12); setfill(160,(3,-1,6),(0,7,3))
    def up(t,i): door(100*ease(seg(t,.35,1.1))); y=lerp(9.4,6.9,ease(seg(t,.7,1.6))); mar.at(0,y,0,z=.24); (walk(mar,t*10,20) if .7<t<1.6 else mar.pose(hy=18*sin(seg(t,2.0,3.0)*6.28),al=6,ar=6)); mar.face('neutral' if t<1.8 else 'puzzled')
    return up,[mar.root,S.door]
@shot('16_pov',4)
def s16():
    show(bob,amy,bike); helmet_on_bar(); ground_box(); door(100); aim(cam,(-.9,8.0,3.7),(3.2,-9,1.3),30,focus=15,blur=.1); amy.at(9,-11,90)
    def up(t,i): bob.at(lerp(.7,2.8,t/4),lerp(-3.8,-9.6,t/4),lerp(6,24,t/4),z=G if t<3.4 else 0); walk(bob,t*8,30,limp=1); bob.neck.rotation_euler[2]=math.radians(25); amy.at(lerp(4.4,8.5,t/4),-11,90); walk(amy,t*5,26); ponyt(t*5); bike.wiggle(t,.5)
    return up,[bob.root,amy.root,bike.dash]
@shot('17_whoa',1.8,zoom=(1.0,1.1,.5,.4))
def s17():
    show(mar); door(100); mar.at(0,6.7,0,z=.24); aim(cam,(-1.4,-1.0,3.2),(0,6.7,3.75),54,blur=.15); setfill(140,(-3,-1,6),(0,7,3.4))
    def up(t,i): a=ease(seg(t,.2,.4)); mar.face('puzzled' if t<.25 else 'whoa' if t<1.2 else 'puzzled'); mar.pose(al=70*a,ar=20*a,hp=-6*a,bend=-5*a,hr=8*seg(t,1.2,1.4))
    return up,[mar.root]
@shot('18_dash',2.2,pad=34)
def s18():
    show(bob,amy,bike); helmet_on_bar(); aim(cam,(4.4,-21.5,2.3),(5.0,-9,2.6),40,focus=11.5,blur=.12)
    def up(t,i):
        k=seg(t,.25,1.35); x=lerp(-3.4,4.9,k); bob.at(x,-11,90,lean=0 if k in(0,1) else 14); amy.at(lerp(7.6,8.5,seg(t,0,1.3)),-11,90)
        (walk(amy,t*5,26) if t<1.3 else amy.pose()); ponyt(t*5,1-.8*seg(t,1.3,2))
        if 0<k<1: walk(bob,t*34,62,arm=60)
        elif k==1: bob.pose(ll=10*(1-seg(t,1.4,1.7)),lr=-24*(1-seg(t,1.4,1.7)),bend=-14*(1-seg(t,1.4,1.7)),al=30*seg(t,1.6,2)); 
        bob.face('love' if k<1 else 'smirk')
        for j,q in enumerate(puffs[:8]):
            b=t-.35-j*.1; on=0<b<.45; vis(q,on)
            if on: q.location=(lerp(-3.4,4.9,seg(.35+j*.1,.25,1.35))-.5,-11+.4*sin(j*3),.25+b); s=.6*(1-b/.45); q.scale=(s,s,s)
    return up,[bob.root,amy.root]+puffs[:8]
# ---------------------------------------------------------------- scene 3
AX,BX,YY=8.5,5.0,-11
@shot('19_heybaby',5,zoom=(1,1.12,.42,.42))
def s19():
    show(bob,amy); aim(cam,(10.4,-15.4,4.1),(5.75,-10.8,3.85),50,focus=(5.1,-11,3.8),blur=.2); setfill(520,(8.6,-16.5,6.5),(5,-11,3.5)); amy.at(AX,YY,90)
    def up(t,i):
        a=ease(seg(t,.3,.8)); talk=1.55<t<2.6; bob.at(BX,YY,90,roll=3*sin(seg(t,1.2,3)*6.28))
        bob.pose(al=lerp(5,25,a),ar=lerp(0,118,a)-70*ease(seg(t,2.7,3.1)),aro=14*a,bend=-7*a+12*ease(seg(t,1.4,1.7)),hr=8*a,hy=6*sin(t*2))
        bob.face('smirk' if t<1.0 else ('flirto' if talk and (i//2)%2==0 else 'flirt')); ponyt(t*2,.25)
    return up,[bob.root,amy.root]
@shot('20_turn',7,zoom=(1,1.16,.52,.36))
def s20():
    show(bob,amy,bike); helmet_on_bar(); aim(cam,(3.1,-13.3,3.5),(8.2,-10.9,3.8),37,roll=15,focus=(AX,YY,3.8),blur=.16); bob.at(BX-.2,YY+.55,82); bob.pose(al=25,ar=45,hr=8); bob.face('flirt'); setfill(150,(4,-15,7),(AX,YY,3.5)); S.dusk(.4)
    def up(t,i):
        k=ease(seg(t,.8,5.6)); yb=lerp(90,-84,ease(seg(t,1.2,5.4))); amy.at(AX,YY,yb); st=t*4.2; amy.pose(ll=7*sin(st) if .9<t<5.4 else 0,lr=-7*sin(st) if .9<t<5.4 else 0,hy=(lerp(90,-84,k)-yb)*.6,hr=-10*ease(seg(t,5.6,6.4))); ponyt(t*2,.35)
    return up,[amy.root]
@shot('21_falter',2.6,zoom=(1,1.1,.5,.4))
def s21():
    show(bob); bob.at(BX,YY,90); aim(cam,(9.6,-12.2,3.7),(5.0,-11,4.05),50,blur=.16); setfill(420,(8.6,-15.5,6.5),(5,-11,3.5)); S.dusk(.4)
    def up(t,i): a=seg(t,.7,.9); bob.face('flirt' if t<.7 else 'blink' if t<.8 or 1.7<t<1.8 else 'falter'); bob.pose(al=lerp(25,10,a),ar=lerp(45,20,a),hr=lerp(8,-6,a),bend=lerp(5,-5,a),hy=4*(i%2)*seg(t,1.8,2))
    return up,[bob.root]
@shot('22_spin',7,zoom=(1,1.2,.5,.42))
def s22():
    show(amy); amy.at(AX,YY,-86); aim(cam,(4.2,-12.0,3.3),(AX,YY,4.05),46,roll=-12,blur=.16); setfill(110,(5,-15,7),(AX,YY,3.8)); S.dusk(.55); K=[(0,0),(.5,0),(1.1,35),(1.4,35),(2.2,110),(2.35,96),(2.6,110),(3.4,205),(3.6,205),(4.0,262),(4.1,250),(4.9,360),(7,360)]
    def up(t,i):
        for (a,x),(b,y) in zip(K,K[1:]):
            if a<=t<=b: h=lerp(x,y,ease((t-a)/(b-a)))
        j=(1.5 if i%2 else -1.5)*(1 if .5<t<4.9 else 0); amy.pose(hy=h,hr=-4*sin(math.radians(h))+j,hp=j*.6); 
        g=0 if t<5.25 else (1.2,0,1.8,0,0,2)[int((t-5.25)*12)] if t<5.74 else 2+.25*sin(t*20); eyes(g); ponyt(t*3,.3)
    return up,[amy.root]
@shot('23_sees',1.8,zoom=(1,1.16,.5,.38))
def s23():
    show(mar); door(100); mar.at(0,6.2,0,z=.24); aim(cam,(1.6,-.8,3.3),(0,6.2,3.9),50,blur=.15); setfill(150,(4,-1,6),(0,6.5,3.4),col=(1,.5,.35)); S.dusk(.55)
    def up(t,i): a=ease(seg(t,.4,.6)); s=(3 if i%2 else -3)*a; mar.face('puzzled' if t<.4 else 'terror'); mar.pose(al=130*a,ar=130*a,alo=-10,aro=-10,hy=s,bend=-6*a)
    return up,[mar.root]
def jaws(sc,up,lo,fwd=0,z=0):
    amy.neck.scale=(sc,)*3; amy.up.rotation_euler=(-math.radians(up),0,0); amy.lo.rotation_euler=(math.radians(lo),0,0); amy.neck.location=(0,-fwd,1.74+z)
@shot('24_gobble',2.8,pad=40)
def s24():
    show(bob,amy,bike,mar); helmet_on_bar(); door(100); ground_box(); mar.at(0,6.2,0,z=.24); mar.face('terror'); mar.pose(al=130,ar=130); vis(amy.head,False); vis(amy.jaw,True); par(amy.hair,amy.up,(0,-.5,-.5)); aim(cam,(-.6,-21.5,2.6),(6.9,-10.6,4.3),36,focus=11.8,blur=.12); S.dusk(.55)
    F={0:(1,0,0,0,0),6:(1,0,0,0,0),7:(1.1,4,2,-.25,0),9:(1.15,6,3,-.35,-.1),10:(1.9,48,30,.4,.4),11:(2.7,70,44,1.0,.6),12:(3.1,74,48,1.7,.5),13:(3.2,66,46,2.6,.0),14:(3.2,24,16,3.0,-.3),15:(3.2,0,0,2.8,-.3),17:(3.1,6,3,2.0,.1),18:(2.9,0,0,1.6,.3),20:(2.5,7,4,1.0,.4),21:(2.3,0,0,.7,.4),24:(1.6,0,0,.25,.1),26:(1.12,0,0,0,0),27:(.94,0,0,0,0),28:(1,0,0,0,0)}
    ks=sorted(F)
    def up(t,i):
        a=max(k for k in ks if k<=i); b=min([k for k in ks if k>=i] or [28]); v=F[a] if a==b else [lerp(p,q,(i-a)/(b-a)) for p,q in zip(F[a],F[b])]
        amy.at(AX,YY,-90); f=v[3]; amy.pose(bend=max(0,f)*13,al=-20*f,ar=-20*f,hp=-max(0,f)*13); jaws(v[0],v[1],v[2],max(0,f)*.62,v[4]); ponyt(i,.4); amy.pony.rotation_euler[0]+=math.radians(v[1]*.85)
        bob.at(BX+(.0 if i<10 else -.12),YY,90,lean=-8*seg(i,9,11)); bob.face('falter' if i<8 else 'terror'); bob.pose(al=0 if i<9 else 150,ar=0 if i<9 else 150,hy=4*(i%2))
        vis(amy.framing,not 10<=i<24)
        if i in(11,12,13): e=(i-10)/3; bob.root.location=(BX+.9*e,YY,.7*e); bob.root.scale=(1-.16*e,)*3
        else: bob.root.scale=(1,1,1)
        vis(bob.root,i<14); 
        if i<14: vis(bob.cig,False); vis(bob.shades,False)
        vis(bob.helmet,True)
        if i>=16: mar.at(lerp(0,-9,(i-16)/16),5.6,-90,z=.1); walk(mar,i*2.4,55); mar.arms[0].rotation_euler[0]=mar.arms[1].rotation_euler[0]=-math.radians(150)
        vis(mar.root,i<32); bike.wiggle(t,.5)
        # last frames: back to the ordinary blank head
    return up,[bob.root,amy.root,mar.root,bike.dash]
@shot('25_blank',3.4,zoom=(1,1.05,.5,.4))
def s25():
    show(amy,tag); amy.at(AX,YY,-78); aim(cam,(3.6,-13.0,3.5),(AX,YY,3.95),46,blur=.15); setfill(130,(5,-15,7),(AX,YY,3.8)); S.dusk(.5)
    def up(t,i):
        eyes(2 if t<.5 else (0,1.8,0,0,1.2,0,.6,0)[int((t-.5)*12)] if t<1.1 else 0)
        b=1.5<t<1.75; amy.pose(hp=-10 if b else 0,hr=0 if t<2.5 else 9*sin(math.pi*seg(t,2.5,3.2)),bend=-5 if b else 0,ar=95*ease(seg(t,1.75,2.0))*(1-ease(seg(t,2.4,2.7))),aro=22*seg(t,1.75,2.0)); amy.neck.scale=(1.06,1.06,.95) if b else (1,1,1)
        k=t-1.6; vis(tag,k>0)
        if k>0: tag.location=(AX-.75-k*1.5,YY-.35-.3*k,3.9+1.2*k-4.6*k*k); tag.rotation_euler=(k*9,k*7,0)
        ponyt(t*2,.25)
    return up,[amy.root,tag]
@shot('26_stroll',4.5,zoom=(1,1,.5,.5))
def s26():
    show(amy,bike); helmet_on_bar(); ground_box(); door(100); aim(cam,(2.4,-13.2,2.7),(15,-10.4,3.2),36,focus=9,blur=.14); S.dusk(.55)
    def up(t,i): amy.at(lerp(11.0,17.6,t/4.5),YY,90); walk(amy,t*5.2,27,arm=22); ponyt(t*5.2,1.2); bike.wiggle(t,.5)
    return up,[amy.root,bike.dash]
# ---------------------------------------------------------------- scene 4
def cam27(): aim(cam,(1.0,-13.2,2.6),(-1.7,3,2.0),30,focus=(0,2,2),blur=.1); S.dusk(.65); setfill(260,(4,-9,8),(0,2,2))
@shot('27_return',5.4,pad=30)
def s27():
    show(mar); ground_box(); door(100); cam27()
    def up(t,i):
        if t<1.5: mar.at(lerp(-11,0,t/1.5),4.6,90,z=G,lean=8); walk(mar,t*24,52,arm=50); mar.face('terror')
        elif t<1.7: mar.at(0,4.7,150,z=G); mar.pose(bend=8); mar.face('terror')
        elif t<2.6: mar.at(0,4.7,180,z=G,lean=0); mar.pose(bend=6*abs(sin(t*9)),al=5,ar=5); mar.face('pant')
        elif t<3.7: a=ease(seg(t,2.6,2.9)); mar.at(0,4.7,180-180*a if t<2.9 else -27*ease(seg(t,2.9,3.1)),z=G); mar.pose(hp=10,bend=5*abs(sin(t*9)),hy=0 if t<3.2 else (-26 if t<3.4 else 26 if t<3.6 else 0)); mar.face('pant' if t<3.2 else 'left' if t<3.4 else 'right' if t<3.6 else 'whoa')
        else: k=seg(t,3.7,4.8); mar.at(lerp(0,PX,k),lerp(4.7,PY+2.4,k),-27 if k<1 else 0,z=G,lean=10*(k<1)); (walk(mar,t*24,50,arm=45) if k<1 else mar.pose(bend=34*ease(seg(t,4.8,5.1)),al=52,ar=52,hp=-10)); mar.face('pant')
    return up,[mar.root]
@shot('28_grab',4.6,pad=34)
def s28():
    show(mar,*bill[:6],*coin); aim(cam,(-7.4,-12.2,2.1),(-2.9,-1.6,2.5),30,focus=(-3.9,-3,2),blur=.1); door(100); S.dusk(.65); setfill(260,(-7,-10,8),(-3.5,-2,2)); random.seed(6); vis(pbox,True)
    V=[(random.uniform(1.0,3.4),random.uniform(-2.0,.6),random.uniform(2.5,5.2),random.uniform(-9,9)) for _ in range(14)]
    def up(t,i):
        g=ease(seg(t,.35,.8))
        if t<2.4:
            mar.at(PX,PY+2.4,0,z=G); th=seg(t,1.2,1.5); mar.pose(bend=34*(1-g),al=52,ar=52+70*sin(math.pi*seg(t,1.0,1.7)),hp=-10*(1-g),hy=0 if t<1.8 else -20); mar.face('pant' if t<1.1 or t>1.7 else 'whoa')
        elif t<2.6: mar.at(PX,PY+2.4,90,z=G); mar.pose(al=52,ar=52)
        else: k=seg(t,2.6,3.6); mar.at(lerp(PX,0,min(1,k*1.35)),lerp(PY+2.4,8.6,k),160 if k<.74 else 180,z=G if k<.8 else .24,lean=10); walk(mar,t*24,50,carry=True); mar.arms[0].rotation_euler[0]=mar.arms[1].rotation_euler[0]=-math.radians(52); vis(mar.root,k<1)
        if t<.35: par(pbox,None,(PX,PY,PZ),(0,0,PR))
        elif t<.8: par(pbox,None,(PX,PY,lerp(PZ,2.0,g)),(0,0,PR*(1-g)))
        else: par(pbox,mar.torso,(0,-2.4,.45)); 
        if t>=3.6: vis(pbox,False)
        door(100-100*seg(t,3.75,3.95))
        for j,o in enumerate(bill[:6]+coin):
            k=t-1.32-j*.018; vis(o,k>0)
            if k>0:
                vx,vy,vz,w=V[j]; dr=9 if j>=6 else 4.5; T1=(vz+math.sqrt(vz*vz+4*(dr/2)*2.9))/dr; kk=min(k,T1); o.location=(PX+1.2+vx*kk*1.1,-4.0+vy*kk*1.0,3.0+vz*kk-dr/2*kk*kk+.05); f=(kk<T1); o.rotation_euler=(w*kk if f else 0,w*.7*kk if f else 0,w*kk)
    return up,[mar.root,pbox,S.door]+bill[:6]+coin
def fixcam():
    bpy.context.view_layer.update(); h=bike.htop.matrix_world.translation+Vector((0,0,.13)); d=Vector((1.75,-1.15,.42)); CP[0]=h+d; CP[1]=h+d*1.14; CT[0]=h.copy(); CT[1]=h+Vector((0,0,-.03)); setfill(20,h+Vector((1.6,-2.4,1.7)),h,size=.8); return h
def hulacam(k):
    """k 0..1: pull back, crane overhead, tilt up into the sunset"""
    P=[(0,(11.35,-7.0,4.35),(9.3,-5.75,3.95)),(.14,(11.6,-7.1,4.5),(9.3,-5.75,3.9)),(.42,(16.5,-9.5,12),(9.6,-5.2,2)),(.66,(17.5,-10.5,22),(8.0,-6.5,0)),(.86,(17,-11,25),(-40,-13,16)),(1,(15,-11.5,25.5),(-60,-13.5,25))]
    for (a,p,q),(b,r,s) in zip(P,P[1:]):
        if a<=k<=b: e=(k-a)/(b-a); return p,q,r,s,e
def smoothcam(k,ks,pts):
    # Catmull-Rom through key positions
    import bisect
    j=min(len(ks)-2,max(0,bisect.bisect_right(ks,k)-1)); e=(k-ks[j])/(ks[j+1]-ks[j])
    def m(i):
        if i==0 or i==len(ks)-1: return Vector((0,0,0))
        return (pts[i+1]-pts[i-1])/(ks[i+1]-ks[i-1])
    h=ks[j+1]-ks[j]; a,b=pts[j],pts[j+1]; e2=e*e;e3=e2*e
    return a*(2*e3-3*e2+1)+m(j)*h*(e3-2*e2+e)+b*(3*e2-2*e3)+m(j+1)*h*(e3-e2)
CK=[0,.12,.42,.66,.86,1]
CP=[Vector(p) for p in((10.95,-4.35,4.75),(11.15,-4.4,4.85),(16,-6,12),(18.5,-9.5,20),(19,-11.2,24),(17.5,-11.5,24.5))]
CT=[Vector(p) for p in((9.18,-3.25,4.3),(9.18,-3.25,4.27),(9.5,-4.4,1.5),(6.5,-6,0),(-30,-13,12),(-60,-13.5,24))]
def money_on_ground():
    random.seed(21)
    for j,o in enumerate(bill[:6]+coin): vis(o,True); o.location=(1.3+random.uniform(-1.5,1.8),-4.6+random.uniform(-1.6,1.2),G+.02+.01*j); o.rotation_euler=(0,0,random.uniform(0,6))
@shot('29_hula',6,pad=14)
def s29():
    show(bike); helmet_on_bar(); money_on_ground(); S.dusk(.8); fixcam(); aim(cam,CP[0],CT[0],50,blur=.05); setfill(22,(11.2,-5.4,6),(9.18,-3.25,4.2),size=.8); fixcam()
    def up(t,i): bike.wiggle(t,1.15); bike.tilt.location.z=.012*(i%2)
    return up,[bike.dash]
@shot('30_crane',14,full=True)
def s30():
    show(bike,*ufos); helmet_on_bar(); money_on_ground(); setfill(22,(11.2,-5.4,6),(9.18,-3.25,4.2),size=.8)
    for u in ufos: vis(u,False)
    h=fixcam(); A=D.objects.get('top') or link(D.objects.new('top',D.lights.new('top','AREA'))); A.location=(4,-18,42); A.data.size=16; A.data.color=(1,.55,.42); A.hide_render=False
    def up(t,i):
        k=ease(seg(t,.3,10.6)); k=k; S.dusk(lerp(.8,1,k)); p=smoothcam(k,CK,CP); q=smoothcam(k,CK,CT); aim(cam,p,q,lerp(50,30,ease(seg(t,1.5,8))),focus=lerp(2.3,80,ease(seg(t,1,8))),blur=lerp(.05,.1,seg(t,2,6)))
        A.data.energy=11000*ease(seg(t,1.2,3.5))*(1-ease(seg(t,7,9)))
        bike.wiggle(t,1.15); bike.tilt.location.z=.012*(i%2)
        for j,u in enumerate(ufos):
            a=(t-11.0-j*.42)/(1.5+.12*j); on=0<a<1.15; vis(u,on)
            if on: s=(2.2,1.7,2.8,1.9)[j]; u.scale=(s,s,s); d=(-46,-70,-34,-60)[j]; y0,y1=((-75,55),(70,-90),(-70,40),(80,-90))[j]; u.location=(d,lerp(y0,y1,a),(27,37,18,30)[j]+6*sin(a*4+j)); u.rotation_euler=(.35*(1 if y1>y0 else -1),.1,t*5)
    return up,None
for m in D.materials: m.cycles.emission_sampling='NONE'
mat('fire').cycles.emission_sampling='AUTO'
cy.use_light_tree=False
# ================================================================ renderer
def bound1(m,q):
    """screen rectangle of one mesh and of the shadow it throws"""
    xs=[];ys=[]
    for c in m.bound_box:
        w=m.matrix_world@Vector(c); pts=[w]
        if S.key.data.energy>0:
            g=w-q*(max(0,w.z)/q.z)
            if w.y<7 and g.y>7: g=w-q*((7-w.y)/(-q.y)); g=Vector((g.x,7,g.z))
            pts.append(g)
        for p in pts:
            v=w2c(sc,cam,p)
            if v.z<=.05: return (0,0,1,1)
            xs.append(v.x); ys.append(v.y)
    return min(xs),min(ys),max(xs),max(ys)
def state(objs):
    """every visible moving mesh: a pose key and its screen rectangle"""
    bpy.context.view_layer.update(); q=S.key.rotation_euler.to_quaternion()@Vector((0,0,1)); r={}
    for o in objs:
        for m in desc(o):
            if m.type=='MESH' and not m.hide_render:
                mt=m.data.materials[0].name; r[m.name]=((tuple(round(x,3) for row in m.matrix_world for x in row),mt,round(amy.glow.default_value,2) if mt=='amyhead_on' else 0),bound1(m,q))
    return r
def dirty(a,b):
    R=[]
    for n in set(a)|set(b):
        if n not in a: R.append(b[n][1])
        elif n not in b: R.append(a[n][1])
        elif a[n][0]!=b[n][0]: R+= [a[n][1],b[n][1]]
    if not R: return None
    return min(r[0] for r in R),min(r[1] for r in R),max(r[2] for r in R),max(r[3] for r in R)
def rend(path): sc.render.filepath=path; bpy.ops.render.render(write_still=True); return Image.open(path).convert('RGB')
PART=(0,1)
def run(name,out,only=None):
    s=SHOTS[name]; reset(); 
    for o in LX+LL+[o for o,_ in LOGO]: o.hide_render=True
    d=f'{out}/{name}'; os.makedirs(d,exist_ok=True); up,mov=s['mk'](); W,H=sc.render.resolution_x,sc.render.resolution_y; t0=time.time(); tmp=f'/tmp/r_{os.getpid()}.png'; sc.render.use_border=False
    frames=range(s['n']) if only is None else only
    if s['full'] or mov is None or only is not None:
        for i in frames:
            if i%PART[1]!=PART[0]: continue
            if only is None and os.path.exists(f'{d}/{i:04d}.jpg'): continue
            up(i/FPS,i); rend(tmp).save(f'{d}/{i:04d}.jpg',quality=95)
        print(name,len(frames),round(time.time()-t0,1),flush=True); return
    if len(os.listdir(d))>=s['n']: return
    up(0,0); hid=[o for m in mov for o in desc(m) if not o.hide_render]
    for o in hid: o.hide_render=True
    cur=rend(tmp); prev={}; area=0; cache={}; n=0
    for o in hid: o.hide_render=False
    for i in frames:
        up(i/FPS,i); st=state(mov); fn=f'{d}/{i:04d}.jpg'; key=hash(tuple(sorted((a,b[0]) for a,b in st.items())))
        if os.path.exists(fn): cur=Image.open(fn).convert('RGB'); prev=st; cache[key]=i; continue
        if key in cache: cur=Image.open(f'{d}/{cache[key]:04d}.jpg').convert('RGB'); cur.save(fn,quality=95); prev=st; continue
        b=dirty(prev,st); prev=st; cache[key]=i
        if b:      # re-render only the rectangle that changed since the last frame
            p=s['pad']; x0=max(0,int(b[0]*W)-p);x1=min(W,int(b[2]*W)+p);y0=max(0,int((1-b[3])*H)-p);y1=min(H,int((1-b[1])*H)+p)
            if x1-x0>8 and y1-y0>8:
                r=sc.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x0/W; r.border_max_x=x1/W; r.border_min_y=1-y1/H; r.border_max_y=1-y0/H
                c=rend(tmp); r.use_border=False; area+=(x1-x0)*(y1-y0)/W/H; n+=1
                if c.size!=(x1-x0,y1-y0): c=c.resize((x1-x0,y1-y0))
                if (x0,y0,x1,y1)==(0,0,W,H): cur=c
                else:
                    f=10; mk=Image.new('L',c.size,0); mk.paste(255,(f if x0>0 else 0,f if y0>0 else 0,c.width-(f if x1<W else 0),c.height-(f if y1<H else 0))); mk=mk.filter(ImageFilter.BoxBlur(f-2)); cur=cur.copy(); cur.paste(c,(x0,y0),mk)
        cur.save(fn,quality=95)
    print(name,s['n'],'rendered',n,'area',round(area/max(1,n),2),round(time.time()-t0,1),'s',flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--shots',default='');ap.add_argument('--still',default='');ap.add_argument('--out',default=ROOT+'/frames');ap.add_argument('--part',default='0/1');ap.add_argument('--res',type=int,default=1280);ap.add_argument('--threads',type=int,default=0); a=ap.parse_args()
    sc.render.resolution_x=a.res; sc.render.resolution_y=a.res*9//16
    PART=tuple(int(x) for x in a.part.split('/'))
    if a.threads: sc.render.threads_mode='FIXED'; sc.render.threads=a.threads
    if a.still:      # name:t1,t2;name:t
        for q in a.still.split(';'):
            n,ts=q.split(':'); n=[k for k in ORDER if k.startswith(n)][0]; run(n,a.out,[int(float(t)*FPS) for t in ts.split(',')])
    else:
        for n in ([k for k in ORDER if any(k.startswith(p) for p in a.shots.split(','))] if a.shots else ORDER): run(n,a.out)
    print('TOTAL',sum(s['dur'] for s in SHOTS.values()))
