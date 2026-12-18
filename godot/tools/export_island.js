// Exports the island from the web version into godot/island/.
// Usage: serve site/ on :8765, then: node godot/tools/export_island.js  (needs puppeteer-core)
const fs = require('fs'), path = require('path');
const puppeteer = require(process.env.PUPPETEER || 'puppeteer-core');
(async () => {
  const out = path.join(__dirname, '..', 'island');
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', protocolTimeout: 900000, args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage(); await p.setViewport({ width: 400, height: 300 });
  p.on('console', m => { if (/GODOT|rror/.test(m.text())) console.log(m.text()); });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:8765/?export=godot');
  await p.waitForFunction('window.__godot', { timeout: 900000, polling: 3000 });
  const kinds = await p.evaluate('window.__godot.kinds.length');
  fs.writeFileSync(path.join(out, 'world.glb'), Buffer.from(await p.evaluate('window.__godot.world'), 'base64'));
  const data = await p.evaluate('window.__godot.data'); data.kinds = [];
  for (let k = 0; k < kinds; k++) {
    fs.writeFileSync(path.join(out, `kind_${k}.glb`), Buffer.from(await p.evaluate(`window.__godot.kinds[${k}].mesh`), 'base64'));
    data.kinds.push(await p.evaluate(`({xf: window.__godot.kinds[${k}].xf, col: window.__godot.kinds[${k}].col})`));
  }
  fs.writeFileSync(path.join(out, 'island.json'), JSON.stringify(data));
  console.log('written', fs.readdirSync(out).join(' '));
  await b.close();
})();
