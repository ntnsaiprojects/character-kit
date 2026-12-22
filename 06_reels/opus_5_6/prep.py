"""source.js for the "this reel" scene: the reel's own code and voice waveform.   python3 prep.py VOICE.mp3"""
import json, os, subprocess, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); dur = json.load(open(H + '/timeline.json'))['dur']
x = np.abs(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(float))
x = np.pad(x[:int(dur * 8000)], (0, max(0, int(dur * 8000) - len(x)))); p = [float(c.max()) for c in np.array_split(x, 200)]
code = [l[:78].replace('&', '&amp;').replace('<', '&lt;') for l in open(H + '/app.js').read().split('\n')]
open(H + '/source.js', 'w').write('window.SRC=' + json.dumps(dict(code=code, peaks=[round(v / max(p), 3) for v in p], slots=sorted(os.listdir(H + '/_f')))) + ';')
