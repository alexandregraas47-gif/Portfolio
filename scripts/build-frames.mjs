#!/usr/bin/env node
/**
 * Images rendues par Blender → site.
 *   <dossier de rendus>/<nom>/NNN.jpg  →  public/frames/<nom>/NNN.webp   (+ src/generated/tower.json)
 *
 * <nom> = "elevator" ou le slug d'une salle. L'ordre des étages vient de "tower" dans src/content.json.
 *
 *   node scripts/build-frames.mjs <dossier de rendus>
 */
import { readdir, mkdir, readFile, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SRC = path.resolve(process.argv[2] || path.join(root, 'renders'));
const OUT = path.join(root, 'public', 'frames');
const content = JSON.parse(await readFile(path.join(root, 'src', 'content.json'), 'utf8'));
const tower = content.tower; // [{ slug, focus }]

async function convert(name) {
  const dir = path.join(SRC, name);
  if (!existsSync(dir)) throw new Error(`Rendus manquants : ${dir}`);
  const files = (await readdir(dir)).filter((f) => /^\d+\.(jpg|png)$/.test(f)).sort();
  await mkdir(path.join(OUT, name), { recursive: true });
  for (const [i, f] of files.entries()) {
    const out = path.join(OUT, name, String(i + 1).padStart(3, '0') + '.webp');
    await sharp(path.join(dir, f)).resize({ width: 1280, withoutEnlargement: true }).webp({ quality: 74, effort: 5 }).toFile(out);
  }
  console.log(`  ✓ ${name} : ${files.length} images`);
  return files.length;
}

const manifest = { elevator: { count: await convert('elevator') }, rooms: [] };
for (const r of tower) manifest.rooms.push({ slug: r.slug, count: await convert(r.slug), focus: r.focus ?? 0.5, panel: r.panel ?? 'l' });
await mkdir(path.join(root, 'src', 'generated'), { recursive: true });
await writeFile(path.join(root, 'src', 'generated', 'tower.json'), JSON.stringify(manifest, null, 2) + '\n');
console.log('Manifeste : src/generated/tower.json');
