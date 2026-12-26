import bpy, math, os
from mathutils import Vector

base = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan"
sat_path = r"C:\Users\ASUS\.gemini\antigravity\brain\a191023f-cb35-47f9-8b93-8cdc000f1905\.user_uploaded\media_1798260142576_3aeb78a0.jpg"
scene = bpy.context.scene

# 1. Add satellite photo as cropped UV-mapped reference plane aligned cleanly to Alun-alun corners!
col_ref = bpy.data.collections.get("ref_satelit") or bpy.data.collections.new("ref_satelit")
if col_ref.name not in scene.collection.children:
    scene.collection.children.link(col_ref)
for o in list(col_ref.objects):
    bpy.data.objects.remove(o, do_unlink=True)

def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

if os.path.exists(sat_path):
    # Full screenshot is 1920x1080; map viewport region occupies roughly x=[380..1920] (u=0.20..1.0), y=[70..1030] (v=0.05..0.93)
    img = bpy.data.images.load(sat_path, check_existing=True)
    # Create plane covering the exact visible map area in meters (centered near Alun-alun ~(-25, 2))
    # Horizontal span of map viewport (x=380..1920) ~ 365m; Vertical span ~ 245m
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(-28.0, 4.0, 0.20))
    ref_p = bpy.context.active_object
    ref_p.name = "REF_SATELIT_GOOGLE_EARTH"
    ref_p.scale = (368.0, 232.0, 1.0)
    # Adjust UVs to crop out Google Earth Pro left sidebar & Windows taskbar
    uv_layer = ref_p.data.uv_layers.active.data
    # Plane default corners in Blender UV: (0,0), (1,0), (1,1), (0,1)
    u0, u1 = 0.204, 0.996
    v0, v1 = 0.055, 0.935
    uv_coords = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for loop, uv in zip(ref_p.data.loops, uv_coords):
        uv_layer[loop.index].uv = uv
    mat_sat = bpy.data.materials.new("mat_ref_satelit")
    mat_sat.use_nodes = True
    nt = mat_sat.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 0.92
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    ref_p.data.materials.append(mat_sat)
    link_only(ref_p, col_ref)
    print("PLACED_SATELLITE_OVERLAY")

# 2. Rebuild pondasi_rencana outlines to match EXACT 915ft Google Earth Pro photo!
col_out = bpy.data.collections.get("pondasi_rencana") or bpy.data.collections.new("pondasi_rencana")
if col_out.name not in scene.collection.children:
    scene.collection.children.link(col_out)
for o in list(col_out.objects):
    bpy.data.objects.remove(o, do_unlink=True)

def make_em(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    m.diffuse_color = (*rgb, 1.0)
    return m

m_gold  = make_em("ol_gold",  (1.00, 0.86, 0.14))   # Masjid Agung
m_cyan  = make_em("ol_cyan",  (0.18, 0.84, 1.00))   # Menara Air / Plazas / Water
m_coral = make_em("ol_coral", (1.00, 0.36, 0.22))   # Pesawat / Joglo / Taman
m_mag   = make_em("ol_mag",   (1.00, 0.42, 0.88))   # Bianglala / Minarets / Canopy
m_white = make_em("ol_white", (1.00, 1.00, 1.00))   # Paths / Lawn / Taman Baca
m_blk   = make_em("ol_blk",   (0.06, 0.06, 0.08))

def add_poly(name, pts_2d, z, mat, closed=True, bevel=0.45):
    cd = bpy.data.curves.new(name, type='CURVE')
    cd.dimensions = '3D'
    cd.bevel_depth = bevel
    cd.bevel_resolution = 2
    sp = cd.splines.new('POLY')
    sp.points.add(len(pts_2d) - 1)
    for i, (x, y) in enumerate(pts_2d):
        sp.points[i].co = (x, y, z, 1.0)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cd)
    o.data.materials.append(mat)
    col_out.objects.link(o)
    return o

def add_circle(name, cx, cy, r, z, mat, segs=32, bevel=0.38):
    pts = [(cx + r * math.cos(2 * math.pi * i / segs), cy + r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
    return add_poly(name, pts, z, mat, closed=True, bevel=bevel)

def add_rrect(name, cx, cy, w, h, r, rot_deg, z, mat, bevel=0.38):
    hw, hh = w * 0.5, h * 0.5
    r = min(r, hw * 0.9, hh * 0.9)
    corners = [(hw-r,hh-r,0,90),(-hw+r,hh-r,90,180),(-hw+r,-hh+r,180,270),(hw-r,-hh+r,270,360)]
    pts = []
    rad = math.radians(rot_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    for ox, oy, a0, a1 in corners:
        for k in range(5):
            a = math.radians(a0 + (a1 - a0) * k / 4.0)
            lx, ly = ox + r * math.cos(a), oy + r * math.sin(a)
            pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    return add_poly(name, pts, z, mat, closed=True, bevel=bevel)

def add_label(name, text, cx, cy, z=0.80, size=4.2, fg=m_white):
    bpy.ops.object.text_add(location=(cx, cy, z))
    t = bpy.context.active_object
    t.name = f"TXT_{name}"
    t.data.body = text
    t.data.size = size
    t.data.align_x = 'CENTER'
    t.data.align_y = 'CENTER'
    t.data.extrude = 0.06
    t.data.materials.append(fg)
    link_only(t, col_out)
    bpy.ops.object.text_add(location=(cx, cy, z - 0.12))
    b = bpy.context.active_object
    b.name = f"TXT_BG_{name}"
    b.data.body = text
    b.data.size = size
    b.data.align_x = 'CENTER'
    b.data.align_y = 'CENTER'
    b.data.offset = 0.08
    b.data.extrude = 0.04
    b.data.materials.append(m_blk)
    link_only(b, col_out)

# === Exact landmarks read directly from the 915ft straight-down Google Earth Pro photo ===
# 1. Masjid Agung Lamongan (West)
add_rrect("SAT_masjid_main", -131.0, 14.0, 56.0, 42.0, 1.0, -8.0, 0.55, m_gold, bevel=0.55)
add_circle("SAT_kubah_u", -111.0, 22.0, 3.0, 0.60, m_gold, segs=20)
add_circle("SAT_kubah_s", -112.0, 6.0, 3.0, 0.60, m_gold, segs=20)
add_circle("SAT_menara_u", -99.0, 31.0, 3.2, 0.62, m_mag, segs=20)
add_circle("SAT_menara_s", -101.0, -3.0, 3.2, 0.62, m_mag, segs=20)
add_label("masjid", "MASJID AGUNG\nLAMONGAN", -132.0, 14.0, size=4.6, fg=m_gold)

# 2. North Pavilion Complex (Traditional Javanese Joglo + flanking wings right on Jl. Achmad Yani!)
add_rrect("SAT_pendopo_utara_c", 22.0, 62.0, 16.0, 14.0, 0.8, -8.0, 0.55, m_coral, bevel=0.45)
add_rrect("SAT_pendopo_utara_w", 2.0, 65.0, 20.0, 10.0, 0.6, -8.0, 0.52, m_coral, bevel=0.38)
add_rrect("SAT_pendopo_utara_e", 42.0, 59.0, 18.0, 10.0, 0.6, -8.0, 0.52, m_coral, bevel=0.38)
add_label("panggung_u", "PANGGUNG /\nPENDOPO UTARA", 22.0, 72.5, size=3.4, fg=m_coral)

# 3. Giant Dark-Paved Ceremonial Plaza (Lapangan Upacara) + East White Canopy Tent
add_rrect("SAT_lapangan_upacara", 30.0, 32.0, 54.0, 44.0, 1.5, -8.0, 0.50, m_cyan, bevel=0.45)
add_label("upacara", "LAPANGAN UPACARA\n(PAVING GELAP)", 30.0, 34.0, size=3.6, fg=m_cyan)
add_rrect("SAT_tenda_timur", 56.0, 24.0, 14.0, 14.0, 3.0, -8.0, 0.55, m_white, bevel=0.42)
add_label("tenda_t", "TENDA /\nPAVILIUN TIMUR", 62.0, 35.0, size=2.6, fg=m_white)

# 4. Wahana Bianglala (directly north of central green lawn!)
add_circle("SAT_bianglala", -34.0, 32.0, 9.5, 0.58, m_mag, segs=32, bevel=0.44)
add_label("bianglala", "BIANGLALA", -34.0, 45.0, size=3.5, fg=m_mag)

# 5. Rectangular Green Lawn (center-west, directly south of Bianglala!)
add_rrect("SAT_lapangan_rumput", -36.0, 3.0, 40.0, 28.0, 1.2, -8.0, 0.52, m_white, bevel=0.42)
add_label("rumput", "LAPANGAN RUMPUT\nTENGAH", -36.0, 3.0, size=3.3, fg=m_white)

# 6. Monumen Pesawat Nomad TNI AL (exact silhouette!)
plane_pts = [
    (28.0, 10.0), (22.0, 9.0), (20.0, 16.5), (17.0, 15.8), (18.2, 8.2),
    (12.2, 6.4), (10.5, 9.2), (9.2, 8.6), (10.6, 5.2),
    (10.0, 2.0), (11.5, 1.8), (12.8, 4.6), (18.6, 5.8),
    (19.8, -1.5), (22.8, -1.0), (22.2, 6.6), (28.0, 8.0)
]
add_poly("SAT_pesawat", plane_pts, 0.62, m_coral, bevel=0.35)
add_label("pesawat", "PESAWAT NOMAD\nTNI AL", 18.0, 19.5, size=3.2, fg=m_coral)

# 7. Taman Baca Dinperpusda (white octagonal pavilion SE of plane!)
add_circle("SAT_taman_baca", 16.0, -28.0, 8.2, 0.58, m_white, segs=8, bevel=0.45)
add_label("taman_baca", "TAMAN BACA\nDINPERPUSDA", 16.0, -40.0, size=3.0, fg=m_white)

# 8. Menara Air 1924 (South border near Jl. Basuki Rahmat)
add_circle("SAT_menara_air", 12.0, -68.0, 5.5, 0.60, m_cyan, segs=8, bevel=0.42)
add_label("menara_air", "MENARA AIR\n1924", 12.0, -58.5, size=3.1, fg=m_cyan)

# 9. Diagonal SW Walkway + South Sidewalk Strip
add_poly("SAT_path_sw", [(-68.0, -50.0), (-16.0, -24.0)], 0.52, m_gold, closed=False, bevel=0.55)
add_label("path_sw", "JALUR DIAGONAL", -46.0, -42.0, size=2.4, fg=m_gold)

# Frame orthographic top-down camera over the exact satellite photo
cam = scene.camera
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 340.0
cam.location = Vector((-18.0, 4.0, 320.0))
cam.rotation_euler = (0.0, 0.0, 0.0)

scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1600
scene.render.resolution_y = 1000
scene.render.image_settings.file_format = 'PNG'
out_png = os.path.join(base, "render_satellite_check.png")
scene.render.filepath = out_png

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base, "lamongan_satellite_aligned.blend"))
bpy.ops.render.render(write_still=True)
print(f"DONE_SATELLITE_ALIGN render={out_png}")
