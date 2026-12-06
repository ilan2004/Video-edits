import subprocess, os, sys, numpy as np
S="/tmp/claude-0/s/739920616648/scratchpad"; R="/home/user/Video-edits"; FOOT=f"{R}/footage"; F=f"{S}/fonts"
MODE=sys.argv[1]; SEG=f"{S}/seg7_{MODE}"; os.makedirs(SEG,exist_ok=True); OUT=f"{S}/ray_edit_{MODE}.mp4"
BAR=138; VH=1080-2*BAR; XF=0.04
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
A1,B0,SONG_END=30.953,61.916,147.6
OFF=B0-A1+XF
bars=np.load(f"{S}/bars.npy"); vb=sorted([b for b in bars if b<A1-0.01]+[A1]+[b-OFF for b in bars if b>=B0-0.01 and b-OFF<200])
vb=[0.0]+[b for b in vb if b>0.5]
vb=[b for i,b in enumerate(vb) if i==0 or b-vb[i-1]>0.2]
def V(song_t): return song_t if song_t<A1 else song_t-OFF
END=V(SONG_END)
P=0.4838*4
# sections: list of (clip, start, speed, length_in_bars, yframe)
plan=[
# INTRO ambient
("7571",0.05,0.55,2,0.5),("5563",0.1,0.85,2,0.45),("5565",0.0,0.7,2,0.45),("5656",0.5,1.0,1,0.4),
# BASS IN - arriving
("5694",0.3,1.0,2,0.45),("7611",1.0,1.0,2,0.5),("5690",2.0,1.0,2,0.45),("5691",1.5,1.0,1,0.4),("5692",1.0,1.0,1,0.45),("5684",0.3,1.0,1,0.4),
# BUILD - the climb
("5641",3.5,1.0,2,0.45),("5608",1.0,1.0,1,0.45),("5680",2.0,1.0,1,0.45),("5642",3.0,1.0,2,0.45),("5643",2.5,1.0,1,0.45),("7607",0.1,0.9,1,0.5),
("5679",4.5,1.0,1,0.5),("7492",0.5,0.9,1,0.5),("5688",0.5,1.0,1,0.4),("5568",1.0,1.0,1,0.4),("5644",0.5,1.0,1,0.3),
("5627",1.0,1.0,0.5,0.45),("5683",1.0,1.0,0.5,0.4),("5609",0.4,1.0,0.5,0.45),("5614",0.3,1.0,0.5,0.45),("5623",1.0,1.0,1,0.35),
# DROP - the view
("5636",0.8,0.5,2,0.72),("5562",0.8,0.9,1,0.3),("7490",1.0,0.8,1,0.35),("5649",0.8,0.7,1,0.3),("7489",0.0,0.9,1,0.4),("5564",0.5,0.8,1,0.3),
("5573",0.2,1.0,1,0.4),("7517",0.0,0.55,1,0.6),("5686",1.0,0.7,1,0.35),("5653",1.5,0.8,1,0.4),("5615",3.0,1.0,1,0.4),("5572",1.0,1.0,1,0.35),
("7572",0.6,0.7,1,0.55),("5654",0.5,1.0,1,0.4),("5600",0.0,0.4,1,0.4),
# BREAK
("7606",0.0,0.5,1,0.5),
# GROOVE - the fun
("5628",0.05,0.9,1,0.3),("5632",0.5,1.0,1,0.45),("7551",0.5,0.9,1,0.35),("5685",0.5,1.0,1,0.3),("7608",0.05,0.75,1,0.35),
("5569",0.1,1.0,1,0.4),("7493",0.1,1.0,1,0.35),("5607",1.0,1.0,1,0.4),("5617",1.0,1.0,1,0.45),
# OUTRO - sunset
("5578",0.8,0.8,1,0.4),("5581",2.0,0.7,None,0.35)]
# assign cut times from bar grid
cuts=[];t=0.0;bi=0
for c,st,sp,nb,yp in plan:
    if nb is None: e=END
    else:
        # advance nb bars from t using local bar length
        k=max(i for i,b in enumerate(vb) if b<=t+1e-3); e=vb[k+int(nb)] if nb>=1 else t+P*nb
        if nb>=1 and nb!=int(nb): e=vb[k+int(nb)]+P*(nb-int(nb))
    cuts.append((t,e)); t=e
def hdr(f): return subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=color_transfer","-of","csv=p=0",f],capture_output=True,text=True).stdout.strip()=="arib-std-b67"
durs=[]
for i,((c,st,sp,nb,yp),(t0,t1)) in enumerate(zip(plan,cuts)):
    f=f"{FOOT}/IMG_{c}.mov"; d=round((t1-t0)*30)/30; durs.append(d); o=f"{SEG}/{i:02d}.mp4"
    if os.path.exists(o) and os.path.getsize(o)>0: continue
    pre=TM+"," if hdr(f) else ""
    if MODE=="raw": GR="format=yuv420p"
    else:
        LV=subprocess.run(["python3","-I",f"{S}/levels.py",f,str(st+d*sp/2),pre.rstrip(",")],capture_output=True,text=True).stdout.strip()
        GR=(f"format=rgb24,{LV},lut3d={S}/C.cube:interp=tetrahedral,format=gbrp,split[m][h];"
            f"[h]curves=all='0/0 0.72/0 1/1',gblur=sigma=22,colorchannelmixer=rr=1:gg=0.45:bb=0.2[hl];"
            f"[m][hl]blend=all_mode=screen:all_opacity=0.35,format=yuv420p,noise=c0s=9:c0f=t,gblur=sigma=0.35")
    vf=(f"{pre}setpts=(PTS-STARTPTS)/{sp},fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,{GR},"
        f"crop=1920:{VH}:0:{int((1080-VH)*yp)},pad=1920:1080:0:{BAR}:black,"
        f"tpad=stop_mode=clone:stop_duration=2,trim=duration={d:.4f},setpts=PTS-STARTPTS")
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(st),"-i",f,"-an","-filter_complex",f"[0:v]{vf}[o]","-map","[o]","-t",f"{d:.4f}","-c:v","libx264","-crf","15","-preset","fast",o],check=True)
    print(i,c,f"{t0:.2f}-{t1:.2f}",flush=True)
total=sum(durs)
def A(t0,t1,fi=0.6,fo=0.6): return f"if(lt(t,{t0}),0,if(lt(t,{t0+fi}),(t-{t0})/{fi},if(lt(t,{t1-fo}),1,if(lt(t,{t1}),({t1}-t)/{fo},0))))"
H="shadowcolor=black@0.45:shadowx=0:shadowy=3"
dt=[]
if MODE!="raw":
    T=[(5.2,12.6,"W E   C L I M B   M O U N T A I N S","BebasNeue.ttf",124,"h/2-40"),(6.2,12.6,"0 6 . 1 2 . 2 0 2 6","CourierPrime.ttf",30,"h/2+82"),
       (total-4.2,total-0.6,"until next time.","CourierPrime.ttf",46,"h/2-20")]
    for t0,t1,txt,font,size,y in T:
        yy=f"{y}+10*(1-min(1\\,max(0\\,(t-{t0})/0.8)))"
        dt.append(f"drawtext=fontfile={F}/{font}:text='{txt}':fontsize={size}:fontcolor=white:x=(w-text_w)/2:y={yy}:{H}:alpha='{A(t0,t1)}'")
inp=[]
for i in range(len(plan)): inp+=["-i",f"{SEG}/{i:02d}.mp4"]
fc=[f"[{k}:v]settb=AVTB,setpts=PTS-STARTPTS[s{k}]" for k in range(len(plan))]
fc.append("".join(f"[s{k}]" for k in range(len(plan)))+f"concat=n={len(plan)}:v=1:a=0[cat]")
fc.append(f"[cat]{''.join(x+',' for x in dt)}fade=t=in:st=0:d=1.5,fade=t=out:st={total-2.2:.3f}:d=2.2[vout]")
n=len(plan)
fc.append(f"[{n}:a]atrim=0:{A1},asetpts=PTS-STARTPTS[a1];[{n+1}:a]atrim={B0}:{SONG_END},asetpts=PTS-STARTPTS[a2];[a1][a2]acrossfade=d={XF}:c1=qsin:c2=qsin,atrim=0:{total:.3f},afade=t=out:st={total-3.5:.3f}:d=3.5[a]")
inp+=["-i",f"{R}/audio/ray_sushin_shyam.mp3","-i",f"{R}/audio/ray_sushin_shyam.mp3"]
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(fc),"-map","[vout]","-map","[a]","-c:v","libx264","-crf","18","-preset","slow","-maxrate","24M","-bufsize","48M","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart",OUT],check=True)
print("total",round(total,3),"shots",len(plan),"drop at",round(V(92.879),2))
