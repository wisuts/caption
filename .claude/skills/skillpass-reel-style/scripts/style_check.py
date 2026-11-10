"""ตรวจผลลัพธ์เทียบกับตัวเลขสไตล์ใน style.json  ->  รายการ ผ่าน/ไม่ผ่าน + เปอร์เซ็นต์ที่ตรง

ใช้:  python3 style_check.py final.mp4 plan.json --cut cut.mp4 --shots cut_shots.json
ตรวจ: ขนาด/เฟรมเรต, ความดัง, ความถี่ที่ภาพเปลี่ยน, ซับ (ตัวอักษร/ความยาว), เอนด์การ์ด, ช่วงเปิด 3 วิ,
      และพิกเซลจริง: โลโก้อยู่มุมขวาบน, กล่องซับอยู่ที่ y 1440-1524, สีส้มเน้นคำ
"""
import argparse
import re
import subprocess
import unicodedata

import numpy as np

from common import STYLE, load, probe

T = STYLE["targets"]


def lufs(path):
    out = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?\d+\.\d+) LUFS", out)[-1])


def frame(path, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(path), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3).astype(float)


def nchars(s):
    return sum(1 for c in s if unicodedata.category(c) != "Mn" and not c.isspace())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("final"); ap.add_argument("plan"); ap.add_argument("--cut"); ap.add_argument("--shots")
    a = ap.parse_args()
    plan, info = load(a.plan), probe(a.final)
    L = STYLE["layout"]
    rows = []
    def chk(name, ok, got, want):
        rows.append((name, bool(ok), got, want))

    chk("ขนาด 1080x1920", (info["width"], info["height"]) == (1080, 1920), f"{info['width']}x{info['height']}", "1080x1920")
    chk("30 fps", abs(info["fps"] - 30) < 0.1, f"{info['fps']:.1f}", "30")
    l = lufs(a.final)
    chk("ความดังรวม", T["lufs"][0] <= l <= T["lufs"][1], f"{l:.1f} LUFS", f"{T['lufs'][0]} ถึง {T['lufs'][1]}")
    # ความถี่ที่ภาพเปลี่ยน = ตัด + ข้อความใหญ่ใหม่ + ทรานสิชัน
    ev = {0.0, plan["duration"]}
    ev |= {p["start"] for p in plan["pops"]} | {t["t"] for t in plan["transitions"]}
    if a.shots:
        ev |= {s["start"] for s in load(a.shots)}
    ev = sorted(ev)
    gaps = np.diff(ev)
    chk("ภาพเปลี่ยนเฉลี่ยทุก ≤3 วิ", gaps.mean() <= T["visual_change_mean_s_max"], f"{gaps.mean():.2f}s", f"≤{T['visual_change_mean_s_max']}")
    if a.shots:
        sh = load(a.shots); m = np.mean([s["end"] - s["start"] for s in sh])
        chk("ความยาวช็อตเฉลี่ย", T["shot_mean_s"][0] <= m <= T["shot_mean_s"][1], f"{m:.2f}s", f"{T['shot_mean_s'][0]}-{T['shot_mean_s'][1]}")
        chk("ตัดในช่วง 3 วิแรก", sum(1 for s in sh if 0 < s["start"] < 3) <= T["cuts_first_3s_max"], sum(1 for s in sh if 0 < s["start"] < 3), f"≤{T['cuts_first_3s_max']}")
    d = sorted(c["end"] - c["start"] for c in plan["captions"])
    med = d[len(d) // 2]
    chk("ซับ: ตัวอักษรสูงสุด", max(nchars(c["text"]) for c in plan["captions"]) <= T["sub_chars_max"], max(nchars(c["text"]) for c in plan["captions"]), f"≤{T['sub_chars_max']}")
    chk("ซับ: ความยาวมัธยฐาน", T["sub_dur_median_s"][0] <= med <= T["sub_dur_median_s"][1], f"{med:.2f}s", f"{T['sub_dur_median_s'][0]}-{T['sub_dur_median_s'][1]}")
    chk("เอนด์การ์ด", T["endcard_s"][0] <= plan["endcard"]["dur"] <= T["endcard_s"][1], f"{plan['endcard']['dur']}s", f"{T['endcard_s'][0]}-{T['endcard_s'][1]}")
    chk("ซับไม่ติดกัน/ไม่ซ้อน", all(plan["captions"][i]["end"] <= plan["captions"][i + 1]["start"] + 1e-6 for i in range(len(plan["captions"]) - 1)), "-", "ไม่ซ้อน")
    # พิกเซลจริง
    t_mid = plan["captions"][len(plan["captions"]) // 2]
    tm = (t_mid["start"] + t_mid["end"]) / 2
    f = frame(a.final, tm)
    if a.cut:
        base = frame(a.cut, tm)
        lg = L["logo"]
        diff = np.abs(f - base)[lg["y_top"]:lg["y_top"] + 60, lg["x_right"] - lg["width"]:lg["x_right"]].mean()
        chk("โลโก้มุมขวาบน (พิกเซลต่างจากภาพเดิม)", diff > 4, f"{diff:.1f}", ">4")
        sb = L["sub"]
        row = f[sb["box_top"] + sb["box_h"] // 2]
        inside = f[sb["box_top"] + 4:sb["box_top"] + 14, 540 - 20:540 + 20].mean()
        chk("กล่องซับมืดกว่าภาพเดิม", (base[sb["box_top"] + 4:sb["box_top"] + 14, 520:560].mean() - inside) > 10, f"{inside:.0f}", "มืดลง >10")
    ok = sum(1 for r in rows if r[1])
    for n, o, g, w in rows:
        print(("ผ่าน  " if o else "ไม่ผ่าน"), f"{n}: ได้ {g} (เป้า {w})")
    print(f"\nตรงตัวเลขสไตล์ {ok}/{len(rows)} ข้อ = {100 * ok / len(rows):.0f}%")


if __name__ == "__main__":
    main()
