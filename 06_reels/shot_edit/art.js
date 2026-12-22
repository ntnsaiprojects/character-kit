// Drawing helpers, and the photo clips: framing, camera moves and the outlines traced on them.
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const eo = x => 1 - Math.pow(1 - cl(x), 3);
const eio = x => { x = cl(x); return x * x * (3 - 2 * x); };
const eback = (x, s = 1.7) => { x = cl(x) - 1; return 1 + x * x * ((s + 1) * x + s); };
const sin = Math.sin, cos = Math.cos, PI = Math.PI, n1 = x => x.toFixed(1);
const grad = (id, stops, v = 1) => `<linearGradient id="${id}" x1="0" y1="0" x2="${v ? 0 : 1}" y2="${v ? 1 : 0}">${stops.map(([o, c, a = 1]) => `<stop offset="${o}" stop-color="${c}" stop-opacity="${a}"/>`).join('')}</linearGradient>`;
const rect = (x, y, w, h, f, r = 0, x2 = '') => `<rect x="${n1(x)}" y="${n1(y)}" width="${n1(w)}" height="${n1(h)}" rx="${r}" fill="${f}" ${x2}/>`;
const circ = (x, y, r, f, x2 = '') => `<circle cx="${n1(x)}" cy="${n1(y)}" r="${n1(r)}" fill="${f}" ${x2}/>`;
const ell = (x, y, a, b, f, x2 = '') => `<ellipse cx="${n1(x)}" cy="${n1(y)}" rx="${n1(a)}" ry="${n1(b)}" fill="${f}" ${x2}/>`;
const path = (d, f, x2 = '') => `<path d="${d}" fill="${f}" ${x2}/>`;
const line = (d, c, w, x2 = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x2}/>`;
const G = (tr, s, x2 = '') => `<g transform="${tr}" ${x2}>${s}</g>`;
const vig = (w, h, a = .35) => `<radialGradient id="vg${a * 100}" r=".75"><stop offset=".55" stop-opacity="0"/><stop offset="1" stop-opacity="${a}"/></radialGradient>` + rect(0, 0, w, h, `url(#vg${a * 100})`);

// Realistic clips. PHOTOS (photos/index.js) lists the pictures; ph() draws one with a camera position and zoom.
const PH = window.PHOTOS || {};
const ph = (k, w, h, { z = 1, cx = .5, cy = .5 } = {}) => {        // cx, cy = the point of the picture to centre, 0..1
  const p = PH[k], s = Math.max(w / p.w, h / p.h) * z, x = cl(w / 2 - cx * p.w * s, w - p.w * s, 0), y = cl(h / 2 - cy * p.h * s, h - p.h * s, 0);
  return `<g transform="translate(${x.toFixed(2)},${y.toFixed(2)}) scale(${s.toFixed(5)})"><use href="#ph_${k}"/></g>`;
};
// the same camera, as a transform for shapes traced in picture pixels
const phT = (k, w, h, { z = 1, cx = .5, cy = .5 } = {}) => { const p = PH[k], s = Math.max(w / p.w, h / p.h) * z; return [cl(w / 2 - cx * p.w * s, w - p.w * s, 0), cl(h / 2 - cy * p.h * s, h - p.h * s, 0), s]; };
const phDefs = Object.entries(PH).map(([k, p]) => `<image id="ph_${k}" decoding="sync" href="photos/${p.f}" width="${p.w}" height="${p.h}"/>`).join('');
// slight handheld drift, so stills feel filmed
const cam = (t, z0, z1, d, o = {}) => ({ z: lerp(z0, z1, eio(t / d)), cx: (o.cx ?? .5) + (o.dx || 0) * eio(t / d) + .004 * sin(t * 1.9), cy: (o.cy ?? .5) + (o.dy || 0) * eio(t / d) + .005 * sin(t * 1.4 + 1) });
// where the subject sits in each picture (0..1), so crops keep it in view
const AT = { beard: {}, clean: {}, wow: {}, laugh: {}, jacket: { cx: .51, cy: .56 }, navy: { cy: .38 }, bike: {}, city: {}, house: {}, car: {}, cat: {}, pier: { cy: .52 }, polaroid: { cx: .56 }, stage: {}, lake: {}, sofa: {} };
const LOGO = [785, 525, 395, 245];                                   // the bad logo on the jacket: x, y, width, height in picture pixels
const TR = window.TRACES || {};
const mid = pts => { const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]); return [(Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...ys) + Math.max(...ys)) / 2]; };
// an outline that draws itself round a shape traced from picture k, following the picture's camera
function pen(k, pts, w, h, c, p, col, node = col, fill = 1, fcol = col) {
  if (!pts || p <= 0) return '';
  const [ox, oy, s] = phT(k, w, h, c), q = pts.map(([x, y]) => [ox + x * s, oy + y * s]), n = q.length;
  const m = i => { const a = q[i % n], b = q[(i + 1) % n]; return `${n1((a[0] + b[0]) / 2)},${n1((a[1] + b[1]) / 2)}`; };          // smooth: curve through the midpoints
  const d = `M${m(n - 1)}` + q.map((a, i) => ` Q${n1(a[0])},${n1(a[1])} ${m(i)}`).join('') + 'Z', step = Math.max(1, Math.ceil(n / 12));
  return (fill && p > .85 ? path(d, fcol, `opacity="${(.32 * cl((p - .85) * 6)).toFixed(2)}"`) : '') + draw(d, p, col, 6) + nodes(q.map((_, i) => m(i).split(',').map(Number)).filter((_, i) => i % step === 0), p, node, '#fff', 8);
}
const strip = (w, vh, h, fh, pick) => rect(0, vh, w, h - vh, '#181b24') + [0, 1, 2, 3, 4, 5].map(i => `<svg x="${14 + i * 157}" y="${vh + 14}" width="150" height="${fh}">${ph(pick(i), 150, fh, { cx: .55 + i * .01 })}</svg>`).join('');
const walk = (t, d) => ({ z: 1.12, cx: lerp(.44, .56, cl(t / d)), cy: .5 + .012 * Math.abs(sin(t * 4.6)) });                        // step-like bob, both worlds in sync
const rain = (w, h, t) => { let s = ''; for (let i = 0; i < 70; i++) { const y = ((i * 173 + t * 1900) % (h + 200)) - 100, x = (i * 271) % (w + 200) - y * .12; s += `M${n1(x)},${n1(y)}l-7,58`; } const f = cl(1 - Math.abs((t % 1.7) - 1.1) * 9); return `<path d="${s}" stroke="#dbe8f5" stroke-width="2" opacity=".35" fill="none"/>` + (f ? rect(0, 0, w, h, '#dfe9ff', 0, `opacity="${(f * .3).toFixed(2)}"`) : ''); };
