import bpy, bmesh, math, os
from mathutils import Vector, Matrix

base = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan"
models_dir = os.path.join(base, "models")
scene = bpy.context.scene

# Ensure collection bangunan_utama exists & is clean
col_b = bpy.data.collections.get("bangunan_utama") or bpy.data.collections.new("bangunan_utama")
if col_b.name not in scene.collection.children:
    scene.collection.children.link(col_b)
for o in list(col_b.objects):
    bpy.data.objects.remove(o, do_unlink=True)

# Cleanly hide ref_satelit? No, keep it visible OR verify both! Let's keep ref_satelit visible under Z=0.10.
def make_mat(name, rgb, rough=0.80, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    m.diffuse_color = (*rgb, 1.0)
    return m

def bm_box(name, loc, scl, mat, rot_deg=(0, 0, 0), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=scl, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    o.data.materials.clear()
    o.data.materials.append(mat)
    col_b.objects.link(o)
    if parent:
        o.parent = parent
    return o

def bm_cone(name, loc, r1, r2, h, segs, mat, rot_deg=(0, 0, 0), scl=(1, 1, 1), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.scale(bm, vec=scl, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    o.data.materials.clear()
    o.data.materials.append(mat)
    col_b.objects.link(o)
    if parent:
        o.parent = parent
    return o

def bm_sphere(name, loc, r, segs, rings, mat, scl=(1, 1, 1), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    bmesh.ops.scale(bm, vec=scl, verts=bm.verts)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    o.location = loc
    o.data.materials.clear()
    o.data.materials.append(mat)
    col_b.objects.link(o)
    if parent:
        o.parent = parent
    return o

def get_center(name, fallback):
    o = bpy.data.objects.get(name)
    if not o:
        return fallback
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (sum(v.x for v in bb) / 8.0, sum(v.y for v in bb) / 8.0)

def import_glb(filename, prefix, loc, rot_z=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(models_dir, filename))
    imp = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(prefix, None)
    root.location = (loc[0], loc[1], loc[2])
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z))
    col_b.objects.link(root)
    for o in imp:
        o.name = f"{prefix}_{o.name}"
        if o.parent is None:
            o.parent = root
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col_b.objects.link(o)
    return root, imp

# === Real LMG SS Palette ===
m_cream    = make_mat("b2_cream", (0.94, 0.92, 0.87), 0.80)
m_white    = make_mat("b2_white", (0.96, 0.96, 0.95), 0.72)
m_grey     = make_mat("b2_grey_pat", (0.62, 0.63, 0.64), 0.82)
m_charcoal = make_mat("b2_charcoal", (0.20, 0.21, 0.23), 0.78)
m_emerald  = make_mat("b2_emerald", (0.05, 0.30, 0.22), 0.68)
m_roof_msj = make_mat("b2_roof_msj", (0.07, 0.26, 0.20), 0.74)
m_teal     = make_mat("b2_teal_dome", (0.08, 0.38, 0.30), 0.62)
m_gold     = make_mat("b2_gold", (0.88, 0.70, 0.22), 0.34, 0.82)
m_wood     = make_mat("b2_wood", (0.44, 0.22, 0.14), 0.76)
m_terra    = make_mat("b2_terra", (0.68, 0.32, 0.20), 0.78)
m_sky_blue = make_mat("b2_sky_blue", (0.14, 0.44, 0.84), 0.72)
m_paving   = make_mat("b2_paving_dk", (0.36, 0.35, 0.36), 0.90)
m_green_in = make_mat("b2_green_in", (0.18, 0.48, 0.30), 0.76)

# === 1. MASJID AGUNG LAMONGAN ===
mcx, mcy = get_center("SAT_masjid_main", (-167.0, 16.0))
msj = bpy.data.objects.new("MASJID_AGUNG", None)
msj.location = (mcx, mcy, 0.25)
msj.rotation_euler = (0.0, 0.0, math.radians(-8.0))
col_b.objects.link(msj)

bm_box("msj_plinth", (0, 0, 0.4), (56.0, 42.0, 0.8), m_grey, parent=msj)
bm_box("msj_hall", (-4.0, 0, 4.4), (44.0, 36.0, 7.6), m_cream, parent=msj)
for idx, (r1, r2, zc, dz) in enumerate([(31.5, 19.5, 9.6, 3.0), (20.5, 11.5, 12.4, 2.8), (12.2, 1.0, 15.2, 3.0)]):
    bm_cone(f"msj_atap_{idx+1}", (-4.0, 0, zc), r1, r2, dz, 4, m_roof_msj, rot_deg=(0, 0, 45), scl=(1.0, 0.82, 1.0), parent=msj)
bm_cone("msj_mustaka_b", (-4.0, 0, 16.9), 0.7, 0.7, 0.7, 8, m_gold, parent=msj)
bm_cone("msj_mustaka_tip", (-4.0, 0, 18.2), 0.75, 0.1, 2.0, 8, m_gold, parent=msj)

bm_box("msj_serambi_roof", (21.5, 0, 8.2), (9.5, 38.0, 1.0), m_cream, parent=msj)
bm_box("msj_iwan_frame", (26.2, 0, 5.6), (2.2, 10.6, 10.4), m_emerald, parent=msj)
bm_box("msj_iwan_gold_t", (27.35, 0, 9.6), (0.2, 9.4, 1.6), m_gold, parent=msj)
bm_box("msj_iwan_gold_l", (27.35, -4.5, 4.9), (0.2, 0.75, 8.6), m_gold, parent=msj)
bm_box("msj_iwan_gold_r", (27.35, 4.5, 4.9), (0.2, 0.75, 8.6), m_gold, parent=msj)
bm_box("msj_iwan_arch", (26.85, 0, 4.3), (1.1, 7.6, 7.6), m_gold, parent=msj)
bm_box("msj_iwan_door", (27.38, 0, 2.7), (0.26, 4.6, 4.6), m_wood, parent=msj)
bm_cone("msj_medallion", (27.55, 0, 6.2), 1.15, 1.15, 0.2, 16, m_emerald, rot_deg=(0, 90, 0), parent=msj)
bm_cone("msj_med_ring", (27.58, 0, 6.2), 0.90, 0.90, 0.22, 16, m_gold, rot_deg=(0, 90, 0), parent=msj)

for wy in [-16.0, -11.6, -7.8, 7.8, 11.6, 16.0]:
    bm_box(f"msj_pil_{wy}", (25.8, wy, 4.2), (0.85, 1.0, 7.4), m_charcoal, parent=msj)
for wy in [-13.8, -9.7, 9.7, 13.8]:
    bm_box(f"msj_mash_{wy}", (25.5, wy, 4.4), (0.3, 2.6, 4.2), m_grey, parent=msj)
    bm_box(f"msj_win_{wy}", (25.6, wy, 4.4), (0.35, 2.1, 3.5), m_wood, parent=msj)

for dy in [-12.0, 12.0]:
    bm_cone(f"msj_drum_{dy}", (19.5, dy, 9.6), 2.5, 2.5, 2.2, 8, m_cream, parent=msj)
    bm_sphere(f"msj_dome_{dy}", (19.5, dy, 12.0), 2.65, 14, 10, m_teal, scl=(1.0, 1.0, 1.18), parent=msj)
    bm_cone(f"msj_fin_{dy}", (19.5, dy, 15.6), 0.14, 0.14, 1.6, 8, m_gold, parent=msj)

# === 2. TWIN 53m MINARETS ===
for side, oname, fallback in [("utara", "SAT_menara_u", (-137.0, 31.0)), ("selatan", "SAT_menara_s", (-139.0, -3.0))]:
    tx, ty = get_center(oname, fallback)
    mr = bpy.data.objects.new(f"MENARA_{side.upper()}_53m", None)
    mr.location = (tx, ty, 0.25)
    mr.rotation_euler = (0.0, 0.0, math.radians(-8.0))
    col_b.objects.link(mr)
    bm_box(f"mn_{side}_ped", (0, 0, 7.0), (5.8, 5.8, 14.0), m_grey, parent=mr)
    for dx in (-2.9, 2.9):
        for dy in (-2.9, 2.9):
            bm_box(f"mn_{side}_tr_{dx}_{dy}", (dx, dy, 7.0), (0.65, 0.65, 14.2), m_charcoal, parent=mr)
    bm_box(f"mn_{side}_cap", (0, 0, 14.2), (6.8, 6.8, 0.8), m_cream, parent=mr)
    bm_cone(f"mn_{side}_shaft", (0, 0, 30.0), 2.15, 2.15, 32.0, 16, m_white, parent=mr)
    for idx, bz in enumerate([19.0, 24.5, 30.0, 35.5, 41.0, 45.8]):
        bm_cone(f"mn_{side}_r_{idx}", (0, 0, bz), 3.05 - idx * 0.08, 3.05 - idx * 0.08, 0.65, 16, m_grey, parent=mr)
        bm_cone(f"mn_{side}_rl_{idx}", (0, 0, bz + 0.55), 2.88 - idx * 0.08, 2.88 - idx * 0.08, 0.45, 16, m_white, parent=mr)
    bm_sphere(f"mn_{side}_dome", (0, 0, 48.2), 2.35, 14, 10, m_teal, scl=(1.0, 1.0, 1.32), parent=mr)
    bm_cone(f"mn_{side}_sp", (0, 0, 51.9), 0.14, 0.14, 2.4, 8, m_gold, parent=mr)

# === 3. PANGGUNG / PENDOPO UTARA (3 Javanese Joglo terracotta buildings) ===
for key, oname, w, h, zwall, zroof in [
    ("pendopo_c", "SAT_pendopo_utara_c", 16.0, 14.0, 4.6, 4.2),
    ("pendopo_w", "SAT_pendopo_utara_w", 20.0, 10.0, 3.8, 3.2),
    ("pendopo_e", "SAT_pendopo_utara_e", 18.0, 10.0, 3.8, 3.2),
]:
    px, py = get_center(oname, (-10.0, 74.0))
    bm_box(f"{key}_base", (px, py, 0.45), (w, h, 0.5), m_grey, rot_deg=(0, 0, -8.0))
    bm_box(f"{key}_wall", (px, py, 0.7 + zwall * 0.5), (w * 0.88, h * 0.86, zwall), m_cream, rot_deg=(0, 0, -8.0))
    bm_cone(f"{key}_roof", (px, py, 0.7 + zwall + zroof * 0.5), max(w, h) * 0.72, 1.2, zroof, 4, m_terra, rot_deg=(0, 0, 37.0), scl=(w / max(w, h), h / max(w, h), 1.0))

# === 4. LAPANGAN UPACARA & TENDA TIMUR ===
ucx, ucy = get_center("SAT_lapangan_upacara", (-2.0, 38.0))
bm_box("LAPANGAN_UPACARA", (ucx, ucy, 0.30), (54.0, 44.0, 0.16), m_paving, rot_deg=(0, 0, -8.0))

tcx, tcy = get_center("SAT_tenda_timur", (22.0, 22.0))
bm_box("tenda_base", (tcx, tcy, 0.38), (14.0, 14.0, 0.24), m_grey, rot_deg=(0, 0, -8.0))
for dx in (-5.6, 5.6):
    for dy in (-5.6, 5.6):
        bm_cone(f"tenda_p_{dx}_{dy}", (tcx + dx, tcy + dy, 2.5), 0.22, 0.22, 4.2, 8, m_white)
bm_cone("tenda_roof", (tcx, tcy, 5.8), 10.5, 0.8, 2.6, 4, m_white, rot_deg=(0, 0, 37.0))

# === 5. TAMAN BACA DINPERPUSDA ===
tbx, tby = get_center("SAT_taman_baca", (-20.0, -34.0))
bm_cone("tb_deck", (tbx, tby, 0.42), 8.2, 8.2, 0.42, 8, m_grey)
bm_cone("tb_inner", (tbx, tby, 1.8), 3.4, 3.4, 2.5, 8, m_green_in)
for i in range(8):
    ang = math.radians(i * 45)
    bm_cone(f"tb_col_{i}", (tbx + 6.4 * math.cos(ang), tby + 6.4 * math.sin(ang), 2.3), 0.30, 0.30, 3.5, 8, m_white)
bm_cone("tb_roof", (tbx, tby, 5.35), 9.0, 0.8, 2.8, 8, m_white)
bm_cone("tb_cap", (tbx, tby, 7.05), 2.2, 0.25, 1.1, 8, m_green_in)

# === 6. MENARA AIR 1924 (White & Sky-Blue Chalice Tower) ===
wx, wy = get_center("SAT_menara_air", (-36.0, -74.0))
bm_cone("wt_base", (wx, wy, 1.5), 4.2, 4.2, 2.6, 8, m_sky_blue)
bm_cone("wt_shaft", (wx, wy, 7.7), 3.35, 3.35, 10.0, 8, m_white)
for i in range(4):
    ang = math.radians(i * 90 + 22.5)
    bm_box(f"wt_slit_{i}", (wx + 3.25 * math.cos(ang), wy + 3.25 * math.sin(ang), 8.3), (0.32, 0.52, 2.8), m_charcoal, rot_deg=(0, 0, i * 90 + 22.5))
bm_cone("wt_collar", (wx, wy, 12.9), 3.85, 3.85, 0.65, 8, m_sky_blue)
bm_cone("wt_flare", (wx, wy, 13.9), 3.8, 4.9, 1.6, 8, m_white)
bm_cone("wt_tank", (wx, wy, 16.5), 4.9, 4.9, 3.8, 8, m_white)
bm_cone("wt_crown", (wx, wy, 18.7), 5.15, 5.15, 1.05, 8, m_sky_blue)
bm_cone("wt_top", (wx, wy, 19.3), 4.6, 4.6, 0.35, 8, m_grey)

# === 7. BIANGLALA & PESAWAT NOMAD TNI AL ===
bx, by = get_center("SAT_bianglala", (-82.0, 38.0))
fw_r, fw_objs = import_glb("alun_bianglala.glb", "BIANGLALA_REAL", (bx, by, 0.25), rot_z=8.0)
for o in fw_objs:
    for slot in o.material_slots:
        if slot.material and "fw_blue" in slot.material.name:
            slot.material = m_white

px, py = get_center("SAT_pesawat", (-20.0, 4.0))
import_glb("alun_pesawat.glb", "PESAWAT_NOMAD_REAL", (px, py, 0.25), rot_z=12.0)

# === 8. SUN, SAVE & 3 VERIFICATION RENDERS ===
if not bpy.data.objects.get("Sun_Day"):
    bpy.ops.object.light_add(type='SUN', location=(80, -100, 150))
    sun = bpy.context.active_object
    sun.name = "Sun_Day"
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(46), math.radians(14), math.radians(32))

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

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base, "lamongan_buildings_v1.blend"))
aim_and_render((-35.0, 2.0, 320.0), (-35.0, 2.0, 0.0), os.path.join(base, "render_bldg_top.png"), ortho_scale=310.0)
aim_and_render((110.0, -190.0, 125.0), (-55.0, 6.0, 10.0), os.path.join(base, "render_bldg_iso.png"))
aim_and_render((-92.0, 8.0, 6.5), (-142.0, 16.0, 14.0), os.path.join(base, "render_bldg_masjid.png"), lens=26)

print(f"DONE_BUILDINGS_BMESH objects={len(col_b.objects)}")
