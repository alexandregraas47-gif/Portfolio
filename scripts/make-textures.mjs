#!/usr/bin/env node
/**
 * Génère les textures de matières (raccordables sans couture) dans public/tex/ :
 *   concrete  : béton ciré (sol)      → _albedo, _rough, _normal
 *   plaster   : enduit (murs)         → _rough, _normal   (couleur = teinte de l'étage)
 *   marble    : marbre blanc (socles) → _albedo, _rough
 *   oak       : chêne (bureau)        → _albedo, _rough, _normal
 * Tout est procédural : pas de droits à gérer. Relancer : npm run textures
 */
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const OUT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'public', 'tex');

/* ---------- bruit de gradient périodique (raccordable) ---------- */
function rng(seed) { return () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296); }
function makeNoise(seed) {
  const r = rng(seed), P = 256, g = new Float32Array(P * 2), perm = new Uint16Array(P * 2);
  for (let i = 0; i < P; i++) { const a = r() * Math.PI * 2; g[i * 2] = Math.cos(a); g[i * 2 + 1] = Math.sin(a); perm[i] = i; }
  for (let i = P - 1; i > 0; i--) { const j = (r() * (i + 1)) | 0; [perm[i], perm[j]] = [perm[j], perm[i]]; }
  for (let i = 0; i < P; i++) perm[P + i] = perm[i];
  const fade = (t) => t * t * t * (t * (t * 6 - 15) + 10);
  // période px, py (en cellules) pour le raccord
  return (x, y, px, py) => {
    const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
    const h = (ix, iy) => perm[(perm[((ix % px) + px) % px] + (((iy % py) + py) % py)) & 255];
    const d = (ix, iy, dx, dy) => { const k = h(ix, iy) * 2; return g[k] * dx + g[k + 1] * dy; };
    const u = fade(xf), v = fade(yf);
    const a = d(xi, yi, xf, yf), b = d(xi + 1, yi, xf - 1, yf), c = d(xi, yi + 1, xf, yf - 1), e = d(xi + 1, yi + 1, xf - 1, yf - 1);
    return (a + (b - a) * u) + ((c + (e - c) * u) - (a + (b - a) * u)) * v; // ~[-0.7, 0.7]
  };
}
function fbm(noise, x, y, base, oct, gain = 0.5) {
  let s = 0, amp = 1, f = base, norm = 0;
  for (let o = 0; o < oct; o++) { s += amp * noise(x * f, y * f, f, f); norm += amp; amp *= gain; f *= 2; }
  return s / norm;
}

/* ---------- écriture ---------- */
const clamp = (v) => Math.max(0, Math.min(255, Math.round(v)));
async function save(name, W, H, ch, fn) {
  const buf = Buffer.alloc(W * H * ch);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const v = fn(x, y), o = (y * W + x) * ch;
    for (let c = 0; c < ch; c++) buf[o + c] = clamp(Array.isArray(v) ? v[c] : v);
  }
  await sharp(buf, { raw: { width: W, height: H, channels: ch } }).webp({ quality: 86 }).toFile(path.join(OUT, name + '.webp'));
  console.log('  ✓', name);
}
/** Carte de normales à partir d'une carte de hauteur (raccord respecté). */
function normalFrom(h, W, H, strength) {
  return (x, y) => {
    const at = (i, j) => h[((j + H) % H) * W + ((i + W) % W)];
    const dx = (at(x + 1, y) - at(x - 1, y)) * strength, dy = (at(x, y + 1) - at(x, y - 1)) * strength;
    const l = Math.hypot(dx, dy, 1);
    return [(-dx / l * 0.5 + 0.5) * 255, (-dy / l * 0.5 + 0.5) * 255, (1 / l * 0.5 + 0.5) * 255];
  };
}
function field(W, H, fn) { const a = new Float32Array(W * H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) a[y * W + x] = fn(x, y); return a; }

await mkdir(OUT, { recursive: true });

/* Béton ciré : nuages doux + grain + quelques pores */
{
  const W = 1024, n1 = makeNoise(11), n2 = makeNoise(12), n3 = makeNoise(13);
  const cloud = field(W, W, (x, y) => fbm(n1, x / W, y / W, 3, 6, 0.55));
  const grain = field(W, W, (x, y) => fbm(n2, x / W, y / W, 64, 3, 0.6));
  const pores = field(W, W, (x, y) => { const v = fbm(n3, x / W, y / W, 96, 2); return v < -0.42 ? 1 : 0; });
  await save('concrete_albedo', W, W, 3, (x, y) => {
    const i = y * W + x, t = 0.5 + cloud[i] * 0.9 + grain[i] * 0.18 - pores[i] * 0.25;
    const v = 148 + (t - 0.5) * 70; return [v * 0.97, v * 0.97, v * 1.02];
  });
  await save('concrete_rough', W, W, 1, (x, y) => { const i = y * W + x; return 120 + cloud[i] * 90 + grain[i] * 40 + pores[i] * 60; });
  const h = field(W, W, (x, y) => { const i = y * W + x; return grain[i] * 0.6 - pores[i] * 0.8; });
  await save('concrete_normal', W, W, 3, normalFrom(h, W, W, 1.2));
}

/* Enduit : relief fin et irrégulier, mat */
{
  const W = 512, n1 = makeNoise(21), n2 = makeNoise(22);
  const h = field(W, W, (x, y) => fbm(n1, x / W, y / W, 8, 5, 0.55) + fbm(n2, x / W, y / W, 48, 3) * 0.35);
  await save('plaster_normal', W, W, 3, normalFrom(h, W, W, 2.2));
  await save('plaster_rough', W, W, 1, (x, y) => 205 + h[y * W + x] * 60);
}

/* Marbre blanc : quelques veines fines et irrégulières sur un fond nuageux */
{
  const W = 1024, n1 = makeNoise(31), n2 = makeNoise(32), n3 = makeNoise(33);
  const sstep = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const veins = field(W, W, (x, y) => {
    const u = x / W, v = y / W, t = fbm(n1, u, v, 2, 6, 0.6) * 5;
    const main = 1 - sstep(0, 0.07, Math.abs(Math.sin((u * 1 + v * 1) * Math.PI * 2 + t)));
    const sec = 1 - sstep(0, 0.035, Math.abs(Math.sin((u * 2 - v * 1) * Math.PI * 2 + t * 1.7 + fbm(n3, u, v, 3, 4) * 3)));
    return Math.min(1, main * 0.85 + sec * 0.45);
  });
  await save('marble_albedo', W, W, 3, (x, y) => {
    const i = y * W + x, cloud = fbm(n2, x / W, y / W, 4, 5) * 16, d = veins[i] * 110;
    const base = 236 + cloud; return [base - d, base - d * 0.97, base - d * 0.9];
  });
  await save('marble_rough', W, W, 1, (x, y) => 38 + fbm(n2, x / W, y / W, 8, 3) * 25 + veins[y * W + x] * 20);
}

/* Chêne : cernes ondulés + fibres fines étirées le long du fil (axe X) */
{
  const W = 1024, n1 = makeNoise(41), n2 = makeNoise(42), n3 = makeNoise(43);
  const fiber = (u, v) => n3(u * 4, v * 192, 4, 192) * 0.6 + n3(u * 8, v * 384, 8, 384) * 0.4;
  const ring = field(W, W, (x, y) => {
    const u = x / W, v = y / W, warp = fbm(n1, u, v, 1, 4, 0.55) * 4 + fbm(n2, u, v, 2, 3) * 1.2;
    return Math.pow(Math.sin((v * 9 + warp) * Math.PI * 2) * 0.5 + 0.5, 3);
  });
  const fib = field(W, W, (x, y) => fiber(x / W, y / W));
  await save('oak_albedo', W, W, 3, (x, y) => {
    const i = y * W + x, t = ring[i] * 0.3 + fib[i] * 0.35 + fbm(n2, x / W, y / W, 3, 3) * 0.25;
    return [188 - t * 70, 142 - t * 58, 98 - t * 44];
  });
  await save('oak_rough', W, W, 1, (x, y) => 140 + ring[y * W + x] * 40 + fib[y * W + x] * 30);
  const h = field(W, W, (x, y) => fib[y * W + x] * 0.8 + ring[y * W + x] * 0.2);
  await save('oak_normal', W, W, 3, normalFrom(h, W, W, 1.6));
}
console.log('Textures écrites dans public/tex/');
