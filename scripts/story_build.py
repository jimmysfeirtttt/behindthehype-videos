"""Story pipeline.  STORY=<name> python3 story_build.py vo | final
   rendering of segments: STORY=<name> python3 story_render.py <idx...>"""
import os, sys, json, subprocess, importlib
import numpy as np, soundfile as sf
STORY = os.environ['STORY']; ROOT = os.environ.get('BTH_ROOT', '/home/claude')
M = importlib.import_module(f'{STORY}_script')
SR = 24000

def vo():
    sys.path.insert(0, ROOT + '/tts')
    from kokoro_onnx import Kokoro
    k = Kokoro(ROOT + '/tts/kokoro-v1.0.onnx', ROOT + '/tts/voices-v1.0.bin')
    out = []; tl = []; t = 0.0
    for sid, img, line, hl, cam in M.SHOTS:
        s, sr = k.create(line, voice=M.VOICE, speed=M.SPEED, lang='en-us')
        gap = .35 if cam == 'outro' else .18
        seg = np.concatenate([s.astype(np.float32), np.zeros(int(SR * gap), np.float32)])
        if cam == 'outro': seg = np.concatenate([seg, np.zeros(int(SR * 1.0), np.float32)])
        tl.append(dict(id=sid, img=img, line=line, hl=sorted(hl), cam=cam, start=t, dur=len(seg) / SR, speech=len(s) / SR))
        out.append(seg); t += len(seg) / SR
    sf.write(f'{STORY}_vo.wav', np.concatenate(out), SR)
    json.dump(tl, open(f'{STORY}_tl.json', 'w'), indent=1)
    print(STORY, round(t, 2))

def mix():
    tl = json.load(open(f'{STORY}_tl.json'))
    v, _ = sf.read(f'{STORY}_vo.wav'); N = len(v); t = np.arange(N) / SR
    rng = np.random.default_rng(7)
    pad = np.zeros(N)
    for f, a in [(55, .5), (82.4, .35), (110, .3), (164.8, .12), (220, .06)]:
        pad += a * np.sin(2 * np.pi * f * t + np.sin(t * .3 + f) * 2) * (.75 + .25 * np.sin(t * .23 + f))
    noise = np.convolve(rng.standard_normal(N), np.ones(400) / 400, 'same')
    pad = pad * .05 + noise * .4
    pad *= np.minimum(1, t / 2) * np.minimum(1, (t[-1] - t) / 2)
    fx = np.zeros(N)
    def add(at, sig):
        i = int(at * SR); n = min(len(sig), N - i)
        if n > 0 and i >= 0: fx[i:i + n] += sig[:n]
    for s in tl[1:]:
        n = int(.5 * SR); w = np.convolve(rng.standard_normal(n), np.ones(30) / 30, 'same')
        add(s['start'] - .25, .35 * w * np.sin(np.linspace(0, np.pi, n)) ** 2)
    for s in tl:
        if s['id'] in M.BOOMS:
            n = int(2.2 * SR); x = np.arange(n) / SR
            add(s['start'], .55 * np.sin(2 * np.pi * (48 - 14 * x) * x) * np.exp(-x * 1.8))
    m = v * 1.0 + pad + fx
    m /= max(1, np.abs(m).max() / .95)
    sf.write(f'{STORY}_mix.wav', m.astype(np.float32), SR)

def final():
    tl = json.load(open(f'{STORY}_tl.json'))
    open(f'{STORY}_list.txt', 'w').write(''.join(f"file 'seg_{STORY}_{s['id']}.mp4'\n" for s in tl))
    mix()
    out = f'bth_story_{STORY}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{STORY}_list.txt', '-i', f'{STORY}_mix.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '7M', '-bufsize', '14M',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out + '.tmp.mp4'], check=True)
    os.replace(out + '.tmp.mp4', out); print(out)

if __name__ == '__main__':
    {'vo': vo, 'final': final, 'mix': mix}[sys.argv[1]]()
