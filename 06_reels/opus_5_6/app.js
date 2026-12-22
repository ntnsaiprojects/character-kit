// Layout, captions and presenter. window.draw(frame) paints any frame on its own and resolves once its footage is decoded.
const $ = id => document.getElementById(id), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
const eo = x => 1 - Math.pow(1 - cl(x), 3), eio = x => { x = cl(x); return x * x * (3 - 2 * x); }, back = x => { x = cl(x) - 1; return 1 + x * x * (2.6 * x + 1.6); };
// each scene's panel takes its colour from the clip above it: bg, text, highlight box, highlight text
const LOOK = {
  hook: ['#ffb431', '#1a1208', '#1a1208', '#ffc65c'], code: ['#ffb431', '#1a1208', '#1a1208', '#ffc65c'], redwood: ['#12331f', '#f1f5e4', '#c9f25b', '#12331f'],
  slowmo: ['#dd3429', '#ffffff', '#ffffff', '#c22219'], puzzle: ['#1d1c1b', '#ffffff', '#ffd23f', '#1d1c1b'], bridge: ['#1a1f5c', '#ffffff', '#ffe9a8', '#1a1f5c'],
  price: ['#f3ead7', '#1a1208', '#dd3429', '#ffffff'], twist: ['#a9d3d0', '#10201f', '#10201f', '#c8f0ec'], cta: ['#ffb431', '#1a1208', '#1a1208', '#ffc65c'],
};
const words = sc => sc.groups.flat(), at = (sc, w, n = 0) => words(sc).filter(x => x.w.replace(/[^\w.]|\.$/g, '').toLowerCase() === w)[n].s;
const div = (x, y, w, h, st, inner = '') => `<div style="left:${x}px;top:${y}px;${w == null ? '' : `width:${w}px;`}${h == null ? '' : `height:${h}px;`}${st}">${inner}</div>`;
const shot = (slot, f, x, y, w, h, z = 1) => div(x, y, w, h, 'overflow:hidden', `<img src="_f/${slot}/${String(f).padStart(5, '0')}.jpg" style="left:0;top:0;width:${w}px;height:${h}px;transform:scale(${z.toFixed(4)})">`);
const tag = (x, y, txt, bg, c, size = 40, k = 1) => div(x, y, null, size * 1.6, `background:${bg};color:${c};font-size:${size}px;line-height:${size * 1.6}px;transform:scale(${k.toFixed(3)});transform-origin:left center`, txt).replace('<div ', '<div class="pill" ');
const credit = `<div style="left:44px;top:56px;font:500 26px UI;color:#fff;text-shadow:0 1px 8px rgba(0,0,0,.75)">Clip: Anthropic, made by Opus 5.6</div>`;
function caption(sc, y, size = 96) {
  const [, tx, hb, ht] = LOOK[sc.id]; let g = null; for (const q of sc.groups) if (sc.now >= q[0].s - .04) g = q; if (!g) { if (sc.s > 0) return ''; g = sc.groups[0]; }
  const runs = []; g.forEach(w => { const l = runs.at(-1); w.hl && l && l[0].hl ? l.push(w) : runs.push([w]); });
  return `<div class="cap" style="top:${y - size * .7}px;height:${size * 1.4}px;font-size:${size}px;line-height:${size * 1.3}px;color:${tx}">` + runs.map(r => {
    const now = g === sc.groups[0] && sc.s === 0 ? 9 : sc.now, k = cl((now - r[0].s + .04) / .11);   // the first line is readable from the very first frame
    return `<span class="${r[0].hl ? 'hl' : ''}" style="${r[0].hl ? `background:${hb};color:${ht};` : ''}opacity:${k};transform:translateY(${((1 - eo(k)) * 16).toFixed(1)}px) scale(${r[0].hl ? lerp(.86, 1, back(k)).toFixed(3) : 1})">${r.map(w => `<span style="opacity:${cl((now - w.s + .04) / .1)}">${w.w}</span>`).join(' ')}</span>`;
  }).join('') + '</div>';
}
const big = sc => shot(sc.id, sc.f, 0, 0, 1080, 1080, 1 + .06 * (1 - eo(sc.t / .4)) + .015 * sc.t / sc.len);
// scale of the redwood clip at each second of the clip, read off its own scale bar
const SCALE = [[0, '100 meters'], [3, '10 meters'], [12, '1 meter'], [21, '1 centimeter'], [27, '1 millimeter'], [32, '100 micrometers'], [37, '10 micrometers'], [42, '1 micrometer'], [46, '100 nanometers'], [51, '10 nanometers'], [56, '1 nanometer'], [61, '0.1 nanometers']];
const S = {
  hook: sc => big(sc) + credit + caption(sc, 1168),
  code(sc) {
    const k = eo((sc.t - .15) / .35);
    return big(sc) + credit + div(44, 832, 992, 196, `background:#fff;border-radius:24px;padding:26px 36px;color:#1a1208;opacity:${k};transform:translateY(${(1 - k) * 60}px)`, `<div style="position:static;font-size:50px;line-height:64px;letter-spacing:-1px">“It is not an image or video model.”</div><div style="position:static;font:500 30px/60px UI;color:#6b5a3c">Anthropic, on Opus 5.6</div>`) + caption(sc, 1168);
  },
  redwood(sc) {
    const a = at(sc, 'forest') + .3, b = at(sc, 'atoms'), u = sc.now < a ? lerp(1, 16, (sc.now - sc.s) / (a - sc.s)) : sc.now < b ? lerp(16, 62, (sc.now - a) / (b - a)) : 70;
    return shot('redwood', sc.f, 0, 0, 1080, 1350) + credit + caption(sc, 1455) + div(0, 1560, 1080, 90, 'text-align:center;font-size:58px;line-height:90px;color:#c9f25b;font-variant-numeric:tabular-nums', SCALE.filter(s => u >= s[0]).at(-1)[1]);
  },
  slowmo: sc => big(sc) + credit + caption(sc, 1168),
  puzzle(sc) {
    const n = at(sc, 'never'), v = at(sc, 'five'), kn = back((sc.now - n) / .25), kv = back((sc.now - v) / .25);
    return shot('puz_old', sc.f, 0, 170, 1080, 750) + shot('puz_new', sc.f, 0, 1070, 1080, 750) + credit.replace('made by Opus 5.6', 'some sections sped up') +
      tag(44, 200, 'Opus 5.5', '#fff', '#1d1c1b') + tag(44, 1100, 'Opus 5.6', '#ffd23f', '#1d1c1b') + (sc.now > n ? tag(290, 200, 'finished 0 of 5', '#dd3429', '#fff', 40, kn) : '') + (sc.now > v ? tag(290, 1100, 'finished 5 of 5', '#1f9d55', '#fff', 40, kv) : '') + caption(sc, 995, 92);
  },
  bridge: sc => shot('bridge', sc.f, 0, 0, 1080, 1350) + credit + caption(sc, 1455) + div(0, 1560, 1080, 90, `text-align:center;font-size:50px;line-height:90px;color:#ffe9a8;opacity:${eo((sc.t - .3) / .3)}`, 'Mouse and keyboard only, sped up'),
  price(sc) {
    const p = at(sc, 'paid') - .1, k = eio((sc.now - p) / .3), same = back((sc.now - at(sc, 'same')) / .3), dbl = eio((sc.now - at(sc, 'double')) / .5), jan = back((sc.now - at(sc, 'january')) / .3);
    const row = (y, n, c, i) => div(64, y, 952, 230, `border-top:6px solid #1a1208;opacity:${eo((sc.t - i * .12) / .3)}`, div(0, 34, 400, 80, 'font-size:64px;line-height:80px', n) + div(400, 22, 552, 110, `text-align:right;font-size:104px;line-height:110px;font-weight:800;letter-spacing:-4px;color:${c}`, '$4 / $20') + div(400, 140, 552, 50, 'text-align:right;font:500 30px/50px UI', 'per million tokens, in / out'));
    const a = div(0, 0, 1080, 1080, `transform:translateX(${-k * 1080}px)`, row(290, 'Opus 5.5', '#1a1208', 0) + row(560, 'Opus 5.6', '#dd3429', 1) + (sc.now > at(sc, 'same') ? div(64, 850, null, 120, `background:#dd3429;color:#fff;font-size:76px;line-height:120px;transform:scale(${same})`, 'Same price').replace('<div ', '<div class="pill" ') : ''));
    const b = div(0, 0, 1080, 1080, `transform:translateX(${(1 - k) * 1080}px)`, div(64, 200, 952, 360, `font-size:400px;line-height:360px;font-weight:800;letter-spacing:-18px;color:#dd3429`, dbl > .5 ? '2×' : '1×') + div(64, 590, 952, 80, 'font-size:60px;line-height:80px', 'usage limits, up to') + div(64, 700, 952, 90, 'border:6px solid #1a1208;border-radius:20px;overflow:hidden', div(0, 0, lerp(470, 940, dbl), 78, 'background:#dd3429')) +
      (sc.now > at(sc, 'january') ? div(64, 840, null, 110, `background:#1a1208;color:#f3ead7;font-size:64px;line-height:110px;transform:scale(${jan})`, 'Until January 3').replace('<div ', '<div class="pill" ') : '') + div(64, 970, 952, 50, 'font:500 30px/50px UI', 'On eligible paid plans. Source: Anthropic'));
    return a + b + caption(sc, 1168);
  },
  twist(sc) {                       // this reel's own code, clips and voice, with the playhead where the reel really is
    const W = 1000, y0 = 610, code = SRC.code.slice(8 + Math.floor(sc.t * 9)).slice(0, 14), px = sc.now / TL.dur * W, off = (sc.t * 9 % 1) * 34;
    const thumbs = TL.scenes.map(s => { const x = s.s / TL.dur * W, w = (s.e - s.s) / TL.dur * W - 4, f = Math.round((s.s + s.e) / 2 * TL.fps), slot = { puzzle: 'puz_new' }[s.id] || s.id; return div(x, 60, w, 150, `background:${LOOK[s.id][0]};border-radius:8px;overflow:hidden`, SRC.slots.includes(slot) ? `<img src="_f/${slot}/${String(f).padStart(5, '0')}.jpg" style="left:50%;top:0;height:150px;transform:translateX(-50%)">` : ''); }).join('');
    const wave = `<svg width="${W}" height="120" style="position:absolute;left:0;top:230px">${SRC.peaks.map((p, i) => `<rect x="${i * W / SRC.peaks.length}" y="${60 - p * 56}" width="3" height="${Math.max(3, p * 112)}" fill="${i / SRC.peaks.length < sc.now / TL.dur ? '#a9d3d0' : '#4b6663'}"/>`).join('')}</svg>`;
    return div(0, 0, 1080, 1080, 'background:#10201f;overflow:hidden', div(40, 120, 1000, 440, 'overflow:hidden;font:500 23px/34px monospace;color:#c8f0ec;white-space:pre', `<div style="top:${-off}px">${code.join('\n')}</div>`) + div(0, 560, 1080, 520, 'background:#182d2b') + div(40, y0, W, 400, '', thumbs + wave + div(px - 3, 20, 6, 350, 'background:#ffb431') + div(px - 14, 6, 28, 28, 'background:#ffb431;border-radius:50%'))) + caption(sc, 1168);
  },
  cta(sc) {
    const c = at(sc, 'code'), n = Math.floor(cl((sc.now - c + .05) / .35) * 4), k = back((sc.now - at(sc, 'comment') + .1) / .3), sent = sc.now > at(sc, 'send');
    return big(sc) + credit + (sc.now > at(sc, 'comment') - .1 ? div(60, 830, 960, 170, `background:#fff;border-radius:85px;transform:scale(${k});color:#1a1208;box-shadow:0 14px 40px rgba(0,0,0,.35)`, div(56, 0, 640, 170, `font-size:${n ? 104 : 50}px;font-weight:${n ? 800 : 500};line-height:170px;letter-spacing:${n ? 4 : 0}px;color:${n ? '#1a1208' : '#8b8272'}`, n ? 'CODE'.slice(0, n) : 'Add a comment') + div(796, 20, 130, 130, `border-radius:50%;background:${sent ? '#1f9d55' : '#ffb431'}`, `<svg width="130" height="130" viewBox="0 0 130 130"><path d="${sent ? 'M38,68 L58,88 L94,46' : 'M65,94 V38 M40,62 L65,37 L90,62'}" fill="none" stroke="${sent ? '#fff' : '#1a1208'}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></svg>`)) : '') + caption(sc, 1168);
  },
};
// ------- presenter
$('defs').innerHTML = `<g id="torso">${TL.torso}</g><image id="collar" href="../../05_source/animation/collar.png" x="770" y="1280" width="460" height="390"/>` + Object.entries(TL.heads).map(([k, p]) => `<image id="hd_${k}" href="${p}" x="560" y="330" width="890" height="1090"/>`).join('');
$('host').innerHTML = `<g id="hp"><g id="hb"><use href="#torso"/><use href="#collar"/><g id="hh"><use id="hu"/></g><g id="ha"></g></g></g>`;
window.draw = async f => {
  const now = f / TL.fps, sc = { ...(TL.scenes.find(s => now < s.e - 1e-6) || TL.scenes.at(-1)) }; Object.assign(sc, { f, now, t: now - sc.s, len: sc.e - sc.s });
  $('root').style.background = LOOK[sc.id][0]; $('stage').innerHTML = S[sc.id](sc);
  const h = sc.host && TL.host[f]; $('host').style.display = h ? '' : 'none';
  if (h) { const prev = TL.scenes[TL.scenes.findIndex(s => s.id === sc.id) - 1], up = prev && !prev.host ? (1 - eo(sc.t / .3)) * 500 : 0; $('hp').setAttribute('transform', `translate(540,${(1262 + up).toFixed(1)}) scale(.64) translate(-1000,-480)`); $('hb').setAttribute('transform', h.b); $('hh').setAttribute('transform', h.r); $('hu').setAttribute('href', '#hd_' + h.h); $('ha').innerHTML = h.a; }
  await Promise.all([...document.querySelectorAll('#stage img')].map(i => i.decode()).concat(h ? [document.getElementById('hd_' + h.h).decode()] : []));
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
};
window.ready = Promise.all([document.fonts.load('700 80px Bric'), document.fonts.load('500 40px UI')]);
