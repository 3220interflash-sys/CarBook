// Profile pictures and cover images for Instagram, Facebook and LinkedIn, in the MotorPal neon pulse look.
// Run from the project folder: node marketing/social-profiles/make.js   (needs Playwright; fonts come from marketing/brand-kit)
// Every image is saved at twice (covers) or more the platform's size, so it stays sharp on high-resolution screens.
const { chromium } = require('playwright');
const path = require('path');
const OUT = __dirname;
const fs = require('fs');
const FONTS = path.join(__dirname, '..', 'brand-kit', 'fonts');
// fonts go into the page itself, so they always load
const font = f => 'data:font/ttf;base64,' + fs.readFileSync(path.join(FONTS, f)).toString('base64');
const TAG = 'Know your vehicle better.';

const SEG = [
  'M134.38 403.62 A172.0 172.0 0 0 1 90.76 234.26 L133.03 246.47 A128.0 128.0 0 0 0 165.49 372.51 Z',
  'M99.51 210.62 A172.0 172.0 0 0 1 242.91 110.50 L246.26 154.37 A128.0 128.0 0 0 0 139.54 228.88 Z',
  'M268.11 110.43 A172.0 172.0 0 0 1 412.08 209.73 L372.15 228.22 A128.0 128.0 0 0 0 265.01 154.32 Z',
  'M420.97 233.31 A172.0 172.0 0 0 1 378.32 402.92 L347.03 371.99 A128.0 128.0 0 0 0 378.76 245.77 Z'];

const head = (W, H, bg) => `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:PJS;src:url(${font('plus-jakarta-sans/PlusJakartaSans-Light.ttf')});font-weight:300}
@font-face{font-family:PJS;src:url(${font('plus-jakarta-sans/PlusJakartaSans-Regular.ttf')});font-weight:400}
@font-face{font-family:PJS;src:url(${font('plus-jakarta-sans/PlusJakartaSans-Bold.ttf')});font-weight:700}
@font-face{font-family:PJS;src:url(${font('plus-jakarta-sans/PlusJakartaSans-ExtraBold.ttf')});font-weight:800}
*{margin:0;padding:0;box-sizing:border-box}
body{width:${W}px;height:${H}px;overflow:hidden;position:relative;font-family:PJS,sans-serif;color:#EAF2EE;background:${bg}}
svg{position:absolute;inset:0}
</style></head><body>`;

// ---------- profile pictures ----------
// The dial with "MotorPal" below it, sized to sit well inside the circle that Instagram, Facebook and LinkedIn cut the picture to.
function profile(W, variant) {
  const s = W * 0.00118, fs = W * 0.118, gap = W * 0.04;
  const groupH = 293.6 * s + gap + fs * 0.95, top = (W - groupH) / 2;
  const cy = top + (282 - 110) * s, textTop = cy + (403.6 - 282) * s + gap;
  const g = `transform="translate(${W / 2 - 256 * s} ${cy - 282 * s}) scale(${s})"`;
  const neon = variant === 'neon';
  const dial = neon
    ? `<g ${g} filter="url(#glow)">${SEG.map(d => `<path d="${d}" fill="rgba(0,196,127,.22)" stroke="#00C47F" stroke-width="6" stroke-linejoin="round"/>`).join('')}
       <path d="M256 282 L352 232" stroke="#fff" stroke-width="26" stroke-linecap="round"/><circle cx="256" cy="282" r="28" fill="#fff"/></g>`
    : `<g ${g}>${SEG.map(d => `<path d="${d}" fill="#00A86B"/>`).join('')}
       <path d="M256 282 L352 232" stroke="#fff" stroke-width="28" stroke-linecap="round"/><circle cx="256" cy="282" r="30" fill="#fff"/></g>`;
  const bg = neon ? `radial-gradient(circle at 50% ${W / 2}px,rgba(0,196,127,.16),transparent 55%),#030B08` : '#050505';
  return head(W, W, bg) + `<svg width="${W}" height="${W}"><defs>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="${3 / s * W / 1000}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>${dial}</svg>
  <p style="position:absolute;left:0;right:0;top:${textTop}px;text-align:center;line-height:1;font-size:${fs}px;font-weight:700;letter-spacing:-.04em;color:#fff${neon ? `;text-shadow:0 0 ${W * .03}px rgba(0,196,127,.35)` : ''}">Motor<span style="color:${neon ? '#00C47F' : '#00A86B'}">Pal</span></p></body></html>`;
}

// ---------- covers ----------
// A neon pulse runs in from the left, traces the gauge, and carries on under the name and tagline.
// cx, cy: centre of the dial; s: dial scale; k: line scale; beats: x positions of heartbeats.
function cover(W, H, o) {
  const { cx, cy, s, k, beats } = o;
  const X = x => cx + (x - 256) * s, Y = y => cy + (y - 282) * s;
  const base = Y(403.3), R = 172 * s;
  const ecg = x => `L${x} ${base} q${8 * k} ${-9 * k} ${16 * k} 0 L${x + 30 * k} ${base} l${6 * k} ${9 * k} l${9 * k} ${-60 * k} l${9 * k} ${74 * k} l${8 * k} ${-23 * k} L${x + 76 * k} ${base} q${14 * k} ${-16 * k} ${28 * k} 0`;
  const before = beats.filter(b => b < cx).map(ecg).join(' '), after = beats.filter(b => b > cx).map(ecg).join(' ');
  const pulse = `M-40 ${base} ${before} L${X(134.38)} ${base} L${X(134.38)} ${Y(403.62)} A${R} ${R} 0 1 1 ${X(378.32)} ${Y(402.92)} L${X(378.32)} ${base} ${after} L${W + 40} ${base}`;
  const g = `transform="translate(${cx - 256 * s} ${cy - 282 * s}) scale(${s})"`;
  const dotX = o.dot ?? W - 40 * k;
  const nameSize = 260 * s, tx = X(440), ty = Y(110);
  const grid = H / 9;
  return head(W, H, `radial-gradient(${R * 3.2}px ${R * 2.2}px at ${cx}px ${cy}px,rgba(0,196,127,.11),transparent 70%),
    linear-gradient(rgba(0,196,127,.04) 1px,transparent 1px) 0 0/${grid}px ${grid}px,
    linear-gradient(90deg,rgba(0,196,127,.04) 1px,transparent 1px) 0 0/${grid}px ${grid}px,#030B08`) + `
  <svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>
    <filter id="glow" filterUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}"><feGaussianBlur stdDeviation="${5 * k}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="soft" filterUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}"><feGaussianBlur stdDeviation="${20 * k}"/></filter>
    <linearGradient id="fade" x1="0" x2="${W}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#00C47F" stop-opacity="0"/><stop offset=".15" stop-color="#00C47F" stop-opacity=".55"/><stop offset="${cx / W}" stop-color="#3EE0A4"/><stop offset=".88" stop-color="#00C47F" stop-opacity=".55"/><stop offset="1" stop-color="#00C47F" stop-opacity="0"/></linearGradient>
    <radialGradient id="dot"><stop offset="0" stop-color="#3EE0A4" stop-opacity=".8"/><stop offset="1" stop-color="#00C47F" stop-opacity="0"/></radialGradient>
    <filter id="dglow" x="-25%" y="-25%" width="150%" height="150%"><feGaussianBlur stdDeviation="${5 * k / s}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
  <g ${g} filter="url(#dglow)">${SEG.map(d => `<path d="${d}" fill="rgba(0,196,127,.16)" stroke="#00C47F" stroke-width="${3 * k / s}" stroke-linejoin="round"/>`).join('')}
    <path d="M256 282 L352 232" stroke="#fff" stroke-width="22" stroke-linecap="round"/><circle cx="256" cy="282" r="26" fill="#fff"/></g>
  <path d="${pulse}" fill="none" stroke="#00C47F" stroke-width="${9 * k}" stroke-linejoin="round" opacity=".35" filter="url(#soft)"/>
  <path d="${pulse}" fill="none" stroke="url(#fade)" stroke-width="${3.2 * k}" stroke-linejoin="round" stroke-linecap="round" filter="url(#glow)"/>
  <circle cx="${dotX}" cy="${base}" r="${26 * k}" fill="url(#dot)"/><circle cx="${dotX}" cy="${base}" r="${5 * k}" fill="#E6FFF4"/>
  </svg>
  <div style="position:absolute;left:${tx}px;top:${ty}px;line-height:1">
    <p style="font-size:${nameSize}px;font-weight:800;letter-spacing:-.035em;text-shadow:0 0 ${30 * k}px rgba(0,196,127,.35)">Motor<span style="color:#00C47F">Pal</span></p>
    <p style="margin-top:${nameSize * .2}px;font-size:${nameSize * .3}px;font-weight:300;letter-spacing:.01em;color:#C4DDD2">${TAG}</p>
  </div></body></html>`;
}

const JOBS = [
  // name, width, height, scale, html
  ['profile-picture-neon', 1080, 1080, 2, () => profile(1080, 'neon')],
  ['profile-picture-solid', 1080, 1080, 2, () => profile(1080, 'solid')],
  // Facebook: 1640 x 624. Phones show only the middle part, and the profile picture covers the bottom left on computers.
  ['facebook-cover', 1640, 624, 2, () => cover(1640, 624, { cx: 520, cy: 300, s: .62, k: 1.3, beats: [60, 230], dot: 1580 })],
  // LinkedIn company page: 1128 x 191, a thin strip.
  ['linkedin-company-cover', 1128, 191, 3, () => cover(1128, 191, { cx: 420, cy: 96, s: .27, k: .6, beats: [60, 190], dot: 1095 })],
  // LinkedIn personal profile: 1584 x 396. The profile photo covers the bottom left, so the logo sits right of centre.
  ['linkedin-personal-cover', 1584, 396, 2, () => cover(1584, 396, { cx: 820, cy: 190, s: .44, k: .9, beats: [330, 530], dot: 1540 })],
];

(async () => {
  const b = await chromium.launch();
  for (const [name, W, H, scale, html] of JOBS) {
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: scale });
    await p.setContent(html(), { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(OUT, `motorpal-${name}.png`) });
    await p.close();
  }
  await b.close();
  console.log('Saved', JOBS.length, 'images to', OUT);
})();
