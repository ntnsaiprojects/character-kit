"""Match every script word to the recorded audio, for tight lip-sync.  python3 align.py VOICE_BASENAME  -> VOICE_BASENAME.words.json
Needs: pip install pocketsphinx (its English model is included)."""
import json, os, re, subprocess, sys
from pocketsphinx import Decoder
from timeline import parse_marked, HERE
base = sys.argv[1]
words = [w['w'] for s in json.load(open(os.path.join(HERE, 'script.json')))['scenes'] for g in parse_marked(s['text']) for w in g]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', base + '.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
d = Decoder(samprate=16000, bestpath=False, loglevel='FATAL')
for w, p in [('recolor', 'R IY K AH L ER'), ('ltx', 'EH L T IY EH K S'), ('ai', 'EY AY'), ('reworks', 'R IY W ER K S')]:
    d.lookup_word(w) or d.add_word(w, p, True)
norm = lambda w: re.sub(r"[^a-z' ]", '', w.lower().replace('-', ' ')).split()
missing = [x for w in words for x in norm(w) if not d.lookup_word(x)]
if missing: sys.exit(f'add pronunciations in align.py for: {missing}')
d.set_align_text(' '.join(x for w in words for x in norm(w))); d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
seg = [(s.start_frame / 100, (s.end_frame + 1) / 100) for s in d.seg() if s.word[0] not in '<[+(']
if len(seg) != sum(len(norm(w)) for w in words): sys.exit('some words were not found in the audio')
out = []; i = 0
for w in words: n = len(norm(w)); out.append([w, seg[i][0], seg[i + n - 1][1]]); i += n
json.dump(out, open(base + '.words.json', 'w')); print(len(out), 'words matched')
