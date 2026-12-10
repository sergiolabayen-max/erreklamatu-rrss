import sys, soundfile as sf, sherpa_onnx, numpy as np, os
a,sr=sf.read("ov/audio16.wav",dtype="float32")
if a.ndim>1: a=a.mean(axis=1)
d="models/sherpa-onnx-whisper-turbo/"; p=[f[:-11] for f in os.listdir(d) if f.endswith("-tokens.txt")][0]
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+p+"-encoder.int8.onnx",decoder=d+p+"-decoder.int8.onnx",tokens=d+p+"-tokens.txt",language="es",task="transcribe",num_threads=2)
def oir(s,e):
    st=rec.create_stream(); st.accept_waveform(sr,np.concatenate([a[int(s*sr):int(e*sr)],np.zeros(int(.3*sr),np.float32)])); rec.decode_stream(st); return st.result.text.strip()
for w in sys.argv[1:]:
    t0,t1=map(float,w.split(":")); print("== prefijos desde",t0,flush=True); prev=""
    t=t0+0.3
    while t<=t1+1e-6:
        r=oir(t0,t)
        if r!=prev: print(f"  hasta {t:7.2f}: {r}",flush=True); prev=r
        t+=0.15
