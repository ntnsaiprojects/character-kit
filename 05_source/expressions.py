import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from rig import *

CX = 999.5
# ---------------- mouths
M = {}
M['smile'] = dict(cx=CX, hw=96, cy=1145, top=1152, bot=1183, teeth=40, ul=18, ll=30, line=3.6,
                  bot_shape=(2, 0.85), ll_shape=(2, 0.42), bow=3)
M['rest'] = dict(cx=CX, hw=74, cy=1153, lift=3, top=1155, bot=1155, ul=14, ll=24, closed=True, closed_w=2.4,
                 ll_shape=(2, 0.45), hl_w=0.4)
M['smile_closed'] = dict(cx=CX, hw=88, cy=1154, lift=9, top=1158, bot=1158, ul=14, ll=24, closed=True, closed_w=2.6,
                         ll_shape=(2, 0.45))
M['mbp'] = dict(cx=CX, hw=70, cy=1154, lift=2, top=1155, bot=1155, ul=10, ll=17, closed=True, closed_w=2.9,
                ll_shape=(2, 0.5), bow=2)
M['mid'] = dict(cx=CX, hw=80, cy=1150, lift=1, top=1152, bot=1168, teeth=11, ul=15, ll=25, line=3.2,
                ll_shape=(2, 0.45))
M['open'] = dict(cx=CX, hw=78, cy=1152, top=1151, bot=1192, teeth=15, tongue=10, ul=14, ll=22, line=3.4,
                 bot_shape=(2, 0.6), ll_shape=(2, 0.45))
M['wide'] = dict(cx=CX, hw=86, cy=1151, lift=1, top=1150, bot=1197, teeth=16, tongue=12, ul=14, ll=17, line=3.6,
                 bot_shape=(2, 0.55), ll_shape=(2, 0.4))
M['o'] = dict(cx=CX, hw=40, cy=1167, top=1147, bot=1192, top_shape=(2, 0.5), bot_shape=(2, 0.5), ul=10, ll=15,
              lip_pad=6, ul_shape=(2, 0.5), ll_shape=(2, 0.5), teeth=6, tongue=6, tongue_w=20, line=3.2, bow=1.5, hl_w=0.35)
M['u'] = dict(cx=CX, hw=24, cy=1167, top=1157, bot=1178, top_shape=(2, 0.5), bot_shape=(2, 0.5), ul=11, ll=15,
              lip_pad=9, ul_shape=(2, 0.5), ll_shape=(2, 0.5), line=3.0, bow=1.0, hl_w=0.3)
M['ee'] = dict(cx=CX, hw=94, cy=1149, lift=4, top=1152, bot=1172, teeth=13, lower_teeth=6, ul=14, ll=22, line=3.4,
               bot_shape=(2, 1.1), ll_shape=(2, 0.45))
M['fv'] = dict(cx=CX, hw=76, cy=1151, top=1151, bot=1164, teeth=16, ul=15, ll=19, line=3.0, bot_line=2.6,
               ll_shape=(2, 0.5))
M['l'] = dict(cx=CX, hw=78, cy=1151, top=1151, bot=1182, teeth=11, tongue_tip=1, tongue_w=30, ul=14, ll=23, line=3.3,
              bot_shape=(2, 0.7), ll_shape=(2, 0.45))
M['laugh'] = dict(cx=CX, hw=99, cy=1146, lift=5, top=1151, bot=1199, teeth=17, tongue=12, ul=15, ll=15, line=3.8,
                  bot_shape=(2, 0.6), ll_shape=(2, 0.4))
M['smirk'] = dict(cx=1004, hw=76, cy=1156, lift_l=0, lift_r=10, top=1157, bot=1157, ul=14, ll=22, closed=True,
                  closed_w=2.6, ll_shape=(2, 0.45))
M['sad'] = dict(cx=CX, hw=64, cy=1162, lift=-7, top=1154, bot=1154, ul=13, ll=20, closed=True, closed_w=2.5,
                ll_shape=(2, 0.5))
M['hmm'] = dict(cx=1016, hw=50, cy=1158, lift_l=-4, lift_r=3, top=1157, bot=1157, ul=12, ll=19, closed=True,
                closed_w=2.6, ll_shape=(2, 0.5), hl_w=0.35)
M['determined'] = dict(cx=CX, hw=72, cy=1157, lift=1, top=1157, bot=1157, ul=11, ll=19, closed=True, closed_w=3.0,
                       ll_shape=(2, 0.5))
M['small_o'] = dict(cx=CX, hw=30, cy=1166, top=1152, bot=1184, top_shape=(2, 0.5), bot_shape=(2, 0.5), ul=10, ll=14,
                    lip_pad=6, ul_shape=(2, 0.5), ll_shape=(2, 0.5), line=3.0, bow=1.0, hl_w=0.3)

# ---------------- eyes / brows
def slant(inner_drop, outer_drop):
    # returns per-side lid_drop arrays (inner corner = nose side)
    L = np.linspace(outer_drop, inner_drop, len(EYES['L'].xs))
    R = np.linspace(inner_drop, outer_drop, len(EYES['R'].xs))
    return {'eye_L': dict(lid_drop=L), 'eye_R': dict(lid_drop=R)}

E = {
    'normal': {},
    'blink': {'eye': dict(closed='down')},
    'half': {'eye': dict(lid_drop=13)},
    'happy': {'eye': dict(closed='happy')},
    'smiling': {'eye': dict(lid_drop=4, lower_lid_raise=5)},
    'wide': {'eye': dict(lid_drop=-7, iris_scale=0.88, crease_shift=6)},
    'left': {'eye': dict(look=(-13, 1))},
    'right': {'eye': dict(look=(13, 1))},
    'up': {'eye': dict(look=(-9, -9), lid_drop=-3, crease_shift=2)},
    'down': {'eye': dict(look=(0, 8), lid_drop=9)},
    'wink': {'eye_R': dict(closed='happy'), 'eye_L': dict(lid_drop=2, lower_lid_raise=4)},
}
B = {
    'normal': {},
    'raised': {'brow': dict(dy=-11)},
    'up_little': {'brow': dict(dy=-5)},
    'concerned': {'brow': dict(dy=-5, rot=9)},
    'angry': {'brow': dict(dy=5, rot=-8)},
    'skeptical': {'brow_L': dict(dy=4, rot=-3), 'brow_R': dict(dy=-13, rot=4)},
    'think': {'brow_L': dict(dy=-12, rot=3), 'brow_R': dict(dy=2)},
}

def spec(mouth, eyes='normal', brows='normal', extra=None):
    s = {'mouth': M[mouth]}
    s.update(E[eyes] if isinstance(eyes, str) else eyes)
    s.update(B[brows])
    if extra: s.update(extra)
    return s

det_eyes = slant(11, 2)

EXPRESSIONS = [
    # name, spec, group
    ('base', spec('smile'), 'talk'),
    ('mouth_rest', spec('rest'), 'talk'),
    ('mouth_mbp', spec('mbp'), 'talk'),
    ('mouth_mid', spec('mid'), 'talk'),
    ('mouth_open', spec('open'), 'talk'),
    ('mouth_wide', spec('wide'), 'talk'),
    ('mouth_o', spec('o'), 'talk'),
    ('mouth_u', spec('u'), 'talk'),
    ('mouth_ee', spec('ee'), 'talk'),
    ('mouth_fv', spec('fv'), 'talk'),
    ('mouth_l', spec('l'), 'talk'),
    ('mouth_smile_closed', spec('smile_closed'), 'talk'),
    ('blink', spec('smile', 'blink'), 'eyes'),
    ('eyes_half', spec('rest', 'half'), 'eyes'),
    ('eyes_happy', spec('smile', 'happy'), 'eyes'),
    ('eyes_wide', spec('smile', 'wide', 'up_little'), 'eyes'),
    ('eyes_left', spec('smile', 'left'), 'eyes'),
    ('eyes_right', spec('smile', 'right'), 'eyes'),
    ('eyes_up', spec('rest', 'up'), 'eyes'),
    ('eyes_down', spec('rest', 'down'), 'eyes'),
    ('eyes_wink', spec('smirk', 'wink'), 'eyes'),
    ('brows_raised', spec('smile', 'normal', 'raised'), 'emotion'),
    ('surprised', spec('o', 'wide', 'raised'), 'emotion'),
    ('laughing', spec('laugh', 'happy', 'up_little'), 'emotion'),
    ('thinking', spec('hmm', 'up', 'think'), 'emotion'),
    ('skeptical', spec('smirk', {'eye_L': dict(lid_drop=11), 'eye_R': dict(lid_drop=2)}, 'skeptical'), 'emotion'),
    ('concerned', spec('sad', {'eye': dict(lid_drop=3)}, 'concerned'), 'emotion'),
    ('determined', spec('determined', det_eyes, 'angry'), 'emotion'),
    ('confident', spec('smirk', 'smiling', 'up_little'), 'emotion'),
    ('explaining', spec('mid', 'normal', 'up_little'), 'emotion'),
    ('excited', spec('laugh', 'wide', 'raised'), 'emotion'),
    ('sad', spec('sad', {'eye': dict(lid_drop=7, look=(0, 5))}, 'concerned'), 'emotion'),
    ('shocked', spec('wide', {'eye': dict(lid_drop=-8, iris_scale=0.78, crease_shift=7)}, 'raised'), 'emotion'),
    ('curious', spec('small_o', {'eye': dict(look=(8, -3))}, 'think'), 'emotion'),
]
