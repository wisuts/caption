#!/usr/bin/env python3
"""ตรวจภาพกระตุก/เปลี่ยนภาพโดยไม่ตั้งใจ แบบวัดความต่างทุกเฟรม (flashcheck.py จับเฟรมแวบเดียวได้ แต่ไม่จับอาการด้านล่าง)

ใช้: edit_points_check.py final.mp4 plan.json [--shots cut_shots.json] [--thr 30]
รายงาน 3 อย่าง
1) จุดตัดที่ไม่มีในแผน (ภาพแทรกเริ่ม/จบ, ทรานสิชัน, รอยตัดช็อต, การ์ดราคา)  -> ต้นเหตุเช่น ภาพต้นฉบับมีรอยตัดในตัวเอง / ขอบภาพแทรกเลื่อน 1 เฟรม
2) จังหวะกระตุกเป็นคาบ (ความต่างเฟรมสูงทุก 5-6 เฟรมในฉากเคลื่อนไหว) -> ต้นเหตุ 30->25 fps ทิ้งเฟรม ต้องใช้ framerate/blend
3) เฟรมซ้ำติดกัน (ความต่าง ~0) ในฉากที่ควรเคลื่อนไหว -> ภาพค้าง
ต้องรันด้วย SKILLPASS_FPS ตรงกับคลิป (ค่าเริ่มต้น 25)
"""
import argparse, json, os, subprocess
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("plan"); ap.add_argument("--shots"); ap.add_argument("--thr", type=float, default=30)
    a = ap.parse_args()
    fps = float(os.environ.get("SKILLPASS_FPS", 25))
    W, H = 108, 192
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(float)
    d = np.abs(np.diff(v, axis=0)).mean(axis=(1, 2))
    P = json.load(open(a.plan))
    exp = [x["start"] for x in P.get("inserts", [])] + [x["end"] for x in P.get("inserts", [])] + [x["t"] for x in P.get("transitions", [])]
    exp += [c["start"] for c in P.get("cards", [])] + [P["duration"]]
    if a.shots: exp += [s["start"] for s in json.load(open(a.shots))]
    sp = [round((i + 1) / fps, 2) for i, x in enumerate(d) if x > a.thr]
    odd = [t for t in sp if min(abs(t - e) for e in exp) > 3 / fps]
    print("1) จุดตัดที่ไม่มีในแผน:", odd or "ไม่มี")
    for s in (P.get("inserts", [])):
        i0, i1 = int(s["start"] * fps) + 3, int(s["end"] * fps) - 2
        seg = d[i0:i1]
        if len(seg) < 12: continue
        med = np.median(seg)
        big = np.nonzero(seg > 1.25 * med + 0.8)[0]
        if len(big) >= 3 and med > 0.5:
            gp = np.diff(big)
            if gp.min() >= 4 and gp.max() <= 7 and gp.max() - gp.min() <= 1:
                print(f"2) ภาพแทรก {s['start']}-{s['end']}: กระตุกเป็นคาบทุก {int(np.median(gp))} เฟรม (น่าจะแปลง fps โดยทิ้งเฟรม ต้องใช้ framerate/blend)")
    dup = [round((i + 1) / fps, 2) for i, x in enumerate(d) if x < 0.05]
    print("3) เฟรมซ้ำ (ไว้ดูเทียบกับฉากที่ควรเคลื่อนไหว):", dup[:30], "..." if len(dup) > 30 else "")


if __name__ == "__main__":
    main()
