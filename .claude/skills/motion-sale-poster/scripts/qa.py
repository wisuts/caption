"""Measure a finished poster clip and compare with config.json qa_targets + the reference numbers (style-guide.md).

Usage:  python qa.py <clip.mp4> [--beats beats.json] [--json out.json]
Prints a table: what was measured, target, pass/fail, and a 1-10 score per style-guide item that can be measured.
Also writes <clip>_sheet.jpg (12 frames) for the visual check.
"""
import argparse, json, os, re, subprocess
import numpy as np

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, "config.json")))
Q = CFG["qa_targets"]


def frames(f, fps=10, W=72, H=128):
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-vf", f"fps={fps},scale={W}:{H}", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3).astype(np.float32)


def hexc(c):
    return "#%02X%02X%02X" % tuple(int(x) for x in c)


def dist(a, b):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return float(np.sqrt(sum((x - y) ** 2 for x, y in zip(a, b))))


def score(ok_share):
    return max(1, min(10, round(1 + 9 * ok_share)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--beats")
    ap.add_argument("--json")
    a = ap.parse_args()
    f = a.clip
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
                                    "-of", "json", f], capture_output=True, text=True).stdout)
    v = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
    has_audio = any(s["codec_type"] == "audio" for s in pr["streams"])
    dur = float(pr["format"]["duration"])
    fps = eval(v["r_frame_rate"])
    fr = frames(f)
    H = fr.shape[1]
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(2, 3))
    band = lambda lo, hi: d[:, int(lo / 100 * H):int(hi / 100 * H)].mean(1)
    dock = band(CFG["layout"]["price_top"] + 1, 88)
    stage = band(CFG["layout"]["stage_top"], CFG["layout"]["stage_bottom"])
    dock_still = float((dock < 1.5).mean())
    moving = float((d.mean(1) > 0.5).mean())
    seam = float(np.abs(fr[0] - fr[-1]).mean())
    f0std = float(fr[0].std())
    # palette top colours
    px = fr[::5].reshape(-1, 3)
    rng = np.random.default_rng(0)
    px = px[rng.choice(len(px), min(30000, len(px)), replace=False)]
    C = px[rng.choice(len(px), 6, replace=False)]
    for _ in range(20):
        lab = np.argmin(((px[:, None] - C[None]) ** 2).sum(-1), 1)
        C = np.array([px[lab == k].mean(0) if (lab == k).any() else C[k] for k in range(6)])
    share = np.bincount(lab, minlength=6) / len(lab)
    pal = sorted(((float(s), hexc(c)) for s, c in zip(share, C)), reverse=True)
    brand = [CFG["colors"][k] for k in Q["palette_keys"]]
    pal_ok = np.mean([min(dist(h, b) for b in brand) < 70 for s, h in pal if s > 0.05])
    lufs = tp = None
    tail_silent = None
    if has_audio:
        o = subprocess.run(["ffmpeg", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
        tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])
        o2 = subprocess.run(["ffmpeg", "-ss", str(max(0, dur - 1.5)), "-i", f, "-af", "volumedetect", "-vn", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
        tail_silent = float(re.findall(r"mean_volume: (-?[\d.]+)", o2)[-1]) < -40
    gaps = []
    want_dur = CFG["output"]["duration_s"]
    if a.beats:
        bj = json.load(open(a.beats))
        want_dur = bj["duration"]
        st = [b["start"] for b in bj["beats"]]
        gaps = [round(y - x, 2) for x, y in zip(st, st[1:])]
    rows = [
        ("1 basics", f"{v['width']}x{v['height']} {fps:.0f}fps {dur:.2f}s", f"1080x1920 30fps {want_dur:g}s",
         v["width"] == 1080 and v["height"] == 1920 and abs(dur - want_dur) < 0.2),
        ("3 beat gaps (s)", str(gaps), f"{Q['beat_gap_s']}", bool(gaps) and all(Q["beat_gap_s"][0] <= g <= 4.0 for g in gaps)),
        ("7 palette top", ", ".join(f"{h} {s*100:.0f}%" for s, h in pal[:4]), "brand colours", pal_ok >= 0.75),
        ("8 moving share", f"{moving:.2f}", f">= {Q['moving_share_min']}", moving >= Q["moving_share_min"]),
        ("8 stage change", f"{stage.mean():.2f}", f">= {Q['stage_change_min']}", stage.mean() >= Q["stage_change_min"]),
        ("9 loudness LUFS", f"{lufs} TP {tp}", f"{Q['lufs']}", lufs is not None and Q["lufs"][0] <= lufs <= Q["lufs"][1]),
        ("9 tail not silent", str(not tail_silent), "True", tail_silent is False),
        ("10 dock change (mean)", f"{dock.mean():.2f}", f"<= {Q['dock_change_max']} (ref 1.8-2.9)", dock.mean() <= Q["dock_change_max"]),
        ("10 loop seam diff", f"{seam:.2f}", f"<= {Q['loop_seam_max']}", seam <= Q["loop_seam_max"]),
        ("10 frame0 full (std)", f"{f0std:.1f}", f">= {Q['frame0_std_min']}", f0std >= Q["frame0_std_min"]),
    ]
    print(f"{'check':24s} {'measured':44s} {'target':22s} ok")
    for r in rows:
        print(f"{r[0]:24s} {r[1][:44]:44s} {r[2]:22s} {'PASS' if r[3] else 'FAIL'}")
    items = {}
    for r in rows:
        k = r[0].split()[0]
        items.setdefault(k, []).append(r[3])
    sc = {k: score(np.mean(v)) for k, v in items.items()}
    print("auto scores:", sc)
    sheet = os.path.splitext(f)[0] + "_sheet.jpg"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-vf", f"fps=12/{dur},scale=270:-2,tile=6x2", "-frames:v", "1", sheet])
    print("sheet", sheet)
    if a.json:
        json.dump({"rows": [list(map(str, r)) for r in rows], "scores": sc, "palette": pal}, open(a.json, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
