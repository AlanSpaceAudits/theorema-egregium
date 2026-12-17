"""M'Sabiha and Tetica: ground arc s, each station's level plane and plumb line, the plumb lines to their zenith
stars and to the centre, theta at the centre, and the two level planes meeting at the same angle theta.
theta drawn x20 (2.03 deg shown as 40 deg). Frames to cap/theta_raw.
blender -b --factory-startup -P theta_planes.py -- [--samples 32] [--step 1]"""
import bpy, bmesh, sys, os, math, mathutils
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(n, d=None): return argv[argv.index(n) + 1] if n in argv else d
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cap", "theta_raw"); os.makedirs(OUT, exist_ok=True)
FPS, T, STEP = 30, 18.0, int(arg("--step", 1))
TH = math.radians(40.0)          # theta shown (2.029 deg x ~20)

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = int(arg("--samples", 32))
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = "Standard"
sc.world = bpy.data.worlds.new("W"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.009, 1)

def mat(name, col, alpha=1.0, emit=0.0):
    m = bpy.data.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Alpha"].default_value = alpha; b.inputs["Roughness"].default_value = 0.5
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
        if emit < 2: b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0
    return m
def obj(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def rod(name, a, b, r, m):   # origin at a, grows toward b with scale.z
    a, b = Vector(a), Vector(b); L = (b - a).length; bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=L)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, L / 2))
    o = obj(name, bm, m); o.location = a; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (b - a).to_track_quat("Z", "Y"); return o
def tube(name, pts, r, m):   # polyline tube, revealed by a build modifier
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); cu.materials.append(m); return o
def sphere_pt(name, p, r, m):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=r); o = obj(name, bm, m); o.location = p; return o

bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=1.0)
for f in bm.faces: f.smooth = True
obj("Earth", bm, mat("EarthM", (0.05, 0.1, 0.18), 0.5))

CY, AM, GO, WH = (0.02, 0.55, 1.0), (1.0, 0.32, 0.0), (1.0, 0.72, 0.05), (1.0, 1.0, 1.0)
P1 = Vector((math.sin(-TH / 2), 0, math.cos(-TH / 2))); P2 = Vector((math.sin(TH / 2), 0, math.cos(TH / 2)))
dots = [sphere_pt("Dot1", P1, 0.022, mat("D1", WH, 1, 6)), sphere_pt("Dot2", P2, 0.022, mat("D2", WH, 1, 6))]
# ground arc s along the surface
arc = [tuple((P1 * math.cos(t) + Vector((math.cos(-TH / 2), 0, -math.sin(-TH / 2))) * math.sin(t)) * 1.004) for t in [TH * i / 60 for i in range(61)]]
s_arc = tube("GroundArc", arc, 0.012, mat("GA", GO, 1, 4))
# level planes
planes = []
for i, (p, c) in enumerate(((P1, CY), (P2, AM))):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.34)
    o = obj(f"Level{i}", bm, mat(f"LM{i}", c, 0.5, 0.75)); o.location = p; o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = p.to_track_quat("Z", "Y"); planes.append(o)
# plumb lines: down to the centre and up to the zenith star
down = [rod(f"Down{i}", p, (0, 0, 0), 0.006, mat(f"PD{i}", c, 1, 1.6)) for i, (p, c) in enumerate(((P1, CY), (P2, AM)))]
up = [rod(f"Up{i}", p, p * 3.2, 0.006, mat(f"PU{i}", c, 1, 1.6)) for i, (p, c) in enumerate(((P1, CY), (P2, AM)))]
stars = [sphere_pt(f"Zen{i}", p * 3.25, 0.05, mat(f"ZS{i}", WH, 1, 12)) for i, p in enumerate((P1, P2))]
# background stars on a far shell
import random; random.seed(3); SM = mat("Stars", (0.8, 0.85, 1.0), 1, 3)
for k in range(260):
    v = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
    if v.z < -0.3: continue
    sphere_pt(f"S{k}", v * 9.0, 0.012 + 0.012 * random.random(), SM)
# theta at the centre and between the zenith directions
def angle_arc(name, c, a, b, r, m):
    a, b = (Vector(a) - Vector(c)).normalized(), (Vector(b) - Vector(c)).normalized(); w = a.angle(b)
    n = (b - a * a.dot(b)).normalized()
    return tube(name, [tuple(Vector(c) + (a * math.cos(w * i / 40) + n * math.sin(w * i / 40)) * r) for i in range(41)], 0.008, m)
WM = mat("WM", WH, 1, 5)
th_c = angle_arc("ThetaCentre", (0, 0, 0), P1, P2, 0.42, WM)
# the two level planes meet on a line above the midpoint; the angle between them there is theta as well
X = Vector((0, 0, 1 / math.cos(TH / 2)))
ext = []
for i, p in enumerate((P1, P2)):
    ext.append(rod(f"Ext{i}", p, X, 0.004, mat(f"EX{i}", (CY, AM)[i], 1, 2)))
t1 = (P1 - X).normalized(); t2 = (P2 - X).normalized()
th_x = angle_arc("ThetaPlanes", X, X + t1, X + t2, 0.28, WM)
# 180 - theta at the meeting line is the outside; the drawn arc spans the inside angle 180 - theta, so draw the supplement wedge
beyond = rod("Beyond", X, X - t1 * 0.38, 0.004, mat("BY", CY, 1, 2))
th_x2 = angle_arc("ThetaPlanes2", X, X - t1, X + t2, 0.28, WM)
bpy.data.objects.remove(th_x)
for nm, loc, e in (("Key", (3, -3, 4), 250), ("Fill", (-4, -1, 2), 60), ("Rim", (0, 4, 3), 150)):
    L = bpy.data.lights.new(nm, "AREA"); L.energy = e; L.size = 3; lo = bpy.data.objects.new(nm, L); sc.collection.objects.link(lo)
    lo.location = loc; lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 40; cam.data.shift_x = -0.18

ease = lambda u: u * u * (3 - 2 * u)
def seg(t, a, b): return ease(min(max((t - a) / (b - a), 0), 1))
def grow(o, k): o.hide_render = k <= 0.001; o.scale = (1, 1, max(k, 1e-3))
def tube_k(o, k): o.hide_render = k <= 0.001; o.data.bevel_factor_end = max(k, 1e-3)
def pop(o, k): o.hide_render = k <= 0.001; o.scale = (max(k, 1e-3),) * 3
for f in range(int(T * FPS)):
    t = f / FPS
    az = math.radians(-95 + 25 * t / T); el = math.radians(10 + 8 * seg(t, 9, 11) + 14 * seg(t, 11, 13))
    k1, k2, k3 = seg(t, 4.6, 6.6), seg(t, 8.4, 10.0), seg(t, 10.8, 12.4)
    target = Vector((0, 0, 0.35)).lerp(Vector((0, 0, 1.6)), k1).lerp(Vector((0, 0, 0.5)), k2).lerp(X, k3)
    dist = (7.5 + 2.5 * k1) * (1 - k2) + 5.0 * k2; dist = dist * (1 - k3) + 2.2 * k3
    cam.location = target + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * dist
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    for d in dots: pop(d, seg(t, 0.3, 1.0))
    tube_k(s_arc, seg(t, 1.2, 3.2))
    for i, p in enumerate(planes): pop(p, seg(t, 3.4 + 0.5 * i, 4.6 + 0.5 * i))
    for i in range(2): grow(up[i], seg(t, 5.0, 6.8)); pop(stars[i], seg(t, 6.6, 7.2)); grow(down[i], seg(t, 7.4, 9.0))
    tube_k(th_c, seg(t, 9.0, 10.2))
    for e in ext: grow(e, seg(t, 11.0, 12.6))
    grow(beyond, seg(t, 12.4, 12.9))
    tube_k(th_x2, seg(t, 12.6, 13.6))
    if f % STEP: continue
    fp = os.path.join(OUT, f"f{f:05d}.png")
    if not os.path.exists(fp): sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
print("frames", int(T * FPS))
