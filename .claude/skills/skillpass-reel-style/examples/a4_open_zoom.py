"""ช่วงเปิด 0-8.6 วิ: สลับขนาดภาพตามประโยค + กล้องค่อยๆ เคลื่อนเข้า ทำจากไฟล์ 4K (ไม่แตก) แล้วแทนภาพช่วงต้นของ cut.mp4 (เสียงเดิม)"""
import subprocess, json
SRC = '/Users/artwisut/Desktop/marketingOS/temp/footage/skillpass-14oct2026/1_EDIT/A4/A02_A0032.MP4'
G = open('/Users/artwisut/Desktop/Caption/.claude/skills/skillpass-reel-style/examples/l1_grade.txt').read().strip()
FPS = 25; CW, CX = 1214, int(3840 * 0.515 - 607)
segs = json.load(open('cut_segs.json'))[0]
# เวลาในคลิปตัด -> เวลาในไฟล์ต้นทาง
def src_of(t):
    acc = 0.0
    for a, b in segs:
        if t < acc + (b - a) + 1e-6: return a + (t - acc)
        acc += b - a
    raise ValueError(t)
END = 5.3
# (เริ่ม, จบ, ซูมต้น, ซูมปลาย, ตำแหน่งแนวตั้ง)  ตัดตรงช่องหายใจระหว่างประโยค
SHOTS = [(0.0, 1.80, 1.42, 1.50, 0.34),   # ฮุค "เพื่อนๆ ระวังเสียเงินฟรี" ภาพใกล้
         (1.80, 3.84, 1.00, 1.06, 0.12),  # "ซื้อคอร์ส AI คอร์สเดียวแล้วจบ" ภาพกว้าง
         (3.84, END, 1.62, 1.67, 0.40)]   # "มันไม่มีจริงหรอกครับ" ซูมใกล้มาก (หลัง 5.05 ฉาก 3 ขั้นทับ)
parts = []
for k, (t0, t1, z0, z1, ay) in enumerate(SHOTS):
    # ช่วงต้นทางของช็อต: อาจคร่อมรอยเล็ม -> ต่อเป็นท่อนๆ
    pieces, acc = [], 0.0
    for a, b in segs:
        s0, s1 = acc, acc + (b - a)
        lo, hi = max(t0, s0), min(t1, s1)
        if hi - lo > 1e-3: pieces.append((a + lo - s0, a + hi - s0))
        acc = s1
    n = round((t1 - t0) * FPS)
    chain = "".join(f"[0:v]trim=start={p0:.3f}:end={p1:.3f},setpts=PTS-STARTPTS[p{j}];" for j, (p0, p1) in enumerate(pieces))
    chain += "".join(f"[p{j}]" for j in range(len(pieces))) + f"concat=n={len(pieces)}:v=1:a=0,fps={FPS},"
    chain += (f"crop={CW}:2160:{CX}:0,scale=2160:3840:flags=lanczos,"
              f"zoompan=z='{z0}+({z1}-{z0})*on/{max(n - 1, 1)}':x='iw/2-iw/zoom/2':y='(ih-ih/zoom)*{ay}':d=1:s=1080x1920:fps={FPS},"
              f"trim=end_frame={n},format=yuv420p,{G},setsar=1[v]")
    out = f'open_{k}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', chain, '-map', '[v]', '-an',
                    '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', out], check=True)
    parts.append(out)
open('open_list.txt', 'w').write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'open_list.txt', '-c', 'copy', 'open.mp4'], check=True)
# แทนภาพ 0-END ของ cut.mp4 เสียงคงเดิม
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'open.mp4', '-i', 'cut.mp4', '-filter_complex',
                f"[1:v]trim=start={END},setpts=PTS-STARTPTS[r];[0:v][r]concat=n=2:v=1:a=0[v]",
                '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-c:a', 'copy', 'cut_z.mp4'], check=True)
print('ok')
