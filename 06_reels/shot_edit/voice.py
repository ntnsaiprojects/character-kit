"""Generate the voiceover with your own ElevenLabs voice, with character timings for lip-sync.

The API key is never stored here. It is added by the environment's network secret (host api.elevenlabs.io, header xi-api-key),
or read from ELEVENLABS_API_KEY when you run this on your own computer.

python3 voice.py --list
python3 voice.py --voice VOICE_ID OUT_BASENAME        -> OUT_BASENAME.mp3 and OUT_BASENAME.json
"""
import argparse, base64, json, os, sys, urllib.error, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
API = 'https://api.elevenlabs.io'

def call(path, body=None):
    h = {'Content-Type': 'application/json', 'xi-api-key': os.environ.get('ELEVENLABS_API_KEY', 'set-by-network-secret')}
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers=h)
    try: return json.load(urllib.request.urlopen(r, timeout=120))
    except urllib.error.HTTPError as e: sys.exit(f'ElevenLabs {e.code}: {e.read().decode()[:400]}')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out', nargs='?'); ap.add_argument('--list', action='store_true'); ap.add_argument('--voice')
    ap.add_argument('--model', default='eleven_v4'); ap.add_argument('--speed', type=float, default=1.0); ap.add_argument('--stability', type=float, default=0.0); ap.add_argument('--similarity', type=float, default=.85); ap.add_argument('--style', type=float, default=.6); ap.add_argument('--seed', type=int)
    a = ap.parse_args()
    if a.list:
        for v in call('/v1/voices')['voices']:
            if v['category'] != 'premade': print(v['voice_id'], v['category'], v['name'])
        return
    from timeline import parse_marked
    sc = json.load(open(os.path.join(HERE, 'script.json')))['scenes']
    v3 = a.model.startswith(('eleven_v3', 'eleven_v4'))        # these follow [tone] directions
    text = ' '.join((s['tone'] + ' ' if v3 and s.get('tone') else '') + ' '.join(w['w'] for g in parse_marked(s['text']) for w in g) for s in sc)
    vs = dict(stability=a.stability, similarity_boost=a.similarity)
    if 'v4' not in a.model: vs.update(style=a.style, use_speaker_boost=True, speed=a.speed)
    body = dict(text=text, model_id=a.model, voice_settings=vs)
    if a.seed is not None: body['seed'] = a.seed
    d = call(f'/v1/text-to-speech/{a.voice}/with-timestamps?output_format=mp3_44100_128', body)
    open(a.out + '.mp3', 'wb').write(base64.b64decode(d.pop('audio_base64')))
    json.dump(d, open(a.out + '.json', 'w')); print(len(text), 'characters,', d['alignment']['character_end_times_seconds'][-1], 's')

if __name__ == '__main__': main()
