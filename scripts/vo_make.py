import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/tts')
from kokoro_onnx import Kokoro
from purple_script import SHOTS, VOICE, SPEED
k = Kokoro('/home/claude/tts/kokoro-v1.0.onnx', '/home/claude/tts/voices-v1.0.bin')
sr = 24000; out = []; tl = []; t = 0.0
for sid, img, line, hl, cam in SHOTS:
    s, sr = k.create(line, voice=VOICE, speed=SPEED, lang='en-us')
    s = np.trim_zeros(np.where(np.abs(s) < 0.003, 0, s)) if False else s
    pad = np.zeros(int(sr * 0.18), np.float32)
    seg = np.concatenate([s.astype(np.float32), pad])
    tl.append(dict(id=sid, img=img, line=line, hl=sorted(hl), cam=cam, start=t, dur=len(seg) / sr, speech=len(s) / sr))
    out.append(seg); t += len(seg) / sr
sf.write('purple_vo.wav', np.concatenate(out), sr)
json.dump(tl, open('purple_tl.json', 'w'), indent=1)
print(round(t, 2), [round(x['dur'], 2) for x in tl])
