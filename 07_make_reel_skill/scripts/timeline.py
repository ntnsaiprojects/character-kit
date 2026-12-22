"""Turn reel.json + voice.words.json into .work/timeline.js: cuts, cues, lip-sync and the character's acting for every frame.
python3 timeline.py PROJECT      without a voiceover, timings are estimated so you can preview the pictures first"""
import json, math, os, random, re, subprocess, sys
from common import KIT, FPS, load, words, bare, work
sys.path[:0] = [os.path.join(KIT, 'animation'), KIT]
from body2 import torso_svg, arms_svg, POSES, blend_arm
import heads
from cutout import PIVOT

TALK = heads.TALK_MOUTHS
heads.FACES.update({'c': ('normal', 'concerned', TALK), 'cb': ('blink', 'concerned', TALK), 'a': ('normal', 'angry', TALK), 'ab': ('blink', 'angry', TALK),
                    's': ('half', 'skeptical', TALK), 'sb': ('blink', 'skeptical', TALK), 'e': ('wide', 'raised', TALK), 'g': ('smiling', 'up_little', TALK), 'gb': ('blink', 'up_little', TALK)})
FACE = dict(neutral='n', brows_up='r', happy='h', left='l', right='rt', thinking='k', wink='w', concerned='c', angry='a', skeptical='s', excited='e', smiling='g')
BLINK = {'n': 'b', 'r': 'rb', 'c': 'cb', 'a': 'ab', 's': 'sb', 'g': 'gb', 'e': 'rb'}
D = POSES['idle']
def hand(x, y, kind, ang): return dict(w=(x, y), hand=kind, abs=ang, lift=8, bend=0)
POSE = {'idle': D, 'open': {'L': D['L'], 'R': hand(1440, 1590, 'open', 14)}, 'open_left': {'L': hand(560, 1590, 'open', -14), 'R': D['R']}, 'point': {'L': D['L'], 'R': hand(1430, 1610, 'point', 4)},
        'both': {'L': hand(545, 1620, 'open', -16), 'R': hand(1455, 1620, 'open', 16)}, 'thumb': {'L': D['L'], 'R': hand(1430, 1590, 'thumb', 2)}, 'fist': {'L': D['L'], 'R': hand(1470, 1600, 'fist', 0)}}
AUTO = {'excited': [('both', 'excited'), ('point', 'smiling')], 'disappointed': [('idle', 'skeptical'), ('open', 'concerned')], 'frustrated': [('open_left', 'angry'), ('both', 'skeptical')],
        'confident': [('point', 'smiling'), ('open', 'brows_up')], 'curious': [('open', 'thinking'), ('point', 'brows_up')], 'serious': [('idle', 'neutral'), ('point', 'concerned')],
        'amazed': [('both', 'excited'), ('open', 'brows_up')], 'warmly': [('both', 'smiling'), ('thumb', 'smiling')], None: [('open', 'smiling'), ('open_left', 'brows_up')]}


def clock(reel, proj):
    ws = words(reel); p = f'{proj}/voice.words.json'
    if os.path.exists(p):
        t = json.load(open(p))
        if [x[0] for x in t] != [w['w'] for w in ws]: sys.exit('the script changed after the voiceover was made: run voice.py again')
        for w, (_, a, b) in zip(ws, t): w['s'], w['e'] = a, b
    else:
        u = .1
        for w in ws: d = .13 + .035 * len(w['w']); w['s'], w['e'] = u, u + d; u += d + (.22 if w['w'][-1] in ',.?!' else .02)
    sc = reel['scenes']; first = [s['groups'][0][0]['s'] for s in sc]
    for k, s in enumerate(sc):
        s['s'] = 0 if k == 0 else max(first[k] - .1, 0)
        s['e'] = first[k + 1] - .1 if k + 1 < len(sc) else ws[-1]['e'] + reel.get('tail', .9)
    return sc[-1]['e'], os.path.exists(p)


def cue(s, at, extra=-.06):
    """0.5 = seconds into the scene, "word" = when it is spoken, "word#2" = its second time."""
    if isinstance(at, (int, float)): return s['s'] + at
    w, _, n = at.partition('#'); hits = [x['s'] for g in s['groups'] for x in g if bare(x['w']) == bare(w)]
    if len(hits) < int(n or 1): sys.exit(f'scene "{s["id"]}": cue word "{at}" is not in its text')
    return max(s['s'], hits[int(n or 1) - 1] + extra)


def media(proj, item, need):
    """Read a picture's size, or unpack the part of a video that is needed into frames (the renderer needs exact frames)."""
    src = os.path.join(proj, item['src'])
    if not os.path.exists(src): sys.exit(f'missing file: {item["src"]}')
    q = lambda f: subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0:s=x', f], capture_output=True, text=True, check=True).stdout.strip().split('x')
    if src.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')): item['file'] = 'file://' + os.path.abspath(src); item['pw'], item['ph'] = map(int, q(src)[:2]); return
    st, sp = item.get('start', 0), item.get('speed', 1); n = math.ceil(need * FPS) + 2
    d = os.path.join(work(proj), 'frames', re.sub(r'\W+', '_', f'{item["src"]}_{st}_{sp}_{n}_{int(os.path.getmtime(src))}'))
    if not os.path.isdir(d):
        os.makedirs(d); subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(st), '-i', src, '-an', '-vf', f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale='if(gt(iw,ih),min(iw,2000),min(iw,1100))':-2", '-frames:v', str(n), '-q:v', '3', f'{d}/%05d.jpg'], check=True)
    got = len(os.listdir(d))
    if not got: sys.exit(f'{item["src"]}: no frames after {st}s')
    if got < need * FPS - 3: print(f'WARNING {item["src"]}: only {got / FPS:.1f}s of footage for a {need:.1f}s slot, its last frame will freeze')
    item['frames'] = 'file://' + os.path.abspath(d); item['count'] = got; item['pw'], item['ph'] = map(int, q(f'{d}/00001.jpg')[:2])


DIG = {'th': 'l', 'sh': 'u', 'ch': 'u', 'oo': 'u', 'ou': 'o', 'ow': 'o', 'ee': 'ee', 'ea': 'ee', 'ai': 'wide', 'ay': 'ee', 'ph': 'fv', 'wh': 'u', 'er': 'mid', 'or': 'o', 'ar': 'open', 'all': 'o', 'igh': 'wide'}
ONE = dict(a='open', e='mid', i='ee', o='o', u='u', y='ee', m='mbp', b='mbp', p='mbp', f='fv', v='fv', l='l', w='u', r='mid', s='ee', z='ee', t='mid', d='mid', n='mid', k='mid', g='mid', c='mid', j='u', x='ee', q='u', h='mid')


def visemes(reel, n):
    tr = ['rest'] * n; say = {k.lower(): v for k, v in reel.get('say', {}).items() if not v.isupper()}
    for w in words(reel):
        low = say.get(bare(w['w']), re.sub(r'[^a-z]', '', w['w'].lower())) or 'a'; dt = (w['e'] - w['s']) / len(low); i = 0
        while i < len(low):
            for L in (3, 2):
                if low[i:i + L] in DIG: v = DIG[low[i:i + L]]; break
            else:
                L = 1; v = ONE.get(low[i])
                if low[i] == 'e' and i >= 2 and i == len(low) - 1: v = None                      # silent final e
            if v:
                a = int((w['s'] + i * dt) * FPS); b = max(int((w['s'] + (i + L) * dt) * FPS), a + 1)
                for f in range(a, min(b, n)):
                    if v == 'mbp' or tr[f] != 'mbp': tr[f] = v                                    # closed lips on m, b, p must stay visible
            i += L
    for f in range(1, n - 1):
        if tr[f] not in ('mbp', tr[f - 1], tr[f + 1]): tr[f] = tr[f - 1]
    return tr


def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def back(t, s=1.25): t = min(max(t, 0), 1) - 1; return 1 + t * t * ((s + 1) * t + s)


def host(reel, dur):
    n = round(dur * FPS); rng = random.Random(11); vis = visemes(reel, n); blink = set(); t = 1.4; segs = []; out = [None] * n; used = {}
    while t < dur: f = int(t * FPS); blink |= {f, f + 1, f + 2}; t += rng.uniform(2.2, 4.2)
    stress = [w['s'] for s in reel['scenes'] for g in s['groups'] for k, w in enumerate(g) if w['hl'] and (k == 0 or not g[k - 1]['hl'])]
    for si, s in enumerate(reel['scenes']):
        act = s.get('acting')
        if not act:
            pair = AUTO.get((s.get('tone') or '').strip('[] ').lower(), AUTO[None]); act = [[0, *pair[0]]] + ([[s['groups'][len(s['groups']) // 2][0]['s'] - s['s'], *pair[1]]] if s['e'] - s['s'] > 1.8 else [])
        for i, (at, pose, face, *tilt) in enumerate(act):
            if pose not in POSE or face not in FACE: sys.exit(f'scene "{s["id"]}": unknown pose or face {pose}/{face}. Poses: {", ".join(POSE)}. Faces: {", ".join(FACE)}')
            segs.append(dict(t=cue(s, at), pose=pose, face=FACE[face], tilt=tilt[0] if tilt else (3 if (si + i) % 2 else -3), first=i == 0, sid=s['id']))
    for i in range(n):
        t = i / FPS; sc = next((s for s in reel['scenes'] if s['s'] <= t < s['e']), reel['scenes'][-1])
        if sc.get('host', 'big') == 'none': continue
        mine = [j for j, g in enumerate(segs) if g['sid'] == sc['id']]; k = max([j for j in mine if segs[j]['t'] <= t + 1e-6] or mine[:1]); sg = segs[k]; pv = sg if sg['first'] else segs[k - 1]
        a = ease((t - sg['t']) / .34); b = back((t - sg['t']) / .42); pose = {}
        for side, ph in (('L', 1.3), ('R', 0)):
            p = dict(blend_arm(POSE[pv['pose']][side], POSE[sg['pose']][side], b)); w = list(p['w'])
            if w[1] < 2300:
                w[0] += 8 * math.sin(2 * math.pi * .6 * t + ph); w[1] += 14 * math.sin(2 * math.pi * .95 * t + ph)
                if p.get('abs') is not None: p['abs'] += 4 * math.sin(2 * math.pi * .8 * t + ph)
            p['w'] = tuple(w); pose[side] = p
        face, mouth = sg['face'], vis[i]; hit = max([math.sin(math.pi * min(max((t - w0 + .05) / .38, 0), 1)) for w0 in stress] or [0])      # head bob on highlighted words
        if hit > .45: face = {'g': 'e', 'n': 'r', 'r': 'e'}.get(face, face)
        if face == 'h' and mouth == 'rest': mouth = 'smile'
        if i in blink: face = BLINK.get(face, face)
        p, hid = heads.head_path(face, mouth); used[hid] = 'file://' + os.path.abspath(p); talk = mouth not in ('rest', 'smile')
        ang = pv['tilt'] + (sg['tilt'] - pv['tilt']) * a + 1.5 * math.sin(2 * math.pi * .45 * t + .6) + .8 * math.sin(2 * math.pi * 1.1 * t + 2) + (.5 if mouth in ('open', 'wide', 'o') else 0)
        nod = 5 * math.sin(2 * math.pi * 1.6 * t) if talk else 0
        out[i] = dict(h=hid, a=re.sub(r'\s+', ' ', arms_svg(pose)), b=f'translate(0,{4 * math.sin(2 * math.pi * t / 3.2):.1f}) rotate({.5 * math.sin(2 * math.pi * t / 5):.2f},1000,2200)',
                      r=f'translate(0,{nod - 26 * hit:.1f}) rotate({ang + 1.8 * hit * (1 if ang > 0 else -1):.2f},{PIVOT[0]},{PIVOT[1]})')
    return out, used


def build(proj):
    reel = load(proj); dur, voiced = clock(reel, proj); fx = []; scenes = []
    for k, s in enumerate(reel['scenes']):
        if k: fx.append(['whoosh', s['s'] - .14])
        items = []
        for it in s.get('show', []):
            it = dict(it); it['s'] = s['s'] if it.get('at', 0) == 0 else cue(s, it['at'])
            for key in ('mark_at', 'send_at'):
                if key in it: it[key] = cue(s, it[key])
            if 'cues' in it: it['cues'] = [cue(s, c) for c in it['cues']]
            items.append(it)
        for it in items:
            later = [o['s'] for o in items if o.get('slot') == it.get('slot') and o['s'] > it['s']]; it['e'] = min(later + [s['e']])
            if 'hit' in it:                                                 # "hit": [clip second, "word"] lands that moment of the clip on the word
                it['start'] = it['hit'][0] - (cue(s, it['hit'][1], 0) - it['s']) * it.get('speed', 1)
                if it['start'] < 0: sys.exit(f'scene "{s["id"]}": the clip needs {-it["start"]:.1f}s more before its key moment. Start it later, or lower its speed')
            if 'src' in it: media(proj, it, it['e'] - it['s'])
            if it['s'] > s['s'] + .05: fx.append(['pop', it['s']])
            if it['type'] == 'prompt':
                end = it.setdefault('send_at', it['e'] - .3); fx += [['key', it['s'] + .15 + i * .075] for i in range(int(max(0, end - it['s'] - .4) / .075))] + [['click', end]]
            fx += [['pop', c] for c in it.get('cues', [])] + ([['pop', it['mark_at']]] if 'mark_at' in it else []) + ([['ding', it['s']]] if it['type'] == 'cta' else [])
        scenes.append(dict(id=s['id'], theme=s.get('theme', ('light', 'dark', 'orange')[k % 3]), host=s.get('host', 'big'), title=s.get('title'), s=s['s'], e=s['e'], show=items, groups=[[{q: w[q] for q in ('w', 'hl', 's', 'e')} for w in g] for g in s['groups']]))
    frames, used = host(reel, dur)
    tl = dict(fps=FPS, dur=dur, frames=len(frames), accent=reel.get('accent', '#0a86ff'), scenes=scenes, fx=fx, voiced=voiced, music=reel.get('music'), music_volume=reel.get('music_volume', .08))
    json.dump(tl, open(f'{work(proj)}/timeline.json', 'w'), indent=1)
    open(f'{work(proj)}/timeline.js', 'w').write('window.TL=' + json.dumps(dict(tl, heads=used, torso=torso_svg(), idle=arms_svg(D), host=frames, collar='file://' + os.path.abspath(os.path.join(KIT, 'animation', 'collar.png')))) + ';')
    print(f'{dur:.1f}s, {len(frames)} frames, {len(scenes)} scenes, {"real voice timings" if voiced else "ESTIMATED timings (no voiceover yet)"}')


if __name__ == '__main__': build(sys.argv[1])
