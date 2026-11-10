#!/usr/bin/env python3
"""ขยับเวลาทุกอย่างใน plan.json หลังตัดเนื้อหาออก หรือตัดช่องเงียบ (ภาพแทรก ซุปเปอร์ ซับ ป้ายชื่อ การ์ด เสียงเอฟเฟกต์ ทรานสิชัน)

โหมด 1 ตัดท่อนทิ้ง (เวลาเก่า):  retime_plan.py in.json out.json --remove 35.84:39.24 --remove 41.44:44.52 --cut-shots cut_shots.json
   รายการที่อยู่ในช่วงที่ตัดทั้งหมดจะถูกทิ้ง รายการที่คร่อมจะถูกหนีบเข้าขอบ
โหมด 2 ตัดช่องเงียบที่รอยต่อช็อต:  retime_plan.py in.json out.json --shots-old old_shots.json --shots-new new_shots.json --trims trims.json
ปลายทาง duration = จบช็อตสุดท้ายของ cut_shots / shots-new
ข้อควรระวัง: ขอบของภาพแทรกที่ตรงรอยตัดช็อตจะถูกปัดให้ตรงรอยตัดใหม่เป๊ะ (กันภาพแวบ) ซับ/ซุปเปอร์ที่เวลามาจาก ASR อาจคลาด 0.1-0.4 วินาที ให้ดูเทียบกับเสียงจริง
"""
import argparse, json

LISTS = ("captions", "supers", "inserts", "dims", "tags", "compares", "coursecards", "pops")
KEYS = ("start", "end", "t", "at", "strike_at")


def build(a):
    if a.remove:
        R = sorted(tuple(map(float, r.split(":"))) for r in a.remove)
        cut = lambda t: sum(b - x for x, b in R if b <= t + 1e-6)

        def fs(t):
            for x, b in R:
                if x <= t < b: t = b
            return round(t - cut(t), 3)

        def fe(t):
            for x, b in R:
                if x < t <= b: t = x
            return round(t - cut(t), 3)

        def inside(s, e):
            return any(x - 1e-6 <= s and e <= b + 1e-6 for x, b in R)

        def drop_t(t):
            return any(x < t < b for x, b in R)
        return fs, fe, inside, drop_t
    old, new = json.load(open(a.shots_old)), json.load(open(a.shots_new))
    lead = {int(k): v["lead"] for k, v in json.load(open(a.trims)).items()}

    def m(t):
        for i, o in enumerate(old):
            if abs(t - o["start"]) < 1e-6: return new[i]["start"]
        if abs(t - old[-1]["end"]) < 1e-6: return new[-1]["end"]
        for i, o in enumerate(old):
            if o["start"] < t < o["end"]:
                return round(new[i]["start"] + max(0, min(t - o["start"] - lead.get(i, 0), new[i]["end"] - new[i]["start"])), 3)
        return round(t, 3)
    return m, m, (lambda s, e: False), (lambda t: False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan_in"); ap.add_argument("plan_out")
    ap.add_argument("--remove", action="append"); ap.add_argument("--cut-shots")
    ap.add_argument("--shots-old"); ap.add_argument("--shots-new"); ap.add_argument("--trims")
    a = ap.parse_args()
    P = json.load(open(a.plan_in))
    fs, fe, inside, drop_t = build(a)

    def span_items(L):
        out = []
        for x in L:
            if inside(x["start"], x["end"]): continue
            y = dict(x); y["start"], y["end"] = fs(x["start"]), fe(x["end"])
            if y["end"] - y["start"] < 0.3: continue
            out.append(y)
        return out
    for k in LISTS:
        if k in P: P[k] = span_items(P[k])
    for k in ("transitions", "sfx"):
        if k in P: P[k] = [dict(x, t=fs(x["t"])) for x in P[k] if not drop_t(x["t"])]
    for c in P.get("cards", []):
        c["start"], c["end"] = fs(c["start"]), fe(c["end"])
        for ln in c["lines"]:
            for k in ("at", "strike_at"):
                if k in ln: ln[k] = fs(ln[k])
    shots = json.load(open(a.cut_shots or a.shots_new))
    P["duration"] = round(shots[-1]["end"], 2)
    json.dump(P, open(a.plan_out, "w"), ensure_ascii=False, indent=1)
    print("duration", P["duration"], "| ภาพแทรก", [(i["start"], i["end"]) for i in P.get("inserts", [])])


if __name__ == "__main__":
    main()
