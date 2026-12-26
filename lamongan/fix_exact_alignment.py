import bpy, math, os
from mathutils import Vector

base = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan"
scene = bpy.context.scene

# 1. Remove fictional/misplaced elements that made top-down look unlike Screenshot (1180)!
remove_prefixes = (
    "track_", "bed_", "path_west_east", "path_north_south",
    "path_diag_", "path_to_fountain", "ev_", "dash_south_",
    "alun_plaza_pusat", "ceremonial_plaza", "car_s1", "car_s2", "truck_s3"
)
removed = 0
for o in list(bpy.data.objects):
    if any(o.name.startswith(p) for p in remove_prefixes):
        bpy.data.objects.remove(o, do_unlink=True)
        removed += 1
print(f"REMOVED_FICTIONAL_OR_MISPLACED={removed}")

col_det = bpy.data.collections.get("alun_detail") or bpy.data.collections.new("alun_detail")
col_road = bpy.data.collections.get("jalan_raya") or bpy.data.collections.new("jalan_raya")
if col_det.name not in scene.collection.children:
    scene.collection.children.link(col_det)
if col_road.name not in scene.collection.children:
    scene.collection.children.link(col_road)

def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

def make_toon_mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = 'CONSTANT'
    cr = ramp.color_ramp
    r, g, b = rgb
    cr.elements[0].position = 0.0
    cr.elements[0].color = (r * 0.56, g * 0.54, b * 0.66, 1.0)
    e1 = cr.elements.new(0.36)
    e1.color = (r * 0.92, g * 0.90, b * 0.88, 1.0)
    cr.elements[1].position = 0.84
    cr.elements[1].color = (min(r * 1.08, 0.96), min(g * 1.06, 0.94), min(b * 1.02, 0.88), 1.0)
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    m.diffuse_color = (r * 0.92, g * 0.90, b * 0.88, 1.0)
    return m

def add_box(name, loc, scl, mat, col=col_det, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=(0, 0, math.radians(rot_z)))
    o = bpy.context.active_object
    o.name = name
    o.scale = scl
    o.data.materials.append(mat)
    link_only(o, col)
    return o

def add_cyl(name, loc, r, h, mat, col=col_det, segs=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=r, depth=h, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    link_only(o, col)
    return o

def move_obj(name, loc, rot_z=None, scale=None):
    o = bpy.data.objects.get(name)
    if not o:
        print(f"NOT_FOUND: {name}")
        return
    o.location = Vector(loc)
    if rot_z is not None:
        o.rotation_euler = (0.0, 0.0, math.radians(rot_z))
    if scale is not None:
        o.scale = Vector(scale)
    print(f"MOVED {name} -> {loc}")

m_paving = make_toon_mat("real_paving_cream", (0.78, 0.76, 0.70))
m_paving_dk = make_toon_mat("real_paving_dark", (0.38, 0.37, 0.37))
m_walk = make_toon_mat("real_walk_grey", (0.64, 0.62, 0.58))
m_line = make_toon_mat("road_white_line", (0.96, 0.96, 0.94))
m_yel = make_toon_mat("road_yellow_line", (0.96, 0.78, 0.18))
m_glass = make_toon_mat("car_glass", (0.20, 0.30, 0.42))
m_tire = make_toon_mat("car_tire", (0.12, 0.12, 0.13))
m_white = make_toon_mat("real_white", (0.96, 0.96, 0.95))
m_ev = make_toon_mat("real_ev_cyan", (0.16, 0.68, 0.82))

# === 2. REAL ALIGNMENT FROM Screenshot (1180).png ===
# (a) Masjid Agung rotated slightly (-8 deg) to match exact street/OSM grid angle!
mx, my = -134.72, 18.25
move_obj("masjid_bangunan", (mx, my, 0.10), rot_z=-8.0)

# (b) Bianglala -> exact West-North-Central spot seen in Screenshot (1180) (right of Masjid, below Pasar Tingkat)
move_obj("alun_bianglala", (-44.0, 22.0, 0.12), rot_z=8.0)

# (c) Monumen Pesawat Nomad TNI AL -> center-east green lawn (NO giant white octagon!)
move_obj("alun_monumen_pesawat", (28.0, 6.0, 0.18), rot_z=12.0)
# Compact realistic display apron directly under plane pedestal only
add_box("plane_small_pad", (28.0, 6.0, 0.15), (12.0, 8.0, 0.10), m_paving, rot_z=12.0)

# (d) Taman Baca Dinperpusda -> compact white octagonal pavilion SE of plane (~radius 6m)
tb_parts = [
    ("tb_deck", (28.0, -26.0, 0.28), (0.82, 0.82, 1.0)),
    ("tb_floor", (28.0, -26.0, 0.46), (0.82, 0.82, 1.0)),
    ("tb_inner", (28.0, -26.0, 1.65), (0.82, 0.82, 1.0)),
    ("tb_roof_cone", (28.0, -26.0, 5.15), (0.82, 0.82, 1.0)),
    ("tb_roof_cap", (28.0, -26.0, 6.85), (0.82, 0.82, 1.0)),
]
for nm, loc, scl in tb_parts:
    move_obj(nm, loc, scale=scl)
for i in range(8):
    ang = math.radians(i * 45)
    move_obj(f"tb_col_{i}", (28.0 + 5.2 * math.cos(ang), -26.0 + 5.2 * math.sin(ang), 2.15))

# (e) Menara Air 1924 -> slightly east along South plaza edge
wt_shift_x = 10.0
for o in bpy.data.objects:
    if o.name.startswith("wt_real_") or o.name.startswith("wt_slit_"):
        o.location.x += wt_shift_x

# (f) Ceremonial Dark-Paved Plaza -> NORTH-EAST quadrant directly north of plane (matches Screenshot 1180!)
add_box("real_ceremonial_ne", (42.0, 36.0, 0.14), (56.0, 42.0, 0.08), m_paving_dk, rot_z=-7.5)

# (g) Subtle Cream Sidewalk / Plaza Strip along SOUTH edge (Jl. Basuki Rahmat) & WEST edge (Jl. KH. Hasyim Ashari)
add_box("real_plaza_south", (-2.0, -68.0, 0.13), (156.0, 14.0, 0.08), m_paving, rot_z=-7.5)
add_box("real_plaza_west", (-74.0, -2.0, 0.13), (12.0, 128.0, 0.08), m_paving, rot_z=-7.5)
# Natural connecting walkways (no red square track!)
add_box("real_walk_mid_ew", (0.0, 4.0, 0.13), (132.0, 6.0, 0.06), m_walk, rot_z=-7.5)
add_box("real_walk_mid_ns", (28.0, -14.0, 0.13), (6.0, 118.0, 0.06), m_walk, rot_z=-7.5)
add_box("real_walk_plane_wt", (14.0, -32.0, 0.13), (5.0, 68.0, 0.06), m_walk, rot_z=22.0)

# (h) EV Charging Station -> moved to CORRECT South side across Jl. Basuki Rahmat (Pemkab courtyard!)
add_box("ev_pad_real", (12.0, -102.0, 0.14), (10.0, 6.0, 0.16), m_paving, rot_z=-7.5)
add_cyl("ev_p1_real", (8.0, -102.0, 1.9), 0.22, 3.5, m_white, segs=8)
add_cyl("ev_p2_real", (16.0, -102.0, 1.9), 0.22, 3.5, m_white, segs=8)
add_box("ev_roof_real", (12.0, -102.0, 3.8), (11.0, 6.8, 0.36), m_ev, rot_z=-7.5)

# (i) Fix Jl. Basuki Rahmat dashed yellow line & cars EXACTLY onto OSM asphalt strip!
p0 = Vector((-96.0, -76.5, 0.0))
p1 = Vector((86.0, -102.0, 0.0))
dv = p1 - p0
ang = math.degrees(math.atan2(dv.y, dv.x))
n = max(int(dv.length / 11.0), 1)
for i in range(n):
    t = (i + 0.5) / n
    p = p0 + dv * t
    add_box(f"dash_south_fixed_{i}", (p.x, p.y, 0.11), (4.5, 0.45, 0.04), m_yel, col=col_road, rot_z=ang)

def spawn_car(name, x, y, rot_z, body_rgb):
    root = bpy.data.objects.new(name, None)
    root.location = (x, y, 0.12)
    root.rotation_euler = (0, 0, math.radians(rot_z))
    col_road.objects.link(root)
    mb = make_toon_mat(f"car_fx_{name}", body_rgb)
    def part(pn, loc, scl, mat):
        o = add_box(f"{name}_{pn}", loc, scl, mat, col=col_road)
        o.parent = root
    part("body", (0.0, 0.0, 0.72), (4.2, 1.85, 0.86), mb)
    part("cabin", (-0.2, 0.0, 1.38), (2.3, 1.66, 0.72), mb)
    part("glass", (-0.2, 0.0, 1.38), (2.36, 1.70, 0.44), m_glass)
    for wx in (-1.3, 1.3):
        for wy in (-0.92, 0.92):
            part(f"w_{wx}_{wy}", (wx, wy, 0.36), (0.68, 0.26, 0.68), m_tire)

spawn_car("car_s1_fx", -50.0, -83.0, ang, (0.92, 0.24, 0.22))
spawn_car("car_s2_fx", -4.0, -89.5, ang + 180.0, (0.20, 0.56, 0.88))
spawn_car("car_s3_fx", 46.0, -96.5, ang, (0.96, 0.76, 0.18))

# === 3. SAVE & RENDER TOP-DOWN + ISOMETRIC COMPARISON ===
cam = scene.camera
def aim_and_render(loc, target, filepath, ortho_scale=None, lens=32):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base, "lamongan_toon_golden.blend"))
aim_and_render((-16, -4, 320), (-16, -4, 0), os.path.join(base, "render_fixed_top.png"), ortho_scale=330)
aim_and_render((150, -210, 145), (-22, -4, 10), os.path.join(base, "render_fixed_iso.png"))
print("DONE_FIX_EXACT_ALIGNMENT")
