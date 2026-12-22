"""Build timeline.js: word timings, scene cuts, lip-sync and host animation for every frame.

python3 timeline.py                      # timings estimated from the scene lengths in script.json
python3 timeline.py --align voice.json   # exact timings from an ElevenLabs "with-timestamps" response
"""
import argparse, json, math, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, '..', '..', '05_source')
sys.path[:0] = [os.path.join(KIT, 'animation'), KIT]
from body2 import torso_svg, arms_svg, POSES, blend_arm
import heads
from cutout import PIVOT

FPS = 30
TALK = heads.TALK_MOUTHS
heads.FACES.update({                       # extra faces this reel needs: resting brow, and '+' = the same mood on a stressed word
    'c': ('normal', 'concerned', TALK), 'cb': ('blink', 'concerned', TALK),
    'a': ('normal', 'angry', TALK), 'ab': ('blink', 'angry', TALK),
    's': ('half', 'skeptical', TALK), 'sb': ('blink', 'skeptical', TALK),
    'e': ('wide', 'raised', TALK), 'g': ('smiling', 'up_little', TALK), 'gb': ('blink', 'up_little', TALK),
})
D = POSES['idle']
def hand(side, x, y, kind, ang, lift=8): return dict(w=(x, y), hand=kind, abs=ang, lift=lift, bend=0)
R_ = {  # hands held higher than the kit poses, because the reel crops at the chest
    'idle': D,
    'open': {'L': D['L'], 'R': hand('R', 1440, 1590, 'open', 14)},
    'openL': {'L': hand('L', 560, 1590, 'open', -14), 'R': D['R']},
    'point': {'L': D['L'], 'R': hand('R', 1430, 1610, 'point', 4)},
    'both': {'L': hand('L', 545, 1620, 'open', -16), 'R': hand('R', 1455, 1620, 'open', 16)},
    'thumb': {'L': D['L'], 'R': hand('R', 1430, 1590, 'thumb', 2)},
    'fist': {'L': D['L'], 'R': hand('R', 1470, 1600, 'fist', 0)},
}
# host acting per scene: (fraction of the scene, pose, face, tilt)
ACT = {
    'hook': [(0, 'openL', 'g', 3), (.4, 'point', 's', -4), (.68, 'both', 'e', 2)],
    'mistake': [(0, 'idle', 's', -4), (.5, 'point', 'c', 3)],
    'examples': [(0, 'openL', 's', -4), (.3, 'open', 'a', 3), (.62, 'both', 'e', -3)],
    'regen': [(0, 'idle', 'a', 3), (.35, 'openL', 'a', -4), (.6, 'both', 'c', 3), (.8, 'idle', 's', -3)],
    'launch': [(0, 'open', 'g', 3), (.35, 'point', 'e', -3), (.72, 'thumb', 'g', 3)],
    'cat': [(0, 'openL', 'g', -2), (.4, 'both', 'e', 2), (.75, 'open', 'g', -2)],
    'oneframe': [(0, 'point', 'e', 3), (.33, 'openL', 'g', -3), (.62, 'open', 'r', 2)],
    'prompt': [(0, 'open', 'g', 2), (.55, 'point', 'r', -3)],
    'wipe': [(0, 'openL', 'e', -3), (.5, 'both', 'g', 3)],
    'motion': [(0, 'open', 'g', 2), (.6, 'thumb', 'g', -2)],
    'stage': [(0, 'openL', 'g', -4), (.5, 'open', 'e', 4)],
    'storm': [(0, 'both', 'e', -2), (.6, 'point', 's', 3)],
    'cta': [(0, 'both', 'g', 3), (.42, 'point', 'e', -3), (.85, 'thumb', 'h', 3)],
}


def parse_marked(text):
    out = []; on = False
    for g in text.split('|'):
        ws = []
        for tok in g.split():
            start = tok.startswith('*'); end = tok.endswith('*')
            if start: on = True
            ws.append(dict(w=tok.strip('*'), hl=on))
            if end: on = False
        out.append(ws)
    return out


def spoken(script):
    return ' '.join(w['w'] for s in script for g in s['groups'] for w in g)


def estimate(script):
    t = 0
    for s in script:
        ws = [w for g in s['groups'] for w in g]
        wt = [len(re.sub(r'\W', '', w['w'])) + 2 + (3 if w['w'][-1] in ',.?!' else 0) for w in ws]
        lead = 0.08; span = s['orig'] - lead - 0.1
        k = span / sum(wt); u = t + lead
        for w, n in zip(ws, wt):
            w['s'] = u; pause = 3 * k if w['w'][-1] in ',.?!' else .4 * k
            w['e'] = u + n * k - pause; u += n * k
            letters = w['w']; dt = (w['e'] - w['s']) / len(letters)
            w['ch'] = [(c, w['s'] + i * dt, w['s'] + (i + 1) * dt) for i, c in enumerate(letters)]
        s['s'] = t; t += s['orig']; s['e'] = t
    return t


def aligned(script, path, dur=None):
    a = json.load(open(path)); a = a.get('alignment') or a
    ch, st, en = a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']
    i = 0
    for s in script:
        for g in s['groups']:
            for w in g:
                while i < len(ch) and (ch[i].isspace() or ch[i] == '['):      # skip spaces and [tone] directions
                    if ch[i] == '[': i = ch.index(']', i)
                    i += 1
                got = ''.join(ch[i:i + len(w['w'])])
                if got != w['w']: raise SystemExit(f'alignment mismatch: wanted {w["w"]!r}, got {got!r}')
                w['ch'] = [(ch[k], st[k], en[k]) for k in range(i, i + len(w['w']))]
                body = [c for c in w['ch'] if c[0].isalnum()] or w['ch']
                w['s'], w['e'] = body[0][1], body[-1][2]; i += len(w['w'])
                if len(body) > 1 and body[0][2] - body[0][1] > .3:       # a pause was counted into the first letter
                    w['s'] = body[0][2] - .08; w['ch'] = [(c, max(x, w['s']), max(y, w['s'])) for c, x, y in w['ch']]
    exact = os.path.splitext(path)[0] + '.words.json'              # from align.py
    if os.path.exists(exact):
        for w, (name, x, y) in zip((w for s in script for g in s['groups'] for w in g), json.load(open(exact))):
            if w['w'] != name: raise SystemExit('the .words.json file is from another script; run align.py again')
            let = w['w']; dt = (y - x) / len(let); w['s'], w['e'] = x, y; w['ch'] = [(c, x + i * dt, x + (i + 1) * dt) for i, c in enumerate(let)]
    first = [s['groups'][0][0]['s'] for s in script]
    for k, s in enumerate(script):
        s['s'] = 0 if k == 0 else max(first[k] - 0.10, 0)
        s['e'] = first[k + 1] - 0.10 if k + 1 < len(script) else (dur or en[-1]) + 0.6
    return script[-1]['e']


DIG = {'th': 'l', 'sh': 'u', 'ch': 'u', 'oo': 'u', 'ou': 'o', 'ow': 'o', 'ee': 'ee', 'ea': 'ee', 'ai': 'wide', 'ay': 'ee',
       'ph': 'fv', 'wh': 'u', 'er': 'mid', 'or': 'o', 'ar': 'open', 'all': 'o', 'igh': 'wide'}
ONE = dict(a='open', e='mid', i='ee', o='o', u='u', y='ee', m='mbp', b='mbp', p='mbp', f='fv', v='fv', l='l', w='u',
           r='mid', s='ee', z='ee', t='mid', d='mid', n='mid', k='mid', g='mid', c='mid', j='u', x='ee', q='u', h='mid')


def visemes(words, n):
    tr = ['rest'] * n
    for w in words:
        ch = w['ch']; low = ''.join(c[0] for c in ch).lower(); i = 0
        while i < len(low):
            for L in (3, 2):
                if low[i:i + L] in DIG: v = DIG[low[i:i + L]]; break
            else:
                L = 1; v = ONE.get(low[i])
                if low[i] == 'e' and i >= 2 and not low[i + 1:].strip(',.?!'): v = None      # silent final e
            if v:
                a, b = int(ch[i][1] * FPS), max(int(ch[min(i + L, len(ch)) - 1][2] * FPS), int(ch[i][1] * FPS) + 1)
                for f in range(a, min(b, n)):
                    if v == 'mbp' or tr[f] != 'mbp': tr[f] = v      # lip closures must stay visible
            i += L
    # drop one-frame flickers except lip closures
    for f in range(1, n - 1):
        if tr[f] not in ('mbp', tr[f - 1], tr[f + 1]): tr[f] = tr[f - 1]
    return tr


def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def back(t, s=1.25): t = min(max(t, 0), 1) - 1; return 1 + t * t * ((s + 1) * t + s)


def host(script, dur, everywhere=False):
    n = int(round(dur * FPS)); rng = random.Random(11)
    vis = visemes([w for s in script for g in s['groups'] for w in g], n)
    blink = set(); t = 1.4
    while t < dur: f = int(t * FPS); blink |= {f, f + 1, f + 2}; t += rng.uniform(2.2, 4.2)
    stress = [w['s'] for s in script for g in s['groups'] for k, w in enumerate(g) if w['hl'] and (k == 0 or not g[k - 1]['hl'])]
    segs = []
    for s in script:
        for i, (fr, pose, face, tilt) in enumerate(ACT.get(s['id'], [])):
            segs.append(dict(t=s['s'] + fr * (s['e'] - s['s']), pose=pose, face=face, tilt=tilt, first=i == 0, sid=s['id']))
    out = [None] * n; used = {}
    for i in range(n):
        t = i / FPS
        sc = next((s for s in script if s['s'] <= t < s['e']), script[-1])
        if not sc['host'] and not everywhere: continue
        k = max(j for j, g in enumerate(segs) if g['t'] <= t + 1e-6 and g['sid'] == sc['id']) if any(
            g['sid'] == sc['id'] and g['t'] <= t + 1e-6 for g in segs) else next(j for j, g in enumerate(segs) if g['sid'] == sc['id'])
        sg = segs[k]; pv = sg if sg['first'] else segs[k - 1]
        a = ease((t - sg['t']) / .34); b = back((t - sg['t']) / .42)
        pose = {}
        for side, ph in (('L', 1.3), ('R', 0)):
            p = dict(blend_arm(R_[pv['pose']][side], R_[sg['pose']][side], b)); w = list(p['w'])
            if w[1] < 2300:
                w[0] += 8 * math.sin(2 * math.pi * .6 * t + ph); w[1] += 14 * math.sin(2 * math.pi * .95 * t + ph)
                if p.get('abs') is not None: p['abs'] += 4 * math.sin(2 * math.pi * .8 * t + ph)
            p['w'] = tuple(w); pose[side] = p
        face, mouth = sg['face'], vis[i]
        hit = max([math.sin(math.pi * min(max((t - w0 + .05) / .38, 0), 1)) for w0 in stress] or [0])      # head bob on stressed words
        if hit > .45: face = {'g': 'e', 'n': 'r', 'r': 'e'}.get(face, face)
        if face == 'h' and mouth == 'rest': mouth = 'smile'
        if i in blink: face = {'n': 'b', 'r': 'rb', 'c': 'cb', 'a': 'ab', 's': 'sb', 'g': 'gb', 'e': 'rb'}.get(face, face)
        p, hid = heads.head_path(face, mouth); used[hid] = os.path.relpath(p, HERE)
        talk = mouth not in ('rest', 'smile')
        ang = pv['tilt'] + (sg['tilt'] - pv['tilt']) * a + 1.5 * math.sin(2 * math.pi * .45 * t + .6) + .8 * math.sin(2 * math.pi * 1.1 * t + 2)
        ang += .5 if talk and mouth in ('open', 'wide', 'o') else 0
        nod = 5 * math.sin(2 * math.pi * 1.6 * t) if talk else 0
        out[i] = dict(h=hid, a=re.sub(r'\s+', ' ', arms_svg(pose)),
                      b=f'translate(0,{4 * math.sin(2 * math.pi * t / 3.2):.1f}) rotate({.5 * math.sin(2 * math.pi * t / 5):.2f},1000,2200)',
                      r=f'translate(0,{nod - 26 * hit:.1f}) rotate({ang + 1.8 * hit * (1 if ang > 0 else -1):.2f},{PIVOT[0]},{PIVOT[1]})')
    return out, used


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--align'); ap.add_argument('--dur', type=float); ap.add_argument('--presenter', action='store_true', help='presenter in every scene, for a presenter-only render')
    a = ap.parse_args()
    script = json.load(open(os.path.join(HERE, 'script.json')))['scenes']
    for s in script: s['groups'] = parse_marked(s['text'])
    dur = aligned(script, a.align, a.dur) if a.align else estimate(script)
    frames, used = host(script, dur, a.presenter)
    def at(sid, word, nth=0):
        s = next(s for s in script if s['id'] == sid)
        return [w['s'] for g in s['groups'] for w in g if re.sub(r'\W', '', w['w']).lower() == word][nth]
    ev = dict(clicks=[at('regen', 'regenerate'), at('regen', 'again'), at('regen', 'again', 1), at('regen', 'credits')],
              send=next(s for s in script if s['id'] == 'prompt')['e'] - .28, ltx=at('cta', 'ltx'), comment=at('cta', 'comment'))
    scenes = [dict(id=s['id'], theme=s['theme'], host=s['host'], s=s['s'], e=s['e'],
                   groups=[[{k: w[k] for k in ('w', 'hl', 's', 'e')} for w in g] for g in s['groups']]) for s in script]
    data = dict(presenter=a.presenter, fps=FPS, dur=dur, frames=len(frames), scenes=scenes, ev=ev, heads=used, torso=torso_svg(), idle=arms_svg(D), host=frames)
    open(os.path.join(HERE, 'timeline.js'), 'w').write('window.TL=' + json.dumps(data, separators=(',', ':')) + ';')
    json.dump({k: data[k] for k in ('presenter', 'fps', 'dur', 'frames', 'scenes', 'ev')}, open(os.path.join(HERE, 'timeline.json'), 'w'), indent=1)
    print(f'{dur:.2f}s, {len(frames)} frames, {len(used)} heads')


if __name__ == '__main__': main()
