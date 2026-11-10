"""หาเฟรมที่แวบเข้ามาเฟรมเดียว (ต่างจากเฟรมก่อน/หลัง แต่เฟรมก่อน≈เฟรมหลัง) และจุดที่ภาพกระโดดผิดปกติ"""
import subprocess, sys, numpy as np
v=sys.argv[1]; fps=float(sys.argv[2]) if len(sys.argv)>2 else 25
raw=subprocess.run(["ffmpeg","-v","error","-i",v,"-vf","scale=135:240,format=gray","-f","rawvideo","-"],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,240,135).astype(np.float32)
n=len(fr); print(v,n,"frames")
d=np.array([np.abs(fr[i+1]-fr[i]).mean() for i in range(n-1)])   # d[i] = ต่างระหว่าง i และ i+1
sus=[]
for i in range(1,n-1):
    dp,dn=d[i-1],d[i]; dpn=np.abs(fr[i+1]-fr[i-1]).mean()
    if min(dp,dn)>3.0 and dpn<0.5*min(dp,dn): sus.append((i,round(i/fps,2),round(dp,1),round(dn,1),round(dpn,1)))
print("แวบเฟรมเดียว:",sus if sus else "ไม่พบ")
med=np.median(d); big=[(i+1,round((i+1)/fps,2),round(x,1)) for i,x in enumerate(d) if x>max(12,6*med)]
print("จุดภาพเปลี่ยนแรง (ตัด/ทรานสิชัน):",big)
