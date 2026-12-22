"""Make the voiceover and time every word.

python3 voice.py PROJECT              generate with ElevenLabs, using "voice" in reel.json (spends credits)
python3 voice.py PROJECT --use F.mp3  use a file you exported from the ElevenLabs website or recorded yourself
python3 voice.py PROJECT --retime     redo the speed and timings on the take you already have (free)

Writes voice_raw.mp3 (untouched take), voice.wav (the same take at voice.tempo, 1.25x by default) and voice.words.json.
The API key is read from ELEVENLABS_API_KEY, or added by the environment as the header xi-api-key. Never write it in a file.
"""
import argparse, base64, json, os, re, subprocess, sys, urllib.error, urllib.request, wave
from common import load, words, bare


def say(reel):
    """What is sent to ElevenLabs: the script with its [tone] directions, without caption marks."""
    v = reel['voice']; tags = v.get('model', 'eleven_v4').startswith(('eleven_v3', 'eleven_v4'))
    return ' '.join((s['tone'] + ' ' if tags and s.get('tone') else '') + ' '.join(w['w'] for g in s['groups'] for w in g) for s in reel['scenes'])


def generate(reel, proj):
    v = reel['voice']; model = v.get('model', 'eleven_v4')
    vid = v.get('voice_id') or os.environ.get('REEL_VOICE_ID') or sys.exit('set voice.voice_id in reel.json')
    body = dict(text=say(reel), model_id=model)
    st = {k: v[k] for k in ('stability', 'similarity_boost', 'style', 'use_speaker_boost', 'speed') if k in v}
    if model.startswith('eleven_v4'): st = {k: x for k, x in st.items() if k in ('stability', 'similarity_boost')}      # v4 has no style or speed
    if st: body['voice_settings'] = st                          # nothing given = the settings saved on the voice itself
    if 'seed' in v: body['seed'] = v['seed']
    r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128', data=json.dumps(body).encode(),
                               headers={'Content-Type': 'application/json', 'xi-api-key': os.environ.get('ELEVENLABS_API_KEY', 'set-by-environment')})
    try: d = json.load(urllib.request.urlopen(r, timeout=300))
    except urllib.error.HTTPError as e: sys.exit(f'ElevenLabs {e.code}: {e.read().decode()[:400]}')
    open(f'{proj}/voice_raw.mp3', 'wb').write(base64.b64decode(d['audio_base64']))
    json.dump(d.get('alignment'), open(f'{proj}/voice_raw.json', 'w')); print(len(body['text']), 'characters sent to', model, st or '(saved voice settings)')


def speed_up(proj, tempo):
    """Play the finished take faster, evenly and at the same pitch, like the 1.25x button in a player. Pauses are never cut."""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{proj}/voice_raw.mp3', '-af', f'atempo={tempo}', '-ac', '1', '-ar', '48000', f'{proj}/voice.wav'], check=True)
    with wave.open(f'{proj}/voice.wav') as w: print(f'{w.getnframes() / w.getframerate():.1f}s at {tempo}x')


def from_api(reel, proj, tempo):
    """Word times from ElevenLabs' own character timings."""
    p = f'{proj}/voice_raw.json'; a = json.load(open(p)) if os.path.exists(p) else None
    if not a: return None
    ch, st, en = a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']; i = 0; out = []
    for w in words(reel):
        while i < len(ch) and (ch[i].isspace() or ch[i] == '['):
            if ch[i] == '[': i = ch.index(']', i)
            i += 1
        n = len(w['w'])
        if ''.join(ch[i:i + n]) != w['w']: return None
        k = [j for j in range(i, i + n) if ch[j].isalnum()] or [i]
        out.append([w['w'], round(st[k[0]] / tempo, 3), round(en[k[-1]] / tempo, 3)]); i += n
    return out


def align(reel, proj):
    """Match the words to the sound itself (pocketsphinx, offline). Tighter lip-sync, and works for any audio file."""
    try: from pocketsphinx import Decoder
    except ImportError: print('pocketsphinx is not installed, skipping the fine alignment'); return None
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{proj}/voice.wav', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    d = Decoder(samprate=16000, bestpath=False, loglevel='FATAL'); table = {k.lower(): x for k, x in reel.get('say', {}).items()}; seq = []
    for w in words(reel):
        key = bare(w['w']); s = table.get(key)
        if s and s.isupper(): name = re.sub(r'\W', '', key) + '_x'; d.lookup_word(name) or d.add_word(name, s, True); seq.append([name])      # "say": {"ltx": "EH L T IY EH K S"}
        else: seq.append(re.sub(r"[^a-z' ]", ' ', s.lower() if s else w['w'].lower()).split())                                                   # "say": {"5.6": "five point six"}
    bad = sorted({w['w'] for w, q in zip(words(reel), seq) if not q or any(not d.lookup_word(x) for x in q)})
    if bad: print('add these to "say" in reel.json (sounds like, or ARPAbet in capitals):', ', '.join(bad)); return None
    try:
        d.set_align_text(' '.join(x for q in seq for x in q)); d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
        seg = [(s.start_frame / 100, (s.end_frame + 1) / 100) for s in d.seg() if s.word[0] not in '<[+(']
    except Exception as e: print('alignment failed:', e); return None
    if len(seg) != sum(map(len, seq)): print('alignment failed: the audio does not match the script'); return None
    out = []; i = 0
    for w, q in zip(words(reel), seq): out.append([w['w'], seg[i][0], seg[i + len(q) - 1][1]]); i += len(q)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('proj'); ap.add_argument('--use'); ap.add_argument('--retime', action='store_true'); a = ap.parse_args()
    reel = load(a.proj)
    if a.use:
        if os.path.exists(f'{a.proj}/voice_raw.json'): os.remove(f'{a.proj}/voice_raw.json')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.use, '-c:a', 'libmp3lame', '-b:a', '320k', f'{a.proj}/voice_raw.mp3'], check=True)
    elif not a.retime: generate(reel, a.proj)
    tempo = reel['voice'].get('tempo', 1.25); speed_up(a.proj, tempo); t = align(reel, a.proj); src = 'matched to the audio'
    if not t: t = from_api(reel, a.proj, tempo); src = "from ElevenLabs' timings"
    if not t: sys.exit('no word timings: fix the messages above, then run again with --retime')
    json.dump(t, open(f'{a.proj}/voice.words.json', 'w')); print(len(t), 'words timed,', src, f'| {len(t) / t[-1][2]:.1f} words per second')
