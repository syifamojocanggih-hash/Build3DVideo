import bpy, json, math, os
from mathutils import Vector

base = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan"
scene = bpy.context.scene

with open(os.path.join(base, "site_plan_meters.json"), "r", encoding="utf-8") as f:
    plan = json.load(f)

col_road = bpy.data.collections.get("jalan_raya") or bpy.data.collections.new("jalan_raya")
if col_road.name not in scene.collection.children:
    scene.collection.children.link(col_road)

# 1. Remove ALL crooked hard-coded road dashes, curbs, zebras, medians & cars
rm_prefixes = (
    "dash_", "bw_curb_", "zebra_", "lamongrejo_median",
    "car_", "truck_", "curb_south", "hedge_south", "curb_east", "hedge_east",
    "vlamp_", "umb_", "star_wire_", "star_l_", "bollard_"
)
removed = 0
for o in list(bpy.data.objects):
    if any(o.name.startswith(p) for p in rm_prefixes):
        bpy.data.objects.remove(o, do_unlink=True)
        removed += 1
print(f"REMOVED_CROOKED_ROAD_ITEMS={removed}")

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

def add_box(name, loc, scl, mat, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=(0, 0, math.radians(rot_z)))
    o = bpy.context.active_object
    o.name = name
    o.scale = scl
    o.data.materials.append(mat)
    link_only(o, col_road)
    return o

m_white = make_toon_mat("real_white", (0.96, 0.96, 0.95))
m_black = make_toon_mat("real_black", (0.12, 0.12, 0.13))
m_yel = make_toon_mat("road_yellow_line", (0.96, 0.78, 0.18))
m_median = make_toon_mat("real_median_green", (0.20, 0.56, 0.28))
m_glass = make_toon_mat("car_glass", (0.20, 0.30, 0.42))
m_tire = make_toon_mat("car_tire", (0.12, 0.12, 0.13))
m_lamp_brown = make_toon_mat("real_lamp_brown", (0.30, 0.17, 0.12))
m_lamp_glow = make_toon_mat("real_lamp_glow", (1.0, 0.95, 0.76))

# Helper: walk along an exact OSM polyline inside [-115, 115] x [-115, 110]
def walk_segments(highways, target_names, hw_width):
    segs = []
    for h in highways:
        nm = h.get("name", "")
        if nm not in target_names:
            continue
        pts = h["pts"]
        for i in range(len(pts) - 1):
            p0 = Vector((pts[i]["x"], pts[i]["y"], 0.0))
            p1 = Vector((pts[i + 1]["x"], pts[i + 1]["y"], 0.0))
            mid = (p0 + p1) * 0.5
            if abs(mid.x) > 130 or abs(mid.y) > 125:
                continue
            d = p1 - p0
            if d.length < 1.5:
                continue
            segs.append((nm, p0, p1, d.normalized(), d.length, hw_width.get(h["tags"].get("highway", ""), 6.0)))
    return segs

hw_w = {"primary": 11.0, "secondary": 9.0, "tertiary": 7.5, "residential": 4.8}
target_roads = {
    "Jalan K.H. Hasyim Asy'ari",
    "Jalan Jenderal Basuki Rahmad",
    "Jalan Lamongrejo",
    "Jalan K.H. Ahmad Dahlan",
}
segs = walk_segments(plan["highways"], target_roads, hw_w)
print(f"MATCHED_OSM_SEGMENTS={len(segs)}")

dash_idx = 0
curb_idx = 0
car_spots = []

for nm, p0, p1, u, seg_len, width in segs:
    ang = math.degrees(math.atan2(u.y, u.x))
    n = Vector((-u.y, u.x, 0.0))  # exact perpendicular unit normal
    half_w = width * 0.5
    is_major = nm in ("Jalan Lamongrejo", "Jalan Jenderal Basuki Rahmad")
    dash_mat = m_yel if is_major else m_white

    # 1. Exact centerline dashes (never leaves the asphalt!)
    step = 9.0
    count = max(int(seg_len / step), 1)
    for k in range(count):
        dist = (k + 0.5) * (seg_len / count)
        if dist < 2.0 or dist > seg_len - 2.0:
            continue
        cp = p0 + u * dist
        add_box(f"dash_osm_{dash_idx}", (cp.x, cp.y, 0.085), (min(4.0, seg_len * 0.45), 0.36, 0.025), dash_mat, rot_z=ang)
        dash_idx += 1

    # 2. Exact black-and-white curbs mathematically offset at ±(half_w + 0.30m)
    curb_step = 4.2
    cc = max(int(seg_len / curb_step), 1)
    for k in range(cc):
        dist = (k + 0.5) * (seg_len / cc)
        if dist < 1.5 or dist > seg_len - 1.5:
            continue
        cp = p0 + u * dist
        clen = (seg_len / cc) * 0.96
        mat_c = m_black if (curb_idx % 2 == 0) else m_white
        for side in (-1.0, 1.0):
            ep = cp + n * (side * (half_w + 0.28))
            add_box(f"curb_osm_{curb_idx}_{int(side)}", (ep.x, ep.y, 0.16), (clen, 0.50, 0.22), mat_c, rot_z=ang)
        curb_idx += 1

    # 3. Record clean vehicle spots on the right-hand lane (±2.1m from exact centerline)
    if seg_len >= 18.0 and len(car_spots) < 10 and -95 < (p0.x + p1.x) * 0.5 < 105:
        mid = (p0 + p1) * 0.5 + n * (2.1 if len(car_spots) % 2 == 0 else -2.1)
        c_ang = ang if len(car_spots) % 2 == 0 else ang + 180.0
        car_spots.append((mid.x, mid.y, c_ang, nm))

# 4. Spawn vehicles EXACTLY inside real OSM lanes!
car_colors = [
    (0.92, 0.24, 0.22), (0.20, 0.56, 0.88), (0.96, 0.76, 0.18), (0.94, 0.94, 0.90),
    (0.18, 0.70, 0.58), (0.96, 0.44, 0.16), (0.24, 0.62, 0.88), (0.88, 0.26, 0.34),
]
for idx, (cx, cy, c_ang, nm) in enumerate(car_spots):
    root = bpy.data.objects.new(f"car_osm_{idx}", None)
    root.location = (cx, cy, 0.08)
    root.rotation_euler = (0, 0, math.radians(c_ang))
    col_road.objects.link(root)
    mb = make_toon_mat(f"car_osm_mat_{idx}", car_colors[idx % len(car_colors)])
    def part(pn, loc, scl, mat):
        o = add_box(f"car_osm_{idx}_{pn}", loc, scl, mat)
        o.parent = root
    part("body", (0.0, 0.0, 0.68), (4.0, 1.80, 0.82), mb)
    part("cabin", (-0.2, 0.0, 1.30), (2.2, 1.62, 0.68), mb)
    part("glass", (-0.2, 0.0, 1.30), (2.26, 1.66, 0.40), m_glass)
    for wx in (-1.25, 1.25):
        for wy in (-0.88, 0.88):
            part(f"w_{wx}_{wy}", (wx, wy, 0.34), (0.64, 0.24, 0.64), m_tire)

# 5. Reposition west pergola tunnel cleanly INSIDE the Alun-alun sidewalk (no road overlap!)
for o in bpy.data.objects:
    if o.name.startswith("pergola_hoop_") or o.name.startswith("pergola_bar_"):
        o.location.x += 5.5

# Save & re-render crisp top-down + west-road close-up!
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
aim_and_render((-16, -4, 320), (-16, -4, 0), os.path.join(base, "render_roads_clean_top.png"), ortho_scale=330)
aim_and_render((-86, -40, 12.0), (-82, 22, 3.0), os.path.join(base, "render_roads_clean_west.png"), lens=28)

print(f"DONE_ROADS_FROM_OSM dashes={dash_idx} curbs={curb_idx} cars={len(car_spots)}")
