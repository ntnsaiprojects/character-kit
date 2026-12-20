"""Face rig for the avatar: erase eyes/brows/mouth, redraw them parametrically."""
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFilter

SRC = __import__('os').path.join(__import__('os').path.dirname(__file__), 'base.jpg')
SS = 4  # supersampling for drawn features

BASE = np.array(Image.open(SRC).convert('RGB'))
H, W = BASE.shape[:2]
Lum = BASE.astype(int).mean(2)

LID = (44, 31, 26)
IRIS = (39, 28, 22)
WHITE = (255, 255, 254)
EYESHADOW = (216, 210, 212)
CREASE = (68, 38, 28)
LASH = (80, 52, 46)
OUTLINE = (70, 36, 29)
UPLIP = (214, 130, 109)
LOLIP = (230, 140, 115)
LOLIP_HL = (240, 162, 142)
TEETH = (255, 255, 253)
TEETH_SH = (226, 222, 224)
MOUTH_IN = (92, 34, 34)
TONGUE = (214, 104, 106)
TONGUE_D = (196, 88, 92)

# ---------------------------------------------------------------- measuring

def column_runs(x, y0, y1, thr=100):
    runs = []; cur = None; st = None
    for y in range(y0, y1):
        p = BASE[y, x]
        c = 'D' if Lum[y, x] < thr else ('W' if p.min() > 185 else 's')
        if c != cur:
            if cur in ('D', 'W'): runs.append((cur, st, y - 1))
            cur, st = c, y
    if cur in ('D', 'W'): runs.append((cur, st, y1 - 1))
    return runs


def smooth(arr, k=5):
    arr = np.asarray(arr, float)
    pad = np.pad(arr, k, mode='edge')
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    return np.convolve(pad, ker, mode='same')[k:-k]


class EyeGeom:
    """Per-column geometry of one eye measured from the source image."""
    def __init__(self, lid_x0, lid_x1, ap_x0, ap_x1, iris, iris_r, hl, hl_r, outer_left):
        self.lid_x0, self.lid_x1 = lid_x0, lid_x1
        self.ap_x0, self.ap_x1 = ap_x0, ap_x1
        self.iris = iris; self.iris_r = iris_r; self.hl = hl; self.hl_r = hl_r
        self.outer_left = outer_left
        xs = np.arange(lid_x0, lid_x1 + 1)
        self.xs = xs
        lid_top, lid_bot, cr_top, cr_bot, ap_bot = [], [], [], [], []
        for x in xs:
            r = column_runs(int(x), 900, 995)
            D = [q for q in r if q[0] == 'D']
            Wr = [q for q in r if q[0] == 'W']
            # crease is the first dark run if there are 2+ dark runs above the white
            lt = lb = ct = cb = ab = np.nan
            if len(D) >= 2 and (D[1][1] - D[0][2]) > 4:
                ct, cb = D[0][1], D[0][2]
                lt, lb = D[1][1], D[1][2]
            elif len(D) >= 1:
                lt, lb = D[0][1], D[0][2]
            if Wr:
                ab = max(q[2] for q in Wr)
            lid_top.append(lt); lid_bot.append(lb); cr_top.append(ct); cr_bot.append(cb); ap_bot.append(ab)
        self.raw = dict(lid_top=lid_top, lid_bot=lid_bot, cr_top=cr_top, cr_bot=cr_bot, ap_bot=ap_bot)


# Hand-tuned curves (from the column scans) – robust and smooth.
def interp(points, xs):
    px, py = zip(*points)
    return np.interp(xs, px, py)


class Eye:
    def __init__(self, side):
        self.side = side
        if side == 'L':
            self.x0, self.x1 = 812, 938
            xs = np.arange(self.x0, self.x1 + 1)
            self.xs = xs
            self.lid_top = interp([(812, 958), (816, 952), (822, 946), (828, 940.5), (834, 936.5), (840, 932.5), (846, 929.5), (852, 927.5), (858, 926.5), (864, 925.5), (870, 924.5), (882, 924.5), (894, 925.5), (900, 927.5), (906, 930.5), (912, 933.5), (918, 938.5), (924, 943.5), (930, 950.5), (936, 958), (938, 962)], xs)
            self.ap_top = interp([(812, 962), (822, 962.5), (828, 956.5), (834, 950.5), (840, 946.5), (846, 942.5), (852, 940.5), (864, 941), (870, 940.5), (882, 939.5), (900, 939.5), (906, 941.5), (912, 945.5), (918, 949.5), (924, 955.5), (930, 962.5), (938, 963.5)], xs)
            self.ap_bot = interp([(812, 962), (822, 962.5), (828, 962.5), (834, 969.5), (840, 970.5), (846, 972.5), (852, 974.5), (858, 976.5), (864, 977.5), (876, 978), (888, 977), (894, 975.5), (900, 974.5), (906, 973.5), (912, 971.5), (918, 969.5), (924, 962.5), (930, 962.5), (938, 963.5)], xs)
            self.crease = interp([(814, 941), (816, 938), (822, 932.5), (828, 928), (834, 924), (840, 921), (846, 919), (852, 917), (858, 916), (864, 915), (870, 914), (882, 914), (894, 916), (900, 917.5), (906, 919.5), (912, 922.5), (918, 926.5), (924, 931)], xs)
            self.crease_x = (814, 925)
            self.crease_w = interp([(814, 1.5), (830, 4.5), (870, 5), (905, 5), (925, 1.0)], xs)
            self.iris = (876.5, 952.5); self.iris_r = 26.5
            self.hl = (868, 946); self.hl_r = 6.3
            self.lash = [(835, 971), (848, 975), (862, 978.5)]
            self.outer = 'L'
        else:
            self.x0, self.x1 = 1054, 1180
            xs = np.arange(self.x0, self.x1 + 1)
            self.xs = xs
            self.lid_top = interp([(1054, 963), (1058, 953), (1064, 944), (1070, 938), (1076, 933), (1082, 929), (1088, 926), (1094, 924), (1100, 923), (1112, 922), (1124, 922.5), (1136, 925), (1142, 927), (1148, 929), (1154, 933), (1160, 937), (1166, 942), (1172, 947), (1178, 953), (1180, 958)], xs)
            self.ap_top = interp([(1054, 963), (1058, 961.5), (1064, 954.5), (1070, 948.5), (1076, 943.5), (1082, 939.5), (1088, 936.5), (1094, 936), (1100, 937.5), (1112, 937), (1124, 937), (1136, 937), (1142, 937.5), (1148, 940.5), (1154, 944.5), (1160, 950.5), (1166, 959.5), (1172, 957.5), (1180, 958)], xs)
            self.ap_bot = interp([(1054, 963), (1058, 961.5), (1064, 962), (1070, 966.5), (1076, 969.5), (1082, 970.5), (1088, 971.5), (1094, 972.5), (1100, 973.5), (1112, 974.5), (1124, 974), (1130, 973.5), (1136, 971.5), (1142, 970.5), (1148, 967.5), (1154, 965.5), (1160, 962.5), (1166, 961), (1172, 957.5), (1180, 958)], xs)
            self.crease = interp([(1068, 928), (1070, 925), (1076, 921), (1082, 917.5), (1088, 915), (1094, 913.5), (1100, 912.5), (1112, 911.5), (1124, 912), (1136, 914), (1142, 915.5), (1148, 918), (1154, 920.5), (1160, 924), (1166, 928.5), (1172, 933.5), (1175, 937)], xs)
            self.crease_x = (1068, 1175)
            self.crease_w = interp([(1068, 1.0), (1085, 5), (1130, 5), (1160, 4.5), (1175, 1.5)], xs)
            self.iris = (1113.5, 950); self.iris_r = 26.5
            self.hl = (1104, 943); self.hl_r = 6.3
            self.lash = [(1130, 975), (1144, 972), (1158, 967.5)]
            self.outer = 'R'
        self.lid_th = self.ap_top - self.lid_top  # lid thickness profile
        self.corner_l = (self.x0, self.ap_bot[0]); self.corner_r = (self.x1, self.ap_bot[-1])

    def taper(self, p=0.8):
        t = (self.xs - self.x0) / (self.x1 - self.x0)
        return np.clip(np.sin(np.pi * t), 0, 1) ** p

    def erase_mask(self):
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
        poly = list(zip(self.xs, self.lid_top - 2)) + list(zip(self.xs[::-1], self.ap_bot[::-1] + 2))
        d.polygon(poly, fill=255)
        cx = self.xs[(self.xs >= self.crease_x[0]) & (self.xs <= self.crease_x[1])]
        cy = self.crease[(self.xs >= self.crease_x[0]) & (self.xs <= self.crease_x[1])]
        d.line(list(zip(cx, cy)), fill=255, width=10)
        d.line(self.lash, fill=255, width=9)
        return np.array(m) > 0


class Brow:
    def __init__(self, side):
        if side == 'L':
            box = (785, 850, 958, 912)
        else:
            box = (1030, 850, 1205, 912)
        x0, y0, x1, y1 = box
        sub = BASE[y0:y1, x0:x1].astype(float)
        dark = (sub.mean(2) < 120).astype(np.uint8)
        n, lab, stats, cent = cv2.connectedComponentsWithStats(dark)
        keep = np.zeros_like(dark)
        for i in range(1, n):
            if stats[i, cv2.CC_STAT_AREA] < 15: continue
            cx, cy = cent[i]
            # reject hair blobs touching the left/top edge of left box
            if side == 'L' and stats[i, cv2.CC_STAT_LEFT] == 0 and stats[i, cv2.CC_STAT_TOP] == 0: continue
            if cy + y0 > 908: continue
            keep[lab == i] = 1
        keep = cv2.dilate(keep, np.ones((5, 5), np.uint8))
        skin = np.array([246, 200, 162.0]); hair = np.array([39, 29, 26.0])
        axis = hair - skin
        proj = ((sub - skin) @ axis) / (axis @ axis)
        alpha = np.clip((proj - 0.25) / 0.6, 0, 1) * keep
        rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        rgba[..., :3] = np.array([39, 29, 26])
        # keep the subtle highlight variation of the brow
        rgba[..., :3] = np.where(alpha[..., None] > 0.95, sub, rgba[..., :3]).astype(np.uint8)
        rgba[..., 3] = (alpha * 255).astype(np.uint8)
        self.sprite = Image.fromarray(rgba, 'RGBA')
        self.box = box
        self.mask = np.zeros((H, W), bool)
        self.mask[y0:y1, x0:x1] = cv2.dilate((alpha > 0.02).astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
        self.pivot = ((x0 + x1) / 2, (y0 + y1) / 2 + 8)
        self.side = side


# ---------------------------------------------------------------- mouth / beard layer

def hair_layer_mouth():
    """Mustache + goatee as an RGBA layer (to paste above the redrawn mouth)."""
    x0, y0, x1, y1 = 870, 1085, 1130, 1300
    sub = BASE[y0:y1, x0:x1].astype(float)
    skin = np.array([245, 196, 157.0]); hair = np.array([58, 40, 33.0])
    axis = hair - skin
    proj = ((sub - skin) @ axis) / (axis @ axis)
    alpha = np.clip((proj - 0.32) / 0.55, 0, 1)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    # region limits: mustache above the lip line, tips at the corners, goatee below
    must = (yy < 1137) | ((xx < 902) & (yy < 1168)) | ((xx > 1098) & (yy < 1168))
    must &= ~((yy > 1131) & (xx > 912) & (xx < 1090))
    goat = (yy > 1203)
    region = must | goat
    # exclude nose (above 1095 in center)
    region &= ~((yy < 1096))
    alpha *= region
    rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    rgba[..., :3] = sub.astype(np.uint8)
    # where alpha < 1 the pixel colour is a skin/hair blend: un-premultiply toward hair colour
    a = alpha[..., None]
    col = np.where(a > 0.9, sub, hair)
    rgba[..., :3] = col.astype(np.uint8)
    rgba[..., 3] = (alpha * 255).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA'), (x0, y0)


def mouth_erase_mask():
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    d.ellipse((893, 1126, 1107, 1217), fill=255)
    arr = np.array(m) > 0
    # plus mustache/goatee pixels themselves (they'll be pasted back)
    return arr


def inpaint(img, mask, r=6):
    m = (mask.astype(np.uint8) * 255)
    return cv2.inpaint(img, m, r, cv2.INPAINT_TELEA)


def fill_smooth(img, mask, ring=14):
    """Fill masked area with a quadratic surface fitted to the surrounding skin."""
    out = img.copy()
    k = np.ones((ring * 2 + 1, ring * 2 + 1), np.uint8)
    dil = cv2.dilate(mask.astype(np.uint8), k) > 0
    ringm = dil & ~mask
    # only skin-ish pixels
    px = img.astype(int)
    skinlike = (px[..., 0] > 225) & (px[..., 1] > 170) & (px[..., 1] < 215) & (px[..., 2] > 130) & (px[..., 2] < 185)
    ringm &= skinlike
    ys, xs = np.nonzero(ringm)
    A = np.stack([np.ones_like(xs), xs, ys, xs * xs, ys * ys, xs * ys], 1).astype(float)
    my, mx = np.nonzero(mask)
    B = np.stack([np.ones_like(mx), mx, my, mx * mx, my * my, mx * my], 1).astype(float)
    cxm, cym = xs.mean(), ys.mean()
    # normalise for conditioning
    def norm(M, x, y):
        xn = (x - cxm) / 100.0; yn = (y - cym) / 100.0
        return np.stack([np.ones_like(xn), xn, yn, xn * xn, yn * yn, xn * yn], 1)
    A = norm(None, xs.astype(float), ys.astype(float)); B = norm(None, mx.astype(float), my.astype(float))
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A, px[ys, xs, c].astype(float), rcond=None)
        out[my, mx, c] = np.clip(B @ coef, 0, 255).astype(np.uint8)
    return out


# ---------------------------------------------------------------- drawing helpers (supersampled)

class Canvas:
    """Supersampled RGBA overlay for a sub-rectangle."""
    def __init__(self, box):
        self.box = box
        x0, y0, x1, y1 = box
        self.w, self.h = (x1 - x0) * SS, (y1 - y0) * SS
        self.img = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))

    def P(self, pts):
        x0, y0 = self.box[:2]
        return [((x - x0) * SS, (y - y0) * SS) for x, y in pts]

    def layer(self):
        return Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))

    def mask(self):
        return Image.new('L', (self.w, self.h), 0)

    def comp(self, layer, clip=None):
        if clip is not None:
            a = layer.split()[3]
            from PIL import ImageChops
            a = ImageChops.multiply(a, clip)
            layer = layer.copy(); layer.putalpha(a)
        self.img = Image.alpha_composite(self.img, layer)

    def result(self):
        return self.img.resize((self.w // SS, self.h // SS), Image.LANCZOS)


def paste_rgba(base_np, rgba, xy):
    im = Image.fromarray(base_np).convert('RGBA')
    im.alpha_composite(rgba, dest=(int(xy[0]), int(xy[1])))
    return np.array(im.convert('RGB'))


# ---------------------------------------------------------------- eye renderer

def draw_eye(cv, eye, lid_drop=None, lid_bottom_override=None, look=(0, 0), iris_scale=1.0,
             closed=None, lower_lid_raise=0.0, lash=True, crease_shift=0.0, squint_bottom=0.0):
    """
    lid_drop: array or scalar, how far the upper lid moves down (+) / up (-) along its length.
    closed: None | 'down' (relaxed closed, u-shape) | 'happy' (^ shape)
    lower_lid_raise: pixels the bottom of the eye moves up (smiling squint).
    """
    xs = eye.xs
    tap = eye.taper(0.7)
    ap_bot = eye.ap_bot - lower_lid_raise * eye.taper(1.2)
    if closed == 'down':
        # lid sits along lower curve: closed line
        base_line = np.interp(xs, [eye.x0, eye.x1], [eye.ap_bot[0], eye.ap_bot[-1]])
        lid_bot = base_line + (ap_bot - base_line) * 0.55 - 1
        th = np.maximum(eye.lid_th * 0.62, 2.0) * eye.taper(0.5) + 1.5
        lid_top = lid_bot - th
        ap_top = ap_bot + 100  # nothing open
    elif closed == 'happy':
        base_line = np.interp(xs, [eye.x0, eye.x1], [eye.ap_bot[0] + 3, eye.ap_bot[-1] + 3])
        lid_bot = base_line - 17 * eye.taper(0.9)
        th = np.maximum(eye.lid_th * 0.62, 2.0) * eye.taper(0.5) + 1.5
        lid_top = lid_bot - th
        ap_top = ap_bot + 100
    else:
        d = 0.0 if lid_drop is None else lid_drop
        d = np.asarray(d, float) * tap
        lid_bot = eye.ap_top + d
        # do not cross the bottom
        lid_bot = np.minimum(lid_bot, ap_bot - 0.5)
        lid_top = lid_bot - eye.lid_th
        ap_top = lid_bot

    # crease
    cmask = (xs >= eye.crease_x[0]) & (xs <= eye.crease_x[1])
    cx = xs[cmask]; cy = eye.crease[cmask] - crease_shift * eye.taper(0.6)[cmask]
    if closed:
        cy = cy + 6 * eye.taper(0.6)[cmask]
    cw = eye.crease_w[cmask]
    if not closed:
        lay = cv.layer(); d = ImageDraw.Draw(lay)
        poly = list(zip(cx, cy - cw / 2)) + list(zip(cx[::-1], (cy + cw / 2)[::-1]))
        d.polygon(cv.P(poly), fill=CREASE + (255,))
        cv.comp(lay)

    # aperture (white + iris)
    if not closed:
        open_ = ap_top < ap_bot - 0.3
        if open_.any():
            apm = cv.mask(); dm = ImageDraw.Draw(apm)
            xo = xs[open_]
            poly = list(zip(xo, ap_top[open_] - 1.0)) + list(zip(xo[::-1], ap_bot[open_][::-1]))
            if len(poly) >= 3:
                dm.polygon(cv.P(poly), fill=255)
            lay = cv.layer(); d = ImageDraw.Draw(lay)
            d.polygon(cv.P(poly), fill=WHITE + (255,)) if len(poly) >= 3 else None
            # soft shadow under the lid
            sh = list(zip(xo, ap_top[open_] - 1)) + list(zip(xo[::-1], (ap_top[open_] + 5.5)[::-1]))
            d.polygon(cv.P(sh), fill=EYESHADOW + (255,))
            cv.comp(lay, clip=apm)
            # iris
            ix, iy = eye.iris[0] + look[0], eye.iris[1] + look[1]
            r = eye.iris_r * iris_scale
            lay = cv.layer(); d = ImageDraw.Draw(lay)
            d.ellipse(cv.P([(ix - r, iy - r), (ix + r, iy + r)]), fill=IRIS + (255,))
            hr = eye.hl_r * (0.9 + 0.1 * iris_scale)
            hx = ix + (eye.hl[0] - eye.iris[0]) * iris_scale; hy = iy + (eye.hl[1] - eye.iris[1]) * iris_scale
            # keep highlight visible below lid
            d.ellipse(cv.P([(hx - hr, hy - hr), (hx + hr, hy + hr)]), fill=(251, 252, 250, 255))
            cv.comp(lay, clip=apm)

    # upper lid (thick dark band)
    lay = cv.layer(); d = ImageDraw.Draw(lay)
    poly = list(zip(xs, lid_top)) + list(zip(xs[::-1], lid_bot[::-1]))
    d.polygon(cv.P(poly), fill=LID + (255,))
    cv.comp(lay)

    # lower lash
    if lash and not closed:
        lay = cv.layer(); d = ImageDraw.Draw(lay)
        pts = [(x, y - lower_lid_raise * 0.8) for x, y in eye.lash]
        # tapered stroke: draw as polygon
        (ax, ay), (bx, by), (ex, ey) = pts
        tpts = []
        n = 12
        top, bot = [], []
        for i in range(n + 1):
            t = i / n
            x = (1 - t) ** 2 * ax + 2 * (1 - t) * t * bx + t * t * ex
            y = (1 - t) ** 2 * ay + 2 * (1 - t) * t * by + t * t * ey
            w = 1.7 * math.sin(math.pi * t) ** 0.6 + 0.2
            top.append((x, y - w)); bot.append((x, y + w))
        d.polygon(cv.P(top + bot[::-1]), fill=LASH + (255,))
        cv.comp(lay)


# ---------------------------------------------------------------- mouth renderer

def curve(xs, cx, hw, yl, yr, mid, a=2.0, b=1.0):
    """y along a mouth curve: corners yl/yr at cx-hw/cx+hw, mid value at cx."""
    t = np.clip((xs - cx) / hw, -1, 1)
    base = yl + (yr - yl) * (t + 1) / 2
    bump = (1 - np.abs(t) ** a) ** b
    return base + (mid - (yl + yr) / 2) * bump


def draw_mouth(cv, m):
    """m: dict of mouth parameters."""
    cx = m.get('cx', 1000.0)
    hw = m['hw']
    yl = m['cy'] - m.get('lift_l', m.get('lift', 0)); yr = m['cy'] - m.get('lift_r', m.get('lift', 0))
    n = 160
    xs = np.linspace(cx - hw, cx + hw, n)
    top_mid = m['top']; bot_mid = m['bot']
    ta, tb = m.get('top_shape', (2.0, 1.0)); ba, bb = m.get('bot_shape', (2.0, 1.0))
    top = curve(xs, cx, hw, yl, yr, top_mid, ta, tb)
    bot = curve(xs, cx, hw, yl, yr, bot_mid, ba, bb)
    bot = np.maximum(bot, top)
    lw = m.get('line', 3.2)  # outline half-width
    pad = m.get('lip_pad', 0)
    # lips
    ul_th = m.get('ul', 14); ll_th = m.get('ll', 24)
    xsl = np.linspace(cx - hw - pad, cx + hw + pad, n)
    ul = curve(xsl, cx, hw + pad, yl - 1, yr - 1, top_mid - ul_th, *m.get('ul_shape', (2.0, 0.9)))
    bow = m.get('bow', 3.0)
    ul = ul + bow * np.exp(-((xsl - cx) / (hw * 0.12 + 1)) ** 2) - bow * 0.6 * np.exp(-((np.abs(xsl - cx) - hw * 0.4) / (hw * 0.25 + 1)) ** 2)
    ll = curve(xsl, cx, hw + pad, yl + 1, yr + 1, bot_mid + ll_th, *m.get('ll_shape', (2.0, 0.75)))

    lay = cv.layer(); d = ImageDraw.Draw(lay)
    # upper lip
    up_poly = list(zip(xsl, ul)) + list(zip(xs[::-1], top[::-1] + 1))
    d.polygon(cv.P(up_poly), fill=UPLIP + (255,))
    lo_poly = list(zip(xs, bot - 1)) + list(zip(xsl[::-1], ll[::-1]))
    d.polygon(cv.P(lo_poly), fill=LOLIP + (255,))
    cv.comp(lay)
    # lower lip highlight
    if m.get('hl', True) and ll_th > 8:
        lay = cv.layer(); d = ImageDraw.Draw(lay)
        hx = np.linspace(cx - hw * m.get('hl_w', 0.45), cx + hw * m.get('hl_w', 0.45), 40)
        hb = curve(hx, cx, hw, yl, yr, bot_mid, ba, bb)
        hy = hb + ll_th * 0.45
        hh = max(2.0, ll_th * 0.16)
        tt = np.linspace(-1, 1, 40); wv = hh * np.sqrt(np.clip(1 - tt ** 2, 0, 1)) + 0.3
        d.polygon(cv.P(list(zip(hx, hy - wv)) + list(zip(hx[::-1], (hy + wv)[::-1]))), fill=LOLIP_HL + (255,))
        a_ = lay.split()[3].filter(ImageFilter.GaussianBlur(SS * 1.8)); lay = Image.new('RGBA', lay.size, LOLIP_HL + (0,)); lay.putalpha(a_)
        cv.comp(lay)

    opening = (bot - top) > 0.6
    if opening.any():
        om = cv.mask(); dm = ImageDraw.Draw(om)
        poly = list(zip(xs, top)) + list(zip(xs[::-1], bot[::-1]))
        dm.polygon(cv.P(poly), fill=255)
        lay = cv.layer(); d = ImageDraw.Draw(lay)
        d.polygon(cv.P(poly), fill=MOUTH_IN + (255,))
        # tongue
        if m.get('tongue', 0) > 0:
            tg = m['tongue']; tw = m.get('tongue_w', hw * 0.6)
            ty = bot_mid - tg
            d.ellipse(cv.P([(cx - tw, ty), (cx + tw, bot_mid + tg * 1.2)]), fill=TONGUE + (255,))
            d.line(cv.P([(cx, ty + tg * 0.35), (cx, bot_mid)]), fill=TONGUE_D + (255,), width=int(SS * 1.6))
        if m.get('tongue_tip', 0) > 0:  # L / TH: tongue up behind upper teeth
            tg = m['tongue_tip']; tw = m.get('tongue_w', hw * 0.45)
            d.ellipse(cv.P([(cx - tw, top_mid + m.get('teeth', 0) - 2), (cx + tw, bot_mid + 10)]), fill=TONGUE + (255,))
        # upper teeth
        th = m.get('teeth', 0)
        if th > 0:
            tpoly = list(zip(xs, top - 2)) + list(zip(xs[::-1], (top + th * curve(xs, cx, hw, 0.35, 0.35, 1.0, 2.0, 0.5))[::-1]))
            d.polygon(cv.P(tpoly), fill=TEETH + (255,))
            # tiny shade line under teeth edge
        lt = m.get('lower_teeth', 0)
        if lt > 0:
            lpoly = list(zip(xs, (bot - lt * curve(xs, cx, hw, 0.3, 0.3, 1.0, 2.0, 0.5)))) + list(zip(xs[::-1], bot[::-1] + 2))
            d.polygon(cv.P(lpoly), fill=TEETH_SH + (255,))
        cv.comp(lay, clip=om)

    # outline of the opening (thick, darker at corners/bottom like the source)
    lay = cv.layer(); d = ImageDraw.Draw(lay)
    tl = m.get('top_line', lw * 1.0); bl = m.get('bot_line', lw * 1.3)
    t = np.linspace(-1, 1, n)
    wtop = tl * (0.55 + 0.45 * (1 - np.abs(t) ** 3)) if m.get('closed') is None else tl * np.ones(n)
    wbot = bl * (0.6 + 0.4 * (1 - np.abs(t) ** 3))
    if not opening.any() or m.get('closed'):
        # single line mouth
        wl = m.get('closed_w', 2.6) * (0.45 + 0.55 * (1 - np.abs(t) ** 2.5))
        mid = (top + bot) / 2
        poly = list(zip(xs, mid - wl)) + list(zip(xs[::-1], (mid + wl)[::-1]))
        d.polygon(cv.P(poly), fill=OUTLINE + (255,))
    else:
        poly = list(zip(xs, top - wtop)) + list(zip(xs[::-1], (top + wtop * 0.6)[::-1]))
        d.polygon(cv.P(poly), fill=OUTLINE + (255,))
        poly = list(zip(xs, bot - wbot * 0.7)) + list(zip(xs[::-1], (bot + wbot)[::-1]))
        d.polygon(cv.P(poly), fill=OUTLINE + (255,))
        # corners
        cr = m.get('corner_r', 3.0)
        for (px, py) in [(xs[0], top[0]), (xs[-1], top[-1])]:
            d.ellipse(cv.P([(px - cr, py - cr), (px + cr, py + cr)]), fill=OUTLINE + (255,))
    cv.comp(lay)


# ---------------------------------------------------------------- composing a full frame

EYES = {'L': Eye('L'), 'R': Eye('R')}
BROWS = {'L': Brow('L'), 'R': Brow('R')}
HAIR, HAIR_XY = hair_layer_mouth()


def build_clean():
    img = BASE.copy()
    # eyes + brows: inpaint (preserves the soft shadow shapes around them)
    m = EYES['L'].erase_mask() | EYES['R'].erase_mask() | BROWS['L'].mask | BROWS['R'].mask
    img = inpaint(img, m, 7)
    # mouth: smooth fill (wide flat skin area)
    mm = mouth_erase_mask()
    # also erase mustache/goatee under the overlay so the fill is clean
    img = fill_smooth(img, mm, ring=10)
    return img

CLEAN = build_clean()


def render(spec):
    img = CLEAN.copy()
    # ---- brows
    for side in 'LR':
        b = BROWS[side]
        bs = spec.get('brow_' + side, spec.get('brow', {}))
        dy = bs.get('dy', 0); dx = bs.get('dx', 0); rot = bs.get('rot', 0)
        # rot positive = inner end up. For left brow inner end is on the right.
        ang = rot if side == 'L' else -rot
        spr = b.sprite.resize((b.sprite.width * SS, b.sprite.height * SS), Image.BICUBIC)
        px, py = (b.pivot[0] - b.box[0]) * SS, (b.pivot[1] - b.box[1]) * SS
        spr = spr.rotate(ang, resample=Image.BICUBIC, center=(px, py))
        spr = spr.resize(b.sprite.size, Image.LANCZOS)
        # sub-pixel translate via affine on full-res
        big = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        big.alpha_composite(spr, dest=(b.box[0], b.box[1]))
        big = big.transform((W, H), Image.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.BICUBIC)
        im = Image.fromarray(img).convert('RGBA'); im.alpha_composite(big); img = np.array(im.convert('RGB'))
    # ---- eyes
    box = (790, 895, 1200, 1000)
    cv = Canvas(box)
    for side in 'LR':
        e = EYES[side]
        es = dict(spec.get('eye', {})); es.update(spec.get('eye_' + side, {}))
        draw_eye(cv, e, **es)
    img = paste_rgba(img, cv.result(), box[:2])
    # ---- mouth
    mbox = (880, 1100, 1120, 1240)
    cv = Canvas(mbox)
    draw_mouth(cv, spec['mouth'])
    img = paste_rgba(img, cv.result(), mbox[:2])
    # beard on top
    hx, hy = HAIR_XY
    img = paste_rgba(img, HAIR, (hx, hy))
    return Image.fromarray(img)
