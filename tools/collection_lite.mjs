// The game's small copy of site/collection.bin (the Studio's Blender collection, 6 MB): every name, so the game
// still knows a tree or a building by its name, but only the small untextured pieces that lie on the island (the
// bank boulders, lily pads and fish). Anything else on the island makes the game load the whole file.
// Run after collection.bin changes: node tools/collection_lite.mjs   (--check only compares)
import { readFileSync, writeFileSync } from 'node:fs'
import { gzipSync, gunzipSync } from 'node:zlib'

const site = new URL('../site/', import.meta.url)
const full = JSON.parse(gunzipSync(readFileSync(new URL('collection.bin', site))))
const lite = { images: {}, materials: {}, items: {} }
for (const [name, [category, parts]] of Object.entries(full.items)) {
  const keep = category === 'Pond' && !Object.keys(parts).some(key => full.materials[key]?.image)
  lite.items[name] = [category, keep ? parts : null]
  if (keep) for (const key of Object.keys(parts)) if (full.materials[key]) lite.materials[key] = full.materials[key]
}
const out = new URL('collection-lite.bin', site), json = JSON.stringify(lite)
if (process.argv.includes('--check')) {
  if (gunzipSync(readFileSync(out)).toString() !== json) { console.error('site/collection-lite.bin is old: node tools/collection_lite.mjs'); process.exit(1) }
} else writeFileSync(out, gzipSync(json, { level: 9 }))
