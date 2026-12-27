"""Brick-and-minifigure modelling kit for Blender (bpy)."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Matrix, Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX=ROOT+'/tex/'
D=bpy.data
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
C=dict(yellow='#F5B91E',red='#C4120C',blue='#0A4FB0',teal='#0E9A93',tan='#D2B478',black='#15161A',white='#EFEFEA',
 lgrey='#A3A8A9',dgrey='#5C6164',road='#4A4D52',green='#2F8F33',lime='#7DB92B',dgreen='#12522B',brown='#5A2E17',dtan='#93815A',
 pink='#F0609E',orange='#F0700F',blonde='#F7DC5A',dred='#5E1210',lblue='#7FB6DC',sand='#8FA9B8',cream='#EAD9A8',gold='#C08A1C',
 skin='#F5B91E',navy='#13233F',cheese='#FFC21F',crust='#B8691E',purple='#4B2A86',brick='#B4502E')
_m={}
def mat(name,color=None,rough=.18,metal=0,emit=0,trans=0,tex=None,alpha=1,coat=.25,bump=True):
    if name in _m: return _m[name]
    m=D.materials.new(name); _m[name]=m
    m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']
    col=lin(C.get(color or name,color or '#ffffff'))
    p.inputs['Base Color'].default_value=col
    p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.06
    if trans: p.inputs['Transmission Weight'].default_value=trans; p.inputs['IOR'].default_value=1.12
    if emit: p.inputs['Emission Color'].default_value=col; p.inputs['Emission Strength'].default_value=emit
    if tex:
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=D.images.load(tex,check_existing=True); n.extension='EXTEND'
        nt.links.new(n.outputs[0],p.inputs['Base Color'])
        if emit: nt.links.new(n.outputs[0],p.inputs['Emission Color'])
    if bump and not trans and not emit:
        # faint moulding waviness and handling scratches in the roughness
        no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=3
        tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],no.inputs['Vector'])
        mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=max(.03,rough-.07); mr.inputs['To Max'].default_value=rough+.12
        nt.links.new(no.outputs[0],mr.inputs['Value']); nt.links.new(mr.outputs[0],p.inputs['Roughness'])
    return m
def smooth(me,ang=29):
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(ang))
def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def empty(name,parent=None,loc=(0,0,0)):
    o=D.objects.new(name,None); o.location=loc; return link(o,parent)
# ---- cached templates -> (verts Nx3, faces list)
_t={}
def _bm(bm):
    bm.verts.ensure_lookup_table()
    r=(np.array([v.co[:] for v in bm.verts]),[[v.index for v in f.verts] for f in bm.faces]); bm.free(); return r
def tbox(sx,sy,sz,bev=.04,seg=2):
    k=('b',round(sx,3),round(sy,3),round(sz,3),bev,seg)
    if k not in _t:
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
        if bev: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(bev,.45*min(sx,sy,sz)),segments=seg,affect='EDGES',profile=.5)
        bm.verts.index_update(); _t[k]=_bm(bm)
    return _t[k]
def tlathe(prof,seg=24,cap=True):
    """prof: list of (r,z)"""
    k=('l',tuple(prof),seg)
    if k not in _t:
        V=[];F=[]
        for r,z in prof:
            for i in range(seg):
                a=2*math.pi*i/seg; V.append((r*math.cos(a),r*math.sin(a),z))
        for j in range(len(prof)-1):
            for i in range(seg):
                a=j*seg+i;b=j*seg+(i+1)%seg; F.append([a,b,b+seg,a+seg])
        if cap: F.append(list(range(seg))[::-1]); n=(len(prof)-1)*seg; F.append([n+i for i in range(seg)])
        _t[k]=(np.array(V),F)
    return _t[k]
def tcyl(r,h,seg=24,bev=.03):
    bev=min(bev,h*.4,r*.4)
    return tlathe([(r-bev,0),(r,bev),(r,h-bev),(r-bev,h)] if bev else [(r,0),(r,h)],seg)
def tstud(seg=16): return tlathe([(.3,0),(.3,.17),(.275,.2)],seg)
def textrude(poly,depth,bev=.05):
    """poly in (x,z), extruded along y, centred"""
    k=('e',tuple(poly),depth,bev)
    if k not in _t:
        bm=bmesh.new(); vs=[bm.verts.new((x,-depth/2,z)) for x,z in poly]; f=bm.faces.new(vs)
        r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,depth,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if bev: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bev,segments=2,affect='EDGES',profile=.5,clamp_overlap=True)
        bm.verts.index_update(); _t[k]=_bm(bm)
    return _t[k]
def ttube(path,radii,seg=16):
    V=[];F=[];P=[Vector(p) for p in path]; up=Vector((0,0,1)); prevx=None
    for i,p in enumerate(P):
        t=((P[min(i+1,len(P)-1)]-P[max(i-1,0)])).normalized()
        x=prevx-t*prevx.dot(t) if prevx else (Vector((1,0,0)) if abs(t.x)<.9 else Vector((0,1,0))); x=(x-t*x.dot(t)).normalized(); prevx=x; y=t.cross(x)
        for s in range(seg):
            a=2*math.pi*s/seg; V.append(tuple(p+(x*math.cos(a)+y*math.sin(a))*radii[i]))
    for j in range(len(P)-1):
        for i in range(seg): a=j*seg+i;b=j*seg+(i+1)%seg; F.append([a,b,b+seg,a+seg])
    F.append(list(range(seg))[::-1]); n=(len(P)-1)*seg; F.append([n+i for i in range(seg)])
    return np.array(V),F
class Batch:
    """Collects many parts into one mesh object with several materials."""
    def __init__(s,name): s.name=name; s.V=[];s.F=[];s.M=[];s.mats=[];s.n=0
    def add(s,t,m,loc=(0,0,0),rot=None,scale=None,facemat=None):
        v,f=t
        if scale is not None: v=v*np.array(scale)
        if rot is not None:
            R=np.array(rot.to_3x3()) if hasattr(rot,'to_3x3') else np.array(Matrix.Rotation(rot,3,'Z')); v=v@R.T
        s.V.append(v+np.array(loc)); 
        if m not in s.mats: s.mats.append(m)
        mi=s.mats.index(m)
        s.F+= [[i+s.n for i in g] for g in f]; s.M+=[mi]*len(f); s.n+=len(v); return s
    def box(s,size,loc,m,rot=None,bev=.04): return s.add(tbox(*size,bev),m,loc,rot)
    def studs(s,x0,x1,y0,y1,z,m,skip=None,seg=16):
        for x in np.arange(x0+.5,x1,1):
            for y in np.arange(y0+.5,y1,1):
                if skip and skip(x,y): continue
                s.add(tstud(seg),m,(x,y,z))
    def build(s,parent=None,loc=(0,0,0),ang=29):
        me=D.meshes.new(s.name); me.from_pydata(np.concatenate(s.V).tolist(),[],s.F)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.M); smooth(me,ang); me.update()
        o=D.objects.new(s.name,me); o.location=loc; return link(o,parent)
def uvplanar(o,x0,x1,z0,z1,matfront,side=-1,axis=1):
    """assign a printed material to the faces looking along side*axis, planar uv"""
    me=o.data; uv=me.uv_layers.new(name='uv') if not me.uv_layers else me.uv_layers[0]
    me.materials.append(matfront); k=len(me.materials)-1
    for p in me.polygons:
        if p.normal[axis]*side>.8:
            p.material_index=k
            for li in p.loop_indices:
                c=me.vertices[me.loops[li].vertex_index].co; h=c.x if axis==1 else c.y
                if axis==2: uv.data[li].uv=((c.x-x0)/(x1-x0),(c.y-z0)/(z1-z0))
                else: uv.data[li].uv=((h-x0)/(x1-x0),(c.z-z0)/(z1-z0))
    return o
def plane_img(name,w,h,m,parent=None,loc=(0,0,0),rot=(0,0,0)):
    """image card facing -Y"""
    me=D.meshes.new(name); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)])
    u=me.uv_layers.new(name='uv')
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): u.data[i].uv=c
    me.materials.append(m); o=D.objects.new(name,me); o.location=loc; o.rotation_euler=rot; return link(o,parent)
# ---- minifigure -------------------------------------------------------------
HP=[(.50,0),(.585,.035),(.63,.1),(.645,.18),(.645,.88),(.63,.97),(.585,1.04),(.50,1.08)]
HEAD=[(.3,-.12),(.3,0)]+HP+[(.3,1.08),(.3,1.24),(.275,1.27)]
def head_obj(name,m,parent):
    seg=48; v,f=tlathe(HEAD,seg); me=D.meshes.new(name); me.from_pydata(v.tolist(),[],f); me.materials.append(m)
    u=me.uv_layers.new(name='uv')
    for p in me.polygons:
        cs=[me.vertices[me.loops[li].vertex_index].co for li in p.loop_indices]
        cx=sum(c.x for c in cs);cy=sum(c.y for c in cs); base=(math.atan2(cx,-cy)/(2*math.pi)+.5)
        for li,c in zip(p.loop_indices,cs):
            a=math.atan2(c.x,-c.y)/(2*math.pi)+.5
            if a-base>.5:a-=1
            if base-a>.5:a+=1
            u.data[li].uv=(a,min(1,max(0,c.z/1.08)))
    smooth(me); o=D.objects.new(name,me); return link(o,parent)
def cap_hair(name,m,parent,hem,R=.74,top=1.36,ridges=26,amp=.03,swirl=1.2,seg=112,rows=22,front=0,thick=.07):
    """Moulded hair: closed at the crown, bottom edge given by hem(theta) (theta 0 = face, +/-pi = back)."""
    V=[];F=[]
    for j in range(rows+1):
        t=j/rows
        for i in range(seg):
            th=2*math.pi*i/seg-math.pi; h=hem(abs(th),th); zc=.72
            # crown dome then falls to the hem
            if t<.5:
                a=t/.5*math.pi/2; r=R*math.sin(a)**.8; z=zc+(top-zc)*math.cos(a)**.9
                if z<h: z=h
            else: k=(t-.5)/.5; r=R*(1+.05*k); z=zc+(h-zc)*k if h<zc else max(h,zc)
            r*=1+amp*min(1,t*3)*(abs(math.sin(ridges/2*th+swirl*3*t))*2-1)
            V.append((r*math.sin(th),-r*math.cos(th)*1.0+.02,z))
    for j in range(rows):
        for i in range(seg): a=j*seg+i;b=j*seg+(i+1)%seg; F.append([a,a+seg,b+seg,b])
    me=D.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(m); me.validate(); smooth(me,50)
    o=D.objects.new(name,me); link(o,parent); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=thick; s.offset=1; return o
class Fig:
    def __init__(s,name,skin,torso,legs,arms=None,sleeve=1.0,front=None,back=None,legfront=None,faces=None,hips=None,belly=1.0,leg=1.0,hands=None,feet=None,headmat=None):
        s.name=name; s.leglen=leg; s.root=empty(name)
        s.body=empty(name+'_body',s.root)
        zl=1.45*leg; s.zl=zl
        sk=mat(skin); T=mat(torso); L=mat(legs); H=mat(hips or legs)
        b=Batch(name+'_hips'); b.box((1.92*belly,.98,.3),(0,0,zl+.27),H,bev=.05); b.add(tcyl(.36,1.8*belly),H,(-.9*belly,0,zl),Matrix.Rotation(math.pi/2,4,'Y')); s.hips=b.build(s.body)
        s.legs=[]
        for sx in (-1,1):
            w=.93*belly; poly=[(-.62,0),(.45,0),(.45,zl-.1)]+[(.45*math.cos(a),zl+.4*math.sin(a)) for a in np.linspace(.15,math.pi-.1,9)]+[(-.45,.38),(-.62,.34)]
            v,f=textrude(poly,w,.035); v=v[:,[1,0,2]]; v=v-np.array([0,0,zl])   # front is -Y
            b=Batch(f'{name}_leg{sx}'); b.add((v,[g[::-1] for g in f]),L)
            o=b.build(s.body,(sx*.49*belly,0,zl))
            me=o.data
            if feet:
                me.materials.append(mat(feet)); 
                for p in me.polygons:
                    if p.center.z<-zl+.36: p.material_index=1
            if legfront: uvplanar(o,-w/2,w/2,-zl,0,mat(name+'_legf',tex=legfront))
            s.legs.append(o)
        s.torso=empty(name+'_torso',s.body,(0,0,zl+.42))
        poly=[(-.97*belly,0),(.97*belly,0),(.72*belly,1.62),(-.72*belly,1.62)]
        b=Batch(name+'_tor'); b.add(textrude(poly,1.0 if belly==1 else 1.12,.05),T); b.add(tcyl(.3,.16),sk,(0,0,1.6)); s.tor=b.build(s.torso)
        if belly>1:   # pot belly
            b=Batch(name+'_bel'); 
        if front: uvplanar(s.tor,-.97*belly,.97*belly,0,1.62,mat(name+'_tf',tex=front))
        if back: uvplanar(s.tor,.97*belly,-.97*belly,0,1.62,mat(name+'_tb',tex=back),side=1)
        s.arms=[];s.hands=[]
        A=mat(arms or torso); hm=mat(hands or skin)
        for sx in (-1,1):
            path=[(sx*-.05,0,.02),(sx*.13,0,.06),(sx*.27,-.0,-.03),(sx*.34,-.0,-.22),(sx*.36,-.02,-.45),(sx*.37,-.1,-.68),(sx*.38,-.25,-.9),(sx*.38,-.42,-1.08)]
            rad=[.2,.27,.3,.3,.285,.275,.265,.25]
            v,f=ttube(path,rad,20); b=Batch(f'{name}_arm{sx}'); b.add((v,f),A); o=b.build(s.torso,(sx*(.72*belly+.02),0,1.27),ang=60)
            if sleeve<1:
                o.data.materials.append(sk)
                for p in o.data.polygons:
                    if p.center.z<-1.08*sleeve: p.material_index=1
            d=Vector((0,-.17,-.18)).normalized()
            h=Batch(f'{name}_hand{sx}'); h.add(tcyl(.13,.3,14),hm,(0,0,-.05)); 
            V=[];F=[];n=18   # C-shaped clip, axis = local X->rotated; opens away from the wrist
            for k in range(n+1):
                a=math.radians(130)*(2*k/n-1)-math.pi/2
                for r,y in ((.3,-.2),(.3,.2),(.17,.2),(.17,-.2)): V.append((r*math.cos(a),y,.42+r*math.sin(a)))
            for k in range(n):
                for q in range(4): F.append([k*4+q,k*4+(q+1)%4,(k+1)*4+(q+1)%4,(k+1)*4+q])
            F+= [[3,2,1,0],[n*4,n*4+1,n*4+2,n*4+3]]
            h.add((np.array(V),F),hm); ho=h.build(o,(sx*.38,-.42,-1.08),ang=50); ho.rotation_mode='QUATERNION'
            ho.rotation_quaternion=d.to_track_quat('Z','Y'); s.arms.append(o); s.hands.append(ho)
        s.neck=empty(name+'_head',s.torso,(0,0,1.74))
        s.faces={}
        if headmat: s.head=head_obj(name+'_h',headmat,s.neck)
        else:
            s.head=head_obj(name+'_h',mat(name+'_f_'+list(faces)[0],tex=faces[list(faces)[0]]),s.neck)
            for k,t in faces.items(): s.faces[k]=mat(name+'_f_'+k,tex=t)
        s.all=[]
    def objs(s):
        out=[];st=[s.root]
        while st:
            o=st.pop(); out.append(o); st+=list(o.children)
        return out
    def show(s,v=True):
        for o in s.objs():
            if o.hide_render==v and not o.get('manual'): o.hide_render=not v
    def face(s,k):
        m=s.faces[k]
        if s.head.data.materials[0]!=m: s.head.data.materials[0]=m
    def at(s,x,y,yaw=0,z=0,lean=0,roll=0):
        """yaw 0 faces -Y (street); degrees, counter-clockwise from above"""
        s.root.location=(x,y,z); s.root.rotation_euler=(0,0,math.radians(yaw)); s.body.rotation_euler=(math.radians(lean),math.radians(roll),0)
    def pose(s,ll=0,lr=0,al=0,ar=0,twist=0,bend=0,hy=0,hp=0,hr=0,alo=0,aro=0,wl=0,wr=0):
        """limb swing in degrees, positive = forward/up. l = -X side seen from above"""
        r=math.radians
        s.legs[0].rotation_euler=(-r(ll),0,0); s.legs[1].rotation_euler=(-r(lr),0,0)
        s.arms[0].rotation_euler=(-r(al),r(alo),0); s.arms[1].rotation_euler=(-r(ar),-r(aro),0)
        s.torso.rotation_euler=(r(bend),0,r(twist)); s.neck.rotation_euler=(r(hp),r(hr),r(hy))
