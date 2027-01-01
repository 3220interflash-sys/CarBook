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
def dome(hdri,rot,h=1.6,R=60):   # projects the photo on a ground dome so the car truly stands on the road
    import bmesh
    me=bpy.data.meshes.new("dome"); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=128,v_segments=96,radius=R); 
    for v in bm.verts:
        if v.co.z<-h: k=-h/v.co.z; v.co=v.co*k
    for v in bm.verts: v.co.z+=h
    bm.to_mesh(me); o=bpy.data.objects.new("dome",me); bpy.context.collection.objects.link(o)
    return o
def dome_mat(o,hdri,rot,h,shadow=True):
    m=bpy.data.materials.new("d"); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); g=n.nodes.new("ShaderNodeNewGeometry"); sub=n.nodes.new("ShaderNodeVectorMath"); sub.operation="SUBTRACT"; sub.inputs[1].default_value=(0,0,h); mp=n.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2]=math.radians(rot)
    nr=n.nodes.new("ShaderNodeVectorMath"); nr.operation="NORMALIZE"; e=n.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(f"{C}/hdri/{hdri}.hdr"); em=n.nodes.new("ShaderNodeEmission"); out=n.nodes.new("ShaderNodeOutputMaterial")
    L=n.links.new; L(g.outputs["Position"],sub.inputs[0]); L(sub.outputs[0],mp.inputs[0]); L(mp.outputs[0],nr.inputs[0]); L(nr.outputs[0],e.inputs[0]); L(e.outputs[0],em.inputs[0]); L(em.outputs[0],out.inputs[0]); o.data.materials.append(m)
    for a in ("visible_diffuse","visible_glossy","visible_transmission","visible_shadow"): setattr(o,a,False)
def load(paint=(0,.16,.09)):
    f=f"{C}/altroz/models/altroz.glb"; bpy.ops.import_scene.gltf(filepath=f); root=bpy.data.objects.new("car",None); bpy.context.collection.objects.link(root)
    for o in list(bpy.data.objects):
        if o.type=="MESH" and o.name!="dome": mw=o.matrix_world.copy(); o.parent=root; o.matrix_world=mw
    p=bpy.data.materials["Paint"].node_tree.nodes["Principled BSDF"]
    for l in list(p.inputs["Base Color"].links): bpy.data.materials["Paint"].node_tree.links.remove(l)
    p.inputs["Base Color"].default_value=(*paint,1); p.inputs["Metallic"].default_value=.55; p.inputs["Roughness"].default_value=.34; p.inputs["Coat Weight"].default_value=1; p.inputs["Coat Roughness"].default_value=.03
    for n in ("Plate letters","Lettering"):
        m=bpy.data.materials[n]; 
        for o in bpy.data.objects:
            if o.type=="MESH" and m.name in [x.name for x in o.data.materials if x]:
                i=[x.name for x in o.data.materials].index(n); import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[q for q in bm.faces if q.material_index==i],context="FACES"); bm.to_mesh(o.data); bm.free()
    for n,c,a in (("Glass",(.03,.05,.05,1),.62),("Dark glass",(.01,.012,.014,1),.8)): g=bpy.data.materials[n].node_tree.nodes["Principled BSDF"]; g.inputs["Base Color"].default_value=c; g.inputs["Alpha"].default_value=a
    return root
def cam(pos,tgt,lens=50,f=0):
    c=bpy.data.cameras.new("c"); o=bpy.data.objects.new("c",c); bpy.context.collection.objects.link(o); o.location=pos; d=Vector(tgt)-Vector(pos); o.rotation_euler=d.to_track_quat("-Z","Y").to_euler(); c.lens=lens; c.sensor_fit="VERTICAL"; c.sensor_height=36; bpy.context.scene.camera=o
    if f: c.dof.use_dof=True; c.dof.focus_distance=d.length; c.dof.aperture_fstop=f
    return o
def catcher():
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,.001)); o=bpy.context.object; o.is_shadow_catcher=True
def save(p): bpy.context.scene.render.filepath=p; bpy.ops.render.render(write_still=True)
