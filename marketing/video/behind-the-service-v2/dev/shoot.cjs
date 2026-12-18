// usage: node dev/shoot.js out.png "az,el,dist,tx,ty,tz,fov" [...]
const { chromium } = require('playwright'); const path = require('path'); const http = require('http'); const fs = require('fs');
const root = path.resolve(__dirname, '..');
const srv = http.createServer((q, s) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); s.end(d); }); }).listen(8771);
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('console', m => console.log('page:', m.text())); p.on('pageerror', e => console.log('ERR', e.message));
  const t0 = Date.now(); await p.goto('http://localhost:8771/dev/test.html'); await p.waitForFunction('window.ready', null, { timeout: 120000 });
  console.log('setup ms', Date.now() - t0);
  if (process.argv[4]) await p.evaluate(process.argv[4]);
  const args = process.argv[3].split(';');
  for (let i = 0; i < args.length; i++) {
    const [cv, code] = args[i].split('|');
    if (code) await p.evaluate(code);
    const v = cv.split(',').map(Number);
    const ms = await p.evaluate(v => window.shot(...v), v); console.log('frame ms', Math.round(ms));
    await p.locator('#c').screenshot({ path: process.argv[2].replace('.png', `-${i}.png`) });
  }
  await b.close(); srv.close();
})();
