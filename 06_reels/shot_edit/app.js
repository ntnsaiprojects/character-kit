// Layout, captions, transitions and host. window.seek(frame) draws any frame on its own, so rendering can be split up.
const $ = id => document.getElementById(id), W = 1080, H = 1920, BLUE = '#0a86ff';
const TH = {
  light: { bg: 'linear-gradient(#f3f7f8 0%,#dcebf7 50%,#bcd4ee 100%)', tick: '#8fa3b8', dia: '#fb9a28', ln: BLUE, tx: '#14161a', hb: BLUE, ht: '#fff', sh: 'rgba(40,80,130,.28)' },
  dark: { bg: 'linear-gradient(#03051c 0%,#0f1848 55%,#1b2768 100%)', tick: '#6f7bb0', dia: '#fdb32f', ln: '#fff', tx: '#fff', hb: '#fff', ht: '#1257dc', sh: 'rgba(0,0,0,.45)' },
  orange: { bg: 'linear-gradient(#fbd163 0%,#fdb244 50%,#fd9024 100%)', tick: '#b9721d', dia: '#fff', ln: '#17130c', tx: '#1a1610', hb: '#1d1812', ht: '#fff', sh: 'rgba(120,60,0,.32)' },
};
// ------- shared defs: character parts, recolouring filters
const table = (dark, hi) => [0, 1, 2].map(i => { const d = dark[i] / 255, l = hi[i] / 255; return [d * .25, d * .8, d, l, l, .52, .6, .7, .8, .9, 1].map(v => v.toFixed(3)).join(' '); });
const shirt = (id, d, h) => { const [r, g, b] = table(d, h); return `<filter id="sh_${id}" color-interpolation-filters="sRGB" x="0" y="0" width="1" height="1"><feComponentTransfer><feFuncR type="table" tableValues="${r}"/><feFuncG type="table" tableValues="${g}"/><feFuncB type="table" tableValues="${b}"/></feComponentTransfer></filter>`; };
$('defs').innerHTML = `<defs><g id="torso">${TL.torso}</g><g id="idle">${TL.idle}</g><image id="collar" href="../../05_source/animation/collar.png" x="770" y="1280" width="460" height="390"/>` +
  Object.entries(TL.heads).map(([k, p]) => `<image id="hd_${k}" href="${p}" x="560" y="330" width="890" height="1090"/>`).join('') +
  shirt('cream', [226, 208, 178], [244, 232, 208]) + shirt('red', [158, 38, 40], [200, 70, 66]) + shirt('pink', [255, 62, 150], [255, 140, 196]) + shirt('blue', [44, 92, 170], [92, 142, 214]) +
  `<filter id="glow" x="-.2" y="-.2" width="1.4" height="1.4"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`;
const T = $('hostsvg');
T.innerHTML = `<defs><linearGradient id="wall" x2="1"><stop offset="0" stop-color="#c9cdd6"/><stop offset=".5" stop-color="#dfe2e8"/><stop offset="1" stop-color="#bcc1cb"/></linearGradient><radialGradient id="kn"><stop offset="0" stop-color="#71798a"/><stop offset=".6" stop-color="#8c94a5"/><stop offset="1" stop-color="#c9cdd6" stop-opacity="0"/></radialGradient>
 <clipPath id="hc"><path id="hcp"/></clipPath></defs><g id="hcard"></g><g clip-path="url(#hc)"><g id="hpos"><g id="hbody"><use href="#torso"/><use href="#collar"/><g id="hhead"></g><g id="harms"></g></g></g></g><g id="hmic"></g>`;
$('hhead').innerHTML = Object.keys(TL.heads).map(k => `<use id="hh_${k}" href="#hd_${k}" style="display:none"/>`).join('');
let hprev = null;

// ------- pieces
const box = (x, y, w, h, st, inner = '') => `<div style="position:absolute;left:${n1(x)}px;top:${n1(y)}px;width:${n1(w)}px;height:${n1(h)}px;${st}">${inner}</div>`;
function outline(x, y, w, h, th, p, r = 34, pad = 11) {     // bezier-style frame that grows out of the corners
  x -= pad; y -= pad; w += pad * 2; h += pad * 2; const c = TH[th].ln, k = cl(p);
  const mx = x + w / 2, my = y + h / 2, X = x + w, Y = y + h;
  const seg = [`M${x},${my} V${y + r} Q${x},${y} ${x + r},${y} H${mx}`, `M${mx},${y} H${X - r} Q${X},${y} ${X},${y + r} V${my}`, `M${X},${my} V${Y - r} Q${X},${Y} ${X - r},${Y} H${mx}`, `M${mx},${Y} H${x + r} Q${x},${Y} ${x},${Y - r} V${my}`];
  // the corner of each piece sits at (h/2)/(h/2+w/2) of its length on pieces 1 and 3, mirrored on 2 and 4
  const f = (h / 2) / (h / 2 + w / 2), mid = [f, 1 - f, f, 1 - f];
  let s = seg.map((d, i) => { const a = lerp(mid[i], 0, k), b = lerp(mid[i], 1, k); return `<path d="${d}" pathLength="1" fill="none" stroke="${c}" stroke-width="3" stroke-dasharray="0 ${a.toFixed(4)} ${(b - a).toFixed(4)} 2"/>`; }).join('');
  if (k > .02) for (const [px, py, sx, sy] of [[x, y, 1, 1], [X, y, -1, 1], [X, Y, -1, -1], [x, Y, 1, -1]]) s += circ(px + sx * r, py, 4.5, c) + circ(px, py + sy * r, 4.5, c) + `<circle cx="${px + sx * 7}" cy="${py + sy * 7}" r="4" fill="none" stroke="${c}" stroke-width="2"/>`;
  return `<svg class="fill" style="position:absolute" width="1080" height="1920" viewBox="0 0 1080 1920">${s}</svg>`;
}
// a clip card: springs in, then its outline draws
function card(sc, x, y, w, h, inner, { d = 0, out = 1, bg = '#111', r = 22, vb = null, enter = 1 } = {}) {
  const t = sc.t - d; if (t < 0) return '';
  const k = enter ? eo(t / .32) : 1, dy = (1 - k) * 70, th = sc.theme;
  return `<div style="position:absolute;inset:0;opacity:${cl(t / .06 + .35).toFixed(2)};transform:translateY(${n1(dy)}px) rotate(${((1 - k) * -1.6).toFixed(2)}deg)">` + box(x, y, w, h, `border-radius:${r}px;overflow:hidden;background:${bg};box-shadow:0 18px 40px ${TH[th].sh}`, `<svg width="${w}" height="${h}" viewBox="0 0 ${vb || `${w} ${h}`}" style="display:block">${inner}</svg>`) + '</div>' + (out ? outline(x, y, w, h, th, enter ? eio((t - .1) / .55) : 1) : '');
}
function caption(sc, y, o = {}) {
  const th = TH[sc.theme], gs = sc.groups; let gi = -1;
  gs.forEach((g, i) => { if (sc.now >= g[0].s - .03) gi = i; });
  if (gi < 0 || (o.max != null && gi > o.max)) return '';
  const g = gs[gi];
  const runs = []; g.forEach(w => { const l = runs[runs.length - 1]; if (w.hl && l && l[0].hl) l.push(w); else runs.push([w]); });
  return `<div class="cap" style="top:${y - 59}px;color:${th.tx}">` + runs.map(r => {
    const hl = r[0].hl, ks = r.map(w => cl((sc.now - w.s + .03) / .12)), k = ks[0], b = hl ? `background:${th.hb};color:${th.ht};` : '';
    return `<span class="${hl ? 'hl' : ''}" style="${b}opacity:${k.toFixed(2)};transform:translateY(${n1((1 - eo(k)) * 12)}px) scale(${hl ? lerp(.9, 1, eback(k)).toFixed(3) : 1})">${r.map((w, i) => `<span style="opacity:${ks[i].toFixed(2)}">${w.w}</span>`).join(' ')}</span>`;
  }).join('') + '</div>';
}
function title(sc, a, b, y1, y2, s1, s2, bw, bh, p) {       // headline plus handwritten line with a text-selection box
  const th = TH[sc.theme], x = (W - bw) / 2, k = eio(p), hand = (c) => `<div style="position:absolute;left:0;top:0;width:${bw}px;height:${bh}px;line-height:${bh}px;text-align:center;font-family:Hand;font-size:${s2}px;color:${c};white-space:pre;transform:skewX(-5deg)">${b}</div>`;
  const bar = (bx, dot) => box(bx - 2.5, y2 - 5, 5, bh + 10, `background:${th.tx}`) + box(bx - 11, dot ? y2 + bh - 3 : y2 - 17, 22, 22, `background:${th.tx};border-radius:50%`);
  return `<div style="position:absolute;left:0;top:${y1 - s1 * .7}px;width:1080px;text-align:center;font-weight:700;font-size:${s1}px;line-height:${s1 * 1.4}px;letter-spacing:-1.5px;color:${th.tx}">${a}</div>` +
    box(x, y2, bw, bh, '', hand(th.tx)) + box(x, y2, bw * k, bh, `background:${BLUE};overflow:hidden`, hand('#fff')) + bar(x, 0) + bar(x + bw * k, 1);
}
const cursor = (x, y, press = 0) => `<svg style="position:absolute;left:${n1(x)}px;top:${n1(y)}px;overflow:visible" width="60" height="80"><g transform="scale(${(1.25 - press * .2).toFixed(2)})"><path d="M0,0 L0,54 L13,42 L23,66 L35,61 L25,38 L43,37Z" fill="#fff" stroke="#15171c" stroke-width="4" stroke-linejoin="round" style="filter:drop-shadow(0 5px 6px rgba(0,0,0,.35))"/></g></svg>`;
const typed = (s, k, col = BLUE) => `${s.slice(0, Math.round(s.length * cl(k)))}<span style="display:inline-block;width:5px;height:1em;background:${col};vertical-align:-.14em;margin-left:5px"></span>`;
const nodes = (pts, p, c, f = '#fff', r = 9) => pts.map(([x, y], i) => { const k = eback(cl(p * pts.length - i)); return p * pts.length > i ? rect(x - r * k, y - r * k, r * 2 * k, r * 2 * k, f, 2, `stroke="${c}" stroke-width="${r * .4}"`) : ''; }).join('');
const draw = (d, p, c, w) => `<path d="${d}" pathLength="1" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-dasharray="${cl(p).toFixed(3)} 2"/>`;
const wt = (sc, word, nth = 0) => { const l = sc.groups.flat().filter(w => w.w.replace(/\W/g, '').toLowerCase() === word); return l[nth].s - sc.s; };

// ------- the 13 scenes. sc.t = seconds since the cut, sc.len = scene length
const S = {
  hook(sc) {
    const t = sc.t, w = 966, h = 606, a = sc.len * .36, b = wt(sc, 'the'), z = 1 + t * .025;
    const c = t < a ? chr({ x: 540, y: 60, s: .56, head: 'n__smile', shirt: 'cream', beard: 1, tilt: sin(t * 3) * 2 }) : t < b ? chr({ x: 500, y: 52, s: .6, head: 'n__smile', shirt: 'red', tilt: -3 + sin(t * 2.4) * 2 }) : chr({ x: 480, y: 26, s: .66, head: 'x__o', shirt: 'red', tilt: 3 + sin(t * 9) * 1.4 });
    return title(sc, 'Stop Re-Rolling', 'Your AI Videos', 297, 360, 84, 118, 742, 134, (t - .3) / .55) + card(sc, 57, 540, w, h, G(`translate(${w / 2},${h / 2}) scale(${z}) translate(${-w / 2},${-h / 2})`, street(w, h, t) + c + warm(w, h)) + vig(w, h), { enter: 0 }) + caption(sc, 1224);
  },
  mistake(sc) {
    const t = sc.t, w = 966, h = 800, z = lerp(1, 1.3, eio((t - .15) / .8)), p = (t - .55) / .75, f = `translate(${w / 2},${h * .62}) scale(${z.toFixed(3)}) translate(${-w / 2},${-h * .62})`;
    const pen = G('translate(483,64) scale(.58) translate(-1000,-480)', (p > .85 ? path(PEN, '#ff2a2a', `opacity="${(.3 * cl((p - .85) * 5)).toFixed(2)}"`) : '') + draw(PEN, p, '#ff3030', 9) + nodes(PENPTS, p, '#ff3030', '#fff', 12));
    return title(sc, 'Stop Re-Rolling', 'Your AI Videos', 297, 360, 84, 118, 742, 134, 1) + card(sc, 57, 562, w, h, G(f, street(w, h, t + 2) + chr({ x: 483, y: 64, s: .58, head: 'n__smile', shirt: 'cream', beard: 1 }) + warm(w, h) + pen) + vig(w, h)) + caption(sc, 1446);
  },
  examples(sc) {
    const t = sc.t, w = 966, h = 698, a = wt(sc, 'your') - .06, b = wt(sc, 'or') - .06; let inner;
    if (t < a) { const p = eio((t - .3) / .45), bx = [286, 380, 400, 210]; inner = jacketBack(w, h, t) + `<path d="M0,0H${w}V${h}H0Z M${bx[0]},${bx[1]}v${bx[3]}h${bx[2]}v${-bx[3]}Z" fill="#000" fill-rule="evenodd" opacity="${(.5 * p).toFixed(2)}"/>` + G(`translate(${bx[0] + bx[2] / 2},${bx[1] + bx[3] / 2}) scale(${lerp(1.35, 1, p).toFixed(3)})`, `<rect x="${-bx[2] / 2}" y="${-bx[3] / 2}" width="${bx[2]}" height="${bx[3]}" rx="14" fill="none" stroke="#fff" stroke-width="7" opacity="${p.toFixed(2)}"/>` + (p > .6 ? nodes([[-200, -105], [200, -105], [200, 105], [-200, 105]], 1, '#fff', '#fff', 7) : '')); }
    else if (t < b) { const u = t - a, sw = wt(sc, 'color') - a, pink = u > sw; const body = 'M812,1376 L553,1478 C470,1500 440,1600 440,1700 L432,2300 L1568,2300 L1560,1700 C1560,1600 1530,1500 1447,1476 L1190,1366 C1130,1500 880,1500 812,1376Z';
      inner = `<defs>${grad('exB', [[0, '#4d5a78'], [1, '#232b41']])}</defs>` + rect(0, 0, w, h, 'url(#exB)') + [0, 1, 2, 3, 4, 5, 6, 7].map(i => rect(40 + i * 118, 0, 62, 470 - Math.abs(i - 3.5) * 40, '#5f6e90', 30, 'opacity=".55"')).join('') + chr({ x: 483, y: 26, s: .52, head: pink ? 'x__o' : 'n__smile', shirt: pink ? 'pink' : '', tilt: sin(u * 3) * 2 }) + G('translate(483,26) scale(.52) translate(-1000,-480)', draw(body, u / Math.max(sw, .3) * 1.02, '#fff', 11) + nodes([[812, 1376], [553, 1478], [440, 1700], [1560, 1700], [1447, 1476], [1190, 1366]], u / Math.max(sw, .3), '#3b8cff', '#fff', 14)); }
    else { const u = t - b, z = 1 + eio(u / 1.1) * .12; inner = G(`translate(${w * .7},${h * .6}) scale(${z.toFixed(3)}) translate(${-w * .7},${-h * .6})`, pier(w, h, u + 1)); }
    return card(sc, 57, 262, w, h, inner + vig(w, h)) + caption(sc, 1062);
  },
  regen(sc) {
    const t = sc.t, w = 966, h = 620, ck = TL.ev.clicks.map(c => c - sc.s); let pos = 0, press = 0, n = 0;
    ck.forEach((c, i) => { pos += eio((t - c - .05) / .34); if (t >= c) n = i + 1; press = Math.max(press, 1 - Math.abs(t - c - .04) / .1); }); press = cl(press);
    const clips = [bike, city, house, car, bike]; let inner = '';
    clips.forEach((f, i) => { const y = (i - pos) * (h + 24); if (Math.abs(y) < h + 24) inner += `<svg x="0" y="${n1(y)}" width="${w}" height="${h}">${f(w, h, t + i)}</svg>`; });
    const k = eback((t - .08) / .35), c0 = eio((t - .05) / .45), last = n ? t - ck[n - 1] : 9, spin = pos * 360;
    const btn = box(190, 922, 700, 150, `border-radius:75px;background:#fff;box-shadow:0 14px 34px rgba(0,0,0,.4);transform:scale(${(k * (1 - press * .06)).toFixed(3)});display:flex;align-items:center;justify-content:center;gap:28px;font-weight:700;font-size:84px;letter-spacing:-1px;color:#14161a`, `<svg width="76" height="76" viewBox="-38 -38 76 76" style="transform:rotate(${spin.toFixed(0)}deg)"><path d="M22,-17 A28,28 0 1 0 28,4" fill="none" stroke="#e23b45" stroke-width="9" stroke-linecap="round"/><path d="M28,-32 V-10 H6" fill="none" stroke="#e23b45" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>Regenerate`);
    const cost = n ? `<div style="position:absolute;top:1098px;width:1080px;text-align:center;font-weight:800;font-size:112px;line-height:130px;color:#ff4757;transform:scale(${lerp(1.3, 1, eo(last / .22)).toFixed(3)})">−$${n * 2}</div>` : '';
    return card(sc, 57, 262, w, h, inner, { bg: '#0b1030' }) + btn + cost + cursor(lerp(980, 790, c0), lerp(1330, 1030, c0), press) + caption(sc, 1410);
  },
  launch(sc) {
    const t = sc.t, w = 966, h = 698, p = eio((t - wt(sc, 'proper')) / .5), z = lerp(1, 1.42, p);
    const page = rect(0, 58, w, h, '#0b0c12') + G(`translate(48,${lerp(230, 250, p)}) scale(${z.toFixed(3)}) translate(-48,-230)`, `<text x="48" y="230" font-family="UI" font-size="60" fill="#fff" letter-spacing="-2">Fix one frame.</text><text x="48" y="300" font-family="UI" font-size="60" fill="#fff" letter-spacing="-2">Fix the shot.</text>`) +
      `<g opacity="${lerp(1, .18, p).toFixed(2)}"><text x="48" y="112" font-family="Bric" font-weight="800" font-size="34" fill="#fff">Shot Edit</text>` + [0, 1, 2, 3].map(i => rect(330 + i * 110, 94, 76, 12, '#4a4e5e', 6)).join('') + rect(806, 80, 120, 40, '#fff', 8) + rect(48, 470, 150, 56, '#fff', 8) + rect(48, 372, 330, 10, '#4a4e5e', 5) + rect(48, 396, 280, 10, '#4a4e5e', 5) + rect(48, 420, 310, 10, '#4a4e5e', 5) + [0, 1, 2, 3, 4].map(i => rect(48 + i * 184, 620, 130, 14, '#2f3342', 7)).join('') +
      `<svg x="520" y="190" width="400" height="300" viewBox="0 0 640 480"><rect width="640" height="480" fill="#222"/>${street(640, 480, t)}${chr({ x: 320, y: 50, s: .46, head: 'h__laugh', shirt: 'red', tilt: sin(t * 5) * 2 })}</svg></g>` +
      (p > 0 ? `<rect x="26" y="150" width="${n1(lerp(300, 640, p))}" height="${n1(lerp(120, 240, p))}" rx="10" fill="none" stroke="#fff" stroke-width="3" opacity="${(p * .9).toFixed(2)}" stroke-dasharray="4 10"/>` : '');
    const bar = rect(0, 0, w, 58, '#eceef2') + circ(30, 29, 9, '#ff5f57') + circ(58, 29, 9, '#febc2e') + circ(86, 29, 9, '#28c840') + rect(118, 12, w - 146, 34, '#fff', 17) + `<text x="140" y="37" font-family="UI" font-size="23" fill="#333">LTX · Shot Edit</text>`;
    return card(sc, 57, 262, w, h, page + bar) + caption(sc, 1062);
  },
  cat(sc) {
    const t = sc.t, w = 966, h = 1012, cut = [wt(sc, 'reworks') - .05, wt(sc, 'any'), wt(sc, 'or') - .02], k = ['gray', 'blue', 'siam', 'ginger'][cut.filter(c => t >= c).length], s0 = [0, ...cut].filter(c => t >= c).pop(), fl = s0 ? 1 - cl((t - s0) / .16) : 0;
    return card(sc, 57, 262, w, h, catRoom(w, h, t, k) + (fl ? rect(0, 0, w, h, '#fff', 0, `opacity="${(fl * .5).toFixed(2)}"`) : '')) + caption(sc, 1410);
  },
  oneframe(sc) {
    const t = sc.t, w = 966, vh = 370, h = 506, tk = wt(sc, 'take'), fx = wt(sc, 'and'), any = wt(sc, 'in'); const prompt = t > fx - .1, txt = 'Remove the man in the background';
    const sel = t < tk ? 2.5 + sin(t * 2.6) * 2.4 : lerp(2.5 + sin(tk * 2.6) * 2.4, 0, eio((t - tk) / .3)), p = (t - any) / .6;
    let film = rect(0, vh, w, h - vh, '#181b24');
    for (let i = 0; i < 6; i++) film += `<svg x="${14 + i * 157}" y="${vh + 14}" width="150" height="108" viewBox="0 0 ${w * .53} ${vh}" preserveAspectRatio="xMidYMid slice">${pierStill}</svg>`;
    film += `<rect x="${n1(14 + sel * 157)}" y="${vh + 12}" width="150" height="112" rx="6" fill="none" stroke="${BLUE}" stroke-width="7"/>`;
    const man = G(`translate(${w * .735},${vh * .43}) scale(${vh / 610})`, (p > .8 ? path(MANPATH, BLUE, `opacity="${(cl((p - .8) * 5) * .35).toFixed(2)}"`) : '') + draw(MANPATH, p, '#fff', 9) + nodes(MANPTS, p, BLUE, '#fff', 11));
    const k = eback((t - fx + .1) / .3, 1.1);
    const field = prompt ? box(71, 475 + vh + 14, 938, 108, `border-radius:18px;background:#fff;transform:translateY(${n1((1 - k) * 60)}px);display:flex;align-items:center;padding-left:30px;font-family:UI;font-size:52px;letter-spacing:-1.2px;color:#14161a;white-space:pre`, `<div>${typed(txt, (t - fx - .1) / Math.max(.5, sc.len - fx - .75))}</div>`) : '';
    return title(sc, 'Just Edit', 'One Frame', 296, 346, 74, 92, 392, 100, (t - .25) / .45) + card(sc, 57, 475, w, h, pier(w, vh, t, { s: .34 }) + (p > 0 ? man : '') + film) + field + caption(sc, 1052);
  },
  prompt(sc) {
    const t = sc.t, c2 = wt(sc, 'clip') - .25, pr = wt(sc, 'and'), send = TL.ev.send - sc.s, press = cl(1 - Math.abs(t - send - .03) / .1);
    const pol = (x, man, lab, d) => t < d ? '' : card(sc, x, 262, 468, 500, rect(0, 0, 468, 500, '#fff') + `<svg x="16" y="16" width="436" height="376" viewBox="150 0 560 483" preserveAspectRatio="xMidYMid slice">${pier(800, 483, t, { man, s: .43 })}</svg><text x="234" y="462" text-anchor="middle" font-family="Hand" font-size="64" fill="#14161a" transform="skewX(-5) translate(38,0)">${lab}</text>`, { d, bg: '#fff' });
    const bx = card(sc, 57, 802, 966, 440, rect(0, 0, 966, 440, '#fff'), { d: .1, bg: '#fff' }), k = eo((t - .1) / .3);
    const txt = box(103, 840, 860, 260, `font-family:UI;font-size:84px;line-height:102px;letter-spacing:-2.5px;color:#14161a;opacity:${k.toFixed(2)}`, typed('Remove the man from the video', (t - pr) / Math.max(.6, send - pr - .25)));
    const btn = box(858, 1078, 130, 130, `border-radius:50%;background:${BLUE};opacity:${k.toFixed(2)};transform:scale(${(1 - press * .12).toFixed(3)});display:flex;align-items:center;justify-content:center`, '<svg width="66" height="66" viewBox="0 0 66 66"><path d="M33,58 V10 M12,30 L33,9 L54,30" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg>'), m = eio((t - pr) / Math.max(.4, send - pr - .1));
    return pol(57, 0, 'fixed frame', 0) + pol(555, 1, 'your clip', c2) + bx + txt + btn + (t > pr ? cursor(lerp(1010, 925, m), lerp(1500, 1150, m), press) : '') + caption(sc, 1410);
  },
  wipe(sc) {
    const t = sc.t, w = 966, vh = 466, h = 612, u = eio((t - .2) / (sc.len - .55)), x = u * w; let film = rect(0, vh, w, h - vh, '#181b24');
    for (let i = 0; i < 6; i++) { const on = x > 14 + i * 157 + 75; film += `<svg x="${14 + i * 157}" y="${vh + 14}" width="150" height="118" viewBox="0 0 512 370" preserveAspectRatio="xMidYMid slice">${on ? pierStillNo : pierStill}</svg>` + (on ? `<rect x="${14 + i * 157}" y="${vh + 14}" width="150" height="118" rx="5" fill="none" stroke="${BLUE}" stroke-width="6"/>` : ''); }
    const a = pier(w, vh, t, { s: .43, man: 1 }), man = `<svg x="0" y="0" width="${w}" height="${vh}">${a}</svg><svg x="0" y="0" width="${n1(Math.max(x, .1))}" height="${vh}">${pier(w, vh, t, { s: .43, man: 0 })}</svg>`;
    return card(sc, 57, 320, w, h, man + film + (u > 0 && u < 1 ? line(`M${n1(x)},0 V${vh}`, '#aeeaff', 5) + rect(x - 11, vh / 2 - 11, 22, 22, '#aeeaff', 3) : '')) + caption(sc, 1052);
  },
  motion(sc) {
    const t = sc.t, w = 966, u = cl((t - .1) / (sc.len - .1)), x = lerp(40, 926, u); let r = rect(0, 0, w, 110, '#181b24');
    for (let i = 0; i <= 40; i++) r += rect(40 + i * 22, i % 5 ? 82 : 60, 3, i % 5 ? 28 : 50, '#8b90a0');
    for (const f of [.08, .3, .47, .79]) { const k = u > f ? 1 + .5 * (1 - cl((u - f) * 9)) : 1; r += G(`translate(${lerp(40, 926, f)},38) rotate(45) scale(${k.toFixed(2)})`, rect(-13, -13, 26, 26, u > f ? '#ffd766' : '#fdb32f', 3)); }
    return card(sc, 57, 262, w, 413, legs(w, 413, t, 1)) + card(sc, 57, 710, w, 413, legs(w, 413, t, 0), { d: .06 }) + card(sc, 57, 1158, w, 110, r, { d: .12 }) + (t > .25 ? box(57 + x - 3, 262, 6, 1006, 'background:#fff;box-shadow:0 0 14px rgba(0,0,0,.4)') : '') + caption(sc, 1410);
  },
  stage(sc) {
    const t = sc.t, w = 966, h = 540, a = wt(sc, 'prop') - .1, b = wt(sc, 'outfit') - .12, layer = (r, y) => stage(w, h, t, r, y), wipe = (u, base, over) => `<svg width="${w}" height="${h}">${base}</svg>` + (u > 0 ? `<svg width="${n1(Math.max(.1, u * w))}" height="${h}">${over}</svg>` + (u < 1 ? rect(u * w - 4, 0, 8, h, '#fff') : '') : '');
    const u1 = eio((t - a) / .42), u2 = eio((t - b) / .42);
    return card(sc, 57, 340, w, h, u2 > 0 ? wipe(u2, layer(1, 0), layer(1, 1)) : wipe(u1, layer(0, 0), layer(1, 0))) + caption(sc, 1052);
  },
  storm(sc) {
    const t = sc.t, w = 966, h = 1012, u = eio((t - wt(sc, 'stormy') + .18) / .5);
    return card(sc, 57, 262, w, h, `<svg width="${w}" height="${h}">${lake(w, h, t, 0)}</svg>` + (u > 0 ? `<svg width="${w}" height="${n1(Math.max(.1, u * h))}">${lake(w, h, t, 1)}</svg>` + (u < 1 ? rect(0, u * h - 4, w, 8, '#fff') : '') : '')) + caption(sc, 1410);
  },
  cta(sc) {
    const t = sc.t, w = 966, h = 543, c = TL.ev.comment - sc.s, l = TL.ev.ltx - sc.s, m = t < wt(sc, 'try') - .05 ? 'real' : t < wt(sc, 'it') + .1 ? 'comic' : t < l - .05 ? 'neon' : 'glow';
    const k = eback((t - l) / .3), bar = t > c && t < l ? box(537, 960, 7, 120, `background:${BLUE}`) : '';
    return card(sc, 57, 262, w, h, sofaCat(w, h, t, m)) + (t < c - .03 ? caption(sc, 1052) : `<div style="position:absolute;top:842px;width:1080px;text-align:center;font-family:Hand;font-size:108px;line-height:110px;color:#fff;transform:skewX(-5deg);clip-path:inset(0 ${n1((1 - cl((t - c + .03) / .3)) * 70)}% 0 0)">comment</div>`) + bar +
      (t >= l ? `<div style="position:absolute;top:952px;width:1080px;text-align:center"><span style="display:inline-block;background:${BLUE};color:#fff;font-weight:800;font-size:148px;line-height:170px;padding:0 30px;border-radius:20px;transform:scale(${(k * (1 + .025 * sin((t - l) * 7))).toFixed(3)})">LTX</span></div>` : '');
  },
};
const pierStill = pier(512, 370, 1, { s: .33 }), pierStillNo = pier(512, 370, 1, { s: .33, man: 0 });

// ------- background rails
function rails(t, th) {
  let off = t * 20; for (const s of TL.scenes) if (s.s > 0 && t >= s.s) off += 430 * eo((t - s.s) / .5);
  const c = TH[th]; let s = '';
  for (let i = -1; i < 60; i++) { const y = i * 33.6 + (off % 168), big = ((i % 5) + 5) % 5 === 0, l = big ? 32 : 17; s += rect(0, y, l, 3, c.tick, 1, 'opacity=".7"') + rect(W - l, y, l, 3, c.tick, 1, 'opacity=".7"'); }
  for (let i = -1; i < 7; i++) { const y = i * 336 + (off % 336); for (const x of [20, W - 20]) s += `<rect x="-11" y="-11" width="22" height="22" rx="3" fill="${c.dia}" transform="translate(${x},${n1(y)}) rotate(45)"/>`; }
  return `<svg width="1080" height="1920">${s}</svg>`;
}
// ------- host
function drawHost(sc, f) {
  const h = TL.host[f], on = sc.host && h; T.style.display = on ? '' : 'none'; if (!on) return;
  const small = sc.host === 1, top = small ? 1532 : 1478, x = 134, w = 812, s = small ? .62 : .70, y0 = small ? 1290 : 1160;
  const k = eo((sc.t + (sc.s === 0 ? 9 : 0)) / .34), dy = (1 - k) * 90, c = TH[sc.theme];
  $('hcard').innerHTML = G(`translate(0,${n1(dy)})`, `<rect x="${x}" y="${top}" width="${w}" height="520" rx="22" fill="url(#wall)" style="filter:drop-shadow(0 16px 26px ${c.sh})"/>` + rect(x + w - 48, top + 8, 9, 500, '#a9aebb') + rect(x + 40, top + 8, 7, 500, '#b9bec9') + circ(x + 96, top + 290, 46, 'url(#kn)') + rect(x + 96, top + 282, 74, 17, '#8f96a6', 8, 'opacity=".7"')) +
    outline(x, top + dy, w, 620, sc.theme, sc.s === 0 ? 1 : eio((sc.t - .1) / .5)).replace(/^<svg[^>]*>|<\/svg>$/g, '');
  $('hcp').setAttribute('d', `M0,0 H1080 V${top + dy + 24} H${x + w} V1920 H${x} V${top + dy + 24} H0Z`);
  $('hpos').setAttribute('transform', `translate(540,${n1(y0 + dy)}) scale(${s}) translate(-1000,-480)`);
  $('hbody').setAttribute('transform', h.b); $('hhead').setAttribute('transform', h.r); $('harms').innerHTML = h.a;
  if (hprev !== h.h) { if (hprev) $('hh_' + hprev).style.display = 'none'; $('hh_' + h.h).style.display = ''; hprev = h.h; }
  $('hmic').innerHTML = G(`translate(540,${n1(1915 + dy * .5)})`, ell(0, 0, 74, 88, '#0c0d11') + ell(-20, -34, 26, 20, '#2b2e37', 'opacity=".8"') + [-2, -1, 0, 1, 2].map(i => line(`M${i * 26 - 10},-${70 - Math.abs(i) * 16} l10,20`, '#23262e', 3)).join(''));
}
window.seek = f => {
  const now = f / TL.fps, sc = Object.assign({}, TL.scenes.find(s => now >= s.s - 1e-6 && now < s.e - 1e-6) || TL.scenes[TL.scenes.length - 1]);
  sc.now = now; sc.t = now - sc.s; sc.len = sc.e - sc.s;
  $('bg').style.background = TH[sc.theme].bg; $('bg').innerHTML = rails(now, sc.theme);
  $('stage').innerHTML = S[sc.id](sc); drawHost(sc, f);
};
window.ready = Promise.all([document.fonts.load('700 80px Bric'), document.fonts.load('80px Hand'), document.fonts.load('500 40px UI'), ...[...document.querySelectorAll('#defs image')].map(i => new Promise(r => { const m = new Image(); m.onload = m.onerror = r; m.src = i.getAttribute('href'); }))]).then(() => { seek(+(location.hash.slice(1) || 0)); });
