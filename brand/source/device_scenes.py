# Galaxy A73 5G body: 163.7 x 76.1 x 7.6 mm, 6.7in 20:9 panel, centred punch-hole, keys on the right edge
SCR=os.environ.get('SCREENS','screens'); U=.03
def rrect(w,h,r): return box(-w/2+r,-h/2+r,w/2-r,h/2-r).buffer(r,quad_segs=32)
def phone(img,loc,rot):
    n=len(sc.collection.objects); before=set(sc.collection.objects)
    solid(rrect(76.1,163.7,9.6),7.6*U,1.5*U,mat('#C9C6CE',.28,Metallic=.85),s=U,seg=8)
    solid(rrect(74.5,162.1,8.8),.5*U,.2*U,mat('#050507',.06,Coat_Weight=1),z=7.35*U,s=U)
    sw,sh=69.9,155.3; oy=.6
    g=rrect(sw,sh,6.6); p=list(g.exterior.coords)[:-1]
    me=bpy.data.meshes.new('scr'); me.from_pydata([(x*U,(y+oy)*U,0) for x,y in p],[],[list(range(len(p)))]); uv=me.uv_layers.new()
    for l in me.loops: x,y=p[l.vertex_index]; uv.data[l.index].uv=(x/sw+.5,y/sh+.5)
    m=mat('#000000',.07,nm='scr'); nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(f'{SCR}/{img}.png'))
    nt.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.0; b.inputs['Specular IOR Level'].default_value=.25
    me.materials.append(m); o=bpy.data.objects.new('scr',me); o.location.z=7.87*U; sc.collection.objects.link(o)
    solid(Point(0,sh/2+oy-5.4).buffer(2.0,quad_segs=32),.05*U,.01*U,mat('#020203',.1),z=7.88*U,s=U)
    solid(Point(0,sh/2+oy-5.4).buffer(.9,quad_segs=32),.05*U,.01*U,mat('#14182c',.05,Coat_Weight=1),z=7.93*U,s=U)
    for y,l in ((34,18),(14,9.5)): rbox((1.0*U,l*U,2.2*U),(38.2*U,y*U,3.9*U),mat('#BDBAC4',.3,Metallic=.85),.3*U)
    e=bpy.data.objects.new('e',None); sc.collection.objects.link(e)
    for o in set(sc.collection.objects)-before-{e}: o.parent=e
    e.location=loc; e.rotation_euler=[math.radians(a) for a in rot]
if name=='phone_hero':
    res(1600,1600); cx,cy=0,0
    grid(lambda X,Y:.02*np.sin(np.hypot(X-cx,Y-cy)*6.5)*np.exp(-(np.hypot(X-cx,Y-cy)/5.5)**2),mat('#D5C9E0',.4,Coat_Weight=.3,Coat_Roughness=.2),12,900)
    phone('splash',(0,0,.75),(9,-9,-13))
    world('#DDD4E6',.8); area((-7,6,6),(0,0,0),2.5,1100,'#FFD9C2'); area((6,-4,8),(0,0,0),7,220,'#C9CCFF')
    cam((.1,-4.6,13.2),(.02,.02,.5),80)
if name=='phone_trio':
    res(2400,1500)
    plane(mat('#3A1B47',.55,noise=.08,nscale=6),80)
    for im,x,y,a in (('home',2.95,0,0),('launcher',0,0,0),('store',-2.95,0,0)): phone(im,(x,y,.35),(0,0,a))
    world('#B9A6CC',.5); area((-7,6,6),(0,0,0),2.5,1300,'#FFD9C2'); area((6,-5,8),(0,0,0),7,260,'#C9CCFF')
    cam((0,-2.0,21),(0,-.02,.2),76)
