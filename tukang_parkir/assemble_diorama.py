import bpy, math, os
from mathutils import Vector

# Safely clear scene without resetting Blender preferences/add-ons
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m, do_unlink=True)
for mat in list(bpy.data.materials):
    bpy.data.materials.remove(mat)
for img in list(bpy.data.images):
    bpy.data.images.remove(img)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'

base_dir = r"c:\Users\ASUS\Documents\Proyek 3D Content\tukang_parkir"
models_dir = os.path.join(base_dir, "models")
tex_dir = os.path.join(base_dir, "textures")
os.makedirs(tex_dir, exist_ok=True)

# === 1. Programmatic 2D Textures (Pure bpy.data.images, zero external deps) ===
def save_rgba_image(name, w, h, buf, filepath):
    img = bpy.data.images.new(name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    img.filepath_raw = filepath
    img.file_format = 'PNG'
    img.save()
    return img

def set_px(buf, w, h, x, y, r, g, b, a=1.0):
    if 0 <= x < w and 0 <= y < h:
        i = (y * w + x) * 4
        buf[i], buf[i+1], buf[i+2], buf[i+3] = r, g, b, a

def draw_ellipse(buf, w, h, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                set_px(buf, w, h, x, y, *col)

def draw_thick_line(buf, w, h, x0, y0, x1, y1, rad, col):
    steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2), 1)
    for s in range(steps + 1):
        t = s / steps
        draw_ellipse(buf, w, h, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, rad, rad, col)

def draw_rect(buf, w, h, x0, y0, x1, y1, col):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            set_px(buf, w, h, x, y, *col)

# (a) face_kacaurus.png — minimalist 2D face decal (transparent background)
fw, fh = 256, 256
fbuf = [0.0] * (fw * fh * 4)
ink = (0.09, 0.07, 0.07, 1.0)
white = (1.0, 1.0, 1.0, 1.0)
blush = (0.95, 0.56, 0.48, 0.45)

# Soft cheeks
draw_ellipse(fbuf, fw, fh, 58, 112, 20, 11, blush)
draw_ellipse(fbuf, fw, fh, 198, 112, 20, 11, blush)
# Vertical black oval eyes + tiny top-left white specular highlight
for ex in (86, 170):
    draw_ellipse(fbuf, fw, fh, ex, 138, 15, 25, ink)
    draw_ellipse(fbuf, fw, fh, ex - 5, 149, 5, 6, white)
# Thin short curved eyebrows
for s in range(28):
    t = s / 27.0
    ang = math.pi * (0.2 + 0.6 * t)
    draw_ellipse(fbuf, fw, fh, 86 + (t - 0.5) * 34, 176 + math.sin(ang) * 7, 3.8, 3.8, ink)
    draw_ellipse(fbuf, fw, fh, 170 + (t - 0.5) * 34, 176 + math.sin(ang) * 7, 3.8, 3.8, ink)
# Simple thin curved smile line (no realistic lips or teeth)
for s in range(44):
    t = s / 43.0
    sx = 128 + (t - 0.5) * 58
    sy = 96 - math.sin(math.pi * t) * 18
    draw_ellipse(fbuf, fw, fh, sx, sy, 3.8, 3.8, ink)
face_img = save_rgba_image("face_kacaurus", fw, fh, fbuf, os.path.join(tex_dir, "face_kacaurus.png"))

# (b) rt03_sign.png — Royal blue Indonesian street sign "RT 03"
sw, sh = 512, 256
sbuf = [0.0] * (sw * sh * 4)
royal_blue = (0.09, 0.28, 0.72, 1.0)
for i in range(0, sw * sh * 4, 4):
    sbuf[i], sbuf[i+1], sbuf[i+2], sbuf[i+3] = royal_blue
# Crisp white border frame
draw_rect(sbuf, sw, sh, 16, 16, sw - 16, 28, white)
draw_rect(sbuf, sw, sh, 16, sh - 28, sw - 16, sh - 16, white)
draw_rect(sbuf, sw, sh, 16, 16, 28, sh - 16, white)
draw_rect(sbuf, sw, sh, sw - 28, 16, sw - 16, sh - 16, white)
# Simple 5x7 crisp bitmap font for "RT 03"
FONT = {
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "0": ["01110","10001","10011","10101","11001","10001","01110"],
    "3": ["11110","00001","00001","01110","00001","00001","11110"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
}
def draw_text(buf, w, h, text, x_start, y_top, scale, col):
    cx = x_start
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    y0 = y_top - (row_i + 1) * scale
                    draw_rect(buf, w, h, cx + col_i * scale, y0, cx + (col_i + 1) * scale - 1, y0 + scale - 1, col)
        cx += 6 * scale
draw_text(sbuf, sw, sh, "RT 03", 58, 198, 13, white)
# Small white stripe accent under text
draw_rect(sbuf, sw, sh, 60, 62, sw - 60, 74, (0.98, 0.80, 0.22, 1.0))
rt_img = save_rgba_image("rt03_sign", sw, sh, sbuf, os.path.join(tex_dir, "rt03_sign.png"))

# (c) uang_2000.png — Indonesian Rp 2.000 banknote (cool grey-blue tone)
uw, uh = 256, 128
ubuf = [0.0] * (uw * uh * 4)
note_bg = (0.64, 0.72, 0.76, 1.0)
note_dk = (0.30, 0.38, 0.44, 1.0)
note_lt = (0.86, 0.90, 0.92, 1.0)
for i in range(0, uw * uh * 4, 4):
    ubuf[i], ubuf[i+1], ubuf[i+2], ubuf[i+3] = note_bg
draw_rect(ubuf, uw, uh, 8, 8, uw - 8, 14, note_dk)
draw_rect(ubuf, uw, uh, 8, uh - 14, uw - 8, uh - 8, note_dk)
draw_rect(ubuf, uw, uh, 8, 8, 14, uh - 8, note_dk)
draw_rect(ubuf, uw, uh, uw - 14, 8, uw - 8, uh - 8, note_dk)
draw_ellipse(ubuf, uw, uh, 74, 64, 30, 38, note_lt)
draw_ellipse(ubuf, uw, uh, 74, 64, 20, 28, note_dk)
# "2000" stylized block
FONT["2"] = ["01110","10001","00001","00110","01000","10000","11111"]
draw_text(ubuf, uw, uh, "2000", 122, 86, 5, note_dk)
uang_img = save_rgba_image("uang_2000", uw, uh, ubuf, os.path.join(tex_dir, "uang_2000.png"))

# === 2. 3-Step Toon Shader & Dark-Brown Outline Material ===
mat_outline = bpy.data.materials.new("outline_dark_brown")
mat_outline.use_nodes = True
mat_outline.use_backface_culling = True
nodes = mat_outline.node_tree.nodes
nodes.clear()
em = nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (0.14, 0.09, 0.07, 1.0)
out = nodes.new("ShaderNodeOutputMaterial")
mat_outline.node_tree.links.new(em.outputs["Emission"], out.inputs["Surface"])

def make_toon_mat(name, base_rgb):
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
    # 3-step cel shading: cool shadow, mid tone, warm lit highlight
    r, g, b = base_rgb
    cr.elements[0].position = 0.0
    cr.elements[0].color = (r * 0.56, g * 0.54, b * 0.66, 1.0)
    e1 = cr.elements.new(0.28)
    e1.color = (r * 0.90, g * 0.88, b * 0.88, 1.0)
    cr.elements[1].position = 0.68
    cr.elements[1].color = (min(r * 1.12, 1.0), min(g * 1.08, 1.0), min(b * 1.02, 1.0), 1.0)
    em_n = nt.nodes.new("ShaderNodeEmission")
    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em_n.inputs["Color"])
    nt.links.new(em_n.outputs["Emission"], out_n.inputs["Surface"])
    return m

def make_decal_mat(name, image, alpha_clip=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    em_n = nt.nodes.new("ShaderNodeEmission")
    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    if alpha_clip:
        trans = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tex.outputs["Color"], em_n.inputs["Color"])
        nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
        nt.links.new(em_n.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out_n.inputs["Surface"])
    else:
        nt.links.new(tex.outputs["Color"], em_n.inputs["Color"])
        nt.links.new(em_n.outputs["Emission"], out_n.inputs["Surface"])
    return m

def convert_to_toon(obj):
    if obj.type != "MESH":
        return
    for idx, slot in enumerate(obj.material_slots):
        m = slot.material
        if not m or m.name.startswith("outline_") or m.name.startswith("decal_"):
            continue
        rgb = (0.8, 0.78, 0.74)
        if m.use_nodes:
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                c = bsdf.inputs["Base Color"].default_value
                rgb = (c[0], c[1], c[2])
        slot.material = make_toon_mat(f"toon_{m.name}", rgb)

def add_outline(obj, thickness=-0.011):
    if obj.type != "MESH":
        return
    if any(k in obj.name.lower() for k in ("decal", "uang_2000", "face", "ground", "paving", "wall")):
        return
    obj.data.materials.append(mat_outline)
    mod = obj.modifiers.new("ToonOutline", 'SOLIDIFY')
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = len(obj.data.materials) - 1

def import_glb(filename, prefix, loc, rot_z=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(models_dir, filename))
    imported = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(prefix, None)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z))
    scene.collection.objects.link(root)
    for o in imported:
        o.name = f"{prefix}_{o.name}"
        if o.parent is None:
            o.parent = root
        convert_to_toon(o)
        add_outline(o, thickness=-0.010)
    return root, imported

# === 3. Import Sculta GLB Assets ===
char_root, char_objs = import_glb("char_tukang_parkir.glb", "tukang_parkir", (0.0, 0.0, 0.0), rot_z=6.0)
moto_root, _ = import_glb("prop_motor_matic.glb", "motor_matic", (-1.58, -0.35, 0.0), rot_z=-26.0)
sign_root, _ = import_glb("prop_plang_rt03.glb", "plang_rt03", (1.62, 0.55, 0.0), rot_z=-12.0)
warung_root, _ = import_glb("prop_warung.glb", "warung", (0.65, 2.75, 0.0), rot_z=-8.0)

# === 4. Attach Crisp 2D Decal Planes (Face, RT 03 Sign, Rp 2.000) ===
# (a) Face decal flush on front of head (facing -Y)
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, -0.205, 1.44), rotation=(math.pi / 2.0, 0.0, 0.0))
face_d = bpy.context.active_object
face_d.name = "decal_face_kacaurus"
face_d.scale = (0.34, 0.30, 1.0)
face_d.data.materials.append(make_decal_mat("decal_face_mat", face_img, alpha_clip=True))
face_d.parent = char_root

# (b) RT 03 sign decal flush on front of board_face
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, -0.044, 2.10), rotation=(math.pi / 2.0, 0.0, 0.0))
rt_d = bpy.context.active_object
rt_d.name = "decal_rt03"
rt_d.scale = (0.86, 0.46, 1.0)
rt_d.data.materials.append(make_decal_mat("decal_rt03_mat", rt_img, alpha_clip=False))
rt_d.parent = sign_root

# (c) Rp 2.000 banknote decal flush on front of uang_2000 mesh
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.48, -0.462, 1.07), rotation=(math.radians(98), math.radians(-12), math.radians(-16)))
uang_d = bpy.context.active_object
uang_d.name = "decal_uang_2000"
uang_d.scale = (0.24, 0.12, 1.0)
uang_d.data.materials.append(make_decal_mat("decal_uang_mat", uang_img, alpha_clip=False))
uang_d.parent = char_root

# === 5. Indonesian Alley Diorama Environment ===
def make_box(name, loc, scl, mat_name, rgb, outline=False):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scl
    o.data.materials.append(make_toon_mat(mat_name, rgb))
    if outline:
        add_outline(o, thickness=-0.012)
    return o

# Asphalt alley base + sidewalk curb
make_box("ground_asphalt", (0.0, 0.6, -0.10), (12.0, 10.0, 0.20), "toon_asphalt", (0.34, 0.33, 0.35))
make_box("ground_sidewalk", (0.0, 2.75, 0.04), (11.5, 3.2, 0.10), "toon_curb", (0.76, 0.72, 0.64))

# Warm creamy beige plaster alley walls behind warung & side fence
make_box("wall_alley_back", (-1.8, 3.85, 1.55), (7.5, 0.32, 3.1), "toon_wall_cream", (0.94, 0.87, 0.74))
make_box("wall_alley_side", (3.6, 1.8, 1.45), (0.32, 5.2, 2.9), "toon_wall_cream", (0.94, 0.87, 0.74))
make_box("wall_cap_terracotta", (-1.8, 3.85, 3.15), (7.8, 0.65, 0.22), "toon_terracotta", (0.78, 0.35, 0.22), outline=True)

# Cozy potted plant next to RT 03 sign
bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.22, depth=0.34, location=(2.22, 0.95, 0.17))
pot = bpy.context.active_object
pot.name = "pot_terracotta"
pot.data.materials.append(make_toon_mat("toon_pot", (0.78, 0.36, 0.22)))
add_outline(pot, -0.01)

bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.32, location=(2.22, 0.95, 0.56))
bush = bpy.context.active_object
bush.name = "plant_bush"
bush.data.materials.append(make_toon_mat("toon_leaf", (0.28, 0.64, 0.26)))
add_outline(bush, -0.01)

# === 6. Golden-Hour Lighting & Cool Ambient Fill ===
world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    # Cool-purple/blue (#7B8CDE) ambient fill
    bg.inputs["Color"].default_value = (0.48, 0.55, 0.87, 1.0)
    bg.inputs["Strength"].default_value = 0.75

# Warm golden-hour directional sunlight (#FFD28E)
bpy.ops.object.light_add(type='SUN', location=(4.5, -5.0, 6.2))
sun = bpy.context.active_object
sun.name = "Sun_GoldenHour"
sun.data.color = (1.0, 0.824, 0.557)
sun.data.energy = 3.2
sun.data.angle = math.radians(2.8)
sun.rotation_euler = (math.radians(52), math.radians(10), math.radians(32))

# === 7. 35mm Medium-Shot Camera with Subtle Depth of Field ===
bpy.ops.object.camera_add(location=(0.15, -4.85, 1.72))
cam = bpy.context.active_object
cam.name = "Camera"
cam.data.lens = 35
direction = Vector((0.0, 0.25, 1.18)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = 5.0
cam.data.dof.aperture_fstop = 5.6
scene.camera = cam

# === 8. Save .blend & Render ===
blend_path = os.path.join(base_dir, "tukang_parkir_diorama.blend")
render_path = os.path.join(base_dir, "tukang_parkir_render.png")
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1080
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = render_path

bpy.ops.wm.save_as_mainfile(filepath=blend_path)
bpy.ops.render.render(write_still=True)
print(f"DONE_DIORAMA saved={blend_path} render={render_path}")
