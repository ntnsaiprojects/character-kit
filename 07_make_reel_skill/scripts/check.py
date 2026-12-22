"""Check a reel before it is built.  python3 check.py PROJECT   Problems stop the build, notes do not."""
import json, os, re, sys
from common import load, words
proj = sys.argv[1]; reel = load(proj); bad = []; note = []
src = json.load(open(f'{proj}/media/sources.json')) if os.path.exists(f'{proj}/media/sources.json') else {}
for s in reel['scenes']:
    for it in s.get('show', []):
        if 'src' not in it: continue
        if not os.path.exists(f'{proj}/{it["src"]}'): bad.append(f'{s["id"]}: {it["src"]} is missing')
        elif not all(src.get(it['src'], {}).get(k) for k in ('page', 'credit', 'license')): bad.append(f'{s["id"]}: {it["src"]} has no page, credit and license in media/sources.json')
    if not s.get('show'): note.append(f'{s["id"]}: nothing on the card')
    for g in s['groups']:
        t = ' '.join(w['w'] for w in g)
        if len(t) > 24: note.append(f'{s["id"]}: long caption "{t}", split it with |')
    if not any(w['hl'] for g in s['groups'] for w in g): note.append(f'{s["id"]}: no highlighted *word*')
tl = f'{proj}/.work/timeline.json'
if os.path.exists(tl):
    d = json.load(open(tl))
    if not d['voiced']: note.append('no voiceover yet: timings are estimated')
    if d['scenes'][0]['e'] > 3.6: note.append(f'the hook takes {d["scenes"][0]["e"]:.1f}s, aim for 3')
    if not 20 <= d['dur'] <= 60: note.append(f'{d["dur"]:.0f}s long, aim for 25 to 45')
    for s in d['scenes']:
        cuts = sorted({s['s'], *[i['s'] for i in s['show']], *[c for i in s['show'] for c in i.get('cues', [])], *[i['mark_at'] for i in s['show'] if 'mark_at' in i], s['e']}); gap = max(b - a for a, b in zip(cuts, cuts[1:]))
        if gap > 4: note.append(f'{s["id"]}: {gap:.1f}s without a visual change')
if not any(i['type'] == 'cta' for i in reel['scenes'][-1].get('show', [])): note.append('the last scene has no cta card')
for f, why in (('research.md', 'facts with links'), ('hooks.md', 'the 5 hooks')):
    if not os.path.exists(f'{proj}/{f}'): note.append(f'{f} is missing ({why})')
if os.path.exists(f'{proj}/hooks.md') and len(re.findall(r'^\s*\d+[.)]', open(f'{proj}/hooks.md').read(), re.M)) < 5: note.append('hooks.md has fewer than 5 numbered hooks')
print('\n'.join(['PROBLEM ' + b for b in bad] + ['note: ' + n for n in note]) or 'all checks passed', f'\n{len(words(reel))} words')
sys.exit(1 if bad else 0)
