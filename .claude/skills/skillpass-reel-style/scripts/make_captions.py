"""สร้างซับล่าง (ทีละวลี) และโครง plan.json จาก words_cut.json

ใช้:  python3 make_captions.py cut_words.json --footage cut.mp4 --out plan.json
เป้า (วัดจากคลิปอ้างอิง): 1 บรรทัด, ไม่เกิน 26 ตัวอักษร, อยู่บนจอ 0.9-1.9 วินาที, เปลี่ยนทันทีไม่มีแอนิเมชัน
ตัวอักษรนับเฉพาะตัวหลัก (ไม่นับสระบน/ล่าง/วรรณยุกต์)
หลังรันต้องแก้ plan.json เองสองอย่าง: (1) อ่านซับทุกบรรทัดแก้คำสะกดผิด (แก้ text เท่านั้น ห้ามแตะเวลา)
(2) เติม pops / transitions ตาม SKILL.md และ references/text-graphics.md
"""
import argparse
import re
import unicodedata

from common import STYLE, load, save, probe

SUB = STYLE["layout"]["sub"]
SOFT = 13


def nchars(s):
    return sum(1 for c in s if unicodedata.category(c) != "Mn" and not c.isspace())


def fix(text):
    for k, v in STYLE["asr_fixes"].items():
        text = text.replace(k, v)
    # ซับอ้างอิงเว้นวรรครอบคำอังกฤษ/ตัวเลข: "คอร์ส AI มีให้" "3 สิ่ง"
    text = re.sub(r"(?<=[\u0E00-\u0E7F])(?=[A-Za-z0-9])|(?<=[A-Za-z0-9])(?=[\u0E00-\u0E7F])", " ", text)
    return re.sub(r" {2,}", " ", text).strip()


def join_words(ws):
    out = ""
    for k, w in enumerate(ws):
        out += w["w"]
        if w.get("sp") and k < len(ws) - 1:
            out += " "
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words"); ap.add_argument("--footage", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    wd = load(a.words)
    words = wd["words"]
    caps, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        gap = words[i + 1]["s"] - w["e"] if i + 1 < len(words) else 9
        txt = join_words(cur)
        n = nchars(txt)
        dur = cur[-1]["e"] - cur[0]["s"]
        if (n >= SOFT and gap >= 0.08) or n >= SUB["max_chars"] - 4 or dur >= SUB["max_dur_s"]:
            caps.append({"start": cur[0]["s"], "end": cur[-1]["e"], "text": fix(txt)}); cur = []
    if cur:
        caps.append({"start": cur[0]["s"], "end": cur[-1]["e"], "text": fix(join_words(cur))})
    # ให้ซับต่อกัน: จบวลีเมื่อวลีถัดไปเริ่ม (ไม่มีช่องว่าง) ยกเว้นช่องว่างเกิน 0.4 วิ
    for i in range(len(caps) - 1):
        if caps[i + 1]["start"] - caps[i]["end"] < 0.4:
            caps[i]["end"] = caps[i + 1]["start"]
    for c in caps:
        c["start"], c["end"] = round(c["start"], 3), round(c["end"], 3)
    dur = round(probe(a.footage)["duration"], 3)
    plan = {
        "footage": a.footage, "duration": dur, "logo": "color_on_dark", "music": None,
        "captions": caps, "pops": [], "transitions": [], "endcard": {"dur": STYLE["endcard"]["dur_s"]},
        "_howto": {"pops": [{"start": 0.0, "end": 2.5, "lines": ["บรรทัด 1", "บรรทัด 2"], "highlight": "คำเน้น",
                              "hl": "orange|cream|lavender", "font": "pop|pop_heavy", "size": "big|mid", "typewriter": False}],
                   "transitions": [{"t": 4.0, "type": "flash|whip|ring|tiles"}]},
    }
    save(a.out, plan)
    d = sorted(c["end"] - c["start"] for c in caps)
    print(f"ซับ {len(caps)} บรรทัด  มัธยฐาน {d[len(d)//2]:.2f}s  ยาวสุด {max(nchars(c['text']) for c in caps)} ตัวอักษร -> {a.out}")


if __name__ == "__main__":
    main()
