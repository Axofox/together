// Run by Netlify on every deploy (netlify.toml), never needed by hand: squeezes each model to <name>.glb.gz
// (Netlify sends .glb files as they are), lists every file of the site with a fingerprint in files.json for
// sw.js, and switches site/pack.js on. What it writes is not committed.
import { readFileSync, writeFileSync, readdirSync } from 'node:fs'
import { gzipSync } from 'node:zlib'
import { createHash } from 'node:crypto'
import { join, relative, sep, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const site = process.argv[2] ? resolve(process.argv[2]) : fileURLToPath(new URL('../site', import.meta.url))
writeFileSync(join(site, 'packed.js'), 'export const PACKED = true;\n')
const files = {}, mark = data => createHash('sha1').update(data).digest('hex').slice(0, 16)
for (const entry of readdirSync(site, { recursive: true, withFileTypes: true })) {
  if (!entry.isFile() || /\.(html|gz)$/.test(entry.name) || /^(files|version)\.json$/.test(entry.name)) continue
  const full = join(entry.parentPath, entry.name), path = relative(site, full).split(sep).join('/'), data = readFileSync(full)
  files[path] = mark(data)
  if (path.endsWith('.glb')) {
    writeFileSync(full + '.gz', gzipSync(data, { level: 9 }))
    files[path + '.gz'] = files[path]
  }
}
writeFileSync(join(site, 'files.json'), JSON.stringify(files))
console.log(`packed ${Object.keys(files).length} files`)
