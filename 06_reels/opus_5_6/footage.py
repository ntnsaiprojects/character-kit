"""Download Anthropic's launch clips and cut them to the voiceover: one JPEG per reel frame in _f/<slot>/.   python3 footage.py [slot ...]
The clips belong to Anthropic, so they are downloaded when needed and never stored in this repository."""
import json, os, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '_src'); OUT = os.path.join(HERE, '_f')
URL = 'https://assets.claude.com/%s.mp4'      # from https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6
CLIP = dict(redwood='41839f58e9e72ffb9c0ffb1ec8ef8e0c980db56b', syrup='fd81d5a3f1ed6c78a02acce34937b73f81b33e5b', slowmo='56f152ed1cfec9bdf8a3d724d41d9d93144bb199',
            puz_old='8bc8352d7245e17dc2bcc38d72424bb4b215cd8e', puz_new='8da90e9347304ca67c474bbd4408e14457f4c501', br_new='886fae760071841226c7635869d644ba76ba9bb4')
tl = json.load(open(os.path.join(HERE, 'timeline.json'))); FPS = tl['fps']; SC = {s['id']: s for s in tl['scenes']}
def at(sid, word, n=0): return [w['s'] for g in SC[sid]['groups'] for w in g if w['w'].strip('.,!?').lower() == word][n]
S = lambda i: SC[i]['s']
E = lambda i: SC[i]['e']
# slot: clip, crop (w:h:x:y in source pixels), output size, blend, [(reel second, clip second), ...]; a repeated reel second is a cut
SLOTS = dict(
    hook=('syrup', '720:720:280:0', (1080, 1080), 1, [(0, .75), (E('hook'), 5.6)]),
    code=('syrup', '720:720:280:0', (1080, 1080), 1, [(S('code'), 10.1), (at('code', 'written'), 12.0), (at('code', 'written'), 13.9), (E('code'), 17.0)]),
    redwood=('redwood', '648:810:396:0', (1080, 1350), 3, [(S('redwood'), 1), (at('redwood', 'forest') + .3, 16), (at('redwood', 'atoms'), 62), (E('redwood'), 72)]),
    slowmo=('slowmo', '720:720:200:0', (1080, 1080), 1, [(S('slowmo'), .6), (at('slowmo', 'match') - .08, 5.4), (at('slowmo', 'match') - .08, 20.4), (at('slowmo', 'popcorn') - .1, 22.4), (at('slowmo', 'popcorn') - .1, 28.0), (E('slowmo'), 32.0)]),
    puz_old=('puz_old', '820:570:0:150', (1080, 750), 1, [(S('puzzle'), 4.5), (at('puzzle', 'did'), 46), (E('puzzle'), 50)]),
    puz_new=('puz_new', '820:570:0:150', (1080, 750), 1, [(S('puzzle'), 4.5), (at('puzzle', 'did'), 46), (E('puzzle'), 57)]),
    bridge=('br_new', '720:900:90:0', (1080, 1350), 1, [(S('bridge'), 1), (at('bridge', 'golden') - .1, 12.6), (at('bridge', 'golden') - .1, 19), (at('bridge', 'blender'), 21.5), (at('bridge', 'blender'), 27), (at('bridge', 'just'), 29), (at('bridge', 'just'), 38), (E('bridge'), 40)]),
    cta=('syrup', '720:720:280:0', (1080, 1080), 1, [(S('cta'), 15), (E('cta'), 19.8)]),
)
def cut(slot):
    clip, crop, (w, h), blend, keys = SLOTS[slot]; src = os.path.join(SRC, clip + '.mp4'); d = os.path.join(OUT, slot); os.makedirs(d, exist_ok=True)
    f0, f1 = round(keys[0][0] * FPS), round(keys[-1][0] * FPS) + 1; want = {}
    for f in range(f0, f1 + 1):
        t = min(max(f / FPS, keys[0][0]), keys[-1][0]); k = max(i for i in range(len(keys) - 1) if keys[i][0] <= t + 1e-6 and keys[i + 1][0] > keys[i][0])
        (a, x), (b, y) = keys[k], keys[k + 1]; v = (y - x) / (b - a); u = x + (min(t, b) - a) * v
        for j in range(blend): want.setdefault(round((u + j * v / FPS / blend) * 30), []).append(f)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps=30,crop={crop},scale={w}:{h}:flags=lanczos,unsharp=5:5:0.5', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    acc = {}; last = max(want)
    for i in range(last + 1):
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        if i not in want: continue
        im = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        for f in want[i]:
            acc.setdefault(f, []).append(im)
            if len(acc[f]) == blend:
                g = acc.pop(f); cv2.imwrite(f'{d}/{f:05d}.jpg', g[0] if blend == 1 else np.mean(g, 0, np.float32).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    p.kill(); p.wait(); return slot, len(os.listdir(d)), f1 - f0 + 1
if __name__ == '__main__':
    os.makedirs(SRC, exist_ok=True)
    for k, v in CLIP.items():
        if not os.path.exists(f'{SRC}/{k}.mp4'): urllib.request.urlretrieve(URL % v, f'{SRC}/{k}.mp4')
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(cut, sys.argv[1:] or SLOTS): print(*r)
