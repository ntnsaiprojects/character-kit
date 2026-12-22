"""Make the voiceover at its natural speed: Eleven v4, the app's own starting settings, and no stretching or pause cutting.

python3 voice.py --voice VOICE_ID OUT_BASENAME [--stability 0.5] [--seed 1]   -> OUT_BASENAME.mp3 and OUT_BASENAME.json
The API key comes from the environment's network secret, or from ELEVENLABS_API_KEY on your own computer.
"""
import argparse, base64, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'shot_edit'))
from timeline import parse_marked
import importlib.util as u; _s = u.spec_from_file_location("shot_voice", os.path.join(HERE, "..", "shot_edit", "voice.py")); _m = u.module_from_spec(_s); _s.loader.exec_module(_m); call = _m.call
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--voice', required=True); ap.add_argument('--model', default='eleven_v4')
ap.add_argument('--stability', type=float, default=.5); ap.add_argument('--similarity', type=float, default=.75); ap.add_argument('--seed', type=int)
a = ap.parse_args()
scenes = json.load(open(os.path.join(HERE, 'script.json')))['scenes']
text = ' '.join((s['tone'] + ' ' if s.get('tone') else '') + ' '.join(w['w'] for g in parse_marked(s['text']) for w in g) for s in scenes)
body = dict(text=text, model_id=a.model, voice_settings=dict(stability=a.stability, similarity_boost=a.similarity))
if a.seed is not None: body['seed'] = a.seed
d = call(f'/v1/text-to-speech/{a.voice}/with-timestamps?output_format=mp3_44100_128', body)
open(a.out + '.mp3', 'wb').write(base64.b64decode(d.pop('audio_base64'))); json.dump(d, open(a.out + '.json', 'w'))
print(len(text), 'characters,', d['alignment']['character_end_times_seconds'][-1], 's')
