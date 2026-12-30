"""Render a story video: many angles per scene (wide + close-up), 2.5D relighting,
local procedural motion (cloth/water/flag ripple), particles, one-word captions.
usage: python3 story_render.py <shot_index>   -> writes seg_<id>.mp4"""
import numpy as np, cv2, json, math, sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
STORY = os.environ.get('STORY', 'purple')
ROOT = os.environ.get('BTH_ROOT', '/home/claude')
TL = json.load(open(f'{STORY}_tl.json'))
SHOTDIR = 'shots' if STORY == 'purple' else f'shots_{STORY}'
FONT = ROOT + '/fonts/Montserrat-800.ttf'

# per-image look: light colour, sweep, particles, closeup centre (x,y in 0..1), ripple regions (x0,y0,x1,y1,amp,speed)
LOOK = {
 'P01': dict(light=(1.0, .85, .75), fx=['dust'], close=(.55, .45), z=1.9, ripple=[(0, .1, 1, .9, 5, 1.2)]),
 'P02': dict(light=(.55, .75, 1.0), fx=['dust'], close=(.5, .2), z=2.2, ripple=[]),
 'P03': dict(light=(1.0, .85, .7), fx=['rain', 'fog'], close=(.45, .55), z=1.7, ripple=[(0, .55, 1, 1, 3, 2.0)]),
 'P04': dict(light=(.5, .75, 1.0), fx=['dust'], close=(.5, .55), z=1.9, ripple=[]),
 'P05': dict(light=(.65, .85, 1.0), fx=['flies', 'haze'], close=(.62, .68), z=2.0, ripple=[]),
 'P06': dict(light=(.6, .8, 1.0), fx=['shake', 'stink'], close=(.62, .3), z=1.6, ripple=[]),
 'P07': dict(light=(.95, .55, .9), fx=['dust'], close=(.5, .86), z=2.4, ripple=[]),
 'P08': dict(light=(.55, .75, 1.0), fx=['fog'], close=(.62, .88), z=2.4, ripple=[]),
 'P09': dict(light=(.6, .8, 1.0), fx=['dust'], close=(.25, .66), z=2.0, ripple=[]),
 'P10': dict(light=(.6, .85, 1.0), fx=['clouds'], close=(.5, .62), z=1.8, ripple=[(0, 0, 1, 1, 3, 1.0)]),
 'P11': dict(light=(.55, .8, 1.0), fx=['fog', 'sun'], close=(.55, .5), z=1.6, ripple=[(0, .74, 1, 1, 3, 1.4)]),
 'P12': dict(light=(.55, .8, 1.0), fx=['sun'], close=(.87, .37), z=2.6, ripple=[(0, .55, .5, 1, 3, 1.2), (.8, .3, .95, .42, 4, 3.0)]),
}

if STORY != 'purple':
    import importlib; LOOK = importlib.import_module(f'{STORY}_script').LOOK

def ease(x): return x * x * (3 - 2 * x)

class Plate:
    """one illustration with its lighting maps"""
    def __init__(self, key):
        im = cv2.imread(f'{SHOTDIR}/{key}.png')
        s = (H * 1.12) / im.shape[0]
        im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)
        if im.shape[1] < W * 1.12:
            s2 = W * 1.12 / im.shape[1]; im = cv2.resize(im, (int(im.shape[1] * s2), int(im.shape[0] * s2)), interpolation=cv2.INTER_LANCZOS4)
        # mild sharpen to survive close-ups
        bl = cv2.GaussianBlur(im, (0, 0), 1.2); im = cv2.addWeighted(im, 1.35, bl, -0.35, 0)
        self.img = im; self.h, self.w = im.shape[:2]
        hs = 3; self.hs = hs; hh, hw = self.h // hs, self.w // hs; self.hh, self.hw = hh, hw
        g = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (hw, hh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        height = cv2.bilateralFilter(cv2.GaussianBlur(g, (0, 0), 1.5), 9, 0.08, 6); self.height = height
        gx = cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=3) * 6; gy = cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=3) * 6
        nl = np.sqrt(gx * gx + gy * gy + 1); self.n = (-gx / nl, -gy / nl, 1 / nl)
        self.ao = cv2.GaussianBlur(1 - np.clip((cv2.GaussianBlur(height, (0, 0), 14) - height) * 3, 0, .6), (0, 0), 2)
        mu = cv2.GaussianBlur(g, (0, 0), 3); var = cv2.GaussianBlur(g * g, (0, 0), 3) - mu * mu
        self.rough = np.clip(np.sqrt(np.maximum(var, 0)) * 9, .15, 1)
        self.f = im.astype(np.float32) / 255

    def shadow(self, lx, ly):
        occ = np.zeros_like(self.height)
        for i in range(1, 7):
            d = 18 * i / 6
            hsft = cv2.warpAffine(self.height, np.float32([[1, 0, lx * d], [0, 1, ly * d]]), (self.hw, self.hh), borderMode=cv2.BORDER_REPLICATE)
            occ = np.maximum(occ, (hsft - self.height - .004 * i) * 6)
        return 1 - cv2.GaussianBlur(np.clip(occ, 0, .5), (0, 0), 3)

    def lit(self, t, lightcol, ripple):
        a = math.radians(-150 + 40 * math.sin(t * .35)); lx, ly = math.cos(a), math.sin(a)
        L = np.array([lx, ly, .6]); L /= np.linalg.norm(L)
        nx, ny, nz = self.n
        ndl = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
        hx, hy, hz = L[0], L[1], L[2] + 1; hn = math.sqrt(hx * hx + hy * hy + hz * hz)
        ndh = np.clip((nx * hx + ny * hy + nz * hz) / hn, 0, 1)
        spec = ndh ** (4 + 50 * (1 - self.rough)) * (1 - self.rough) * .7
        sh = self.shadow(-lx, -ly)
        lc = np.array(lightcol, np.float32)
        light = (.72 * self.ao)[..., None] + (.42 * ndl * sh)[..., None] * lc
        specl = (spec * sh)[..., None] * lc * .45
        img = self.f * cv2.resize(light, (self.w, self.h)) + cv2.resize(specl, (self.w, self.h))
        # local procedural motion (cloth / water / flag)
        if ripple:
            yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
            dx = np.zeros_like(xx); dy = np.zeros_like(yy)
            for (x0, y0, x1, y1, amp, spd) in ripple:
                m = np.zeros((self.h, self.w), np.float32)
                m[int(y0 * self.h):int(y1 * self.h), int(x0 * self.w):int(x1 * self.w)] = 1
                m = cv2.GaussianBlur(m, (0, 0), 25)
                dx += m * amp * np.sin(yy / 38 + t * spd * 2.1) * np.cos(xx / 61 - t * spd)
                dy += m * amp * .7 * np.sin(xx / 47 + t * spd * 1.7)
            img = cv2.remap(img, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return img

rng = np.random.default_rng(7)
def fbm(h, w):
    acc = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(5):
        s = 2 ** (o + 2); n = cv2.resize(rng.random((s, max(2, s * w // h))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        acc += n * amp; tot += amp; amp *= .5
    acc /= tot; return (acc - acc.min()) / (acc.max() - acc.min())
FOG = cv2.resize(fbm(H // 4, W // 2), (W * 2, H))
RAIN = np.zeros((H * 2, W), np.uint8)
for _ in range(700):
    x, y = rng.integers(0, W), rng.integers(0, H * 2); L = rng.integers(25, 70)
    cv2.line(RAIN, (int(x), int(y)), (int(x - L * .18), int(y + L)), int(rng.integers(60, 140)), 1, cv2.LINE_AA)
DUST = [(rng.random() * W, rng.random() * H, rng.uniform(1.2, 3.2), rng.uniform(.2, 1), rng.random() * 6.28) for _ in range(120)]
GRAIN = rng.integers(-7, 8, (H, W, 1)).astype(np.int16)
vy, vx = np.mgrid[0:H, 0:W].astype(np.float32)
VIGN = (1 - .5 * np.clip(((vx - W / 2) / (W * .78)) ** 2 + ((vy - H / 2) / (H * .72)) ** 2, 0, 1))[..., None]

def particles(img, fx, t):
    if 'fog' in fx:
        off = int(t * 25) % W; f = FOG[:, off:off + W]
        img = img + (f * .13)[..., None] * np.array([.85, .78, .72], np.float32)
    if 'haze' in fx:
        img = img + (FOG[:, (int(t * 40) % W):(int(t * 40) % W) + W] * .06)[..., None]
    if 'rain' in fx:
        ry = int(t * 900) % H; img = img + RAIN[H - ry:2 * H - ry].astype(np.float32)[..., None] / 255 * .2
    if 'clouds' in fx:
        off = int(t * 60) % W; f = np.clip(FOG[:, off:off + W] * 1.6 - .7, 0, 1)
        img = img * (1 - f[..., None] * .5) + f[..., None] * .5
    if 'dust' in fx or 'flies' in fx:
        ov = np.zeros((H, W), np.float32)
        for (x, y, r, sp, ph) in DUST[:90 if 'dust' in fx else 40]:
            if 'flies' in fx:
                px = (x + math.sin(t * 3 * sp + ph) * 60) % W; py = (y + math.cos(t * 2.5 * sp + ph) * 50) % H
                cv2.circle(ov, (int(px), int(py)), 2, 1.0, -1, cv2.LINE_AA)
            else:
                px = (x + t * 14 * sp + math.sin(t + ph) * 10) % W; py = (y - t * 22 * sp) % H
                cv2.circle(ov, (int(px), int(py)), int(r), .55 * (.5 + .5 * math.sin(t * 2 + ph)), -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 1.2)
        col = np.array([.2, .2, .2] if 'flies' in fx else [.9, .95, 1.0], np.float32)
        img = img * (1 - ov[..., None] * .8) + ov[..., None] * col if 'flies' in fx else img + ov[..., None] * col * .5
    if 'sun' in fx:
        g = np.exp(-(((vx - W * .55) / (W * .7)) ** 2 + ((vy - H * .3) / (H * .45)) ** 2)) * (.10 + .03 * math.sin(t * 1.3))
        img = img + g[..., None] * np.array([.55, .8, 1.0], np.float32)
    if 'stink' in fx:
        ov = np.zeros((H, W), np.float32)
        for k in range(4):
            x0 = 180 + k * 220
            pts = [(int(x0 + math.sin(t * 3 + j * .5 + k) * 22), int(1200 - j * 40 - (t * 60 % 80))) for j in range(14)]
            cv2.polylines(ov, [np.array(pts, np.int32)], False, 1.0, 6, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 3)
        img = img + ov[..., None] * np.array([.25, .55, .3], np.float32) * .6
    return img

def camera(plate, t, dur, kind, close, z, part):
    """returns 2x3 matrix mapping plate -> frame. part: 'wide' or 'close'"""
    u = ease(min(1, t / max(dur, .01)))
    base = max(W / plate.w, H / plate.h)
    if part == 'close':
        s0, s1 = base * z, base * z * 1.08
        cx0, cy0 = close[0] * plate.w, close[1] * plate.h
        cx1, cy1 = cx0 + plate.w * .02, cy0 - plate.h * .01
    else:
        moves = {'push': (1.0, 1.12, 0, 0), 'push_fast': (1.0, 1.25, 0, 0), 'push_slow': (1.0, 1.07, 0, 0),
                 'pull': (1.15, 1.0, 0, 0), 'pull_slow': (1.08, 1.0, 0, 0), 'tilt_up': (1.08, 1.08, .06, -.06),
                 'pan_right': (1.1, 1.1, -.05, .05), 'pan_left': (1.1, 1.1, .05, -.05), 'shake': (1.08, 1.12, 0, 0), 'outro': (1.0, 1.05, 0, 0)}
        a, b, p0, p1 = moves.get(kind, (1, 1.1, 0, 0))
        s0, s1 = base * a * 1.02, base * b * 1.02
        if kind == 'tilt_up':
            cx0 = cx1 = plate.w / 2; cy0, cy1 = plate.h * (.5 + p0), plate.h * (.5 + p1)
        else:
            cx0, cx1 = plate.w * (.5 + p0), plate.w * (.5 + p1); cy0 = cy1 = plate.h / 2
    s = s0 + (s1 - s0) * u
    cx = cx0 + (cx1 - cx0) * u; cy = cy0 + (cy1 - cy0) * u
    # keep inside the plate
    hw_, hh_ = W / 2 / s, H / 2 / s
    cx = min(max(cx, hw_), plate.w - hw_); cy = min(max(cy, hh_), plate.h - hh_)
    sx = sy = 0
    if kind == 'shake':
        sx = math.sin(t * 37) * 6 + math.sin(t * 23) * 4; sy = math.cos(t * 31) * 5
    return np.float32([[s, 0, W / 2 - cx * s + sx], [0, s, H / 2 - cy * s + sy]])

def word_times(line, start, speech):
    words = line.replace(',', '').replace('.', '').split()
    wts = [len(w) + 2.5 for w in words]; tot = sum(wts); t = start + .05; out = []
    for w, wt in zip(words, wts):
        d = speech * .97 * wt / tot; out.append((w, t, t + d)); t += d
    return out

FONTS = {}
def font(sz):
    if sz not in FONTS: FONTS[sz] = ImageFont.truetype(FONT, sz)
    return FONTS[sz]

def caption(frame, word, hl, age):
    pop = 1 + .18 * max(0, 1 - age / .12)
    sz = int((122 if hl else 100) * pop)
    col = (196, 110, 230) if hl else (255, 255, 255)
    txt = word.upper()
    im = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    f = font(sz); w = d.textlength(txt, font=f)
    while w > 940:
        sz -= 6; f = font(sz); w = d.textlength(txt, font=f)
    x, y = (W - w) / 2, H * .5 - sz / 2
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).text((x, y + 6), txt, font=f, fill=200)
    sh = sh.filter(__import__('PIL.ImageFilter', fromlist=['GaussianBlur']).GaussianBlur(10))
    dark = Image.new('RGB', (W, H), (5, 5, 10)); im = Image.composite(dark, im, sh.point(lambda v: int(v * .8)))
    d = ImageDraw.Draw(im); d.text((x, y), txt, font=f, fill=col, stroke_width=3, stroke_fill=(20, 12, 28))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

def render_shot(i):
    sh = TL[i]; key = sh['img']; lk = LOOK[key]
    plate = Plate(key)
    words = word_times(sh['line'], 0, sh['speech'])
    dur = sh['dur']; n = int(round(dur * FPS))
    split = dur > 2.6 and sh['cam'] not in ('outro',)
    cut = dur * .52
    out = f'seg_{STORY}_{sh["id"]}.mp4'; tmp = out + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for k in range(n):
        t = k / FPS
        tg = sh['start'] + t
        img = plate.lit(tg, lk['light'], lk['ripple'])
        if split and t >= cut:
            M = camera(plate, t - cut, dur - cut, sh['cam'], lk['close'], lk['z'], 'close')
        else:
            M = camera(plate, t, cut if split else dur, sh['cam'], lk['close'], lk['z'], 'wide')
        fr = cv2.warpAffine(np.clip(img, 0, 1.4), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        fr = particles(fr, lk['fx'], tg)
        # cut flash
        tc = t if not (split and t >= cut) else t - cut
        if tc < .1: fr = fr + (.1 - tc) * 2.2
        fr = np.clip(np.clip(fr * VIGN, 0, 1) * 255, 0, 255).astype(np.int16) + GRAIN
        fr = np.clip(fr, 0, 255).astype(np.uint8)
        cur = [w for w in words if w[1] <= t < w[2] + .05]
        if cur:
            w = cur[-1]; clean = w[0].lower().strip('.,')
            fr = caption(fr, w[0], clean in sh['hl'], t - w[1])
        if sh['cam'] == 'outro':
            a = min(1, t / .5)
            im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
            for txt, y, sz, c in [('FOLLOW', 1250, 92, (255, 255, 255)), ('FOR MORE STORIES THAT', 1360, 48, (230, 230, 240)), ('END IN LEBANON', 1420, 64, (196, 110, 230))]:
                f = font(sz); ww = d.textlength(txt, font=f)
                d.text(((W - ww) / 2, y + (1 - a) * 40), txt, font=f, fill=c, stroke_width=3, stroke_fill=(15, 10, 20))
            fr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    return out

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        i = int(sys.argv[2]); tt = float(sys.argv[3])
        sh = TL[i]; lk = LOOK[sh['img']]; plate = Plate(sh['img'])
        part = sys.argv[4] if len(sys.argv) > 4 else 'wide'
        img = plate.lit(sh['start'] + tt, lk['light'], lk['ripple'])
        M = camera(plate, tt, sh['dur'], sh['cam'], lk['close'], lk['z'], part)
        fr = cv2.warpAffine(np.clip(img, 0, 1.4), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        fr = particles(fr, lk['fx'], tt)
        fr = np.clip(np.clip(fr * VIGN, 0, 1) * 255, 0, 255).astype(np.uint8)
        fr = caption(fr, 'GOLD', True, .3)
        cv2.imwrite(f'still_{i}_{part}.png', fr)
    else:
        for a in sys.argv[1:]:
            print(render_shot(int(a)), flush=True)
