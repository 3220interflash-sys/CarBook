// One comparison board per palette: swatches, the website, and three app screens.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const OUT = process.argv[2], BK = require('path').join(__dirname, '..', 'brand-kit', 'fonts') + '/';
const b64 = f => 'data:font/ttf;base64,' + fs.readFileSync(BK + f).toString('base64');
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const B = {
  green:  { n: 'Current green', sub: 'What MotorPal uses today, for comparison', bg: '#0A0A0A', ink: '#00C47F', s: ['#051B10','#006E47','#007A51','#00A86B','#00C47F','#E6FFF4'], roles: ['Button text','Logo "Pal" on white','Deep mint','Brand mint','Bright mint','Light'] },
  rose:   { n: 'Dusty Rose', sub: 'Soft, modern pink on a deep plum-black', bg: '#140A0E', ink: '#E7A9BA', s: ['#381A27','#6E2D40','#98546D','#C27C92','#E7A9BA','#F7E4E9'] },
  copper: { n: 'Burnt Copper', sub: 'Rich, earthy copper on a warm brown-black', bg: '#130B06', ink: '#E8A067', s: ['#3B1F0E','#6A2E14','#A14E22','#D2693C','#E8A067','#FCE9D8'] },
  coral:  { n: 'Sunset Coral', sub: 'Warm coral on a deep maroon-black', bg: '#140708', ink: '#FFB29D', s: ['#351016','#A52E36','#E25454','#FF806A','#FFB29D','#FFE5DE'] },
};
const ROLES = ['Button text','Shade','Deep accent','Main accent: buttons, rings, charts','Highlights and links','Light'];
(async () => {
  const br = await chromium.launch(); const p = await br.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1 });
  for (const [k, P] of Object.entries(B)) {
    const d = path.join(OUT, k), roles = P.roles || ROLES;
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:PJS;font-weight:300;src:url(${b64('plus-jakarta-sans/PlusJakartaSans-Light.ttf')})}
@font-face{font-family:PJS;font-weight:600;src:url(${b64('plus-jakarta-sans/PlusJakartaSans-SemiBold.ttf')})}
@font-face{font-family:PJS;font-weight:800;src:url(${b64('plus-jakarta-sans/PlusJakartaSans-ExtraBold.ttf')})}
@font-face{font-family:JBM;src:url(${b64('jetbrains-mono/JetBrainsMono-Regular.ttf')})}
*{margin:0;box-sizing:border-box}body{width:1600px;background:${P.bg};color:#fff;font-family:PJS;padding:56px 64px}
.lab{font-size:13px;font-weight:600;letter-spacing:.3em;text-transform:uppercase;color:${P.ink}}
h1{font-size:56px;font-weight:800;letter-spacing:-.03em;margin-top:8px}.sub{font-size:20px;font-weight:300;color:rgba(255,255,255,.7);margin-top:6px}
.sw{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin:32px 0 36px}
.sw div{border-radius:8px;height:96px;padding:12px 14px;display:flex;flex-direction:column;justify-content:flex-end;border:1px solid rgba(255,255,255,.08)}
.sw b{font:13px JBM}.sw span{font-size:12px;opacity:.85;margin-top:2px}
.row{display:flex;gap:28px;align-items:flex-start}
.web{flex:0 0 auto;width:960px;border-radius:10px;overflow:hidden;border:1px solid rgba(255,255,255,.1)}.web img{width:100%;display:block}
.ph{width:160px;border-radius:22px;overflow:hidden;border:6px solid #000;outline:1px solid rgba(255,255,255,.12)}.ph img{width:100%;display:block}
.cap{font-size:12px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:rgba(255,255,255,.5);margin:0 0 10px}
</style></head><body><p class="lab">MotorPal colour study${k === 'green' ? '' : ' · mock-up only'}</p><h1>${P.n}</h1><p class="sub">${P.sub}</p>
<div class="sw">${P.s.map((c,i)=>{const light=i>=4;return `<div style="background:${c};color:${light?'#1a1a1a':'#fff'}"><b>${c}</b><span>${roles[i]}</span></div>`}).join('')}</div>
<div class="row"><div><p class="cap">Website</p><div class="web"><img src="${img(d+'/website.jpg')}"></div></div>
<div><p class="cap">App</p><div style="display:flex;gap:14px">${['home','money','lights'].map(s=>`<div class="ph"><img src="${img(d+'/app-'+s+'.jpg')}"></div>`).join('')}</div>
<div style="display:flex;gap:14px;margin-top:14px">${['oil','ask','light-detail'].map(s=>`<div class="ph"><img src="${img(d+'/app-'+s+'.jpg')}"></div>`).join('')}</div></div></div>
</body></html>`;
    await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(OUT, `motorpal-colour-study-${k}.png`), fullPage: true });
  }
  await br.close();
})();
