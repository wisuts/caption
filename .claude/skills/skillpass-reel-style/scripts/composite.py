"""รวมวิดีโอตัดแล้ว + overlay กราฟิกโปร่งใส + เสียง -> ไฟล์สุดท้าย 1080x1920 30fps

ใช้:  python3 composite.py plan.json --overlay work/overlay.mov --out final.mp4
เสียง: เสียงพูด (จาก cut.mp4) + เพลงรอง (plan.music.file ถ้ามี, ต่ำกว่าเสียงพูด ~12 dB, ลดตอนมีเสียงพูด) + SFX ที่รอยทรานสิชัน
       แล้ว loudnorm ตาม style.json audio.target_lufs (-14 LUFS) หรือ plan.lufs, true peak -1 dBTP (คลิปอ้างอิงดังกว่านี้และเกิน 0 dBFS = แตก ไม่ลอกส่วนนั้น)
ตอนท้าย (เอนด์การ์ด) ภาพค้างเฟรมสุดท้าย + overlay การ์ดโลโก้ทับ, เพลงเฟดออก, ไม่มีเสียงพูด
"""
import argparse
from pathlib import Path

from common import ASSETS, STYLE, W, H, FPS, load, run, probe
from shake_metric import sway

A, O = STYLE["audio"], STYLE["output"]
SFX = {"flash": "whoosh_fast_01.wav", "whip": "whoosh_fast_01.wav", "ring": "whoosh_medium_01.wav", "tiles": "pop_01.wav"}


def mean_rgb(path, ss=0.0, t=None, step=1.0, vf=None):
    """ค่าเฉลี่ย RGB ของวิดีโอ (ตัวอย่างทุก step วินาที) ใช้แมตช์สี"""
    import numpy as np
    import subprocess
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss else []) + (["-t", str(t)] if t else []) + \
          ["-i", str(path), "-vf", (vf + "," if vf else "") + f"fps=1/{step},scale=32:56", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 56, 32, 3).astype(float)
    return fr.mean((0, 1, 2))


def chroma(m):
    return m / m.mean()


def mix_filter(gain):
    g = [max(0.85, min(1.18, float(x))) for x in gain]
    return f"colorchannelmixer=rr={g[0]:.4f}:gg={g[1]:.4f}:bb={g[2]:.4f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("--overlay", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--no-sfx", action="store_true")
    a = ap.parse_args()
    plan = load(a.plan)
    dur, end_d = plan["duration"], plan["endcard"]["dur"]
    total = round(dur + end_d, 3)
    inputs = ["-i", plan["footage"], "-i", a.overlay]
    n = 2
    # ภาพแทรก (B-roll / อัดหน้าจอ) เต็มจอทับคนพูด เสียงพูดยังเล่นต่อ:
    #   plan.inserts = [{"file","start","end","from","cx":0.5,"cy":0.5,"zoom":1.0,"stab":false|"auto"|true,"grade":null,"match":true}]  (stab ห้ามใช้กับฉากที่มีคนขยับ)
    #   stab "auto" = กันสั่นเฉพาะเมื่อวัด sway แล้วลดลงจริง; match false = ไม่แมตช์สี (เช่นหน้าจอที่อัดจากเว็บ)
    cache = Path(a.out).with_suffix("").as_posix() + "_ins"
    Path(cache).mkdir(exist_ok=True)
    prepared = []
    for k, ins in enumerate(plan.get("inserts", [])):
        s0, e0 = ins["start"], ins["end"]
        dur_i = round(e0 - s0, 3)
        src = ins["file"]
        mode = ins.get("stab", False)  # ค่าเริ่มต้นปิด: vidstab ล็อกตามคนที่ขยับ ทำให้พื้นหลังโยกตามหัว (วัดแล้ว 0.18 -> 2.5 px) ใช้เฉพาะฉากที่ไม่มีอะไรขยับ
        sfps = probe(src)["fps"]
        if sfps >= 1.8 * FPS:
            blend = f"tmix=frames=2:weights='1 1',fps={FPS},"
        elif sfps > 1.05 * FPS:  # เช่น 30 -> 25: ผสมเฟรมตามเวลา ไม่ทิ้งเฟรมทุก 6 เฟรม (ไม่งั้นภาพเลื่อนกระตุก)
            blend = f"framerate=fps={FPS}:interp_start=0:interp_end=255:scene=100,"
        else:
            blend = f"fps={FPS},"
        raw_p, stab_p = f"{cache}/{k}_raw.mov", f"{cache}/{k}_stab.mov"
        trf = f"{cache}/{k}.trf"
        run(["ffmpeg", "-loglevel", "error", "-y", "-ss", ins.get("from", 0), "-t", dur_i, "-i", src, "-an",
             "-vf", f"{blend}format=yuv420p", "-c:v", "libx264", "-crf", "12", "-preset", "fast", raw_p])
        use = raw_p
        if mode in (True, "auto"):
            run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw_p, "-vf",
                 f"vidstabdetect=shakiness=8:accuracy=15:result={trf}", "-f", "null", "-"])
            run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw_p, "-an", "-vf",
                 f"vidstabtransform=input={trf}:smoothing={ins.get('smooth', 60)}:zoom=8:optzoom=0,unsharp=5:5:0.5,format=yuv420p",
                 "-c:v", "libx264", "-crf", "12", "-preset", "fast", stab_p])
            s_raw, s_stab = sway(raw_p), sway(stab_p)
            use = stab_p if (mode is True or s_stab < s_raw) else raw_p
            print(f"ภาพแทรก {k}: sway ดิบ {s_raw:.2f}px -> กันสั่น {s_stab:.2f}px  ใช้ {'กันสั่น' if use == stab_p else 'ดิบ'}")
        cx, cy, z = ins.get("cx", 0.5), ins.get("cy", 0.5), ins.get("zoom", 1.0)
        gr = ins.get("grade", plan.get("insert_grade")) if "grade" in ins or "insert_grade" in plan else None
        gr = f",{gr}" if gr else ""
        geo = (f"scale=-2:{round(H * z)}:flags=lanczos,"
               f"crop={W}:{H}:x='max(0,min(iw-{W},iw*{cx}-{W // 2}))':y='max(0,min(ih-{H},ih*{cy}-{H // 2}))'{gr}")
        prepared.append({"k": k, "src": use, "geo": geo, "s0": s0, "e0": e0, "dur": dur_i, "match": ins.get("match", True)})

    # แมตช์สี: ฉากพูดอมเหลือง / B-roll อมฟ้า -> ดึงทั้งสองฝั่งมาที่ค่ากลาง (ค่าเฉลี่ยเรขาคณิต) ไม่ดึงฝั่งเดียวจนเพี้ยน
    gain_base, ins_gain = None, {}
    if plan.get("color_match", True) and prepared:
        import numpy as np
        m_talk = mean_rgb(plan["footage"])
        ms = {}
        for pr in prepared:
            if pr["match"]:
                ms[pr["k"]] = mean_rgb(pr["src"], vf=pr["geo"])
        if ms:
            c_t = chroma(m_talk)
            c_i = np.mean([chroma(m) for m in ms.values()], axis=0)
            mode_cm = plan.get("color_match", True)
            # "to_talk": ปรับเฉพาะ B-roll ให้เข้าหาฉากพูด (ฉากพูดไม่ถูกแตะ) | True: ดึงสองฝั่งมาที่ค่ากลาง
            target = c_t if mode_cm == "to_talk" else np.sqrt(c_t * c_i)
            gain_base = None if mode_cm == "to_talk" else (target / c_t) ** 0.9
            print("แมตช์สี (สัดส่วน B/R: ยิ่งสูงยิ่งอมฟ้า)  ก่อน: ฉากพูด %.3f / B-roll เฉลี่ย %.3f" % (c_t[2] / c_t[0], c_i[2] / c_i[0]))
            for k, m in ms.items():
                ins_gain[k] = (target / chroma(m)) ** 0.9
            after_t = c_t if gain_base is None else c_t * gain_base
            after_i = np.mean([chroma(m) * ins_gain[k] for k, m in ms.items()], axis=0)
            print("                                       หลัง: ฉากพูด %.3f / B-roll เฉลี่ย %.3f" % (after_t[2] / after_t[0], after_i[2] / after_i[0]))
    base_mix = f",{mix_filter(gain_base)}" if gain_base is not None else ""
    ch = [f"[0:v]fps={FPS},scale={W}:{H},tpad=stop_mode=clone:stop_duration={end_d}{base_mix},format=yuv420p[base0]"]
    cur = "base0"
    for pr in prepared:
        k = pr["k"]
        inputs += ["-i", pr["src"]]
        mixf = f",{mix_filter(ins_gain[k])}" if k in ins_gain else ""
        ch.append(f"[{n}:v]trim=start=0:duration={pr['dur']},setpts=PTS-STARTPTS+{pr['s0']}/TB,fps={FPS},{pr['geo']}{mixf},format=yuv420p[ins{k}]")
        ch.append(f"[{cur}][ins{k}]overlay=enable='gte(t,{round(pr['s0'] - 0.001, 3)})*lt(t,{round(pr['e0'] - 0.001, 3)})':eof_action=pass[b{k}]")
        cur = f"b{k}"; n += 1
    # วิปเบลอแนวนอนสั้นๆ ที่รอยตัด (ทรานซิชันแบบที่ตัดต่อใช้กัน) + ไลท์ลีคจาก overlay: ภาพข้างล่างไม่ถูกบัง
    trs = [t_["t"] for t_ in plan.get("transitions", []) if t_.get("type", "flash") == "flash"]
    if trs:
        hw = plan.get("whip_half_s", 0.09)
        expr = "+".join(f"between(t,{round(t_ - hw, 3)},{round(t_ + hw, 3)})" for t_ in trs)
        ch.append(f"[{cur}]gblur=sigma={plan.get('whip_sigma', 38)}:sigmaV=0.1:enable='{expr}'[whip]")
        cur = "whip"
    vc = plan.get("voice_clean", A.get("voice_clean"))
    vc = f",{vc}" if vc else ""
    ch += [f"[1:v]fps={FPS},format=yuva444p[ov]",
           f"[{cur}][ov]overlay=0:0:format=auto:eof_action=pass,format=yuv420p[v]",
           f"[0:a]aresample=48000,aformat=channel_layouts=stereo{vc},apad=pad_dur={end_d}[voice]"]
    mix = []
    if not a.no_sfx:
        for i, tr in enumerate(plan.get("transitions", [])):
            f = ASSETS / "sfx" / SFX.get(tr.get("type", "flash"), "whoosh_fast_01.wav")
            inputs += ["-i", str(f)]
            ms = max(0, int((tr["t"] - 0.15) * 1000))
            ch.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={A['sfx_gain_db']}dB,adelay={ms}|{ms}[s{i}]")
            mix.append(f"[s{i}]"); n += 1
    # SFX เฉพาะจุดสำคัญ: plan.sfx = [{"t": วินาที, "file": "pop_01.wav", "gain_db": -14}]  (ไฟล์อยู่ใน assets/sfx/)
    for j, fx in enumerate(plan.get("sfx", [])):
        inputs += ["-i", str(ASSETS / "sfx" / fx["file"])]
        ms = max(0, int(fx["t"] * 1000))
        ch.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={fx.get('gain_db', A['sfx_gain_db'])}dB,adelay={ms}|{ms}[x{j}]")
        mix.append(f"[x{j}]"); n += 1
    if plan.get("music"):
        mu = plan["music"]
        # เพลงต่ำกว่าเสียงพูด music_below_db (ค่าเริ่มต้น 19 dB, บรีฟ: 18-20) โดยวัดความดัง LUFS ของเสียงพูดและเพลงจริง แล้วคำนวณเกนคงที่
        def lufs_of(path, ss=0, t=None):
            import re, subprocess
            cmd = ["ffmpeg", "-nostats", "-v", "info"] + (["-ss", str(ss)] if ss else []) + (["-t", str(t)] if t else []) + ["-i", str(path), "-af", "ebur128", "-f", "null", "-"]
            out = subprocess.run(cmd, capture_output=True, text=True).stderr
            return float(re.findall(r"I:\s+(-?\d+\.\d+) LUFS", out)[-1])
        v_l = lufs_of(plan["footage"])
        m_l = lufs_of(mu["file"], mu.get("start", 0), dur)
        gain = mu.get("gain_db", round(v_l - plan.get("music_below_db", 19.0) - m_l, 1))
        print(f"เพลง: เสียงพูด {v_l:.1f} LUFS, เพลงดิบ {m_l:.1f} LUFS -> เกนเพลง {gain} dB (เพลงต่ำกว่าเสียงพูด {plan.get('music_below_db', 19.0)} dB)")
        inputs += ["-stream_loop", "-1", "-ss", str(mu.get("start", 0)), "-i", mu["file"]]
        ch.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB,atrim=0:{total},"
                  f"afade=t=out:st={max(0, total - A['music_fade_out_s'])}:d={A['music_fade_out_s']}[mus]")
        mix.append("[mus]"); n += 1
    vsrc = "[voice]"
    ch.append(f"{vsrc}{''.join(mix)}amix=inputs={1 + len(mix)}:normalize=0:duration=first,"
              f"loudnorm=I={plan.get('lufs', A['target_lufs'])}:LRA={A['lra_max']}:TP={A['true_peak']},alimiter=limit=0.89:level=disabled[aout]")
    gf = Path(a.out).with_suffix(".filter.txt")
    gf.write_text(";".join(ch))
    run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-/filter_complex", gf, "-map", "[v]", "-map", "[aout]",
         "-t", str(total), "-c:v", O["vcodec"], "-crf", str(O["crf"]), "-preset", "medium", "-movflags", "+faststart",
         "-c:a", O["acodec"], "-b:a", O["abitrate"], "-ar", str(O["ar"]), a.out])
    i = probe(a.out)
    print(f"final {a.out}: {i['width']}x{i['height']} {i['fps']:.0f}fps {i['duration']:.2f}s")


if __name__ == "__main__":
    main()
