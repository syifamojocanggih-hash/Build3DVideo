import bpy, math, os
from mathutils import Vector

base = r"c:\Users\ASUS\Documents\Proyek 3D Content\lamongan"
models_dir = os.path.join(base, "models")

# Safely clear scene without unloading add-ons
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m, do_unlink=True)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)

# Safely load all collections from lamongan_final.blend via libraries.load
final_blend = os.path.join(base, "lamongan_final.blend")
with bpy.data.libraries.load(final_blend, link=False) as (data_from, data_to):
    data_to.collections = [n for n in data_from.collections if n in ("masjid", "alun_alun", "sekitar")]

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
for col in data_to.collections:
    if col:
        scene.collection.children.link(col)

col_alun = bpy.data.collections.get("alun_alun")

# Import new colorful playground (alun_playground.glb) at area bermain (-32, 44, 0.16)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(models_dir, "alun_playground.glb"))
imported = [o for o in bpy.data.objects if o not in before]
pg_root = bpy.data.objects.new("alun_playground_colorful", None)
pg_root.location = (-30.0, 44.0, 0.21)
pg_root.rotation_euler = (0.0, 0.0, math.radians(-15))
col_alun.objects.link(pg_root)
for o in imported:
    o.name = f"pg_{o.name}"
    if o.parent is None:
        o.parent = pg_root
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col_alun.objects.link(o)

# Ensure camera exists
cam = bpy.data.objects.get("Camera")
if not cam:
    bpy.ops.object.camera_add(location=(150, -210, 145))
    cam = bpy.context.active_object
    cam.name = "Camera"
scene.camera = cam

def aim(loc, target, lens=32):
    cam.data.type = 'PERSP'
    cam.data.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()

def render_to(path):
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

# === PASS A: NO. 2 — VERSI MALAM HARI (Lamongan Night Carnaval 2026!) ===
world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.03, 0.04, 0.11, 1.0)
    bg.inputs["Strength"].default_value = 0.55

# Soft moonlight
bpy.ops.object.light_add(type='SUN', location=(80, -90, 140))
moon = bpy.context.active_object
moon.name = "Moon_Night"
moon.data.color = (0.58, 0.68, 1.0)
moon.data.energy = 0.55
moon.rotation_euler = (math.radians(42), math.radians(15), math.radians(28))

# Make Bianglala neon cabins & rims + street lamp bulbs glow!
def set_emission(mat_prefix, color, strength):
    for m in bpy.data.materials:
        if m.name.startswith(mat_prefix) and m.use_nodes:
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            if bsdf and "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
                bsdf.inputs["Emission Strength"].default_value = strength

set_emission("fw_blue", (0.18, 0.62, 1.0), 6.5)
set_emission("cabin_red", (1.0, 0.25, 0.22), 5.0)
set_emission("cabin_yellow", (1.0, 0.84, 0.20), 5.0)
set_emission("cabin_teal", (0.20, 0.92, 0.82), 5.0)
set_emission("lamp_bulb", (1.0, 0.82, 0.45), 9.0)
set_emission("masjid_gold", (1.0, 0.78, 0.25), 2.5)
set_emission("menara_gold", (1.0, 0.78, 0.25), 2.5)
set_emission("fountain_water", (0.18, 0.68, 1.0), 3.0)

# Real architectural uplights & park glow point lights
night_lights = []
def add_point(name, loc, color, energy, radius=1.5):
    bpy.ops.object.light_add(type='POINT', location=loc)
    l = bpy.context.active_object
    l.name = name
    l.data.color = color
    l.data.energy = energy
    l.data.shadow_soft_size = radius
    night_lights.append(l)

# Uplights for Masjid Agung & twin 53m minarets
add_point("nl_masjid_facade", (-102, 18, 6.0), (1.0, 0.86, 0.62), 65000, 4.0)
add_point("nl_minaret_n_low", (-98, 38, 12.0), (0.95, 0.98, 0.86), 55000, 3.0)
add_point("nl_minaret_n_top", (-98, 38, 44.0), (1.0, 0.86, 0.48), 35000, 2.0)
add_point("nl_minaret_s_low", (-98, -2, 12.0), (0.95, 0.98, 0.86), 55000, 3.0)
add_point("nl_minaret_s_top", (-98, -2, 44.0), (1.0, 0.86, 0.48), 35000, 2.0)
# Bianglala colorful carnival glow
add_point("nl_bianglala_core", (-8, 56, 12.0), (0.42, 0.75, 1.0), 75000, 6.0)
add_point("nl_bianglala_warm", (-8, 56, 4.0), (1.0, 0.68, 0.30), 30000, 4.0)
# Plane monument, Water tower, Taman Baca, Playground, Fountain
add_point("nl_plane", (34, -4, 6.0), (1.0, 0.92, 0.78), 28000, 3.0)
add_point("nl_watertower", (-10, -68, 10.0), (1.0, 0.78, 0.48), 32000, 3.0)
add_point("nl_taman_baca", (22, -34, 6.0), (0.86, 0.94, 1.0), 16000, 2.5)
add_point("nl_playground", (-30, 44, 5.0), (1.0, 0.88, 0.64), 18000, 3.0)
add_point("nl_fountain", (74, -74, 3.5), (0.28, 0.78, 1.0), 22000, 2.0)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base, "lamongan_night.blend"))
aim((150, -210, 145), (-28, -4, 10), 32)
render_to(os.path.join(base, "render_night_iso.png"))
aim((66, -34, 2.4), (-78, 12, 12), 30)
render_to(os.path.join(base, "render_night_eye.png"))
print("DONE_NIGHT_MODE")

# === PASS B: NO. 1 — VERSI STYLIZED TOY / TOON GOLDEN HOUR (@kacaurus!) ===
# Remove night lights & moonlight
for l in night_lights:
    bpy.data.objects.remove(l, do_unlink=True)
bpy.data.objects.remove(moon, do_unlink=True)

# Cool-purple/blue (#7B8CDE) ambient world fill
if bg:
    bg.inputs["Color"].default_value = (0.48, 0.55, 0.87, 1.0)
    bg.inputs["Strength"].default_value = 0.78

# Warm golden-hour sunlight (#FFD28E)
bpy.ops.object.light_add(type='SUN', location=(110, -120, 130))
sun = bpy.context.active_object
sun.name = "Sun_GoldenHour"
sun.data.color = (1.0, 0.824, 0.557)
sun.data.energy = 3.4
sun.data.angle = math.radians(2.5)
sun.rotation_euler = (math.radians(52), math.radians(10), math.radians(32))

# Convert scene materials to crisp 3-Step Toon / Cel-Shaded shader
scene.view_settings.view_transform = 'Standard'
def convert_mat_to_toon(m):
    if not m or not m.use_nodes:
        return
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    rgb = (0.82, 0.80, 0.76)
    if bsdf:
        c = bsdf.inputs["Base Color"].default_value
        rgb = (c[0], c[1], c[2])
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
    cr.elements[0].color = (r * 0.56, g * 0.54, b * 0.68, 1.0)
    e1 = cr.elements.new(0.28)
    e1.color = (r * 0.92, g * 0.90, b * 0.88, 1.0)
    cr.elements[1].position = 0.68
    cr.elements[1].color = (min(r * 1.14, 1.0), min(g * 1.09, 1.0), min(b * 1.02, 1.0), 1.0)
    em_n = nt.nodes.new("ShaderNodeEmission")
    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em_n.inputs["Color"])
    nt.links.new(em_n.outputs["Emission"], out_n.inputs["Surface"])

for m in list(bpy.data.materials):
    convert_mat_to_toon(m)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base, "lamongan_toon_golden.blend"))
aim((150, -210, 145), (-28, -4, 10), 32)
render_to(os.path.join(base, "render_toon_iso.png"))
aim((66, -34, 2.4), (-78, 12, 12), 30)
render_to(os.path.join(base, "render_toon_eye.png"))
print("DONE_TOON_GOLDEN_HOUR")
