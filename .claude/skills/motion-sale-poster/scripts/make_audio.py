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
        # make_bed fades its last 1.2 s to silence -> a gap when the clip loops. Render 2 bars longer, keep
        # exactly `dur`, and add what rings past the end onto the start, so the music runs straight through the loop.
        bar = 60 / m["bpm"] * 4
        raw = os.path.join(work, "bed_long.wav")
        subprocess.run([os.environ.get("PY", "python3"), os.path.join(SK, "scripts", "make_bed.py"), "--dur", str(dur + 2 * bar),
                        "--out", raw, "--style", m["style"], "--bpm", str(m["bpm"]), "--energy", m["energy"]], check=True)
        import wave
        import numpy as np
        w = wave.open(raw)
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch)
        n, tail = int(round(dur * sr)), int(0.8 * sr)
        y = x[:n].copy()
        y[:tail] += x[n:n + tail] * np.linspace(1, 0, tail)[:, None]
        o = wave.open(bed, "wb"); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr)
        o.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes()); o.close()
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
