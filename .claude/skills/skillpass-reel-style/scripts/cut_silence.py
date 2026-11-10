"""ตัดช่วงเงียบ + ซูมเข้าช้าๆ ในแต่ละช็อต -> cut.mp4, cut_words.json, cut_shots.json

ใช้ (เทคเดียว):  python3 cut_silence.py <video> words.json --out cut.mp4 [--start S --end E] [--no-push]
ใช้ (ต่อหลายเทค): python3 cut_silence.py A.mp4 B.mp4 --spans spans.json --out cut.mp4
   spans.json = [{"src":0,"a":3.2,"b":9.5,"words":[{"w":..,"s":..,"e":..}]}, ...]  src = ลำดับไฟล์ตามที่ใส่ในบรรทัดคำสั่ง
   (ในโหมดนี้ไม่ตัดช่วงเงียบเอง คุณเลือกช่วงมาแล้ว)
ตัวเลือก: --start-tight  ช็อตแรกภาพใกล้ (ฮุค)   spans.json รับ "cx" ต่อท่อน (จัดคนให้อยู่กลางเฟรมเป็นช็อตๆ) และ "cont_prev":true (ต่อท่อนเดิมเป็นรอยตัดภาพกลางประโยค)
          --center-x 0.5   ภาพแนวนอน/กว้างกว่า 9:16 จะครอปหน้าต่างแนวตั้งรอบจุดกึ่งกลางคนพูด (0-1 ของความกว้างภาพ)
          --reframe 2.6    ความยาวช็อตสูงสุดก่อนบังคับตัด+สลับขนาดภาพ    --grade "eq=..."  ฟิลเตอร์แต่งสีใส่ต่อท้าย
กติกา (วัดจากคลิปอ้างอิง):
- คำพูดต่อเนื่อง ช่องว่างเกิน min_gap_to_cut_s (0.25 วิ) ถึงจะตัด เหลือเว้นหน้าคำ 0.05 / หลังคำ 0.08 วิ ตัดระหว่างคำเท่านั้น
- ตัดคำเติม (เอ่อ อ่า อืม)
- ทุกช็อตซูมเข้า 3%/วินาที (สูงสุด +12%) จุดยึดภาพที่ 42% จากด้านบน แล้วรีเซ็ตที่รอยตัด
- ช็อตยาวเกิน reframe วิ บังคับตัดที่ขอบคำ แล้วสลับขนาดภาพ 1.00 <-> 1.12 (ข้อสมมุติ ดู style-guide ข้อ 7)
"""
import argparse

from common import STYLE, W, H, FPS, load, save, run, probe

C, M = STYLE["cut"], STYLE["motion"]


_ENV = {}


def energy(video):
    """ความดังเสียงทุก 10 ms (dB) ใช้หาจุดที่เงียบที่สุดเพื่อตัดโดยไม่กินคำ"""
    if video not in _ENV:
        import subprocess
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32)
        k = len(a) // 160
        _ENV[video] = 20 * np.log10(np.sqrt((a[:k * 160].reshape(k, 160) ** 2).mean(1)) + 1e-9)
    return _ENV[video]


def snap(video, t, radius=0.15):
    """เลื่อนจุดตัด t ไปจุดที่เสียงเบาที่สุดภายใน +-radius วินาที"""
    import numpy as np
    e = energy(video)
    i0, i1 = max(0, int((t - radius) * 100)), min(len(e), int((t + radius) * 100) + 1)
    return round((i0 + int(np.argmin(e[i0:i1]))) / 100, 3)


def build_spans(words, t0, t1):
    ws = [w for w in words if w["s"] >= t0 - 1e-6 and w["e"] <= t1 + 1e-6 and w["w"] not in C["fillers"]]
    if not ws:
        raise SystemExit("ไม่พบคำพูดในช่วงที่เลือก")
    spans, cur = [], [ws[0]]
    for w in ws[1:]:
        if w["s"] - cur[-1]["e"] >= C["min_gap_to_cut_s"]:
            spans.append(cur); cur = [w]
        else:
            cur.append(w)
    spans.append(cur)
    out = []
    for sp in spans:
        a = max(t0, sp[0]["s"] - C["pad_before_s"])
        b = min(t1, sp[-1]["e"] + C["pad_after_s"])
        if out and a < out[-1]["b"]:
            a = out[-1]["b"]
        out.append({"src": 0, "a": round(a, 3), "b": round(b, 3), "words": sp})
    return out


def split_long(spans, reframe, videos=None):
    """บังคับตัดที่ขอบคำเมื่อช็อตยาวเกิน reframe วินาที
    ขอบเดียวกันทั้งท่อนก่อนและท่อนหลัง (ไม่ซ้อน ไม่เว้น) และเลื่อนไปจุดที่เสียงเบาสุด -> ไม่มีเสียงซ้ำ/กระตุก"""
    res = []
    for sp in spans:
        cur = {"src": sp["src"], "a": sp["a"], "words": [], "cont_prev": sp.get("cont_prev", False), "cx": sp.get("cx")}
        prev_end = None
        for w in sp["words"]:
            if cur["words"] and w["s"] - cur["a"] >= reframe and sp["b"] - w["s"] >= 1.2:
                tb = (prev_end + w["s"]) / 2
                if videos:
                    tb = snap(videos[sp["src"]], tb)
                tb = round(min(max(tb, cur["a"] + 0.3), sp["b"] - 0.3), 3)
                cur["b"] = tb
                res.append(cur)
                cur = {"src": sp["src"], "a": tb, "words": [], "cont_prev": True, "cx": sp.get("cx")}
            cur["words"].append(w)
            prev_end = w["e"]
        cur["b"] = sp["b"]
        res.append(cur)
    return res


def render(spans, videos, out, push=True, center_x=0.5, grade=None, start_tight=False):
    infos = [probe(v) for v in videos]
    chains, labels, shots, words_out, t, alt, last_b = [], [], [], [], 0.0, start_tight, 0.0
    for i, sp in enumerate(spans):
        info = infos[sp["src"]]
        if i > 0 and sp.get("cont_prev") and spans[i - 1]["src"] == sp["src"]:
            sp = dict(sp, a=last_b)  # ต่อกับท่อนก่อนหน้าเป๊ะ (ท่อนก่อนปัดความยาวเป็นเฟรมเต็มแล้ว)
        nfr = max(1, round((sp["b"] - sp["a"]) * FPS))
        d = nfr / FPS  # ความยาวเป็นจำนวนเฟรมเต็ม: ภาพกับเสียงยาวเท่ากันเป๊ะ ไม่เลื่อนสะสม
        sp = dict(sp, b=round(sp["a"] + d, 4))
        last_b = sp["b"]
        forced = i > 0 and spans[i - 1]["src"] == sp["src"] and sp.get("cont_prev", False)
        cont_next = i + 1 < len(spans) and spans[i + 1].get("cont_prev", False) and spans[i + 1]["src"] == sp["src"]
        # ทุกรอยตัด (ตัดเงียบ / ต่อเทค / บังคับตัด) สลับขนาดภาพ 1.00 <-> 1.12 เพื่อให้รอยตัดดูเป็นการเปลี่ยนมุมโดยตั้งใจ ไม่ใช่ภาพกระตุก
        alt = (not alt) if i > 0 else start_tight  # start_tight: ช็อตแรกเริ่มที่ภาพใกล้ (ฮุคแรงขึ้น)
        base = M["reframe_alt_scale"] if alt else M.get("base_scale", 1.0)
        z = M["push_per_s"] if push else 0
        zexp = f"min({base}+{z}*on/{FPS},{base}+{M['push_max']})"
        sw, sh = info["width"], info["height"]
        pre = ""
        if sw / sh > W / H + 0.01:  # กว้างกว่า 9:16 -> ครอปหน้าต่างแนวตั้งรอบ center_x ที่ความละเอียดเดิม
            cw = int(sh * W / H) // 2 * 2
            cxn = sp.get("cx") if sp.get("cx") is not None else center_x  # ตำแหน่งกึ่งกลางเฉพาะช็อต (จัดให้หน้าคนพูดอยู่กลางเฟรม)
            cx = int(min(max(sw * cxn - cw / 2, 0), sw - cw))
            pre = f"crop={cw}:{sh}:{cx}:0,"
            sw = cw
        # ถ้าต้นฉบับสูงไม่ถึง 1.5 เท่าของภาพออก ขยาย 2 เท่าก่อนซูม (ซูมเนียน ไม่สั่น) ถ้าสูงพอ ซูมจากความละเอียดเดิมเลย
        up = f"scale={W * 2}:{H * 2}:flags=lanczos," if sh < H * 1.5 else ""
        gr = f",{grade}" if grade else ""
        if z == 0:
            # ขนาดภาพคงที่ตลอดช็อต (ไม่มีซูมค่อยๆ): ครอปหน้าต่างคงที่แล้วย่อลงจอ -> พื้นหลังนิ่ง ไม่สั่น (zoompan ปัดพิกเซลทำให้พื้นหลังสั่น)
            cw2, ch2 = int(sw / base) // 2 * 2, int(sh / base) // 2 * 2
            ox, oy = (sw - cw2) // 2, int((sh - ch2) * M["anchor_y"])
            chains.append(
                f"[{sp['src']}:v]trim=start={sp['a']}:end={sp['b']},setpts=PTS-STARTPTS,fps={FPS},{pre}"
                f"crop={cw2}:{ch2}:{ox}:{oy},scale={W}:{H}:flags=lanczos,format=yuv420p{gr},setsar=1[v{i}]")
        else:
            chains.append(
                f"[{sp['src']}:v]trim=start={sp['a']}:end={sp['b']},setpts=PTS-STARTPTS,fps={FPS},{pre}{up}"
                f"zoompan=z='{zexp}':x='iw/2-iw/zoom/2':y='(ih-ih/zoom)*{M['anchor_y']}':d=1:s={W}x{H}:fps={FPS},"
                f"format=yuv420p{gr},setsar=1[v{i}]")
        fd = C.get("fade_ms", 8) / 1000
        fades = ""
        if not forced:
            fades += f",afade=t=in:st=0:d={fd}"
        if not cont_next:
            fades += f",afade=t=out:st={round(d - fd, 4)}:d={fd}"
        chains.append(f"[{sp['src']}:a]atrim=start={sp['a']}:end={sp['b']},asetpts=PTS-STARTPTS,aresample=48000,"
                      f"aformat=channel_layouts=stereo{fades}[a{i}]")
        labels.append(f"[v{i}][a{i}]")
        shots.append({"i": i, "src": sp["src"], "start": round(t, 3), "end": round(t + d, 3), "forced": forced, "base_scale": base})
        for w in sp["words"]:
            words_out.append({"w": w["w"], "s": round(t + w["s"] - sp["a"], 3), "e": round(t + w["e"] - sp["a"], 3), "sp": w.get("sp", False)})
        t += d
    graph = ";".join(chains) + ";" + "".join(labels) + f"concat=n={len(spans)}:v=1:a=1[v][a]"
    gf = out + ".filter.txt"
    open(gf, "w").write(graph)
    inp = []
    for v in videos:
        inp += ["-i", v]
    run(["ffmpeg", "-loglevel", "error", "-y", *inp, "-/filter_complex", gf, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", out])
    base_name = out.rsplit(".", 1)[0]
    save(base_name + "_words.json", {"duration": round(t, 3), "words": words_out})
    save(base_name + "_shots.json", shots)
    return t, shots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+", help="ไฟล์วิดีโอ (+ words.json ถ้าเทคเดียวและไม่ใช้ --spans)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--spans")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--center-x", type=float, default=0.5)
    ap.add_argument("--reframe", type=float, default=M["reframe_every_s"])
    ap.add_argument("--grade")
    ap.add_argument("--start-tight", action="store_true", help="ช็อตแรกใช้ขนาดภาพใกล้ (alt) เพื่อให้ฮุคแรงขึ้น")
    a = ap.parse_args()
    if a.spans:
        videos = a.inputs
        spans = split_long(load(a.spans), a.reframe, videos)
        src_len = sum(s["b"] - s["a"] for s in spans)
    else:
        videos, wj = [a.inputs[0]], a.inputs[1]
        info = probe(videos[0])
        t1 = a.end if a.end is not None else info["duration"]
        spans = split_long(build_spans(load(wj)["words"], a.start, t1), a.reframe, videos)
        src_len = t1 - a.start
    t, shots = render(spans, videos, a.out, push=not a.no_push, center_x=a.center_x, grade=a.grade, start_tight=a.start_tight)
    print(f"ช็อต {len(shots)}  ต้นทาง {src_len:.1f}s -> {t:.1f}s  เฉลี่ยต่อช็อต {t/len(shots):.2f}s")


if __name__ == "__main__":
    main()
