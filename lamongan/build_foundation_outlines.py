import bpy, json, math, os
from mathutils import Vector

base = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan"
scene = bpy.context.scene

with open(os.path.join(base, "site_plan_meters.json"), "r", encoding="utf-8") as f:
    plan = json.load(f)

col_out = bpy.data.collections.get("pondasi_rencana") or bpy.data.collections.new("pondasi_rencana")
if col_out.name not in scene.collection.children:
    scene.collection.children.link(col_out)
for o in list(col_out.objects):
    bpy.data.objects.remove(o, do_unlink=True)

def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

def make_em_mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    m.diffuse_color = (*rgb, 1.0)
    return m

# Fix alun_park Z slightly below roads so full road widths are 100% visible!
ap = bpy.data.objects.get("alun_park")
if ap:
    ap.location.z = -0.09
mm = bpy.data.objects.get("masjid_pad")
if mm:
    mm.location.z = -0.10

# Crisp architectural blueprint line materials
m_line_masjid = make_em_mat("line_masjid", (0.98, 0.80, 0.16))    # gold-yellow
m_line_gov    = make_em_mat("line_gov", (0.20, 0.72, 1.00))       # bright cyan-blue
m_line_park   = make_em_mat("line_park", (1.00, 0.36, 0.24))      # coral-red
m_line_sport  = make_em_mat("line_sport", (0.98, 0.98, 0.98))     # crisp white
m_line_spec   = make_em_mat("line_spec", (0.98, 0.45, 0.88))      # magenta highlight
m_label_bg    = make_em_mat("label_text_dk", (0.08, 0.08, 0.10))
m_label_fg    = make_em_mat("label_text_fg", (1.00, 1.00, 1.00))

def add_curve_poly(name, pts_2d, z, mat, closed=True, bevel=0.38):
    curve_data = bpy.data.curves.new(name, type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = bevel
    curve_data.bevel_resolution = 2
    spline = curve_data.splines.new('POLY')
    spline.points.add(len(pts_2d) - 1)
    for i, (x, y) in enumerate(pts_2d):
        spline.points[i].co = (x, y, z, 1.0)
    spline.use_cyclic_u = closed
    obj = bpy.data.objects.new(name, curve_data)
    obj.data.materials.append(mat)
    col_out.objects.link(obj)
    return obj

def add_circle(name, cx, cy, r, z, mat, segs=32, bevel=0.34, start_deg=0, end_deg=360):
    closed = (end_deg - start_deg) >= 359.5
    cnt = segs if closed else segs + 1
    pts = []
    for i in range(cnt):
        ang = math.radians(start_deg + (end_deg - start_deg) * (i / segs))
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return add_curve_poly(name, pts, z, mat, closed=closed, bevel=bevel)

def add_rounded_rect(name, cx, cy, w, h, r, rot_deg, z, mat, bevel=0.32):
    hw, hh = w * 0.5, h * 0.5
    r = min(r, hw * 0.9, hh * 0.9)
    corners = [
        (hw - r, hh - r, 0, 90),
        (-hw + r, hh - r, 90, 180),
        (-hw + r, -hh + r, 180, 270),
        (hw - r, -hh + r, 270, 360),
    ]
    pts = []
    rad = math.radians(rot_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    for ox, oy, a0, a1 in corners:
        for k in range(5):
            a = math.radians(a0 + (a1 - a0) * k / 4.0)
            lx = ox + r * math.cos(a)
            ly = oy + r * math.sin(a)
            pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    return add_curve_poly(name, pts, z, mat, closed=True, bevel=bevel)

def add_label(name, text, cx, cy, z=0.65, size=4.6, fg=m_label_fg):
    bpy.ops.object.text_add(location=(cx, cy, z))
    t = bpy.context.active_object
    t.name = f"LBL_{name}"
    t.data.body = text
    t.data.size = size
    t.data.align_x = 'CENTER'
    t.data.align_y = 'CENTER'
    t.data.extrude = 0.08
    t.data.materials.append(fg)
    link_only(t, col_out)
    # Dark outline halo slightly underneath for readability on any ground
    bpy.ops.object.text_add(location=(cx, cy, z - 0.10))
    b = bpy.context.active_object
    b.name = f"LBL_BG_{name}"
    b.data.body = text
    b.data.size = size
    b.data.align_x = 'CENTER'
    b.data.align_y = 'CENTER'
    b.data.offset = 0.06
    b.data.extrude = 0.04
    b.data.materials.append(m_label_bg)
    link_only(b, col_out)

def osm_pts(b):
    pts = b["pts"]
    if len(pts) > 1 and pts[0]["x"] == pts[-1]["x"] and pts[0]["y"] == pts[-1]["y"]:
        pts = pts[:-1]
    return [(p["x"], p["y"]) for p in pts]

# === 1. MASJID AGUNG LAMONGAN (Exact OSM + Menara + Iwan + Kubah + Gapura + Wudu) ===
masjid = next(x for x in plan["buildings"] if x["id"] == 342433934)
mx, my = masjid["center"]["x"], masjid["center"]["y"]
add_curve_poly("OUT_masjid_utama", osm_pts(masjid), 0.30, m_line_masjid, bevel=0.52)
# Projecting east iwan portal & inner roof tier lines
add_rounded_rect("OUT_masjid_iwan", mx + 27.6, my, 4.5, 11.2, 0.8, -8.0, 0.34, m_line_masjid, bevel=0.35)
add_rounded_rect("OUT_masjid_tumpang_1", mx - 5.0, my, 34.0, 26.0, 0.5, -8.0, 0.32, m_line_masjid, bevel=0.25)
add_rounded_rect("OUT_masjid_tumpang_2", mx - 5.0, my, 18.0, 14.0, 0.4, -8.0, 0.32, m_line_masjid, bevel=0.22)
# 2 secondary onion dome rings
add_circle("OUT_kubah_utara", mx + 21.0, my + 12.0, 2.6, 0.34, m_line_masjid, segs=24, bevel=0.26)
add_circle("OUT_kubah_selatan", mx + 21.0, my - 12.0, 2.6, 0.34, m_line_masjid, segs=24, bevel=0.26)
# Twin 53m Minarets (square pedestal + circular shaft!)
for side, sy in [("utara", my + 19.5), ("selatan", my - 19.5)]:
    add_rounded_rect(f"OUT_menara_ped_{side}", mx + 31.5, sy, 6.2, 6.2, 0.6, -8.0, 0.34, m_line_spec, bevel=0.35)
    add_circle(f"OUT_menara_shaft_{side}", mx + 31.5, sy, 2.6, 0.38, m_line_spec, segs=24, bevel=0.24)
# Gapura & Tempat Wudu
add_rounded_rect("OUT_gapura", mx + 41.5, my, 2.8, 12.0, 0.7, -8.0, 0.34, m_line_masjid, bevel=0.28)
add_rounded_rect("OUT_wudu", mx + 36.5, my - 17.5, 6.0, 10.0, 0.8, -8.0, 0.34, m_line_masjid, bevel=0.26)
add_label("masjid", "MASJID AGUNG\nLAMONGAN", mx - 6.0, my, size=4.6)
add_label("menara_n", "MENARA U\n53m", mx + 31.5, my + 27.0, size=2.6, fg=m_line_spec)
add_label("menara_s", "MENARA S\n53m", mx + 31.5, my - 27.0, size=2.6, fg=m_line_spec)
add_label("gapura", "GAPURA", mx + 44.0, my + 10.5, size=2.2, fg=m_line_masjid)

# Parkir Masjid Agung (Exact OSM polygon)
parkir = next(x for x in plan["amenities"] if x["id"] == 342433927)
add_curve_poly("OUT_parkir_masjid", osm_pts(parkir), 0.28, m_line_sport, bevel=0.35)
add_label("parkir", "PARKIR\nMASJID", parkir["center"]["x"], parkir["center"]["y"], size=3.4)

# === 2. SURROUNDING GOVERNMENT BUILDINGS (Exact Multi-Corner OSM Polygons!) ===
pemda = next(x for x in plan["buildings"] if x["id"] == 342433930)
add_curve_poly("OUT_pemda", osm_pts(pemda), 0.30, m_line_gov, bevel=0.50)
add_label("pemda", "KANTOR PEMDA /\nBUPATI", pemda["center"]["x"], pemda["center"]["y"], size=4.2)

bappeda = next(x for x in plan["buildings"] if x["id"] == 342433936)
add_curve_poly("OUT_bappeda", osm_pts(bappeda), 0.30, m_line_gov, bevel=0.45)
add_label("bappeda", "BAPPEDA", bappeda["center"]["x"], bappeda["center"]["y"], size=3.8)

# Pendopo Lokatantra & Kantor Pos candidates
for bid, lbl, col in [(635391217, "PENDOPO\nLOKATANTRA", m_line_gov), (635391007, "KANTOR POS\nLAMONGAN", m_line_gov)]:
    b = next((x for x in plan["buildings"] if x["id"] == bid), None)
    if b:
        add_curve_poly(f"OUT_{bid}", osm_pts(b), 0.30, col, bevel=0.42)
        add_label(f"b_{bid}", lbl, b["center"]["x"], b["center"]["y"], size=3.4)

# === 3. ALUN-ALUN LANDMARKS (Detailed Curved Outlines, NOT Plain Boxes!) ===
# (a) Wahana Bianglala (-44, 22)
add_rounded_rect("OUT_bianglala_pad", -44.0, 22.0, 15.0, 10.0, 2.2, 8.0, 0.30, m_line_park, bevel=0.35)
add_circle("OUT_bianglala_ring", -44.0, 22.0, 8.8, 0.34, m_line_spec, segs=36, bevel=0.25)
add_label("bianglala", "BIANGLALA", -44.0, 34.5, size=3.4, fg=m_line_park)

# (b) Monumen Pesawat Nomad TNI AL (28, 6) — detailed aircraft silhouette!
plane_pts = [
    (36.0, 7.6), (31.0, 8.4), (30.5, 16.0), (27.5, 15.8), (27.2, 8.6),
    (21.5, 8.2), (20.2, 11.2), (18.8, 10.9), (19.6, 7.4),
    (18.8, 4.0), (20.2, 3.7), (21.5, 6.7), (27.2, 6.3),
    (27.5, -0.9), (30.5, -1.1), (31.0, 6.5), (36.0, 7.3)
]
add_curve_poly("OUT_pesawat_silhouette", plane_pts, 0.34, m_line_park, bevel=0.28)
add_circle("OUT_pesawat_plaza", 28.0, 6.0, 11.0, 0.28, m_line_sport, segs=24, bevel=0.24)
add_label("pesawat", "PESAWAT NOMAD\nTNI AL", 28.0, 19.8, size=3.3, fg=m_line_park)

# (c) Taman Baca Dinperpusda (28, -26) — exact octagonal pavilion + inner ring
add_circle("OUT_taman_baca_outer", 28.0, -26.0, 7.2, 0.32, m_line_sport, segs=8, bevel=0.30)
add_circle("OUT_taman_baca_inner", 28.0, -26.0, 3.0, 0.34, m_line_park, segs=8, bevel=0.22)
add_label("taman_baca", "TAMAN BACA\nDINPERPUSDA", 28.0, -37.2, size=3.1)

# (d) Menara Air 1924 (0, -68) — octagonal flared chalice base + inner shaft
add_circle("OUT_menara_air_outer", 0.0, -68.0, 5.2, 0.34, m_line_gov, segs=8, bevel=0.32)
add_circle("OUT_menara_air_inner", 0.0, -68.0, 3.4, 0.36, m_line_sport, segs=8, bevel=0.22)
add_label("menara_air", "MENARA AIR\n1924", 0.0, -58.5, size=3.1, fg=m_line_gov)

# (e) Aviary Pelangi (62, -70) & Air Mancur SE (74, -74)
add_circle("OUT_aviary", 62.0, -70.0, 5.0, 0.34, m_line_spec, segs=24, bevel=0.28)
add_label("aviary", "AVIARY\nPELANGI", 62.0, -60.8, size=2.6, fg=m_line_spec)
add_circle("OUT_fountain_outer", 74.0, -74.0, 5.6, 0.34, m_line_gov, segs=24, bevel=0.28)
add_circle("OUT_fountain_inner", 74.0, -74.0, 2.2, 0.36, m_line_sport, segs=16, bevel=0.20)
add_label("fountain", "AIR MANCUR", 74.0, -83.2, size=2.5, fg=m_line_gov)

# (f) Playground (-30, 44) — rounded pad
add_rounded_rect("OUT_playground", -30.0, 44.0, 18.0, 14.0, 3.0, -8.0, 0.32, m_line_park, bevel=0.30)
add_label("playground", "PLAYGROUND", -30.0, 54.0, size=3.0, fg=m_line_park)

# (g) Lapangan Basket (-34, -14) — exact court + center circle + curved 3pt arcs!
add_rounded_rect("OUT_basket_court", -34.0, -14.0, 28.0, 15.0, 0.8, -8.0, 0.32, m_line_sport, bevel=0.28)
add_circle("OUT_basket_mid", -34.0, -14.0, 1.8, 0.34, m_line_sport, segs=24, bevel=0.18)
add_circle("OUT_basket_3pt_w", -46.4, -14.0, 6.2, 0.34, m_line_sport, segs=20, bevel=0.16, start_deg=-80, end_deg=80)
add_circle("OUT_basket_3pt_e", -21.6, -14.0, 6.2, 0.34, m_line_sport, segs=20, bevel=0.16, start_deg=100, end_deg=260)
add_label("basket", "LAPANGAN\nBASKET", -34.0, -25.0, size=3.0)

# (h) West Pergola Tunnel (-74, -1) & EV Charging Station (12, -102)
add_rounded_rect("OUT_pergola", -74.0, -1.0, 5.2, 39.0, 2.5, -8.0, 0.32, m_line_spec, bevel=0.26)
add_label("pergola", "PERGOLA\nBARAT", -65.0, -1.0, size=2.5, fg=m_line_spec)
add_rounded_rect("OUT_ev_charge", 12.0, -102.0, 11.0, 6.8, 1.2, -7.5, 0.32, m_line_gov, bevel=0.26)
add_label("ev", "EV CHARGING", 12.0, -109.5, size=2.6, fg=m_line_gov)

# Save & render crisp 1600x1200 orthographic top-down blueprint!
cam = scene.camera
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 340.0
cam.location = Vector((-16.0, -18.0, 320.0))
cam.rotation_euler = (0.0, 0.0, 0.0)

scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1600
scene.render.resolution_y = 1200
scene.render.image_settings.file_format = 'PNG'
render_path = os.path.join(base, "render_foundation_top.png")
scene.render.filepath = render_path

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base, "lamongan_base_outlines.blend"))
bpy.ops.render.render(write_still=True)
print(f"DONE_FOUNDATION_OUTLINES objects={len(col_out.objects)} render={render_path}")
