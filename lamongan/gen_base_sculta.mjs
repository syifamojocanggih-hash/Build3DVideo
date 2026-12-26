import fs from "node:fs";
import path from "node:path";

const dir = "c:\\Users\\ASUS\\Documents\\Proyek 3D Content\\lamongan";
const plan = JSON.parse(fs.readFileSync(path.join(dir, "site_plan_meters.json"), "utf8"));

const alun = plan.parks.find((x) => x.id === 244530808);
const masjid = plan.buildings.find((x) => x.id === 342433934);
const parkir = plan.amenities.find((x) => x.id === 342433927);
const pemda = plan.buildings.find((x) => x.id === 342433930);
const bappeda = plan.buildings.find((x) => x.id === 342433936);

function cleanRing(pts) {
  const out = [];
  for (const p of pts) {
    const px = Array.isArray(p) ? p[0] : p.x;
    const py = Array.isArray(p) ? p[1] : p.y;
    if (!out.length || Math.hypot(px - out[out.length - 1][0], py - out[out.length - 1][1]) > 0.4) {
      out.push([Number(px.toFixed(2)), Number(py.toFixed(2))]);
    }
  }
  if (out.length > 1 && Math.hypot(out[0][0] - out[out.length - 1][0], out[0][1] - out[out.length - 1][1]) < 0.4) {
    out.pop();
  }
  // Ensure CCW winding for clean Sculta extrusion
  let area = 0;
  for (let i = 0; i < out.length; i++) {
    const a = out[i], b = out[(i + 1) % out.length];
    area += a[0] * b[1] - b[0] * a[1];
  }
  if (area < 0) out.reverse();
  return out;
}

const keep = new Set([
  "Jalan K.H. Hasyim Asy'ari",
  "Jalan Jenderal Basuki Rahmad",
  "Jalan Lamongrejo",
  "Jalan K.H. Ahmad Dahlan",
]);
const widths = { primary: 11.0, secondary: 9.0, tertiary: 7.5, residential: 6.5 };

const roads = [];
const dashes = [];

for (const h of plan.highways) {
  if (!keep.has(h.name)) continue;
  const hw = h.tags.highway;
  if (!widths[hw]) continue;
  const w = widths[hw] / 2;
  for (let i = 0; i < h.pts.length - 1; i++) {
    const a = h.pts[i], b = h.pts[i + 1];
    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
    if (Math.abs(mx) > 190 || Math.abs(my) > 160) continue;
    const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy);
    if (len < 1.5) continue;
    const ux = dx / len, uy = dy / len;
    const nx = -uy * w, ny = ux * w;
    roads.push(cleanRing([
      { x: a.x + nx, y: a.y + ny },
      { x: a.x - nx, y: a.y - ny },
      { x: b.x - nx, y: b.y - ny },
      { x: b.x + nx, y: b.y + ny },
    ]));
    // Clean centerline dashes strictly inside each segment
    const step = 10.0;
    const cnt = Math.floor(len / step);
    for (let k = 0; k < cnt; k++) {
      const t0 = k * step + 2.5;
      const t1 = Math.min(t0 + 4.5, len - 1.5);
      if (t1 - t0 < 2.0) continue;
      const p0x = a.x + ux * t0, p0y = a.y + uy * t0;
      const p1x = a.x + ux * t1, p1y = a.y + uy * t1;
      const dw = 0.22;
      dashes.push(cleanRing([
        { x: p0x - uy * dw, y: p0y + ux * dw },
        { x: p0x + uy * dw, y: p0y - ux * dw },
        { x: p1x + uy * dw, y: p1y - ux * dw },
        { x: p1x - uy * dw, y: p1y + ux * dw },
      ]));
    }
  }
}

const fmt = (arr) => "[" + arr.map((p) => `(${p[0]},${p[1]})`).join(", ") + "]";

let sc = `# Clean 1:1 OSM Base — Alun-alun & Masjid Agung Lamongan (meters, Z-up)
# Origin (0,0) = (-7.12045, 112.41568) | © kontributor OpenStreetMap

ground = box(400.0, 340.0, 1.0, z0=-1.0)
  | move(-20.0, -5.0, 0.0)
  | mat("ground_base", color=(0.84, 0.82, 0.77), metallic=0.0, roughness=0.95)

alun_park = extrude2d(${fmt(cleanRing(alun.pts))}, 0.0, 0.16)
  | mat("alun_grass", color=(0.28, 0.56, 0.25), metallic=0.0, roughness=0.92)

masjid_pad = extrude2d(${fmt(cleanRing(masjid.pts))}, 0.0, 0.24)
  | mat("masjid_pad", color=(0.06, 0.30, 0.22), metallic=0.0, roughness=0.80)

parkir_masjid = extrude2d(${fmt(cleanRing(parkir.pts))}, 0.0, 0.12)
  | mat("parking_pad", color=(0.64, 0.62, 0.58), metallic=0.0, roughness=0.90)

pemda_pad = extrude2d(${fmt(cleanRing(pemda.pts))}, 0.0, 0.24)
  | mat("gov_pad", color=(0.26, 0.44, 0.62), metallic=0.0, roughness=0.85)

bappeda_pad = extrude2d(${fmt(cleanRing(bappeda.pts))}, 0.0, 0.24)
  | mat("gov_pad", color=(0.26, 0.44, 0.62), metallic=0.0, roughness=0.85)

${roads.map((r, i) => `road_${i} = extrude2d(${fmt(r)}, 0.0, 0.08) | mat("road_asphalt", color=(0.20, 0.21, 0.24), metallic=0.0, roughness=0.90)`).join("\n")}

${dashes.map((d, i) => `dash_${i} = extrude2d(${fmt(d)}, 0.08, 0.12) | mat("road_white", color=(0.96, 0.96, 0.94), metallic=0.0, roughness=0.70)`).join("\n")}

# Origin crosshair marker (0,0) = (-7.12045, 112.41568)
origin_pin = cyl(1.2, 1.5, segs=8, z0=0.16)
  | mat("origin_red", color=(0.88, 0.20, 0.18), metallic=0.0, roughness=0.60)
`;

fs.writeFileSync(path.join(dir, "lamongan_base_osm.sculta"), sc, "utf8");
console.log(`WROTE lamongan_base_osm.sculta | roads=${roads.length} | dashes=${dashes.length}`);
