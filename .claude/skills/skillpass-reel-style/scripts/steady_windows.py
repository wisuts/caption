import subprocess, sys, numpy as np, json
B="/Users/artwisut/Downloads/A01-box/broll/"
w,h,fps=320,180,10
win=np.outer(np.hanning(h),np.hanning(w)).astype(np.float32)
def sub(v,c,n):
    if 0<c<n-1:
        l,m,r=v[c-1],v[c],v[c+1]; d=l-2*m+r
        return c+(0.5*(l-r)/d if d!=0 else 0)
    return c
def run(name):
    raw=subprocess.run(["ffmpeg","-v","error","-i",B+name+".MP4","-an","-vf",f"fps={fps},scale={w}:{h},format=gray","-f","rawvideo","-"],capture_output=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,h,w).astype(np.float32)
    F=[np.fft.fft2((f-f.mean())*win) for f in fr]
    s=[]
    for A,Bf in zip(F[:-1],F[1:]):
        R=A*np.conj(Bf); R/=np.abs(R)+1e-6
        r=np.fft.fftshift(np.fft.ifft2(R).real); y,x=np.unravel_index(r.argmax(),r.shape)
        s.append(((sub(r[y,:],x,w)-w//2),(sub(r[:,x],y,h)-h//2)))
    s=np.array(s)*(1080/w)
    return s
res={}
for name in sys.argv[1:]:
    s=run(name); pos=np.cumsum(s,axis=0); n=len(pos); W=4*fps
    wins=[]
    for st in range(0,n-W,fps):
        t=np.arange(W); seg=pos[st:st+W]
        dev=np.stack([seg[:,i]-np.polyval(np.polyfit(t,seg[:,i],1),t) for i in range(2)],1)
        wins.append((st/fps, float(np.sqrt((dev**2).sum(1).mean())), float(np.abs(s[st:st+W]).mean()*fps)))  # sway RMS px, speed px/s
    wins.sort(key=lambda x:x[1])
    res[name]=wins
    print(name,"dur %.0fs"%(n/fps),"best:",[ "%.0fs sway %.1f spd %.0f"%w for w in wins[:3]],"| median sway %.1f"%np.median([x[1] for x in wins]))
json.dump(res,open("steady.json","w"))
