"""ใช้: python3 bgstab.py SRC start dur out.mp4 (ภาพต้นทางแนวตั้ง 1080x1920 แถบพื้นหลังอยู่ y 20-460)
กันสั่นจากพื้นหลัง (ไม่ล็อกหน้า): วัดการเลื่อนของผนัง/กรอบรูปด้านบนเทียบเฟรมแรก แล้วเลื่อนภาพกลับ (ซูมเผื่อขอบ)"""
import subprocess, sys, numpy as np
src, ss, dur, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
W, H, Z = 1080, 1920, 1.07
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", src, "-vf", "fps=25", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
y0, y1 = 20, 460
win = np.outer(np.hanning(y1 - y0), np.hanning(W))
def g(f): x = f[y0:y1, :, :].mean(2); return (x - x.mean()) * win
ref = np.fft.fft2(g(fr[0]))
def sub(v, c):
    l, m, r = v[c - 1], v[c], v[(c + 1) % len(v)]; d = l - 2 * m + r
    return c + (0.5 * (l - r) / d if d else 0)
sh = []
for f in fr:
    R = ref * np.conj(np.fft.fft2(g(f))); R /= np.abs(R) + 1e-9
    r = np.fft.ifft2(R).real; y, x = np.unravel_index(r.argmax(), r.shape)
    dy = sub(r[:, x], y); dx = sub(r[y, :], x)
    if dy > r.shape[0] / 2: dy -= r.shape[0]
    if dx > r.shape[1] / 2: dx -= r.shape[1]
    sh.append((dx, dy))
sh = np.array(sh)   # เลื่อนที่ต้องขยับภาพนี้เพื่อให้ตรงเฟรมแรก
print("ขยับดิบ px: x %.1f..%.1f  y %.1f..%.1f  สั่นเฟรมต่อเฟรม %.2f" % (sh[:, 0].min(), sh[:, 0].max(), sh[:, 1].min(), sh[:, 1].max(), np.abs(np.diff(sh, axis=0)).mean()))
cw, chh = W / Z, H / Z
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "25", "-i", "-",
                      "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "14", out], stdin=subprocess.PIPE)
import math
for f, (dx, dy) in zip(fr, sh):
    # หน้าต่างครอปเลื่อนตามพื้นหลัง (ทศนิยม: ใช้ bilinear ผ่าน numpy)
    cx, cy = (W - cw) / 2 - dx, (H - chh) / 2 - dy
    xs = cx + np.arange(W) * (cw / W); ys = cy + np.arange(H) * (chh / H)
    xi = np.clip(np.floor(xs).astype(int), 0, W - 2); yi = np.clip(np.floor(ys).astype(int), 0, H - 2)
    fx = (xs - xi)[None, :, None]; fy = (ys - yi)[:, None, None]
    a = f.astype(np.float32)
    top = a[yi][:, xi] * (1 - fx) + a[yi][:, xi + 1] * fx
    bot = a[yi + 1][:, xi] * (1 - fx) + a[yi + 1][:, xi + 1] * fx
    p.stdin.write(np.clip(top * (1 - fy) + bot * fy, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
