"""ตัดคนพูดแบบเนียน ไม่จั้มคัท (บทเรียนคลิป A4 ที่ผู้ใช้อนุมัติ 2026-11-08)

แนวคิด: ใช้เทคเดียวเป็น "ก้อน" ยาวๆ เก็บจังหวะหายใจไว้ เล็มเฉพาะช่องเงียบยาว (>= --min-gap) ให้เหลือ --keep วิ
โดยเลือกจุดตัดคู่ที่ภาพสองฝั่งต่างกันน้อยที่สุด แล้วเกลี่ยภาพ (xfade) + เสียง (acrossfade) 3 เฟรม
ภายในก้อนขนาดภาพคงที่ ระหว่างก้อนตัดตรง (ให้เปลี่ยนขนาดภาพ/ซ่อนใต้ภาพแทรกหรือฉากกราฟิก)

ใช้:
  python3 smooth_cut.py config.json --out cut.mp4 [--segs-only]

config.json:
{
  "src": "/path/A0032.MP4",            # เทคเดียว (4K แนวนอน -> ครอปแนวตั้งรอบ center_x)
  "chunks": "chunks/A0032.json",       # ผลจาก transcribe_chunks.py ของเทคนั้น (มี words s/e)
  "fps": 25, "center_x": 0.515,
  "grade_file": "examples/l1_grade.txt",
  "blocks": [                           # ตามลำดับที่จะเล่น
    {"from": 5, "to": 32.3, "scale": 1.0,
     "drop_words": ["โห"],              # คำเติมที่ทิ้ง
     "drops": [[10.55, 13.32]],         # ช่วงเวลาในไฟล์ต้นทางที่ตัดทิ้งทั้งท่อน (ขอบต้องอยู่ในช่องเงียบ ดู RMS ก่อน)
     "hold": [[10.4, 11.6, 0.6]],       # ช่องเงียบที่ต้องเว้นยาวกว่า --keep (คำถามทิ้งให้คิด)
     "a0_min": null, "b0_max": null,
     "lead": 0.1, "tail": 0.0,          # (ไม่บังคับ) เว้นช่องเงียบเพิ่มที่ขอบก้อน; ขอบก้อนแบ่งตาม "ท่อน" ใน chunks
     "center_x": 0.47,                  # (ไม่บังคับ) จัดกลางเฉพาะก้อนนี้
     "push": [[0, 4.6, 1.0, 1.06]]}     # (ไม่บังคับ) กล้องค่อยๆ ดันเข้า [เริ่ม, จบ (วิในก้อน), ซูมต้น, ซูมปลาย] ทำจาก 4K ไม่แตก    # บังคับขอบก้อน เมื่อคำติดกันจนหาช่องเงียบเองไม่ได้
  ]
}
ผลลัพธ์ (ข้างไฟล์ --out): <name>_words.json, <name>_shots.json (1 shot = 1 ก้อน), <name>_segs.json, <name>_micro.json
ดูบรรทัด micro: vdiff > ~3 = ท่าทางต่างชัด ให้ซ่อนรอยนั้นใต้ภาพแทรก/ฉาก/จุดเปลี่ยนมุม (vdiff < 1.5 แทบมองไม่เห็น)
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

D = 0.12          # ความยาวเกลี่ย (3 เฟรมที่ 25 fps)
THR = -38         # dB ต่ำกว่านี้ = เงียบ


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config"); ap.add_argument("--out", required=True)
    ap.add_argument("--min-gap", type=float, default=0.30); ap.add_argument("--keep", type=float, default=0.22)
    ap.add_argument("--segs-only", action="store_true")
    # ห้องที่มีเสียงหายใจ/เสียงห้อง -38..-34 dB: ช่องว่างฟังเหมือนเงียบแต่ไม่ถูกเล็ม (D4 ผู้ใช้ทัก "เงียบเยอะ") ใช้ --gap-thr -34
    ap.add_argument("--gap-thr", type=float, default=THR)
    # L4 ร่าง 3: --gap-thr -32 ทำให้หางเบาๆ อย่าง "ค่ะ/คะ" ถูกนับเป็นเงียบ คำท้ายขาด (ผู้ใช้ทัก "ไม่เนียน")
    # --edge-thr = เกณฑ์ขอบก้อน (ปกติ -38 เก็บหางคำ) / --protect-words = ห้ามเริ่มตัดช่องก่อนคำจบตาม ASR
    ap.add_argument("--edge-thr", type=float, default=None)
    ap.add_argument("--protect-words", action="store_true")
    a = ap.parse_args()
    if a.edge_thr is None: a.edge_thr = a.gap_thr
    cfg = json.load(open(a.config))
    base = Path(a.config).parent
    rel = lambda p: str(p if Path(p).is_absolute() else base / p)
    SRC, FPS = cfg["src"], cfg.get("fps", 25)
    G = open(rel(cfg["grade_file"])).read().strip() if cfg.get("grade_file") else None
    ch = json.load(open(rel(cfg["chunks"])))

    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); k = len(x) // 160
    E = 20 * np.log10(np.sqrt((x[:k * 160].reshape(k, 160) ** 2).mean(1)) + 1e-9)
    Es = np.convolve(E, np.ones(3) / 3, "same")

    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", SRC],
                                     capture_output=True, text=True).stdout)["streams"][0]
    SW, SH = info["width"], info["height"]
    CW = int(SH * 9 / 16) // 2 * 2
    CX = int(min(max(SW * cfg.get("center_x", 0.5) - CW / 2, 0), SW - CW))
    fr = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-an", "-vf", f"fps={FPS},crop={CW}:{SH}:{CX}:0,scale=54:96,format=gray",
                         "-f", "rawvideo", "-"], capture_output=True).stdout
    V = np.frombuffer(fr, np.uint8).reshape(-1, 96, 54).astype(np.float32)
    vd = lambda t1, t2: float(np.abs(V[int(round(t1 * FPS))] - V[int(round(t2 * FPS))]).mean())

    def edge_start(t):
        i = int(t * 100)
        for _ in range(15):
            if Es[i - 1] > a.edge_thr: i -= 1
            else: break
        return i / 100 - 0.06

    def edge_end(t, lim):
        j = int(t * 100)
        while j < int(lim * 100) and Es[j] > a.edge_thr: j += 1
        return j / 100 + 0.08

    segs_all, micro, words_out, shots, T = [], [], [], [], 0.0
    for bi, b in enumerate(cfg["blocks"]):
        drops = [tuple(d) for d in b.get("drops", [])]
        ws = [w for c in ch if b["from"] <= c["s"] < b["to"] for w in c["words"]
              if w["w"] not in b.get("drop_words", []) and w["w"] != "..."]
        ws = [w for w in ws if not any(p <= (w["s"] + w["e"]) / 2 <= q for p, q in drops)]
        a0 = edge_start(ws[0]["s"]); b0 = edge_end(ws[-1]["e"], ws[-1]["e"] + 0.3)
        if b.get("a0_min") is not None: a0 = max(a0, b["a0_min"])
        if b.get("b0_max") is not None: b0 = min(b0, b["b0_max"])
        if b.get("b0_min") is not None: b0 = max(b0, b["b0_min"])   # หางเสียงที่จางใต้ THR (เช่น "Python" ท้ายประโยค D4) ไม่ให้โดนตัด
        # "lead"/"tail": เว้นช่องเงียบเพิ่มที่ขอบก้อน (แบ่งก้อนเพื่อสลับภาพไกล-ใกล้ แต่ยังเก็บจังหวะหยุดระหว่างประโยค)
        a0 -= b.get("lead", 0.0); b0 += b.get("tail", 0.0)
        sil = Es[int(a0 * 100):int(b0 * 100)] < a.gap_thr
        for p, q in drops: sil[max(0, int((p - a0) * 100)):int((q - a0) * 100)] = True
        gaps, i = [], 0
        while i < len(sil):
            if sil[i]:
                j = i
                while j < len(sil) and sil[j]: j += 1
                gs, ge = a0 + i / 100, a0 + j / 100
                if a.protect_words:
                    pe = [w["e"] for w in ws if w["e"] <= ge]; ns = [w["s"] for w in ws if w["s"] >= gs]
                    if pe: gs = max(gs, max(pe) + 0.05)
                    if ns: ge = min(ge, min(ns) - 0.03)
                if ge - gs >= a.min_gap and gs > a0 + 0.2 and ge < b0 - 0.1: gaps.append((gs, ge))
                i = j
            else:
                i += 1
        segs, cur, mbase = [], a0, len(micro)
        for gs, ge in gaps:
            # "hold": [[t0, t1, keep]] = ช่องเงียบที่ตั้งใจเว้นให้คนดูคิด (เช่น หลังคำถามฮุค) เก็บไว้ยาวกว่าปกติ
            kp = next((h[2] for h in b.get("hold", []) if gs < h[1] and ge > h[0]), a.keep)
            rem = (ge - gs) - kp
            if rem < 0.05: continue
            best, t = None, gs + 0.06
            while t + rem <= ge - 0.06 + 1e-6:
                v = vd(t, t + rem)
                if best is None or v < best[0]: best = (v, t)
                t += 0.04
            if best is None: continue
            to = round(best[1], 3)
            segs.append((cur, to)); micro.append({"t_src": to, "removed": round(rem, 3), "vdiff": round(best[0], 2)}); cur = round(to + rem, 3)
        segs.append((cur, b0))
        bstart, acc = T, 0.0
        for si, (s_, e_) in enumerate(segs):
            for w in ws:
                if s_ - 0.01 <= (w["s"] + w["e"]) / 2 < e_:
                    words_out.append({"w": w["w"], "s": round(T + acc + max(w["s"], s_) - s_, 3), "e": round(T + acc + min(w["e"], e_) - s_, 3)})
            acc += e_ - s_
            if si < len(segs) - 1: micro[mbase + si]["t_out"] = round(T + acc, 3)
        T += acc
        shots.append({"i": bi, "src": 0, "start": round(bstart, 3), "end": round(T, 3), "forced": False, "base_scale": b.get("scale", 1.0)})
        # "center_x" ต่อก้อน: คนพูดขยับไปมาระหว่างช่วง ให้จัดกลางแยกทีละก้อน (ไม่ใส่ = ใช้ค่ารวม)
        bcx = CX if b.get("center_x") is None else int(min(max(SW * b["center_x"] - CW / 2, 0), SW - CW))
        segs_all.append((segs, b.get("scale", 1.0), bcx, b.get("push"), b.get("push_ay", 0.3)))

    out = Path(a.out); stem = str(out.with_suffix(""))
    fc, vlabels, n = [], [], 0
    def zexpr(push):
        # push = [[t0, t1, z0, z1], ...] เวลาในก้อน (วิ) -> กล้องค่อยๆ ดันเข้า นอกช่วงค้างค่าล่าสุด (ease in-out)
        e, prev = None, 1.0
        parts = []
        for t0, t1, z0, z1 in push:
            parts.append((t0, t1, z0, z1, prev)); prev = z1
        e = f"{prev}"
        for t0, t1, z0, z1, pv in reversed(parts):
            u = f"((in/{FPS}-{t0})/{t1 - t0})"
            lerp = f"({z0}+({z1}-{z0})*(3*{u}*{u}-2*{u}*{u}*{u}))"
            e = f"if(lt(in/{FPS},{t0}),{pv},if(lt(in/{FPS},{t1}),{lerp},{e}))"
        return e

    for bi, (segs, sc, bcx, push, pay) in enumerate(segs_all):
        cw, chh = int(CW / sc) // 2 * 2, int(SH / sc) // 2 * 2
        cx = bcx + (CW - cw) // 2; cy = int((SH - chh) * 0.12)
        vl, al = [], []
        for si, (s_, e_) in enumerate(segs):
            ps = D / 2 if si > 0 else 0; pe = D / 2 if si < len(segs) - 1 else 0
            gr = f",{G}" if G else ""
            fc.append(f"[0:v]trim=start={s_ - ps:.3f}:end={e_ + pe:.3f},setpts=PTS-STARTPTS,fps={FPS},crop={cw}:{chh}:{cx}:{cy},"
                      f"scale={'2160:3840' if push else '1080:1920'}:flags=lanczos,format=yuv420p{gr},setsar=1[v{n}]")
            fc.append(f"[0:a]atrim=start={s_ - ps:.3f}:end={e_ + pe:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[a{n}]")
            vl.append((f"v{n}", e_ - s_ + ps + pe)); al.append(f"a{n}"); n += 1
        curv, curlen = vl[0]
        for k2, (lab, ln) in enumerate(vl[1:], 1):
            fc.append(f"[{curv}][{lab}]xfade=transition=fade:duration={D}:offset={curlen - D:.3f}[vx{bi}_{k2}]")
            curv, curlen = f"vx{bi}_{k2}", curlen + ln - D
        cura = al[0]
        for k2, lab in enumerate(al[1:], 1):
            fc.append(f"[{cura}][{lab}]acrossfade=d={D}:c1=tri:c2=tri[ax{bi}_{k2}]"); cura = f"ax{bi}_{k2}"
        dd = shots[bi]["end"] - shots[bi]["start"]
        zp = (f",zoompan=z='{zexpr(push)}':x='iw/2-iw/zoom/2':y='(ih-ih/zoom)*{pay}':d=1:s=1080x1920:fps={FPS},setsar=1") if push else ""
        fc.append(f"[{curv}]trim=duration={dd:.3f},setpts=PTS-STARTPTS{zp}[bv{bi}]")
        fc.append(f"[{cura}]atrim=duration={dd:.3f},afade=t=in:d=0.01,afade=t=out:st={dd - 0.01:.3f}:d=0.01[ba{bi}]")
        vlabels.append(f"[bv{bi}][ba{bi}]")
    fc.append("".join(vlabels) + f"concat=n={len(segs_all)}:v=1:a=1[v][a]")
    gf = stem + ".filter.txt"
    open(gf, "w").write(";\n".join(fc))
    if not a.segs_only:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-/filter_complex", gf, "-map", "[v]", "-map", "[a]",
                        "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", str(out)], check=True)
    json.dump({"duration": round(T, 3), "words": words_out}, open(stem + "_words.json", "w"), ensure_ascii=False)
    json.dump(shots, open(stem + "_shots.json", "w"))
    json.dump([[list(s) for s in segs] for segs, *_ in segs_all], open(stem + "_segs.json", "w"))
    json.dump(micro, open(stem + "_micro.json", "w"), ensure_ascii=False, indent=0)
    print(f"ความยาว {T:.2f} วิ  ก้อน {len(segs_all)}  รอยเล็ม {len(micro)}  vdiff เฉลี่ย {np.mean([m['vdiff'] for m in micro]) if micro else 0:.2f}")
    for m in micro:
        flag = "  <- ท่าทางต่างชัด ซ่อนใต้ภาพแทรก/ฉาก" if m["vdiff"] > 3 else ""
        print(f"  ที่ {m['t_out']:6.2f} วิ ตัดออก {m['removed']:.2f} วิ vdiff {m['vdiff']}{flag}")


if __name__ == "__main__":
    main()
