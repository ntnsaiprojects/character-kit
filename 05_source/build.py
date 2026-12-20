import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from expressions import *
from PIL import ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)
only = sys.argv[2].split(',') if len(sys.argv) > 2 else None

frames = []
for i, (name, sp, grp) in enumerate(EXPRESSIONS, 1):
    if only and name not in only: continue
    im = render(sp)
    im.save(f'{OUT}/{i:02d}_{name}.png')
    frames.append((name, im))

# contact sheet (face crops)
cols = 6; tile = 300; lab = 34
rows = (len(frames) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (tile + 16) + 16, rows * (tile + lab + 16) + 16), (246, 246, 248))
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 20)
except Exception:
    font = ImageFont.load_default()
for k, (name, im) in enumerate(frames):
    r, c = divmod(k, cols)
    x = 16 + c * (tile + 16); y = 16 + r * (tile + lab + 16)
    crop = im.crop((640, 560, 1360, 1280)).resize((tile, tile), Image.LANCZOS)
    sheet.paste(crop, (x, y))
    tw = d.textlength(name, font=font)
    d.text((x + (tile - tw) / 2, y + tile + 6), name, fill=(30, 40, 80), font=font)
sheet.save(f'{OUT}/_contact_sheet.png')
print('done', len(frames))
