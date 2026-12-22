"""Mix voiceover, sound effects and optional music.  python3 sfx.py PROJECT OUT.wav   All effects are made here, so there is nothing to license."""
import json, os, subprocess, sys, wave
import numpy as np
proj, out = sys.argv[1:3]; SR = 48000; tl = json.load(open(f'{proj}/.work/timeline.json')); n = int(tl['dur'] * SR); mix = np.zeros(n + SR); rng = np.random.default_rng(3)
def tt(d): return np.arange(int(d * SR)) / SR
def noise(d, lo, hi):
    m = int(d * SR); F = np.fft.rfft(rng.standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR); F *= np.exp(-((np.log2(np.maximum(f, 1)) - np.log2((lo * hi) ** .5)) / np.log2(hi / lo)) ** 2 * 2); s = np.fft.irfft(F, m); return s / np.abs(s).max()
def whoosh(): t = tt(.42); k = t / .42; return (noise(.42, 250, 1200) * (1 - k) + noise(.42, 1200, 6000) * k) * np.sin(np.pi * k) ** 2
def pop(): t = tt(.13); return np.sin(2 * np.pi * (520 * t + 900 * t ** 2)) * np.exp(-t * 34) * np.minimum(t * 400, 1)
def key(): t = tt(.03); return noise(.03, 1800, 6500) * np.exp(-t * 220)
def click(): t = tt(.05); return noise(.05, 1500, 7000) * np.exp(-t * 160) + .6 * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 120)
def ding(): t = tt(.7); return (np.sin(2 * np.pi * 880 * t) + .5 * np.sin(2 * np.pi * 1320 * t)) * np.exp(-t * 7) * np.minimum(t * 300, 1) * .6
def read(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
LEVEL = dict(whoosh=.10, pop=.12, key=.07, click=.22, ding=.14)
for name, t in tl['fx']:
    i = max(0, int(t * SR)); s = globals()[name]()[:max(0, len(mix) - i)]; mix[i:i + len(s)] += s * LEVEL[name]
mix = mix[:n]
if tl['voiced']: v = read(f'{proj}/voice.wav')[:n]; mix[:len(v)] += v / np.abs(v).max() * .8            # the voice only gets a volume change
if tl['music']: m = read(os.path.join(proj, tl['music'])); m = np.tile(m, n // len(m) + 1)[:n]; f = int(.8 * SR); m[-f:] *= np.linspace(1, 0, f); mix += m / np.abs(m).max() * tl['music_volume']
mix = mix / max(np.abs(mix).max(), 1)
with wave.open(out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
