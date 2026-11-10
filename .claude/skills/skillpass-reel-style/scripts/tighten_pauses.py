#!/usr/bin/env python3
"""ตัดช่องหายใจที่ยาวระหว่างประโยคให้สั้นลง โดยไม่เร่งเสียง (บรีฟโฆษณาห้ามเร่งเสียง)

ใช้: tighten_pauses.py cut.mp4 cut_shots.json spans.json --out spans_tight.json --trims trims.json [--min-gap 0.26 --keep 0.16 --pad 0.08]
- วัดช่องเงียบจากพลังงานเสียง (ต่ำกว่า -33 dB) ช่องที่ยาว >= min-gap และอยู่ตรงรอยต่อช็อต จะถูกลดเหลือ ~keep วินาที
  (ตัดท้ายท่อนก่อนหน้า + หัวท่อนถัดไป เหลือเงียบด้านละ >= pad) ช่องที่สั้นกว่า min-gap ไม่แตะ (ไม่งั้นเสียงรัว)
- ช่องที่อยู่กลางท่อน (ไม่ตรงรอยต่อ) จะแค่รายงาน ไม่ตัด (ตัดแล้วต้องสร้างรอยตัดภาพใหม่และสลับขนาดภาพ)
- หลังตัดต้องรัน cut_silence ใหม่ แล้ว retime_plan.py --shots-old/--shots-new/--trims ให้ภาพ/ซุปเปอร์/เสียงเอฟเฟกต์ขยับตาม
- ตรวจหลังตัด: ถอดเสียงทั้งคลิปว่าไม่มีคำหาย, วัดช่องเงียบซ้ำ, edit_points_check.py ไม่มีจุดตัดแปลก
"""
import argparse, json, subprocess
import numpy as np


def gaps(video, thr=-33.0, min_len=0.2, step=0.02):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); sr = 16000
    n = int(len(x) / sr / step)
    db = np.array([20 * np.log10(np.sqrt((x[int(i * step * sr):int((i + 1) * step * sr)] ** 2).mean()) + 1e-9) for i in range(n)])
    sil = db < thr
    out, i = [], 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            if (j - i) * step >= min_len and i > 0 and j < n: out.append((i * step, j * step))
            i = j
        else: i += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("shots"); ap.add_argument("spans")
    ap.add_argument("--out", required=True); ap.add_argument("--trims", required=True)
    ap.add_argument("--min-gap", type=float, default=0.26); ap.add_argument("--keep", type=float, default=0.16)
    ap.add_argument("--pad", type=float, default=0.08)
    a = ap.parse_args()
    shots = json.load(open(a.shots)); spans = json.load(open(a.spans))
    bounds = [s["start"] for s in shots]
    trims, saved = {}, 0.0
    for g0, g1 in gaps(a.video):
        L = g1 - g0
        ks = [i for i, b in enumerate(bounds) if i > 0 and g0 - 0.02 <= b <= g1 + 0.02]
        if L < a.min_gap:
            continue
        if not ks:
            print(f"ช่อง {g0:.2f}-{g1:.2f} ({L:.2f}s) อยู่กลางท่อน ไม่ตัด"); continue
        k = ks[0]; b = bounds[k]
        tail, lead = max(0, (b - g0) - a.pad), max(0, (g1 - b) - a.pad)
        need = L - a.keep
        if tail + lead > need:
            f = need / (tail + lead); tail *= f; lead *= f
        tail, lead = round(tail, 3), round(lead, 3)
        spans[k - 1]["b"] = round(spans[k - 1]["b"] - tail, 3); spans[k]["a"] = round(spans[k]["a"] + lead, 3)
        trims[k] = {"lead": lead, "tail_prev": tail}; saved += tail + lead
        print(f"รอยต่อ {k} @ {b:.2f}: ช่อง {L:.2f}s ตัดท้าย {tail} หัว {lead} -> เหลือ {L - tail - lead:.2f}s")
    json.dump(spans, open(a.out, "w"), ensure_ascii=False); json.dump(trims, open(a.trims, "w"))
    print(f"ประหยัด ~{saved:.2f}s  -> {a.out}, {a.trims}")


if __name__ == "__main__":
    main()
