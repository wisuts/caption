"""วัดกึ่งกลางใบหน้า (พิกเซลสีผิวในแถวหน้า) เทียบกึ่งกลางจอ ต่อช็อตใน cut.mp4 -> ค่า center_x ที่ควรแก้"""
import json, subprocess, sys, numpy as np
src = sys.argv[1] if len(sys.argv) > 1 else 'cut.mp4'
W, H = 270, 480
def frame(t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', src, '-frames:v', '1', '-vf', f'scale={W}:{H},format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(float)
def face_x(f):
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    skin = (r > 90) & (r - g > 12) & (r - b > 16) & (r < 240)
    band = skin[115:175]                      # แถวใบหน้า (ใต้แสงโคมที่ผนัง ถึงคาง) ไม่รวมมือ
    col = band.sum(0)
    if col.sum() < 80: return None
    on = col > max(2, col.max() * 0.2)
    runs, i = [], 0                           # ก้อนคอลัมน์ติดกันที่ใหญ่สุด = ใบหน้า (ตัดแสงโคมที่ผนัง)
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            runs.append((col[i:j].sum(), i, j)); i = j
        else: i += 1
    _, a0, b0 = max(runs)
    return (a0 + b0 - 1) / 2                  # กึ่งกลางความกว้างหน้า
for s in json.load(open('cut_shots.json')):
    xs = [face_x(frame(t)) for t in np.linspace(s['start'] + 0.3, s['end'] - 0.3, 10)]
    xs = [x for x in xs if x is not None]
    off = (np.median(xs) - W / 2) / W        # สัดส่วนความกว้างจอ (+ = หน้าอยู่ขวา)
    print(f"shot {s['i']} {s['start']:.2f}-{s['end']:.2f} scale {s['base_scale']}: face offset {off*100:+.1f}% "
          f"(spread {np.ptp(xs)/W*100:.0f}%) -> center_x change {off*0.3164/s['base_scale']:+.4f}")
