"""Three stations on a sphere, each with its plumb line and its level (tangent) plane; the planes are not parallel
and each pair meets in a line. Frames to cap/tplanes_raw.
blender -b --factory-startup -P tangent_planes.py -- [--samples 16] [--step 1]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(n, d=None): return argv[argv.index(n) + 1] if n in argv else d
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cap", "tplanes_raw"); os.makedirs(OUT, exist_ok=True)
FPS, T, STEP = 30, 15.0, int(arg("--step", 1))

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = int(arg("--samples", 32))
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = "Standard"
sc.world = bpy.data.worlds.new("W"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.008, 0.012, 1)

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
def rod(name, a, b, r, m):
    a, b = Vector(a), Vector(b); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=(b - a).length)
    o = obj(name, bm, m); o.location = (a + b) / 2; o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (b - a).to_track_quat("Z", "Y"); return o

bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1.0)
for f in bm.faces: f.smooth = True
obj("Sphere", bm, mat("SphereM", (0.05, 0.1, 0.18), 0.55))

COL = [(0.02, 0.55, 1.0), (1.0, 0.32, 0.0), (0.9, 0.02, 0.35)]
P = [Vector((math.sin(math.radians(30)) * math.cos(math.radians(a)), math.sin(math.radians(30)) * math.sin(math.radians(a)),
             math.cos(math.radians(30)))) for a in (-80, 40, 160)]
planes, plumbs, dots = [], [], []
for i, (p, c) in enumerate(zip(P, COL)):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.62)
    o = obj(f"Plane{i}", bm, mat(f"PlaneM{i}", c, 0.5, 0.75)); o.location = p; o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = p.to_track_quat("Z", "Y"); planes.append(o)
    plumbs.append(rod(f"Plumb{i}", (0, 0, 0), p * 1.25, 0.006, mat(f"PlumbM{i}", c, 1, 1.6)))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.025)
    d = obj(f"Dot{i}", bm, mat(f"DotM{i}", (1, 1, 1), 1, 6)); d.location = p; dots.append(d)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.03)
ctr = obj("Centre", bm, mat("CtrM", (1, 1, 1), 1, 4))

# intersection line of each pair of tangent planes n.x = 1, clipped to the stretch between the two stations
LM = mat("LineM", (1.0, 1.0, 1.0), 1, 5)
lines = []
for i, j in ((0, 1), (1, 2), (2, 0)):
    n1, n2 = P[i], P[j]; d = n1.cross(n2).normalized(); m = (n1 + n2) / 2
    # point on the line nearest m: x = m + a n1 + b n2 with n1.x = n2.x = 1
    c12 = n1.dot(n2); r1 = 1 - n1.dot(m); r2 = 1 - n2.dot(m)
    a = (r1 - c12 * r2) / (1 - c12 * c12); b = (r2 - c12 * r1) / (1 - c12 * c12)
    x0 = m + n1 * a + n2 * b
    lines.append((x0, d))
import mathutils
APEX = mathutils.Matrix((P[0], P[1], P[2])).inverted() @ Vector((1, 1, 1))   # the one point on all three planes
lines = [rod(f"Line{k}", APEX, x0 + (x0 - APEX).normalized() * 0.3, 0.013, LM) for k, (x0, d) in enumerate(lines)]
for L in lines:   # origin moved to the apex end so the line grows outward from the apex
    h = (L.location - APEX).length; L.data.transform(mathutils.Matrix.Translation((0, 0, h))); L.location = APEX
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.03)
apx = obj("Apex", bm, mat("ApxM", (1.0, 1.0, 1.0), 1, 5)); apx.location = APEX

for nm, loc, e in (("Key", (3, -3, 4), 250), ("Fill", (-4, -1, 2), 60), ("Rim", (0, 4, 3), 150)):
    L = bpy.data.lights.new(nm, "AREA"); L.energy = e; L.size = 3; lo = bpy.data.objects.new(nm, L); sc.collection.objects.link(lo)
    lo.location = loc; lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50; cam.data.shift_x = -0.2

ease = lambda u: u * u * (3 - 2 * u)
def seg(t, a, b): return ease(min(max((t - a) / (b - a), 0), 1))
def show(o, k, s=None):
    o.hide_render = k <= 0.001; o.scale = (s if s is not None else k,) * 3
for f in range(int(T * FPS)):
    t = f / FPS
    az = math.radians(-60 + 70 * t / T); el = math.radians(58 - 14 * seg(t, 8, 13))
    cam.location = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * 7.2 + Vector((0, 0, 0.3))
    cam.rotation_euler = (Vector((0, 0, 0.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    for i in range(3):
        k = seg(t, 1.0 + 0.4 * i, 1.8 + 0.4 * i); show(dots[i], k); show(plumbs[i], 1, None); plumbs[i].scale = (1, 1, max(k, 1e-3)); plumbs[i].hide_render = k <= 0.001
        plumbs[i].location = P[i] * 0.625 * k  # grows outward from the centre
        show(planes[i], seg(t, 3.2 + 1.3 * i, 4.2 + 1.3 * i))
        show(lines[i], 1); lines[i].scale = (1, 1, max(seg(t, 8.0 + 0.6 * i, 9.2 + 0.6 * i), 1e-3)); lines[i].hide_render = t < 8.0 + 0.6 * i
    show(ctr, seg(t, 0.8, 1.4)); show(apx, seg(t, 9.6, 10.2))
    if f % STEP: continue
    fp = os.path.join(OUT, f"f{f:05d}.png")
    if not os.path.exists(fp):
        sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
print("frames", int(T * FPS))
