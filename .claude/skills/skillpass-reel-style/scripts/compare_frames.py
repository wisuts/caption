"""ภาพเทียบเฟรมคู่ (ต้นฉบับ ซ้าย / ของที่ทำ ขวา)

ใช้:  python3 compare_frames.py REF.mp4 OURS.mp4 --pairs 1.0:1.0 15.9:6.0 28.5:14.5 --out cmp/
แต่ละคู่ = เวลาในต้นฉบับ:เวลาในของเรา ได้ไฟล์ pair_<n>.png ขนาด 1080x960 (ครึ่งละ 540x960)
"""
import argparse
from pathlib import Path

from common import run

ap = argparse.ArgumentParser()
ap.add_argument("ref"); ap.add_argument("ours"); ap.add_argument("--pairs", nargs="+", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
for n, pr in enumerate(a.pairs, 1):
    tr, to = pr.split(":")
    for tag, f, t in (("ref", a.ref, tr), ("ours", a.ours, to)):
        run(["ffmpeg", "-loglevel", "error", "-y", "-ss", t, "-i", f, "-frames:v", "1", "-vf", "scale=540:960", out / f"_{tag}_{n}.png"])
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", out / f"_ref_{n}.png", "-i", out / f"_ours_{n}.png",
         "-filter_complex", "hstack", "-frames:v", "1", out / f"pair_{n}.png"])
    print("เขียน", out / f"pair_{n}.png", f"(ต้นฉบับ {tr}s | ของเรา {to}s)")
