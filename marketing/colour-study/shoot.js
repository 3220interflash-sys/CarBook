// Mock-ups only: loads the real app and website with every colour swapped for a palette, and screenshots them.
// Nothing in the project is changed. Usage: node shoot.js <outdir>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = require('path').join(__dirname, '..', '..'), OUT = process.argv[2];
const BK = ROOT + '/marketing/brand-kit/fonts/';
const b64 = f => 'data:font/ttf;base64,' + fs.readFileSync(BK + f).toString('base64');
const FONTCSS = [[400,'Regular'],[500,'Medium'],[600,'SemiBold'],[700,'Bold'],[800,'ExtraBold']].map(([w,n]) => `@font-face{font-family:'Plus Jakarta Sans';font-weight:${w};src:url(${b64('plus-jakarta-sans/PlusJakartaSans-'+n+'.ttf')})}`).join('\n')
  + [[400,'Regular'],[500,'Medium'],[700,'Bold']].map(([w,n]) => `@font-face{font-family:'JetBrains Mono';font-weight:${w};src:url(${b64('jetbrains-mono/JetBrainsMono-'+n+'.ttf')})}`).join('\n');

const PAL = {
  green:  { name: 'Current green', keep: true, s: ['#051B10','#006E47','#007A51','#00A86B','#00C47F','#E6FFF4'] },
  // more vibrant versions of the owner's three palettes (same hues, richer and brighter)
  rose:   { name: 'Dusty Rose',   s: ['#3D0F24','#7A1A43','#C2366D','#EC6A97','#FFA3C2','#FFE6EF'] },
  copper: { name: 'Burnt Copper', s: ['#3F1A05','#7D300B','#C8501A','#F57A35','#FFAE66','#FFEBD8'] },
  // second round: vibrant versions of the owner's forest olive, sage and gold, and mocha palettes
  forest:   { name: 'Forest Olive', s: ['#0F2418','#1E4A33','#3F7A3F','#7DBA5A','#C2E07A','#EEF2DC'] },
  sagegold: { name: 'Sage and Gold', tint: '#2E5A3A', bright: 3, s: ['#0B1A10','#2C5A35','#4F8A55','#E9B04E','#A6D6A6','#F5E9CF'] },
  mocha:    { name: 'Mocha', s: ['#1E110A','#4A2814','#9A5A2A','#D99A5E','#F0C08A','#F7EADB'] },
  coral:  { name: 'Sunset Coral', s: ['#3A0A12','#B51D33','#F2414F','#FF6E57','#FFA48C','#FFE5DD'] },
};
const hex2rgb = h => [1,3,5].map(i => parseInt(h.substr(i,2),16));
function rgb2hsl([r,g,b]) { r/=255; g/=255; b/=255; const mx=Math.max(r,g,b), mn=Math.min(r,g,b), l=(mx+mn)/2; let h=0, s=0;
  if (mx!==mn) { const d=mx-mn; s = l>.5 ? d/(2-mx-mn) : d/(mx+mn); h = mx===r ? (g-b)/d+(g<b?6:0) : mx===g ? (b-r)/d+2 : (r-g)/d+4; h*=60; } return [h,s,l]; }
function hsl2rgb([h,s,l]) { const k=n=>(n+h/30)%12, a=s*Math.min(l,1-l), f=n=>l-a*Math.max(-1,Math.min(k(n)-3,Math.min(9-k(n),1))); return [f(0),f(8),f(4)].map(v=>Math.round(v*255)); }
const toHex = c => '#' + c.map(v => v.toString(16).padStart(2,'0')).join('').toUpperCase();

// Light version: the palette's lightest shade as the page, white cards, dark text, and darker accents so they stay readable.
const LIGHT = process.argv[4] === 'light';
const LACC = { sagegold: ['#B8801C', '#3F7A45'] };   // [buttons and brand, text highlights]; default is the palette's deep accent for both
function mapLight(rgb, P) {
  const [h,s,l] = rgb2hsl(rgb), ph = rgb2hsl(hex2rgb(P.tint || P.s[3]))[0];
  const [acc, ink] = LACC[P.key] || [P.s[2], P.s[2]];
  const green = h >= 85 && h <= 185;
  if (green && s >= .35 && l >= .12) return hex2rgb(l < .45 ? acc : ink);
  if (green && s >= .35) return [255, 255, 255];                        // dark text on mint buttons -> white text on the accent
  const hx = toHex(rgb);
  const STATUS = { '#FACC15': '#A16207', '#F87171': '#C81E1E', '#34D38B': ink };
  if (STATUS[hx]) return hex2rgb(STATUS[hx]);
  if (green || s < .08) {
    if (l < .06) return hex2rgb(P.s[5]);                                 // page
    if (l < .09) return [255, 255, 255];                                 // cards
    if (l < .115) return hsl2rgb([ph, .35, .95]);                        // hover
    if (l < .3) return hsl2rgb([ph, .25, .86]);                          // hairlines
    if (l < .85) return hsl2rgb([ph, .1, Math.max(.3, 1 - l - .05)]);    // secondary text
    return hsl2rgb([ph, .35, .11]);                                      // white text -> near-black
  }
  return rgb;
}
function mapColour(rgb, P) {
  if (P.keep && !LIGHT) return rgb;
  if (LIGHT) return mapLight(rgb, P);
  const [h,s,l] = rgb2hsl(rgb);
  const ph = rgb2hsl(hex2rgb(P.tint || P.s[3]))[0];
  const green = h >= 85 && h <= 185;
  if (green && s >= .35 && l >= .12) {            // brand greens -> palette shades
    const i = l < .27 ? 2 : l < .36 ? 3 : l < .45 ? (P.bright ?? 4) : 4;   // P.bright: which shade the bright mint becomes
    return hex2rgb(P.s[i]);
  }
  if (green && s >= .35) return hsl2rgb([ph, .45, l]);                  // very dark green (button text) -> very dark palette tone
  if (green || s < .08) {                          // green-black panels, greenish greys, neutral darks -> palette-tinted
    if (l < .3) return hsl2rgb([ph, Math.max(s, .5), l * 1.2]);
    if (l < .85) return hsl2rgb([ph, Math.min(Math.max(s, .1), .25), l]);
    return rgb;                                    // whites stay white
  }
  return rgb;                                      // red, amber, blue status colours stay as they are
}
function remap(text, P) {
  if (LIGHT) text = text.replace(/#fff\b/gi, '#FFFFFF');   // the short code for white text (other short codes are left alone: #fab is the + button's id)
  return text
    .replace(/#([0-9a-fA-F]{6})\b/g, m => toHex(mapColour(hex2rgb(m), P)))
    .replace(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(,\s*[\d.]+\s*)?\)/g, (m, r, g, b, a) => {
      const c = mapColour([+r,+g,+b], P); return a ? `rgba(${c.join(', ')}${a})` : `rgb(${c.join(', ')})`; });
}

async function run(key) {
  const P = { ...PAL[key], key }, dir = path.join(OUT, key + (LIGHT ? '-light' : '')); fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch();
  const route = async ctx => ctx.route('**/*', async r => {
    const u = new URL(r.request().url());
    if (u.hostname.includes('fonts.googleapis')) return r.fulfill({ contentType: 'text/css', body: FONTCSS });
    if (u.hostname !== 'mock.local') return r.abort();
    let f = path.join(ROOT, decodeURIComponent(u.pathname)); if (f.endsWith('/')) f += 'index.html';
    if (u.pathname.startsWith('/website/img/') && f.endsWith('.jpg')) { const shot = path.join(dir, 'app-' + path.basename(f)); if (fs.existsSync(shot)) return r.fulfill({ path: shot }); }
    if (u.pathname === '/sw.js') return r.fulfill({ status: 404, body: '' });
    if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: '' });
    const ext = path.extname(f), types = { '.html':'text/html', '.css':'text/css', '.js':'application/javascript', '.svg':'image/svg+xml', '.webmanifest':'application/json' };
    if (types[ext]) return r.fulfill({ contentType: types[ext], body: remap(fs.readFileSync(f, 'utf8'), P) });
    return r.fulfill({ path: f });
  });
  // app screens, at the size the website's phone frames use
  const ac = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1.5 }); await route(ac);
  const p = await ac.newPage();
  const shot = n => p.screenshot({ path: path.join(dir, 'app-' + n + '.jpg'), type: 'jpeg', quality: 90 });
  await p.goto('http://mock.local/'); await p.waitForTimeout(1200);
  await p.click('[data-act=example]'); await p.waitForTimeout(500); await shot('home');
  await p.click('[data-act=menu]'); await p.click('#menu [data-tab=lights]'); await p.waitForTimeout(300); await shot('lights');
  await p.click('[data-code=engine]'); await p.waitForTimeout(300); await shot('light-detail'); await p.click('[data-close]');
  await p.click('#tabs [data-tab=home]'); await p.click('.health [data-tab=health]'); await p.click('[data-key=oil]'); await p.waitForTimeout(300); await shot('oil'); await p.click('[data-close]');
  await p.click('#tabs [data-tab=money]'); await p.waitForTimeout(600); await shot('money');
  await p.click('[data-tab=ask]'); await p.click('[data-act=suggest]'); await p.waitForTimeout(300); await p.click('[data-act=mechQs]'); await p.waitForTimeout(300);
  await p.evaluate(() => scrollTo(0, 0)); await shot('ask');
  // website, desktop, using the recoloured app screens
  const wc = await b.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }); await route(wc);
  const w = await wc.newPage(); await w.goto('http://mock.local/website/'); await w.waitForTimeout(2600);
  await w.screenshot({ path: path.join(dir, 'website.jpg'), type: 'jpeg', quality: 90 });
  await b.close(); console.log('done', key);
}
(async () => { for (const k of (process.argv[3] || 'rose,copper,coral').split(',')) await run(k); })();
