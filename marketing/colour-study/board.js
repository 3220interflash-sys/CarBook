// One comparison board per palette: swatches, the website, and three app screens.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const OUT = process.argv[2], BK = require('path').join(__dirname, '..', 'brand-kit', 'fonts') + '/';
const b64 = f => 'data:font/ttf;base64,' + fs.readFileSync(BK + f).toString('base64');
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const B = {
  green:  { n: 'Current green', sub: 'What MotorPal uses today, for comparison', bg: '#0A0A0A', ink: '#00C47F', s: ['#051B10','#006E47','#007A51','#00A86B','#00C47F','#E6FFF4'], roles: ['Button text','Logo "Pal" on white','Deep mint','Brand mint','Bright mint','Light'] },
  rose:   { n: 'Dusty Rose, vibrant', sub: 'Bright rose pink on a deep plum-black', bg: '#170710', ink: '#FFA3C2', s: ['#3D0F24','#7A1A43','#C2366D','#EC6A97','#FFA3C2','#FFE6EF'] },
  copper: { n: 'Burnt Copper, vibrant', sub: 'Glowing copper on a warm brown-black', bg: '#160A03', ink: '#FFAE66', s: ['#3F1A05','#7D300B','#C8501A','#F57A35','#FFAE66','#FFEBD8'] },
  forest:   { n: 'Forest Olive, vibrant', sub: 'Bright moss green with a lime glow on a deep forest-black', bg: '#08140D', ink: '#C2E07A', s: ['#0F2418','#1E4A33','#3F7A3F','#7DBA5A','#C2E07A','#EEF2DC'] },
  sagegold: { n: 'Sage and Gold, vibrant', sub: 'Gold for actions and the logo, sage green alongside, on a green-black', bg: '#08110B', ink: '#E9B04E', neon: '#E9B04E', s: ['#0B1A10','#2C5A35','#4F8A55','#E9B04E','#A6D6A6','#F5E9CF'], roles: ['Button text','Shade','Sage: deep accent','Gold: buttons, rings, logo','Light sage: highlights','Light'] },
  mocha:    { n: 'Mocha, vibrant', sub: 'Warm caramel on a deep coffee-black', bg: '#140B06', ink: '#F0C08A', s: ['#1E110A','#4A2814','#9A5A2A','#D99A5E','#F0C08A','#F7EADB'] },
  coral:  { n: 'Sunset Coral, vibrant', sub: 'Bright coral on a deep maroon-black', bg: '#170507', ink: '#FFA48C', s: ['#3A0A12','#B51D33','#F2414F','#FF6E57','#FFA48C','#FFE5DD'] },
};
const SEG = ['M134.38 403.62 A172.0 172.0 0 0 1 90.76 234.26 L133.03 246.47 A128.0 128.0 0 0 0 165.49 372.51 Z','M99.51 210.62 A172.0 172.0 0 0 1 242.91 110.50 L246.26 154.37 A128.0 128.0 0 0 0 139.54 228.88 Z','M268.11 110.43 A172.0 172.0 0 0 1 412.08 209.73 L372.15 228.22 A128.0 128.0 0 0 0 265.01 154.32 Z','M420.97 233.31 A172.0 172.0 0 0 1 378.32 402.92 L347.03 371.99 A128.0 128.0 0 0 0 378.76 245.77 Z'];
// the logo dial in a palette: segments in the main accent, white needle (dark needle on light backgrounds)
const dial = (c, needle, size, neon) => `<svg width="${size}" height="${size}" viewBox="60 80 392 360">${neon ? `<defs><filter id="g${size}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>` : ''}<g ${neon ? `filter="url(#g${size})"` : ''}>${SEG.map(d => neon ? `<path d="${d}" fill="${c}" fill-opacity=".22" stroke="${c}" stroke-width="6" stroke-linejoin="round"/>` : `<path d="${d}" fill="${c}"/>`).join('')}<path d="M256 282 L352 232" stroke="${needle}" stroke-width="28" stroke-linecap="round"/><circle cx="256" cy="282" r="30" fill="${needle}"/></g></svg>`;
const LIGHT = process.argv[3] === 'light';   // boards for the light versions (page in the palette's lightest shade)
const LACC = { sagegold: '#B8801C' };
const logos = P => {
  if (LIGHT) {   // light boards: the logo on the light page, on white, and the app icon
    const acc = LACC[P.key] || P.s[2], main = P.s[3];
    const nm = fs2 => `<span style="font-weight:700;font-size:${fs2}px;letter-spacing:-.04em;color:#1A1416">Motor<span style="color:${acc}">Pal</span></span>`;
    return `<div class="logos">
  <div class="lg" style="background:${P.s[5]}"><div style="width:150px;height:150px;border-radius:35px;background:#050505;display:flex;align-items:center;justify-content:center">${dial(main,'#fff',118)}</div><p>App icon</p></div>
  <div class="lg" style="background:${P.s[5]}"><div style="display:flex;align-items:center;gap:14px">${dial(acc,'#1A1416',96)}${nm(64)}</div><p>Logo on the page colour</p></div>
  <div class="lg" style="background:#fff"><div style="display:flex;align-items:center;gap:14px"><div style="width:96px;height:96px;border-radius:22px;background:#050505;display:flex;align-items:center;justify-content:center">${dial(main,'#fff',76)}</div>${nm(64)}</div><p>Logo on white</p></div>
  <div class="lg" style="background:${P.s[5]}"><div style="width:170px;height:170px;border-radius:50%;background:#fff;border:1px solid rgba(0,0,0,.08);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">${dial(acc,'#1A1416',84)}${nm(24)}</div><p>Profile picture</p></div>
  </div>`;
  }
  const [d0, d1, d2, main, hi, light] = P.s;
  const name = (pal, motor, fs) => `<span style="font-weight:700;font-size:${fs}px;letter-spacing:-.04em;color:${motor}">Motor<span style="color:${pal}">Pal</span></span>`;
  return `<div class="logos">
  <div class="lg" style="background:#050505"><div style="width:150px;height:150px;border-radius:35px;background:#050505;border:1px solid rgba(255,255,255,.12);display:flex;align-items:center;justify-content:center">${dial(main,'#fff',118)}</div><p>App icon</p></div>
  <div class="lg" style="background:#050505"><div style="display:flex;align-items:center;gap:14px">${dial(main,'#fff',96)}${name(main,'#fff',64)}</div><p>Logo on dark</p></div>
  <div class="lg" style="background:#fff;color:#222"><div style="display:flex;align-items:center;gap:14px"><div style="width:96px;height:96px;border-radius:22px;background:#050505;display:flex;align-items:center;justify-content:center">${dial(main,'#fff',76)}</div>${name(d2,'#0A0A0A',64)}</div><p>Logo on white</p></div>
  <div class="lg" style="background:radial-gradient(circle,${main}33,transparent 60%),${P.bg}"><div style="width:170px;height:170px;border-radius:50%;background:radial-gradient(circle,${main}2A,transparent 65%),${P.bg};border:1px solid rgba(255,255,255,.12);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px">${dial(P.neon || hi,'#fff',84,true)}${name(P.neon || hi,'#fff',24)}</div><p>Neon profile picture</p></div>
  </div>`;
};
const ROLES = ['Button text','Shade','Deep accent','Main accent: buttons, rings, charts','Highlights and links','Light'];
(async () => {
  const br = await chromium.launch(); const p = await br.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1 });
  for (const [k, P] of Object.entries(B)) {
    const d = path.join(OUT, k + (LIGHT ? '-light' : '')), roles = P.roles || ROLES; P.key = k;
    if (!fs.existsSync(path.join(d, 'website.jpg'))) continue;   // only palettes that have screens in this folder
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:PJS;font-weight:300;src:url(${b64('plus-jakarta-sans/PlusJakartaSans-Light.ttf')})}
@font-face{font-family:PJS;font-weight:700;src:url(${b64('plus-jakarta-sans/PlusJakartaSans-Bold.ttf')})}
@font-face{font-family:PJS;font-weight:600;src:url(${b64('plus-jakarta-sans/PlusJakartaSans-SemiBold.ttf')})}
@font-face{font-family:PJS;font-weight:800;src:url(${b64('plus-jakarta-sans/PlusJakartaSans-ExtraBold.ttf')})}
@font-face{font-family:JBM;src:url(${b64('jetbrains-mono/JetBrainsMono-Regular.ttf')})}
*{margin:0;box-sizing:border-box}body{width:1600px;background:${LIGHT ? P.s[5] : P.bg};color:${LIGHT ? '#1A1416' : '#fff'};font-family:PJS;padding:56px 64px}
.lab{font-size:13px;font-weight:600;letter-spacing:.3em;text-transform:uppercase;color:${P.ink}}
h1{font-size:56px;font-weight:800;letter-spacing:-.03em;margin-top:8px}.sub{font-size:20px;font-weight:300;color:${LIGHT ? 'rgba(0,0,0,.6)' : 'rgba(255,255,255,.7)'};margin-top:6px}
.sw{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin:32px 0 36px}
.sw div{border-radius:8px;height:96px;padding:12px 14px;display:flex;flex-direction:column;justify-content:flex-end;border:1px solid ${LIGHT ? 'rgba(0,0,0,.14)' : 'rgba(255,255,255,.08)'}}
.sw b{font:13px JBM}.sw span{font-size:12px;opacity:.85;margin-top:2px}
.row{display:flex;gap:28px;align-items:flex-start}
.web{flex:0 0 auto;width:960px;border-radius:10px;overflow:hidden;border:1px solid ${LIGHT ? 'rgba(0,0,0,.14)' : 'rgba(255,255,255,.1)'}}.web img{width:100%;display:block}
.ph{width:160px;border-radius:22px;overflow:hidden;border:6px solid #000;outline:1px solid rgba(255,255,255,.12)}.ph img{width:100%;display:block}
.logos{display:grid;grid-template-columns:1fr 1.5fr 1.5fr 1fr;gap:12px;margin:0 0 36px}.lg{border-radius:8px;height:230px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;border:1px solid ${LIGHT ? 'rgba(0,0,0,.08)' : 'rgba(255,255,255,.08)'};color:${LIGHT ? '#1A1416' : '#fff'}}.lg p{font-size:12px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;opacity:.55}
.cap{font-size:12px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:${LIGHT ? 'rgba(0,0,0,.5)' : 'rgba(255,255,255,.5)'};margin:0 0 10px}
</style></head><body><p class="lab" style="${LIGHT ? 'color:' + (LACC[k] || P.s[2]) : ''}">MotorPal colour study${k === 'green' ? '' : ' · mock-up only'}</p><h1>${LIGHT ? P.n.replace('vibrant', 'light') : P.n}</h1><p class="sub">${LIGHT ? 'The lightest shade as the page, white cards, dark text and a deeper accent' : P.sub}</p>
<div class="sw">${P.s.map((c,i)=>{const light=i>=4;return `<div style="background:${c};color:${light?'#1a1a1a':'#fff'}"><b>${c}</b><span>${roles[i]}</span></div>`}).join('')}</div>
<p class="cap">Logo</p>${logos(P)}<div class="row"><div><p class="cap">Website</p><div class="web"><img src="${img(d+'/website.jpg')}"></div></div>
<div><p class="cap">App</p><div style="display:flex;gap:14px">${['home','money','lights'].map(s=>`<div class="ph"><img src="${img(d+'/app-'+s+'.jpg')}"></div>`).join('')}</div>
<div style="display:flex;gap:14px;margin-top:14px">${['oil','ask','light-detail'].map(s=>`<div class="ph"><img src="${img(d+'/app-'+s+'.jpg')}"></div>`).join('')}</div></div></div>
</body></html>`;
    await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(OUT, `motorpal-colour-study-${k}${LIGHT ? '-light' : ''}.png`), fullPage: true });
  }
  await br.close();
})();
