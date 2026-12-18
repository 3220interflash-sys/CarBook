// usage: node dev/film.cjs outdir t1,t2,...   -> outdir/f_<t>.jpg and a contact sheet
const { chromium } = require('playwright'); const path = require('path'); const http = require('http'); const fs = require('fs');
const root = path.resolve(__dirname, '..');
const srv = http.createServer((q, s) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); s.end(d); }); }).listen(8772);
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (!/GL Driver|GPU stall/.test(m.text())) console.log('page:', m.text()); });
  await p.goto('http://localhost:8772/dev/film.html'); await p.waitForFunction('window.ready', null, { timeout: 120000 });
  const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
  for (const t of process.argv[3].split(',').map(Number)) {
    const ms = await p.evaluate(t => window.at(t), t);
    await p.locator('#c').screenshot({ path: `${out}/f_${t.toFixed(2)}.jpg`, type: 'jpeg', quality: 80 });
    console.log(t, Math.round(ms) + 'ms');
  }
  await b.close(); srv.close();
})();
