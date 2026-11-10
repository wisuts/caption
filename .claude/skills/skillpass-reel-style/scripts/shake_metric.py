"""วัดความสั่นของวิดีโอ: เลื่อนภาพรวมระหว่างเฟรม (phase correlation ระดับพิกเซลย่อย) -> sway = ความเบี่ยงเบนจากเส้นตรงของตำแหน่งสะสม (px ที่กว้าง 1080)"""
import subprocess, numpy as np
def shifts(video, w=480, h=270, fps_out=None):
    vf=f"scale={w}:{h},format=gray"
    raw=subprocess.run(["ffmpeg","-v","error","-i",video,"-vf",vf,"-f","rawvideo","-"],capture_output=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,h,w).astype(np.float32)
    win=np.outer(np.hanning(h),np.hanning(w)).astype(np.float32)
    out=[]
    for a,b in zip(fr[:-1],fr[1:]):
        A=np.fft.fft2((a-a.mean())*win);B=np.fft.fft2((b-b.mean())*win)
        R=A*np.conj(B);R/=np.abs(R)+1e-6
        r=np.fft.fftshift(np.fft.ifft2(R).real); y,x=np.unravel_index(r.argmax(),r.shape)
        def sub(v,c,n):  # parabolic sub-pixel
            if 0<c<n-1:
                l,m,rr=v[c-1],v[c],v[c+1]; d=(l-2*m+rr)
                return c+(0.5*(l-rr)/d if d!=0 else 0)
            return c
        yy=sub(r[:,x],y,h)-h//2; xx=sub(r[y,:],x,w)-w//2
        out.append((xx,yy))
    return np.array(out)
def shake(video, w=480):
    s=shifts(video,w=w, h=int(w*9/16))
    pos=np.cumsum(s,axis=0)
    k=9
    sm=np.stack([np.convolve(pos[:,i],np.ones(k)/k,mode="same") for i in range(2)],1)
    hf=(pos-sm)[k:-k]
    scale=1080/w
    return float(np.sqrt((hf**2).sum(1).mean())*scale), float(np.abs(np.diff(s,axis=0)).mean()*scale)


def sway(video, w=320):
    """sway RMS (px@1080) ใช้เลือกว่าจะกันสั่นหรือไม่ และเลือกช่วงที่นิ่งที่สุด"""
    sh = shifts(video, w=w, h=int(w * 9 / 16)) * (1080 / w)
    pos = np.cumsum(sh, axis=0)
    t = np.arange(len(pos))
    dev = np.stack([pos[:, i] - np.polyval(np.polyfit(t, pos[:, i], 1), t) for i in range(2)], 1)
    return float(np.sqrt((dev ** 2).sum(1).mean()))
