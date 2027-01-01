"""Renders one shot as frames, building the scene only once. <blender python> anim.py <shot> <first> <step> <total> <outdir> [w] [s] [threads]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import scenes as s, bpy
n,a,st,N,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; s.W,s.SA,s.TH=[int(x) for x in (sys.argv[6:9] or (540,8,2))]
os.makedirs(out,exist_ok=True); f=getattr(s,n); f(a/(N-1)); sc=bpy.context.scene; sc.render.use_persistent_data=True; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=95
root=bpy.data.objects.get("car"); keep=(sc,root); s.place=lambda *k,**q:keep; s.start=lambda *k,**q:sc; s.load=lambda *k,**q:root; s.tarmac=lambda:None; s.road_text=lambda *k:None
class Ops:   # markings are already on the road
    pass
s.BUILT=True
for i in range(a,N,st):
    p=f"{out}/{i:04d}.jpg"
    if os.path.exists(p): continue
    o=sc.camera
    if i!=a: f(i/(N-1)); bpy.data.objects.remove(o)
    s.save(p)
