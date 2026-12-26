import bpy, json, math, bmesh
from mathutils import Vector

# Safely clear existing objects without unloading add-ons
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m, do_unlink=True)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

def make_col(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

col_masjid = make_col("masjid")
col_alun = make_col("alun_alun")
col_sekitar = make_col("sekitar")

def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

def make_mat(name, rgba, rough=0.85, metal=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
    return m

def import_glb(filepath, prefix, location, col, rot_z=0.0, scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=filepath)
    imported = [o for o in bpy.data.objects if o not in before]
    parent = bpy.data.objects.new(prefix, None)
    parent.location = location
    parent.rotation_euler = (0.0, 0.0, math.radians(rot_z))
    parent.scale = (scale, scale, scale)
    col.objects.link(parent)
    for o in imported:
        o.name = f"{prefix}_{o.name}"
        if o.parent is None:
            o.parent = parent
        link_only(o, col)
    return parent, imported

def make_poly_extrude(name, pts, z0, z1, mat, col):
    pts_u = pts[:-1] if len(pts) > 1 and pts[0]["x"] == pts[-1]["x"] and pts[0]["y"] == pts[-1]["y"] else pts
    if len(pts_u) < 3:
        return None
    bm = bmesh.new()
    bottom = [bm.verts.new((p["x"], p["y"], z0)) for p in pts_u]
    try:
        f = bm.faces.new(bottom)
    except ValueError:
        bm.free()
        return None
    res = bmesh.ops.extrude_face_region(bm, geom=[f])
    top_verts = [e for e in res["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top_verts, vec=(0.0, 0.0, z1 - z0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj

def make_road_mesh(name, highways, z, col, mat):
    width_map = {"primary": 11.0, "secondary": 9.0, "tertiary": 7.5, "residential": 4.8, "service": 3.5, "footway": 2.0, "path": 1.6}
    bm = bmesh.new()
    for h in highways:
        hw = h["tags"].get("highway", "")
        if hw not in width_map:
            continue
        w = width_map[hw] * 0.5
        pts = h["pts"]
        for i in range(len(pts) - 1):
            p0 = Vector((pts[i]["x"], pts[i]["y"], 0.0))
            p1 = Vector((pts[i + 1]["x"], pts[i + 1]["y"], 0.0))
            d = p1 - p0
            if d.length < 0.05:
                continue
            n = Vector((-d.y, d.x, 0.0)).normalized() * w
            v0 = bm.verts.new((p0.x + n.x, p0.y + n.y, z))
            v1 = bm.verts.new((p0.x - n.x, p0.y - n.y, z))
            v2 = bm.verts.new((p1.x - n.x, p1.y - n.y, z))
            v3 = bm.verts.new((p1.x + n.x, p1.y + n.y, z))
            try:
                bm.faces.new((v0, v1, v2, v3))
            except ValueError:
                pass
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj

# Materials
mat_ground = make_mat("ground_base", (0.76, 0.74, 0.69, 1.0), 0.95)
mat_park = make_mat("alun_grass", (0.28, 0.54, 0.24, 1.0), 0.92)
mat_track = make_mat("jogging_track", (0.72, 0.34, 0.26, 1.0), 0.88)
mat_court = make_mat("basket_court", (0.22, 0.44, 0.68, 1.0), 0.78)
mat_court_line = make_mat("white_line", (0.95, 0.95, 0.93, 1.0), 0.70)
mat_plaza = make_mat("park_plaza", (0.82, 0.80, 0.74, 1.0), 0.88)
mat_road = make_mat("road_asphalt", (0.24, 0.25, 0.27, 1.0), 0.90)
mat_parking = make_mat("parking_pad", (0.58, 0.58, 0.56, 1.0), 0.92)
mat_market = make_mat("market_pad", (0.82, 0.72, 0.56, 1.0), 0.90)
mat_gov = make_mat("gov_office", (0.32, 0.50, 0.66, 1.0), 0.82)
mat_bldg = make_mat("surrounding_bldg", (0.74, 0.72, 0.68, 1.0), 0.88)
mat_mosque_other = make_mat("other_mosque", (0.90, 0.88, 0.82, 1.0), 0.82)
mat_cart = make_mat("kuliner_cart", (0.86, 0.48, 0.16, 1.0), 0.70)
mat_bench = make_mat("park_bench", (0.42, 0.28, 0.16, 1.0), 0.82)
mat_lamp = make_mat("lamp_pole", (0.18, 0.20, 0.22, 1.0), 0.55, 0.7)
mat_lamp_glow = make_mat("lamp_bulb", (1.0, 0.92, 0.72, 1.0), 0.2)
mat_human = make_mat("scale_human", (0.95, 0.24, 0.52, 1.0), 0.6)
mat_landmark = make_mat("titik_nol_km", (0.80, 0.26, 0.22, 1.0), 0.65)
mat_play = make_mat("playground_pad", (0.88, 0.76, 0.34, 1.0), 0.85)

# Base ground plane (600x600m)
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -0.05))
grd = bpy.context.active_object
grd.name = "site_ground_600m"
grd.data.materials.append(mat_ground)
link_only(grd, col_sekitar)

with open(r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan\site_plan_meters.json", "r", encoding="utf-8") as f:
    plan = json.load(f)

# Roads & context buildings
make_road_mesh("osm_roads", plan["highways"], 0.06, col_sekitar, mat_road)

for p in plan["parks"]:
    make_poly_extrude(f"park_{p['id']}_alun_alun", p["pts"], -0.05, 0.12, mat_park, col_alun)

for a in plan["amenities"]:
    am = a["tags"].get("amenity", "")
    mat = mat_parking if am == "parking" else mat_market
    col = col_masjid if "Masjid" in a.get("name", "") else col_sekitar
    make_poly_extrude(f"amenity_{a['id']}", a["pts"], -0.05, 0.08, mat, col)

masjid_center = (-134.72, 18.25)
for b in plan["buildings"]:
    if not b["closed"]:
        continue
    bid = b["id"]
    btype = b["tags"].get("building", "yes")
    if bid == 342433934:
        masjid_center = (b["center"]["x"], b["center"]["y"])
        continue  # Replaced by detailed Sculta Masjid Agung GLBs
    elif btype in ("office", "government_office"):
        h = 11.0 if b["area_m2"] > 1500 else 8.5
        make_poly_extrude(f"gov_{bid}_{b.get('name') or btype}", b["pts"], 0.0, h, mat_gov, col_sekitar)
    elif btype == "mosque":
        make_poly_extrude(f"mosque_{bid}", b["pts"], 0.0, 7.0, mat_mosque_other, col_sekitar)
    elif bid == 342433929:
        make_poly_extrude("kandidat_pendopo_bupati_342433929", b["pts"], 0.0, 10.0, mat_gov, col_sekitar)
    else:
        h = 7.0 if b["area_m2"] > 400 else 5.0 if b["area_m2"] > 120 else 3.8
        make_poly_extrude(f"bldg_{bid}", b["pts"], 0.0, h, mat_bldg, col_sekitar)

# === COLLECTION: masjid (Detailed Sculta GLBs) ===
mdir = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan\models"
mx, my = masjid_center
import_glb(f"{mdir}\\masjid_bangunan.glb", "masjid_bangunan", (mx, my, 0.10), col_masjid, rot_z=0.0)
import_glb(f"{mdir}\\masjid_menara.glb", "masjid_menara_utara", (mx + 31.5, my + 19.5, 0.10), col_masjid)
import_glb(f"{mdir}\\masjid_menara.glb", "masjid_menara_selatan", (mx + 31.5, my - 19.5, 0.10), col_masjid)
import_glb(f"{mdir}\\masjid_gapura_halaman.glb", "masjid_gapura_halaman", (mx + 41.5, my, 0.10), col_masjid)

# === COLLECTION: alun_alun (Detailed Sculta GLBs + urban furniture) ===
# Central concrete plaza & jogging track loop
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=18.0, depth=0.10, location=(20.0, -22.0, 0.16))
plz = bpy.context.active_object
plz.name = "alun_plaza_pusat"
plz.data.materials.append(mat_plaza)
link_only(plz, col_alun)

# Jogging track (rectangular loop with subtle elevation Z=0.14m inside park)
for name, loc, scl in [
    ("track_n", (20.0, 42.0, 0.14), (112.0, 3.8, 0.06)),
    ("track_s", (20.0, -78.0, 0.14), (112.0, 3.8, 0.06)),
    ("track_e", (76.0, -18.0, 0.14), (3.8, 124.0, 0.06)),
    ("track_w", (-36.0, -18.0, 0.14), (3.8, 124.0, 0.06)),
]:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scl
    o.data.materials.append(mat_track)
    link_only(o, col_alun)

# Lapangan basket (28x15m standard)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-18.0, -48.0, 0.16))
ct = bpy.context.active_object
ct.name = "alun_lapangan_basket"
ct.scale = (28.0, 15.0, 0.10)
ct.data.materials.append(mat_court)
link_only(ct, col_alun)
for side, bx in [("w", -31.2), ("e", -4.8)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.14, depth=3.6, location=(bx, -48.0, 1.96))
    hp = bpy.context.active_object
    hp.name = f"basket_tiang_{side}"
    hp.data.materials.append(mat_lamp)
    link_only(hp, col_alun)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx + (0.6 if side == "w" else -0.6), -48.0, 3.35))
    bb = bpy.context.active_object
    bb.name = f"basket_papan_{side}"
    bb.scale = (0.12, 1.8, 1.1)
    bb.data.materials.append(mat_court_line)
    link_only(bb, col_alun)

# Area bermain pad
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(42.0, -56.0, 0.16))
pyp = bpy.context.active_object
pyp.name = "alun_area_bermain"
pyp.scale = (18.0, 14.0, 0.10)
pyp.data.materials.append(mat_play)
link_only(pyp, col_alun)

# Hero Sculta landmarks
import_glb(f"{mdir}\\alun_pesawat.glb", "alun_monumen_pesawat", (20.0, -22.0, 0.18), col_alun, rot_z=32.0)
import_glb(f"{mdir}\\alun_menara_air.glb", "alun_menara_air_1924", (-22.0, 18.0, 0.12), col_alun)
import_glb(f"{mdir}\\alun_bianglala.glb", "alun_bianglala", (60.0, -50.0, 0.12), col_alun, rot_z=18.0)

# Titik Nol KM + tokoh acuan 1.8m at origin (0,0)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.2, depth=0.35, location=(0.0, 0.0, 0.28))
nk0 = bpy.context.active_object
nk0.name = "alun_titik_nol_km_base"
nk0.data.materials.append(mat_plaza)
link_only(nk0, col_alun)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.45, depth=2.1, location=(0.0, 0.0, 1.48))
nk1 = bpy.context.active_object
nk1.name = "alun_titik_nol_km_tugu"
nk1.data.materials.append(mat_landmark)
link_only(nk1, col_alun)

bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.30, depth=1.8, location=(2.6, 0.0, 1.02))
hm = bpy.context.active_object
hm.name = "tokoh_acuan_1.8m"
hm.data.materials.append(mat_human)
link_only(hm, col_alun)

# Gerobak kuliner (along south walkway)
for idx, gx in enumerate([-6.0, 2.0, 10.0, 18.0]):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gx, -71.5, 0.95))
    gc = bpy.context.active_object
    gc.name = f"gerobak_kuliner_{idx+1}"
    gc.scale = (2.2, 1.1, 1.6)
    gc.data.materials.append(mat_cart)
    link_only(gc, col_alun)

# Lampu taman + bangku around central plaza & track
lamp_coords = [(-32, 38), (20, 38), (72, 38), (-32, -74), (20, -74), (72, -74), (4, -22), (36, -22), (20, -6), (20, -38)]
for idx, (lx, ly) in enumerate(lamp_coords):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.12, depth=4.5, location=(lx, ly, 2.38))
    lp = bpy.context.active_object
    lp.name = f"lampu_taman_{idx+1}"
    lp.data.materials.append(mat_lamp)
    link_only(lp, col_alun)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.28, location=(lx, ly, 4.75))
    lb = bpy.context.active_object
    lb.name = f"lampu_bola_{idx+1}"
    lb.data.materials.append(mat_lamp_glow)
    link_only(lb, col_alun)

bench_coords = [(8, -14), (32, -14), (8, -30), (32, -30), (-18, -38), (-18, -58)]
for idx, (bx, by) in enumerate(bench_coords):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, by, 0.58))
    bn = bpy.context.active_object
    bn.name = f"bangku_{idx+1}"
    bn.scale = (2.2, 0.65, 0.50)
    bn.data.materials.append(mat_bench)
    link_only(bn, col_alun)

# Blocky 8-sided trees framing the park perimeter (Sculta GLB imported once + instanced copies)
tree_proto_p, tree_proto_objs = import_glb(f"{mdir}\\alun_tree.glb", "pohon_proto", (-62.0, 52.0, 0.12), col_alun)
tree_coords = [
    (-68, 22), (-74, -8), (-78, -38), (-82, -68),
    (-56, -80), (-26, -84), (10, -84), (44, -84), (74, -82),
    (82, -52), (82, -16), (82, 20), (80, 52),
    (56, 62), (24, 62), (-8, 62), (-40, 62),
    (-52, 18), (-46, -12), (-48, -42)
]
for idx, (tx, ty) in enumerate(tree_coords):
    empty = bpy.data.objects.new(f"pohon_{idx+1}", None)
    empty.location = (tx, ty, 0.12)
    empty.rotation_euler = (0.0, 0.0, math.radians((idx * 47) % 360))
    sc = 0.85 + 0.35 * ((idx * 3) % 5) / 4.0
    empty.scale = (sc, sc, sc)
    col_alun.objects.link(empty)
    for po in tree_proto_objs:
        if po.type == "MESH":
            dup = bpy.data.objects.new(f"pohon_{idx+1}_{po.name}", po.data)
            dup.parent = empty
            col_alun.objects.link(dup)

# Daylight lighting & cameras
bpy.ops.object.light_add(type='SUN', location=(90, -110, 160))
sun = bpy.context.active_object
sun.name = "Sun"
sun.data.energy = 3.8
sun.rotation_euler = (math.radians(46), math.radians(14), math.radians(36))

world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.72, 0.82, 0.94, 1.0)
    bg.inputs["Strength"].default_value = 0.65

# Main isometric camera
bpy.ops.object.camera_add(location=(145, -210, 160))
cam = bpy.context.active_object
cam.name = "Camera"
direction = Vector((-38, -8, 10)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

# Save .blend & export full .glb
blend_path = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan\lamongan_final.blend"
glb_path = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan\lamongan_final.glb"
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB')

print(f"DONE_FINAL masjid={len(col_masjid.objects)} alun={len(col_alun.objects)} sekitar={len(col_sekitar.objects)}")
print(f"Saved: {blend_path}")
print(f"Exported: {glb_path}")
