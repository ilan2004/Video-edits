# prints colorlevels filter for a clip: stretch luminance so blacks ~1st pct and whites ~99.7 pct
import sys, subprocess, numpy as np
f,t=sys.argv[1],sys.argv[2]; pre=(sys.argv[3]+",") if len(sys.argv)>3 and sys.argv[3] else ""
raw=subprocess.run(["ffmpeg","-v","error","-ss",t,"-i",f,"-frames:v","1","-vf",pre+"scale=480:-2","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.uint8).reshape(-1,3)/255.0; L=a@[0.2126,0.7152,0.0722]
lo=min(np.percentile(L,0.8),0.10); hi=max(np.percentile(L,99.7),0.80)
lo=lo*0.85; hi=min(1,hi+0.01)
print(f"colorlevels=rimin={lo:.3f}:gimin={lo:.3f}:bimin={lo:.3f}:rimax={hi:.3f}:gimax={hi:.3f}:bimax={hi:.3f}")
