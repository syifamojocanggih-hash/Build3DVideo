---
name: stylized-toy-art-direction
description: Enforces a stylized blocky toy-like 3D visual style with warm toon/cel-shading and Indonesian neighborhood aesthetics. Use whenever creating 3D characters, props, shaders, or scenes inspired by Kacaurus / stylized miniature diorama animation.
---

# Stylized Toy Art Direction (Indonesian Slice-of-Life)

## A. Character Proportions & Anatomy
- **Archetype:** Chunky, rounded toy-like figure (inspired by stylized LEGO/Playmobil minifigures with softer bevels).
- **Head:** Rounded cuboid/cylinder (bevel radius ~15% of width).
- **Face (2D Flat Decal/Texture):** Minimalist vector-style facial features mapped cleanly onto the front face:
  - Eyes: Vertical black ovals with a tiny white specular dot at the top-left.
  - Eyebrows: Thin, short curved strokes.
  - Mouth: Simple thin curved line (no realistic lips or teeth).
  - Nose: Omitted or extremely subtle tiny bump.
- **Hair & Accessories:** Separate chunky sculpted mesh cap sitting cleanly on top of the head with distinct layered shapes.
- **Torso & Limbs:** Tapered boxy torso, thick cylindrical arms and legs, rounded C-shaped or mitten hands, simple block shoes.
- **Clothing:** Layer meshes with slight thickness (e.g., reflective parking vest over a t-shirt) rather than flat painted textures alone.

## B. Materials & Shading
- **Shader Type:** Toon / Cel-Shaded with soft 2-to-3 step light falloff (`Shader to RGB` + `ColorRamp` 3-step; avoid photorealistic PBR roughness/metalness).
- **Outlines:** Subtle dark-brown or muted charcoal outlines (1–2 px equivalent or inverted-hull thin outline) to separate overlapping toy parts.
- **Color Palette:** Warm, saturated, nostalgic afternoon tones (creamy beige walls, terracotta roofs, bright neon-green/orange accents for vests, royal blue street signs).

## C. Lighting & Camera
- **Lighting:** Warm golden-hour directional sunlight (`#FFE4B5` / `#FFD28E`) casting soft-edged shadows, paired with a cool-purple/blue ambient fill (`#7B8CDE`) in shaded areas.
- **Camera:** Medium shot or slight high-angle diorama framing (35mm–50mm focal length) with subtle depth of field.

## D. Environmental Storytelling (Indonesian Context)
- Always include grounded local details in simplified chunky geometry: blue-and-white "RT/RW" signs, wooden warung stalls, simplified matic scooters, paving blocks/asphalt alleys, and props like Rp 2.000 banknotes.
