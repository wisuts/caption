#!/usr/bin/env python3
"""วัดว่าคนพูดอยู่กลางเฟรมไหมในแต่ละช็อต แล้วเสนอค่า cx ใหม่ให้ cut_silence (spans มี "cx" ต่อท่อน)

ใช้: measure_centering.py cut.mp4 cut_shots.json --spans spans.json --out spans_centered.json [--crop-frac 0.3164]
วัดสองอย่างจากเฟรมกลางช็อต (ย่อเป็น 216x384):
  face = จุดกึ่งกลางผมดำ (หัว)        body = ความกว้างสีส้มของเก้าอี้ซ้าย/ขวา (ลำตัว สมมาตรหรือไม่)
ผู้ใช้ดูที่ลำตัว/เก้าอี้เป็นหลัก -> น้ำหนัก body 0.8 / face 0.2  (บทเรียนคลิป L1: จัดตามหน้าอย่างเดียวแล้วถูกทักว่าเก้าอี้ซ้ายขวาไม่เท่ากัน)
ต้องปรับค่า threshold สีส้ม/ผมให้เข้ากับฉากใหม่ (ค่าตั้งต้นสำหรับห้องสีขาว + เก้าอี้ส้ม + ผมดำ)
crop-frac = ความกว้างหน้าต่างครอป / ความกว้างต้นฉบับ (4K 16:9 -> 9:16 = 0.3164)
"""
import argparse, json, subprocess
import numpy as np

W, H = 216, 384


def frame(video, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", "-vf", f"scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(int)


def measure(a):
    g = a.mean(axis=2)
    m = g[70:150, 50:170] < 55  # ผมดำช่วงหัว
    face = (np.nonzero(m)[1].mean() + 50) if m.sum() > 30 else None
    r, gg, b = a[..., 0], a[..., 1], a[..., 2]
    o = (r > 140) & (r > gg * 1.6) & (r > b * 2.5)  # ส้มเก้าอี้
    lw, rw = [], []
    for row in o[250:384]:
        xs, ys = np.nonzero(row[:W // 2])[0], np.nonzero(row[W // 2:])[0]
        if len(xs): lw.append(xs.max())
        if len(ys): rw.append(W - (W // 2 + ys.min()))
    body = (np.median(lw) - np.median(rw)) / 2 if lw and rw else None  # px ของ 216: + = ลำตัวอยู่ขวาของกลาง
    return face, body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("shots")
    ap.add_argument("--spans"); ap.add_argument("--out")
    ap.add_argument("--crop-frac", type=float, default=0.3164)
    ap.add_argument("--w-body", type=float, default=0.8)
    a = ap.parse_args()
    shots = json.load(open(a.shots))
    spans = json.load(open(a.spans)) if a.spans else None
    for s in shots:
        fs, bs = [], []
        for f in (0.2, 0.5, 0.8):
            fa, ba = measure(frame(a.video, s["start"] + (s["end"] - s["start"]) * f))
            if fa is not None: fs.append(fa)
            if ba is not None: bs.append(ba)
        d_face = (np.mean(fs) - W / 2) / W if fs else 0.0
        d_body = np.mean(bs) / W if bs else d_face
        d = (1 - a.w_body) * d_face + a.w_body * d_body
        base = s.get("base_scale", 1.0)
        delta = d * a.crop_frac / base  # + = เลื่อนหน้าต่างครอปไปขวา (คนจะขยับไปซ้ายในเฟรม)
        cur = spans[s["i"]].get("cx", 0.5) if spans else 0.5
        print(f"shot {s['i']:2d} {s['start']:6.2f}-{s['end']:6.2f} base {base}  face {d_face:+.3f}  body {d_body:+.3f}  -> cx {cur:.4f} -> {cur + delta:.4f}")
        if spans:
            spans[s["i"]]["cx"] = round(cur + delta, 4)
    if spans and a.out:
        json.dump(spans, open(a.out, "w"), ensure_ascii=False)
        print("เขียน", a.out, "(ต้องตัดใหม่ด้วย cut_silence --spans แล้ววัดซ้ำ ค่าต้องเข้าใกล้ 0)")


if __name__ == "__main__":
    main()
