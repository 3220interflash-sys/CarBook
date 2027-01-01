"""The see-through coolant tank, level moving, on a clear background. <blender python> tank.py <outdir> <first> <last> <total> [w] [samples] [threads]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import scenes as s; from scenes import *
out,a,b,N=sys.argv[1],*[int(x) for x in sys.argv[2:5]]; W,SA,TH=[int(x) for x in (sys.argv[5:8] or (620,14,2))]; os.makedirs(out,exist_ok=True)
sc=start("park_parking",120,1.1,W,SA,TH); sc.render.resolution_y=W*5//4; sc.render.film_transparent=True; sc.view_settings.exposure=.5; sc.render.image_settings.color_mode="RGBA"
def level(t):   # steady between the marks, a small settle, then it slowly drops (the voice: "if it keeps dropping")
    import clock; T=clock.r(65.63)-.35+t*(N-1)/15; d=clock.r(69.26)
    return .02+.012*math.exp(-1.6*(T-clock.r(65.63)+.35))*math.cos(5*(T-clock.r(65.63))) - .46*(lambda x:x*x*(3-2*x))(min(1,max(0,(T-d)/1.9)))
m=bpy.data.materials.new("tank"); m.use_nodes=True; n=m.node_tree; L=n.links.new; p=n.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value=.38; p.inputs["Subsurface Weight"].default_value=.0; p.inputs["Coat Weight"].default_value=.35; p.inputs["Coat Roughness"].default_value=.12
g=n.nodes.new("ShaderNodeNewGeometry"); z=n.nodes.new("ShaderNodeSeparateXYZ"); L(g.outputs["Position"],z.inputs[0]); lv=n.nodes.new("ShaderNodeValue"); u=n.nodes.new("ShaderNodeMath"); u.operation="SUBTRACT"; L(z.outputs[2],u.inputs[0]); L(lv.outputs[0],u.inputs[1]); mr=n.nodes.new("ShaderNodeValToRGB"); ad=n.nodes.new("ShaderNodeMath"); ad.operation="MULTIPLY_ADD"; ad.inputs[1].default_value=.5; ad.inputs[2].default_value=.5; L(u.outputs[0],ad.inputs[0]); L(ad.outputs[0],mr.inputs[0])
e=mr.color_ramp.elements; e[0].position=.0; e[0].color=(.0,.16,.07,1); e[1].position=.492; e[1].color=(.02,.42,.20,1)
for q,c in((.496,(.30,.62,.44,1)),(.504,(.70,.72,.66,1)),(1,(.80,.80,.74,1))): x=e.new(q); x.color=c
L(mr.outputs[0],p.inputs["Base Color"]); L(mr.outputs[0],p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value=.16
o=cube(0,0,0,1.5,.9,1.25,m,.22); o.modifiers["b"].segments=14
cap=M("cap",(.012,.013,.014),.45)
def cyl(r,d,zz,mt,v=96): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,vertices=v,location=(.22,0,zz)); q=bpy.context.object; w=q.modifiers.new("b","BEVEL"); w.width=.015; w.segments=4; q.data.materials.append(mt); bpy.ops.object.shade_smooth(); return q
cyl(.26,.2,.68,m); cyl(.33,.20,.82,cap)
for i in range(36): k=i*math.pi/18; c=cube(.22+.33*math.cos(k),.33*math.sin(k),.82,.022,.03,.17,cap,.006); c.rotation_euler.z=k
pipe([(-.72,0,.30),(-.95,0,.34),(-1.10,0,.20),(-1.16,0,-.2)],.07,cap)
ink=M("ink",(.01,.012,.012),.6)
for zz,tx in((.27,"MAX"),(-.27,"MIN")):
    cube(-.16,-.452,zz,.52,.012,.03,ink,.004); f=bpy.data.curves.new("t","FONT"); f.body=tx; f.font=bpy.data.fonts.load(FONT,check_existing=True); f.size=.17; f.align_x="LEFT"; f.align_y="CENTER"; f.extrude=.003; q=bpy.data.objects.new("t",f); bpy.context.collection.objects.link(q); q.location=(.16,-.455,zz); q.rotation_euler=(math.pi/2,0,0); f.materials.append(ink)
sc.render.use_persistent_data=True
for i in range(a,b):
    f=f"{out}/{i:04d}.png"
    if os.path.exists(f): continue
    t=i/(N-1); lv.outputs[0].default_value=level(t); k=ease(t); c=cam(mix((-1.5,-4.9,1.35),(-.75,-4.7,.95),k),(-.08,0,.10),50); save(f); bpy.data.objects.remove(c)
