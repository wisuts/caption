import sys,json,subprocess,numpy as np
f,bj=sys.argv[1],json.load(open(sys.argv[2]))
p=subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-vf","crop=1080:1000:0:211,scale=270:250,format=gray","-f","rawvideo","-"],capture_output=True)
fr=np.frombuffer(p.stdout,np.uint8).reshape(-1,250,270).astype(float)
lit=(fr>170).sum((1,2))
bad=0
for b in bj["beats"][1:]:
    i0=int(b["start"]*30)-3; seg=lit[i0:i0+60]
    # flash = some bright, then near-nothing, then bright again within the window after the beat start
    s=list(seg); flag=[]
    for k in range(4,len(s)-4):
        if s[k]<0.15*max(s[k-3:k]+[1]) and max(s[k+1:k+12]+[0])>0.6*max(s[k-3:k]+[1]) and max(s[k-3:k])>300:
            flag.append(round((i0+k)/30,2))
    print(b["type"],b["start"],"flash-like dips at",flag[:5]); bad+=len(flag)
# audio seam
a=subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-ac","1","-ar","48000","-f","f32le","-"],capture_output=True).stdout
x=np.frombuffer(a,np.float32); n=2400
print("audio rms last 50ms %.4f first 50ms %.4f; sample jump %.4f"%(np.sqrt((x[-n:]**2).mean()),np.sqrt((x[:n]**2).mean()),abs(x[-1]-x[0])))
print("frame diff last vs first:", round(float(np.abs(fr[-1]-fr[0]).mean()),2))
