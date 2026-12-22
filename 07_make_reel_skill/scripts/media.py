"""Find and save outside footage, pictures and web pages, and record where each one came from (media/sources.json).

python3 media.py page URL PROJECT NAME [--find "words on the page"]...   sharp phone-width capture of a public page; --find prints a "mark" box for reel.json
python3 media.py videos URL                                            list the video files a public page plays
python3 media.py get FILE_URL PROJECT NAME --credit WHO --license TERMS --page URL
python3 media.py commons "query" [--video]                              Wikimedia Commons (free licences, no key)
python3 media.py pexels "query" [--photo]                               Pexels stock (key: PEXELS_API_KEY, or added by the environment)
"""
import argparse, html, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from common import SKILL
UA = {'User-Agent': 'reel-builder/1.0'}


def fetch(url, head=None):
    for wait in (10, 30, None):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={**UA, **(head or {})}), timeout=120)
        except urllib.error.HTTPError as e:
            pause = int(e.headers.get('Retry-After') or wait or 0) if e.code == 429 else 0
            if pause > 60: sys.exit(f'{urllib.parse.urlsplit(url).netloc} is limiting downloads from this address for {pause // 60} minutes. Use another source, or try later')
            if pause and wait: time.sleep(pause); continue                                      # too many requests: wait, then try again
            sys.exit(f'{e.code} from {url}' + (': the Pexels key is missing or wrong' if e.code == 401 and 'pexels' in url else ''))
        except OSError as e: sys.exit(f'could not reach {urllib.parse.urlsplit(url).netloc}: {e}. If this environment limits the network, ask for that host to be allowed.')


def note(proj, name, **k):
    p = f'{proj}/media/sources.json'; d = json.load(open(p)) if os.path.exists(p) else {}; d[f'media/{name}'] = k; json.dump(d, open(p, 'w'), indent=1); print(f'saved media/{name}')


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest='cmd', required=True)
p = sub.add_parser('page'); p.add_argument('url'); p.add_argument('proj'); p.add_argument('name'); p.add_argument('--find', action='append', default=[]); p.add_argument('--hide', default='')
p = sub.add_parser('videos'); p.add_argument('url')
p = sub.add_parser('get'); p.add_argument('url'); p.add_argument('proj'); p.add_argument('name'); p.add_argument('--credit', required=True); p.add_argument('--license', required=True); p.add_argument('--page', required=True)
p = sub.add_parser('commons'); p.add_argument('query'); p.add_argument('--video', action='store_true')
p = sub.add_parser('pexels'); p.add_argument('query'); p.add_argument('--photo', action='store_true')
a = ap.parse_args()
if 'proj' in a: os.makedirs(f'{a.proj}/media', exist_ok=True)

if a.cmd == 'page':
    name = a.name if a.name.endswith('.png') else a.name + '.png'; env = dict(os.environ); env.setdefault('NODE_PATH', subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
    subprocess.run(['node', f'{SKILL}/scripts/page.js', a.url, f'{a.proj}/media/{name}', a.hide, *a.find], check=True, env=env)
    note(a.proj, name, page=a.url, credit=urllib.parse.urlsplit(a.url).netloc, license='screenshot shown as a reference, with the address visible')
elif a.cmd == 'videos':
    t = html.unescape(fetch(a.url).read().decode('utf8', 'replace')).replace('\\/', '/').replace('\\u002F', '/')
    print('\n'.join(sorted({urllib.parse.urljoin(a.url, u) for u in re.findall(r'''["'(]([^"'()\s\\]+\.(?:mp4|webm|mov|m3u8)(?:\?[^"'()\s\\]*)?)''', t)})) or 'no direct video files found on this page')
elif a.cmd == 'get':
    r = fetch(a.url); ext = os.path.splitext(urllib.parse.urlsplit(a.url).path)[1].lower(); name = a.name if os.path.splitext(a.name)[1] else a.name + ext; kind = r.headers.get_content_type()
    if kind.startswith('text/'): sys.exit(f'that address is a web page ({kind}), not a media file')
    with open(f'{a.proj}/media/{name}', 'wb') as f:
        while b := r.read(1 << 20): f.write(b)
    note(a.proj, name, page=a.page, file=a.url, credit=a.credit, license=a.license)
    print(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name,width,height,r_frame_rate:format=duration', '-of', 'compact', f'{a.proj}/media/{name}'], capture_output=True, text=True).stdout.strip())
elif a.cmd == 'commons':
    q = urllib.parse.urlencode(dict(action='query', format='json', generator='search', gsrnamespace=6, gsrlimit=12, gsrsearch=a.query + (' filetype:video' if a.video else ' filetype:bitmap'), prop='imageinfo', iiprop='url|size|extmetadata'))
    for x in json.load(fetch('https://commons.wikimedia.org/w/api.php?' + q)).get('query', {}).get('pages', {}).values():
        i = x['imageinfo'][0]; m = i['extmetadata']; g = lambda k: ' '.join(re.sub('<[^>]+>', ' ', m.get(k, {}).get('value', '')).split())[:80]
        print(f"{x['title']} | {i['width']}x{i['height']} | {g('LicenseShortName')} | by {g('Artist')}\n   file {i['url']}\n   page {i['descriptionurl']}")
else:
    q = urllib.parse.urlencode(dict(query=a.query, per_page=10, orientation='landscape')); d = json.load(fetch(f'https://api.pexels.com/{"v1" if a.photo else "videos"}/search?{q}', {'Authorization': os.environ.get('PEXELS_API_KEY', 'set-by-environment')}))
    for x in d.get('photos', []): print(f"{x['alt']} | {x['width']}x{x['height']} | by {x['photographer']}\n   file {x['src']['large2x']}\n   page {x['url']}")
    for x in d.get('videos', []):
        f = min(x['video_files'], key=lambda v: abs((v['width'] or 0) - 1920)); print(f"{x['duration']}s | {f['width']}x{f['height']} | by {x['user']['name']}\n   file {f['link']}\n   page {x['url']}")
