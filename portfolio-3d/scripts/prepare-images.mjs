#!/usr/bin/env node
/**
 * Prépare les images du site : raw/<slug>/<fichier> → public/img/<slug>/<nom>-1600.webp (galerie)
 *                                                   + public/img/<slug>/<nom>-1024.webp (cadre mural)
 * <slug> = champ "slug" du projet dans src/content.json. Formats : png, jpg, jpeg, webp, tif, avif.
 *
 * Vérifie aussi src/content.json : signale les images listées mais absentes de raw/,
 * et les fichiers présents dans raw/ mais pas encore listés dans "images".
 *
 *   npm run images            ne refait que ce qui a changé
 *   npm run images -- --force tout refaire
 */
import { readdir, mkdir, stat, readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const RAW = path.join(root, 'raw');
const OUT = path.join(root, 'public', 'img');
const FORCE = process.argv.includes('--force');
const EXT = new Set(['.png', '.jpg', '.jpeg', '.webp', '.tif', '.tiff', '.avif']);
const base = (f) => path.parse(f).name;

const content = JSON.parse(await readFile(path.join(root, 'src', 'content.json'), 'utf8'));
const listed = Object.fromEntries(content.projects.map((p) => [p.slug, (p.images || []).filter((n) => !/^(https?:|data:|\/)/.test(n)).map(base)]));

let done = 0, warn = 0;
for (const slug of Object.keys(listed)) {
  const dir = path.join(RAW, slug);
  const files = existsSync(dir) ? (await readdir(dir)).filter((f) => EXT.has(path.extname(f).toLowerCase())) : [];
  const byName = new Map(files.map((f) => [base(f), f]));

  for (const name of listed[slug]) {
    if (!byName.has(name)) { console.warn(`  ⚠ ${slug} : "${name}" est listée dans content.json mais absente de raw/${slug}/`); warn++; }
  }
  const extra = files.filter((f) => !listed[slug].includes(base(f)));
  if (extra.length) { console.warn(`  ⚠ ${slug} : pas encore dans "images" de content.json → ${extra.map(base).map((n) => `"${n}"`).join(', ')}`); warn++; }

  for (const f of files) {
    const src = path.join(dir, f);
    const outDir = path.join(OUT, slug);
    const big = path.join(outDir, `${base(f)}-1600.webp`);
    const wall = path.join(outDir, `${base(f)}-1024.webp`);
    if (!FORCE && existsSync(big) && existsSync(wall) && (await stat(src)).mtimeMs <= (await stat(big)).mtimeMs) continue;
    await mkdir(outDir, { recursive: true });
    const img = sharp(src, { failOn: 'none' }).rotate(); // respecte l'orientation des photos
    await img.clone().resize({ width: 1600, height: 1600, fit: 'inside', withoutEnlargement: true }).webp({ quality: 80 }).toFile(big);
    await img.clone().resize({ width: 1024, height: 1024, fit: 'inside', withoutEnlargement: true }).webp({ quality: 78 }).toFile(wall);
    console.log(`  ✓ ${slug}/${f}`);
    done++;
  }
}
for (const d of existsSync(RAW) ? await readdir(RAW, { withFileTypes: true }) : []) {
  if (d.isDirectory() && !(d.name in listed)) { console.warn(`  ⚠ raw/${d.name}/ ne correspond à aucun "slug" de content.json`); warn++; }
}
console.log(`${done} image(s) préparée(s)${warn ? `, ${warn} avertissement(s)` : ''}.`);
