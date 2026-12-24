"""voice + beeps only -> build/voice.wav (same level as audio.py), needed by gposes.py"""
import json,subprocess,wave,numpy as np
TL=json.load(open('build/timeline.json',encoding='utf-8')); SR=48000; N=int((TL['total']+1)*SR); v=np.zeros(N)
for b in TL['beats']: r=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f"build/voice/{b['id']}.wav",'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.int16)/32768.; i=int(b['vstart']*SR); v[i:i+len(r)]+=r
v=v/abs(v).max()*.9
for a,b in json.load(open('build/beeps.json')): v[int(a*SR):int(b*SR)]=0
with wave.open('build/voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((v*32000).astype(np.int16).tobytes())
