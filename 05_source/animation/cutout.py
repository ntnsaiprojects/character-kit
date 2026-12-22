"""Cut the character out of the green circle: head layer (rotatable) + collar layer."""
import numpy as np, cv2
from PIL import Image

CIRCLE = (1006.0, 1004.0, 657.0)  # cx, cy, r of the green backdrop
PIVOT = (1000.0, 1395.0)          # neck pivot for head rotation
HEAD_BOX = (560, 330, 1450, 1420)  # crop of head layer (x0,y0,x1,y1)
COLLAR_BOX = (770, 1280, 1230, 1670)
GREEN = np.array([23, 160, 69.0])


def key_alpha(a):
    """alpha from 'greenness' (works for flat green and the darker halftone dots)."""
    a = a.astype(float)
    ratio = a[..., 1] / (a.sum(2) + 1e-3)
    g = a[..., 1] - np.maximum(a[..., 0], a[..., 2])
    alpha = np.clip((0.43 - ratio) / 0.07, 0, 1)
    alpha = np.where(g < 4, 1.0, alpha)
    return alpha


def despill(a, alpha):
    a = a.astype(float)
    out = a.copy()
    al = np.clip(alpha, 0.02, 1)[..., None]
    # un-blend from green for semi transparent pixels
    un = (a - (1 - al) * GREEN) / al
    semi = (alpha > 0.02) & (alpha < 0.98)
    out[semi] = np.clip(un[semi], 0, 255)
    # suppress residual green cast
    mx = np.maximum(out[..., 0], out[..., 2])
    out[..., 1] = np.where(out[..., 1] > mx + 6, mx + 6, out[..., 1])
    return out.astype(np.uint8)


def head_layer(img):
    """img: HxWx3 uint8 full frame (2000x2000). Returns RGBA crop and its offset."""
    a = np.asarray(img)[..., :3]
    H, W = a.shape[:2]
    alpha = key_alpha(a)
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy, r = CIRCLE
    incircle = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) < r - 12
    region = ((yy < 1290) & incircle) | ((yy >= 1290) & (yy < 1405) & (xx >= 861) & (xx <= 1139))
    # feather the neck cut
    fe = np.clip((1405 - yy) / 12.0, 0, 1)
    al = alpha * region * np.where(yy > 1290, fe, 1)
    rgb = despill(a, alpha)
    x0, y0, x1, y1 = HEAD_BOX
    rgba = np.dstack([rgb, (al * 255).astype(np.uint8)])[y0:y1, x0:x1]
    return Image.fromarray(rgba, 'RGBA'), (x0, y0)


def collar_layer(img):
    a = np.asarray(img)[..., :3]
    H, W = a.shape[:2]
    alpha = key_alpha(a)
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy, r = CIRCLE
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    inside = np.clip((r - 20 - d) / 6.0, 0, 1)
    region = (yy >= 1280) & (xx >= 783) & (xx <= 1217)
    # side edges soft by 3px
    side = np.clip(np.minimum(xx - 783, 1217 - xx) / 3.0, 0, 1)
    al = alpha * inside * region * side
    rgb = despill(a, alpha)
    x0, y0, x1, y1 = COLLAR_BOX
    rgba = np.dstack([rgb, (al * 255).astype(np.uint8)])[y0:y1, x0:x1]
    return Image.fromarray(rgba, 'RGBA'), (x0, y0)


if __name__ == '__main__':
    import sys
    base = np.array(Image.open(sys.argv[1]).convert('RGB'))
    h, o = head_layer(base); h.save('head_test.png'); print('head', o)
    c, o = collar_layer(base); c.save('collar_test.png'); print('collar', o)
