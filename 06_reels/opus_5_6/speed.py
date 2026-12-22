"""Speed the finished voiceover up evenly, the way a player's 1.25x button does, and keep its timings in step.   python3 speed.py IN OUT [1.25]"""
import json, subprocess, sys
src, out, k = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.25
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src + '.mp3', '-af', f'atempo={k}', '-c:a', 'libmp3lame', '-b:a', '192k', out + '.mp3'], check=True)
a = json.load(open(src + '.json'))['alignment']
for n in ('character_start_times_seconds', 'character_end_times_seconds'): a[n] = [round(t / k, 4) for t in a[n]]
json.dump({'alignment': a}, open(out + '.json', 'w'))
