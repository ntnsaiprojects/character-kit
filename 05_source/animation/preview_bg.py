from PIL import Image, ImageDraw, ImageFont
W,H=1920,1080
im=Image.new('RGB',(W,H),(13,16,21)); d=ImageDraw.Draw(im)
# green circle behind the character (same spot as the original avatar)
sx=742; sc=1080/2200
cx=sx+(1006+200)*sc; cy=1004*sc; r=657*sc
d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(23,160,69))
# placeholder slide on the left
d.rounded_rectangle((70,170,750,900),radius=28,fill=(28,33,44),outline=(60,70,90),width=3)
try:
    fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',46)
    fr=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',30)
except Exception:
    fb=fr=ImageFont.load_default()
d.text((120,230),'Your slide /',font=fb,fill=(235,238,245))
d.text((120,290),'screen recording',font=fb,fill=(235,238,245))
for k,t in enumerate(['• point at things here','• he reacts & gestures','• swap in any background']):
    d.text((125,420+k*70),t,font=fr,fill=(170,180,200))
d.rounded_rectangle((120,690,700,840),radius=18,fill=(23,160,69))
im.save('preview_bg.png')
