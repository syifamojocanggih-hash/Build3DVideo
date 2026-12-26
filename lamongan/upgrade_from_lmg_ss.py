import bpy, math, os
from mathutils import Vector

base = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan"
scene = bpy.context.scene

col_real = bpy.data.collections.get("lmg_ss_upgrade") or bpy.data.collections.new("lmg_ss_upgrade")
if col_real.name not in scene.collection.children:
    scene.collection.children.link(col_real)
for o in list(col_real.objects):
    bpy.data.objects.remove(o, do_unlink=True)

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

def add_box(name, loc, scl, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=tuple(math.radians(a) for a in rot))
    o = bpy.context.active_object
    o.name = name
    o.scale = scl
    o.data.materials.append(mat)
    link_only(o, col_real)
    return o

def add_cyl(name, loc, r, h, mat, segs=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=r, depth=h, location=loc, rotation=tuple(math.radians(a) for a in rot))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    link_only(o, col_real)
    return o

def add_sphere(name, loc, r, mat, segs=12, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    link_only(o, col_real)
    return o

# === Real LMG SS Color Palette ===
m_emerald = make_toon_mat("real_emerald", (0.05, 0.30, 0.22))
m_teal_dome = make_toon_mat("real_teal_dome", (0.08, 0.38, 0.30))
m_gold = make_toon_mat("real_gold", (0.88, 0.70, 0.22))
m_charcoal = make_toon_mat("real_charcoal", (0.20, 0.21, 0.23))
m_cream = make_toon_mat("real_cream", (0.93, 0.91, 0.87))
m_grey_pat = make_toon_mat("real_grey_pat", (0.62, 0.63, 0.64))
m_wood_door = make_toon_mat("real_wood_door", (0.44, 0.22, 0.14))
m_white = make_toon_mat("real_white", (0.96, 0.96, 0.95))
m_black = make_toon_mat("real_black", (0.12, 0.12, 0.13))
m_brown_stone = make_toon_mat("real_brown_stone", (0.42, 0.29, 0.20))
m_lamp_brown = make_toon_mat("real_lamp_brown", (0.30, 0.17, 0.12))
m_lamp_glow = make_toon_mat("real_lamp_glow", (1.0, 0.95, 0.76))
m_silver = make_toon_mat("real_silver", (0.80, 0.82, 0.85))
m_water = make_toon_mat("real_water", (0.20, 0.62, 0.84))
m_roof_terra = make_toon_mat("real_roof_terra", (0.68, 0.32, 0.20))
# Rainbow accent palette from LMG SS photos
m_rb = [
    make_toon_mat("real_rb_blue", (0.16, 0.44, 0.86)),
    make_toon_mat("real_rb_yellow", (0.96, 0.80, 0.16)),
    make_toon_mat("real_rb_red", (0.88, 0.22, 0.20)),
    make_toon_mat("real_rb_orange", (0.98, 0.48, 0.12)),
    make_toon_mat("real_rb_green", (0.20, 0.68, 0.34)),
    make_toon_mat("real_rb_cyan", (0.18, 0.72, 0.82)),
]

# === 1. MASJID AGUNG LAMONGAN — REAL EMERALD-GOLD PORTAL, TEAL DOMES, 6-RING MINARETS ===
masjid_x, masjid_y = -134.72, 18.25

# Recolor Masjid roof & facade materials to real deep emerald / dark grey-green
for m in bpy.data.materials:
    if "masjid_roof" in m.name or "masjid_green" in m.name or "gapura_green" in m.name:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'VALTORGB' and len(n.color_ramp.elements) >= 3:
                    n.color_ramp.elements[0].color = (0.04, 0.16, 0.13, 1.0)
                    n.color_ramp.elements[1].color = (0.06, 0.28, 0.21, 1.0)
                    n.color_ramp.elements[2].color = (0.10, 0.36, 0.28, 1.0)
                    m.diffuse_color = (0.06, 0.28, 0.21, 1.0)

# Projecting Central Emerald-Gold Calligraphy Iwan Portal (facing East +X)
px = masjid_x + 27.6
add_box("msj_iwan_frame", (px, masjid_y, 5.8), (1.8, 10.6, 10.6), m_emerald)
add_box("msj_iwan_gold_top", (px + 0.92, masjid_y, 9.6), (0.18, 9.6, 1.8), m_gold)
add_box("msj_iwan_gold_l", (px + 0.92, masjid_y - 4.7, 5.0), (0.18, 0.75, 8.8), m_gold)
add_box("msj_iwan_gold_r", (px + 0.92, masjid_y + 4.7, 5.0), (0.18, 0.75, 8.8), m_gold)
add_box("msj_iwan_recess", (px + 0.55, masjid_y, 4.2), (1.1, 7.6, 7.6), m_gold)
add_box("msj_iwan_door", (px + 0.96, masjid_y, 2.7), (0.25, 4.6, 4.6), m_wood_door)
# Gold calligraphic medallion centered above main door
add_cyl("msj_iwan_medallion", (px + 1.12, masjid_y, 6.2), 1.15, 0.22, m_emerald, segs=16, rot=(0, 90, 0))
add_cyl("msj_iwan_med_ring", (px + 1.15, masjid_y, 6.2), 0.92, 0.24, m_gold, segs=16, rot=(0, 90, 0))

# Dark charcoal geometric pilasters & brown arched windows on east facade bays
for wy in [-15.2, -11.4, -7.8, 7.8, 11.4, 15.2]:
    add_box(f"msj_pil_{wy}", (px - 0.6, masjid_y + wy, 4.4), (0.7, 0.95, 7.6), m_charcoal)
for wy in [-13.3, -9.6, 9.6, 13.3]:
    add_box(f"msj_win_{wy}", (px - 0.75, masjid_y + wy, 4.6), (0.4, 2.2, 3.6), m_wood_door)
    add_box(f"msj_mash_{wy}", (px - 0.78, masjid_y + wy, 4.6), (0.25, 2.6, 4.2), m_grey_pat)

# Secondary Deep Teal-Green Onion Domes on White Octagonal Drums (roofline east bays)
for dy in [-12.0, 12.0]:
    add_cyl(f"msj_drum_{dy}", (masjid_x + 21.0, masjid_y + dy, 9.6), 2.3, 2.2, m_cream, segs=8)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=2.45, location=(masjid_x + 21.0, masjid_y + dy, 11.8))
    dm = bpy.context.active_object
    dm.name = f"msj_onion_{dy}"
    dm.scale = (1.0, 1.0, 1.18)
    dm.data.materials.append(m_teal_dome)
    link_only(dm, col_real)
    add_cyl(f"msj_fin_{dy}", (masjid_x + 21.0, masjid_y + dy, 15.0), 0.14, 1.6, m_gold, segs=8)

# Upgrade BOTH Twin Minarets (53m) with REAL Square Patterned Pedestals + 6 Stacked Ring Balconies + Teal Onion Dome!
for o in list(bpy.data.objects):
    if o.name.startswith("masjid_menara_"):
        bpy.data.objects.remove(o, do_unlink=True)

for side, my in [("utara", masjid_y + 19.5), ("selatan", masjid_y - 19.5)]:
    mx = masjid_x + 31.5
    # Tall square patterned grey pedestal (0 -> 14m)
    add_box(f"mn_{side}_ped", (mx, my, 7.0), (5.8, 5.8, 14.0), m_grey_pat)
    for dx in (-2.9, 2.9):
        for dy in (-2.9, 2.9):
            add_box(f"mn_{side}_trim_{dx}_{dy}", (mx + dx, my + dy, 7.0), (0.65, 0.65, 14.2), m_charcoal)
    add_box(f"mn_{side}_ped_cap", (mx, my, 14.2), (6.8, 6.8, 0.8), m_cream)
    # Cylindrical white shaft (14 -> 46m) with 6 stacked projecting circular ring balconies!
    add_cyl(f"mn_{side}_shaft", (mx, my, 30.0), 2.15, 32.0, m_cream, segs=16)
    for idx, bz in enumerate([19.0, 24.5, 30.0, 35.5, 41.0, 45.8]):
        add_cyl(f"mn_{side}_ring_{idx}", (mx, my, bz), 3.0 - idx * 0.08, 0.65, m_grey_pat, segs=16)
        add_cyl(f"mn_{side}_rail_{idx}", (mx, my, bz + 0.55), 2.85 - idx * 0.08, 0.45, m_cream, segs=16)
    # Teal-green pointed onion dome + gold spire finial reaching 53.0m
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=2.35, location=(mx, my, 48.2))
    md = bpy.context.active_object
    md.name = f"mn_{side}_dome"
    md.scale = (1.0, 1.0, 1.32)
    md.data.materials.append(m_teal_dome)
    link_only(md, col_real)
    add_cyl(f"mn_{side}_spire", (mx, my, 51.9), 0.14, 2.4, m_gold, segs=8)

# Forecourt 3D block sign "Masjid Agung Lamongan" base
add_box("msj_sign_base", (px + 4.4, masjid_y, 0.55), (0.8, 11.5, 0.8), m_cream)
add_box("msj_sign_text_band", (px + 4.4, masjid_y, 1.25), (0.45, 10.6, 0.72), m_rb[1])  # bright yellow-green sign block

# === 2. BIANGLALA — RECOLOR TO WHITE TRUSS/RIM WITH RED, ORANGE, BLUE, WHITE CABINS ===
for m in bpy.data.materials:
    if "fw_blue" in m.name:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'VALTORGB' and len(n.color_ramp.elements) >= 3:
                    n.color_ramp.elements[0].color = (0.68, 0.70, 0.76, 1.0)
                    n.color_ramp.elements[1].color = (0.94, 0.94, 0.96, 1.0)
                    n.color_ramp.elements[2].color = (0.98, 0.98, 0.98, 1.0)
                    m.diffuse_color = (0.94, 0.94, 0.96, 1.0)

# === 3. SE CORNER — CYLINDRICAL RAINBOW AVIARY + TIERED BROWN STONE FOUNTAIN + TRAFFIC GANTRY ===
# Cylindrical wire aviary (sangkar burung) with bright rainbow concrete base!
ax, ay = 62.0, -70.0
for i in range(12):
    a0 = math.radians(i * 30)
    add_box(f"aviary_curb_{i}", (ax + 4.9 * math.cos(a0), ay + 4.9 * math.sin(a0), 0.55), (2.7, 0.65, 0.95), m_rb[i % 6], rot=(0, 0, i * 30 + 90))
# Vertical steel cage ribs + arched top ring
for i in range(12):
    a0 = math.radians(i * 30)
    add_cyl(f"aviary_rib_{i}", (ax + 4.7 * math.cos(a0), ay + 4.7 * math.sin(a0), 4.0), 0.08, 6.2, m_silver, segs=6)
bpy.ops.mesh.primitive_torus_add(major_radius=4.7, minor_radius=0.14, major_segments=18, minor_segments=6, location=(ax, ay, 7.1))
av_top = bpy.context.active_object
av_top.name = "aviary_ring_top"
av_top.data.materials.append(m_silver)
link_only(av_top, col_real)

# Replace plain fountain with tiered dark brown stone fountain!
for o in list(bpy.data.objects):
    if o.name.startswith("alun_air_mancur_"):
        bpy.data.objects.remove(o, do_unlink=True)
fx, fy = 74.0, -74.0
add_cyl("fnt_basin", (fx, fy, 0.42), 5.6, 0.72, m_brown_stone, segs=12)
add_cyl("fnt_water", (fx, fy, 0.72), 4.9, 0.16, m_water, segs=12)
add_cyl("fnt_tier1", (fx, fy, 1.55), 2.1, 0.55, m_brown_stone, segs=10)
add_cyl("fnt_stem", (fx, fy, 2.35), 0.75, 2.2, m_brown_stone, segs=10)
add_cyl("fnt_tier2", (fx, fy, 3.05), 1.35, 0.42, m_brown_stone, segs=10)
add_cyl("fnt_spout", (fx, fy, 3.65), 0.35, 1.0, m_gold, segs=8)

# Traffic light gantry at SE corner intersection
add_cyl("tl_pole", (84.5, -83.0, 3.2), 0.22, 6.4, m_black, segs=8)
add_box("tl_arm", (80.5, -83.0, 6.1), (8.2, 0.28, 0.28), m_black)
add_box("tl_box", (78.0, -83.0, 5.75), (1.3, 0.45, 0.55), m_black)

# === 4. WEST EDGE — SILVER ARCHED WIRE PERGOLA TUNNEL & RAINBOW STEPPED PLANTER LEDGES ===
# Arched tubular steel pergola tunnel along Jl. KH. Hasyim Ashari
for i in range(11):
    py = -20.0 + i * 3.8
    bpy.ops.mesh.primitive_torus_add(major_radius=2.4, minor_radius=0.09, major_segments=14, minor_segments=6, location=(-79.5, py, 0.2), rotation=(math.pi / 2, 0, 0))
    hoop = bpy.context.active_object
    hoop.name = f"pergola_hoop_{i}"
    hoop.data.materials.append(m_silver)
    link_only(hoop, col_real)
for ang_deg in [35, 65, 90, 115, 145]:
    ar = math.radians(ang_deg)
    add_box(f"pergola_bar_{ang_deg}", (-79.5 + 2.4 * math.cos(ar), -1.0, 0.2 + 2.4 * math.sin(ar)), (0.09, 39.0, 0.09), m_silver)

# Bright rainbow stepped planter terrace ledges on west plaza edge
for idx in range(6):
    add_box(f"west_step_{idx}", (-72.0, -24.0 + idx * 5.2, 0.35), (2.2, 4.9, 0.48), m_rb[idx % 6])

# === 5. ALTERNATING BLACK-AND-WHITE STREET CURBS + WHITE SPHERE BOLLARDS ===
# Along South (Jl. Basuki Rahmat) & West (Jl. KH. Hasyim Ashari)
for i in range(42):
    cx = -84.0 + i * 4.0
    add_box(f"bw_curb_s_{i}", (cx, -83.4, 0.26), (3.85, 0.65, 0.32), m_black if i % 2 == 0 else m_white)
for i in range(38):
    cy = -80.0 + i * 4.1
    add_box(f"bw_curb_w_{i}", (-83.5 + i * 0.25, cy, 0.26), (0.65, 3.95, 0.32), m_black if i % 2 == 0 else m_white)

# Smooth white concrete sphere bollards at corners
for bx, by in [(-82, -80), (-78, -81), (-74, -81), (72, -82), (76, -82), (80, -80), (82, -76), (-80, 14), (-80, 22)]:
    add_sphere(f"bollard_{bx}_{by}", (bx, by, 0.56), 0.42, m_white)

# === 6. VINTAGE DARK-BROWN DOUBLE-ARM STREET LAMPS + UMBUL-UMBUL + OVERHEAD STAR CABLES ===
for idx, (lx, ly) in enumerate([(-81, -60), (-81, -30), (-81, 0), (-81, 30), (-60, -82), (-20, -82), (20, -82), (60, -82)]):
    add_box(f"vlamp_base_{idx}", (lx, ly, 0.45), (0.72, 0.72, 0.75), m_grey_pat)
    add_cyl(f"vlamp_pole_{idx}", (lx, ly, 2.75), 0.14, 4.2, m_lamp_brown, segs=8)
    add_box(f"vlamp_arm_{idx}", (lx, ly, 4.75), (1.8, 0.12, 0.12), m_lamp_brown)
    add_sphere(f"vlamp_gl1_{idx}", (lx - 0.85, ly, 5.05), 0.24, m_lamp_glow)
    add_sphere(f"vlamp_gl2_{idx}", (lx + 0.85, ly, 5.05), 0.24, m_lamp_glow)

# Tall vertical umbul-umbul flags lining Jl. Basuki Rahmat (South)
for i in range(16):
    ux = -72.0 + i * 10.0
    add_cyl(f"umb_pole_{i}", (ux, -82.2, 2.6), 0.06, 4.8, m_silver, segs=6)
    add_box(f"umb_flag_{i}", (ux + 0.35, -82.2, 3.3), (0.65, 0.08, 3.0), m_rb[i % 4])

# Overhead cables with white 5-point star lights spanning Jl. KH. Hasyim Ashari (between Masjid & Alun)
for sy in [-6.0, 12.0, 30.0]:
    add_box(f"star_wire_{sy}", (-92.0, sy, 6.8), (24.0, 0.08, 0.08), m_black)
    for sx in [-100, -96, -92, -88, -84]:
        add_sphere(f"star_l_{sy}_{sx}", (sx, sy, 6.55), 0.28, m_lamp_glow, segs=6, rings=4)

# === 7. PENDOPO LOKATANTRA TERRACOTTA JOGLO ROOF + JL. LAMONGREJO GREEN MEDIAN ===
for o in bpy.data.objects:
    if o.name.startswith("kandidat_pendopo_lokatantra_"):
        bbox = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cx = sum(v.x for v in bbox) / 8.0
        cy = sum(v.y for v in bbox) / 8.0
        w = max(v.x for v in bbox) - min(v.x for v in bbox)
        h = max(v.y for v in bbox) - min(v.y for v in bbox)
        max_z = max(v.z for v in bbox)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=max(w, h) * 0.65, radius2=1.2, depth=4.5, location=(cx, cy, max_z + 2.2), rotation=(0, 0, math.pi / 4))
        jr = bpy.context.active_object
        jr.name = f"joglo_{o.name}"
        jr.scale = (w / max(w, h), h / max(w, h), 1.0)
        jr.data.materials.append(m_roof_terra)
        link_only(jr, col_real)

# Green tree-lined center median along Jl. Lamongrejo (East)
add_box("lamongrejo_median", (94.0, -8.0, 0.24), (1.8, 160.0, 0.28), m_rb[4])

# === 7B. REPLACE MENARA AIR 1924 WITH REAL WHITE-AND-BLUE CHALICE SILHOUETTE (Screenshot 1192!) ===
for o in list(bpy.data.objects):
    if o.name.startswith("alun_menara_air_1924"):
        bpy.data.objects.remove(o, do_unlink=True)
wx, wy = -10.0, -68.0
m_sky_blue = make_toon_mat("real_wt_blue", (0.14, 0.44, 0.84))
# Bright sky/royal blue lower pedestal base
add_cyl("wt_real_base", (wx, wy, 1.4), 4.2, 2.6, m_sky_blue, segs=8)
# White octagonal tapered shaft
add_cyl("wt_real_shaft", (wx, wy, 7.6), 3.35, 10.0, m_white, segs=8)
# Dark narrow vertical slit windows on shaft
for i in range(4):
    ang = math.radians(i * 90 + 22.5)
    add_box(f"wt_slit_{i}", (wx + 3.25 * math.cos(ang), wy + 3.25 * math.sin(ang), 8.2), (0.32, 0.52, 2.8), m_charcoal, rot=(0, 0, i * 90 + 22.5))
# Blue collar band under flared tank lip
add_cyl("wt_real_collar", (wx, wy, 12.8), 3.85, 0.65, m_sky_blue, segs=8)
# Flared wider octagonal white water tank chamber (chalice / mushroom silhouette)
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=3.8, radius2=4.9, depth=1.6, location=(wx, wy, 13.8))
wt_flare = bpy.context.active_object
wt_flare.name = "wt_real_flare"
wt_flare.data.materials.append(m_white)
link_only(wt_flare, col_real)
add_cyl("wt_real_tank", (wx, wy, 16.4), 4.9, 3.8, m_white, segs=8)
# Sky-blue scalloped parapet trim crown & flat low-profile roof
add_cyl("wt_real_crown_blue", (wx, wy, 18.6), 5.15, 1.05, m_sky_blue, segs=8)
add_cyl("wt_real_top_flat", (wx, wy, 19.2), 4.6, 0.35, m_grey_pat, segs=8)

# Green directional road sign next to Menara Air on Jl. Basuki Rahmat (Screenshot 1192!)
add_cyl("rsign_pole", (4.0, -80.5, 2.4), 0.14, 4.6, m_silver, segs=8)
add_box("rsign_board", (4.0, -80.5, 4.4), (4.6, 0.18, 1.8), m_emerald)

# === 8. SAVE & RENDER 4 VERIFICATION VIEWS ===
cam = scene.camera
def aim_and_render(loc, target, filepath, lens=32):
    cam.data.type = 'PERSP'
    cam.data.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base, "lamongan_toon_golden.blend"))
# 1. Frontal close-up Masjid Agung (emerald-gold iwan, stacked 6-ring twin minarets, teal onion domes!)
aim_and_render((-64.0, 12.0, 6.5), (-108.0, 18.25, 14.0), os.path.join(base, "render_lmg_masjid_close.png"), lens=28)
# 2. SE corner (rainbow aviary, tiered brown stone fountain, umbul-umbul, black-white curbs, traffic light!)
aim_and_render((94.0, -96.0, 6.2), (65.0, -68.0, 3.2), os.path.join(base, "render_lmg_se_aviary.png"), lens=30)
# 3. West edge (arched wire pergola, rainbow stepped planters, vintage double lamps, white Bianglala!)
aim_and_render((-89.0, -34.0, 3.8), (-66.0, 22.0, 6.5), os.path.join(base, "render_lmg_west_pergola.png"), lens=28)
# 4. Wide panoramic overview
aim_and_render((150.0, -210.0, 145.0), (-22.0, -4.0, 10.0), os.path.join(base, "render_lmg_overview.png"), lens=32)

# Restore user's live viewport to Rendered & save
for window in bpy.context.window_manager.windows:
    for area in window.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.shading.type = 'RENDERED'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base, "lamongan_toon_golden.blend"))
print(f"DONE_LMG_SS_UPGRADE objects={len(col_real.objects)}")
