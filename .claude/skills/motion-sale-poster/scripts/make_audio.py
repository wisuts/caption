"""Music bed (synthesised, royalty-free) + SFX on the poster's events, mixed to config loudness.

Usage:  python make_audio.py --beats <work>/beats.json --out <work>/audio.wav [--no-music]
Reads config.json (music style/bpm, sfx files and gains, target LUFS). Writes credits next to the output.
"""
import argparse, json, os, subprocess

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, "config.json")))
A = CFG["audio"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--beats", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-music", action="store_true")
    a = ap.parse_args()
    bj = json.load(open(a.beats))
    dur = bj["duration"]
    work = os.path.dirname(os.path.abspath(a.out))
    bed = os.path.join(work, "bed.wav")
    m = CFG["music"]
    if not a.no_music:
        subprocess.run(["python3" if not os.environ.get("PY") else os.environ["PY"], os.path.join(SK, "scripts", "make_bed.py"),
                        "--dur", str(dur), "--out", bed, "--style", m["style"], "--bpm", str(m["bpm"]), "--energy", m["energy"]], check=True)
    inputs, filt = [], []
    if not a.no_music:
        inputs += ["-i", bed]
        filt.append(f"[0]volume={A['music_gain_db']}dB,atrim=0:{dur}[m]")
    base = len(inputs) // 2
    labels = ["[m]"] if not a.no_music else []
    for k, ev in enumerate(bj["sfx"]):
        f = os.path.join(SK, "assets", "sfx", A["sfx"][ev["sfx"]])
        inputs += ["-i", f]
        ms = int(max(0, ev["t"]) * 1000)
        filt.append(f"[{base+k}]volume={A['sfx_gain_db'][ev['sfx']]}dB,adelay={ms}|{ms}[s{k}]")
        labels.append(f"[s{k}]")
    filt.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,atrim=0:{dur},"
                f"loudnorm=I={A['target_lufs']}:TP={A['true_peak']}:LRA=9,aresample=48000,alimiter=limit={10**((A['true_peak']-1.5)/20):.3f}:level=false[out]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]",
                    "-ac", "2", "-t", str(dur), a.out], check=True)
    with open(os.path.join(work, "credits.txt"), "a") as fh:
        fh.write("music: synthesised by make_bed.py (no samples) - commercial use OK\n")
        for s in sorted({e["sfx"] for e in bj["sfx"]}):
            fh.write(f"sfx {A['sfx'][s]}: CC0 1.0, see skill assets/sfx/CREDITS.txt - commercial use OK\n")
    print("audio", a.out, len(bj["sfx"]), "sfx")


if __name__ == "__main__":
    main()
