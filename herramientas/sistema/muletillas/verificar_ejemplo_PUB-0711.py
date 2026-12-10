import sys,json, soundfile as sf, sherpa_onnx, numpy as np, os
sys.path.insert(0,"repo/herramientas/sistema"); import video_clips as V
a,sr=sf.read("ov01/ed16.wav",dtype="float32")
d="models/sherpa-onnx-whisper-turbo/"; p=[f[:-11] for f in os.listdir(d) if f.endswith("-tokens.txt")][0]
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+p+"-encoder.int8.onnx",decoder=d+p+"-decoder.int8.onnx",tokens=d+p+"-tokens.txt",language="es",task="transcribe",num_threads=2)
def oir(s,e):
    st=rec.create_stream(); st.accept_waveform(sr,np.concatenate([a[int(s*sr):int(e*sr)],np.zeros(int(.3*sr),np.float32)])); rec.decode_stream(st); return st.result.text.strip()
m=json.load(open("ov01/mapa.json"))
print("TODO:", " ".join(oir(s,e) for s,e in V.trocear(a,sr,"models/silero_vad.onnx",m["jon"][0],m["jon"][1])))
for k in range(1,len(m["mapa"])):
    t=m["mapa"][k][0]; print(f"unión {k} @{t:.2f}: {oir(max(t-1.6,m['jon'][0]),t+1.6)}",flush=True)
