#!/usr/bin/env python3
"""聖誕新年賀卡完整動畫 v006：雙場景、約88秒、1280x720/24fps、程式剪紙合成。"""
import pathlib, math, random, subprocess, wave, struct, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = pathlib.Path.home() / "workspace/christmas-teacher-card"
OUT = ROOT / "台語版"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
W, H, FPS = 1280, 720, 24
random.seed(20261216); np.random.seed(20261216)
SR = 44100

def load(rel): return Image.open(ROOT / rel).convert("RGBA")
def trim(im, pad=4):
    bb = im.getchannel("A").point(lambda a: 255 if a > 30 else 0).getbbox()
    x0, y0, x1, y1 = bb
    return im.crop((max(0, x0-pad), max(0, y0-pad), min(im.width, x1+pad), min(im.height, y1+pad)))
def fit_bg(rel):
    bg = load(rel); s = max(W/bg.width, H/bg.height)
    bg = bg.resize((int(bg.width*s), int(bg.height*s)), Image.LANCZOS)
    return bg.crop(((bg.width-W)//2, (bg.height-H)//2, (bg.width-W)//2+W, (bg.height-H)//2+H))
def ease(u): u = max(0.0, min(1.0, u)); return u*u*(3-2*u)
def clamp01(u): return max(0.0, min(1.0, u))

_cache = {}
def sprite(rel, height, rotate=0):
    key = (rel, height, round(rotate*2)/2)
    if key in _cache: return _cache[key]
    p = trim(load(rel))
    if '開眼' in rel:
        p.putalpha(p.getchannel('A').filter(ImageFilter.MinFilter(5)))
    w = int(p.width*height/p.height)
    p = p.resize((w, height), Image.LANCZOS)
    if rotate: p = p.rotate(rotate, expand=True, resample=Image.BICUBIC)
    _cache[key] = p
    return p
def paste(base, rel, cx, bottom, height, rotate=0, alpha=255):
    p = sprite(rel, height, rotate)
    if alpha < 255:
        p = p.copy(); p.putalpha(p.getchannel("A").point(lambda v: int(v*alpha/255)))
    x, y = int(cx-p.width/2), int(bottom-p.height)
    base.alpha_composite(p, (x, y))
    return x, y, p.width, p.height
def shadow(base, cx, bottom, w, alpha=100):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.ellipse([cx-w/2, bottom-10, cx+w/2, bottom+5], fill=(30, 20, 40, alpha))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))

COMP = "03_聖誕樹與節慶元件/"
CACHE = "04_角色擴充資產/_引用快取/"
ACC = "04_角色擴充資產/"

# ---------- audio segments ----------
SEG_DEF = [
    ("C01", "阿忠", "台語版/乾音_omni_v001/C01_阿忠.wav", 1.0, "老師，恁先等一下！\nLāu-su, lín sing tán--tsi̍t-ē!"),
    ("C02", "小義", "台語版/乾音_omni_v001/C02_小義.wav", 1.0, "阮有一个真重要的任務！\nGuán ū tsi̍t-ê tsin tiōng-iàu ê jīm-bū!"),
    ("C03", "小豆苗", "台語版/乾音_omni_v001/C03_小豆苗.wav", 1.0, "愛共祝福，送到逐位老師的心內！\nÀi kā tsiok-hok, sàng-kàu ta̍k uī lāu-su ê sim-lāi!"),
    ("C04", "小義", "台語版/乾音_omni_v001/C04_小義.wav", 1.0, "這一年，多謝老師陪阮讀冊、運動、大漢。\nTsit tsi̍t-nî, to-siā lāu-su puê guán tha̍k-tsheh, ūn-tōng, tuā-hàn."),
    ("C05", "阿忠", "台語版/乾音_omni_v001/C05_阿忠.wav", 1.0, "共袂曉的，沓沓仔教到阮會曉！\nKā bē-hiáu ê, ta̍uh-ta̍uh-á kà kàu guán ē-hiáu!"),
    ("C06", "阿忠", "台語版/乾音_omni_v001/C06_阿忠.wav", 1.0, "祝老師聖誕快樂，身體健康、活力滿滿！\nTsiok lāu-su sìng-tàn khuài-lo̍k, sin-thé kiān-khong, ua̍h-li̍k muá-muá!"),
    ("C07", "小義", "台語版/乾音_omni_v001/C07_小義.wav", 1.0, "逐工的心情，攏親像聖誕樹仝款閃閃爍爍！\nTa̍k-kang ê sim-tsîng, lóng tshin-tshiūnn sìng-tàn-tshiū kāng-khuán siám-siám-sih-sih!"),
    ("C08", "小豆苗", "台語版/乾音_omni_v001/C08_小豆苗.wav", 1.0, "猶有猶有！祝老師心內永遠燒燒的，阮佇學校任何時陣攏愛乖乖的！\nIáu ū iáu-ū! Tsiok lāu-su sim-lāi íng-uán sio-sio--ê, guán tī ha̍k-hāu jīm-hô sî-tsūn lóng ài kuai-kuai ê!"),
    ("C09", "阿忠", "台語版/乾音_omni_v001/C09_阿忠.wav", 1.0, "這个祝福，實在有影！\nTsit ê tsiok-hok, si̍t-tsāi ū-iánn!"),
    ("C10", "三人", "台語版/乾音_omni_v001/C10_齊聲同步.wav", 1.0, "忠義國小的老師——聖誕節快樂！Merry Christmas!\nTiong-gī kok-sió ê lāu-su — sìng-tàn-tseh khuài-lo̍k! Merry Christmas!"),
    ("N01", "小義", "台語版/乾音_omni_v001/N01_小義.wav", 1.0, "新的一年，願老師平安順序、笑口常開。\nSin ê tsi̍t nî, guān lāu-su pîng-an sūn-sī, siàu-khóo-siông-khai."),
    ("N02", "阿忠", "台語版/乾音_omni_v001/N02_阿忠.wav", 1.0, "二空二七年，願老師健康平安、逐工攏有好心情！\nJī-khòng-jī-tshit nî, guān lāu-su kiān-khong pîng-an, ta̍k-kang lóng ū hó sim-tsîng!"),
    ("N03", "小義", "台語版/乾音_omni_v001/N03_小義.wav", 1.0, "願老師的願望，一个一个實現！\nGuān lāu-su ê guān-bōng, tsi̍t-ê tsi̍t-ê si̍t-hiān!"),
    ("N04", "小豆苗", "台語版/乾音_omni_v001/N04_小豆苗_沃版.wav", 1.0, "我嘛會較懸一點、較乖一點，毋免予老師沃傷濟水！\nGuá mā ē khah kuân tsi̍t-tiám, khah kuai tsi̍t-tiám, m̄-bián hōo lāu-su ak siunn tsē tsuí!"),
    ("N05", "阿忠", "台語版/乾音_omni_v001/N05_阿忠.wav", 1.0, "阮會較認真、較懂事，予老師較免操心！\nGuán ē khah jīn-tsin, khah táng-sū, hōo lāu-su khah bián tshau-sim!"),
    ("N06", "三人", "台語版/乾音_omni_v001/N06_倒數同步.wav", 1.0, "三、二、一！\nSann, jī, it!"),
    ("N07", "三人", "台語版/乾音_omni_v001/N07_齊聲同步.wav", 1.0, "Happy New Year! 老師，多謝恁！新年快樂！\nHappy New Year! Lāu-su, to-siā lín! Sin-nî khuài-lo̍k!"),
]
def load_audio(rel, tempo):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ROOT/rel),
                        '-af', f'aresample={SR},atempo={tempo}', '-f', 'f32le', '-ac', '1', '-'],
                       capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()

OPEN_DUR = 9.0
TRANS_DUR = 3.2
FINALE_DUR = 4.2
segments = []
t = OPEN_DUR
for code, who, rel, tempo, sub in SEG_DEF:
    if code == "N01": t += TRANS_DUR
    a = load_audio(rel, tempo)
    dur = len(a)/SR
    segments.append(dict(code=code, who=who, start=t, dur=dur, audio=a, sub=sub))
    t += dur + 0.28
TOTAL = t - 0.28 + FINALE_DUR
seg = {s['code']: s for s in segments}
trans_start = seg['C10']['start'] + seg['C10']['dur'] + 0.28
finale_start = seg['N07']['start'] + seg['N07']['dur'] + 0.1
print(f"TOTAL {TOTAL:.1f}s trans@{trans_start:.1f} finale@{finale_start:.1f}")
for s in segments: print(s['code'], round(s['start'],1), round(s['dur'],1))

# envelope per segment (for mouth)
for s in segments:
    a = s['audio']; n = int(s['dur']*FPS)+1
    env = []
    for i in range(n):
        chunk = a[int(i/FPS*SR):int((i+1)/FPS*SR)]
        env.append(float(np.sqrt(np.mean(chunk**2))) if len(chunk) else 0.0)
    mx = max(env) or 1.0
    s['env'] = [min(1.0, e/mx*1.6) for e in env]

# ---------- scene bases ----------
def scene1_base(with_tree_star=False):
    base = fit_bg("02_背景與場景/校門口背景_手繪傍晚_v001.png")
    d = ImageDraw.Draw(base); font = ImageFont.truetype(FONT, 75)
    text = "新北市忠義國小"; tw = d.textlength(text, font=font)
    d.text((W*0.74-tw/2, H*0.775-37), text, font=font, fill=(122, 46, 18, 255),
           stroke_width=5, stroke_fill=(255, 255, 255, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([W*-0.02, H*0.80, W*0.46, H*1.04], fill=(255, 190, 90, 85))
    base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    shadow(base, W*0.205, H*0.99, W*0.20)
    paste(base, COMP+"聖誕樹元件_去背_v001.png", W*0.205, H*0.99, int(H*0.80))
    return base

base1 = scene1_base()
bright1 = base1.convert("RGB")
dark1 = Image.blend(ImageEnhance.Brightness(bright1).enhance(0.42),
                    Image.new("RGB", (W, H), (18, 28, 70)), 0.28)
base2 = fit_bg("02_背景與場景/星象廣場背景_手繪傍晚舞台_v001.png")

# snow / twinkles / particles
snow = []
for layer, (cnt, r, sp) in enumerate([(80, 1.6, 14), (60, 2.6, 26), (40, 4.0, 44)]):
    for _ in range(cnt):
        snow.append((random.random()*W, random.random()*H, r*random.uniform(.6, 1.3),
                     sp*random.uniform(.7, 1.3), random.uniform(0, 6.28), layer))
twinkles = []
for _ in range(90):
    v = random.random()**0.8
    y = H*0.19 + H*0.80*0.86*v; half = W*0.115*(0.12+0.88*v)
    twinkles.append((W*0.205+random.uniform(-half, half), y, v, random.uniform(0, 6.28),
                     random.choice([(255,214,110),(255,170,90),(255,240,180),(255,150,150)])))
burst = [(random.uniform(0, 6.283), random.uniform(120, 620), random.uniform(1.5, 4.5),
          random.choice([(255,220,120),(255,190,80),(255,245,200),(255,170,170)])) for _ in range(110)]
confetti = [(random.random()*W, random.random(), random.uniform(40, 110),
             random.choice([(255,90,90),(255,200,80),(120,220,160),(120,180,255),(255,150,200)]),
             random.uniform(0, 6.28)) for _ in range(130)]
fireworks = [(0.10, 0.20, (255, 205, 90)), (0.90, 0.16, (255, 150, 170)),
             (0.24, 0.34, (150, 220, 255)), (0.78, 0.30, (255, 220, 130)),
             (0.50, 0.12, (180, 255, 190))]

POSES = ['揮手', '比讚', '唱歌比心', '歡呼']
CHAR = {
    '阿忠': dict(acc=ACC+"配件_聖誕帽_阿忠_v001.png", acc_w=0.55, acc_cx=0.52, acc_by=0.17, acc_rot=-6,
                 badge=(0.58, 0.53), skin=(255, 224, 196), mouth_dy=0.054, h=0.34, blink_off=0.7),
    '小義': dict(acc=ACC+"配件_麋鹿角髮箍_小義_v001.png", acc_w=0.60, acc_cx=0.52, acc_by=0.14, acc_rot=0,
                 badge=(0.58, 0.52), skin=(255, 224, 196), mouth_dy=0.046, h=0.34, blink_off=1.9, mouth_scale=0.88),
    '小豆苗': dict(acc=ACC+"配件_迷你聖誕帽_小豆苗_v001.png", acc_w=0.38, acc_cx=0.66, acc_by=0.26, acc_rot=10,
                   badge=None, skin=(255, 240, 230), mouth_dy=0.046, h=0.29, blink_off=3.1, mouth_scale=0.88),
}
# detect eye pupils per sprite for mouth/blink anchors; erode alpha to remove magenta fringe
from scipy import ndimage as _ndi
from PIL import ImageFilter as _IF
EYES = {}
def sprite_path(name, pose): return ACC + f"{name}_{pose}_開眼_v001.png"
for _name in CHAR:
    for _pose in POSES + ['走路A', '走路B']:
        _im = Image.open(ROOT / sprite_path(_name, _pose)).convert('RGBA')
        _a = np.asarray(_im).astype(int)
        _dark = (_a[:, :, :3].max(axis=2) < 70) & (_a[:, :, 3] > 200)
        _dark[int(_im.height*0.55):, :] = False
        _lab, _n = _ndi.label(_dark)
        _cands = []
        for _i, _sl in enumerate(_ndi.find_objects(_lab)):
            _h = _sl[0].stop-_sl[0].start; _w = _sl[1].stop-_sl[1].start
            _size = int((_lab[_sl] == _i+1).sum())
            if 20 < _w < 48 and 26 < _h < 55 and _size > 380:
                _cands.append(((_sl[1].start+_sl[1].stop)/2/_im.width,
                               (_sl[0].start+_sl[0].stop)/2/_im.height, _size))
        _best = None
        for _i in range(len(_cands)):
            for _j in range(_i+1, len(_cands)):
                _a, _b = sorted([_cands[_i], _cands[_j]])
                if 0.14 < _b[0]-_a[0] < 0.36 and abs(_a[1]-_b[1]) < 0.03:
                    _score = _a[2]+_b[2]
                    if _best is None or _score > _best[0]:
                        _best = (_score, [(_a[0], _a[1]), (_b[0], _b[1])])
        EYES[(_name, _pose)] = _best[1] if _best else [(0.42, 0.30), (0.58, 0.30)]
        print('eyes', _name, _pose, [(round(x,3), round(y,3)) for x, y in EYES[(_name, _pose)]])
badge_img = trim(load(CACHE+"忠義校徽_原始圖_去背.png"))
# 校徽位置用顏色偵測：找黃色校服區域，把校徽完整放進黃色裡面（不碰藍色肩膀）
BADGE_POS = {}
for _name in ['阿忠', '小義']:
    for _pose in POSES + ['走路A', '走路B']:
        _im = Image.open(ROOT / sprite_path(_name, _pose)).convert('RGBA')
        _a = np.asarray(_im).astype(int)
        _yellow = (_a[:, :, 0] > 200) & (_a[:, :, 1] > 165) & (_a[:, :, 2] < 130) & (_a[:, :, 3] > 200)
        _bh = int(_im.height*0.10); _bw = int(badge_img.width*_bh/badge_img.height)
        _best = None
        # search upper chest area; require badge bbox almost fully on yellow
        for _cy in range(int(_im.height*0.44), int(_im.height*0.62), 4):
            for _cx in range(int(_im.width*0.45), int(_im.width*0.85), 4):
                _x0, _x1 = _cx-_bw//2, _cx+_bw//2
                _y0, _y1 = _cy-_bh//2, _cy+_bh//2
                if _x0 < 0 or _y0 < 0 or _x1 >= _im.width or _y1 >= _im.height:
                    continue
                _cov = _yellow[_y0:_y1, _x0:_x1].mean()
                if _cov > 0.97:
                    # prefer upper area, then right side (clothing upper-left = screen right)
                    _score = -_cy*2 + _cx
                    if _best is None or _score > _best[0]:
                        _best = (_score, _cx/_im.width, _cy/_im.height)
        BADGE_POS[(_name, _pose)] = (_best[1], _best[2]) if _best else None
        print('badge', _name, _pose, BADGE_POS[(_name, _pose)])


def draw_char(frame, name, cx, ground, t, speaking_env=None, pose='揮手', bounce=0.0, alpha=255, scale=1.0, prev_pose=None, blend=1.0):
    c = CHAR[name]; height = int(H*c['h']*scale)
    sway = math.sin(t*0.9 + hash(name) % 7) * 0.7
    bob = bounce + abs(math.sin(t*1.1+1))*2
    shadow(frame, cx, ground, height*0.42, alpha=int(100*alpha/255))
    if prev_pose and blend < 1.0 and speaking_env is None:
        paste(frame, sprite_path(name, prev_pose), cx, ground-bob, height,
              rotate=sway, alpha=int(alpha*(1-blend)))
    x, y, w, h = paste(frame, sprite_path(name, pose), cx, ground-bob, height,
                       rotate=sway, alpha=int(alpha*blend) if (prev_pose and speaking_env is None) else alpha)
    aw = int(w*c['acc_w'])
    a = sprite(c['acc'], int(aw*0.9), c['acc_rot'])
    a = a.resize((aw, int(a.height*aw/a.width)), Image.LANCZOS)
    if alpha < 255:
        a = a.copy(); a.putalpha(a.getchannel("A").point(lambda v: int(v*alpha/255)))
    frame.alpha_composite(a, (int(x+w*c['acc_cx']-aw/2), int(y+h*c['acc_by']-a.height)))
    _bp = BADGE_POS.get((name, pose)) if c['badge'] else None
    if _bp and not (name == '小義' and pose == '唱歌比心'):
        bh = int(h*0.10); bw = int(badge_img.width*bh/badge_img.height)
        b = badge_img.resize((bw, bh), Image.LANCZOS)
        if alpha < 255:
            b = b.copy(); b.putalpha(b.getchannel("A").point(lambda v: int(v*alpha/255)))
        frame.alpha_composite(b, (int(x+w*_bp[0]-bw/2), int(y+h*_bp[1]-bh/2)))
    if alpha <= 200:
        return
    eyes = EYES[(name, pose)]
    d = ImageDraw.Draw(frame)
    # blink: every ~3.1s, 0.16s, offset per character
    bt = (t + c['blink_off']) % 3.1
    if bt < 0.16:
        for ex, ey in eyes:
            exx, eyy = x+w*ex, y+h*ey
            d.ellipse([exx-w*0.062, eyy-h*0.034, exx+w*0.062, eyy+h*0.034], fill=c['skin']+(255,))
            d.arc([exx-w*0.05, eyy-h*0.02, exx+w*0.05, eyy+h*0.024], 10, 170,
                  fill=(40, 30, 30, 255), width=max(2, int(h*0.008)))
    # speaking mouth: erase original smile with skin patch first, then open mouth by voice level
    if speaking_env is not None:
        mx = x + w*(eyes[0][0]+eyes[1][0])/2
        my = y + h*((eyes[0][1]+eyes[1][1])/2 + c['mouth_dy'])
        d.ellipse([mx-w*0.105, my-h*0.012, mx+w*0.105, my+h*0.042], fill=c['skin']+(255,))
        mh = h*(0.012 + speaking_env*0.042)
        mw = w*(0.045 + speaking_env*0.02)
        d.ellipse([mx-mw, my-mh*0.35, mx+mw, my+mh], fill=(120, 30, 40, 255))
        d.ellipse([mx-mw*0.55, my+mh*0.35, mx+mw*0.55, my+mh], fill=(240, 120, 130, 255))

def pose_for(name, t, speaking, seg_code):
    """Slow, occasional pose changes with 0.45s crossfade; not tied to speech/music beats."""
    order = ['唱歌比心', '揮手', '比讚', '歡呼'] if speaking else ['揮手', '比讚', '歡呼', '唱歌比心']
    period = 6.0 if speaking else 8.0
    tt = t + {'阿忠': 0.0, '小義': 1.3, '小豆苗': 2.6}[name]
    idx = int(tt / period)
    frac = tt - idx*period
    pose = order[idx % len(order)]
    return pose, None, 1.0

def draw_snow(frame, t):
    d = ImageDraw.Draw(frame)
    for x, y, r, sp, ph, layer in snow:
        yy = (y+sp*t) % (H+10)-5; xx = x+math.sin(t*0.9+ph)*(6+layer*5)
        d.ellipse([xx-r, yy-r, xx+r, yy+r], fill=(255, 255, 255, int(110+layer*45)))
def draw_confetti(frame, t0, t):
    if t < t0: return
    d = ImageDraw.Draw(frame); lt = t-t0
    for x, ph, sp, col, rot in confetti:
        yy = ((ph*H + sp*lt) % (H+30))-15
        xx = x + math.sin(lt*2+rot)*22
        a = int(230*max(0.0, 1-lt/6))
        if a <= 0: continue
        s = 5+3*math.sin(rot+lt*5)
        d.rectangle([xx-s/2, yy-2, xx+s/2, yy+2], fill=col+(a,))
def draw_firework(frame, cx, cy, lt, col, scale=1.0):
    if lt < 0 or lt > 1.6: return
    d = ImageDraw.Draw(frame)
    for i in range(42):
        ang = i/42*6.283; dist = (30+150*lt)*scale*(0.75+0.25*math.sin(i*7.3))
        x, y = cx+math.cos(ang)*dist, cy+math.sin(ang)*dist+30*lt*lt
        a = int(255*max(0.0, 1-lt/1.6)); r = max(1.2, 3.2-lt*1.4)
        d.ellipse([x-r, y-r, x+r, y+r], fill=col+(a,))
def draw_star(frame, cx, cy, h, rot=0):
    p = sprite(COMP+"元件_金星星_v001.png", int(h), rot)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    r = h*1.15; gd.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(255, 205, 90, 65))
    frame.alpha_composite(g.filter(ImageFilter.GaussianBlur(int(h*0.35)+4)))
    frame.alpha_composite(p, (int(cx-p.width/2), int(cy-p.height/2)))
    d = ImageDraw.Draw(frame); L = h*0.85
    for dx, dy in [(L,0),(-L,0),(0,L),(0,-L)]:
        d.line([cx, cy, cx+dx, cy+dy], fill=(255, 240, 190, 80), width=3)

# star flight path
pts = [(0.86,0.13),(0.74,0.22),(0.62,0.10),(0.52,0.20),(0.455,0.115),
       (0.375,0.155),(0.365,0.30),(0.45,0.355),(0.495,0.24),(0.40,0.13),
       (0.285,0.075),(0.205,0.115)]
def catmull(p, u):
    n = len(p)-1; f = u*n; i = min(int(f), n-1); tt = f-i
    p0, p1, p2, p3 = p[max(i-1,0)], p[i], p[i+1], p[min(i+2,n)]
    out = [0.5*((2*b)+(-a+c)*tt+(2*a-5*b+4*c-dd)*tt*tt+(-a+3*b-3*c+dd)*tt*tt*tt)
           for a, b, c, dd in zip(p0, p1, p2, p3)]
    return out[0]*W, out[1]*H

sub_font = ImageFont.truetype(FONT, 28)
sub_font2 = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", 17)
def subtitle(frame, text):
    if not text: return
    d = ImageDraw.Draw(frame)
    lines = text.split("\n")
    main = lines[0]; tailo = lines[1] if len(lines) > 1 else ""
    tw = d.textlength(main, font=sub_font)
    tw2 = d.textlength(tailo, font=sub_font2) if tailo else 0
    bw = min(W-40, max(tw, tw2)+44); bh = 76 if tailo else 50
    x, y = (W-bw)/2, H-bh-14
    d.rounded_rectangle([x, y, x+bw, y+bh], radius=26, fill=(30, 25, 60, 185),
                        outline=(255, 220, 150, 220), width=2)
    d.text((W/2-tw/2, y+5), main, font=sub_font, fill=(255, 250, 235, 255))
    if tailo:
        d.text((W/2-tw2/2, y+42), tailo, font=sub_font2, fill=(255, 225, 170, 255))

def current_seg(t):
    for s in segments:
        if s['start'] <= t < s['start']+s['dur']: return s
    return None

def scene1_frame(t):
    land = 6.2
    b = ease((t-land)/2.2) if t > land else 0.0
    frame = Image.blend(dark1, bright1, b).convert("RGBA")
    if b > 0:
        frame.alpha_composite(Image.new("RGBA", (W, H), (255, 190, 110, int(24*b))))
    # gifts wiggle + snowman sway (drawn over base copies at same spots, base already has them;
    # overlay animated copies slightly offset for motion)
    wig = math.sin(t*3.2)*3
    paste(frame, COMP+"元件_禮物盒紅_v001.png", W*0.075, H*0.995, int(H*0.135), rotate=wig)
    paste(frame, COMP+"元件_禮物盒藍_v001.png", W*0.345, H*0.995, int(H*0.12), rotate=-wig)
    paste(frame, COMP+"元件_小雪人_v001.png", W*0.445, H*0.99, int(H*0.185),
          rotate=math.sin(t*2.0)*2.2)
    # ribbons top corners
    paste(frame, COMP+"元件_彩帶紅金_v001.png", W*0.07, H*0.16+math.sin(t*2.4)*8,
          int(H*0.16), rotate=math.sin(t*2.4)*7)
    paste(frame, COMP+"元件_彩帶綠金_v001.png", W*0.93, H*0.16+math.cos(t*2.1)*8,
          int(H*0.16), rotate=math.cos(t*2.1)*7)
    draw_snow(frame, t)
    d = ImageDraw.Draw(frame)
    if t > land:
        lt = (t-land)/2.2
        for x, y, v, ph, col in twinkles:
            if v <= lt or t > land+2.2:
                pulse = 0.55+0.45*math.sin(t*5+ph); r = 2.2+2.4*pulse
                d.ellipse([x-r, y-r, x+r, y+r], fill=col+(int(140+100*pulse),))
    # star
    if t < 1.2:
        draw_star(frame, pts[0][0]*W, pts[0][1]*H, 26+8*math.sin(t*6), math.sin(t*2)*10)
    elif t < land:
        u = (t-1.2)/(land-1.2); cx, cy = catmull(pts, u)
        h = 44+52*math.sin(u*math.pi*2.2)**2
        if u > 0.88: h = h+(H*0.115-h)*ease((u-0.88)/0.12)
        for k in range(1, 16):
            uu = u-k*0.008
            if uu < 0: break
            px, py = catmull(pts, uu); r = 5*(1-k/16)+1
            d.ellipse([px-r, py-r, px+r, py+r], fill=(255, 215, 120, int(190*(1-k/16))))
        draw_star(frame, cx, cy, h, rot=-u*540)
    else:
        bt = t-land
        if bt < 1.6:
            for ang, spd, r, col in burst:
                dist = spd*bt*(1-0.25*bt)
                x = W*0.205+math.cos(ang)*dist; y = H*0.115+math.sin(ang)*dist+40*bt*bt
                d.ellipse([x-r, y-r, x+r, y+r], fill=col+(int(255*max(0, 1-bt/1.6)),))
        draw_star(frame, W*0.205, H*0.115, H*0.115*(1+0.06*math.sin(t*4)))
    # characters enter after opening
    s = current_seg(t)
    enter = ease((t-(OPEN_DUR-1.6))/1.6)
    if enter > 0:
        ground = H*0.99
        positions = {'阿忠': 0.585, '小義': 0.755, '小豆苗': 0.905}
        for i, name in enumerate(['阿忠', '小義', '小豆苗']):
            cx = W*(positions[name] + (1-enter)*0.34)
            env = None
            if s and (s['who'] == name or s['who'] == '三人'):
                env = s['env'][min(len(s['env'])-1, int((t-s['start'])*FPS))]
            if enter < 1:
                pose = '走路A' if int(t/0.28 + i) % 2 == 0 else '走路B'
                prev_pose, blend = None, 1.0
                bounce = abs(math.sin(t*7+i))*4
            else:
                pose, prev_pose, blend = pose_for(name, t, env is not None, s['code'] if s else '')
                bounce = 0
            draw_char(frame, name, cx, ground, t+i*0.7, speaking_env=env, pose=pose,
                      bounce=bounce, alpha=255, prev_pose=prev_pose, blend=blend)
    # hearts / notes rising on warm lines
    if s and s['code'] in ('C04', 'C08', 'C07'):
        lt = t-s['start']
        for k in range(6):
            ph = (lt*0.35+k/6) % 1.0
            x = W*(0.55+0.35*((k*37) % 10)/10) + math.sin(lt*2+k)*14
            y = H*0.72-ph*H*0.34
            rel = COMP+("元件_粉紅愛心_v001.png" if k % 2 == 0 else "元件_金音符_v001.png")
            paste(frame, rel, x, y, int(H*0.055), rotate=math.sin(lt*3+k)*12,
                  alpha=int(235*(1-ph)))
    # paper plane flyby during C03
    if s and s['code'] == 'C03':
        u = (t-s['start'])/s['dur']
        x = W*(0.15+0.75*u); y = H*(0.30-0.16*math.sin(u*math.pi))
        d = ImageDraw.Draw(frame)
        for k in range(1, 14):
            uu = u-k*0.02
            if uu < 0: break
            px = W*(0.15+0.75*uu); py = H*(0.30-0.16*math.sin(uu*math.pi))
            d.ellipse([px-3, py-3, px+3, py+3], fill=(255, 255, 255, int(200*(1-k/14))))
        paste(frame, COMP+"元件_紙飛機_v001.png", x, y+30, int(H*0.09),
              rotate=-12+10*math.sin(u*9))
    if s and s['code'] == 'C10':
        draw_confetti(frame, s['start']+1.2, t)
    if s: subtitle(frame, s['sub'])
    return frame

def scene2_frame(t):
    frame = base2.copy()
    s = current_seg(t)
    stage = H*0.805
    # spotlights sweep
    beams = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(beams)
    for i, ox in enumerate([0.30, 0.50, 0.70]):
        tx = W*(ox+0.10*math.sin(t*0.9+i*2.1))
        bd.polygon([(W*ox, H*0.40), (tx-90, stage), (tx+90, stage)], fill=(255, 230, 160, 42))
    frame.alpha_composite(beams.filter(ImageFilter.GaussianBlur(18)))
    # 101 grounded left + fireworks around it
    shadow(frame, W*0.155, H*0.845, W*0.085)
    paste(frame, COMP+"台北101元件_去背_v002.png", W*0.155, H*0.845, int(H*0.56))
    paste(frame, COMP+"元件_三角旗串_v001.png", W*0.50, H*0.435+math.sin(t*2.6)*5,
          int(H*0.085), rotate=math.sin(t*2.6)*3)
    paste(frame, COMP+"元件_星星氣球_v001.png", W*0.875, H*0.62+math.sin(t*1.8)*12,
          int(H*0.30), rotate=math.sin(t*1.8)*4)
    paste(frame, COMP+"元件_紅燈籠_v001.png", W*0.93, H*0.42+math.cos(t*2.2)*6,
          int(H*0.14), rotate=math.sin(t*2.2)*8)
    # 2027 + Happy New Year text
    d = ImageDraw.Draw(frame)
    cd = seg['N06']; fin = t >= finale_start
    show2027 = t >= cd['start']
    if show2027:
        u = ease((t-cd['start'])/1.2)
        font = ImageFont.truetype(FONT, int(70*u)+1)
        tw = d.textlength("2027", font=font)
        d.text((W/2-tw/2, H*0.135), "2027", font=font, fill=(255, 190, 60, 255),
               stroke_width=4, stroke_fill=(255, 255, 255, 255))
    if s and s['code'] == 'N07' or fin:
        u = ease((t-seg['N07']['start'])/0.8)
        font = ImageFont.truetype(FONT, int(52*u)+1)
        tw = d.textlength("Happy New Year", font=font)
        d.text((W/2-tw/2, H*0.255), "Happy New Year", font=font, fill=(255, 210, 90, 255),
               stroke_width=4, stroke_fill=(255, 255, 255, 255))
    draw_snow(frame, t)
    # characters walk on stage during transition: 阿忠 from left, 小豆苗 from right, 小義 from back
    positions = {'阿忠': 0.375, '小義': 0.535, '小豆苗': 0.675}
    walk_u = clamp01((t-trans_start)/TRANS_DUR)
    for i, name in enumerate(['阿忠', '小義', '小豆苗']):
        env = None
        if s and (s['who'] == name or s['who'] == '三人'):
            env = s['env'][min(len(s['env'])-1, int((t-s['start'])*FPS))]
        if walk_u < 1:
            e = ease(walk_u)
            if name == '阿忠':
                cx = W*(0.02 + (positions[name]-0.02)*e); gnd = stage; sc = 1.0
            elif name == '小豆苗':
                cx = W*(0.98 + (positions[name]-0.98)*e); gnd = stage; sc = 1.0
            else:
                cx = W*positions[name]; gnd = stage - (1-e)*H*0.10; sc = 0.68+0.32*e
            pose = '走路A' if int(t/0.28 + i) % 2 == 0 else '走路B'
            draw_char(frame, name, cx, gnd, t+i*0.7, speaking_env=None, pose=pose,
                      bounce=abs(math.sin(t*7+i))*4*sc, scale=sc)
        else:
            if (s and s['code'] in ('N06', 'N07')) or fin:
                pose, prev_pose, blend = '歡呼', None, 1.0
            else:
                pose, prev_pose, blend = pose_for(name, t, env is not None, s['code'] if s else '')
            jump = abs(math.sin((t-finale_start)*2.4))*8 if fin else 0
            draw_char(frame, name, W*positions[name], stage, t+i*0.7,
                      speaking_env=env, pose=pose, bounce=jump, prev_pose=prev_pose, blend=blend)
    # fireworks: countdown end + finale
    fw_t0 = cd['start']+cd['dur']-0.25
    for j, (fx, fy, col) in enumerate(fireworks):
        draw_firework(frame, W*fx, H*fy, t-fw_t0-j*0.35, col, scale=1.0)
        if fin:
            draw_firework(frame, W*fx, H*fy, (t-finale_start-j*0.5) % 2.2, col, scale=1.15)
    paste(frame, COMP+"元件_金煙火花_v001.png", W*0.085, H*0.30, int(H*0.16),
          rotate=t*24 % 360)
    if fin:
        draw_confetti(frame, finale_start, t)
        # greeting card text
        u = ease((t-finale_start)/0.9)
        font = ImageFont.truetype(FONT, int(54*u)+1)
        text = "聖誕快樂・新年快樂"
        tw = d.textlength(text, font=font)
        d.text((W/2-tw/2, H*0.845), text, font=font, fill=(255, 225, 150, 255),
               stroke_width=5, stroke_fill=(140, 40, 30, 255))
        font2 = ImageFont.truetype(FONT, int(30*u)+1)
        text2 = "忠義國小全體囡仔 敬上"
        tw2 = d.textlength(text2, font=font2)
        d.text((W/2-tw2/2, H*0.925), text2, font=font2, fill=(255, 250, 235, 255),
               stroke_width=3, stroke_fill=(90, 50, 40, 255))
    elif s:
        subtitle(frame, s['sub'])
    return frame

def frame_at(t):
    if t < trans_start:
        return scene1_frame(t)
    if t < trans_start+TRANS_DUR:
        u = (t-trans_start)/TRANS_DUR
        f1 = scene1_frame(t); f2 = scene2_frame(t)
        frame = Image.blend(f1.convert("RGB"), f2.convert("RGB"), ease(u)).convert("RGBA")
        # paper plane + star spiral across
        ang = u*math.pi*3
        x = W*(0.12+0.76*u); y = H*0.42+math.sin(ang)*H*0.13
        d = ImageDraw.Draw(frame)
        for k in range(1, 18):
            uu = u-k*0.018
            if uu < 0: break
            px = W*(0.12+0.76*uu); py = H*0.42+math.sin(uu*math.pi*3)*H*0.13
            d.ellipse([px-3, py-3, px+3, py+3], fill=(255, 230, 160, int(220*(1-k/18))))
        paste(frame, COMP+"元件_紙飛機_v001.png", x, y+34, int(H*0.10),
              rotate=-10+14*math.cos(ang))
        draw_star(frame, x+70, y-40, 54+20*math.sin(u*math.pi), rot=u*360)
        draw_snow(frame, t)
        return frame
    return scene2_frame(t)

# ---------- soundtrack ----------
N = int(SR*TOTAL); audio = np.zeros(N)
def add_tone(freq, start, dur, vol=0.15, decay=3.0):
    i0 = int(start*SR); n = int(dur*SR)
    if i0 >= N: return
    tt = np.arange(n)/SR
    env = np.exp(-decay*tt)*(1-np.exp(-80*tt))
    sig = (np.sin(2*np.pi*freq*tt)+0.35*np.sin(4*np.pi*freq*tt)
           + 0.12*np.sin(6*np.pi*freq*tt))*env*vol
    end = min(N, i0+n); audio[i0:end] += sig[:end-i0]
def add_noise(start, dur, vol=0.2, lp=0.02):
    i0 = int(start*SR); n = int(dur*SR)
    if i0 >= N: return
    x = np.random.randn(n); y = np.zeros(n); acc = 0.0
    for i in range(n):
        acc += lp*(x[i]-acc); y[i] = acc
    env = np.exp(-2.2*np.arange(n)/SR)
    end = min(N, i0+n); audio[i0:end] += (y*env*vol)[:end-i0]

# dialogue
for s in segments:
    i0 = int(s['start']*SR); a = s['audio']*1.425
    end = min(N, i0+len(a)); audio[i0:end] += a[:end-i0]
# music box: Jingle Bells scene1, gentle arpeggio scene2, quiet under dialogue
E, G, C, Dd, F = 659.25, 783.99, 523.25, 587.33, 698.46
melody = [(E,0),(E,.32),(E,.64),(E,1.28),(E,1.6),(E,1.92),(E,2.56),(G,2.88),(C,3.2),(Dd,3.52),(E,3.84),
          (F,4.8),(F,5.12),(F,5.44),(F,5.76),(E,6.08),(E,6.4),(E,6.72),(E,7.04),(Dd,7.36),(Dd,7.68),(E,8.0),(Dd,8.64),(G,8.96)]
loop = 10.2; tt = 0.4
while tt < trans_start:
    for f, s0 in melody:
        if tt+s0 < trans_start+1:
            vol = 0.13 if tt+s0 < OPEN_DUR else 0.055
            add_tone(f, tt+s0, 0.9, vol)
    tt += loop
add_tone(1567.98, 0.15, 1.2, 0.09)
for i in range(24): add_tone(900*2**(i/14), 1.2+i*0.2, 0.5, 0.016, 5.0)
add_tone(2093.0, 6.2, 2.2, 0.13, 1.6); add_tone(1046.5, 6.2, 2.2, 0.07, 1.6)
for i in range(12): add_tone(1568*2**(-i/18), 6.4+i*0.19, 0.7, 0.06, 4.0)
# scene2 gentle major arpeggio
chords = [(523.25, 659.25, 783.99), (440.0, 523.25, 659.25),
          (349.23, 440.0, 523.25), (392.0, 493.88, 587.33)]
tt = trans_start+0.3; ci = 0
while tt < TOTAL-0.5:
    for j, f in enumerate(chords[ci % 4]):
        add_tone(f*2, tt+j*0.42, 1.1, 0.045, 2.2)
    tt += 1.68; ci += 1
# sfx
for s in segments:
    add_tone(1318.5, s['start']-0.12, 0.35, 0.05, 6.0)  # soft pop-bell before lines
add_noise(seg['C10']['start']+1.2, 1.4, 0.10, 0.05)      # confetti rustle
for i in range(14): add_tone(700*2**(i/12), trans_start+i*0.16, 0.5, 0.03, 5.0)  # transition gliss
cd = seg['N06']
for k in range(3): add_tone(880+220*k, cd['start']+0.05+k*0.72, 0.4, 0.06, 5.0)
fw = cd['start']+cd['dur']-0.25
for j in range(5): add_noise(fw+j*0.35, 1.5, 0.16, 0.03)
for j in range(4): add_noise(finale_start+j*0.55, 1.5, 0.14, 0.03)
for f in [523.25, 659.25, 783.99, 1046.5]:
    add_tone(f, finale_start+0.1, 2.6, 0.09, 1.4)
audio = np.clip(audio, -0.92, 0.92)
wav_path = OUT/"full_film_audio_台語版_v004.wav"
with wave.open(str(wav_path), "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes(struct.pack("<%dh" % N, *(audio*32767).astype(np.int16)))
json.dump([dict(code=s['code'], start=s['start'], dur=s['dur']) for s in segments],
          open(OUT/"full_film_timeline_台語版_v004.json", "w"), ensure_ascii=False, indent=1)

out_mp4 = OUT/"忠義國小_老師聖誕新年賀卡動畫_台語版_v004.mp4"
cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav_path),
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
       "-c:a", "aac", "-b:a", "160k", "-shortest", str(out_mp4)]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
sheet_secs = [3, 7, 12, 22, 34, 44, trans_start+1.6, 58, 68, cd['start']+1, finale_start+1, TOTAL-0.6]
sheet = Image.new("RGB", (W//3*4, H//3*3))
for fi in range(int(FPS*TOTAL)):
    t = fi/FPS
    frame = frame_at(t).convert("RGB")
    p.stdin.write(frame.tobytes())
    for si, sec in enumerate(sheet_secs):
        if abs(t-sec) < 1/FPS/2:
            sheet.paste(frame.resize((W//3, H//3)), ((si % 4)*(W//3), (si//4)*(H//3)))
    if fi % (FPS*10) == 0: print(f"{t:.0f}s / {TOTAL:.0f}s", flush=True)
p.stdin.close(); p.wait()
sheet.save(OUT/"完整動畫_抽幀檢查_台語版_v004.jpg", quality=88)
print("saved", out_mp4, out_mp4.stat().st_size)
