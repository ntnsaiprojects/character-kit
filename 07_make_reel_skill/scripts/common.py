"""Shared helpers: finding the project and character files, and reading reel.json."""
import json, os, re, sys
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = next((p for p in (os.path.join(SKILL, 'character'), os.path.join(SKILL, '..', '05_source')) if os.path.exists(os.path.join(p, 'rig.py'))), None)
FPS = 30


def load(proj):
    path = os.path.join(proj, 'reel.json')
    if not os.path.exists(path): sys.exit(f'no reel.json in {proj}')
    reel = json.load(open(path))
    for s in reel['scenes']: s['groups'] = parse(s['text'])
    return reel


def parse(text):
    """'If *AI video* | is your thing' -> caption groups of words; *...* marks highlighted words."""
    out = []; on = False
    for g in text.split('|'):
        ws = []
        for tok in g.split():
            start, end = tok.startswith('*'), tok.endswith('*')
            if start: on = True
            ws.append(dict(w=tok.strip('*'), hl=on))
            if end: on = False
        if ws: out.append(ws)
    return out


def words(reel): return [w for s in reel['scenes'] for g in s['groups'] for w in g]
def bare(w): return re.sub(r"[^a-z0-9.']", '', w.lower()).strip(".'")
def work(proj):
    d = os.path.join(proj, '.work'); os.makedirs(d, exist_ok=True); return d
