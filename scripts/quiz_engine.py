"""Illustrated quiz renderer.  usage: python3 quiz_engine.py vo <key>   |   python3 quiz_engine.py render <key>   |   still <key> <t>"""
import sys, json, math, os, subprocess
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from quizzes_jan import QUIZZES

W, H, FPS, SR = 1080, 1920, 30, 24000
ROOT = os.environ.get('BTH_ROOT', '/home/claude')
F9, F8 = ROOT + '/fonts/Montserrat-900.ttf', ROOT + '/fonts/Montserrat-800.ttf'
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]
COUNT = 3.0
OPT_COL = [(70, 110, 230), (220, 70, 150), (240, 140, 40)]
GREEN = (40, 190, 110)

def rotate_opts(key, i, opts, ans):
    import random; pos = [0, 0, 1, 1, 2, 2]; random.Random(key + "bth").shuffle(pos); r = pos[i % 6]
    o = opts[-r:] + opts[:-r] if r else list(opts)
    return o, (ans + r) % 3

# ---------------- voice
def make_vo(key):
    sys.path.insert(0, ROOT + '/tts')
    from kokoro_onnx import Kokoro
    k = Kokoro(ROOT + '/tts/kokoro-v1.0.onnx', ROOT + '/tts/voices-v1.0.bin')
    Q = QUIZZES[key]
    def say(txt, speed=1.12):
        s, _ = k.create(txt, voice='af_heart', speed=speed, lang='en-us'); return s.astype(np.float32)
    segs = []  # (name, audio, extra_silence_after)
    segs.append(('intro', np.concatenate([say(Q.get('hook', Q['intro'][0]), 1.08), np.zeros(int(SR * .15), np.float32), say(Q['intro'][1])]), .35))
    for i, q in enumerate(Q['qs']):
        segs.append((f'q{i}', say(q[1]), COUNT + .15))
        segs.append((f'r{i}', np.concatenate([say(q[4], 1.1), np.zeros(int(SR * .12), np.float32), say(q[5], 1.15)]), .45))
    if Q['kind'] == 'words':
        out = ["Comment your score, and send this to your most Lebanese friend!", Q['outro_next']]
    else:
        out = list(Q['outro'])
    segs.append(('outro', np.concatenate([say(out[0], 1.08), np.zeros(int(SR * .2), np.float32), say(out[1], 1.1)]), .8))
    audio = []; tl = []; t = 0.0
    for name, a, gap in segs:
        tl.append(dict(name=name, start=t, speech=len(a) / SR, end=t + len(a) / SR + gap))
        audio += [a, np.zeros(int(SR * gap), np.float32)]; t = tl[-1]['end']
    vo = np.concatenate(audio)
    # music bed: upbeat loop, kept at least 15 dB under the voice
    N = len(vo); tt = np.arange(N) / SR
    bpm = 112.0; beat = 60 / bpm
    music = np.zeros(N)
    prog = [(220.0, 277.2, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    def env(n, a, d):
        x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
    nb = int(tt[-1] / beat) + 1
    for b in range(nb):
        i0 = int(b * beat * SR)
        if i0 >= N: break
        ch = prog[(b // 8) % 4]
        # kick on every beat
        n = int(.25 * SR); x = np.arange(n) / SR
        k = np.sin(2 * np.pi * (55 + 90 * np.exp(-x * 30)) * x) * np.exp(-x * 12)
        m = min(n, N - i0); music[i0:i0 + m] += .9 * k[:m]
        # offbeat hat
        h0 = i0 + int(beat / 2 * SR); n = int(.05 * SR)
        if h0 + n < N: music[h0:h0 + n] += .12 * np.random.default_rng(b).standard_normal(n) * env(n, .001, .012)
        # bass pluck
        n = int(beat * SR); x = np.arange(n) / SR
        bs = np.sin(2 * np.pi * ch[0] / 2 * x) * env(n, .005, .18)
        m = min(n, N - i0); music[i0:i0 + m] += .35 * bs[:m]
        # chord stab on beats 2 and 4
        if b % 2 == 1:
            n = int(.3 * SR); x = np.arange(n) / SR
            st = sum(np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x) for f in ch) * env(n, .004, .09)
            m = min(n, N - i0); music[i0:i0 + m] += .12 * st[:m]
    fade = np.minimum(1, tt / 1.0) * np.minimum(1, (tt[-1] - tt) / 1.5)
    music *= fade
    def rms(a): return np.sqrt(np.mean(a[np.abs(a) > 1e-4] ** 2)) if np.any(np.abs(a) > 1e-4) else 1e-9
    music *= (rms(vo) / rms(music)) * 10 ** (-17 / 20)
    fx = np.zeros(N)
    rng = np.random.default_rng(2)
    def add(at, sig):
        i = int(at * SR); n = min(len(sig), N - i)
        if n > 0: fx[i:i + n] += sig[:n]
    def tick():
        n = int(.06 * SR); x = np.arange(n) / SR; return .35 * np.sin(2 * np.pi * 1800 * x) * np.exp(-x * 60)
    def ding():
        n = int(.8 * SR); x = np.arange(n) / SR
        return .3 * (np.sin(2 * np.pi * 880 * x) + .6 * np.sin(2 * np.pi * 1320 * x)) * np.exp(-x * 5)
    def whoosh():
        n = int(.35 * SR); w = rng.standard_normal(n); w = np.convolve(w, np.ones(25) / 25, 'same')
        return .5 * w * np.sin(np.linspace(0, np.pi, n)) ** 2
    for s in tl:
        if s['name'].startswith('q'):
            add(max(0, s['start'] - .2), whoosh())
            c0 = s['start'] + s['speech'] + .1
            for j in range(3): add(c0 + j, tick())
        if s['name'].startswith('r'):
            add(s['start'] - .05, ding())
    mix = vo + music + fx
    mix /= max(1, np.abs(mix).max() / .95)
    sf.write(f'q_{key}.wav', mix.astype(np.float32), SR)
    json.dump(tl, open(f'q_{key}.json', 'w'), indent=1)
    print(key, round(t, 1))

# ---------------- visuals
def cover_bg(key):
    im = cv2.imread(f'qbg/{QUIZZES[key]["bg"]}.png')
    s = max(W * 1.15 / im.shape[1], H * 1.15 / im.shape[0])
    im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)
    return im

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def back(x):
    x = min(1, max(0, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def rr(d, box, r, fill, outline=None, w=0):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)

def ctext(d, y, txt, f, fill, stroke=0, sfill=(15, 12, 25), x=None):
    w = d.textlength(txt, font=f)
    d.text(((W - w) / 2 if x is None else x, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)

def fit(d, txt, path, size, maxw):
    f = font(path, size)
    while d.textlength(txt, font=f) > maxw and size > 30:
        size -= 4; f = font(path, size)
    return f

def wrap(d, txt, f, maxw):
    words = txt.split(); lines = []; cur = ''
    for w_ in words:
        t2 = (cur + ' ' + w_).strip()
        if d.textlength(t2, font=f) <= maxw: cur = t2
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

class R:
    def __init__(self, key):
        self.key = key; self.Q = QUIZZES[key]
        self.tl = json.load(open(f'q_{key}.json')); self.T = self.tl[-1]['end']
        self.bg = cover_bg(key)
        rng = np.random.default_rng(5)
        self.dust = [(rng.random() * W, rng.random() * H, rng.uniform(1.5, 3.5), rng.uniform(.3, 1), rng.random() * 6.3) for _ in range(60)]
        self.col = self.Q['color']

    def seg(self, t):
        for s in self.tl:
            if t < s['end']: return s
        return self.tl[-1]

    def background(self, t, dark):
        u = t / self.T; s = 1.0 + .08 * u
        bh, bw = self.bg.shape[:2]
        cx, cy = bw / 2 + math.sin(t * .2) * 20, bh / 2
        sc = max(W / bw, H / bh) * s
        M = np.float32([[sc, 0, W / 2 - cx * sc], [0, sc, H / 2 - cy * sc]])
        fr = cv2.warpAffine(self.bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        fr *= (1 - dark)
        # gradient for readability
        g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        fr *= (1 - dark * .3 * (1 - np.abs(g - .5) * 2))
        ov = np.zeros((H, W), np.float32)
        for (x, y, r, sp, ph) in self.dust:
            px = (x + t * 12 * sp) % W; py = (y - t * 20 * sp) % H
            cv2.circle(ov, (int(px), int(py)), int(r), .5 + .5 * math.sin(t * 2 + ph), -1, cv2.LINE_AA)
        fr += cv2.GaussianBlur(ov, (0, 0), 1.3)[..., None] * 90
        return Image.fromarray(cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB))

    def frame(self, t):
        s = self.seg(t); n = s['name']; lt = t - s['start']
        if n == 'intro': return self.intro(t, lt)
        if n == 'outro': return self.outro(t, lt)
        i = int(n[1:]); return self.question(t, i, n[0] == 'r', lt, s)

    def intro(self, t, lt):
        im = self.background(t, .25); d = ImageDraw.Draw(im)
        a, b = self.Q['title']
        k1 = back(lt / .45); k2 = back((lt - .25) / .45)
        f1 = fit(d, a, F9, 104, 980); f2 = fit(d, b, F9, 88, 980)
        y0 = 640
        if k1 > 0:
            ctext(d, y0 - (1 - k1) * 80, a, f1, (255, 214, 80), 10)
        if k2 > 0:
            bw_ = d.textlength(b, font=f2) + 70
            rr(d, ((W - bw_) / 2, y0 + 150, (W + bw_) / 2, y0 + 150 + 120), 30, self.col + (255,))
            ctext(d, y0 + 160, b, f2, (255, 255, 255), 6)
        hook = self.Q.get('hook')
        if hook:
            fh = font(F9, 58)
            for j, ln in enumerate(wrap(d, hook.upper(), fh, 900)):
                ctext(d, y0 + 320 + j * 72, ln, fh, (255, 246, 210), 6)
        else:
            ctext(d, y0 + 330, '6 QUESTIONS · NO GOOGLING', font(F8, 44), (235, 235, 245), 5)
        ctext(d, 200, 'BEHIND THE HYPE', font(F8, 34), (220, 220, 230), 4)
        return im

    def question(self, t, i, reveal, lt, s):
        q = self.Q['qs'][i]
        opts, ans = rotate_opts(self.key, i, q[2], q[3])
        im = self.background(t, .58); d = ImageDraw.Draw(im)
        qs = [x for x in self.tl if x['name'] == f'q{i}'][0]
        qt = t - qs['start']
        # header
        ctext(d, 190, f'QUESTION {i + 1}/{len(self.Q["qs"])}', font(F9, 54), (255, 214, 80), 6)
        # progress bar
        rr(d, (140, 275, W - 140, 291), 8, (255, 255, 255, 60))
        rr(d, (140, 275, 140 + (W - 280) * (i + (1 if reveal else .5)) / len(self.Q['qs']), 291), 8, self.col)
        # main card
        k = back(qt / .4)
        cy = 520
        if self.Q['kind'] == 'words':
            f = fit(d, q[0], F9, 150, 820)
            tw = d.textlength(q[0], font=f)
            bw_ = max(560, tw + 120)
            sc = .7 + .3 * k
            x0, x1 = W / 2 - bw_ / 2 * sc, W / 2 + bw_ / 2 * sc
            rr(d, (x0, cy - 140 * sc, x1, cy + 140 * sc), 42, (250, 246, 238), (255, 255, 255), 6)
            if k > .3: ctext(d, cy - f.size * .62, q[0], f, (25, 22, 35))
            sub = 'MEANS…?'
            ctext(d, cy + 175, sub, font(F8, 54), (255, 255, 255), 5)
        else:
            f = font(F9, 68); lines = wrap(d, q[0].upper(), f, 900)
            hh = len(lines) * 84 + 80
            sc = .8 + .2 * k
            rr(d, (70, cy - hh / 2 * sc, W - 70, cy + hh / 2 * sc), 42, (250, 246, 238), (255, 255, 255), 6)
            if k > .3:
                for j, ln in enumerate(lines):
                    ctext(d, cy - hh / 2 + 40 + j * 84, ln, f, (25, 22, 35))
        # options
        oy = 920
        for j, o in enumerate(opts):
            kk = back((qt - .35 - j * .15) / .4)
            if kk <= 0: continue
            x = 90 + (1 - kk) * 700
            col = OPT_COL[j]; alpha = 255
            scale = 1.0
            if reveal:
                rt = lt
                if j == ans: col = GREEN; scale = 1 + .06 * math.sin(min(1, rt / .25) * math.pi)
                else: col = tuple(int(c * .35 + 40) for c in col)
            y = oy + j * 175
            hh = 140 * scale; ww = (W - 180) * scale; xs = x - (ww - (W - 180)) / 2
            rr(d, (xs, y, xs + ww, y + hh), 70, col, (255, 255, 255), 5)
            d.ellipse((xs + 22, y + 22, xs + 118, y + 118), fill=(255, 255, 255))
            ctext(d, y + 34, 'ABC'[j], font(F9, 60), col, x=xs + 70 - d.textlength('ABC'[j], font=font(F9, 60)) / 2)
            fo = fit(d, o, F8, 58, ww - 290)
            d.text((xs + 150, y + hh / 2 - fo.size * .62), o, font=fo, fill=(255, 255, 255), stroke_width=2, stroke_fill=(20, 15, 30))
            if reveal and j == ans:
                d.text((xs + ww - 110, y + 22), '✓', font=font('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 90) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else font(F9, 80), fill=(255, 255, 255))
        # countdown ring
        if not reveal:
            c0 = qs['speech'] + .1
            ct = qt - c0
            if ct >= 0:
                rem = max(0, COUNT - ct); num = int(math.ceil(rem)) if rem > 0 else 0
                cx, cy2, r = W / 2, 1545, 92
                d.ellipse((cx - r, cy2 - r, cx + r, cy2 + r), fill=(20, 18, 30), outline=(255, 255, 255), width=6)
                d.arc((cx - r + 10, cy2 - r + 10, cx + r - 10, cy2 + r - 10), -90, -90 + 360 * (rem / COUNT), fill=(255, 214, 80), width=14)
                if num: ctext(d, cy2 - 62, str(num), font(F9, 110), (255, 255, 255))
        else:
            ff = font(F8, 46); lines = wrap(d, q[5], ff, 900)
            ka = ease((lt - .3) / .4)
            if ka > 0:
                for j, ln in enumerate(lines):
                    ctext(d, 1470 + j * 60 + (1 - ka) * 30, ln, ff, (255, 255, 255), 5)
        ctext(d, 1740, 'COMMENT YOUR SCORE ↓' if self.Q['kind'] == 'words' else 'KEEP COUNT ↓', font(F8, 36), (230, 230, 240), 4)
        return im

    def outro(self, t, lt):
        im = self.background(t, .6); d = ImageDraw.Draw(im)
        if self.Q['kind'] == 'words':
            ctext(d, 520, 'YOUR SCORE?', font(F9, 130), (255, 214, 80), 10)
            for j in range(7):
                kk = back((lt - .2 - j * .08) / .35)
                if kk <= 0: continue
                x = 95 + j * 130; y = 760 + (1 - kk) * 60
                rr(d, (x, y, x + 115, y + 115), 30, OPT_COL[j % 3] if j < 6 else GREEN, (255, 255, 255), 4)
                ctext(d, y + 30, f'{j}/6', font(F9, 44), (255, 255, 255), x=x + 57 - d.textlength(f'{j}/6', font=font(F9, 44)) / 2)
            ctext(d, 1000, 'COMMENT IT &', font(F9, 60), (255, 255, 255), 6)
            ctext(d, 1080, 'SEND TO YOUR MOST', font(F9, 60), (255, 255, 255), 6)
            ctext(d, 1160, 'LEBANESE FRIEND', font(F9, 60), (255, 255, 255), 6)
            nxt = self.Q['outro_next'].upper().rstrip('!')
            bw_ = d.textlength(nxt, font=font(F9, 58)) + 80
            if lt > 1.5:
                rr(d, ((W - bw_) / 2, 1330, (W + bw_) / 2, 1450), 40, self.col)
                ctext(d, 1352, nxt, font(F9, 58), (255, 255, 255), 5)
        else:
            ctext(d, 330, 'YOUR RESULT', font(F9, 110), (255, 214, 80), 10)
            for j, (sc, lab) in enumerate(self.Q['tiers']):
                kk = back((lt - .2 - j * .25) / .4)
                if kk <= 0: continue
                y = 560 + j * 200; x = 80 + (1 - kk) * 600
                rr(d, (x, y, x + W - 160, y + 165), 40, [GREEN, OPT_COL[0], OPT_COL[2], OPT_COL[1]][j], (255, 255, 255), 5)
                d.text((x + 40, y + 45), sc, font=font(F9, 64), fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 15, 30))
                fo = fit(d, lab, F9, 54, W - 160 - 300)
                d.text((x + 250, y + 82 - fo.size * .62), lab, font=fo, fill=(255, 255, 255), stroke_width=3, stroke_fill=(20, 15, 30))
            if lt > 1.6:
                ctext(d, 1420, 'COMMENT YOUR RESULT', font(F9, 62), (255, 255, 255), 6)
                ctext(d, 1500, '& SEND THIS TO YOUR FRIENDS', font(F8, 46), (235, 235, 245), 5)
                ctext(d, 1610, 'FOLLOW FOR MORE 🇱🇧'.replace(' 🇱🇧', ''), font(F9, 56), (255, 214, 80), 6)
        return im

def render(key):
    r = R(key); n = int(r.T * FPS)
    out = f'bth_q_{key}.mp4'; tmp = f'v_{key}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', f'q_{key}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '6M', '-bufsize', '12M',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(np.asarray(r.frame(i / FPS).convert('RGB')).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    print(out, round(r.T, 1), flush=True)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'vo':
        for k in sys.argv[2:]: make_vo(k)
    elif cmd == 'render':
        for k in sys.argv[2:]: render(k)
    elif cmd == 'still':
        r = R(sys.argv[2])
        for tt in sys.argv[3:]:
            r.frame(float(tt)).convert('RGB').save(f'qs_{sys.argv[2]}_{tt}.png')
