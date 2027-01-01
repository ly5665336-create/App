"""Blender (bpy) scenes for the five ILZAM directions + device shots.
usage: python render.py <scene> <out.png> [scale%] [samples]"""
import sys,os,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from mathutils import Vector
from geometry import *
name,out=sys.argv[1],sys.argv[2]; pct=int(sys.argv[3]) if len(sys.argv)>3 else 100; spp=int(sys.argv[4]) if len(sys.argv)>4 else 160
S=.02
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
c.max_bounces=8; c.caustics_reflective=False; c.caustics_refractive=False
sc.view_settings.view_transform='Khronos PBR Neutral'
sc.render.filepath=os.path.abspath(out); sc.render.resolution_percentage=pct
def res(w,h): sc.render.resolution_x=w; sc.render.resolution_y=h
def lin(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v]+[1]
def mat(col,rough=.5,nm='m',noise=0,nscale=60,**k):
    m=bpy.data.materials.new(nm); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=next(x for x in n if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    if noise:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=nscale; t.inputs['Detail'].default_value=8
        co=n.new('ShaderNodeTexCoord'); l.new(co.outputs['Object'],t.inputs['Vector'])
        bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=noise; bp.inputs['Distance'].default_value=.02
        l.new(t.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
def world(col,s):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); b.inputs[0].default_value=lin(col); b.inputs[1].default_value=s
def aim(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(loc,t,size,pw,col='#ffffff',sy=None):
    L=bpy.data.lights.new('a','AREA'); L.size=size; L.energy=pw; L.color=lin(col)[:3]
    if sy: L.shape='RECTANGLE'; L.size_y=sy
    o=bpy.data.objects.new('a',L); o.location=loc; sc.collection.objects.link(o); aim(o,t); return o
def sun(frm,pw,ang=.5,col='#ffffff'):
    L=bpy.data.lights.new('s','SUN'); L.energy=pw; L.angle=math.radians(ang); L.color=lin(col)[:3]
    o=bpy.data.objects.new('s',L); o.location=frm; sc.collection.objects.link(o); aim(o,(0,0,0)); return o
def cam(loc,t,lens=70,f=None,roll=0):
    C=bpy.data.cameras.new('c'); C.lens=lens; o=bpy.data.objects.new('c',C); o.location=loc; sc.collection.objects.link(o); aim(o,t)
    if roll: o.rotation_euler.rotate_axis('Z',math.radians(roll))
    if f: C.dof.use_dof=True; C.dof.focus_distance=(Vector(t)-Vector(loc)).length; C.dof.aperture_fstop=f
    sc.camera=o
def solid(geom,h,bev,m,z=0,s=S,ox=0,oy=0,seg=6):
    cu=bpy.data.curves.new('g','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=max(h/2-bev,1e-4); cu.bevel_depth=bev; cu.bevel_resolution=seg; cu.offset=-bev
    for g in getattr(geom,'geoms',[geom]):
        for r in [g.exterior,*g.interiors]:
            p=list(r.coords)[:-1]; sp=cu.splines.new('POLY'); sp.points.add(len(p)-1); sp.use_cyclic_u=True
            for i,(x,y) in enumerate(p): sp.points[i].co=((x+ox)*s,(y+oy)*s,0,1)
    o=bpy.data.objects.new('g',cu); o.location.z=z+h/2; sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.convert(target='MESH')
    o=bpy.context.object; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); o.data.materials.clear(); o.data.materials.append(m); return o
def plane(m,size=60,z=0):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z)); o=bpy.context.object; o.data.materials.append(m); return o
def grid(f,m,half,n):
    """height-field mesh from f(X,Y)->Z"""
    x=np.linspace(-half,half,n); X,Y=np.meshgrid(x,x); Z=f(X,Y); v=np.stack([X,Y,Z],-1).reshape(-1,3)
    i=np.arange((n-1)*n).reshape(n-1,n)[:,:-1].ravel(); F=np.stack([i,i+1,i+n+1,i+n],-1)
    me=bpy.data.meshes.new('h'); me.from_pydata(v.tolist(),[],F.tolist()); me.shade_smooth(); me.materials.append(m); o=bpy.data.objects.new('h',me); sc.collection.objects.link(o); return o
def rbox(size,loc,m,bev=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False)
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=5; o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); return o
def tube(P,r,m,res_=6):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res_; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(P)-1)
    for i,p in enumerate(P): sp.points[i].co=(*p,1)
    sp.use_smooth=True; o=bpy.data.objects.new('t',cu); cu.materials.append(m); sc.collection.objects.link(o); return o

INK,RED,DAWN='#26132F','#F0492E','#DDD4E6'

def sukun_scene(ripples=True):
    cx,cy=-4.8*S,4*S
    def f(X,Y):
        r=np.hypot(X-cx,Y-cy); return .013*np.sin(r*9.5-1.2)*np.exp(-((r-1.1)/2.6)**2)*(r>.0)*np.clip((r-.5)/.9,0,1)
    g=mat('#D5C9E0',.38,Coat_Weight=.35,Coat_Roughness=.18)
    grid(f,g,9,900)
    solid(lam(),.42,.07,mat('#35193F',.3,Coat_Weight=.6,Coat_Roughness=.12),z=.02)
    solid(sukun(),.5,.13,mat(RED,.22,Coat_Weight=1,Coat_Roughness=.05),z=.02,seg=10)
    world('#DDD4E6',.8)
    area((-6,4.5,3.2),(0,0,0),2.2,620,'#FFD9C2'); area((5,-3,6),(0,0,0),6,120,'#C9CCFF')
if name=='sukun':
    sukun_scene(); res(1600,1200); cam((-.5,-4.6,10.4),(-.02,.47,0),80)
if name=='sukun_wide':
    sukun_scene(); res(2400,1200); cam((0,-3.6,8.2),(0,.38,0),49)
if name=='sukun_tall':   # straight down, for the splash screen
    sukun_scene(); res(1080,2400); cam((-.09,0.02,16),(-.09,.021,0),72); sc.camera.data.shift_y=-.13
if name=='urwa':
    res(1600,1200)
    grid(lambda X,Y:np.where(Y>3,np.minimum((Y-3)**2*.35,14),0),mat('#F1E7D2',.9),16,200)
    R=.62; post=solid(Point(0,0).buffer(R/S,quad_segs=64),6.4,.05,mat('#EFEAE0',.7,noise=.5,nscale=14))
    N=4; rc=.215; rr=R+rc*.93; pts=[]
    z0=1.6; pitch=.455
    # in along the floor, five turns, and out
    T=np.linspace(0,2*math.pi*N,1500)
    helix=np.stack([rr*np.sin(T),-rr*np.cos(T),z0+pitch*T/(2*math.pi)],-1)
    def tail(p,dirx,down):
        u=np.linspace(0,1,320)[1:]
        return np.stack([p[0]+dirx*2.1*u*(1-.25*u), p[1]+0*u-.0*u, p[2]+down*(u**2)*1.5],-1)
    a=tail(helix[0],-1,-1.0)[::-1]; b=tail(helix[-1],1,-.9)
    P=np.concatenate([a,helix,b])
    seg=np.linalg.norm(np.diff(P,axis=0),axis=1); L=np.r_[0,np.cumsum(seg)]
    n=3600; s=np.linspace(0,L[-1],n); P=np.stack([np.interp(s,L,P[:,i]) for i in range(3)],-1)
    k=np.ones(31)/31; Q=np.stack([np.convolve(np.pad(P[:,i],15,'edge'),k,'valid') for i in range(3)],-1); P=Q
    Tn=np.gradient(P,axis=0); Tn/=np.linalg.norm(Tn,axis=1)[:,None]
    up=np.array([0,0,1.]); U=np.cross(Tn,up); U/=np.linalg.norm(U,axis=1)[:,None]; V=np.cross(U,Tn)
    ms=[mat(x,.75,Sheen_Weight=.6,Sheen_Roughness=.4,noise=.6,nscale=90) for x in ('#1F47C7','#1B3FB6')]
    for j in range(3):                       # three laid strands, each of 7 yarns
        ph=s*9.0+j*2*math.pi/3
        C=P+ .098*(np.cos(ph)[:,None]*U+np.sin(ph)[:,None]*V)
        for q in range(8):
            w=ph*-.75+q*2*math.pi/8
            D=C+.088*(np.cos(w)[:,None]*U+np.sin(w)[:,None]*V)
            tube(D[20:-20:3],.0385,ms[q%2],4)
    # brass whipping on the two ends
    for e in (16,-58):
        tube(P[e:e+42],.25,mat('#F2B23E',.3,Metallic=1.0),12)
    world('#EDEBF0',.75); area((-5,-6,8),(0,0,2.4),2.5,1100,'#FFF1DC'); area((6,-3,3),(0,0,2.5),5,120,'#BFD0FF')
    cam((1.0,-12,4.0),(0,0,2.3),70)
if name=='seven':
    res(1600,1200)
    E=[(0,58,17,19,0),(-42,44,12.5,19,14),(42,44,12.5,19,-14),(-20,-12,16,20,0),(20,-12,16,20,0),(-19,-66,11.5,15,-6),(19,-66,11.5,15,6)]
    s=.0172
    def dep(X,Y):
        o=np.zeros_like(X)
        for x,y,a,b,r in E:
            t=math.radians(r); dx,dy=X/s-x,Y/s-y; u=(dx*math.cos(t)+dy*math.sin(t))/a; v=(-dx*math.sin(t)+dy*math.cos(t))/b
            q=np.hypot(u,v); o=np.maximum(o,1/(1+np.exp((q-1)*11)))
        return o
    rng=np.random.default_rng(7); n=620000; hx,hy=3.0,2.3
    X=rng.uniform(-hx,hx,n); Y=rng.uniform(-hy,hy,n); D=dep(X,Y); e=.01
    gx=(dep(X+e,Y)-dep(X-e,Y)); gy=(dep(X,Y+e)-dep(X,Y-e))
    hgt=.34*(1-.84*D)*rng.uniform(.9,1.06,n)
    lx=.05+rng.normal(0,.035,n)+gx*.18+D*.05; ly=.03+rng.normal(0,.035,n)+gy*.18-D*.10
    K=5; t=np.linspace(0,1,K)[None,:]
    pos=np.stack([X[:,None]+lx[:,None]*t**1.8, Y[:,None]+ly[:,None]*t**1.8, hgt[:,None]*t],-1).reshape(-1,3).astype(np.float32)
    pos=pos.reshape(n,K,3); low=D>rng.uniform(.3,.6,n)
    for sel,col in ((~low,'#17A67F'),(low,'#B9F2CF')):
        k_=int(sel.sum()); hc=bpy.data.hair_curves.new('pile'); hc.add_curves([K]*k_); hc.position_data.foreach_set('vector',pos[sel].ravel())
        rad=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT')
        rad.data.foreach_set('value',np.tile(np.linspace(.0062,.0042,K),k_).astype(np.float32))
        hc.materials.append(mat(col,.5,Sheen_Weight=.8,Sheen_Roughness=.35,Sheen_Tint=lin('#9BE8C8')))
        sc.collection.objects.link(bpy.data.objects.new('pile',hc))
    plane(mat('#0B5A47',.9),20)
    world('#D7EFE6',.9); area((-5.2,3.4,2.5),(0,0,0),1.2,1150,'#FFE9C4'); area((3,-4,6),(0,0,0),5,70,'#CFEFFF')
    cam((0,-.9,7.1),(0,-.06,0),58)
if name=='zill':
    res(1600,1200)
    plane(mat('#F4F0E8',.85,noise=.25,nscale=5),80)
    rbox((.55,.55,2.5),(1.25,-1.5,1.25),mat('#FFB400',.45,Coat_Weight=.3),.035)
    az=math.radians(-30); sd=Vector((math.cos(az),math.sin(az),.0)); # towards the sun
    # five inlaid marks: shadow lengths of the five prayers
    m=mat('#FFB400',.5)
    for L in (1.15,1.95,2.75,3.55,4.35):
        o=rbox((.05,.8 if abs(L-3.55)>.1 else 1.3,.02),(1.25-sd.x*L,-1.5-sd.y*L,.004),m,.004); o.rotation_euler.z=az
    el=math.atan2(2.5,3.55-.25); sun((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)),6.4,.35,'#FFEFD0')
    world('#3F63F5',.62)
    cam((-.75,-9.4,10.2),(-.55,-.25,.25),84)
if name=='saff':
    res(1600,1200)
    grid(lambda X,Y:np.where(Y>2.2,0,0)*0.,mat('#F6BFC6',.7),30,2)
    F=saff(); body=mat('#0B4A5C',.38,Coat_Weight=.5,Coat_Roughness=.15); hd=mat('#FFC93C',.25,Coat_Weight=1,Coat_Roughness=.06)
    for k,x in (('qiyam',162),('ruku',98),('sujud',-4),('julus',-106)):
        g,h=F[k]; g=g.buffer(1.1).buffer(-2.2).buffer(1.1); solid(g,.26,.06,body,s=.0195,ox=x-8,oy=-42); solid(h,.3,.07,hd,s=.0195,ox=x-8,oy=-42,seg=10)
    world('#FFE3E6',.7); area((5.5,4.5,4),(0,0,0),1.8,620,'#FFF0D8'); area((-5,-4,6),(0,0,0),5,110,'#FFD0E0')
    cam((.1,-5.2,13.5),(.14,.03,0),72)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'device_scenes.py')).read()) if name.startswith('phone') else None
bpy.ops.render.render(write_still=True)
