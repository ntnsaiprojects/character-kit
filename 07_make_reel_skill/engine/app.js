// Draws any frame of the reel from window.TL. window.seek(frame) needs no history, so rendering can be split up.
// Instagram covers about 270 px at the top, 670 px at the bottom and 65 px at each side, so everything to read stays inside y 270-1350, the most important part above 1250.
const $ = id => document.getElementById(id), W = 1080, H = 1920, BLUE = TL.accent, X0 = 65, CW = 950;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, eo = x => 1 - Math.pow(1 - cl(x), 3), eio = x => { x = cl(x); return x * x * (3 - 2 * x); };
const eback = (x, s = 1.7) => { x = cl(x) - 1; return 1 + x * x * ((s + 1) * x + s); }, n1 = x => x.toFixed(1), esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const TH = {
  light: { bg: 'linear-gradient(#f3f7f8 0%,#dcebf7 50%,#bcd4ee 100%)', tick: '#8fa3b8', dia: '#fb9a28', ln: BLUE, tx: '#14161a', hb: BLUE, ht: '#fff', sh: 'rgba(40,80,130,.28)' },
  dark: { bg: 'linear-gradient(#03051c 0%,#0f1848 55%,#1b2768 100%)', tick: '#6f7bb0', dia: '#fdb32f', ln: '#fff', tx: '#fff', hb: '#fff', ht: '#1257dc', sh: 'rgba(0,0,0,.45)' },
  orange: { bg: 'linear-gradient(#fbd163 0%,#fdb244 50%,#fd9024 100%)', tick: '#b9721d', dia: '#fff', ln: '#17130c', tx: '#1a1610', hb: '#1d1812', ht: '#fff', sh: 'rgba(120,60,0,.32)' },
};
const rect = (x, y, w, h, f, r = 0, x2 = '') => `<rect x="${n1(x)}" y="${n1(y)}" width="${n1(w)}" height="${n1(h)}" rx="${r}" fill="${f}" ${x2}/>`, circ = (x, y, r, f, x2 = '') => `<circle cx="${n1(x)}" cy="${n1(y)}" r="${n1(r)}" fill="${f}" ${x2}/>`;
const box = (x, y, w, h, st, inner = '', cls = '') => `<div class="abs ${cls}" style="left:${n1(x)}px;top:${n1(y)}px;width:${n1(w)}px;height:${n1(h)}px;${st}">${inner}</div>`;
$('defs').innerHTML = `<defs><g id="torso">${TL.torso}</g><image id="collar" decoding="sync" href="${TL.collar}" x="770" y="1280" width="460" height="390"/>` + Object.entries(TL.heads).map(([k, p]) => `<image id="hd_${k}" decoding="sync" href="${p}" x="560" y="330" width="890" height="1090"/>`).join('') + '</defs>';
const T = $('hostsvg');
T.innerHTML = `<defs><linearGradient id="wall" x2="1"><stop offset="0" stop-color="#c9cdd6"/><stop offset=".5" stop-color="#dfe2e8"/><stop offset="1" stop-color="#bcc1cb"/></linearGradient><clipPath id="hc"><path id="hcp"/></clipPath></defs><g id="hcard"></g><g clip-path="url(#hc)"><g id="hpos"><g id="hbody"><use href="#torso"/><use href="#collar"/><g id="hhead"></g><g id="harms"></g></g></g></g><g id="hmic"></g>`;
$('hhead').innerHTML = Object.keys(TL.heads).map(k => `<use id="hh_${k}" href="#hd_${k}" style="display:none"/>`).join('');

function outline(x, y, w, h, c, k, r = 34, pad = 11) {                       // thin frame that grows out of the corners
  x -= pad; y -= pad; w += pad * 2; h += pad * 2; const mx = x + w / 2, my = y + h / 2, X = x + w, Y = y + h, f = h / (h + w), mid = [f, 1 - f, f, 1 - f];
  const seg = [`M${x},${my} V${y + r} Q${x},${y} ${x + r},${y} H${mx}`, `M${mx},${y} H${X - r} Q${X},${y} ${X},${y + r} V${my}`, `M${X},${my} V${Y - r} Q${X},${Y} ${X - r},${Y} H${mx}`, `M${mx},${Y} H${x + r} Q${x},${Y} ${x},${Y - r} V${my}`];
  let s = seg.map((d, i) => { const a = lerp(mid[i], 0, k), b = lerp(mid[i], 1, k); return `<path d="${d}" pathLength="1" fill="none" stroke="${c}" stroke-width="3" stroke-dasharray="0 ${a.toFixed(4)} ${(b - a).toFixed(4)} 2"/>`; }).join('');
  if (k > .02) for (const [px, py, sx, sy] of [[x, y, 1, 1], [X, y, -1, 1], [X, Y, -1, -1], [x, Y, 1, -1]]) s += circ(px + sx * r, py, 4.5, c) + circ(px, py + sy * r, 4.5, c);
  return s;
}
// ------- pictures and footage
const file = (it, t) => it.frames ? `${it.frames}/${String(Math.round(cl(Math.floor(t * TL.fps) + 1, 1, it.count))).padStart(5, '0')}.jpg` : it.file;
function place(it, w, h, t, len) {                                          // where the picture goes: [x, y, scale]
  const [z0, z1] = it.zoom || (it.frames ? [1, 1] : [1.02, 1.12]), k = it.mark && it.mark_at ? eio((t - (it.mark_at - it.s) + .1) / .6) : cl(t / len), z = lerp(z0, z1, k), [fx, fy] = it.focus || [.5, .5];
  const s = (it.fit === 'contain' ? Math.min : Math.max)(w / it.pw, h / it.ph) * z;
  const at = (f, a, b) => b <= a ? (a - b) / 2 : cl(a / 2 - f * b, a - b, 0);
  return [at(fx, w, it.pw * s), at(fy, h, it.ph * s), s];
}
function photo(it, w, h, t, len, pos) {
  const [x, y, s] = pos || place(it, w, h, t, len); let m = '';
  if (it.mark) { const [a, b, c, d] = it.mark, k = eio((t - (it.mark_at ? it.mark_at - it.s : .4)) / .35), bx = [x + a * it.pw * s, y + b * it.ph * s, c * it.pw * s, d * it.ph * s]; if (k > 0) m = `<svg class="abs" style="inset:0" width="${w}" height="${h}"><rect x="${n1(bx[0] - 8)}" y="${n1(bx[1] - 6)}" width="${n1((bx[2] + 16) * k)}" height="${n1(bx[3] + 12)}" rx="10" fill="#ffd400" fill-opacity=".32" stroke="#ff9d00" stroke-width="5"/></svg>`; }
  return `<img class="abs" src="${file(it, t)}" style="left:${x.toFixed(2)}px;top:${y.toFixed(2)}px;width:${(it.pw * s).toFixed(2)}px;height:${(it.ph * s).toFixed(2)}px">` + m;
}
const fit = (txt, w, max, k = .56) => Math.min(max, w / (Math.max(...String(txt).split('\n').map(l => l.length)) * k));
const V = {                                                                  // everything a card can show: (item, width, height, seconds since it appeared, its length)
  video: photo, image: photo,
  page(it, w, h, t, len) {                                                   // a web page in a browser window, scrolling
    const b = 58, vh = h - b, s = w / it.pw * (it.zoom ? lerp(...it.zoom, eio(t / len)) : 1), [a, z] = it.scroll || [0, 0], y = -Math.min(Math.max(0, it.ph * s - vh), lerp(a, z, eio(t / (len * .85))) * it.ph * s);
    const bar = `<svg class="abs" width="${w}" height="${b}">${rect(0, 0, w, b, '#eceef2')}${circ(30, 29, 9, '#ff5f57')}${circ(58, 29, 9, '#febc2e')}${circ(86, 29, 9, '#28c840')}${rect(118, 12, w - 146, 34, '#fff', 17)}<text x="140" y="37" font-family="UI" font-size="23" fill="#333">${esc(it.url || '')}</text></svg>`;
    return box(0, b, w, vh, 'overflow:hidden;background:#fff', photo(it, w, vh, t, len, [(w - it.pw * s) / 2, it.frames ? 0 : y, s])) + bar;
  },
  stat(it, w, h, t) {
    const m = String(it.value).match(/^(\D*)([\d,.]+)(.*)$/s), k = eo(t / .8); let v = it.value;
    if (m) { const dp = (m[2].split('.')[1] || '').length, num = parseFloat(m[2].replace(/,/g, '')); v = m[1] + (num * k).toLocaleString('en-US', { minimumFractionDigits: dp, maximumFractionDigits: dp, useGrouping: m[2].includes(',') }) + m[3]; }
    return box(0, 0, w, h, 'background:#fff;flex-direction:column;color:#14161a', `<div style="font-weight:800;font-size:${n1(fit(it.value, w - 110, 300, .6))}px;line-height:1.05;letter-spacing:-.03em;color:${BLUE}">${esc(v)}</div><div style="font-weight:600;font-size:56px;line-height:1.15;text-align:center;padding:12px 60px 0;opacity:${eo((t - .15) / .3)}">${esc(it.label || '')}</div>`, 'mid');
  },
  bars(it, w, h, t) {
    const n = it.items.length, max = it.max || Math.max(...it.items.map(i => i[1])), top = it.title ? 130 : 40, rh = (h - top - 30) / n;
    return box(0, 0, w, h, 'background:#fff;color:#14161a', (it.title ? box(48, 36, w - 96, 80, 'font-weight:700;font-size:54px;line-height:76px;white-space:pre', esc(it.title)) : '') + it.items.map(([lab, v, hl], i) => {
      const k = eo((t - .15 - i * .12) / .6), y = top + i * rh, bh = Math.min(74, rh * .5);
      return box(48, y, w - 96, 50, 'font-weight:600;font-size:40px;line-height:46px', esc(lab)) + box(48, y + 52, Math.max(8, (w - 300) * v / max * k), bh, `background:${hl ? BLUE : '#c3cad6'};border-radius:12px`) + box(64 + (w - 300) * v / max * k, y + 52, 220, bh, `font-weight:800;font-size:52px;line-height:${bh}px;white-space:pre`, esc((v * k).toFixed((String(v).split('.')[1] || '').length) + (it.unit || '')));
    }).join(''));
  },
  list(it, w, h, t) {
    const top = it.title ? 140 : 40, rh = (h - top - 30) / it.items.length;
    return box(0, 0, w, h, 'background:#fff;color:#14161a', (it.title ? box(52, 40, w - 100, 80, 'font-weight:800;font-size:60px;line-height:80px;white-space:pre', esc(it.title)) : '') + it.items.map((x, i) => {
      const u = it.cues ? t - (it.cues[i] - it.s) : t - .2 - i * .35, k = eback(u / .3); if (u < 0) return '';
      return box(52, top + i * rh, w - 104, rh, `display:flex;align-items:center;gap:28px;transform:scale(${lerp(.9, 1, k).toFixed(3)});transform-origin:left;opacity:${cl(u / .1)}`, `<span class="mid" style="flex:none;width:76px;height:76px;border-radius:50%;background:${BLUE};color:#fff;font-weight:800;font-size:46px">${it.numbered ? i + 1 : '✓'}</span><span style="font-weight:700;font-size:${n1(fit(x, w - 240, 62))}px;white-space:pre">${esc(x)}</span>`);
    }).join(''));
  },
  quote: (it, w, h, t) => box(0, 0, w, h, 'background:#fff;color:#14161a;flex-direction:column;padding:50px 64px', `<div style="font-weight:700;font-size:${it.size || 66}px;line-height:1.18;letter-spacing:-1px;text-align:center">${it.text.split(' ').map((x, i) => `<span style="opacity:${lerp(.15, 1, cl((t - .1 - i * .05) / .15)).toFixed(2)}">${esc(x)}</span>`).join(' ')}</div>${it.by ? `<div style="margin-top:34px;font-family:UI;font-size:38px;color:#5b6474">${esc(it.by)}</div>` : ''}`, 'mid'),
  prompt(it, w, h, t) {                                                      // text typed into a chat box, then sent
    const send = it.send_at - it.s, k = cl((t - .15) / Math.max(.3, send - .4)), press = cl(1 - Math.abs(t - send - .03) / .1), fs = it.size || Math.min(84, Math.sqrt(w * (h - 170) / (it.text.length * .75)));
    return box(0, 0, w, h, 'background:#fff;color:#14161a', box(52, 44, w - 104, h - 190, `font-family:UI;font-size:${n1(fs)}px;line-height:1.24;letter-spacing:-.03em`, `${esc(it.text.slice(0, Math.round(it.text.length * k)))}<span style="display:inline-block;width:5px;height:1em;background:${BLUE};vertical-align:-.14em;margin-left:5px"></span>`) +
      box(w - 170, h - 160, 120, 120, `border-radius:50%;background:${BLUE};transform:scale(${(1 - press * .14).toFixed(3)})`, '<svg width="60" height="60" viewBox="0 0 66 66"><path d="M33,58 V10 M12,30 L33,9 L54,30" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg>', 'mid'));
  },
  cta(it, w, h, t) {
    const k = eback((t - .1) / .35);
    return box(0, 0, w, h, `background:${BLUE};color:#fff;flex-direction:column`, `<div style="font-family:Hand;font-size:120px;line-height:1.1;transform:skewX(-5deg)">${esc(it.verb || 'Comment')}</div><div style="background:#fff;color:${BLUE};font-weight:800;font-size:${n1(fit(it.keyword, w - 200, 190, .62))}px;line-height:1.2;padding:0 44px;border-radius:26px;margin-top:14px;transform:scale(${(k * (1 + .02 * Math.sin(t * 7))).toFixed(3)})">${esc(it.keyword)}</div><div style="font-weight:600;font-size:50px;margin-top:34px;text-align:center;padding:0 60px;opacity:${eo((t - .35) / .3)}">${esc(it.sub || '')}</div>`, 'mid');
  },
};
function card(sc, x, y, w, h, items) {
  const it = items.filter(i => sc.now >= i.s - 1e-6).pop(); if (!it) return '';
  const first = it === items[0], t = sc.now - it.s, k = first && it.s > 0 ? eo(t / .32) : 1, flash = first ? 0 : 1 - cl(t / .16), th = TH[sc.theme];
  if (!V[it.type]) throw Error('unknown show type ' + it.type);
  const cr = it.credit ? box(0, h - 46, w, 46, 'background:linear-gradient(transparent,rgba(0,0,0,.6))') + box(18, h - 40, w - 36, 34, 'font-family:UI;font-size:24px;line-height:34px;color:#fff;white-space:pre', esc(it.credit)) : '';
  return `<div class="abs" style="inset:0;opacity:${cl(k * 1.5 + .2)};transform:translateY(${n1((1 - k) * 70)}px)">` + box(x, y, w, h, `border-radius:22px;overflow:hidden;background:${it.fit === 'contain' ? '#fff' : '#111'};box-shadow:0 18px 40px ${th.sh}`, V[it.type](it, w, h, t, it.e - it.s) + cr + (flash ? box(0, 0, w, h, `background:#fff;opacity:${(flash * .5).toFixed(2)}`) : '')) + '</div>' +
    `<svg class="fill abs">${outline(x, y, w, h, th.ln, items[0].s > 0 ? eio((sc.now - items[0].s - .1) / .5) : 1)}</svg>`;
}
function caption(sc, y) {
  const th = TH[sc.theme]; let g = null; for (const x of sc.groups) if (sc.now >= x[0].s - .03) g = x; if (!g) return '';
  const fs = Math.min(82, 1720 / g.map(w => w.w).join(' ').length), runs = []; g.forEach(w => { const l = runs[runs.length - 1]; if (w.hl && l && l[0].hl) l.push(w); else runs.push([w]); });
  return `<div class="cap" style="top:${n1(y - fs * .71)}px;font-size:${n1(fs)}px;color:${th.tx}">` + runs.map(r => {
    const hl = r[0].hl, ks = r.map(w => cl((sc.now - w.s + .03) / .12)), k = ks[0];
    return `<span class="${hl ? 'hl' : ''}" style="${hl ? `background:${th.hb};color:${th.ht};` : ''}opacity:${k.toFixed(2)};transform:translateY(${n1((1 - eo(k)) * 12)}px) scale(${hl ? lerp(.9, 1, eback(k)).toFixed(3) : 1})">${r.map((w, i) => `<span style="opacity:${ks[i].toFixed(2)}">${esc(w.w)}</span>`).join(' ')}</span>`;
  }).join('') + '</div>';
}
function title(sc, [a, b]) {                                                // headline with a handwritten second line in a text-selection box
  const th = TH[sc.theme], fa = fit(a, 940, 84, .5), fb = b ? fit(b, 860, 112, .44) : 0, bw = b ? b.length * fb * .44 + 70 : 0, x = (W - bw) / 2, k = sc.s === 0 ? eio((sc.t + .25) / .5) : eio((sc.t - .1) / .45), y2 = 362, bh = 128;
  const hand = c => box(0, 0, bw, bh, `line-height:${bh}px;text-align:center;font-family:Hand;font-size:${n1(fb)}px;color:${c};white-space:pre;transform:skewX(-5deg)`, esc(b)), bar = (bx, dot) => box(bx - 2.5, y2 - 5, 5, bh + 10, `background:${th.tx}`) + box(bx - 11, dot ? y2 + bh - 3 : y2 - 17, 22, 22, `background:${th.tx};border-radius:50%`);
  return box(0, 262, W, 88, `text-align:center;font-weight:700;font-size:${n1(fa)}px;line-height:88px;letter-spacing:-1.5px;color:${th.tx};white-space:pre`, esc(a)) + (b ? box(x, y2, bw, bh, '', hand(th.tx)) + box(x, y2, bw * k, bh, `background:${BLUE};overflow:hidden`, hand('#fff')) + bar(x, 0) + bar(x + bw * k, 1) : '');
}
function rails(t, th) {
  let off = t * 20; for (const s of TL.scenes) if (s.s > 0 && t >= s.s) off += 430 * eo((t - s.s) / .5);
  const c = TH[th]; let s = '';
  for (let i = -5; i < 60; i++) { const y = i * 33.6 + (off % 168), l = ((i % 5) + 5) % 5 ? 17 : 32; s += rect(0, y, l, 3, c.tick, 1, 'opacity=".7"') + rect(W - l, y, l, 3, c.tick, 1, 'opacity=".7"'); }
  for (let i = -1; i < 7; i++) for (const x of [20, W - 20]) s += `<rect x="-11" y="-11" width="22" height="22" rx="3" fill="${c.dia}" transform="translate(${x},${n1(i * 336 + (off % 336))}) rotate(45)"/>`;
  return `<svg width="1080" height="1920">${s}</svg>`;
}
let prev = null;
function drawHost(sc, f) {
  const h = TL.host[f], on = sc.host !== 'none' && h; T.style.display = on ? '' : 'none'; if (!on) return;
  const small = sc.host === 'small', top = small ? 1532 : 1478, x = 134, w = 812, s = small ? .62 : .70, y0 = small ? 1290 : 1160, k = sc.s === 0 ? 1 : eo(sc.t / .34), dy = (1 - k) * 90, c = TH[sc.theme];
  $('hcard').innerHTML = `<g transform="translate(0,${n1(dy)})">` + rect(x, top, w, 520, 'url(#wall)', 22, `style="filter:drop-shadow(0 16px 26px ${c.sh})"`) + rect(x + w - 48, top + 8, 9, 500, '#a9aebb') + rect(x + 40, top + 8, 7, 500, '#b9bec9') + '</g>' + outline(x, top + dy, w, 620, c.ln, sc.s === 0 ? 1 : eio((sc.t - .1) / .5));
  $('hcp').setAttribute('d', `M0,0 H1080 V${top + dy + 24} H${x + w} V1920 H${x} V${top + dy + 24} H0Z`);
  $('hpos').setAttribute('transform', `translate(540,${n1(y0 + dy)}) scale(${s}) translate(-1000,-480)`); $('hbody').setAttribute('transform', h.b); $('hhead').setAttribute('transform', h.r); $('harms').innerHTML = h.a;
  if (prev !== h.h) { if (prev) $('hh_' + prev).style.display = 'none'; $('hh_' + h.h).style.display = ''; prev = h.h; }
  $('hmic').innerHTML = `<g transform="translate(540,${n1(1915 + dy * .5)})"><ellipse rx="74" ry="88" fill="#0c0d11"/><ellipse cx="-20" cy="-34" rx="26" ry="20" fill="#2b2e37" opacity=".8"/></g>`;
}
window.seek = f => {
  const now = f / TL.fps, sc = Object.assign({}, TL.scenes.find(s => now >= s.s - 1e-6 && now < s.e - 1e-6) || TL.scenes[TL.scenes.length - 1]); sc.now = now; sc.t = now - sc.s;
  if (sc.s === 0 && now < .2) sc.groups = sc.groups.map((g, i) => i ? g : g.map(w => ({ ...w, s: -1 })));      // the first frame is what people see before it plays
  const top = sc.title ? 540 : 275, capY = sc.host === 'none' ? 1290 : sc.host === 'small' ? 1215 : 1075, bot = capY - (sc.host === 'none' ? 95 : 85), h = bot - top, half = (h - 24) / 2, by = k => sc.show.filter(i => (i.slot || 'main') === k);
  $('bg').style.background = TH[sc.theme].bg; $('bg').innerHTML = rails(now, sc.theme);
  $('stage').innerHTML = (sc.title ? title(sc, sc.title) : '') + card(sc, X0, top, CW, h, by('main')) + card(sc, X0, top, CW, half, by('top')) + card(sc, X0, top + half + 24, CW, half, by('bottom')) + caption(sc, capY); drawHost(sc, f);
};
window.ready = Promise.all([document.fonts.load('700 80px Bric'), document.fonts.load('80px Hand'), document.fonts.load('500 40px UI'), ...[...document.querySelectorAll('#defs image')].map(i => new Promise(r => { const m = new Image(); m.onload = m.onerror = r; m.src = i.getAttribute('href'); }))]);
