"""Animate the character from a simple timeline script.

python3 animate.py OUT_DIR [--audio voice.wav] [--fps 30]

Edit SCRIPT below: each segment = (start_sec, end_sec, {options})
  pose  : idle | open_palm | point_up | thumbs_up | point_left | point_right | shrug | wave | both_open | fist_pump
  face  : n (neutral) | r (brows up) | h (happy eyes) | l (look left) | rt (look right) | k (thinking) | w (wink)
  talk  : True -> mouth moves (random visemes, or follows the --audio loudness)
  mouth : mouth to hold when not talking (smile, rest, hmm, smirk, laugh, o, ...)
  tilt  : head tilt in degrees for this segment (negative = toward viewer-left)
"""
import os, sys, json, math, random, subprocess, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from body2 import torso_svg, arms_svg, POSES, blend_arm
from heads import head_path, FACES
from cutout import HEAD_BOX, COLLAR_BOX, PIVOT

HERE = os.path.dirname(os.path.abspath(__file__))

SCRIPT = [
    (0.0, 2.2, dict(pose='wave', face='r', talk=True, tilt=2)),
    (2.2, 5.2, dict(pose='open_palm', face='n', talk=True)),
    (5.2, 8.6, dict(pose='point_left', face='l', talk=True, tilt=-3)),
    (8.6, 10.8, dict(pose='point_up', face='r', talk=True, tilt=1.5)),
    (10.8, 12.8, dict(pose='shrug', face='k', talk=False, mouth='hmm', tilt=-2.5)),
    (12.8, 14.8, dict(pose='both_open', face='n', talk=True)),
    (14.8, 16.6, dict(pose='thumbs_up', face='h', talk=False, mouth='smile', tilt=2)),
    (16.6, 18.0, dict(pose='idle', face='w', talk=False, mouth='smirk')),
]

VISEMES_SOFT = ['mbp', 'mid', 'rest', 'fv', 'l', 'ee', 'u']
VISEMES_LOUD = ['open', 'wide', 'o', 'ee', 'mid', 'open']


def ease(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def ease_back(t, s=1.25):
    """ease-out with a little overshoot, then settle"""
    t = min(max(t, 0), 1) - 1
    return 1 + t * t * ((s + 1) * t + s)


def seg_at(t):
    for i, s in enumerate(SCRIPT):
        if s[0] <= t < s[1]: return i
    return len(SCRIPT) - 1


def random_talk(n_frames, fps, rng):
    """viseme per frame: syllables of 2-4 frames, short pauses between words."""
    out = []
    while len(out) < n_frames:
        word = rng.randint(2, 5)
        for _ in range(word):
            v = rng.choice(VISEMES_LOUD if rng.random() < 0.45 else VISEMES_SOFT)
            out += [v] * rng.randint(2, 4)
        out += ['rest'] * rng.randint(2, 5)
    return out[:n_frames]


def audio_talk(path, n_frames, fps, rng):
    tmp = os.path.join(HERE, '_audio.raw')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', tmp], check=True)
    a = np.fromfile(tmp, np.int16).astype(float) / 32768
    hop = 16000 / fps
    rms = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) for i in range(n_frames)])
    ref = np.percentile(rms[rms > 0], 95) if (rms > 0).any() else 1
    lv = rms / ref
    out = []; prev = 'rest'; hold = 0
    for x in lv:
        if hold > 0:
            out.append(prev); hold -= 1; continue
        if x < 0.12: v = 'rest'
        elif x < 0.35: v = rng.choice(['mbp', 'mid', 'fv', 'l', 'u'])
        elif x < 0.65: v = rng.choice(['mid', 'ee', 'o', 'l'])
        else: v = rng.choice(['open', 'wide', 'o', 'ee'])
        out.append(v); prev = v; hold = 1
    return out, len(a) / 16000


def build(out_dir, fps=30, audio=None, width=1200, seed=7):
    rng = random.Random(seed)
    out_dir = os.path.abspath(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    frames_dir = os.path.join(out_dir, 'frames'); os.makedirs(frames_dir, exist_ok=True)
    dur = SCRIPT[-1][1]
    talk_track = None
    if audio:
        n = int(math.ceil(dur * fps))
        talk_track, adur = audio_talk(audio, int(math.ceil(max(dur, adur if False else dur) * fps)), fps, rng)
    n = int(round(dur * fps))
    if talk_track is None:
        talk_track = random_talk(n, fps, rng)
    # blinks
    blink = set(); t = rng.uniform(1.2, 2.5)
    while t < dur:
        f0 = int(t * fps); blink.update([f0, f0 + 1, f0 + 2]); t += rng.uniform(2.4, 4.6)

    torso = torso_svg()
    heads = {}
    frames = []
    trans = 0.38  # seconds for gesture transitions
    for i in range(n):
        t = i / fps
        si = seg_at(t); s0, s1, sg = SCRIPT[si]
        prev = SCRIPT[si - 1][2] if si > 0 else sg
        k = ease((t - s0) / trans) if si > 0 else 1.0
        kb = ease_back((t - s0) / (trans * 1.25)) if si > 0 else 1.0
        pa, pb = POSES[prev['pose']], POSES[sg['pose']]
        pose = {side: blend_arm(pa[side], pb[side], kb) for side in 'LR'}
        # liveliness: small drift of raised hands, waving
        for side in 'LR':
            a = dict(pose[side]); w = list(a['w'])
            if w[1] < 2300:
                ph = 1.3 if side == 'L' else 0.0
                w[0] += 7 * math.sin(2 * math.pi * 0.55 * t + ph)
                w[1] += 9 * math.sin(2 * math.pi * 0.8 * t + ph) * (1 if sg.get('talk') else 0.5)
            if sg['pose'] == 'wave' and side == 'R':
                a['off'] = a.get('off', 0) + 16 * math.sin(2 * math.pi * 2.2 * t) * k
                w[0] += 14 * math.sin(2 * math.pi * 2.2 * t) * k
            a['w'] = tuple(w); pose[side] = a
        # face + mouth
        face = sg.get('face', 'n')
        if sg.get('talk'):
            mouth = talk_track[i]
            if mouth == 'rest' and face in ('n', 'r', 'l', 'rt'):
                mouth = 'smile_closed' if rng.random() < 0.0 else 'rest'
        else:
            mouth = sg.get('mouth', 'smile')
        if i in blink and face in ('n', 'r', 'l', 'rt'):
            face = 'b' if face in ('n', 'l', 'rt') else 'rb'
        hp, hid = head_path(face, mouth)
        heads[hid] = hp
        # head + body motion
        tilt_prev = prev.get('tilt', 0); tilt = sg.get('tilt', 0)
        base_tilt = tilt_prev + (tilt - tilt_prev) * k
        amp = 1.0 if sg.get('talk') else 0.45
        wob = amp * (1.3 * math.sin(2 * math.pi * 0.43 * t + 0.6) + 0.7 * math.sin(2 * math.pi * 1.07 * t + 2.1))
        # little nods on syllable starts
        if sg.get('talk') and i > 0 and talk_track[i] != talk_track[i - 1] and talk_track[i] in ('open', 'wide', 'o'):
            wob += 0.4
        ang = base_tilt + wob
        breathe = 4.0 * math.sin(2 * math.pi * t / 3.4)
        def lean_of(pname):
            p = POSES[pname]
            ln = 0.0
            if p['L']['w'][1] < 2300: ln -= 1.0 if p['L']['w'][0] < 450 else 0.4
            if p['R']['w'][1] < 2300: ln += 1.0 if p['R']['w'][0] > 1550 else 0.4
            return ln
        lean = lean_of(prev['pose']) + (lean_of(sg['pose']) - lean_of(prev['pose'])) * k
        sway = 0.45 * math.sin(2 * math.pi * t / 5.3) + 1.3 * lean
        ang -= 0.6 * lean
        bodyT = f'translate(0,{breathe:.2f}) rotate({sway:.3f},1000,2200)'
        headT = f'rotate({ang:.3f},{PIVOT[0]},{PIVOT[1]})'
        frames.append(dict(out=os.path.join(frames_dir, f'f{i:05d}.png'), arms=arms_svg(pose), head=hid,
                           bodyT=bodyT, headT=headT, torso=torso if i == 0 else None))
    for fr in frames:
        if fr['torso'] is None: del fr['torso']
    height = int(width * 2200 / 2400)
    job = dict(width=width, height=height, viewBox='-200 0 2400 2200', heads=heads,
               headXY=HEAD_BOX[:2], headWH=(HEAD_BOX[2] - HEAD_BOX[0], HEAD_BOX[3] - HEAD_BOX[1]),
               collar=os.path.join(HERE, 'collar.png'), collarXY=COLLAR_BOX[:2],
               collarWH=(COLLAR_BOX[2] - COLLAR_BOX[0], COLLAR_BOX[3] - COLLAR_BOX[1]),
               htmlPath=os.path.join(out_dir, '_page.html'), frames=frames, background='')
    jp = os.path.join(out_dir, '_job.json')
    json.dump(job, open(jp, 'w'))
    env = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
    subprocess.run(['node', os.path.join(HERE, 'render.js'), jp], check=True, env=env)
    return frames_dir, n, width, height


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--audio'); ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--width', type=int, default=1200)
    a = ap.parse_args()
    print(build(a.out, a.fps, a.audio, a.width))
