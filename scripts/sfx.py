import numpy as np, subprocess, wave, os
S="/tmp/claude-0/s/739920616648/scratchpad"; SR=48000
src=open(f"{S}/build7.py").read().split("def hdr")[0].replace('MODE=sys.argv[1]','MODE="x"')
exec(src)
total=sum(round((t1-t0)*30)/30 for t0,t1 in cuts); N=int(total*SR)+SR
def readclip(f,st,d):
    raw=subprocess.run(["ffmpeg","-v","error","-ss",str(st),"-i",f,"-t",str(d),"-vn","-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.float32).reshape(-1,2).copy(); return a
def rms(a): return np.sqrt((a**2).mean())+1e-9
nat=np.zeros((N,2),np.float32)
# section gains for the natural-sound bed
drop=V(92.879); brk=V(123.843); grv=V(125.778); outro=cuts[-2][0]
def gain(t0,c):
    if t0<13.5: return 0.10       # intro wind
    if t0<30.9: return 0.07       # arriving
    if t0<drop-0.01: return 0.09  # climb: steps, breath
    if c=="5636": return 0.12
    if t0<brk-0.01: return 0.04   # drop: music leads
    if t0<grv-0.01: return 0.15   # break
    if t0<outro-0.01: return 0.14 # groove: laughter, voices
    return 0.12                   # outro
for i,((c,st,sp,nb,yp),(t0,t1)) in enumerate(zip(plan,cuts)):
    d=t1-t0; a=readclip(f"{FOOT}/IMG_{c}.mov",st,d+0.1)
    if len(a)==0: continue
    a=a/rms(a)*0.1*gain(t0,c)/0.1*0.5   # level-match each clip, then section gain
    a=np.clip(a,-0.9,0.9)
    n=min(len(a),int(d*SR)+int(0.06*SR)); a=a[:n]
    fl=int(0.04*SR); env=np.ones(n); env[:fl]=np.linspace(0,1,fl); env[-fl:]=np.linspace(1,0,fl); a=a*env[:,None]
    s=int(t0*SR); e=min(N,s+n); nat[s:e]+=a[:e-s]
rng=np.random.default_rng(7)
def lp(x,cut):  # one-pole lowpass with per-sample cutoff (Hz) array or scalar
    cut=np.broadcast_to(cut,x.shape); y=np.zeros_like(x); z=0.0
    al=1-np.exp(-2*np.pi*cut/SR)
    for k in range(len(x)): z+=al[k]*(x[k]-z); y[k]=z
    return y
def whoosh(dur=0.55,up=True,amp=0.35):
    n=int(dur*SR); t=np.linspace(0,1,n); x=rng.standard_normal(n)
    cut=200+5800*(t if up else 1-t)**1.6
    y=lp(x,cut)-lp(lp(x,cut),cut*0.25)
    env=np.sin(np.pi*t)**1.5; y=y*env; y=y/np.abs(y).max()*amp
    pan=np.linspace(-0.6,0.6,n) if up else np.linspace(0.6,-0.6,n)
    return np.stack([y*(1-pan)/1.6*1.6/2+y*0.25,y*(1+pan)/1.6*1.6/2+y*0.25],1)
def riser(dur,amp=0.3):
    n=int(dur*SR); t=np.linspace(0,1,n); x=rng.standard_normal(n)
    y=lp(x,300+9000*t**2.2)-lp(x,120+2500*t**2.2)
    tone=np.sin(2*np.pi*np.cumsum(220+660*t**2)/SR)*0.25
    y=(y/np.abs(y).max()+tone)*(t**2.4)*amp
    return np.stack([y,y],1)
def boom(amp=0.9):
    n=int(2.2*SR); t=np.arange(n)/SR; f=55*np.exp(-t*0.6)+32
    y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.2)
    click=lp(rng.standard_normal(n),2500)*np.exp(-t*40)*0.6
    y=(y+click)*amp; return np.stack([y,y],1)
def reverse_swell(dur=1.6,amp=0.28):
    w=whoosh(dur,True,amp); t=np.linspace(0,1,len(w))[:,None]; return w*(t**2)/ (t**2).max()
fx=np.zeros((N,2),np.float32)
def put(sig,at):
    s=int(at*SR); 
    if s<0: sig=sig[-s:]; s=0
    e=min(N,s+len(sig)); fx[s:e]+=sig[:e-s]
drop=V(92.879); cutstarts=[t0 for t0,_ in cuts]
put(riser(drop-cutstarts[[c for c,*_ in plan].index("5623")]+0.0,0.95), cutstarts[[c for c,*_ in plan].index("5623")])
w=whoosh(0.7,True,0.4); put(w,drop-0.6)
put(boom(0.85),drop)
put(reverse_swell(1.8,0.22),13.536-1.7)            # bass entry
for (c,st,sp,nb,yp),(t0,t1) in zip(plan,cuts):     # fast cuts get small whooshes
    if nb==0.5: put(whoosh(0.32,True,0.22),t0-0.16)
i_break=[c for c,*_ in plan].index("7606"); put(whoosh(0.9,False,0.3),cutstarts[i_break]-0.1)
i_groove=i_break+1; put(reverse_swell(1.2,0.25),cutstarts[i_groove]-1.15); put(boom(0.45),cutstarts[i_groove])
put(reverse_swell(2.5,0.18),cutstarts[-1]-2.4)
i_drop=[c for c,*_ in plan].index('5636')
for t in [cutstarts[i] for i in range(i_drop+1,i_drop+16,4)]: put(whoosh(0.45,True,0.18),t-0.22)  # accents on the drop phrase
# music edit
raw=subprocess.run(["ffmpeg","-v","error","-i",f"{R}/audio/ray_sushin_shyam.mp3","-filter_complex",
  f"[0:a]asplit[x][y];[x]atrim=0:{A1},asetpts=PTS-STARTPTS[a1];[y]atrim={B0}:{SONG_END},asetpts=PTS-STARTPTS[a2];[a1][a2]acrossfade=d={XF}:c1=qsin:c2=qsin",
  "-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
mus=np.frombuffer(raw,np.float32).reshape(-1,2).copy()[:N]; mus=np.pad(mus,((0,N-len(mus)),(0,0)))
mix=mus*0.85+nat+fx
L=int(total*SR); mix=mix[:L]; fo=int(3.5*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
mix=mix/np.abs(mix).max()*0.95
pcm=(mix*32767).astype(np.int16)
with wave.open(f"{S}/sfx/final_mix.wav","wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
for name,arr in [("nat",nat[:L]),("fx",fx[:L])]:
    p=(np.clip(arr,-1,1)*32767).astype(np.int16)
    with wave.open(f"{S}/sfx/{name}.wav","wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(p.tobytes())
print("mix done",total, "drop",drop)
