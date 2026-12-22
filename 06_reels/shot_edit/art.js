// Original vector illustrations used as the "clips" in the reel. Every function returns SVG markup for time t (seconds).
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const eo = x => 1 - Math.pow(1 - cl(x), 3);
const eio = x => { x = cl(x); return x * x * (3 - 2 * x); };
const eback = (x, s = 1.7) => { x = cl(x) - 1; return 1 + x * x * ((s + 1) * x + s); };
const sin = Math.sin, cos = Math.cos, PI = Math.PI, n1 = x => x.toFixed(1);
const grad = (id, stops, v = 1) => `<linearGradient id="${id}" x1="0" y1="0" x2="${v ? 0 : 1}" y2="${v ? 1 : 0}">${stops.map(([o, c, a = 1]) => `<stop offset="${o}" stop-color="${c}" stop-opacity="${a}"/>`).join('')}</linearGradient>`;
const rad = (id, c, a = 1) => `<radialGradient id="${id}"><stop offset="0" stop-color="${c}" stop-opacity="${a}"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`;
const rect = (x, y, w, h, f, r = 0, x2 = '') => `<rect x="${n1(x)}" y="${n1(y)}" width="${n1(w)}" height="${n1(h)}" rx="${r}" fill="${f}" ${x2}/>`;
const circ = (x, y, r, f, x2 = '') => `<circle cx="${n1(x)}" cy="${n1(y)}" r="${n1(r)}" fill="${f}" ${x2}/>`;
const ell = (x, y, a, b, f, x2 = '') => `<ellipse cx="${n1(x)}" cy="${n1(y)}" rx="${n1(a)}" ry="${n1(b)}" fill="${f}" ${x2}/>`;
const path = (d, f, x2 = '') => `<path d="${d}" fill="${f}" ${x2}/>`;
const line = (d, c, w, x2 = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x2}/>`;
const G = (tr, s, x2 = '') => `<g transform="${tr}" ${x2}>${s}</g>`;
// two-link leg/arm: returns joint position
function knee(hx, hy, fx, fy, a, b, dir) {
  const dx = fx - hx, dy = fy - hy, d = Math.min(Math.hypot(dx, dy), a + b - .1), A = Math.atan2(dy, dx);
  const c = Math.acos(cl((a * a + d * d - b * b) / (2 * a * d), -1, 1));
  return [hx + a * cos(A + dir * c), hy + a * sin(A + dir * c)];
}
const OL = '#2b1a14';

// ---------------------------------------------------------------- the woman who appears in the clips (the kit character is only ever the presenter)
// Drawn in the kit's coordinate space: hair top y=480, chin y=1345, centre x=1000.
const HAIR = '#a9582c', HAIRD = '#7d3a1b', HAIRL = '#cf7f45', SK = '#f8d2b2', SKD = '#e9b18d';
const OUTFIT = { cream: ['#efe3cb', '#d8c7a6'], red: ['#a8322f', '#7f211f'], black: ['#2b2c33', '#1b1c22'], pink: ['#ff4f9f', '#d92f7c'], mustard: ['#e2a63d', '#b98125'] };
const SHIRTPATH = 'M896,1412 C820,1452 640,1482 560,1560 C500,1622 480,1760 470,2300 L1530,2300 C1520,1760 1500,1622 1440,1560 C1360,1482 1180,1452 1104,1412 C1076,1500 924,1500 896,1412Z';
function wHead(ex = 'smile') {
  const S = `stroke="${OL}" stroke-width="9" stroke-linejoin="round"`, shut = ex === 'blink' || ex === 'laugh', wide = ex === 'wow';
  const eye = (x, m) => shut ? line(`M${x - 46},${ex === 'laugh' ? 996 : 984} q46,${ex === 'laugh' ? -38 : 26} 92,0`, OL, 12) :
    path(`M${x - 52},992 Q${x},${wide ? 922 : 938} ${x + 52},992 Q${x},${wide ? 1034 : 1022} ${x - 52},992Z`, '#fff') + circ(x, 982, wide ? 23 : 25, '#5d8a5a') + circ(x, 982, 12, '#1c1512') + circ(x - 8, 973, 6, '#fff') + line(`M${x - 54},992 Q${x},${wide ? 918 : 934} ${x + 54},992`, OL, 11) + line(`M${x + m * 52},988 l${m * 20},-16 M${x + m * 38},968 l${m * 15},-19`, OL, 7);
  const mouth = ex === 'wow' ? ell(1000, 1180, 46, 58, '#c4453f', `stroke="${OL}" stroke-width="5"`) + ell(1000, 1184, 30, 42, '#4a1517') + ell(1000, 1206, 20, 16, '#e0776f') :
    ex === 'smile' || ex === 'laugh' ? path(`M908,1142 Q1000,1166 1092,1142 Q${ex === 'laugh' ? '1070,1262 1000,1262 Q930,1262' : '1060,1232 1000,1232 Q940,1232'} 908,1142Z`, '#c4453f', `stroke="${OL}" stroke-width="5" stroke-linejoin="round"`) + path('M926,1155 Q1000,1174 1074,1155 Q1050,1206 1000,1206 Q950,1206 926,1155Z', '#fff') :
      path('M920,1158 Q960,1134 1000,1148 Q1040,1134 1080,1158 Q1040,1206 1000,1206 Q960,1206 920,1158Z', '#c4453f') + line('M916,1156 Q1000,1184 1084,1156', '#7a2320', 6);
  const by = wide ? 872 : 900;
  return path('M890,1235 L888,1420 C930,1500 1070,1500 1112,1420 L1110,1235Z', SK, S) + path('M892,1300 C950,1372 1050,1372 1108,1300 L1109,1345 C1050,1400 950,1400 891,1345Z', SKD) +
    path('M800,900 C790,1040 812,1180 872,1262 C922,1325 962,1345 1000,1345 C1038,1345 1078,1325 1128,1262 C1188,1180 1210,1040 1200,900 C1195,700 1100,640 1000,640 C900,640 805,700 800,900Z', SK, S) +
    ell(862, 1098, 46, 30, '#f0907a', 'opacity=".4"') + ell(1138, 1098, 46, 30, '#f0907a', 'opacity=".4"') + eye(905, -1) + eye(1095, 1) +
    line(`M846,${by + 12} Q900,${by - 26} 960,${by + 4}`, HAIRD, 15) + line(`M1154,${by + 12} Q1100,${by - 26} 1040,${by + 4}`, HAIRD, 15) + line('M1006,1020 q22,54 -4,68 q-16,4 -26,-4', SKD, 8) + mouth;
}
const W_BACK = path('M1010,482 C800,470 690,630 688,860 C686,1040 640,1180 676,1330 C720,1420 800,1398 830,1330 L1170,1330 C1204,1402 1290,1412 1326,1316 C1356,1180 1314,1040 1314,860 C1310,630 1220,488 1010,482Z', HAIR, `stroke="${OL}" stroke-width="9"`) + line('M720,1330 C690,1200 730,1080 726,900 M1290,1310 C1310,1190 1274,1080 1276,900 M770,1350 C752,1260 770,1180 768,1090 M1240,1350 C1252,1260 1230,1180 1232,1090', HAIRD, 9);
const W_FRONT = path('M1080,520 C950,486 790,580 764,800 C748,910 764,1010 790,1080 C798,960 826,860 900,792 C980,742 1054,690 1082,620 C1104,706 1178,764 1206,882 C1224,960 1214,1030 1212,1080 C1256,990 1268,860 1236,740 C1206,610 1150,540 1080,520Z', HAIR, `stroke="${OL}" stroke-width="8" stroke-linejoin="round"`) + line('M1050,560 C930,570 830,660 800,830 M1066,590 C980,640 880,690 836,800 M1100,580 C1170,640 1214,740 1226,860', HAIRL, 9) + line('M800,1070 C780,1130 800,1180 776,1230 M1206,1070 C1230,1130 1206,1190 1236,1240', HAIR, 13);
function chr({ x, y, s, head = 'smile', shirt = 'cream', beard = 0, tilt = 0 }) {
  const [c, d] = OUTFIT[shirt], T = in_ => G(`rotate(${tilt.toFixed(2)},1000,1395)`, in_);
  return G(`translate(${n1(x)},${n1(y)}) scale(${s}) translate(-1000,-480)`, T(W_BACK) + path('M880,1380 L1120,1380 L1130,1500 L870,1500Z', SK) + T(wHead(head)) + path(SHIRTPATH, c, `stroke="${OL}" stroke-width="9" stroke-linejoin="round"`) +
    line('M884,1428 C920,1528 1080,1528 1116,1428', d, 12) + line('M640,1640 C660,1760 640,1900 650,2200 M1360,1640 C1340,1760 1360,1900 1350,2200 M760,1560 C800,1640 860,1680 900,1690 M1240,1560 C1200,1640 1150,1680 1110,1690', d, 11) + T(W_FRONT + (beard ? BEARD : '')));
}
const small = (x, y, s, ex) => G(`translate(${x},${y}) scale(${s}) translate(-1000,-480)`, W_BACK + wHead(ex) + W_FRONT);
const BEARD = (() => {
  const out = 'M790,1075 C776,1110 778,1150 792,1190 C770,1230 800,1290 812,1330 C806,1390 860,1420 880,1470 C900,1530 960,1520 985,1575 C1000,1600 1012,1600 1024,1572 C1050,1520 1100,1530 1122,1468 C1145,1420 1196,1388 1190,1330 C1205,1285 1232,1230 1210,1190 C1224,1150 1226,1110 1212,1075 C1200,1098 1180,1096 1150,1092 C1110,1085 1060,1070 1000,1092 C940,1070 890,1085 850,1092 C822,1096 802,1098 790,1075 Z';
  const hole = 'M905,1160 C940,1120 1060,1120 1095,1160 C1070,1215 930,1215 905,1160 Z';
  let s = path(out + ' ' + hole, '#4a2a17', `fill-rule="evenodd" stroke="${OL}" stroke-width="9" stroke-linejoin="round"`);
  for (let i = 0; i < 46; i++) {
    const a = (i * 137.5) % 360, u = ((i * 61) % 100) / 100, x = lerp(830, 1170, u), y0 = 1225 + ((i * 47) % 200) * (1 - Math.abs(u - .5) * 1.1);
    s += line(`M${n1(x)},${n1(y0)} q${n1((x - 1000) * .05 + 5 * sin(a))},28 ${n1((1000 - x) * .06)},${46 + i % 20}`, i % 3 ? '#6d4224' : '#33190d', 6);
  }
  for (let i = 0; i < 12; i++) s += line(`M${880 + i * 22},1112 q${(i - 5.5) * 3},14 ${(i - 5.5) * 7},${20 + (i % 3) * 5}`, '#6d4224', 5);
  return s;
})();
const PEN = 'M786,1035 C850,1085 930,1062 1000,1078 C1070,1062 1150,1085 1216,1035 C1246,1130 1232,1240 1204,1340 C1180,1440 1100,1560 1005,1598 C905,1560 822,1440 798,1340 C770,1240 756,1130 786,1035 Z';
const PENPTS = [[786, 1035], [1000, 1078], [1216, 1035], [1226, 1200], [1204, 1340], [1115, 1520], [1005, 1598], [890, 1520], [798, 1340], [776, 1200]];

function street(w, h, t) {   // sunlit wall and window
  const p = t * 14;
  return `<defs>${grad('stW', [[0, '#f6d48f'], [1, '#e2a95c']], 0)}${grad('stG', [[0, '#1d7f88'], [1, '#0e4a5c']])}${grad('stS', [[0, '#8fd3d8'], [1, '#4aa6b4']])}${rad('stF', '#fff3c9', .9)}</defs>` +
    rect(0, 0, w, h, 'url(#stW)') + G(`translate(${n1(-p)},0)`, path(`M${w * .62},-10 L${w * 1.3},-10 L${w * 1.3},${h + 10} L${w * .5},${h + 10}Z`, 'url(#stS)') +
      path(`M${w * .60},-10 L${w * .72},-10 L${w * .62},${h + 10} L${w * .47},${h + 10}Z`, '#c98a45') +
      path(`M${w * .78},-10 L${w * .97},-10 L${w * .93},${h * .5} L${w * .72},${h * .56}Z`, 'url(#stG)') + path(`M${w * .71},${h * .62} L${w * .925},${h * .56} L${w * .9},${h + 10} L${w * .65},${h + 10}Z`, 'url(#stG)') +
      line(`M${w * .2},-10 L${w * .12},${h + 10}`, '#d99b4f', 5) + line(`M0,${h * .3} L${w * .17},${h * .28}`, '#d99b4f', 5)) +
    path(`M0,0 L${w * .42},0 L${w * .1},${h} L0,${h}Z`, '#fff1c4', 'opacity=".28"') + circ(w * .3, h * .85, h * .3, 'url(#stF)', 'opacity=".55"');
}
const warm = (w, h, a = .22) => rect(0, 0, w, h, '#ff9a3c', 0, `opacity="${a}" style="mix-blend-mode:multiply"`);
const vig = (w, h, a = .35) => `<radialGradient id="vg${a * 100}" r=".75"><stop offset=".55" stop-opacity="0"/><stop offset="1" stop-opacity="${a}"/></radialGradient>` + rect(0, 0, w, h, `url(#vg${a * 100})`);

// ---------------------------------------------------------------- jacket back with a garbled logo
function jacketBack(w, h, t) {
  const cx = w / 2 + sin(t * 1.3) * 6;
  return `<defs>${grad('jbB', [[0, '#8fa3b5'], [1, '#c4ccd2']])}${grad('jbJ', [[0, '#c79a5b'], [1, '#946a35']])}</defs>` + rect(0, 0, w, h, 'url(#jbB)') +
    rect(w * .06, 0, 60, h, '#75889a') + rect(w * .86, 0, 44, h, '#75889a') + rect(0, h * .42, w, 16, '#75889a') +
    G(`translate(${n1(cx)},${n1(sin(t * 2) * 4)})`,
      ell(0, 20, 120, 150, '#b9b4ab', `stroke="${OL}" stroke-width="7"`) + [-80, -40, 0, 40, 80].map(i => line(`M${i},-60 q${i * .2},80 ${i * .1},170`, '#8f8a82', 7)).join('') +
      path('M-95,130 C-60,170 60,170 95,130 L120,200 L-120,200Z', '#8a622f', `stroke="${OL}" stroke-width="7"`) +
      path(`M-110,176 C-240,200 -360,235 -390,330 L-430,${h + 20} L430,${h + 20} L390,330 C360,235 240,200 110,176 C60,205 -60,205 -110,176Z`, 'url(#jbJ)', `stroke="${OL}" stroke-width="8"`) +
      line(`M-330,300 C-290,420 -290,560 -300,${h}`, '#7d5828', 7) + line(`M330,300 C290,420 290,560 300,${h}`, '#7d5828', 7) + line('M-300,268 C-100,310 100,310 300,268', '#7d5828', 6) +
      G('translate(0,425) rotate(-13)', path('M-92,40 L-34,-46 L2,4 L30,-30 L92,40Z', '#26180f') + circ(46, -56, 21, '#26180f') + path('M-34,-46 L-20,-24 L-34,-14 L-48,-26Z', '#c79a5b') +
        `<text x="0" y="92" text-anchor="middle" font-family="Bric" font-weight="800" font-size="52" letter-spacing="3" fill="#26180f">SUИPEKA</text>`));
}

// ---------------------------------------------------------------- sunset pier, optional photographer
function photographer(x, y, s, t, fill) {
  const c = fill || '#1c1d2b', o = fill ? '' : `stroke="#0b0b12" stroke-width="3"`;
  return G(`translate(${n1(x)},${n1(y)}) scale(${s}) rotate(${n1(sin(t * 1.7) * 1.2)},0,300)`,
    path('M-34,150 L-40,330 L-8,330 L0,190 L10,330 L42,330 L34,150Z', fill || '#14141f', o) + path('M-58,60 C-50,38 50,38 58,60 L66,215 C30,228 -30,228 -66,215Z', c, o) +
    line('M-50,72 L-62,34 L-22,6', c, 26) + line('M50,72 L58,30 L20,6', c, 26) + ell(0, -8, 30, 36, fill || '#d9a07a', o) + path('M-32,-16 C-34,-58 34,-58 32,-16Z', fill || '#2a2430', o) +
    rect(-31, -14, 62, 34, fill || '#0b0b12', 6) + circ(0, 3, 15, fill || '#33364a') + (fill ? '' : circ(-4, -1, 5, '#8fa6d8')));
}
function pier(w, h, t, { man = 1, manFill = '', who = 1, s = null, head = 'soft' } = {}) {
  const hz = h * .5, k = s || h / 1130;
  let wv = '';
  for (let i = 0; i < 16; i++) { const y = hz + 10 + i * i * 1.5 * h / 400, a = (i * 97) % 100 / 100; wv += line(`M${n1(w * (a * .5) + sin(t * 1.2 + i) * 14)},${n1(y)} q${30 + i * 4},-${3 + i * .4} ${60 + i * 9},0`, i % 2 ? '#ffd9a0' : '#7f8ba0', 2 + i * .25, 'opacity=".55"'); }
  let rail = '';
  for (let i = 0; i < 9; i++) { const u = i / 8, x = lerp(w * .7, w * 1.02, u * u), top = lerp(hz + 4, h * .6, u * u), bot = lerp(hz + 24, h * 1.02, u * u); rail += line(`M${n1(x)},${n1(top)} L${n1(x)},${n1(bot)}`, '#33272a', 3 + u * 7); }
  return `<defs>${grad('pS', [[0, '#7f9fb0'], [.45, '#f3cf8d'], [1, '#ffb765']])}${grad('pW', [[0, '#d9a56b'], [.35, '#6f7f92'], [1, '#34475c']])}${grad('pD', [[0, '#a8764c'], [1, '#5d3b2a']])}${rad('pU', '#fff0c0', 1)}</defs>` +
    rect(0, 0, w, hz + 2, 'url(#pS)') + circ(w * .2, hz * .8, h * .42, 'url(#pU)', 'opacity=".85"') + circ(w * .2, hz * .82, h * .055, '#fff6da') +
    path(`M${w * .58},${hz} C${w * .7},${hz * .8} ${w * .82},${hz * .86} ${w},${hz * .7} L${w},${hz + 4} L${w * .58},${hz + 4}Z`, '#8d6e5d') + rect(0, hz, w, h - hz, 'url(#pW)') + wv +
    path(`M${w * .7},${hz + 20} L${w * .82},${hz + 20} L${w * 1.2},${h} L${w * .56},${h}Z`, 'url(#pD)') +
    [0, 1, 2, 3, 4, 5].map(i => { const u = i / 5, y = lerp(hz + 30, h, u * u); return line(`M${n1(lerp(w * .7, w * .56, u * u))},${n1(y)} L${n1(w * 1.1)},${n1(y)}`, '#4a2f22', 1.5 + u * 2); }).join('') + rail +
    line(`M${w * .7},${hz + 4} Q${w * .84},${hz + 10} ${w * 1.02},${h * .6}`, '#33272a', 9) +
    (man ? photographer(w * .735, h * .43, h / 610, t, manFill) : '') + (who ? chr({ x: w * .4 + sin(t) * 5, y: h * .1 + sin(t * 1.9) * 2, s: k, head: (t % 2.3) > 2.18 ? 'blink' : head, shirt: 'cream', tilt: sin(t * 1.1) * 1.8 }) : '') + warm(w, h, .16) + vig(w, h, .3);
}
// hand-traced selection around the photographer, in his own coordinates
const MANPATH = 'M0,-66 C40,-62 46,-20 72,20 C78,50 66,70 72,110 L80,225 L54,232 L56,342 L-54,342 L-54,232 L-80,225 L-72,110 C-66,70 -78,50 -72,20 C-46,-20 -40,-62 0,-66Z';
const MANPTS = [[0, -66], [66, 8], [72, 110], [80, 225], [56, 342], [-54, 342], [-80, 225], [-72, 110], [-66, 8]];

// ---------------------------------------------------------------- the four "regenerated" clips
function tree(x, y, s, c1, c2) { return G(`translate(${n1(x)},${n1(y)}) scale(${s})`, path('M-14,0 L-10,-150 L10,-150 L14,0Z', '#6b4a33') + circ(0, -210, 90, c1) + circ(-60, -165, 62, c1) + circ(62, -170, 66, c2) + circ(20, -255, 58, c2)); }
function bike(w, h, t) {
  let s = `<defs>${grad('bkS', [[0, '#a9d8ee'], [1, '#e9f5e4']])}${grad('bkG', [[0, '#8fc457'], [1, '#4f8f35']])}</defs>` + rect(0, 0, w, h, 'url(#bkS)') + circ(w * .8, 90, 46, '#fff6cf');
  for (let i = 0; i < 9; i++) s += tree(((i * 190 - t * 60) % 1700 + 1700) % 1700 - 250, h * .62, .75, '#5da348', '#76bb55');
  s += rect(0, h * .6, w, h * .4, 'url(#bkG)');
  for (let i = 0; i < 5; i++) s += tree(((i * 420 - t * 190) % 2100 + 2100) % 2100 - 400, h * .72, 1.45, '#3f8a3c', '#59a546');
  s += rect(0, h * .8, w, h * .2, '#c9b28d') + line(`M0,${h * .8} L${w},${h * .8}`, '#a98f69', 6);
  for (let i = 0; i < 14; i++) s += rect(((i * 120 - t * 420) % 1680 + 1680) % 1680 - 200, h * .9 + (i % 3) * 14, 46, 6, '#a98f69', 3);
  const a = t * 7, wheel = x => circ(x, 0, 92, 'none', 'stroke="#222831" stroke-width="13"') + circ(x, 0, 78, 'none', 'stroke="#c7ced6" stroke-width="4"') + [0, 1, 2, 3, 4, 5].map(i => line(`M${x},0 L${n1(x + 80 * cos(a + i * PI / 3))},${n1(80 * sin(a + i * PI / 3))}`, '#c7ced6', 3)).join('');
  const leg = (ph, c) => { const px = 20 + 34 * cos(a * .6 + ph), py = 8 + 34 * sin(a * .6 + ph), [kx, ky] = knee(-52, -196, px, py - 12, 112, 112, -1); return line(`M-52,-196 L${n1(kx)},${n1(ky)} L${n1(px)},${n1(py - 14)}`, c, 42) + path(`M${n1(px - 22)},${n1(py - 16)} h34 q22,4 24,20 h-60Z`, '#f3f3f3', `stroke="${OL}" stroke-width="4"`); };
  s += G(`translate(${n1(w * .44)},${n1(h * .85 + sin(t * 9) * 2)}) scale(.93)`, leg(PI, '#25407a') + wheel(-150) + wheel(175) + line('M-150,0 L-60,-130 L110,-140 L20,8 L-150,0 M-60,-130 L20,8 M110,-140 L175,0 M104,-172 L110,-140', '#e2483d', 13) + line('M104,-172 l34,-14', '#222831', 12) + rect(-92, -150, 62, 18, '#222831', 9) +
    leg(0, '#3158a8') + path('M-88,-190 C-90,-270 -60,-330 -16,-346 C20,-346 34,-318 26,-290 L-14,-186Z', '#f6f1e6', `stroke="${OL}" stroke-width="6"`) + line('M4,-300 L64,-236 L132,-190', '#f6f1e6', 34) + circ(134, -190, 17, '#f5c49e', `stroke="${OL}" stroke-width="4"`) +
    small(6, -500, .205, 'smile'));
  return s + vig(w, h, .25);
}
function city(w, h, t) {
  let s = `<defs>${grad('ctS', [[0, '#cfe3ee'], [1, '#f7ead2']])}</defs>` + rect(0, 0, w, h, 'url(#ctS)');
  const cs = ['#b9795c', '#d9b48a', '#8c9aa8', '#c98f6b', '#a7b0a0'];
  for (let i = 0; i < 8; i++) {
    const x = ((i * 230 - t * 90) % 1840 + 1840) % 1840 - 300, bh = 330 + (i * 83) % 150; s += rect(x, h * .82 - bh, 222, bh, cs[i % 5]);
    for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) s += rect(x + 26 + c * 62, h * .82 - bh + 28 + r * 74, 40, 50, (i + r * c) % 4 ? '#e8f1f5' : '#ffe2a0', 3);
    s += rect(x, h * .82 - 78, 222, 78, '#3a3f4b') + rect(x - 4, h * .82 - 92, 230, 24, ['#d2493f', '#2f7d6b', '#e0a13a'][i % 3], 4);
  }
  s += rect(0, h * .82, w, h * .18, '#a9a49c'); for (let i = 0; i < 10; i++) s += line(`M${n1(((i * 160 - t * 260) % 1600 + 1600) % 1600 - 150)},${h * .82} l-60,${h * .18}`, '#8f8a82', 4);
  const a = t * 6, leg = (ph, c) => { const fx = 62 * cos(a + ph), fy = -8 - Math.max(0, sin(a + ph)) * 30, [kx, ky] = knee(0, -190, fx, fy, 98, 98, -1); return line(`M0,-190 L${n1(kx)},${n1(ky)} L${n1(fx)},${n1(fy)}`, c, 40) + path(`M${n1(fx - 20)},${n1(fy - 10)} h32 q24,6 26,22 h-58Z`, '#2a1f1b'); };
  s += G(`translate(${n1(w * .5)},${n1(h * .95 + Math.abs(sin(a)) * -8)})`, line(`M0,-330 L${n1(-50 * cos(a))},-220`, '#c58a2c', 34) + leg(PI, '#2c3550') + leg(0, '#3a4668') +
    path('M-58,-350 C-40,-372 40,-372 58,-350 L78,-130 C30,-112 -30,-112 -78,-130Z', '#e2a63d', `stroke="${OL}" stroke-width="6"`) + line('M4,-350 L2,-128', '#a87520', 5) + line(`M0,-325 L${n1(50 * cos(a))},-215`, '#efb650', 32) + circ(50 * cos(a), -205, 16, '#f5c49e') +
    small(0, -566, .24, 'soft'));
  return s + vig(w, h, .25);
}
function house(w, h, t) {
  const p = -t * 26;
  return `<defs>${grad('hsS', [[0, '#3f7fc0'], [1, '#d5e8f4']])}${grad('hsG', [[0, '#bfe0ee'], [1, '#6f9fb8']])}</defs>` + rect(0, 0, w, h, 'url(#hsS)') + ell(w * .3 + p * .3, 110, 120, 26, '#fff', 'opacity=".8"') + ell(w * .75 + p * .3, 70, 90, 20, '#fff', 'opacity=".7"') +
    G(`translate(${n1(p)},0)`, tree(60, h * .75, 1.5, '#3c7a3d', '#4f9447') + tree(w + 40, h * .74, 1.7, '#3c7a3d', '#4f9447') + rect(150, 250, 560, 220, '#e9e2d6') + rect(180, 280, 300, 190, 'url(#hsG)') + line('M280,280 V470 M380,280 V470', '#3a2f2a', 7) + rect(520, 300, 90, 170, '#8a5a38') +
      path('M330,120 L900,90 L900,140 L330,160Z', '#51392b') + rect(360, 158, 500, 130, '#a87145') + [0, 1, 2, 3, 4, 5, 6, 7].map(i => line(`M${375 + i * 26},160 V286`, '#8a5a38', 4)).join('') + rect(600, 172, 230, 100, 'url(#hsG)') + line('M715,172 V272', '#3a2f2a', 6) + path('M120,232 L740,210 L740,254 L120,262Z', '#51392b')) +
    rect(0, h * .75, w, h * .25, '#5f9f42') + path(`M${w * .5 + p},${h * .75} L${w * .62 + p},${h * .75} L${w * .9 + p * 2},${h} L${w * .3 + p * 2},${h}Z`, '#d8d0c2') + [0, 1, 2, 3, 4, 5, 6].map(i => circ(60 + i * 160 + p * 1.6, h * .84 + (i % 2) * 40, 50, i % 2 ? '#4a8a38' : '#73b44e')).join('') + vig(w, h, .25);
}
function car(w, h, t) {
  let s = `<defs>${grad('crS', [[0, '#2f2a5e'], [.6, '#e0637a'], [1, '#ffb46b']])}</defs>` + rect(0, 0, w, h, 'url(#crS)') + circ(w * .7, h * .52, 88, '#ffe0a3');
  for (let i = 0; i < 7; i++) s += path(`M${n1(((i * 260 - t * 40) % 1820 + 1820) % 1820 - 400)},${h * .66} l150,-${130 + (i * 53) % 90} l190,${130 + (i * 53) % 90}Z`, '#5a3a6a');
  s += rect(0, h * .66, w, h * .34, '#33304a'); for (let i = 0; i < 8; i++) s += rect(((i * 200 - t * 900) % 1600 + 1600) % 1600 - 250, h * .88, 110, 12, '#ffe0a3', 4);
  const wh = x => circ(x, 0, 52, '#15151f') + circ(x, 0, 28, '#cfd3dc') + [0, 1, 2, 3, 4].map(i => line(`M${x},0 L${n1(x + 26 * cos(t * 14 + i * 1.257))},${n1(26 * sin(t * 14 + i * 1.257))}`, '#6b7080', 5)).join('');
  return s + G(`translate(${n1(w * .48 + sin(t) * 16)},${n1(h * .82 + sin(t * 11) * 1.5)})`, ell(0, 52, 330, 16, '#000', 'opacity=".35"') + path('M-320,10 C-330,-60 -280,-84 -190,-92 C-130,-170 -40,-186 40,-180 C120,-172 160,-120 190,-90 C280,-82 330,-60 326,10Z', '#e8463c', `stroke="${OL}" stroke-width="7"`) +
    path('M-160,-94 C-116,-150 -60,-160 -16,-160 L-16,-94Z', '#cfe6f0') + path('M6,-160 C80,-160 120,-126 148,-94 L6,-94Z', '#cfe6f0') + small(52, -190, .098, 'smile') + rect(6, -94, 150, 12, '#e8463c') + line('M-300,-30 H310', '#a92a25', 6) + path('M290,-58 l34,8 l0,22 l-40,-4Z', '#fff1b8') + wh(-195) + wh(200)) + vig(w, h, .3);
}

// ---------------------------------------------------------------- walking cat
const CATS = {
  gray: ['#8b8f98', '#6b6f79', '#b9bcc4', '#9fd06a'], blue: ['#5f6f8c', '#47556f', '#8b9ab6', '#ffd15c'], siam: ['#efe2cc', '#6a4a3a', '#fbf4e6', '#5db4ee'], ginger: ['#e88b3a', '#c0651f', '#ffd9a6', '#6fbf6a'], black: ['#2d2c38', '#1c1b25', '#4a4858', '#ffd94a']
};
function cat(t, k, { walk = 1, line: ol = OL, lw = 7, fill = null } = {}) {
  const [c, d, l, eye] = fill || CATS[k], siam = k === 'siam', a = t * 5.2, S = `stroke="${ol}" stroke-width="${lw}" stroke-linejoin="round"`;
  const leg = (hx, ph, col, back) => {
    const fx = hx + (walk ? 62 * cos(a + ph) : (back ? -10 : 26)), fy = 560 - (walk ? Math.max(0, sin(a + ph)) * 46 : 0), [kx, ky] = knee(hx, 360, fx, fy, 108, 108, back ? 1 : -1);
    const p = `M${hx},340 L${n1(kx)},${n1(ky)} L${n1(fx)},${n1(fy)}`, paw = siam ? d : col;
    return line(p, ol, 60 + lw * 2) + ell(fx + 14, fy + 12, 44, 26, paw, S) + line(p, col, 60) + (siam ? line(`M${n1(lerp(kx, fx, .45))},${n1(lerp(ky, fy, .45))} L${n1(fx)},${n1(fy)}`, d, 58) : '');
  };
  const sw = sin(t * 2.6) * 34, tail = `M250,275 C150,270 ${n1(118 + sw * .3)},190 ${n1(128 + sw)},70`;
  const far = siam ? '#d8c8ae' : d, hb = sin(a * 2) * 5;
  return line(tail, ol, 66 + lw * 2) + line(tail, siam ? d : c, 66) + (k === 'ginger' ? line(tail, d, 66, 'stroke-dasharray="16 44"') : '') + leg(300, PI, far, 1) + leg(610, 0, far, 0) +
    G(`translate(0,${n1(hb * .6)})`, path('M218,300 C214,205 330,196 430,212 C540,226 610,180 676,222 C722,270 706,372 650,408 C560,446 330,446 262,420 C216,396 214,350 218,300Z', c, S) + path('M300,424 C400,440 560,440 648,404 C600,384 380,392 300,424Z', l) +
      (k === 'ginger' || k === 'gray' ? [330, 400, 470, 540].map((x, i) => line(`M${x},${212 + i % 2 * 6} q14,50 -4,104`, d, 20)).join('') : '')) +
    leg(268, 0, c, 1) + leg(640, PI, c, 0) +
    G(`translate(0,${n1(hb)}) rotate(${n1(sin(t * 1.8) * 3)},700,230)`, path('M640,250 C640,330 700,370 742,330 L770,240Z', l) + path('M664,110 L668,14 L742,72Z M784,70 L850,10 L862,112Z', siam ? d : c, S) + path('M682,90 L684,48 L718,74Z M806,72 L836,44 L842,92Z', '#e7a59c') +
      path('M650,170 C650,86 710,58 766,58 C824,58 880,92 878,172 C876,240 824,270 764,270 C704,270 650,240 650,170Z', c, S) + (siam ? ell(775, 190, 74, 64, d, 'opacity=".85"') : ell(780, 212, 58, 42, l)) +
      ((t % 2.7) > 2.55 ? line('M706,166 q22,14 44,0 M802,166 q22,14 44,0', ol, 7) : [728, 824].map(x => ell(x, 160, 23, 26, eye, `stroke="${ol}" stroke-width="5"`) + ell(x + 3, 162, 9, 20, '#15131c') + circ(x - 4, 151, 5, '#fff')).join('')) +
      path('M764,196 h28 l-14,17Z', '#e0776f', `stroke="${ol}" stroke-width="4"`) + line('M778,213 q-2,16 -20,16 M778,213 q2,16 20,16', ol, 5) + line('M716,206 l-64,-10 M718,220 l-64,8 M840,206 l64,-10 M838,220 l64,8', '#fff', 4, 'opacity=".9"'));
}
const ROOMS = { gray: ['#e7a75a', '#fff0c4', '#b9672c', '#8a4a20'], blue: ['#c5d3dc', '#f3fbff', '#8f7a68', '#6d5b4d'], siam: ['#e9ded0', '#ffffff', '#b98a5e', '#93683f'], ginger: ['#8fb7a6', '#e9fff4', '#a8784f', '#80573a'] };
function catRoom(w, h, t, k) {
  const [wall, win, fl, fd] = ROOMS[k], p = t * 120, X = x => ((x - p) % 1500 + 1500) % 1500 - 380;
  let s = rect(0, 0, w, h, wall) + rect(X(100), 90, 300, 380, win, 8, `stroke="#fff" stroke-width="18"`) + line(`M${n1(X(100) + 150)},90 v380 M${n1(X(100))},280 h300`, '#fff', 12) + rect(X(640), 130, 190, 240, '#fff', 4, `stroke="#4b3a30" stroke-width="14"`) + circ(X(640) + 95, 235, 52, '#e0776f') + rect(X(640) + 50, 300, 90, 14, '#4b3a30') +
    rect(X(980), 380, 420, 270, '#f1ebe0', 40) + rect(X(980) + 20, 330, 380, 150, '#e2d9ca', 40) + rect(0, 650, w, h - 650, fl) + rect(0, 636, w, 20, '#fff', 0, 'opacity=".75"');
  for (let i = 0; i < 6; i++) s += line(`M0,${690 + i * i * 13} H${w}`, fd, 3 + i);
  for (let i = 0; i < 12; i++) { const x = ((i * 190 - p * 1.25) % 2280 + 2280) % 2280 - 500; s += line(`M${n1(x)},${690 + (i % 4) * 60} l-26,60`, fd, 4); }
  return s + ell(w / 2 + 10, 905, 360, 34, '#000', 'opacity=".28"') + path(`M${X(100)},470 L${n1(X(100) + 300)},470 L${n1(X(100) + 560)},${h} L${n1(X(100) + 120)},${h}Z`, '#fff', 'opacity=".12"') + G('translate(-34,270) scale(1.06)', cat(t, k)) + vig(w, h, .28);
}

// ---------------------------------------------------------------- astronaut legs, two worlds, same motion
function legs(w, h, t, mars) {
  const c = mars ? { s0: '#d9a06a', s1: '#c06a3c', g: '#a9502a', gd: '#7e371b', hill: '#8a4326', suit: '#d8b494', sd: '#a37a5a', boot: '#8a6048' } : { s0: '#7fb2dc', s1: '#dcebf5', g: '#eef5fb', gd: '#c4d7e6', hill: '#8fb4d2', suit: '#ee6a24', sd: '#b84610', boot: '#33363f' };
  const id = mars ? 'M' : 'I', p = t * 260, a = t * 4.6;
  let s = `<defs>${grad('lg' + id, [[0, c.s0], [1, c.s1]])}</defs>` + rect(0, 0, w, h, `url(#lg${id})`);
  for (let i = 0; i < 6; i++) { const x = ((i * 330 - p * .25) % 1980 + 1980) % 1980 - 500; s += path(mars ? `M${n1(x)},${h * .62} q80,-110 170,-96 q120,-20 210,96Z` : `M${n1(x)},${h * .62} l90,-120 l50,36 l70,-70 l130,154Z`, c.hill); }
  s += rect(0, h * .6, w, h * .4, c.g); for (let i = 0; i < 16; i++) { const x = ((i * 137 - p) % 2192 + 2192) % 2192 - 400, y = h * .66 + (i * 31) % 120; s += ell(x, y, 26 + (i * 7) % 26, 7, c.gd); }
  const leg = (ph, f, o) => { const hx = w * .46, hy = -78, fx = hx + 175 * cos(a + ph), fy = h * .83 - Math.max(0, sin(a + ph)) * 70, tl = Math.max(0, sin(a + ph)) * 22, [kx, ky] = knee(hx, hy, fx, fy - 30, 212, 212, -1);
    return line(`M${hx},${hy} L${n1(kx)},${n1(ky)} L${n1(fx)},${n1(fy - 30)}`, OL, 122) + line(`M${hx},${hy} L${n1(kx)},${n1(ky)} L${n1(fx)},${n1(fy - 30)}`, f, 108) + circ(kx, ky, 40, o, 'opacity=".7"') + line(`M${n1(kx - 34)},${n1(ky + 46)} l70,6`, o, 9) +
      G(`translate(${n1(fx)},${n1(fy)}) rotate(${n1(tl)})`, path('M-60,-62 h112 v28 c40,6 70,24 72,62 h-190Z', c.boot, `stroke="${OL}" stroke-width="8" stroke-linejoin="round"`) + rect(-70, 18, 200, 20, OL, 8) + line('M-54,-40 h100', '#ffffff', 6, 'opacity=".35"')); };
  s += ell(w * .48, h * .9, 260, 16, '#000', 'opacity=".25"') + leg(PI, c.sd, c.suit) + leg(0, c.suit, c.sd);
  for (let i = 0; i < 22; i++) { const u = (t * .8 + i * .137) % 1, x = (w * 1.1 - ((i * 211 + t * 330) % (w * 1.2))); s += circ(x, h * (.5 + .5 * ((i * 37) % 100) / 100) - u * 60, 3 + i % 4, mars ? '#e9a271' : '#fff', `opacity="${n1(.8 * (1 - u))}"`); }
  return s + vig(w, h, .3);
}

// ---------------------------------------------------------------- flamenco stage
function guitarist(t, robot) {
  const st = sin(t * 13) * 12, sk = robot ? '#b9c4d3' : '#f0b98f', cloth = robot ? '#7d8aa0' : '#f4f1ea', S = `stroke="${OL}" stroke-width="5" stroke-linejoin="round"`;
  return line('M-52,0 V-92 M52,0 V-92 M-52,-92 H52', '#6b3f22', 13) + line('M-52,-92 L-60,-190', '#6b3f22', 13) + line('M-10,-104 L62,-98 L66,-8', robot ? '#5f6b80' : '#22222c', 34) + path('M46,-14 h40 q14,4 14,18 h-56Z', '#15151d') +
    path('M-46,-96 C-54,-190 -40,-226 0,-230 C42,-226 50,-190 44,-96Z', cloth, S) + (robot ? circ(0, -196, 9, '#36e0ff') + rect(-26, -180, 52, 8, '#5f6b80') : '') +
    (robot ? line('M0,-292 V-318', '#5f6b80', 6) + circ(0, -322, 9, '#ff5a4e') + rect(-36, -294, 72, 60, sk, 14, S) + rect(-26, -278, 52, 24, '#141a26', 10) + circ(-12, -266, 6, '#36e0ff') + circ(12, -266, 6, '#36e0ff') : ell(0, -262, 30, 35, sk, S) + path('M-32,-262 C-40,-312 40,-312 32,-262 C20,-284 -18,-284 -32,-262Z', '#2a1a14') + line('M-10,-258 h.1 M12,-258 h.1', OL, 7) + line('M-8,-242 q9,7 18,0', OL, 4)) +
    G('translate(6,-136) rotate(-14)', ell(-22, 0, 46, 38, '#d88a35', S) + ell(26, 0, 34, 29, '#d88a35', S) + circ(6, 0, 12, '#3a1f10') + rect(48, -7, 112, 14, '#5a3218', 3) + rect(156, -12, 28, 24, '#3a1f10', 4)) +
    line(`M-38,-204 L-62,-146 L${n1(-4 + st * .3)},${n1(-134 + st)}`, cloth, 22) + circ(-2 + st * .3, -132 + st, 12, sk) + line('M38,-204 L92,-150 L118,-168', cloth, 22) + circ(118, -170, 12, sk);
}
function dancer(t, c1, c2, c3) {
  const sw = sin(t * 3.2), f = i => sin(t * 5 + i * 1.3) * 9, S = `stroke="${OL}" stroke-width="5" stroke-linejoin="round"`;
  let s = path(`M-26,-250 C-60,-160 ${n1(-120 + sw * 20)},-80 ${n1(-150 + sw * 26)},${n1(-10 + f(0))} Q${n1(-100 + sw * 20)},${n1(22 + f(1))} ${n1(-60 + sw * 20)},${n1(2 + f(2))} Q${n1(-10)},${n1(26 + f(3))} ${n1(40 + sw * 20)},${n1(2 + f(4))} Q${n1(100 + sw * 20)},${n1(24 + f(5))} ${n1(156 + sw * 26)},${n1(-12 + f(6))} C${n1(120 + sw * 20)},-90 56,-170 26,-250Z`, c1, S);
  for (let r = 0; r < 3; r++) { const y = -46 - r * 50, ww = 130 - r * 26; let d = `M${n1(-ww + sw * 20)},${y}`; for (let i = 0; i < 6; i++) d += ` q${n1(ww / 6)},${n1(24 + f(i + r) * .6)} ${n1(ww / 3)},0`; s += line(d, c2, 13); }
  return s + path('M-28,-246 C-40,-300 -34,-340 -20,-352 L22,-352 C36,-340 40,-300 28,-246Z', c1, S) + line(`M-22,-342 C-60,-380 -62,-430 ${n1(-20 + sw * 8)},-470`, '#f0b98f', 17) + line(`M22,-340 C74,-320 86,-280 ${n1(50 + sw * 6)},-256`, '#f0b98f', 17) + rect(-9, -372, 18, 26, '#f0b98f') +
    G(`rotate(${n1(sw * 7)},0,-370)`, circ(22, -424, 20, '#1d1213') + ell(0, -396, 26, 31, '#f0b98f', S) + path('M-28,-396 C-34,-442 32,-442 28,-394 C18,-418 -12,-420 -28,-396Z', '#1d1213') + line('M-10,-394 q5,4 9,0 M6,-394 q5,4 9,0', OL, 4) + line('M-4,-380 q6,5 12,0', '#b3202a', 5) + circ(30, -442, 11, c3)) + line(`M-18,-300 q20,10 38,0`, c2, 7);
}
function stage(w, h, t, robot, yellow) {
  let s = `<defs>${grad('sgW', [[0, '#8d6f56'], [.5, '#e3c9a4'], [1, '#8d6f56']], 0)}${grad('sgF', [[0, '#c88f52'], [1, '#6d4324']])}${grad('sgL', [[0, '#fff2c9', .65], [1, '#fff2c9', 0]])}</defs>` + rect(0, 0, w, h * .74, 'url(#sgW)');
  for (let r = 0; r < 9; r++) for (let c = 0; c < 11; c++) if ((r * 7 + c * 5) % 3) s += rect(c * 96 + (r % 2) * 48 - 40, 30 + r * 42, 88, 34, '#6b4a33', 4, 'opacity=".13"');
  s += rect(0, h * .74, w, h * .26, 'url(#sgF)') + rect(0, 0, w, 34, '#17110f') + rect(0, 0, 60, h, '#17110f', 0, 'opacity=".55"') + rect(w - 60, 0, 60, h, '#17110f', 0, 'opacity=".55"');
  for (const x of [.16, .5, .84]) s += path(`M${w * x - 24},34 L${w * x + 24},34 L${w * x + 170},${h} L${w * x - 170},${h}Z`, 'url(#sgL)', `opacity="${n1(.55 + .15 * sin(t * 3 + x * 9))}"`) + rect(w * x - 24, 20, 48, 24, '#fff6da', 8);
  return s + ell(w * .3, h * .9, 110, 14, '#000', 'opacity=".3"') + ell(w * .64, h * .92, 170, 18, '#000', 'opacity=".3"') + G(`translate(${w * .29},${h * .89})`, guitarist(t, robot)) + G(`translate(${w * .64},${h * .92})`, yellow ? dancer(t, '#f2a81d', '#ffd766', '#e2483d') : dancer(t, '#23212c', '#4a4658', '#e2483d')) + vig(w, h, .4);
}

// ---------------------------------------------------------------- fisherman: sunny / stormy
function lake(w, h, t, storm) {
  const id = storm ? 'S' : 'D', hz = h * .42, c = storm ? { a: '#0d1424', b: '#2b3a52', w0: '#22324a', w1: '#0b1322', reed: '#1d2a2c', far: '#141e30' } : { a: '#6db7e8', b: '#fdeec4', w0: '#8ecbe6', w1: '#3c86b0', reed: '#7f8f3b', far: '#6f9f7f' };
  const flash = storm && ((t * 1.0) % 1.15) < .09 ? 1 : 0;
  let s = `<defs>${grad('lkS' + id, [[0, c.a], [1, c.b]])}${grad('lkW' + id, [[0, c.w0], [1, c.w1]])}</defs>` + rect(0, 0, w, hz, `url(#lkS${id})`);
  if (storm) { for (let i = 0; i < 7; i++) s += ell(((i * 190 + t * 40) % 1300) - 100, 60 + (i % 3) * 46, 190, 62, i % 2 ? '#1a2438' : '#253049'); if (flash) s += line(`M${w * .72},70 l-46,110 l52,-8 l-60,150`, '#fdf6c0', 11); }
  else s += circ(w * .78, 130, 62, '#fff3b0') + circ(w * .78, 130, 110, '#fff3b0', 'opacity=".3"') + ell(w * .25 + t * 12, 110, 120, 30, '#fff', 'opacity=".85"') + ell(w * .36 + t * 12, 88, 80, 30, '#fff', 'opacity=".85"');
  s += path(`M0,${hz} C${w * .2},${hz - 70} ${w * .4},${hz - 20} ${w * .55},${hz - 50} C${w * .75},${hz - 90} ${w * .9},${hz - 30} ${w},${hz - 60} V${hz + 4} H0Z`, c.far) + rect(0, hz, w, h - hz, `url(#lkW${id})`);
  for (let i = 0; i < 20; i++) { const y = hz + 14 + i * i * 1.35; s += line(`M${n1((i * 173) % w - 60 + sin(t * (storm ? 4 : 1.4) + i) * 18)},${n1(y)} q${40 + i * 3},-${storm ? 10 : 4} ${80 + i * 8},0`, storm ? '#4d6384' : '#fff', 3 + i * .15, 'opacity=".5"'); }
  for (let i = 0; i < 24; i++) { const x = (i < 12 ? i * 16 - 10 : w - (i - 12) * 16 + 10), b = sin(t * (storm ? 5 : 1.5) + i) * (storm ? 24 : 7); s += line(`M${x},${h} Q${x},${h - 160} ${n1(x + b)},${h - 230 - (i * 37) % 120}`, c.reed, 9); }
  const bob = sin(t * 2) * (storm ? 12 : 4);
  s += line(`M${w * .62},${h * .62} L${w * .86},${h * .2}`, '#4a2f1c', 9) + line(`M${w * .86},${h * .2} Q${w * .93},${h * .4} ${w * .9},${n1(h * .56 + bob)}`, '#fff', 2.5) + ell(w * .9, h * .565 + bob, 11, 15, '#e8463c') + ell(w * .9, h * .578 + bob, 30, 5, '#fff', 'opacity=".5"');
  const coat = storm ? '#e0b32c' : '#6f8250', cd = storm ? '#a37c14' : '#4d5c36';
  s += rect(w * .24, h * .9, w * .42, 34, '#6b4a33', 6) + G(`translate(${w * .45},${h})`, line('M-190,-10 L-150,-190 M190,-10 L150,-190', '#3a4250', 16) + rect(-168, -210, 336, 170, storm ? '#1f3a55' : '#2f6d9e', 20, `stroke="${OL}" stroke-width="7"`) +
    path('M-150,-120 C-170,-300 -110,-370 -50,-384 L50,-384 C110,-370 170,-300 150,-120Z', coat, `stroke="${OL}" stroke-width="8"`) + line('M0,-376 V-130', cd, 7) + line('M118,-320 C170,-270 180,-240 172,-214 L160,-370', coat, 46) + circ(160, -384, 25, '#f5c49e', `stroke="${OL}" stroke-width="6"`) +
    ell(0, -430, 74, 78, '#c9c5bd', `stroke="${OL}" stroke-width="7"`) + [-44, -16, 14, 42].map(x => line(`M${x},-420 q4,26 -2,50`, '#9a958c', 7)).join('') + ell(0, -462, 142, 32, storm ? '#c99a1f' : '#d9bd7a', `stroke="${OL}" stroke-width="7"`) + path('M-76,-470 C-74,-560 74,-560 76,-470Z', storm ? '#e0b32c' : '#ecd394', `stroke="${OL}" stroke-width="7"`) + path('M-77,-478 C-40,-462 40,-462 77,-478 L76,-498 C40,-482 -40,-482 -76,-498Z', '#8a3b2c'));
  if (storm) { s += rect(0, 0, w, h, '#0a1226', 0, `opacity="${flash ? 0 : .34}"`); for (let i = 0; i < 70; i++) { const u = (t * 1.9 + i * .0143 * 7) % 1, x = (i * 149) % (w + 200) - u * 90; s += line(`M${n1(x)},${n1(u * (h + 120) - 80 + (i * 53) % 90)} l-14,62`, '#c4dcf5', 3.5, 'opacity=".6"'); } if (flash) s += rect(0, 0, w, h, '#fff', 0, 'opacity=".22"'); }
  return s + vig(w, h, .3);
}

// ---------------------------------------------------------------- cat on the sofa in changing styles
function sofaCat(w, h, t, mode) {
  const M = { real: { bg: '#51727a', win: '#dff0f2', sofa: '#e6dccb', sd: '#c8bba6' }, neon: { bg: '#120a2a', win: '#2b1460', sofa: '#1f1245', sd: '#ff3fb4' }, glow: { bg: '#04110d', win: '#07251a', sofa: '#0b2a1c', sd: '#1f7a45' }, comic: { bg: '#ffd23f', win: '#ffffff', sofa: '#ee4266', sd: '#8f1d3a' } }[mode];
  const o = { real: { walk: 0 }, neon: { walk: 0, line: '#29e7ff', lw: 9, fill: ['#26134f', '#3a1a78', '#3d2080', '#ff3fb4'] }, glow: { walk: 0, line: '#43ff8b', lw: 9, fill: ['#0c3b22', '#08261a', '#13562f', '#d9ff5c'] }, comic: { walk: 0, line: '#111', lw: 12, fill: ['#3bceac', '#0b8f73', '#d5fff3', '#ffd23f'] } }[mode];
  let s = rect(0, 0, w, h, M.bg);
  if (mode === 'comic') for (let i = 0; i < 150; i++) s += circ((i % 25) * 42 + (Math.floor(i / 25) % 2) * 21, Math.floor(i / 25) * 44 + 20, 8, '#ff9f1c', 'opacity=".55"');
  s += rect(60, 40, 210, 250, M.win, 8, `stroke="${mode === 'neon' ? '#ff3fb4' : mode === 'glow' ? '#1f7a45' : mode === 'comic' ? '#111' : '#fff'}" stroke-width="12"`) + rect(760, 60, 130, 160, M.win, 4, `stroke="${M.sd}" stroke-width="10"`);
  s += path(`M-20,${h + 20} V${h * .82} C120,${h * .72} 260,${h * .70} 420,${h * .72} C640,${h * .66} 820,${h * .64} ${w + 20},${h * .7} V${h + 20}Z`, M.sofa, `stroke="${M.sd}" stroke-width="10"`) + line(`M300,${h * .8} C480,${h * .76} 700,${h * .74} ${w},${h * .8}`, M.sd, 7, 'opacity=".7"');
  const g = G(`translate(${n1(190 + sin(t * 1.3) * 8)},${n1(8 + Math.abs(sin(t * 3)) * -8)}) scale(.69)`, cat(t, 'gray', o));
  return s + (mode === 'neon' || mode === 'glow' ? `<g filter="url(#glow)">${g}</g>` : g) + vig(w, h, mode === 'comic' ? .12 : .35);
}
