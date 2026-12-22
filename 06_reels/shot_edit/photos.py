"""Cut the generated picture sheets into single clips and trace the shapes the reel outlines.

    python3 photos.py RAW_DIR      RAW_DIR holds 01.jpg .. 10.jpg, and 04b.jpg (04 with the man painted out)

Writes photos/*.jpg and photos/index.js (sizes, plus outlines in picture pixels).
"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np

SHEETS = {  # file: (columns, rows, names left to right, top to bottom)
    '01': (2, 2, ['beard', 'clean', 'wow', 'laugh']), '02': (1, 1, ['jacket']), '03': (2, 1, ['navy', 'pink']),
    '04': (1, 1, ['pier_man']), '04b': (1, 1, ['pier']), '05': (2, 2, ['bike', 'city', 'house', 'car']),
    '06': (2, 2, ['cat_gray', 'cat_blue', 'cat_siam', 'cat_ginger']), '07': (1, 2, ['mars', 'ice']),
    '08': (2, 2, ['stage0', 'stage1', 'stage2', None]), '09': (2, 1, ['day', 'night']),
    '10': (2, 2, ['sofa_real', 'sofa_comic', 'sofa_neon', 'sofa_glow'])}
MAN = [[1448, 520], [1440, 500], [1465, 455], [1480, 400], [1515, 385], [1520, 345], [1550, 335], [1590, 342], [1602, 380], [1640, 440], [1668, 455],
       [1664, 510], [1645, 560], [1652, 640], [1660, 735], [1640, 745], [1645, 900], [1645, 996], [1590, 996], [1575, 800], [1562, 760], [1556, 960],
       [1460, 975], [1500, 925], [1495, 740], [1455, 735], [1470, 610], [1482, 535]]
BEARD = [[390, 236], [432, 238], [475, 246], [520, 236], [552, 238], [556, 282], [545, 324], [531, 364], [502, 392],
         [465, 400], [428, 389], [401, 360], [391, 314], [387, 272]]  # both traced by hand
TRIM = 10  # pixels dropped at every panel edge, where neighbouring panels bleed together


def cut(raw, out):
    pics = {}
    def one(item):
        f, (nc, nr, names) = item
        im = cv2.imread(f'{raw}/{f}.jpg')
        if im is None: raise SystemExit(f'missing {raw}/{f}.jpg')
        H, W = im.shape[:2]; pw, ph = W // nc, H // nr
        for i, n in enumerate(names):
            if not n: continue
            t = TRIM if nc * nr > 1 else 0
            p = im[(i // nc) * ph + t:(i // nc + 1) * ph - t, (i % nc) * pw + t:(i % nc + 1) * pw - t]
            cv2.imwrite(f'{out}/{n}.jpg', p, [cv2.IMWRITE_JPEG_QUALITY, 93]); pics[n] = p
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, SHEETS.items()))
    return pics


def outline(mask, eps=.004):
    """Largest blob of a mask as a simplified closed outline."""
    k = max(3, mask.shape[0] // 60 | 1); el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    mask = cv2.morphologyEx(cv2.morphologyEx(mask, cv2.MORPH_OPEN, el), cv2.MORPH_CLOSE, el, iterations=2)
    cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs: return []
    c = max(cs, key=cv2.contourArea)
    return cv2.approxPolyDP(c, eps * cv2.arcLength(c, True), True)[:, 0].tolist()


def traces(p):
    hsv = cv2.cvtColor(p['pink'], cv2.COLOR_BGR2HSV)
    return {'beard': BEARD,
            'shirt': outline(cv2.inRange(hsv, (150, 90, 90), (178, 255, 255))),
            'man': MAN}


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); out = f'{here}/photos'; os.makedirs(out, exist_ok=True)
    pics = cut(sys.argv[1], out); tr = traces(pics)
    idx = {n: {'f': f'{n}.jpg', 'w': p.shape[1], 'h': p.shape[0]} for n, p in sorted(pics.items())}
    open(f'{out}/index.js', 'w').write(f'window.PHOTOS={json.dumps(idx)};\nwindow.TRACES={json.dumps(tr)};\n')
    print({n: (v['w'], v['h']) for n, v in idx.items()}, {k: len(v) for k, v in tr.items()})
