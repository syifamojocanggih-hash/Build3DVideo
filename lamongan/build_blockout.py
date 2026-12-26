import bpy, json, math, bmesh
from mathutils import Vector

# Safely clear existing objects & collections without resetting Blender preferences/add-ons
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

mat_ground = make_mat("ground_base", (0.76, 0.74, 0.69, 1.0), 0.95)
mat_park = make_mat("alun_grass", (0.30, 0.56, 0.25, 1.0), 0.92)
mat_road = make_mat("road_asphalt", (0.24, 0.25, 0.27, 1.0), 0.90)
mat_parking = make_mat("parking_pad", (0.58, 0.58, 0.56, 1.0), 0.92)
mat_market = make_mat("market_pad", (0.82, 0.72, 0.56, 1.0), 0.90)
mat_masjid_wall = make_mat("masjid_wall", (0.93, 0.91, 0.85, 1.0), 0.80)
mat_masjid_roof = make_mat("masjid_roof_green", (0.14, 0.42, 0.26, 1.0), 0.70)
mat_minaret = make_mat("masjid_minaret", (0.88, 0.86, 0.80, 1.0), 0.72)
mat_gold = make_mat("accent_gold", (0.84, 0.68, 0.24, 1.0), 0.35, 0.85)
mat_gov = make_mat("gov_office", (0.32, 0.50, 0.66, 1.0), 0.82)
mat_bldg = make_mat("surrounding_bldg", (0.72, 0.70, 0.66, 1.0), 0.88)
mat_landmark = make_mat("landmark_accent", (0.82, 0.32, 0.24, 1.0), 0.75)
mat_water_tower = make_mat("water_tower", (0.58, 0.56, 0.52, 1.0), 0.85)
mat_wheel = make_mat("ferris_wheel", (0.20, 0.54, 0.82, 1.0), 0.55)
mat_plane = make_mat("monument_plane", (0.48, 0.52, 0.50, 1.0), 0.45, 0.6)
mat_human = make_mat("scale_human", (0.95, 0.25, 0.55, 1.0), 0.6)

def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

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

def make_road_mesh(name, highways, z, col):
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
    obj.data.materials.append(mat_road)
    col.objects.link(obj)
    return obj

# Base ground plane (600x600m)
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -0.05))
grd = bpy.context.active_object
grd.name = "site_ground_600m"
grd.data.materials.append(mat_ground)
link_only(grd, col_sekitar)

with open(r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan\site_plan_meters.json", "r", encoding="utf-8") as f:
    plan = json.load(f)

for p in plan["parks"]:
    make_poly_extrude(f"park_{p['id']}_{p['name'] or 'park'}", p["pts"], -0.05, 0.12, mat_park, col_alun)

for a in plan["amenities"]:
    am = a["tags"].get("amenity", "")
    mat = mat_parking if am == "parking" else mat_market
    col = col_masjid if "Masjid" in a.get("name", "") else col_sekitar
    make_poly_extrude(f"amenity_{a['id']}", a["pts"], -0.05, 0.08, mat, col)

make_road_mesh("osm_roads", plan["highways"], 0.06, col_sekitar)

bldg_count = 0
for b in plan["buildings"]:
    if not b["closed"]:
        continue
    bid = b["id"]
    bname = b.get("name", "")
    btype = b["tags"].get("building", "yes")
    if bid == 342433934:
        make_poly_extrude("masjid_utama_footprint", b["pts"], 0.0, 7.5, mat_masjid_wall, col_masjid)
        cx, cy = b["center"]["x"], b["center"]["y"]
        for idx, (sx, sy, z0, z1) in enumerate([(44, 34, 7.5, 10.2), (30, 24, 10.2, 13.0), (16, 14, 13.0, 16.0)]):
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=max(sx, sy)*0.68, radius2=max(sx, sy)*0.30 if idx < 2 else 0.4, depth=(z1-z0), location=(cx, cy, (z0+z1)/2), rotation=(0, 0, math.pi/4))
            t = bpy.context.active_object
            t.name = f"masjid_atap_tumpang_{idx+1}"
            t.scale = (sx/max(sx,sy), sy/max(sx,sy), 1.0)
            t.data.materials.append(mat_masjid_roof)
            link_only(t, col_masjid)
        mx = b["bbox"]["maxX"] + 2.5
        for side, my in [("utara", cy + 20.5), ("selatan", cy - 20.5)]:
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=2.6, depth=46.0, location=(mx, my, 23.0))
            sh = bpy.context.active_object
            sh.name = f"masjid_menara_{side}_53m"
            sh.data.materials.append(mat_minaret)
            link_only(sh, col_masjid)
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=2.4, radius2=0.15, depth=7.0, location=(mx, my, 49.5))
            sp = bpy.context.active_object
            sp.name = f"masjid_menara_puncak_{side}"
            sp.data.materials.append(mat_gold)
            link_only(sp, col_masjid)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(mx + 12.0, cy, 3.0))
        gp = bpy.context.active_object
        gp.name = "masjid_gapura_6m"
        gp.scale = (3.0, 12.0, 6.0)
        gp.data.materials.append(mat_masjid_roof)
        link_only(gp, col_masjid)
    elif btype in ("office", "government_office"):
        h = 11.0 if b["area_m2"] > 1500 else 8.5
        make_poly_extrude(f"gov_{bid}_{bname or btype}", b["pts"], 0.0, h, mat_gov, col_sekitar)
    elif btype == "mosque":
        make_poly_extrude(f"mosque_{bid}", b["pts"], 0.0, 7.0, mat_masjid_wall, col_sekitar)
    elif bid == 342433929:
        make_poly_extrude("kandidat_pendopo_bupati_342433929", b["pts"], 0.0, 10.0, mat_gov, col_sekitar)
    else:
        h = 7.0 if b["area_m2"] > 400 else 5.0 if b["area_m2"] > 120 else 3.8
        make_poly_extrude(f"bldg_{bid}", b["pts"], 0.0, h, mat_bldg, col_sekitar)
    bldg_count += 1

# Alun-alun landmark placeholders
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(26.0, -24.0, 3.2))
pl = bpy.context.active_object
pl.name = "alun_pesawat_placeholder"
pl.scale = (14.0, 3.0, 2.2)
pl.data.materials.append(mat_plane)
link_only(pl, col_alun)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(26.0, -24.0, 3.4))
wg = bpy.context.active_object
wg.name = "alun_pesawat_sayap_placeholder"
wg.scale = (3.5, 16.0, 0.5)
wg.data.materials.append(mat_plane)
link_only(wg, col_alun)

bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=3.5, depth=20.0, location=(-22.0, 18.0, 10.0))
wt = bpy.context.active_object
wt.name = "alun_menara_air_20m_placeholder"
wt.data.materials.append(mat_water_tower)
link_only(wt, col_alun)

bpy.ops.mesh.primitive_torus_add(major_radius=8.5, minor_radius=0.6, major_segments=18, minor_segments=8, location=(58.0, 12.0, 11.5), rotation=(math.pi/2, 0, 0))
fw = bpy.context.active_object
fw.name = "alun_bianglala_20m_placeholder"
fw.data.materials.append(mat_wheel)
link_only(fw, col_alun)

bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.2, depth=2.0, location=(0.0, 0.0, 1.0))
nl = bpy.context.active_object
nl.name = "alun_titik_nol_km"
nl.data.materials.append(mat_landmark)
link_only(nl, col_alun)

bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.35, depth=1.8, location=(3.0, 0.0, 0.9))
hm = bpy.context.active_object
hm.name = "tokoh_acuan_1.8m"
hm.data.materials.append(mat_human)
link_only(hm, col_alun)

bpy.ops.object.light_add(type='SUN', location=(80, -100, 150))
sun = bpy.context.active_object
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(48), math.radians(15), math.radians(38))

bpy.ops.object.camera_add(location=(160, -240, 195))
cam = bpy.context.active_object
cam.name = "Camera"
direction = Vector((-30, -10, 0)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

blend_path = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan\lamongan_blockout.blend"
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print(f"DONE_BLOCKOUT buildings={bldg_count} masjid={len(col_masjid.objects)} alun={len(col_alun.objects)} sekitar={len(col_sekitar.objects)}")
print(f"Saved: {blend_path}")
