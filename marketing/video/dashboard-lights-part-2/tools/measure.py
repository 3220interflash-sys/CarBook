"""Where each symbol sits before and after a morph, read from the 3D scenes. Run inside Blender's Python; prints MORPH for transitions.py"""
import sys, runpy, math; sys.argv = ["film.py", "none"]; m = runpy.run_path("v4/film.py", run_name="x")
import bpy; from bpy_extras.object_utils import world_to_camera_view as wv; from mathutils import Vector
Q = {n: (b, a, e) for n, b, a, e in m["shots"]()}; sc = bpy.context.scene
def where(shot, name):
    b, a, e = Q[shot]; f = m["SETS"][b](shot, a, e); f(e - .04); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; bpy.context.view_layer.update(); o = [o for o in bpy.data.objects if o.name.split(".")[0] == name][0]
    p = [wv(sc, sc.camera, o.matrix_world @ Vector(c)) for c in o.bound_box]; x = [q[0] * 360 for q in p]; y = [(1 - q[1]) * 640 for q in p]; return round((min(x) + max(x)) / 2, 1), round((min(y) + max(y)) / 2, 1), round(max(x) - min(x), 1)
M = {k: (where("d_" + k, k), where(k, k)) for k in ("tpms", "abs", "airbag", "esc", "steer")}
x, y, w = M["steer"][1]; M["wheel"] = ((round(x - w / 2 + w * .389, 1), y, round(w * .778, 1)), where("wheel", "Torus")); print("MORPH =", M)
