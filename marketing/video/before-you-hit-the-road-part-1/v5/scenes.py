"""Look frames and film shots with the realistic car. <blender python> scenes.py <name> <out.png> [width] [samples] [threads] [t 0..1]"""
import sys; sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__))); from car import *
H=os.path.dirname(os.path.abspath(__file__)); FONT=H+"/../../dashboard-lights-part-2/assets/fonts/plus-jakarta-sans/PlusJakartaSans-ExtraBold.ttf"
BUILT=False; W,SA,TH=540,20,2; VIEW=(72,(-2.3,-1.5,.46),(-2.2,-1.33,.60))
ease=lambda t:.3*t*t*(3-2*t)+.7*t; mix=lambda a,b,t:tuple(x+(y-x)*t for x,y in zip(a,b)) if isinstance(a,tuple) else a+(b-a)*t
HILL=(-5.5,-2.6)
def place(h,rot,exp=.6,eye=1.6,strength=1.7): sc=start(h,rot,strength,W,SA,TH); sc.view_settings.exposure=exp; surround(h,rot,eye,strength,HILL if h=="red_hill_curve" else (0,0)); return sc,load()
def M(name,col,rough=.5,metal=0,coat=0,emit=0,img=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value=(*col,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal; p.inputs["Coat Weight"].default_value=coat
    if emit: p.inputs["Emission Color"].default_value=(*col,1); p.inputs["Emission Strength"].default_value=emit
    if img: i=m.node_tree.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(img); m.node_tree.links.new(i.outputs[0],p.inputs["Base Color"])
    return m
def road_text(s,x,y,size,m,rz):
    f=bpy.data.curves.new("t","FONT"); f.body=s; f.font=bpy.data.fonts.load(FONT,check_existing=True); f.size=size; f.align_x="CENTER"; f.align_y="CENTER"; o=bpy.data.objects.new("t",f); bpy.context.collection.objects.link(o); o.location=(x,y,.006); o.rotation_euler=(0,0,rz); f.materials.append(m); return o
def spin(t,turns=3):
    for o in bpy.data.objects:
        if o.name.startswith("Wheel"): o.rotation_mode="XYZ"; o.rotation_euler.y=-t*turns*2*math.pi
def hero(t=.6):
    place("red_hill_curve",315); e=ease(t); cam(mix((-5.2,-3.3,.28),(-6.4,-2.5,.55),e),mix((-.9,0,.95),(-.3,0,1.25),e),mix(30,36,e))
def lamp(t=.5):
    place("red_hill_curve",315); e=ease(t); cam(mix((-3.35,-1.75,.62),(-3.05,-1.2,.74),e),mix((-1.72,-.50,.74),(-1.85,-.62,.70),e),mix(44,54,e),3.2)
def orbit(t=.5):
    place("rural_asphalt_road",315,.3); e=ease(t); a=math.radians(mix(226,258,e)); r=mix(7.2,7.0,e); cam((r*math.cos(a),r*math.sin(a),mix(.55,1.5,e)),(0,0,mix(1.15,1.05,e)),33)
def bonnet(t=.5):   # pushes in over the closed bonnet; the film goes through it into the engine photo
    place("red_hill_curve",315,.5); e=ease(t); cam(mix((-5.0,-1.5,1.75),(-3.5,-.75,1.75),e),mix((-1.0,0,.95),(-1.3,-.05,.88),e),mix(38,42,e))
def tarmac():   # a real asphalt surface with painted edge lines, for the view from straight above
    bpy.ops.mesh.primitive_plane_add(size=40); o=bpy.context.object; m=bpy.data.materials.new("tar"); m.use_nodes=True; n=m.node_tree; p=n.nodes["Principled BSDF"]; tc=n.nodes.new("ShaderNodeTexCoord"); mp=n.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.12,)*3; n.links.new(tc.outputs["Object"],mp.inputs[0])
    def im(f,nc): i=n.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(f"{C}/tex/{f}.jpg"); i.image.colorspace_settings.name="Non-Color" if nc else "sRGB"; n.links.new(mp.outputs[0],i.inputs[0]); return i
    n.links.new(im("diff",0).outputs[0],p.inputs["Base Color"]); n.links.new(im("rough",1).outputs[0],p.inputs["Roughness"]); nm=n.nodes.new("ShaderNodeNormalMap"); n.links.new(im("nor_gl",1).outputs[0],nm.inputs["Color"]); n.links.new(nm.outputs[0],p.inputs["Normal"]); o.data.materials.append(m)
def dates(t=.6):
    sc=start("rural_asphalt_road",60,1,W,SA,TH); sc.view_settings.exposure=.5; load(); tarmac(); p=M("paint",(.8,.8,.76),.8); a=-math.pi/2; e=ease(t)
    for y in (() if BUILT else (-2.55,2.55)): bpy.ops.mesh.primitive_plane_add(size=1,location=(0,y,.004)); o=bpy.context.object; o.scale=(40,.13,1); o.data.materials.append(p)
    road_text("22–24",-4.35,0,1.35,p,a); road_text("JAN",-3.05,0,.62,p,a); road_text("15–17",4.35,0,1.35,p,a); road_text("JAN",3.05,0,.62,p,a)
    o=cam((mix(-.5,-.9,e),0,mix(15.5,13.6,e)),(0,0,0),34); o.rotation_euler=(0,0,a+mix(-.18,0,e))
def wheel(t=.5):
    place("rural_asphalt_road",315,.35); e=ease(t); cam(mix((-2.9,-1.9,.16),(-2.35,-1.75,.24),e),mix((-1.1,-.75,.42),(-1.15,-.78,.36),e),mix(30,34,e),2.8)
def pillar_spot(t=.5):
    place("rural_asphalt_road",0,.3); e=ease(t); cam(mix((-3.4,3.9,1.9),(-1.9,3.1,1.35),e),mix((.0,.7,.85),(.05,.8,.8),e),mix(40,48,e))
def bulge_build():   # the car's own front tyre with a new side wall that has a bubble in it
    place("rural_asphalt_road",315,.55); c=Vector((-1.25,-.765,.31)); q0=math.radians(VIEW[0]); N,K=360,48; v,f=[],[]
    for i in range(N):
        q=2*math.pi*i/N
        for j in range(K):
            u=j/(K-1); r=.204+.102*u; y=-.098*math.sin(math.pi*(.18+.66*u))**.6-.004
            y+=.0022*sum(math.exp(-((u-k)/.022)**2) for k in(.16,.24,.74,.80)); d=(q-q0+math.pi)%(2*math.pi)-math.pi
            y-=.034*math.exp(-((d/.22)**2+((u-.55)/.34)**2)**1.7); v.append((c.x+r*math.cos(q),c.y+y,c.z+r*math.sin(q)))
    f=[(i*K+j,i*K+j+1,((i+1)%N)*K+j+1,((i+1)%N)*K+j) for i in range(N) for j in range(K-1)]
    me=bpy.data.meshes.new("w"); me.from_pydata(v,[],f); [setattr(z,"use_smooth",True) for z in me.polygons]; o=bpy.data.objects.new("w",me); bpy.context.collection.objects.link(o); me.materials.append(M("rubber",(.010,.010,.011),.42))
def bulge(t=.5):
    if not BUILT: bulge_build()
    c=Vector((-1.25,-.765,.31)); q0=math.radians(VIEW[0])
    tg=(c.x+.255*math.cos(q0),c.y-.08,c.z+.255*math.sin(q0)); e=ease(t); cam(mix(VIEW[1],VIEW[2],e),mix((-1.3,-.84,.46),(tg[0]+.02,tg[1],tg[2]+.02),e),mix(50,64,e),5.6)
def away(t=.4):
    sc,c=place("red_hill_curve",315); c.rotation_euler.z=math.pi; c.location.x=mix(0,5,t); spin(t,2.57); cam((-5.6,-2.3,.8),(c.location.x*.5,.1,1.25),34)
def cube(x,y,z,sx,sy,sz,m,b=.01):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z)); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,scale=True); d=o.modifiers.new("b","BEVEL"); d.width=b; d.segments=6; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def pipe(pts,r,m):
    u=bpy.data.curves.new("p","CURVE"); u.dimensions="3D"; u.bevel_depth=r; u.bevel_resolution=6; s=u.splines.new("BEZIER"); s.bezier_points.add(len(pts)-1)
    for b,p in zip(s.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type="AUTO"
    o=bpy.data.objects.new("p",u); bpy.context.collection.objects.link(o); u.materials.append(m); return o
def sticker_build():   # the door pillar, seen from beside the open driver's door
    sc=start("rural_asphalt_road",200,1,W,SA,TH); sc.view_settings.exposure=1.25; pt=M("pt",(0,.13,.075),.32,.5,1); rub=M("rub",(.012,.012,.013),.7); st=M("st",(.55,.55,.56),.25,1); dk=M("dk",(.02,.021,.023),.8); seat=M("seat",(.05,.052,.055),.9)
    cube(0,.05,0,.20,.1,2.4,pt,.022); cube(-.30,.10,0,.36,.12,2.4,pt,.035); cube(-.112,.10,0,.02,.1,2.4,rub,.004)          # pillar, rear door skin, the gap
    pipe([(.118,.02,-1.2),(.118,.02,0),(.118,.02,1.2)],.017,rub); cube(.62,.42,0,1.0,.5,2.6,dk,.05); cube(.46,.16,-.28,.46,.3,.9,seat,.12); cube(.44,.18,.42,.30,.2,.34,seat,.09)
    belt=M("belt",(.03,.03,.032),.9); b=cube(.20,.10,.25,.046,.004,1.2,belt,.001); b.rotation_euler=(0,math.radians(-9),0)
    z=.20; cube(0,-.004,z,.062,.008,.10,st,.006); pipe([(-.018,-.004,z+.028),(-.018,-.04,z+.024),(-.018,-.045,z),(-.018,-.04,z-.024),(-.018,-.004,z-.028)],.0048,st)
    for s in (-1,1): bpy.ops.mesh.primitive_cylinder_add(radius=.009,depth=.008,vertices=32,location=(.016,-.010,z+s*.03),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(st)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.0012,-.03),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.scale=(.150,.172,1); o.data.materials.append(M("label",(1,1,1),.35,0,.3,img=H+"/label.png"))
def sticker(t=.5):
    if not BUILT: sticker_build()
    e=ease(t); cam(mix((.36,-.95,.36),(.13,-.66,.06),e),mix((.03,0,.12),(.008,0,.02),e),mix(42,52,e),5.6)
if __name__=="__main__":
    a=sys.argv[1:]; W=int(a[2]) if len(a)>2 else 540; SA=int(a[3]) if len(a)>3 else 20; TH=int(a[4]) if len(a)>4 else 2; f=globals()[a[0]]; f(float(a[5])) if len(a)>5 else f(); save(os.path.abspath(a[1]))
