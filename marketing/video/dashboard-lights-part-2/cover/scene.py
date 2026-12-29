"""Cover artwork for both reels: one giant warning light glowing on a night wall, the green car stopped under it.
<blender python> cover/scene.py <1|2> <out.png> [--w 1080] [--s 128]      then: node cover/cover.cjs"""
import sys, os, math, bpy
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(P); sys.path.insert(0, P + "/v4")
import film as F
from film import *
n, dst = sys.argv[1], sys.argv[2]
k, kind, col, size, x, z = {"1": ("eng", "amb", (1, .42, .03), 3.4, 0, -1.3), "2": ("airbag", "red", (1, .07, .03), 2.5, .05, -1.6)}[n]
F.reset(); M = F.M; M["sand"] = F.mat("sand", {"1": "#7A5A38", "2": "#74443A"}[n], .95, .5); M["road"] = F.mat("road", "#3A3430", .9, .3); M["white"] = F.mat("white", "#FFF1D0", .4, emit=5)
wall(); s = Sun(-46, 42, .28, .05, (.62, .74, 1)); s.l.angle = R(5); s.w[0].default_value = (.45, .58, .85, 1)
def area(loc_, rot_, sx, sy, e, c, vis=False):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = sx, sy; l.energy = e; l.color = c; o = bpy.data.objects.new("a", l); o.location = loc_; o.rotation_euler = [R(v) for v in rot_]; bpy.context.collection.objects.link(o); o.visible_camera = vis; return o
la = F.Lamp(kind, "#6B6157", {"1": 1.25, "2": 1.15}[n]); sg = F.sign(k, x, 3.1, z, size, la, .34, 0, .03); la.set(1); la.i["Emission Color"].default_value = {"1": (.9, .30, .004, 1), "2": (.95, .012, .008, 1)}[n]; la.i["Roughness"].default_value = .8; la.i["Coat Weight"].default_value = 0; la.i["Specular IOR Level"].default_value = .1
area((x, 3.35, z + .1), (90, 0, 0), size * .95, size * .7, {"1": 420, "2": 200}[n], col).rotation_euler = (R(-90), 0, 0)    # light thrown back on to the wall: the halo
area((x, 1.2, z + .4), (0, 0, 0), size, 1.6, 150, col)                                                    # and down on to the road and the car
GZ = -3.05; box(0, -6, -20, 30, 20, 20 + GZ, "road", b=.03); box(0, 2.6, GZ, 30, .35, .16, "sand", b=.03)
g, ws, _ = vehicle("car", 3.15); g.location = (-.12, .5, GZ + g["r"] + .03 - min(w.location[2] for w in ws))
area((-.2, -2.6, -.9), (52, 0, 0), 3.4, .5, 60, (.9, .95, 1))                                              # a cool rim so the car reads
sc = F.setup(); cam(0, -.35, 1, 1.0); sc.render.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Standard"; sc.render.filepath = dst; bpy.ops.render.render(write_still=True)
