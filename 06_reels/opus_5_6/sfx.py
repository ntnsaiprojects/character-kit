"""Original sound effects and a quiet music bed under the voiceover.   python3 sfx.py VOICE.mp3 OUT.wav"""
import json, os, subprocess, sys, wave
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; tl = json.load(open(H + '/timeline.json')); n = int(tl['dur'] * SR); fx = np.zeros(n + SR * 2); mu = np.zeros(n + SR * 2); rng = np.random.default_rng(5)
SC = {s['id']: s for s in tl['scenes']}
def at(sid, w, k=0): return [x['s'] for g in SC[sid]['groups'] for x in g if x['w'].strip('.,!?').lower() == w][k]
def put(buf, t, s, g): i = max(0, int(t * SR)); s = s[:len(buf) - i]; buf[i:i + len(s)] += s * g
def tt(d): return np.arange(int(d * SR)) / SR
def noise(d, lo, hi):
    m = int(d * SR); F = np.fft.rfft(rng.standard_normal(m)); f = np.maximum(np.fft.rfftfreq(m, 1 / SR), 1); F *= np.exp(-(np.log2(f / (lo * hi) ** .5) / np.log2(hi / lo)) ** 2 * 2); s = np.fft.irfft(F, m); return s / np.abs(s).max()
def whoosh(d=.4): k = tt(d) / d; return (noise(d, 250, 1200) * (1 - k) + noise(d, 1200, 6000) * k) * np.sin(np.pi * k) ** 2
def pop(f=520): t = tt(.13); return np.sin(2 * np.pi * (f * t + 900 * t ** 2)) * np.exp(-t * 34) * np.minimum(t * 400, 1)
def click(): t = tt(.05); return noise(.05, 1500, 7000) * np.exp(-t * 160)
def ding(f): t = tt(.7); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7) * np.minimum(t * 300, 1)
for s in tl['scenes'][1:]: put(fx, s['s'] - .16, whoosh(), .20)
d = at('redwood', 'atoms') - at('redwood', 'forest'); t = tt(d); put(fx, at('redwood', 'forest'), noise(d, 300, 2500) * (t / d) ** 2 * np.minimum((d - t) * 12, 1), .16)      # the zoom
t = tt(.5); put(fx, at('slowmo', 'water'), noise(.5, 400, 5000) * np.exp(-t * 11), .24); put(fx, at('slowmo', 'match') - .06, noise(.5, 900, 7000) * np.minimum(t * 12, 1) * np.exp(-t * 5), .2)
for q in (0, .11, .19, .33, .42): put(fx, at('slowmo', 'popcorn') + q, pop(300 + 400 * rng.random()), .2)
q = SC['puzzle']['s'] + .2
while q < at('puzzle', 'did'): put(fx, q, click(), .10 + .05 * rng.random()); q += rng.uniform(.12, .26)
t = tt(.35); put(fx, at('puzzle', 'never'), np.sin(2 * np.pi * 196 * t) * np.exp(-t * 10), .2)
for i, f in enumerate((784, 988, 1175)): put(fx, at('puzzle', 'five') + i * .09, ding(f), .10)
for w in ('golden', 'blender', 'just', 'clicking'): put(fx, at('bridge', w) - .04, click(), .35)
put(fx, at('price', 'same'), pop(), .24); put(fx, at('price', 'double'), ding(880), .12); put(fx, at('price', 'january'), pop(620), .22)
for i in range(4): put(fx, at('cta', 'code') + i * .09, click(), .35)
put(fx, at('cta', 'send'), ding(1047), .14)
# music: 112 bpm, four soft chords, light kick and hat; it drops out under the last question and returns for the ending
B = 60 / 112; CH = [(220, 261.6, 329.6), (174.6, 220, 261.6), (261.6, 329.6, 392), (196, 246.9, 293.7)]; q = 0; i = 0
while q < tl['dur']:
    ch = CH[(i // 4) % 4]; quiet = SC['twist']['s'] < q < at('twist', 'opus')
    if i % 4 == 0:
        t = tt(4 * B); e = np.minimum(t * 5, 1) * np.minimum((4 * B - t) * 5, 1); put(mu, q, sum(np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.003 * t) for f in ch) * e, .05)
    if not quiet:
        t = tt(.22); put(mu, q, np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 30)))) * np.exp(-t * 14), .34); put(mu, q + B / 2, noise(.05, 5000, 12000) * np.exp(-tt(.05) * 90), .07)
        t = tt(B * .45); put(mu, q + (B / 2 if i % 2 else 0), np.sin(2 * np.pi * ch[0] / 2 * t) * np.exp(-t * 6) * np.minimum(t * 200, 1), .2)
        t = tt(.25); put(mu, q + B * .5, np.sin(2 * np.pi * ch[i % 3] * 2 * t) * np.exp(-t * 14) * np.minimum(t * 300, 1), .07)
    q += B; i += 1
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)[:n]
v = v / np.abs(v).max() * .85; env = np.zeros(n); env[:len(v)] = np.abs(v); w = SR // 8; env = np.convolve(env, np.ones(w) / w, 'same') if n < 1 else np.repeat(np.add.reduceat(env, np.arange(0, n, w)) / w, w)[:n]
duck = 1 - .45 * np.clip(env * 9, 0, 1); duck = np.interp(np.arange(n), np.arange(0, n, w), duck[::w])          # music dips while the voice speaks
mu = mu[:n]; mu[-SR // 2:] *= np.linspace(1, 0, SR // 2); mix = fx[:n] * .7 + mu * duck * .42; mix[:len(v)] += v
mix = np.tanh(mix); mix *= .9 / np.abs(mix).max()
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2))); print(f'voice {db(v):.1f} dB, music under voice {db(mu * duck * .42):.1f} dB, effects {db(fx[:n] * .7):.1f} dB')
with wave.open(sys.argv[2], 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes())
