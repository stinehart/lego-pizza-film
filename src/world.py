"""The cast, props, house and street."""
from lego import *
R90=math.pi/2
def rx(a): return Matrix.Rotation(math.radians(a),4,'X')
def ry(a): return Matrix.Rotation(math.radians(a),4,'Y')
def rz(a): return Matrix.Rotation(math.radians(a),4,'Z')
def lerp(a,b,t): return a+(b-a)*t
def ease_(t): return t*t*(3-2*t)
# ================= cast =================
def spikes(name,m,parent,seed):
    """thick leaf-shaped tufts in rings, like the moulded tousled hair in Stephen's photo"""
    random.seed(seed); b=Batch(name)
    for el,n in((.02,15),(.38,15),(.75,12),(1.1,8),(1.42,4)):
        for i in range(n):
            th=2*math.pi*(i+.5*random.random()+(el*7%1))/n-math.pi; e=el+random.uniform(-.08,.08)
            p=Vector((.66*math.cos(e)*math.sin(th),-.66*math.cos(e)*math.cos(th),.74+.6*math.sin(e)))
            if abs(th)<1.0 and p.z<1.1: continue
            front=abs(th)<1.0; o=Vector((math.sin(th),-math.cos(th),0)); up=.5+1.1*math.sin(e)
            d=(o*(.62 if not front else .5)+Vector((random.uniform(-.35,.35),random.uniform(-.2,.2),up if not front else 1.0))).normalized()
            if el<.1: d=(o*.28+Vector((random.uniform(-.2,.2),0,-.8))).normalized()
            elif el<.45: d=(o*.42+Vector((random.uniform(-.3,.3),random.uniform(-.2,.2),.75))).normalized()
            L=random.uniform(.5,.68)*(.75 if el<.1 else 1); q=d.to_track_quat('Z','Y').to_matrix()
            b.add(tlathe([(.13,-.18),(.2,.1),(.205,.32),(.15,.62),(.07,.86),(.012,1.)],10),m,p-d*.05,q,scale=(1.05,.72,L))
    return b.build(parent,ang=55)
def make_bob():
    f=Fig('bob','yellow','teal','tan',arms='teal',sleeve=.55,front=TEX+'bob_front.png',back=TEX+'bob_back.png',legfront=TEX+'bob_leg.png',feet='brown',
      faces={k:TEX+f'bob_{k}.png' for k in('smirk','blink','shock','love','flirt','flirto','falter','terror')})
    hk=mat('hairbrown','#8E4A22',rough=.24)
    f.hair=empty('bob_hair',f.neck)
    cap_hair('bh',hk,f.hair,lambda a,t:1.02-.0*a if a<.85 else lerp(1.02,.42,min(1,(a-.85)/.35)) if a<1.9 else .12,R=.68,top=1.3,amp=.02,thick=.05)
    spikes('bsp',hk,f.hair,7)
    # helmet (red, clear visor, like Stephen's rider)
    f.helmet=empty('bob_helmet',f.neck); red=mat('red')
    cap_hair('hel',red,f.helmet,lambda a,t:.86 if a<1.12 else lerp(.86,-.08,min(1,(a-1.12)/.12)),R=.82,top=1.5,amp=0,ridges=2,thick=.08)
    b=Batch('chin'); 
    for i in range(-14,15):
        a=i*.085; b.add(tbox(.12,.12,.34,.04),red,(.86*math.sin(a),-.86*math.cos(a),.02),a)
    b.build(f.helmet)
    v=[];F=[]; n=28
    for i in range(n+1):
        a=(i/n-.5)*2.5
        for z in(.16,.9): v.append((.93*math.sin(a),-.93*math.cos(a),z))
    F=[[2*i,2*i+2,2*i+3,2*i+1] for i in range(n)]
    me=D.meshes.new('visor');me.from_pydata(v,[],F);me.materials.append(mat('visor','#C8C4B4',trans=1,rough=.03));smooth(me);f.visor=link(D.objects.new('visor',me),f.helmet)
    s=f.visor.modifiers.new('s','SOLIDIFY');s.thickness=.03
    # sunglasses
    f.shades=empty('shades',f.neck,(0,0,.56)); bk=mat('shadeblack','#050507',rough=.05); b=Batch('sg')
    for sx in(-1,1):
        for i in range(9):
            a=sx*(.1+i*.055); h=.3-.012*abs(i-4)**1.4; b.add(tbox(.055,.05,h,.015),bk,(.69*math.sin(a),-.69*math.cos(a),-.02),a)
        for i in range(12): a=sx*(.55+i*.1); b.add(tbox(.09,.045,.07,.015),bk,(.69*math.sin(a),-.69*math.cos(a),.09),a)
    b.add(tbox(.2,.05,.07,.02),bk,(0,-.7,.08)); b.build(f.shades)
    # cigarette
    f.cig=empty('cig',f.neck,(.17,-.66,.3)); b=Batch('cg'); b.add(tcyl(.045,.42,12,.01),mat('white'),(0,0,0),rx(80)); b.add(tcyl(.047,.14,12,.01),mat('orange'),(0,.1,-.02),rx(80)); b.add(tcyl(.05,.05,12,.01),mat('ember','#ff5a10',emit=9),(0,-.41,.073),rx(80)); b.build(f.cig)
    # wallet chain
    b=Batch('chain'); st=mat('steel','#B9BDC0',metal=1,rough=.2)
    for i in range(12):
        t=i/11; b.add(tcyl(.055,.05,10,.015),st,(1.02+.05*math.sin(t*3.14),lerp(-.42,.4,t),-.02-.36*math.sin(t*math.pi)),ry(90) if i%2 else rx(90))
    b.build(f.legs[1],(-.49,0,.12)); return f
def make_martin():
    f=Fig('martin','yellow','lblue','black',arms='lblue',sleeve=1,front=TEX+'martin_front.png',legfront=TEX+'martin_leg.png',leg=.86,
      faces={k:TEX+f'martin_{k}.png' for k in('neutral','left','right','count','count2','puzzled','whoa','terror','pant')})
    h=mat('dred',rough=.2)
    # swept back quiff, thinning in front, like the blue-jumper figure
    f.hair=cap_hair('mh',h,f.neck,lambda a,t:(1.02+.05*math.cos(3*a) if a<.8 else lerp(1.0,.42,min(1,(a-.8)/.3))) if a<1.75 else .16,R=.7,top=1.42,ridges=30,amp=.05,swirl=.25,thick=.06)
    return f
def make_amy():
    blank=mat('amyhead',tex=TEX+'amy_blank.png'); m=mat('amyhead_on',tex=TEX+'amy_eyes.png'); nt=m.node_tree; n=nt.nodes.new('ShaderNodeTexImage'); n.image=D.images.load(TEX+'amy_glow.png'); p=nt.nodes['Principled BSDF']
    nt.links.new(n.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=0
    f=Fig('amy','yellow','orange','pink',arms='yellow',front=TEX+'amy_front.png',back=TEX+'amy_back.png',legfront=TEX+'amy_leg.png',feet='pink',headmat=blank); f.blank=blank; f.lit=m
    f.glow=p.inputs['Emission Strength']
    for o in f.legs:     # skin between shorts and trainers all the way round
        me=o.data; me.materials.append(mat('yellow')); 
    # split leg colours with real geometry bands
    for o,sx in zip(f.legs,(-1,1)):
        b=Batch('sock'); w=.95
        b.add(tbox(w,.93,.07,.02),mat('white'),(0,0,-f.zl+.42)); b.add(tbox(w+.02,.95,.07,.02),mat('white'),(0,0,-.47)); b.add(tbox(w+.004,.914,.5,.02),mat('yellow'),(0,0,-.76)); b.build(o)
    bl=mat('blonde',rough=.2)
    f.hair=empty('amy_hair',f.neck)
    # long, full, side-parted waves, modelled on the blonde figure in Stephen's photo
    cap_hair('ah',bl,f.hair,lambda a,t:(1.0-.1*(a/.75)**2 if a<.75 else lerp(.9,.1,min(1,(a-.75)/.3))) if a<1.3 else 0,R=.74,top=1.4,ridges=30,amp=.02,swirl=.6)
    f.pony=empty('sway',f.hair,(0,.1,1.0)); random.seed(11)
    def lock(b,th,ln,w,ph,layer=0,off=(0,0,0)):
        sg=1 if th>=0 else -1; P=[];n=15; x0=.16
        for i in range(n+1):
            q=i/n; tt=th if q<.3 else lerp(th,sg*max(abs(th),1.12),ease_(min(1,(q-.3)/.22)))
            if q<.42: g=q/.42*math.pi/2; r=.86*math.sin(g); z=.70+.76*math.cos(g)
            else: k=(q-.42)/.58; r=.86+.12*math.sin(k*6.5+ph*.35)+.05*k; z=.70-(.70-ln)*k
            r+=layer*.06*min(1,q*4); cx=x0*(1-min(1,q/.4))
            tt+=.16*math.sin(q*10+ph*.3)*max(0,q-.4)*1.6
            P.append((cx+r*math.sin(tt)-off[0],-r*math.cos(tt)*(1.0 if abs(tt)>1.3 else .92)+.04-off[1],z+layer*.05-off[2]))
        R=[w*(.55+.45*min(1,i/4))*(1 if i<n-4 else [1,.97,.88,.68,.25][i-(n-4)]) for i in range(n+1)]
        b.add(ttube(P,R,10),bl)
    b=Batch('framing')
    for th,ln,w,ph in((-.75,-1.05,.19,.3),(-1.0,-.95,.21,.9),(-1.3,-.35,.2,1.6),(-.45,-.72,.13,0.),(.5,-.8,.17,.5),(.85,-.9,.2,1.0),(1.2,-.4,.2,1.8),(-1.6,-.1,.2,.4),(1.55,-.12,.2,1.1)): lock(b,th,ln,w,ph,.4)
    f.framing=b.build(f.hair,ang=70); b=Batch('mane')
    for i in range(19):
        th=1.62+(2*math.pi-3.24)*i/18; th=th-2*math.pi if th>math.pi else th; w=.2 if i%2 else .17
        lock(b,th,-1.12-.3*(1-abs(abs(th)-math.pi)/1.55)+.1*math.sin(i*2.3),w,i*.55,.7*(i%2),(0,.1,1.0))
    b.build(f.pony,ang=70)
    # ---- the malfunction: a Pac-Man head that opens on a hinge
    f.jaw=empty('jaw',f.neck); f.up=empty('jup',f.jaw,(0,.5,.5)); f.lo=empty('jlo',f.jaw,(0,.5,.5))
    yl=mat('yellow'); inn=mat('gullet','#3A0410',rough=.3); th=mat('tooth','#F4F0DC',rough=.12); tg=mat('tongue','#D0304A',rough=.15)
    for par,prof,s in((f.up,[(.6,0),(.645,.03),(.645,.38),(.63,.47),(.585,.54),(.5,.58),(.3,.58),(.3,.74),(.275,.77)],1),(f.lo,[(.3,-.62),(.5,-.5),(.585,-.465),(.63,-.4),(.645,-.32),(.645,-.03),(.6,0)],-1)):
        b=Batch('jw'); b.add(tlathe(prof,40,cap=True),yl,(0,-.5,0)); b.add(tlathe([(.02,-.012*s),(.59,-.012*s)] if s>0 else [(.59,.012),(.02,.012)],40,cap=False),inn,(0,-.5,0))
        for ring,(rr,n,h) in enumerate(((.56,19,.3),(.42,13,.2))):
            for i in range(n):
                a=(i/(n-1)-.5)*4.3; hh=h*(1.25 if i%3==1 else .8); b.add(tlathe([(.075,0),(.05,.5),(.008,1)],8),th,(rr*math.sin(a),-.5-rr*math.cos(a),0),rx(180) if s>0 else None,scale=(1,1,hh))
        if s<0: v,fc=ttube([(0,.1,-.02),(0,-.3,.06),(0,-.7,.1),(0,-1.0,.03)],[.14,.2,.19,.08],14); b.add((v*np.array([1.2,1,.7]),fc),tg,(0,-.1,.02))
        else:
            for sx in(-1,1): b.add(tcyl(.13,.05,20),mat('redeye','#ff0400',emit=2.2),(sx*.2,-.5-.60,.26),rx(90))
        b.build(par)
    return f
# ================= bike =================
def wheel(name,parent,loc,r=.98,w=.62):
    b=Batch(name); t=mat('tyre','#111214',rough=.55,coat=0)
    b.add(tlathe([(r*.62,-w/2),(r*.9,-w/2),(r,-w/3),(r,w/3),(r*.9,w/2),(r*.62,w/2)],40),t,(0,0,0),ry(90))
    for i in range(26): a=i/26*2*math.pi; b.add(tbox(w*.7,.1,.06,.015),t,(0,r*math.cos(a),r*math.sin(a)),Matrix.Rotation(a+R90,4,'X'))
    for s in(-1,1):
        b.add(tlathe([(r*.64,0),(r*.64,.05),(r*.52,.06),(r*.5,.02)],36,False),mat('blue'),(s*(w/2-.02),0,0),ry(90*s)); b.add(tcyl(r*.55,.03),mat('blue'),(s*(w/2-.03),0,0),ry(90*s))
        b.add(tcyl(.2,.12),mat('dgrey'),(s*(w/2-.01),0,0),ry(90*s))
        for i in range(5): a=i/5*2*math.pi; b.add(tbox(.05,.16,r*.42,.02),mat('blue'),(s*(w/2+.03),.33*r*math.cos(a),.33*r*math.sin(a)),Matrix.Rotation(a-R90,4,'X'))
    return b.build(parent,loc)
class Bike:
    """faces -Y at yaw 0"""
    def __init__(s):
        s.root=empty('bike'); s.tilt=empty('biketilt',s.root); red=mat('red');bl=mat('blue');dg=mat('dgrey');bk=mat('black')
        s.wf=wheel('wf',s.tilt,(0,-2.35,.98)); s.wb=wheel('wb',s.tilt,(0,2.2,.98))
        def side(poly,d,m,x=0):
            v,f=textrude(poly,d,.05); v=v[:,[1,0,2]]+np.array([x,0,0]); b.add((v,[g[::-1] for g in f]),m)
        b=Batch('bikebody')
        side([(-2.3,1.75),(-2.55,2.1),(-1.7,2.95),(-1.2,3.0),(-.75,2.55),(-.1,2.45),(.3,2.0),(1.7,2.15),(2.5,2.55),(2.6,2.35),(1.6,1.6),(.6,1.25),(-1.2,1.25)],.92,red)
        side([(-1.6,1.3),(-1.0,.62),(.9,.55),(1.4,.95),(.9,1.35)],1.0,bl)
        side([(.25,2.02),(1.6,2.18),(1.55,2.34),(.3,2.2)],.8,bk)
        for x in(-.5,.5):
            side([(-2.45,.85),(-2.3,1.15),(-1.0,1.8),(-.8,1.5)],.16,dg,x); side([(2.35,.85),(2.3,1.15),(.7,1.35),(.7,1.0)],.16,dg,x)
            side([(-.8,1.55),(.4,1.5),(.5,1.95),(-.7,2.05)],.16,bk,x*1.12); b.add(tcyl(.34,.1),mat('lgrey'),(x*1.05,-.1,1.0),ry(90 if x>0 else -90))
            b.add(tcyl(.13,1.9),mat('steel','#B9BDC0',metal=1,rough=.2),(x*1.25,.6,.75),rx(-78))
        b.add(tcyl(.09,2.1,14),bk,(-1.05,-1.35,2.95),ry(90)); 
        for x in(-1,1): b.add(tcyl(.12,.45,14),mat('grip','#202124',rough=.5),(x*1.0-.22,-1.35,2.95),ry(90)); b.add(tcyl(.14,.06),mat('orange'),(x*.55,-2.2,2.15),rx(90))
        b.add(tcyl(.24,.1),mat('headlight','#FFF2C8',emit=6),(0,-2.42,2.05),rx(65))
        b.add(tbox(.9,.5,.12,.03),dg,(0,2.2,2.6))
        b.build(s.tilt)
        # windscreen
        v=[];n=14
        for i in range(n+1):
            a=(i/n-.5)*2.4
            for t in(0,1): v.append((.5*math.sin(a)*(1-.15*t),-1.75-.35*math.cos(a)+.42*t,2.72+.75*t))
        me=D.meshes.new('ws');me.from_pydata(v,[],[[2*i,2*i+2,2*i+3,2*i+1] for i in range(n)]);me.materials.append(mat('screen','#BFD0D8',trans=1,rough=.03));smooth(me);o=link(D.objects.new('ws',me),s.tilt);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.03
        # delivery box with the pizza logo
        b=Batch('dbox'); b.box((1.7,1.6,1.45),(0,2.35,3.42),red,bev=.06); b.box((1.8,1.7,.16),(0,2.35,4.2),mat('white'),bev=.04)
        for x in(-.4,.4):
            for y in(-.4,.4): b.add(tstud(),mat('white'),(x,2.35+y,4.27))
        b.build(s.tilt)
        lg=mat('logo',tex=TEX+'pizzalogo.png')
        plane_img('l1',1.35,1.3,lg,s.tilt,(.856,2.35,3.42),(0,0,R90)); plane_img('l2',1.35,1.3,lg,s.tilt,(-.856,2.35,3.42),(0,0,-R90)); plane_img('l3',1.35,1.3,lg,s.tilt,(0,3.156,3.42),(0,0,math.pi))
        # dashboard: radio, dial, hula dancer. Rider looks toward -Y.
        s.dash=empty('dash',s.tilt,(0,-1.32,3.02)); b=Batch('dashb'); b.box((1.7,.34,.66),(0,-.05,0),bk,rot=rx(-20),bev=.05); b.box((1.0,.4,.1),(0,-.18,.33),dg)
        b.build(s.dash)
        fc=empty('dface',s.dash,(0,.135,0)); fc.rotation_euler=(math.radians(-20),0,0)
        s.rad=plane_img('rad',.84,.21,mat('radio_r0',tex=TEX+'radio_r0.png',emit=2.2),fc,(.0,.004,.13),(0,0,math.pi)); 
        for i in range(5): mat(f'radio_r{i}',tex=TEX+f'radio_r{i}.png',emit=2.2)
        plane_img('spd',.36,.36,mat('spd',tex=TEX+'speedo.png'),fc,(.64,.004,.04),(0,0,math.pi))
        s.knob=empty('knob',fc,(-.62,.0,.02)); b=Batch('kn'); b.add(tcyl(.13,.1,20,.02),mat('lgrey'),(0,0,0),rx(-90)); b.add(tbox(.025,.03,.08,.005),red,(0,.1,.05)); b.build(s.knob)
        b=Batch('btn')
        for i in range(4): b.add(tcyl(.035,.05,12,.01),mat(['red','yellow','lime','blue'][i]),(-.2+.13*i,0,-.13),rx(-90))
        b.build(fc)
        # pizza hula dancer
        s.hula=empty('hula',s.dash,(0,-.2,.57)); b=Batch('hb'); b.add(tcyl(.2,.1),mat('brown'),(0,0,-.02)); b.build(s.hula)
        s.hips=empty('hhips',s.hula,(0,0,.1)); gr=mat('grass','#9CC23A'); b=Batch('skirt'); random.seed(1)
        for i in range(30):
            a=i/30*2*math.pi; r2=.2+random.uniform(-.02,.03); v,f=ttube([(.09*math.cos(a),.09*math.sin(a),.27),(.15*math.cos(a),.15*math.sin(a),.16),(r2*math.cos(a),r2*math.sin(a),.0)],[.02,.024,.012],6); b.add((v,f),gr)
        for x in(-.05,.05): b.add(tcyl(.035,.2,10,.01),mat('yellow'),(x,0,-.06))
        b.build(s.hips); s.htop=empty('htop',s.hips,(0,0,.24)); 
        v,f=textrude([(-.27,.52),(.27,.52),(.03,0),(-.03,0)],.11,.02); b=Batch('slice'); b.add((v,f),mat('cheese')); 
        o=b.build(s.htop); 
        uvplanar(o,-.27,.27,0,.52,mat('hulaf',tex=TEX+'hula.png'),side=1); 
        for l in o.data.uv_layers[0].data: l.uv[0]=1-l.uv[0]
        b=Batch('crust'); b.add(tcyl(.075,.62,14,.03),mat('crust'),(-.31,0,.54),ry(90)); 
        cols=['red','pink','orange','white']
        for i in range(16): a=i/16*2*math.pi; b.add(tcyl(.035,.03,8,.01),mat(cols[i%4]),(.15*math.cos(a),.1*math.sin(a)+.01,.2+.0*a))
        b.build(s.htop); s.harms=[]
        for sx in(-1,1):
            v,f=ttube([(0,0,0),(sx*.12,.02,.06),(sx*.2,.03,.2)],[.03,.03,.035],8); a=Batch('ha'); a.add((v,f),mat('yellow')); s.harms.append(a.build(s.htop,(sx*.15,0,.28)))
    def radio(s,k):
        m=mat(f'radio_{k}')
        if s.rad.data.materials[0]!=m: s.rad.data.materials[0]=m
    def wiggle(s,t,amt=1):
        w=t*2*math.pi*1.9
        s.hips.rotation_euler=(.16*amt*math.cos(w),.26*amt*math.sin(w),.3*amt*math.sin(w)); s.hips.location=(.035*amt*math.sin(w),.02*amt*math.cos(w),.1); s.htop.rotation_euler=(-.12*amt*math.cos(w),-.36*amt*math.sin(w),0)
        for i,a in enumerate(s.harms): a.rotation_euler=(0,.5*amt*math.sin(w+i*2.4),0)
    def at(s,x,y,yaw=0,roll=0,pitch=0,z=0,spin=0):
        s.root.location=(x,y,z); s.root.rotation_euler=(0,0,math.radians(yaw)); s.tilt.rotation_euler=(math.radians(pitch),math.radians(roll),0)
        for w in(s.wf,s.wb): w.rotation_euler=(spin,0,0)
# ================= props =================
def pizza_box():
    r=empty('pbox'); b=Batch('pb'); w=mat('white'); b.box((3.3,3.3,.46),(0,0,.23),w,bev=.05); o=b.build(r); uvplanar(o,-1.65,1.65,-1.65,1.65,mat('pbt',tex=TEX+'pizzabox.png'),side=1,axis=2)
    return r
def shades_prop():
    r=empty('shprop'); b=Batch('shp'); bk=mat('shadeblack','#050507',rough=.05)
    for sx in(-1,1):
        b.add(tbox(.44,.05,.28,.02),bk,(sx*.29,0,0)); b.add(tbox(.05,.7,.06,.02),bk,(sx*.52,.36,.08))
    b.add(tbox(.2,.05,.07,.02),bk,(0,0,.08)); b.build(r); return r
def keys_prop():
    r=empty('keys'); st=mat('steel','#B9BDC0',metal=1,rough=.2); b=Batch('ring')
    n=20; ring=[(.26*math.cos(2*math.pi*i/n),0,.26*math.sin(2*math.pi*i/n)) for i in range(n+1)]; b.add(ttube(ring,[.035]*(n+1),8),st); b.build(r); r2=[]
    for k,c in enumerate(('gold','steel','gold')):
        e=empty('key',r,(0,(k-1)*.07,-.24)); b=Batch('k'); m=mat('goldm','#D9A520',metal=1,rough=.2) if c=='gold' else st
        b.add(tcyl(.17,.06,20,.015),m,(0,.03,-.14),rx(90)); b.add(tbox(.1,.06,.5,.015),m,(0,0,-.5))
        for z in(-.5,-.6,-.7): b.add(tbox(.08,.06,.05,.01),m,(.08,0,z))
        b.build(e); r2.append(e)
    b=Batch('fob'); b.add(textrude([(-.2,-.1),(.2,-.1),(0,-.6)],.1,.02),mat('cheese')); b.add(tcyl(.05,.46,10),mat('crust'),(-.23,0,-.1),ry(90)); 
    e=empty('fobe',r,(-.2,0,-.16)); b.build(e); r2.append(e); return r,r2
def bills(n=6):
    out=[]; m=mat('billp',tex=TEX+'bill.png')
    for i in range(n): b=Batch('bill'); b.box((1.0,.5,.06),(0,0,.03),mat('billg','#5FA463'),bev=.015); o=b.build(); uvplanar(o,-.5,.5,-.25,.25,m,side=1,axis=2); out.append(o)
    return out
def coins(n=6):
    out=[]
    for i in range(n): b=Batch('coin'); m=mat('goldm','#D9A520',metal=1,rough=.2) if i%2 else mat('steel','#B9BDC0',metal=1,rough=.2); b.add(tcyl(.2,.07,20,.015),m); b.add(tcyl(.13,.09,20,.01),m,(0,0,0)); out.append(b.build())
    return out
def ufo(i):
    r=empty('ufo'); b=Batch('u'); g=mat('ufog','#8E9AA0',rough=.15,metal=.6); d=mat('dgrey')
    b.add(tlathe([(.6,-.5),(1.6,-.35),(3.0,-.05),(3.1,.05),(3.0,.15),(1.7,.45),(1.0,.6)],40),g)
    for k in range(14): a=k/14*2*math.pi; b.add(tcyl(.17,.12,14),mat('ulight'+str(k%2),'#7CFF5A' if k%2 else '#FF5530',emit=20),(2.6*math.cos(a),2.6*math.sin(a),.2))
    for k in range(20): a=k/20*2*math.pi; b.add(tstud(12),d,(1.95*math.cos(a),1.95*math.sin(a),.36))
    b.add(tcyl(.6,.1),mat('ubeam','#8CFF6A',emit=24),(0,0,-.58)); b.build(r)
    b=Batch('ud'); b.add(tlathe([(1.0,0),(.98,.3),(.8,.62),(.45,.85),(.05,.92)],32),mat('udome','#8CFF9A',emit=1.6,rough=.05)); b.build(r,(0,0,.55)); return r
# ================= set =================
def bricks(b,x0,x1,y,z0,z1,m,holes=(),depth=1,m2=None):
    """running-bond wall along x, front face at y"""
    H=1.2; row=0; z=z0; random.seed(3)
    while z<z1-.01:
        x=x0-(2 if row%2 else 0)
        while x<x1:
            a=max(x,x0);c=min(x+4,x1)
            segs=[(a,c)]
            for hx0,hx1,hz0,hz1 in holes:
                if z+.6>hz0 and z+.6<hz1:
                    ns=[]
                    for p,q in segs:
                        if q<=hx0 or p>=hx1: ns.append((p,q)); continue
                        if p<hx0: ns.append((p,hx0))
                        if q>hx1: ns.append((hx1,q))
                    segs=ns
            for p,q in segs:
                if q-p>.05: b.box((q-p-.03,depth,H-.03),((p+q)/2,y+depth/2,z+H/2),m if not m2 or random.random()>.07 else m2,bev=.045)
            x+=4
        z+=H; row+=1
def roof(b,x0,x1,y0,y1,z,m,steps=6,over=1):
    """stepped slope roof, ridge along x"""
    d=(y1-y0)/2+over
    for i in range(steps):
        t=i/steps; a=d*(1-t); zz=z+i*1.0
        n=int((x1-x0+2*over)/2)
        for side in(-1,1):
            for k in range(n):
                xx=x0-over+2*k+1; poly=[(0,0),(d/steps+.15,0),(d/steps+.15,1.0),(d/steps-.1,1.0),(0,.25)]
                v,f=textrude(poly,1.96,.035); v=v[:,[1,0,2]]
                if side>0: v=v*np.array([-1,-1,1])
                else: pass
                b.add((v,[g[::-1] for g in f]),m,(xx,(y0+y1)/2+side*a,zz))
        b.box((x1-x0+2*over-1,2*(d-(i)*d/steps)-.6,.9),((x0+x1)/2,(y0+y1)/2,zz+.45),m,bev=0)
def window(b,x,z,w,h,y,frame,glassm):
    for dx in(-w/2+.09,w/2-.09): b.box((.18,.5,h),(x+dx,y+.1,z+h/2),frame)
    for dz in(.09,h-.09,h/2): b.box((w,.45,.18 if dz!=h/2 else .1),(x,y+.1,z+dz),frame)
    b.box((.1,.4,h),(x,y+.12,z+h/2),frame); b.box((w+.5,.8,.22),(x,y-.1,z-.1),frame)
    if glassm: b.box((w-.2,.05,h-.2),(x,y+.25,z+h/2),glassm,bev=0)
def tree(b,x,y,s,kind,seed):
    random.seed(seed); br=mat('brown')
    if kind:
        b.add(tcyl(.4,1.5*s),br,(x,y,0)); n=int(5*s)
        for i in range(n): r=(1-i/n)*2.0*s**.5+.5; b.add(tlathe([(r,0),(r*.98,.2),(r*.45,1.15)],12),mat('dgreen'),(x,y,1.2*s+i*1.0),random.random())
    else:
        b.add(tcyl(.45,3*s),br,(x,y,0))
        for i in range(34):
            a=random.random()*6.28;e=random.uniform(-.7,1.5);r=1.9*s**.5; b.box((1.7,1.7,.9),(x+r*math.cos(e)*math.cos(a),y+r*math.cos(e)*math.sin(a),3*s+1.6+r*math.sin(e)),mat('green') if i%3 else mat('leaf','#3FA23C'),rot=random.choice((0,R90/2)))
class Set: pass
def build_set():
    S=Set(); W=mat('white');LG=mat('lgrey');DG=mat('dgrey');G=mat('green',rough=.3)
    # ground
    b=Batch('ground'); b.box((260,16,.4),(0,-22,-.6),mat('road',rough=.45),bev=0)
    b.box((260,400,.4),(0,212.0,-.4),mat('field','#2A7A2E',rough=.4),bev=0) ; b.box((260,160,.4),(0,-124,-.4),mat('field'),bev=0)
    for i in range(-16,17): b.box((2.6,.5,.12),(i*6,-22,-.36),mat('yellow'),bev=.03)
    for i in range(-30,31): b.box((3.94,.96,.55),(i*4,-13.5,-.25),LG,bev=.05); b.box((3.94,.96,.55),(i*4,-30.5,-.25),LG,bev=.05)
    for x in range(-60,62,2):          # sidewalk: smooth white tiles between studded kerbs
        for y in(-12,-10): b.box((1.96,1.96,.24),(x,y,-.12),mat('pave','#D9D8D0'),bev=.03)
    b.studs(-40,44,-14,-13,.02,LG,seg=12)
    drive=lambda x,y:5.9<x<18.1 or (-2.1<x<2.1) or (x>2 and x<6 and -4.1<y<-1.9)
    for gx in range(-40,48,8):
        for gy in(-9,-1): b.box((7.98,7.98,.3),(gx+4,gy+4,-.15),G,bev=.03)
    b.studs(-24,34,-9,7,0,G,skip=drive,seg=14); b.studs(-40,-24,-9,1,0,G,seg=8); b.studs(34,46,-9,1,0,G,seg=8)
    for x in range(7,18,2):
        for y in range(-8,8,2): b.box((1.96,1.96,.24),(x,y,.0),mat('drive','#8F9495',rough=.3),bev=.03)
    for x in(-1,1):
        for y in range(-8,8,2): b.box((1.96,1.96,.24),(x,y,.0),mat('path','#C9B58A',rough=.3),bev=.03)
    # oil stain waiting for the next car
    st=mat('oil','#17120E',rough=.08)
    for x,y,r in((9.2,-2.5,.95),(10.1,-2.1,.7),(8.6,-1.7,.55),(9.6,-3.5,.5),(10.7,-3.0,.28),(8.2,-3.2,.25)): b.add(tcyl(r,.03,24,.01),st,(x,y,.12))
    S.ground=b.build()
    # tall-ish grass
    b=Batch('grass'); random.seed(9); gm=[mat('leaf','#3FA23C'),mat('lime')]
    for i in range(330):
        x=random.uniform(-24,34);y=random.uniform(-8.8,5)
        if drive(x,y) or 1.9<x<6 and -4.3<y<-1.7: continue
        if -6.0<x<-1.5 and -7.4<y<-2.9: continue      # flattened where the pizza lands
        for k in range(3):
            a=random.random()*6.28; h=random.uniform(.35,.95); v,f=ttube([(x,y,0),(x+.08*math.cos(a),y+.08*math.sin(a),h*.6),(x+.25*math.cos(a),y+.25*math.sin(a),h)],[.07,.06,.012],5); b.add((v,f),gm[i%5==0])
    b.build()
    # ---- Martin's house: front wall y=7
    wall=mat('sand','#A9C0C4');wall2=mat('sand2','#8FA9B0'); b=Batch('house'); Y0=7
    door=(-1.6,1.6,0,6.0); win=(-9,-4.2,2.4,6.0); up=[(-9,-4.2,10.8,14.4),(-1.8,1.8,10.8,14.4),(7,10.6,10.8,14.4),(13.4,17,10.8,14.4)]; gar=(6,18,0,6.0)
    bricks(b,-12,20,Y0,0,16.8,wall,[door,win,gar]+up,m2=wall2)
    for x in(-12.0,19.0): b.box((1,20,16.8),(x+.5,Y0+11,8.4),wall,bev=.03)
    b.box((32,1,16.8),(4,Y0+21,8.4),wall,bev=0); b.box((32.6,1.3,.4),(4,Y0+.5,8.6),W); b.box((31,20,.3),(4,Y0+11,8.4),mat('cream'),bev=0)
    roof(b,-12,20,Y0-.2,Y0+21,16.8,mat('brick',rough=.3),steps=8); b.box((2.2,2.2,5),(12,Y0+13,24),mat('dred'))
    # interior walls behind door and window
    inn=mat('inwall','#D8B070',rough=.6,coat=0); b.box((8,.3,8),(0,Y0+8,4),inn,bev=0); b.box((.3,8,8),(-3,Y0+4.8,4),inn,bev=0); b.box((.3,8,8),(3.4,Y0+4.8,4),inn,bev=0); b.box((8.4,.3,8),(-7.4,Y0+7,4),mat('inwall2','#B0563E',rough=.6),bev=0); b.box((14,9,.1),(-4,Y0+5,.02),mat('floor','#6B3E1E',rough=.3),bev=0)
    # trim
    for x in(-1.75,1.75): b.box((.4,.5,6.2),(x,Y0-.1,3.1),W)
    b.box((3.9,.5,.4),(0,Y0-.1,6.2),W); b.box((5,2.6,.35),(0,Y0-1.1,7.0),mat('brick'));  b.box((4,1.8,.24),(0,Y0-1.0,.12),LG)
    for x in(-2.2,2.2): b.add(tcyl(.2,6.9),W,(x,Y0-2.1,0))
    window(b,-6.6,2.4,4.8,3.6,Y0,W,None)
    gl=mat('glassw','#2B3A4A',rough=.04); warm=mat('glassl','#FFB658',emit=1.3)
    for i,u in enumerate(up): window(b,(u[0]+u[1])/2,u[2],u[1]-u[0],3.6,Y0,W,warm if i==1 else gl)
    # garage: two doors, never opened
    for gx in(9,15):
        for k in range(5): b.box((5.7,.3,1.14),(gx,Y0+.3,.6+k*1.2),mat('cream'),bev=.05)
        for q in(-1.8,0,1.8): b.box((1.3,.1,.6),(gx+q,Y0+.12,5.4),gl,bev=.02)
        b.box((.8,.15,.15),(gx,Y0+.05,.7),DG)
    b.box((.4,.5,6.2),(12,Y0-.05,3.1),W); b.box((12.6,.5,.4),(12,Y0-.1,6.2),W)
    b.add(tcyl(.16,.3),mat('lampw','#FFD68A',emit=8),(2.5,Y0-.3,4.6))
    S.house=b.build()
    # front door, hinge on the left
    S.door=empty('door',None,(-1.55,Y0+.25,.24)); b=Batch('doorb'); dm=mat('doorred','#8E1B14'); b.box((3.06,.24,5.7),(1.55,0,2.86),dm)
    for x in(.85,2.25):
        for z in(1.3,3.0): b.box((1.0,.3,1.2),(x,0,z),mat('doorred2','#A52A20'))
    b.box((2.0,.28,.7),(1.55,0,4.8),gl); b.add(tcyl(.14,.4),mat('goldm','#D9A520',metal=1,rough=.2),(2.75,-.1,2.5),rx(90)); b.add(tcyl(.14,.4),mat('goldm'),(2.75,.5,2.5),rx(90))
    for z in(3.2,3.55,3.9,1.9,1.5): b.box((.34,.1,.16),(2.8,.16,z),mat('steel','#B9BDC0',metal=1,rough=.2),bev=.02)
    b.build(S.door)
    # curtain
    S.curt=[]
    for sx in(-1,1):
        b=Batch('curt')
        for k in range(6): b.add(tcyl(.22,3.7,12),mat('curtain','#D9743A',rough=.5),(sx*(.2+k*.36),0,0))
        S.curt.append(b.build(None,(-6.6+sx*.05,Y0+.75,2.35)))
    # mailbox 209
    b=Batch('mail'); b.box((.35,.35,2.6),(4.4,-8.3,1.3),mat('brown')); mb=mat('mailblue','#2B4B8F'); b.box((1.0,1.8,.8),(4.4,-8.3,2.9),mb); b.add(tcyl(.5,1.8,24),mb,(4.4,-7.4,3.25),rx(90)); b.box((.08,.5,.12),(4.95,-8.0,3.6),mat('red')); b.box((.08,.1,.5),(4.95,-8.2,3.4),mat('red')); b.build()
    for sx in(-1,1): plane_img('n209',1.4,.7,mat('n209',tex=TEX+'n209.png'),None,(4.4+sx*.512,-8.3,2.95),(0,0,sx*R90))
    plane_img('n209f',.9,.45,mat('n209'),None,(4.4,-9.215,2.95))
    # the crooked, backwards-parked black car
    car=empty('car',None,(14.6,.2,.12)); car.rotation_euler=(0,0,math.radians(9)); b=Batch('carb'); bk=mat('carblack','#0D0E12',rough=.08,coat=.8)
    b.box((4.2,9.4,1.0),(0,0,1.15),bk,bev=.18); b.box((4.0,9.0,.55),(0,0,1.85),bk,bev=.16); b.box((3.4,4.6,.2),(0,.7,3.3),bk,bev=.08)
    v,f=textrude([(-2.9,2.0),(3.4,2.0),(2.5,3.25),(-1.6,3.25)],3.5,.06); v=v[:,[1,0,2]]; b.add((v,[g[::-1] for g in f]),gl)
    for x in(-1.75,1.75):
        for y in(-1.75,.6,3.05): b.box((.12,.16,1.3),(x*.99,y,2.6),bk,bev=.02)
    ch=mat('chrome','#D8DCE0',metal=1,rough=.1)
    b.box((4.3,.25,.2),(0,-4.75,.85),ch); b.box((4.3,.25,.2),(0,4.75,.85),ch)
    for sx in(-1,1):
        b.box((.55,.14,.42),(sx*.36,-4.62,1.75),ch); b.box((.4,.16,.3),(sx*.36,-4.66,1.75),bk,bev=.02)      # twin grille
        for q in(1.15,1.7): b.add(tcyl(.24,.12),mat('lampc','#FFF6DA',rough=.05),(sx*q,-4.5,1.75),rx(90))
        b.box((.9,.12,.3),(sx*1.4,4.62,1.75),mat('tail','#C4120C'))
        b.box((.5,.3,.3),(sx*2.2,-1.9,2.35),bk)
        for y in(-2.9,2.9): b.add(tlathe([(.4,-.3),(.86,-.3),(.95,-.2),(.95,.2),(.86,.3),(.4,.3)],32),mat('tyre'),(sx*1.95,y,.83),ry(90)); b.add(tcyl(.55,.1,24),ch,(sx*2.2,y,.83),ry(90*sx))
    b.box((1.3,.1,.4),(0,-4.82,1.2),W); b.build(car)
    # neighbours, trees, hills
    b=Batch('hood'); cols=[('cream','brick'),('lblue','navy'),('brick','dgrey'),('sand','dred'),('cream','navy'),('dtan','dgrey')]
    for i,(hx,hy) in enumerate([(-34,9),(44,9),(-62,10),(74,10)]+[(-52,-52),(-22,-52),(10,-52),(42,-52),(74,-52)]):
        w,r=cols[i%6]; hw=20;fr=hy>0; b.box((hw,16,13),(hx,hy+8,6.5),mat(w),bev=.05); roof(b,hx-hw/2,hx+hw/2,hy,hy+16,13,mat(r),steps=5)
        yy=hy-.1 if fr else hy+16.1
        for q in(-6,0,6):
            for z in(2.5,8.5): b.box((3,.3,3),(hx+q,yy,z+1.5),mat('white')); b.box((2.5,.4,2.5),(hx+q,yy,z+1.5),warm if (i+int(q)+int(z))%3==0 else gl)
    for i,(x,y,s,k) in enumerate([(-19,-5,1.1,0),(26,-3,1.2,0),(-16,3.5,.8,1),(23,3.5,.9,1),(-46,-4,1.4,0),(58,-5,1.3,0),(-34,-36,1.3,0),(-6,-36,1.5,1),(26,-36,1.2,0),(58,-36,1.5,1),(-78,-6,1.6,1),(-76,-34,1.6,0),(-10.5,4.8,.35,1),(3.6,5.2,.3,1)]): tree(b,x,y,s,k,i)
    random.seed(5)
    for i in range(46):    # brick hills on the horizon, lower in the west for the sunset
        a=i/46*2*math.pi; R=random.uniform(150,175); h=random.uniform(10,26)*(1-.55*max(0,-math.cos(a))**6); 
        for k in range(4): b.box((44*(1-k*.22),44*(1-k*.22),h/4),(R*math.cos(a),R*math.sin(a),h/8+k*h/4),mat('dgreen') if i%3 else mat('green'),rot=a,bev=0)
    b.build().visible_shadow=False
    # brick clouds
    b=Batch('clouds'); cm=mat('cloud','#FFE9DA',rough=.5,emit=.25); random.seed(12)
    for i in range(15):
        a=random.uniform(0,6.28); R=random.uniform(120,150); z=random.uniform(34,70)
        for k in range(8): b.box((random.uniform(7,14),random.uniform(6,10),3),(R*math.cos(a)+random.uniform(-9,9),R*math.sin(a)+random.uniform(-9,9),z+random.choice((0,3,-3,3))),cm,rot=a+R90)
    b.build().visible_shadow=False
    S.sun=empty('sunrig'); b=Batch('sundisc')     # stepped brick sun
    for m,r,dx in((mat('sun1','#FF3A12',emit=5),17,0),(mat('sun2','#FF7A1E',emit=7),12.5,-1),(mat('sun3','#FFC24A',emit=9),8,-2)):
        n=int(r//2)
        for i in range(-n,n+1): w=2*math.sqrt(max(0,r*r-(i*2)**2)); b.box((1.6,w//2*2+.01,1.94),(-dx,0,i*2),m,bev=0)
    b.build(S.sun,(0,0,0)); S.sun.location=(-146,-14,19)
    # small room for the money-counting insert
    ox,oy=0,300; S.room=(ox,oy); b=Batch('room'); b.box((16,10,.4),(ox,oy,-.2),mat('wood','#7A4420',rough=.25)); 
    for k in range(-7,8): b.box((1.94,9.9,.1),(ox+k*2+.0,oy,.03),mat('wood2','#8A5128',rough=.25) if k%2 else mat('wood','#7A4420',rough=.25),bev=.02)
    b.box((26,1,16),(ox,oy+9,4),inn,bev=0); b.box((3,.3,4),(ox-5,oy+8.4,5),mat('brown')); b.box((2.5,.3,3.5),(ox-5,oy+8.3,5),mat('teal'))
    b.add(tcyl(.7,.12),mat('dred'),(ox+3.6,oy+1.2,.08)); b.add(tcyl(.5,.9),mat('white'),(ox+3.6,oy+1.2,.15)); b.add(tcyl(.42,.05),mat('coffee','#2A1308'),(ox+3.6,oy+1.2,1.02)); b.build()
    return S
def lights(S):
    sc=bpy.context.scene
    def lamp(t,name,e,col,loc,rot=None,size=1):
        l=D.lights.new(name,t); l.energy=e; l.color=col; o=link(D.objects.new(name,l)); o.location=loc
        if t=='AREA': l.size=size
        if rot is not None: o.rotation_euler=rot
        return o
    S.key=lamp('SUN','key',4.2,(1,.72,.45),(0,0,50)); S.key.data.angle=math.radians(2.5)
    S.hall=lamp('AREA','hall',220,(1,.72,.4),(0,11,7.4),(0,0,0),3); S.wl=lamp('AREA','wl',260,(1,.62,.35),(-6.6,10.5,7.6),(0,0,0),3)
    S.table=lamp('AREA','table',2600,(1,.75,.45),(-2,298,9),(math.radians(-15),0,0),2.5)
    w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
    tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sx.inputs[0])
    def ramp(st):
        r=nt.nodes.new('ShaderNodeValToRGB'); cr=r.color_ramp
        while len(cr.elements)<len(st): cr.elements.new(.5)
        for e,(p,c) in zip(cr.elements,st): e.position=p; e.color=lin(c)
        nt.links.new(sx.outputs[2],r.inputs[0]); return r
    r1=ramp([(0,'#FFC48A'),(.12,'#FFD9B0'),(.35,'#8FC4E6'),(1,'#3F7FC4')]); r2=ramp([(0,'#FF4A1C'),(.1,'#E8361E'),(.28,'#8E2346'),(.6,'#2E1B52'),(1,'#120E30')])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(r1.outputs[0],mx.inputs[6]); nt.links.new(r2.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],bg.inputs[0])
    S.dusk_in=mx.inputs[0]; S.bg=bg
    S.warmfill=lamp('AREA','rim',0,(1,.3,.1),(0,0,0),None,3)
    def dusk(k,sunaz=218,sunel=24):
        """k 0 = golden hour, 1 = blood-red sunset. sunaz: where the light comes from"""
        S.dusk_in.default_value=k; el=math.radians(lerp(sunel,11,k)); az=math.radians(sunaz)
        d=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))); S.key.rotation_euler=d.to_track_quat('Z','Y').to_euler()
        S.key.data.color=(1,lerp(.78,.36,k),lerp(.52,.14,k)); S.key.data.energy=lerp(4.6,4.4,k); bg.inputs[1].default_value=lerp(.8,.85,k)
    S.dusk=dusk; dusk(0); return S
def setup_render(w=1280,h=720,samples=24):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.adaptive_min_samples=8
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=4
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.blur_glossy=.5
    sc.render.use_persistent_data=True; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.compression=15
    sc.view_settings.view_transform='AgX'
    try: sc.view_settings.look='AgX - Punchy'
    except Exception as e: print(e)
    cam=D.cameras.new('cam'); o=link(D.objects.new('cam',cam)); sc.camera=o; cam.clip_end=900; cam.clip_start=.03; cam.dof.use_dof=True
    return o
def aim(cam,pos,tgt,lens=50,roll=0,focus=None,blur=.12):
    p=Vector(pos);t=Vector(tgt); cam.location=p; q=(p-t).to_track_quat('Z','Y'); cam.rotation_euler=(q.to_matrix()@Matrix.Rotation(math.radians(roll),3,'Z')).to_euler()
    cam.data.lens=lens; f=focus if focus is not None else (p-t).length
    if not isinstance(f,(int,float)): f=(Vector(f)-p).length
    cam.data.dof.focus_distance=f; cam.data.dof.aperture_fstop=max(.01,lens/1000/blur)
