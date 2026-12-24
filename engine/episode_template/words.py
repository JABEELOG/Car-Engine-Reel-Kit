"""word timings from faster-whisper matched to the script words, clamped to voiced spans -> build/words.json"""
import json,wave,re,difflib,numpy as np
from faster_whisper import WhisperModel
TL=json.load(open('build/timeline.json',encoding='utf-8'))['beats']; m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4); out=[]
n_=lambda w:re.sub(r"[^a-z0-9]","",w.lower())
for b in TL:
    w=wave.open(f"build/voice/{b['id']}.wav"); x=np.frombuffer(w.readframes(10**9),np.int16).astype(np.float32)/32768; y=np.interp(np.arange(0,len(x),3),np.arange(len(x)),x).astype(np.float32)
    H=[q for s in m.transcribe(y,language='tl',word_timestamps=True,initial_prompt=b['text'],beam_size=3)[0] for q in s.words]; W=b['text'].split()
    hop=480; r=np.sqrt(np.mean(x[:len(x)//hop*hop].reshape(-1,hop)**2,1)); v=r>max(.012,np.percentile(r,90)*.12)
    vs=np.concatenate([[0],np.cumsum(v)])*.01; tm=np.arange(len(vs))*.01                      # voiced clock
    wt=np.array([len(q)+1.5 for q in W]); c=np.concatenate([[0],np.cumsum(wt)])/wt.sum()*vs[-1]; an={0:0.,len(W):vs[-1]}
    hw=[n_(q.word) for q in H]; sw=[n_(q) for q in W]
    for i,a in enumerate(sw):                                                                   # best close match in order
        pass
    for tag,i0,i1,j0,j1 in difflib.SequenceMatcher(None,sw,hw,autojunk=False).get_opcodes():
        if tag=='equal' or (tag=='replace' and i1-i0==j1-j0):
            for k in range(i1-i0): an[i0+k]=float(np.interp(H[j0+k].start,tm,vs)) if i0+k else 0.
    ks=sorted(an); val=[]; 
    for k in ks: val.append(max(val[-1]+.05 if val else 0,an[k]))
    e=np.interp(c,[c[k] for k in ks],val); e=np.minimum(e,vs[-1])
    st=[float(np.searchsorted(vs,z+1e-6)-1)*.01 for z in e[:-1]]; en=[float(np.searchsorted(vs,z-1e-6))*.01 for z in e[1:]]
    for q,s,f in zip(W,st,en): out.append(dict(beat=b['id'],w=q,s=round(b['vstart']+max(0,s),3),e=round(b['vstart']+max(f,s+.05),3)))
    print(b['id'],f"{len(an)-1}/{len(W)}",' '.join(f"{q['w']}@{q['s']:.2f}" for q in out[-len(W):]),flush=True)
json.dump(out,open('build/words.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
