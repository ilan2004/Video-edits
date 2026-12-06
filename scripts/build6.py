import subprocess, glob, os, sys
S="/tmp/claude-0/s/739920616648/scratchpad"; R="/home/user/Video-edits"; FOOT=f"{R}/footage"; F=f"{S}/fonts"
MODE=sys.argv[1]; SEG=f"{S}/seg6_{MODE}"; os.makedirs(SEG,exist_ok=True); OUT=f"{S}/hike_story_v3_{MODE}.mp4"
BAR=138; VH=1080-2*BAR
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
# (clip, src_start, speed, cut_end, vertical framing 0=top..1=bottom)
shots=[("7571",0.4,0.5,1.70,0.5),("5563",0.6,0.7,3.25,0.45),("5656",0.3,1.0,4.38,0.4),
("5642",3.0,1.0,5.40,0.45),("7492",0.7,0.8,6.70,0.5),("5679",5.6,1.0,8.56,0.5),("5679",9.6,1.0,9.60,0.5),
("7607",0.15,0.9,10.46,0.5),("5644",0.9,0.8,11.66,0.3),("5627",1.0,1.0,13.68,0.45),("5623",0.9,1.0,14.90,0.35),
("5644",3.05,0.7,16.62,0.05),("5636",0.9,0.5,18.36,0.72),("7490",1.2,0.6,19.46,0.35),("7517",0.0,0.6,21.28,0.6),
("7489",0.0,0.9,22.28,0.4),("5686",1.4,0.6,23.62,0.35),("5562",1.4,0.8,24.95,0.3),("5685",4.0,0.9,26.28,0.3)]
durs=[];prev=0
for s in shots: durs.append(s[3]-prev); prev=s[3]
def hdr(f): return subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=color_transfer","-of","csv=p=0",f],capture_output=True,text=True).stdout.strip()=="arib-std-b67"
for i,(c,st,sp,_,yp) in enumerate(shots):
    f=f"{FOOT}/IMG_{c}.mov"; d=durs[i]; o=f"{SEG}/{i:02d}.mp4"
    if os.path.exists(o) and os.path.getsize(o)>0: continue
    pre=TM+"," if hdr(f) else ""
    if MODE=="raw": GR="format=yuv420p"
    else:
        LV=subprocess.run(["python3","-I",f"{S}/levels.py",f,str(st+d*sp/2),pre.rstrip(",")],capture_output=True,text=True).stdout.strip()
        # cine film: LUT + halation glow on highlights + organic luma grain
        GR=(f"format=rgb24,{LV},lut3d={S}/C.cube:interp=tetrahedral,format=gbrp,split[m][h];"
            f"[h]curves=all='0/0 0.72/0 1/1',gblur=sigma=22,colorchannelmixer=rr=1:gg=0.45:bb=0.2[hl];"
            f"[m][hl]blend=all_mode=screen:all_opacity=0.35,format=yuv420p,noise=c0s=9:c0f=t,gblur=sigma=0.35")
    vf=(f"{pre}setpts=(PTS-STARTPTS)/{sp},fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,{GR},"
        f"crop=1920:{VH}:0:{int((1080-VH)*yp)},pad=1920:1080:0:{BAR}:black,"
        f"tpad=stop_mode=clone:stop_duration=1,trim=duration={d:.4f},setpts=PTS-STARTPTS")
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(st),"-i",f,"-an","-filter_complex",f"[0:v]{vf}[o]","-map","[o]","-t",f"{d:.4f}","-c:v","libx264","-crf","14","-preset","fast",o],check=True)
    print(i,c,round(d,3),flush=True)
def A(t0,t1,fi=0.35,fo=0.3): return f"if(lt(t,{t0}),0,if(lt(t,{t0+fi}),(t-{t0})/{fi},if(lt(t,{t1-fo}),1,if(lt(t,{t1}),({t1}-t)/{fo},0))))"
def esc(s): return s.replace(":","\\:").replace("'","\u2019").replace(",","\\,")
H="shadowcolor=black@0.45:shadowx=0:shadowy=3"
# film-title text: typewriter kicker + tracked condensed caps, with a slow drift
titles=[(4.42,6.5,"but us?","CourierPrime.ttf",36,"h/2-98"),(4.95,6.5,"W E   C L I M B   M O U N T A I N S","BebasNeue.ttf",124,"h/2-48"),
        (16.62,18.2,"I   S E E   A   V I E W .","BebasNeue.ttf",96,"h*0.62"),
        (23.62,26.0,"man...","CourierPrime.ttf",36,"h*0.64"),(24.2,26.0,"T H A T ’ S   E N O U G H .","BebasNeue.ttf",124,"h*0.64+48")]
dt=[]
if MODE!="raw":
    for t0,t1,txt,font,size,y in titles:
        yy=f"{y}+10*(1-min(1\\,max(0\\,(t-{t0})/0.6)))"
        dt.append(f"drawtext=fontfile={F}/{font}:text='{esc(txt)}':fontsize={size}:fontcolor=white:x=(w-text_w)/2:y={yy}:{H}:alpha='{A(t0,t1)}'")
inp=[];fc=[f"[{k}:v]settb=AVTB,setpts=PTS-STARTPTS[s{k}]" for k in range(len(shots))]
for i in range(len(shots)): inp+=["-i",f"{SEG}/{i:02d}.mp4"]
fc.append("".join(f"[s{k}]" for k in range(len(shots)))+f"concat=n={len(shots)}:v=1:a=0[cat]")
total=sum(durs)
fc.append(f"[cat]{''.join(x+',' for x in dt)}fade=t=in:st=0:d=0.5,fade=t=out:st={total-0.7:.3f}:d=0.7[vout]")
fc.append(f"[{len(shots)}:a]afade=t=out:st=25.4:d=0.9[a]")
inp+=["-i",f"{R}/audio/voiceover_malayalam.m4a"]
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(fc),"-map","[vout]","-map","[a]","-c:v","libx264","-crf","17","-preset","slow","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",OUT],check=True)
print("total",round(total,3))
