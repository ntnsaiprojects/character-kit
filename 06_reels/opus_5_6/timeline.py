"""Voice timings -> scenes, lip-sync and gestures (timeline.js / timeline.json).   python3 timeline.py VOICE.json"""
import importlib.util, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SHOT = os.path.join(HERE, '..', 'shot_edit')
spec = importlib.util.spec_from_file_location('shot_timeline', os.path.join(SHOT, 'timeline.py')); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
T.HERE = HERE
SAY = {'5.6.': 'five point six', '5.6': 'five point six', '144': 'one forty four'}      # how numbers are spoken, for the mouth shapes
T.ACT = {   # (fraction of the scene, pose, face, tilt)
    'hook': [(0, 'openL', 's', -4), (.38, 'point', 's', 3), (.72, 'both', 'e', -2)],
    'code': [(0, 'open', 'g', 3), (.3, 'point', 'e', -3), (.62, 'thumb', 'g', 3)],
    'slowmo': [(0, 'both', 'g', -3), (.38, 'openL', 'e', 3), (.62, 'open', 'e', -3), (.82, 'both', 'e', 3)],
    'price': [(0, 'open', 's', -3), (.17, 'thumb', 'g', 3), (.36, 'openL', 'g', -3), (.55, 'both', 'e', 2), (.78, 'point', 'g', -3)],
    'twist': [(0, 'idle', 's', -5), (.36, 'point', 's', 4), (.62, 'both', 'g', -2)],
    'cta': [(0, 'open', 'g', 3), (.28, 'point', 'e', -3), (.72, 'thumb', 'h', 3)],
}
script = json.load(open(os.path.join(HERE, 'script.json')))['scenes']
for s in script: s['groups'] = T.parse_marked(s['text'])
dur = T.aligned(script, sys.argv[1]) + .5; script[-1]['e'] = dur
for s in script:
    for g in s['groups']:
        for w in g:
            if w['w'] in SAY: p = SAY[w['w']]; d = (w['e'] - w['s']) / len(p); w['ch'] = [(c, w['s'] + i * d, w['s'] + (i + 1) * d) for i, c in enumerate(p)]
frames, used = T.host(script, dur)
scenes = [dict(id=s['id'], host=s['host'], s=s['s'], e=s['e'], groups=[[{k: w[k] for k in ('w', 'hl', 's', 'e')} for w in g] for g in s['groups']]) for s in script]
base = dict(fps=T.FPS, dur=dur, frames=len(frames), scenes=scenes)
json.dump(base, open(os.path.join(HERE, 'timeline.json'), 'w'), indent=1)
open(os.path.join(HERE, 'timeline.js'), 'w').write('window.TL=' + json.dumps(dict(base, heads=used, torso=T.torso_svg(), host=frames), separators=(',', ':')) + ';')
print(f'{dur:.2f}s, {len(frames)} frames'); print(*(f"{s['id']} {s['s']:.2f}" for s in scenes))
