"""Original sound effects placed on the cuts and actions, mixed under the voiceover.  python3 sfx.py OUT.wav [--voice voice.mp3]"""
import argparse, json, os, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--voice'); a = ap.parse_args()
tl = json.load(open(os.path.join(HERE, 'timeline.json'))); n = int(tl['dur'] * SR); mix = np.zeros(n + SR); rng = np.random.default_rng(3)

def add(t, s, g):
    i = max(0, int(t * SR)); s = s[:max(0, len(mix) - i)]; mix[i:i + len(s)] += s * g
def tt(d): return np.arange(int(d * SR)) / SR
def noise(d, lo, hi):
    m = int(d * SR); F = np.fft.rfft(rng.standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR); F *= np.exp(-((np.log2(np.maximum(f, 1)) - np.log2((lo * hi) ** .5)) / np.log2(hi / lo)) ** 2 * 2); s = np.fft.irfft(F, m); return s / np.abs(s).max()
def whoosh():
    d = .42; t = tt(d); k = t / d; return (noise(d, 250, 1200) * (1 - k) + noise(d, 1200, 6000) * k) * np.sin(np.pi * k) ** 2
def click(): t = tt(.05); return noise(.05, 1500, 7000) * np.exp(-t * 160) + .6 * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 120)
def pop(f=520): t = tt(.13); return np.sin(2 * np.pi * (f * t + 900 * t ** 2)) * np.exp(-t * 34) * np.minimum(t * 400, 1)
def key(): t = tt(.03); return noise(.03, 1800, 6500) * np.exp(-t * 220)
def coin(): t = tt(.32); return (np.sin(2 * np.pi * 310 * t) + .5 * np.sin(2 * np.pi * 233 * t)) * np.exp(-t * 12) * np.minimum(t * 300, 1) * .6
def rain(d): t = tt(d); return noise(d, 1200, 8000) * np.minimum(np.minimum(t * 5, (d - t) * 5), 1)

sc = {s['id']: s for s in tl['scenes']}; ev = tl['ev']
word = lambda sid, w, k=0: [x['s'] for g in sc[sid]['groups'] for x in g if x['w'].strip(',.?!').lower() == w][k]
for s in tl['scenes'][1:]: add(s['s'] - .14, whoosh(), .20)
for c in ev['clicks']: add(c, click(), .5); add(c + .05, coin(), .16)
add(ev['send'], click(), .5); add(ev['send'] + .06, whoosh(), .14)
t = word('prompt', 'and')
while t < ev['send'] - .3: add(t, key(), .13 + .05 * rng.random()); t += rng.uniform(.05, .10)
t = word('oneframe', 'and') + .1
while t < sc['oneframe']['e'] - .7: add(t, key(), .13 + .05 * rng.random()); t += rng.uniform(.05, .09)
for sid, w in [('examples', 'color'), ('cat', 'reworks'), ('cat', 'any'), ('cat', 'or'), ('stage', 'prop'), ('stage', 'outfit'), ('launch', 'shot')]: add(word(sid, w) - .04, pop(), .22)
t = word('storm', 'stormy'); add(t, rain(sc['storm']['e'] - t), .10)
add(ev['comment'], pop(440), .22); add(ev['ltx'], pop(620), .32); add(ev['ltx'] + .09, pop(930), .22)
mix = mix[:n]
if a.voice:
    v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', a.voice, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)[:n]
    v = v / np.abs(v).max() * .82; mix = mix * .62; mix[:len(v)] += v
mix = np.tanh(mix * 1.05); pk = np.abs(mix).max(); mix = mix / max(pk, .9) * .9 if a.voice else mix
with wave.open(a.out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print('peak', round(float(np.abs(mix).max()), 2))
