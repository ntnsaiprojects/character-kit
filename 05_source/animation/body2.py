"""Vector body v2: shirt torso with shoulder caps, continuous bendy sleeves, detailed cartoon hands."""
import math
import numpy as np

SHIRT = '#29292b'
SHIRT_OL = '#0e0e11'
SHIRT_HL = '#47474d'
SHIRT_SH = '#1d1d20'
SKIN = '#f5c49e'
SKIN_SH = '#e8ad89'
SKIN_LINE = '#c27a5c'
SKIN_OL = '#3e2019'
NAIL = '#fde3d0'
NAIL_OL = '#d9967a'

OW = 9       # shirt outline width
HOW = 7.5    # visible hand outline width

SH_L = np.array([566.0, 1592.0])
SH_R = np.array([1434.0, 1592.0])
LU, LF = 335.0, 300.0
W_SH, W_EL, W_WR = 108.0, 88.0, 68.0   # sleeve half-widths
HAND_SCALE = 1.5


def f(x):
    return f'{x:.1f}'


def P(pts):
    return ' '.join(f'{f(x)},{f(y)}' for x, y in pts)


def smooth_path(pts, closed=True, tension=0.5):
    """Catmull-Rom -> cubic bezier SVG path."""
    pts = [np.array(p, float) for p in pts]
    n = len(pts)
    if n < 3:
        return 'M ' + ' L '.join(f'{f(p[0])},{f(p[1])}' for p in pts)
    d = f'M {f(pts[0][0])},{f(pts[0][1])} '
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[0]
        p1 = pts[i]; p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else pts[-1]
        c1 = p1 + (p2 - p0) * tension / 3
        c2 = p2 - (p3 - p1) * tension / 3
        d += f'C {f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])} '
    return d + ('Z' if closed else '')


# ------------------------------------------------------------------ torso
def torso_svg():
    o = OW / 2
    path = (f'M 812,{1372+o} L 775,{1390+o} L 553,{1478+o} '
            f'C 528,1500 560,1600 586,1700 L 628,2460 L 1372,2460 L 1414,1700 '
            f'C 1440,1600 1472,1500 1447,{1471+o} L 1250,{1383+o} L 1190,{1362+o} L 1000,1330 Z')
    s = [f'<path d="{path}" fill="{SHIRT}" stroke="{SHIRT_OL}" stroke-width="{OW}" stroke-linejoin="round"/>']

    def band(p0, p1, off0=6, off1=19):
        p0 = np.array(p0); p1 = np.array(p1)
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        n = np.array([-d[1], d[0]])
        if n[1] < 0: n = -n
        return f'<polygon points="{P([p0 + n*off0, p1 + n*off0, p1 + n*off1, p0 + n*off1])}" fill="{SHIRT_HL}"/>'
    s.append(band((790, 1384), (566, 1472)))
    s.append(band((1236, 1378), (1434, 1464)))
    s.append(f'<path d="M 977,1600 C 975,1800 979,2100 980,2460" fill="none" stroke="{SHIRT_OL}" stroke-width="7"/>')
    for by in (1835, 2055, 2275):
        s.append(f'<circle cx="1008" cy="{by}" r="12" fill="#2d2d30" stroke="{SHIRT_OL}" stroke-width="5"/>')
    # chest/side folds
    s.append(f'<path d="M 660,1820 C 690,1900 700,2000 712,2120" fill="none" stroke="{SHIRT_SH}" stroke-width="12" stroke-linecap="round"/>')
    s.append(f'<path d="M 1340,1820 C 1310,1900 1300,2000 1288,2120" fill="none" stroke="{SHIRT_SH}" stroke-width="12" stroke-linecap="round"/>')
    s.append(f'<path d="M 760,1700 C 800,1760 840,1790 880,1800" fill="none" stroke="{SHIRT_SH}" stroke-width="9" stroke-linecap="round"/>')
    s.append(f'<path d="M 1240,1700 C 1200,1760 1160,1790 1120,1800" fill="none" stroke="{SHIRT_SH}" stroke-width="9" stroke-linecap="round"/>')
    return '\n'.join(s)


def shoulder_cap(S, side):
    """Shirt shoulder covering the top of the sleeve, with outline only on its outer contour."""
    r = W_SH + 6
    out = [f'<circle cx="{f(S[0])}" cy="{f(S[1])}" r="{f(r)}" fill="{SHIRT}"/>']
    if side == 'L':
        a0, a1 = math.radians(-96), math.radians(-205)
    else:
        a0, a1 = math.radians(-84), math.radians(25)
    pts = [S + r * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(a0, a1, 30)]
    out.append(f'<polyline points="{P(pts)}" fill="none" stroke="{SHIRT_OL}" stroke-width="{OW}" stroke-linecap="round"/>')
    # highlight along the top of the shoulder
    pts2 = [S + (r - 13) * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(a0 + (0.05 if side == 'R' else -0.05), (a0 + a1) / 2, 20)]
    out.append(f'<polyline points="{P(pts2)}" fill="none" stroke="{SHIRT_HL}" stroke-width="12" stroke-linecap="round"/>')
    # shoulder seam
    sa = [S + (r - 2) * np.array([math.cos(a), math.sin(a)]) for a in np.linspace((a0 + a1) / 2 - 0.9, (a0 + a1) / 2 + 0.9, 3)]
    return '\n'.join(out)


# ------------------------------------------------------------------ IK + sleeve
def ik(S, W, bend=0):
    S = np.array(S, float); W = np.array(W, float)
    D = np.linalg.norm(W - S)
    D = min(max(D, abs(LU - LF) + 1), LU + LF - 0.5)
    u = (W - S) / max(np.linalg.norm(W - S), 1e-6)
    a = math.acos((LU ** 2 + D ** 2 - LF ** 2) / (2 * LU * D))
    cands = []
    for sg in (1, -1):
        c, s_ = math.cos(a * sg), math.sin(a * sg)
        cands.append(S + LU * np.array([u[0] * c - u[1] * s_, u[0] * s_ + u[1] * c]))
    outward = -1 if S[0] < 1000 else 1
    if bend == 0:
        e = max(cands, key=lambda p: (p[0] - S[0]) * outward * 0.35 + (p[1] - S[1]))
    else:
        e = cands[0] if bend > 0 else cands[1]
    return e, S + u * D


def _norm(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def sleeve(S, E, W):
    """Continuous sleeve outline from shoulder S through elbow E to wrist W (flat at wrist)."""
    k = min(70, 0.3 * np.linalg.norm(E - S), 0.3 * np.linalg.norm(W - E))
    Pa = E + _norm(S - E) * k; Pb = E + _norm(W - E) * k
    pts = []
    for t in np.linspace(0, 1, 14): pts.append(S + (Pa - S) * t)
    for t in np.linspace(0, 1, 10)[1:]:
        pts.append((1 - t) ** 2 * Pa + 2 * (1 - t) * t * E + t * t * Pb)
    for t in np.linspace(0, 1, 14)[1:]: pts.append(Pb + (W - Pb) * t)
    pts = np.array(pts)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    Lup = np.linalg.norm(Pa - S) + k * 0.5
    tot = seg[-1]
    widths = np.interp(seg, [0, Lup * 0.5, Lup, tot - 40, tot], [W_SH, W_SH * 0.93, W_EL, W_WR + 2, W_WR])
    tang = np.gradient(pts, axis=0)
    tang = np.array([_norm(t) for t in tang])
    nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    left = pts + nrm * widths[:, None]; right = pts - nrm * widths[:, None]
    # round cap at the shoulder
    d0 = tang[0]; ang0 = math.atan2(nrm[0][1], nrm[0][0])
    cap = [pts[0] + W_SH * np.array([math.cos(ang0 + t), math.sin(ang0 + t)]) for t in np.linspace(0, math.pi, 16)]
    poly = list(left) + list(right[::-1]) + cap[::-1] if False else list(left) + list(right[::-1]) + [pts[0] - nrm[0] * W_SH + (-d0) * 0] + cap[::-1][1:]
    return poly, pts, nrm, widths, tang


def arm_parts(S, W, side, bend=0):
    E, Wr = ik(S, W, bend)
    poly, pts, nrm, widths, tang = sleeve(S, E, Wr)
    body = f'<polygon points="{P(poly)}" fill="{SHIRT}" stroke="{SHIRT_OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
    # outer rim highlight (side facing away from the body)
    outward = -1 if side == 'L' else 1
    sgn = 1 if np.mean(nrm[:, 0]) * outward > 0 else -1
    n = len(pts)
    rim = pts[2:n - 6] + nrm[2:n - 6] * (widths[2:n - 6, None] - 16) * sgn
    deco = [f'<polyline points="{P(rim)}" fill="none" stroke="{SHIRT_HL}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>']
    # elbow wrinkles on the inner side of the bend, scaled with how bent the arm is
    v1 = _norm(E - S); v2 = _norm(Wr - E)
    bendang = math.degrees(math.acos(max(-1, min(1, float(np.dot(v1, v2))))))
    cross = v1[0] * v2[1] - v1[1] * v2[0]
    inner = np.array([-v1[1], v1[0]]) * (1 if cross > 0 else -1)
    if bendang > 35:
        L = min(1.0, (bendang - 35) / 60)
        c = E + inner * (W_EL * 0.55)
        for k_, ln in ((0, 30), (1, 20)):
            p0 = c - v1 * (22 + 20 * k_) + inner * 2
            p1 = p0 - inner * ln * L * 1.0 + v1 * 6
            ctrl = (p0 + p1) / 2 - v1 * 8
            deco.append(f'<path d="M {f(p0[0])},{f(p0[1])} Q {f(ctrl[0])},{f(ctrl[1])} {f(p1[0])},{f(p1[1])}" fill="none" stroke="{SHIRT_SH}" stroke-width="7" stroke-linecap="round"/>')
    # cuff
    d = v2; nn = np.array([-d[1], d[0]])
    c0 = Wr - d * 50
    cuff = [c0 + nn * (W_WR + 6), Wr + nn * (W_WR + 5), Wr - nn * (W_WR + 5), c0 - nn * (W_WR + 6)]
    cuff_s = (f'<polygon points="{P(cuff)}" fill="{SHIRT}" stroke="{SHIRT_OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
              f'<circle cx="{f((c0 + d*25 + nn*(W_WR-16)*(-sgn))[0])}" cy="{f((c0 + d*25 + nn*(W_WR-16)*(-sgn))[1])}" r="7" fill="#2f2f33" stroke="{SHIRT_OL}" stroke-width="3"/>')
    return body + '\n'.join(deco), cuff_s, E, Wr, d


# ------------------------------------------------------------------ hands
def limb(cpts, w0, w1, n=18, round_tip=True):
    """Tapered limb polygon along a smooth centerline (quadratic through 3 points)."""
    a, b, c = [np.array(p, float) for p in cpts]
    ts = np.linspace(0, 1, n)
    pts = np.array([(1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for t in ts])
    tang = np.gradient(pts, axis=0); tang = np.array([_norm(t) for t in tang])
    nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    ws = np.linspace(w0, w1, n) / 2
    L = pts + nrm * ws[:, None]; R = pts - nrm * ws[:, None]
    tip = []
    if round_tip:
        ang = math.atan2(nrm[-1][1], nrm[-1][0])
        tip = [pts[-1] + ws[-1] * np.array([math.cos(ang - t), math.sin(ang - t)]) for t in np.linspace(0, math.pi, 12)]
    return list(L) + tip + list(R[::-1]), pts, nrm, ws


def seg_point(pts, frac):
    i = frac * (len(pts) - 1); i0 = int(i); i1 = min(i0 + 1, len(pts) - 1); t = i - i0
    return pts[i0] * (1 - t) + pts[i1] * t


def _sil(polys):
    ol = ''.join(f'<polygon points="{P(p)}" fill="{SKIN_OL}" stroke="{SKIN_OL}" stroke-width="{2*HOW}" stroke-linejoin="round"/>' for p in polys)
    fl = ''.join(f'<polygon points="{P(p)}" fill="{SKIN}"/>' for p in polys)
    return ol + fl


def _crease(pts, nrm, ws, frac, k=0.55, w=3.6, col=SKIN_LINE):
    c = seg_point(pts, frac); n = seg_point(nrm, frac); hw = seg_point(ws[:, None] * np.ones((1, 2)), frac)[0] * k
    a = c + n * hw; b = c - n * hw
    t = _norm(seg_point(np.gradient(pts, axis=0), frac))
    m = c + t * 4
    return f'<path d="M {f(a[0])},{f(a[1])} Q {f(m[0])},{f(m[1])} {f(b[0])},{f(b[1])}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'


def _nail(pts, nrm, ws, rot_extra=0):
    tip = pts[-1]; t = _norm(pts[-1] - pts[-4]); n = np.array([-t[1], t[0]])
    w = ws[-1] * 0.62; h = w * 1.25
    c = tip - t * (h * 0.32)
    poly = [c + n * w + t * h * 0.35, c + n * w * 0.9 - t * h * 0.55, c - n * w * 0.9 - t * h * 0.55, c - n * w + t * h * 0.35]
    return f'<path d="{smooth_path(poly)}" fill="{NAIL}" stroke="{NAIL_OL}" stroke-width="2.5"/>'


PALM_PTS = [(-44, 0), (-58, -22), (-72, -52), (-76, -92), (-70, -132), (-48, -150), (-12, -156), (24, -152),
            (56, -140), (73, -118), (76, -80), (70, -40), (48, 0)]


def hand_open(spread=1.0, curl=0.0):
    palm = smooth_path(PALM_PTS)
    sp = spread
    F = [  # base, mid, tip, w0, w1
        ((-50, -136), (-56 - 6 * sp, -190), (-62 - 14 * sp, -238 + 20 * curl), 39, 33),
        ((-14, -148), (-16 - 2 * sp, -206), (-18 - 3 * sp, -262 + 24 * curl), 40, 34),
        ((20, -146), (25 + 3 * sp, -198), (30 + 8 * sp, -248 + 22 * curl), 38, 32),
        ((52, -132), (62 + 5 * sp, -172), (72 + 12 * sp, -208 + 16 * curl), 33, 28),
    ]
    polys = []; info = []
    for b, m, t, w0, w1 in F:
        p, pts, nrm, ws = limb([b, m, t], w0, w1); polys.append(p); info.append((pts, nrm, ws))
    th, tpts, tnrm, tws = limb([(-56, -48), (-98, -84), (-124, -132)], 48, 37)
    s = f'<path d="{palm}" fill="{SKIN_OL}" stroke="{SKIN_OL}" stroke-width="{2*HOW}" stroke-linejoin="round"/>'
    s += _sil(polys + [th]).replace('', '')
    s += f'<path d="{palm}" fill="{SKIN}"/>'
    # re-fill fingers bases over palm edge so they merge
    for p in polys + [th]:
        s += f'<polygon points="{P(p)}" fill="{SKIN}"/>'
    # cel shade: pinky side of palm + base of fingers
    s += f'<path d="M 74,-112 C 80,-70 70,-30 48,0 L 30,0 C 52,-32 60,-70 58,-112 Z" fill="{SKIN_SH}"/>'
    s += f'<path d="M -70,-60 C -64,-30 -54,-14 -44,0 L -34,0 C -46,-22 -54,-40 -58,-62 Z" fill="{SKIN_SH}" opacity="0.7"/>'
    # finger separations at the palm edge
    for x0, y0, x1, y1 in [(-32, -146, -33, -170), (3, -152, 4, -178), (37, -142, 41, -166)]:
        s += f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{SKIN_OL}" stroke-width="4" stroke-linecap="round"/>'
    # joint creases
    for pts, nrm, ws in info:
        s += _crease(pts, nrm, ws, 0.38) + _crease(pts, nrm, ws, 0.70, k=0.45, w=3.2)
    s += _crease(tpts, tnrm, tws, 0.55, k=0.5)
    # palm lines
    s += f'<path d="M -64,-110 Q -20,-88 30,-122" fill="none" stroke="{SKIN_LINE}" stroke-width="4.5" stroke-linecap="round"/>'
    s += f'<path d="M -46,-28 Q -36,-66 -54,-104" fill="none" stroke="{SKIN_LINE}" stroke-width="4" stroke-linecap="round"/>'
    s += f'<path d="M 20,-88 Q 40,-96 56,-118" fill="none" stroke="{SKIN_LINE}" stroke-width="3.5" stroke-linecap="round" opacity="0.8"/>'
    return s


def _rolls(rows, x0, x1s, shade=True):
    """curled fingers seen from the front: stacked rounded rolls."""
    s = ''
    for (y0, y1), x1 in zip(rows, x1s):
        h = y1 - y0
        s += f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{h}" rx="{h/2:.1f}" fill="{SKIN}" stroke="{SKIN_OL}" stroke-width="5.5"/>'
        if shade:
            s += f'<rect x="{x0+6}" y="{y1-h*0.38:.1f}" width="{x1-x0-14}" height="{h*0.26:.1f}" rx="{h*0.13:.1f}" fill="{SKIN_SH}"/>'
    return s


def hand_point(direction_up=True):
    rows = [(-152, -118), (-118, -86), (-86, -56)]
    x1s = [84, 80, 72]
    body = smooth_path([(-44, 0), (-62, -30), (-68, -80), (-64, -132), (-44, -152), (10, -156), (56, -150), (70, -120), (68, -60), (48, 0)])
    idx, ipts, inrm, iws = limb([(-40, -140), (-42, -200), (-44, -268)], 41, 35)
    s = f'<path d="{body}" fill="{SKIN_OL}" stroke="{SKIN_OL}" stroke-width="{2*HOW}"/>'
    s += f'<polygon points="{P(idx)}" fill="{SKIN_OL}" stroke="{SKIN_OL}" stroke-width="{2*HOW}" stroke-linejoin="round"/>'
    for (y0, y1), x1 in zip(rows, x1s):
        s += f'<rect x="-22" y="{y0}" width="{x1+22}" height="{y1-y0}" rx="{(y1-y0)/2}" fill="{SKIN_OL}" stroke="{SKIN_OL}" stroke-width="{2*HOW}"/>'
    s += f'<path d="{body}" fill="{SKIN}"/><polygon points="{P(idx)}" fill="{SKIN}"/>'
    s += f'<path d="M 66,-100 C 68,-60 62,-30 48,0 L 34,0 C 46,-30 52,-60 52,-100 Z" fill="{SKIN_SH}"/>'
    s += _rolls(rows, -22, x1s)
    s += _crease(ipts, inrm, iws, 0.35) + _crease(ipts, inrm, iws, 0.68, k=0.45, w=3.2)
    s += _nail(ipts, inrm, iws) if not direction_up else ''
    # thumb wrapping over the curled fingers
    th, tpts, tnrm, tws = limb([(-60, -36), (-36, -78), (12, -98)], 46, 38)
    s += f'<polygon points="{P(th)}" fill="{SKIN}" stroke="{SKIN_OL}" stroke-width="6" stroke-linejoin="round"/>'
    s += f'<path d="M -70,-20 L -50,-62" stroke="{SKIN}" stroke-width="30" stroke-linecap="round"/>'
    s += _nail(tpts, tnrm, tws)
    return s


def hand_thumb():
    rows = [(-150, -118), (-118, -87), (-87, -57), (-57, -28)]
    x1s = [92, 94, 90, 82]
    body = smooth_path([(-44, 0), (-60, -30), (-64, -90), (-58, -142), (-30, -154), (20, -152), (60, -140), (66, -60), (46, 0)])
    th, tpts, tnrm, tws = limb([(-36, -128), (-40, -180), (-30, -232)], 54, 44)
    s = f'<path d="{body}" fill="{SKIN_OL}" stroke="{SKIN_OL}" stroke-width="{2*HOW}"/>'
    s += f'<polygon points="{P(th)}" fill="{SKIN_OL}" stroke="{SKIN_OL}" stroke-width="{2*HOW}" stroke-linejoin="round"/>'
    for (y0, y1), x1 in zip(rows, x1s):
        s += f'<rect x="-30" y="{y0}" width="{x1+30}" height="{y1-y0}" rx="{(y1-y0)/2}" fill="{SKIN_OL}" stroke="{SKIN_OL}" stroke-width="{2*HOW}"/>'
    s += f'<path d="{body}" fill="{SKIN}"/><polygon points="{P(th)}" fill="{SKIN}"/>'
    s += _rolls(rows, -30, x1s)
    s += f'<polygon points="{P(th)}" fill="{SKIN}"/>'
    s += f'<path d="M -12,-150 C -16,-190 -12,-215 -8,-232" fill="none" stroke="{SKIN_SH}" stroke-width="12" stroke-linecap="round"/>'
    s += _crease(tpts, tnrm, tws, 0.30, k=0.5)
    s += _nail(tpts, tnrm, tws)
    return s


def hand_fist():
    rows = [(-152, -120), (-120, -88), (-88, -57), (-57, -28)]
    x1s = [86, 90, 88, 80]
    body = smooth_path([(-44, 0), (-62, -30), (-66, -90), (-60, -142), (-30, -156), (20, -154), (60, -140), (66, -60), (46, 0)])
    s = f'<path d="{body}" fill="{SKIN_OL}" stroke="{SKIN_OL}" stroke-width="{2*HOW}"/>'
    for (y0, y1), x1 in zip(rows, x1s):
        s += f'<rect x="-30" y="{y0}" width="{x1+30}" height="{y1-y0}" rx="{(y1-y0)/2}" fill="{SKIN_OL}" stroke="{SKIN_OL}" stroke-width="{2*HOW}"/>'
    s += f'<path d="{body}" fill="{SKIN}"/>'
    s += _rolls(rows, -30, x1s)
    th, tpts, tnrm, tws = limb([(-62, -40), (-40, -84), (10, -104)], 46, 38)
    s += f'<polygon points="{P(th)}" fill="{SKIN}" stroke="{SKIN_OL}" stroke-width="6" stroke-linejoin="round"/>'
    s += f'<path d="M -72,-24 L -52,-66" stroke="{SKIN}" stroke-width="30" stroke-linecap="round"/>'
    s += _nail(tpts, tnrm, tws)
    return s


HANDS = {'open': hand_open, 'point': hand_point, 'thumb': hand_thumb, 'fist': hand_fist,
         'point_side': lambda: hand_point(direction_up=False), 'relaxed': lambda: hand_open(spread=0.2, curl=0.6)}


def hand_svg(shape, W, angle, mirror, scale=HAND_SCALE):
    return (f'<g transform="translate({f(W[0])},{f(W[1])}) rotate({f(angle)}) scale({mirror*scale:.3f},{scale:.3f})">'
            f'{HANDS[shape]()}</g>')


# ------------------------------------------------------------------ poses
DOWN_L = dict(w=(520, 2700), bend=0, hand='relaxed', off=0)
DOWN_R = dict(w=(1480, 2700), bend=0, hand='relaxed', off=0)
POSES = {
    'idle': {'L': DOWN_L, 'R': DOWN_R},
    'open_palm': {'L': DOWN_L, 'R': dict(w=(1290, 1770), hand='open', abs=-14, lift=10)},
    'point_up': {'L': DOWN_L, 'R': dict(w=(1265, 1770), hand='point', abs=-8, lift=12)},
    'thumbs_up': {'L': DOWN_L, 'R': dict(w=(1265, 1795), hand='thumb', abs=-6, lift=10)},
    'point_left': {'L': dict(w=(215, 1690), hand='point_side', off=-4, lift=16), 'R': DOWN_R},
    'point_right': {'L': DOWN_L, 'R': dict(w=(1785, 1690), hand='point_side', off=-4, lift=16)},
    'shrug': {'L': dict(w=(300, 1830), hand='open', abs=-62, lift=26), 'R': dict(w=(1700, 1830), hand='open', abs=62, lift=26)},
    'wave': {'L': DOWN_L, 'R': dict(w=(1610, 1390), hand='open', off=4, lift=18)},
    'both_open': {'L': dict(w=(660, 1880), hand='open', abs=-24, lift=8), 'R': dict(w=(1340, 1880), hand='open', abs=24, lift=8)},
    'fist_pump': {'L': DOWN_L, 'R': dict(w=(1290, 1720), hand='fist', abs=-6, lift=14)},
}
for p in POSES.values():
    for a in p.values(): a.setdefault('bend', 0)


def blend_arm(a, b, t):
    w = (a['w'][0] + (b['w'][0] - a['w'][0]) * t, a['w'][1] + (b['w'][1] - a['w'][1]) * t)
    src = a if t < 0.5 else b
    out = dict(w=w, bend=src.get('bend', 0), hand=src['hand'], off=a.get('off', 0) + (b.get('off', 0) - a.get('off', 0)) * t,
               lift=a.get('lift', 0) + (b.get('lift', 0) - a.get('lift', 0)) * min(max(t, 0), 1))
    if a.get('abs') is not None and b.get('abs') is not None:
        out['abs'] = a['abs'] + (b['abs'] - a['abs']) * t
    elif src.get('abs') is not None:
        out['abs'] = src['abs']
    return out


def arms_svg(pose):
    layers_hand, layers_arm, layers_cap, layers_cuff = [], [], [], []
    for side, S0, mirror in (('L', SH_L, -1), ('R', SH_R, 1)):
        a = pose[side]
        S = S0 + np.array([0, -a.get('lift', 0)])
        arm, cuff, E, Wr, d = arm_parts(S, a['w'], side, a.get('bend', 0))
        fa = math.degrees(math.atan2(d[0], -d[1]))
        ang = a['abs'] if a.get('abs') is not None else fa + a.get('off', 0) * (-mirror)
        layers_hand.append(hand_svg(a['hand'], Wr - d * 26, ang, mirror))
        layers_arm.append(arm); layers_cap.append(shoulder_cap(S, side)); layers_cuff.append(cuff)
    return '\n'.join(layers_arm + layers_cap + layers_hand + layers_cuff)
