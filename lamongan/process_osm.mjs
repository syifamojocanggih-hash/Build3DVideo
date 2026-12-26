import fs from "node:fs";
import path from "node:path";

const dir = "c:\\Users\\ASUS\\Documents\\Proyek 3D Content\\lamongan";
const raw = JSON.parse(fs.readFileSync(path.join(dir, "osm_raw.json"), "utf8").replace(/^\uFEFF/, ""));

const LAT0 = -7.12045;
const LON0 = 112.41568;
const COS_LAT0 = Math.cos((LAT0 * Math.PI) / 180);
const M_PER_DEG_LON = 111320 * COS_LAT0;
const M_PER_DEG_LAT = 110574;

function toXY(lat, lon) {
  return {
    x: Number(((lon - LON0) * M_PER_DEG_LON).toFixed(2)),
    y: Number(((lat - LAT0) * M_PER_DEG_LAT).toFixed(2)),
  };
}

function polyArea(pts) {
  if (pts.length < 3) return 0;
  let sum = 0;
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i];
    const b = pts[(i + 1) % pts.length];
    sum += a.x * b.y - b.x * a.y;
  }
  return Math.abs(sum) / 2;
}

function centroid(pts) {
  if (!pts.length) return { x: 0, y: 0 };
  // Use unique vertices if closed ring
  const n =
    pts.length > 1 &&
    pts[0].x === pts[pts.length - 1].x &&
    pts[0].y === pts[pts.length - 1].y
      ? pts.length - 1
      : pts.length;
  let sx = 0,
    sy = 0;
  for (let i = 0; i < n; i++) {
    sx += pts[i].x;
    sy += pts[i].y;
  }
  return { x: Number((sx / n).toFixed(2)), y: Number((sy / n).toFixed(2)) };
}

function bbox(pts) {
  let minX = Infinity,
    minY = Infinity,
    maxX = -Infinity,
    maxY = -Infinity;
  for (const p of pts) {
    if (p.x < minX) minX = p.x;
    if (p.y < minY) minY = p.y;
    if (p.x > maxX) maxX = p.x;
    if (p.y > maxY) maxY = p.y;
  }
  return {
    minX: Number(minX.toFixed(2)),
    minY: Number(minY.toFixed(2)),
    maxX: Number(maxX.toFixed(2)),
    maxY: Number(maxY.toFixed(2)),
    w: Number((maxX - minX).toFixed(2)),
    h: Number((maxY - minY).toFixed(2)),
  };
}

const buildings = [];
const parks = [];
const amenities = [];
const highways = [];
const namedNodes = [];

for (const el of raw.elements) {
  const tags = el.tags || {};
  if (el.type === "node") {
    if (tags.name) {
      namedNodes.push({ id: el.id, name: tags.name, ...toXY(el.lat, el.lon), tags });
    }
    continue;
  }
  if (!el.geometry || !el.geometry.length) continue;
  const pts = el.geometry.map((g) => toXY(g.lat, g.lon));
  const isClosed =
    pts.length >= 4 &&
    pts[0].x === pts[pts.length - 1].x &&
    pts[0].y === pts[pts.length - 1].y;
  const item = {
    id: el.id,
    name: tags.name || "",
    tags,
    pts,
    closed: isClosed,
    center: centroid(pts),
    bbox: bbox(pts),
    area_m2: isClosed ? Number(polyArea(pts).toFixed(1)) : 0,
  };
  if (tags.building) buildings.push(item);
  else if (tags.leisure) parks.push(item);
  else if (tags.amenity) amenities.push(item);
  else if (tags.highway) highways.push(item);
}

const plan = {
  origin: { lat0: LAT0, lon0: LON0, m_per_deg_lon: Number(M_PER_DEG_LON.toFixed(3)), m_per_deg_lat: M_PER_DEG_LAT },
  attribution: "© kontributor OpenStreetMap",
  counts: {
    buildings: buildings.length,
    parks: parks.length,
    amenities: amenities.length,
    highways: highways.length,
    namedNodes: namedNodes.length,
  },
  buildings,
  parks,
  amenities,
  highways,
  namedNodes,
};

fs.writeFileSync(path.join(dir, "site_plan_meters.json"), JSON.stringify(plan, null, 2), "utf8");

// Log key summary metrics
console.log("ORIGIN:", plan.origin);
console.log("COUNTS:", plan.counts);
console.log("\n=== PARKS / LEISURE ===");
for (const p of parks) {
  console.log(`  ${p.id} "${p.name}" leisure=${p.tags.leisure} center=(${p.center.x}, ${p.center.y}) size=${p.bbox.w}x${p.bbox.h}m area=${p.area_m2}m²`);
}
console.log("\n=== KEY AMENITIES ===");
for (const a of amenities) {
  console.log(`  ${a.id} "${a.name}" amenity=${a.tags.amenity} center=(${a.center.x}, ${a.center.y}) size=${a.bbox.w}x${a.bbox.h}m area=${a.area_m2}m²`);
}
console.log("\n=== NAMED OR LARGE BUILDINGS (>150 m²) ===");
for (const b of buildings.filter((x) => x.name || x.area_m2 >= 150).sort((a, b) => b.area_m2 - a.area_m2).slice(0, 25)) {
  console.log(`  ${b.id} "${b.name}" b=${b.tags.building} center=(${b.center.x}, ${b.center.y}) size=${b.bbox.w}x${b.bbox.h}m area=${b.area_m2}m²`);
}

// Generate crisp architectural top-down SVG (-220..220 m X, -200..200 m Y)
const W = 1200, H = 1080;
const HALF_X = 230, HALF_Y = 207;
const sx = (x) => ((x + HALF_X) / (2 * HALF_X)) * W;
const sy = (y) => ((HALF_Y - y) / (2 * HALF_Y)) * H;

const polyPts = (pts) => pts.map((p) => `${sx(p.x).toFixed(1)},${sy(p.y).toFixed(1)}`).join(" ");

let svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <rect width="${W}" height="${H}" fill="#f4f1ea"/>
  <g stroke="#e0dbd0" stroke-width="1">`;

// 50m grid
for (let gx = -200; gx <= 200; gx += 50) {
  svg += `<line x1="${sx(gx).toFixed(1)}" y1="0" x2="${sx(gx).toFixed(1)}" y2="${H}"/>`;
}
for (let gy = -200; gy <= 200; gy += 50) {
  svg += `<line x1="0" y1="${sy(gy).toFixed(1)}" x2="${W}" y2="${sy(gy).toFixed(1)}"/>`;
}
svg += `</g>`;

// Parks / leisure
for (const p of parks) {
  if (!p.closed) continue;
  const fill = p.tags.leisure === "pitch" ? "#b7d6a8" : "#c7e2b3";
  svg += `<polygon points="${polyPts(p.pts)}" fill="${fill}" stroke="#5f8d4e" stroke-width="2"/>`;
}

// Amenities (parking, marketplace, etc.)
for (const a of amenities) {
  if (!a.closed) continue;
  const fill = a.tags.amenity === "parking" ? "#d9d7d0" : a.tags.amenity === "marketplace" ? "#f1e0c5" : "#e3dfd5";
  svg += `<polygon points="${polyPts(a.pts)}" fill="${fill}" stroke="#8c867a" stroke-width="1.2" stroke-dasharray="4,3"/>`;
}

// Highways
const hwWidth = { primary: 11, secondary: 9, tertiary: 7.5, residential: 4.5, service: 3, footway: 1.8, path: 1.5 };
const hwColor = { primary: "#f2c14e", secondary: "#f6d88c", tertiary: "#ffffff", residential: "#ffffff", service: "#f5f5f5", footway: "#c8b8a6", path: "#c8b8a6" };
for (const h of highways) {
  const type = h.tags.highway;
  const sw = hwWidth[type] || 3;
  const col = hwColor[type] || "#e8e8e8";
  const d = h.pts.map((p, i) => `${i === 0 ? "M" : "L"}${sx(p.x).toFixed(1)},${sy(p.y).toFixed(1)}`).join(" ");
  if (sw >= 4) svg += `<path d="${d}" fill="none" stroke="#999" stroke-width="${sw + 1.5}" stroke-linecap="round" stroke-linejoin="round"/>`;
  svg += `<path d="${d}" fill="none" stroke="${col}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"/>`;
}

// Buildings
for (const b of buildings) {
  if (!b.closed) continue;
  const isMosque = b.tags.building === "mosque" || b.tags.amenity === "place_of_worship";
  const isGov = b.tags.building === "office" || b.tags.building === "government_office";
  const fill = isMosque ? "#2d6a4f" : isGov ? "#457b9d" : "#b8b2a6";
  const stroke = isMosque ? "#1b4332" : isGov ? "#1d3557" : "#6b665c";
  svg += `<polygon points="${polyPts(b.pts)}" fill="${fill}" fill-opacity="0.88" stroke="${stroke}" stroke-width="${isMosque || isGov ? 2 : 0.8}"/>`;
}

// Origin crosshair (0,0) = (-7.12045, 112.41568)
const ox = sx(0), oy = sy(0);
svg += `<g stroke="#d62828" stroke-width="2">
  <line x1="${ox - 14}" y1="${oy}" x2="${ox + 14}" y2="${oy}"/>
  <line x1="${ox}" y1="${oy - 14}" x2="${ox}" y2="${oy + 14}"/>
  <circle cx="${ox}" cy="${oy}" r="6" fill="none"/>
</g>
<text x="${ox + 10}" y="${oy - 10}" font-family="sans-serif" font-size="11" font-weight="bold" fill="#d62828">(0,0) -7.12045, 112.41568</text>`;

// Labels for key named features
const labelStyle = `font-family="sans-serif" font-size="11" font-weight="bold" text-anchor="middle" fill="#1a1a1a" stroke="#ffffff" stroke-width="3" paint-order="stroke"`;
for (const item of [...parks, ...amenities.filter((a) => a.name), ...buildings.filter((b) => b.name)]) {
  if (!item.name) continue;
  const cx = sx(item.center.x), cy = sy(item.center.y);
  svg += `<text x="${cx.toFixed(1)}" y="${cy.toFixed(1)}" ${labelStyle}>${item.name.replace(/&/g, "&amp;")}</text>`;
  svg += `<text x="${cx.toFixed(1)}" y="${(cy + 12).toFixed(1)}" font-family="sans-serif" font-size="9" text-anchor="middle" fill="#333" stroke="#fff" stroke-width="2.5" paint-order="stroke">(${item.center.x}, ${item.center.y}) · ${item.bbox.w}×${item.bbox.h}m</text>`;
}

// Road labels (one per road name)
const seenRoads = new Set();
for (const h of highways) {
  if (!h.name || seenRoads.has(h.name)) continue;
  if (!["primary", "secondary", "tertiary"].includes(h.tags.highway)) continue;
  seenRoads.add(h.name);
  const mid = h.pts[Math.floor(h.pts.length / 2)];
  svg += `<text x="${sx(mid.x).toFixed(1)}" y="${sy(mid.y).toFixed(1)}" font-family="sans-serif" font-size="9.5" text-anchor="middle" fill="#4a4a4a" stroke="#fff" stroke-width="2.5" paint-order="stroke">${h.name.replace(/&/g, "&amp;")}</text>`;
}

// Scale bar (100 m) + North arrow + Title + Attribution
const barLen = (100 / (2 * HALF_X)) * W;
svg += `<rect x="20" y="18" width="430" height="58" rx="6" fill="rgba(255,255,255,0.9)" stroke="#ccc"/>
<text x="34" y="40" font-family="sans-serif" font-size="16" font-weight="bold" fill="#1a1a1a">Denah OSM: Alun-alun &amp; Masjid Agung Lamongan</text>
<text x="34" y="60" font-family="sans-serif" font-size="11" fill="#555">Skala 1:1 (meter) · Grid 50 m · © kontributor OpenStreetMap</text>

<g transform="translate(24, ${H - 48})">
  <rect x="-8" y="-22" width="${barLen + 56}" height="38" rx="4" fill="rgba(255,255,255,0.9)" stroke="#ccc"/>
  <rect x="0" y="0" width="${barLen / 2}" height="7" fill="#222"/>
  <rect x="${barLen / 2}" y="0" width="${barLen / 2}" height="7" fill="#fff" stroke="#222"/>
  <text x="0" y="-6" font-family="sans-serif" font-size="10" fill="#222">0</text>
  <text x="${barLen / 2}" y="-6" font-family="sans-serif" font-size="10" text-anchor="middle" fill="#222">50 m</text>
  <text x="${barLen}" y="-6" font-family="sans-serif" font-size="10" text-anchor="middle" fill="#222">100 m</text>
</g>

<g transform="translate(${W - 54}, 58)">
  <circle cx="0" cy="0" r="24" fill="rgba(255,255,255,0.9)" stroke="#ccc"/>
  <polygon points="0,-16 -6,6 0,2 6,6" fill="#d62828"/>
  <text x="0" y="18" font-family="sans-serif" font-size="11" font-weight="bold" text-anchor="middle" fill="#222">U</text>
</g>

<g transform="translate(${W - 210}, ${H - 96})">
  <rect x="0" y="0" width="190" height="78" rx="5" fill="rgba(255,255,255,0.9)" stroke="#ccc"/>
  <rect x="10" y="12" width="14" height="10" fill="#2d6a4f" stroke="#1b4332"/>
  <text x="30" y="21" font-family="sans-serif" font-size="10" fill="#222">Masjid / Musholla</text>
  <rect x="10" y="28" width="14" height="10" fill="#457b9d" stroke="#1d3557"/>
  <text x="30" y="37" font-family="sans-serif" font-size="10" fill="#222">Kantor Pemerintah</text>
  <rect x="10" y="44" width="14" height="10" fill="#c7e2b3" stroke="#5f8d4e"/>
  <text x="30" y="53" font-family="sans-serif" font-size="10" fill="#222">Alun-alun / Taman</text>
  <rect x="10" y="60" width="14" height="10" fill="#b8b2a6" stroke="#6b665c"/>
  <text x="30" y="69" font-family="sans-serif" font-size="10" fill="#222">Bangunan Sekitar</text>
</g>
</svg>`;

fs.writeFileSync(path.join(dir, "step1_osm_topdown.svg"), svg, "utf8");
console.log("\nWrote site_plan_meters.json and step1_osm_topdown.svg");
