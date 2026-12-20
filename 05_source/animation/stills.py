import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from body2 import torso_svg, arms_svg, POSES
from heads import head_path
from cutout import HEAD_BOX, COLLAR_BOX
HERE = os.path.dirname(os.path.abspath(__file__))
out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
FACE = {'idle': ('n', 'smile'), 'open_palm': ('r', 'mid'), 'point_up': ('r', 'open'), 'thumbs_up': ('h', 'smile'),
        'point_left': ('l', 'smile'), 'point_right': ('rt', 'smile'), 'shrug': ('k', 'hmm'), 'wave': ('r', 'smile'),
        'both_open': ('n', 'open'), 'fist_pump': ('h', 'laugh')}
heads, frames = {}, []
for i, (name, pose) in enumerate(POSES.items(), 1):
    hp, hid = head_path(*FACE[name]); heads[hid] = hp
    frames.append(dict(out=f'{out}/pose_{i:02d}_{name}.png', torso=torso_svg(), arms=arms_svg(pose), head=hid, bodyT='', headT=''))
job = dict(width=2400, height=2200, viewBox='-200 0 2400 2200', heads=heads, headXY=HEAD_BOX[:2],
           headWH=(HEAD_BOX[2]-HEAD_BOX[0], HEAD_BOX[3]-HEAD_BOX[1]), collar=os.path.join(HERE, 'collar.png'),
           collarXY=COLLAR_BOX[:2], collarWH=(COLLAR_BOX[2]-COLLAR_BOX[0], COLLAR_BOX[3]-COLLAR_BOX[1]),
           htmlPath=os.path.join(HERE, '_stills.html'), frames=frames, background='')
json.dump(job, open(os.path.join(HERE, '_stills.json'), 'w'))
env = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
subprocess.run(['node', os.path.join(HERE, 'render.js'), os.path.join(HERE, '_stills.json')], check=True, env=env)
