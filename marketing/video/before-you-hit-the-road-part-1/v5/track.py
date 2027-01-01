"""Writes where the labelled parts sit on screen in every frame (track.json). <blender python> track.py"""
import sys,os,json,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import scenes as s,bpy,clock; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as w2c
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1080,1920; s.place=s.start=lambda *a,**k:sc; s.load=lambda *a,**k:None; s.BUILT=True
def px(p): bpy.context.view_layer.update(); q=w2c(sc,sc.camera,Vector(p)); return [round(q.x*1080,1),round((1-q.y)*1920,1)]
def ray(n,t,x,y,plane):   # the spot at height/width x,y of the frame, on the plane Y=plane
    getattr(s,n)(t); bpy.context.view_layer.update(); c=sc.camera; f=c.data.view_frame(scene=sc); X0,X1=min(v.x for v in f),max(v.x for v in f); Y0,Y1=min(v.y for v in f),max(v.y for v in f); d=c.matrix_world.to_quaternion()@Vector((X0+(X1-X0)*x/1080,Y1-(Y1-Y0)*y/1920,f[0].z)); o=c.matrix_world.translation; return o+d*((plane-o.y)/d.y)
q0=math.radians(s.VIEW[0]); L=lambda u,v:(-.075+.150*u,-.0012,-.03+.086-.172*v)
PT={"pillar_spot":[ray("pillar_spot",.5,428,y,.80) for y in(860,1010,1160)],"bulge":[(-1.25+.262*math.cos(q0),-.765-.12,.31+.262*math.sin(q0))],"sticker":[L(u,v) for v in(.50,.70,.72,.86) for u in(.03,.97)]}
T={}
for n,P in PT.items():
    N=clock.frames(n); T[n]=[]
    for i in range(N): getattr(s,n)(i/(N-1)); T[n].append([px(p) for p in P]); bpy.data.objects.remove(sc.camera)
json.dump(T,open(H+"/track.json","w")); print({n:(v[0],v[-1]) for n,v in T.items()})
