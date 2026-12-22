"""Shorten long pauses and lift the pace of a voiceover, keeping its timings in step.
python3 tighten.py IN_BASENAME OUT_BASENAME [--gap 0.17] [--tempo 1.1 | --target SECONDS]"""
import argparse, json, subprocess, wave
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--gap', type=float, default=.17); ap.add_argument('--tempo', type=float, default=1.1); ap.add_argument('--target', type=float); ap.add_argument('--floor', type=float, default=-37); a = ap.parse_args()
SR = 48000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', a.src + '.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
h = SR // 100; rms = np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x), h)) / h); quiet = rms < 10 ** (a.floor / 20)
cuts = []; i = 0
while i < len(quiet):
    j = i
    while j < len(quiet) and quiet[j]: j += 1
    if (j - i) / 100 > a.gap + .06:                       # keep the natural start and end of each pause, drop its middle
        c0, c1 = i / 100 + a.gap * .5, j / 100 - a.gap * .5
        if i == 0: c0 = 0
        cuts.append((c0, c1))
    i = max(j, i + 1)
f = int(.008 * SR); parts = []; p = 0
for c0, c1 in cuts + [(len(x) / SR, 0)]:
    s = x[int(p * SR):int(c0 * SR)].copy()
    if len(s) > 2 * f: s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
    parts.append(s); p = c1
y = np.concatenate(parts)
if a.target: a.tempo = max(1.0, len(y) / SR / a.target)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'rubberband=tempo={a.tempo}:transients=crisp:formant=preserved', '-c:a', 'libmp3lame', '-b:a', '192k', a.out + '.mp3'], input=y.astype(np.float32).tobytes(), check=True)
def m(t): return round((t - sum(max(0, min(t, c1) - c0) for c0, c1 in cuts if t > c0)) / a.tempo, 4)
d = json.load(open(a.src + '.json'))['alignment']
for k in ('character_start_times_seconds', 'character_end_times_seconds'): d[k] = [m(t) for t in d[k]]
json.dump({'alignment': d}, open(a.out + '.json', 'w')); print(f'{len(x)/SR:.1f}s -> {len(y)/SR/a.tempo:.1f}s, {len(cuts)} pauses shortened, tempo x{a.tempo:.3f}')
