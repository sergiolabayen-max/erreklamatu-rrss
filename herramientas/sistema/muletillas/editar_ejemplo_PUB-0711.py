import subprocess, numpy as np, soundfile as sf, json
R="/tmp/claude-0/s/731379958210/scratchpad/"
PRES=[(93.43,103.96)]
JON=[(141.10,141.83),(143.72,146.50),(146.85,148.60),(150.24,151.00),(152.20,154.52),(157.80,161.80),(164.19,177.50),(177.97,183.72)]
GAP=0.35
def leer(ruta,sr,ch):
    raw=subprocess.run(["ffmpeg","-v","error","-i",ruta,"-ac",str(ch),"-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,ch)
for nombre,ruta,sr,ch in [("ed48",R+"ov/fuente.mp3",48000,2),("ed16",R+"ov/audio16.wav",16000,1)]:
    a=leer(ruta,sr,ch); f=int(0.015*sr); ramp=np.linspace(0,1,f)[:,None]
    def pz(s,e):
        x=a[int(s*sr):int(e*sr)].copy(); x[:f]*=ramp; x[-f:]*=ramp[::-1]; return x
    out=[pz(*PRES[0]), np.zeros((int(GAP*sr),ch),np.float32)]
    t=PRES[0][1]-PRES[0][0]+GAP; mapa=[]
    for s,e in JON:
        if mapa: out.append(np.zeros((int(0.08*sr),ch),np.float32)); t+=0.08
        mapa.append([round(t,3),round(t+e-s,3),s,e]); out.append(pz(s,e)); t+=e-s
    y=np.concatenate(out); sf.write(f"{nombre}.wav",y,sr)
json.dump({"pres":[0,round(PRES[0][1]-PRES[0][0],3)],"jon":[mapa[0][0],mapa[-1][1]],"mapa":mapa},open("mapa.json","w"),indent=1)
print(json.load(open("mapa.json"))["jon"], "antes Jon:",183.72-136.98)
