import numpy as np, colorsys, sys, json
P=json.loads(sys.argv[1]); outp=sys.argv[2]
N=33; g=np.linspace(0,1,N); b,gg,r=np.meshgrid(g,g,g,indexing='ij'); rgb=np.stack([r,gg,b],-1).reshape(-1,3)
def sm(x,a,b_): t=np.clip((x-a)/(b_-a),0,1); return t*t*(3-2*t)
def band(h,c,w): d=np.abs((h-c+180)%360-180); return np.clip(1-d/w,0,1)
x=np.power(rgb,P["gamma"])                       # exposure / density (gamma>1 = darker)
x=x+P["contrast"]*np.sin(np.pi*(x-0.5))*x*(1-x)*2  # S curve
x=P["toe"]+(P["shoulder"]-P["toe"])*np.clip(x,0,1)
hsv=np.array([colorsys.rgb_to_hsv(*p) for p in x]); h,s,v=hsv[:,0]*360,hsv[:,1],hsv[:,2]
skin=band(h,25,22)
h=h+P["gold"]*band(h,70,35)+P["green"]*band(h,120,45)+P["blue"]*band(h,215,40)
mid=sm(v,0.05,0.35)*(1-0.6*sm(v,0.75,1.0))
gain=(1+P["sat"]*mid)*(1-0.15*skin)*(1-P["redtame"]*band(h,358,15))
gain=gain+P["goldsat"]*band(h,40,25)*mid+P["tealsat"]*band(h,200,40)*mid
gain=gain*(1-P["hidesat"]*sm(v,0.7,1.0))
s=np.clip(s*gain,0,1); h=h%360
x=np.array([colorsys.hsv_to_rgb(a/360,b2,c) for a,b2,c in zip(h,s,v)])
L=x@np.array([0.2126,0.7152,0.0722]); sh=(1-sm(L,0,0.5))[:,None]; hi=sm(L,0.5,1)[:,None]
x=np.clip(x+sh*np.array(P["shadow"])+hi*np.array(P["high"]),0,1)
open(outp,"w").write(f"LUT_3D_SIZE {N}\n"+"".join("%.6f %.6f %.6f\n"%tuple(p) for p in x))
