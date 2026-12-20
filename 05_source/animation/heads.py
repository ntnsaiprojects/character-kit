"""Bank of cut-out heads: (face state, mouth) -> PNG path (rendered on demand, cached)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from expressions import M, E, B, spec
from cutout import head_layer

HEAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heads')
os.makedirs(HEAD_DIR, exist_ok=True)

TALK_MOUTHS = ['rest', 'mbp', 'mid', 'open', 'wide', 'o', 'u', 'ee', 'fv', 'l', 'smile', 'smile_closed']

# face state -> (eyes, brows, allowed mouths)
FACES = {
    'n':  ('normal', 'normal', TALK_MOUTHS),
    'b':  ('blink', 'normal', TALK_MOUTHS),
    'r':  ('normal', 'up_little', TALK_MOUTHS),
    'rb': ('blink', 'up_little', TALK_MOUTHS),
    'h':  ('happy', 'up_little', ['smile', 'laugh', 'open', 'mid', 'wide', 'rest', 'smile_closed', 'ee']),
    'l':  ('left', 'up_little', TALK_MOUTHS),
    'rt': ('right', 'up_little', TALK_MOUTHS),
    'k':  ('up', 'think', ['hmm', 'rest', 'mid', 'o', 'mbp', 'small_o']),
    'w':  ('wink', 'up_little', ['smirk', 'smile', 'smile_closed']),
}

# nearest substitute when a face does not have a mouth
SUBST = {'mbp': 'rest', 'u': 'o', 'fv': 'mid', 'l': 'mid', 'ee': 'mid', 'o': 'mid', 'wide': 'open', 'open': 'mid',
         'smile_closed': 'rest', 'smile': 'smile_closed', 'small_o': 'o', 'hmm': 'rest', 'laugh': 'wide', 'smirk': 'smile_closed',
         'mid': 'rest', 'rest': 'smile_closed'}


def resolve(face, mouth):
    allowed = FACES[face][2]
    m = mouth
    for _ in range(6):
        if m in allowed: return face, m
        m = SUBST.get(m, 'rest')
    return face, allowed[0]


def head_path(face, mouth, render_missing=True):
    face, mouth = resolve(face, mouth)
    p = os.path.join(HEAD_DIR, f'{face}__{mouth}.png')
    if not os.path.exists(p) and render_missing:
        from rig import render
        eyes, brows, _ = FACES[face]
        img = render(spec(mouth, eyes, brows))
        h, _ = head_layer(np.array(img))
        h.save(p)
    return p, f'{face}__{mouth}'


if __name__ == '__main__':
    n = 0
    for face, (_, _, mouths) in FACES.items():
        for m in mouths:
            head_path(face, m); n += 1
    print('heads', n)
