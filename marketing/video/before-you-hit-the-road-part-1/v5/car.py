import bpy,sys,math,os
from mathutils import Vector
C=os.environ.get('CAR_KIT','/tmp/claude-0/s/491817284118/scratchpad/car')   # altroz.glb and the hdri folder live outside the repo, see CREDITS.md
SUN=9000
def start(hdri,rot=0,strength=1,w=540,s=24,t=2,pv=(0,0,0)):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine="CYCLES"; sc.cycles.samples=s; sc.cycles.use_denoising=True; sc.render.threads_mode="FIXED"; sc.render.threads=t
    sc.render.resolution_x=w; sc.render.resolution_y=w*16//9; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"
    wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True; n=wd.node_tree; bg=n.nodes["Background"]; e=n.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(f"{C}/hdri/{hdri}.hdr"); m=n.nodes.new("ShaderNodeMapping"); tc=n.nodes.new("ShaderNodeTexCoord"); m.inputs["Rotation"].default_value[2]=math.radians(rot)
    n.links.new(tc.outputs["Generated"],m.inputs[0]); n.links.new(m.outputs[0],e.inputs[0]); mn=n.nodes.new("ShaderNodeVectorMath"); mn.operation="MINIMUM"; mn.inputs[1].default_value=(SUN,)*3; n.links.new(e.outputs[0],mn.inputs[0]); n.links.new(mn.outputs[0],bg.inputs[0]);   # a gentler sun, so shadows keep some sky light
    bg.inputs[1].default_value=strength; return sc
def light_on_ground(hdri,strength):   # how much light reaches the road, per colour
    import numpy as np
    i=bpy.data.images.load(f"{C}/hdri/{hdri}.hdr",check_existing=True); W,H=i.size; a=np.empty(W*H*4,np.float32); i.pixels.foreach_get(a); a=np.minimum(a.reshape(H,W,4)[H//2:,:,:3],SUN); el=(np.arange(H//2)+.5)/H*np.pi
    return (a.sum(1)*(np.sin(el)*np.cos(el))[:,None]).sum(0)*(np.pi/H)*(2*np.pi/W)*strength
def surround(hdri,rot,h,strength,c=(0,0),R=60,G=45):   # the photographed place: a far dome, and a road that truly receives the car's shadow. c: where the photographer stood
    import bmesh
    def proj(n):
        L=n.links.new; g=n.nodes.new("ShaderNodeNewGeometry"); u=n.nodes.new("ShaderNodeVectorMath"); u.operation="SUBTRACT"; u.inputs[1].default_value=(c[0],c[1],h); m=n.nodes.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value[2]=math.radians(rot); r=n.nodes.new("ShaderNodeVectorMath"); r.operation="NORMALIZE"; e=n.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(f"{C}/hdri/{hdri}.hdr",check_existing=True)
        L(g.outputs["Position"],u.inputs[0]); L(u.outputs[0],m.inputs[0]); L(m.outputs[0],r.inputs[0]); L(r.outputs[0],e.inputs[0]); return e
    def obj(n,bm,sh,ins,out): me=bpy.data.meshes.new(n); bm.to_mesh(me); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); x=t.nodes.new(sh); z=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(x.outputs[0],z.inputs[0]); me.materials.append(m); return o,t,x
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=160,v_segments=120,radius=R)
    for v in bm.verts:
        if v.co.z<-h: v.co=v.co*(-h/v.co.z)
        v.co.z+=h; v.co.x+=c[0]; v.co.y+=c[1]
    o,t,x=obj("dome",bm,"ShaderNodeEmission",0,0); t.links.new(proj(t).outputs[0],x.inputs[0])
    for a in ("visible_diffuse","visible_glossy","visible_transmission","visible_shadow"): setattr(o,a,False)
    bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,segments=96,radius=G); bmesh.ops.translate(bm,verts=bm.verts,vec=(c[0],c[1],.001)); o,t,x=obj("ground",bm,"ShaderNodeBsdfDiffuse",0,0); k=math.pi/light_on_ground(hdri,strength); m=t.nodes.new("ShaderNodeVectorMath"); m.operation="MULTIPLY"; m.inputs[1].default_value=[float(q) for q in k]; t.links.new(proj(t).outputs[0],m.inputs[0]); t.links.new(m.outputs[0],x.inputs[0])
def load(paint=(0,.16,.09)):
    f=f"{C}/altroz/models/altroz.glb"; bpy.ops.import_scene.gltf(filepath=f); root=bpy.data.objects.new("car",None); bpy.context.collection.objects.link(root)
    for o in list(bpy.data.objects):
        if o.type=="MESH" and o.name not in("dome","ground"): mw=o.matrix_world.copy(); o.parent=root; o.matrix_world=mw
    p=bpy.data.materials["Paint"].node_tree.nodes["Principled BSDF"]
    for l in list(p.inputs["Base Color"].links): bpy.data.materials["Paint"].node_tree.links.remove(l)
    p.inputs["Base Color"].default_value=(*paint,1); p.inputs["Metallic"].default_value=.55; p.inputs["Roughness"].default_value=.34; p.inputs["Coat Weight"].default_value=1; p.inputs["Coat Roughness"].default_value=.03
    for n in ("Plate letters","Lettering"):
        m=bpy.data.materials[n]; 
        for o in bpy.data.objects:
            if o.type=="MESH" and m.name in [x.name for x in o.data.materials if x]:
                i=[x.name for x in o.data.materials].index(n); import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[q for q in bm.faces if q.material_index==i],context="FACES"); bm.to_mesh(o.data); bm.free()
    for n,c,a in (("Glass",(.03,.05,.05,1),.62),("Dark glass",(.01,.012,.014,1),.8)): g=bpy.data.materials[n].node_tree.nodes["Principled BSDF"]; g.inputs["Base Color"].default_value=c; g.inputs["Alpha"].default_value=a
    arches(); return root
def arches():   # irons out the stepped edge round the wheel openings; the shine stays as modelled
    import numpy as np
    o=bpy.data.objects["Body"]; m=o.data; n=len(m.vertices); f=C+"/arches.npy"
    if not os.path.exists(f):
        v=np.empty(n*3,np.float32); m.vertices.foreach_get("co",v); v=v.reshape(-1,3); e=np.empty(len(m.edges)*2,np.int32); m.edges.foreach_get("vertices",e); e=e.reshape(-1,2); M_=np.array(o.matrix_world); w=v@M_[:3,:3].T+M_[:3,3]
        _,ix=np.unique(np.round(v*1e5).astype(np.int64),axis=0,return_inverse=True); ix=ix.ravel(); k=ix.max()+1; E=np.unique(np.sort(ix[e],1),axis=0); E=E[E[:,0]!=E[:,1]]; p=np.zeros((k,3)); p[ix]=v; q=np.zeros((k,3)); q[ix]=w; deg=np.maximum(np.bincount(E.ravel(),minlength=k),1)[:,None]
        r=np.minimum(np.hypot(q[:,0]+1.25,q[:,2]-.31),np.hypot(q[:,0]-1.25,q[:,2]-.31)); g=(np.clip((r-.29)/.02,0,1)*np.clip((.44-r)/.05,0,1)*(np.abs(q[:,1])>.55))[:,None]
        for _ in range(40):
            for h in(.5,-.515):
                a=np.stack([np.bincount(E[:,0],p[E[:,1],c],k)+np.bincount(E[:,1],p[E[:,0],c],k) for c in range(3)],1); p+=h*g*(a/deg-p)
        np.save(f,p[ix].astype(np.float32))
    m.vertices.foreach_set("co",np.load(f).ravel()); m.update()
def cam(pos,tgt,lens=50,f=0):
    c=bpy.data.cameras.new("c"); o=bpy.data.objects.new("c",c); bpy.context.collection.objects.link(o); o.location=pos; d=Vector(tgt)-Vector(pos); o.rotation_euler=d.to_track_quat("-Z","Y").to_euler(); c.lens=lens; c.sensor_fit="VERTICAL"; c.sensor_height=36; bpy.context.scene.camera=o
    if f: c.dof.use_dof=True; c.dof.focus_distance=d.length; c.dof.aperture_fstop=f
    return o
def save(p): bpy.context.scene.render.filepath=p; bpy.ops.render.render(write_still=True)
