"""Synthesise ONE continuous royalty-free background track that slowly builds with the story (no samples, no
third-party audio).

Usage:
    python make_bed.py --dur 62.2 --out work/bed.wav --energy 0:0.25,14:0.45,30:0.7,38:1 [--bpm 104] [--stop 1.88:2.75]

  --energy t:e,...  energy curve 0..1, linearly interpolated. Instruments fade in by energy, never switch:
        always   soft pad + 8th-note pluck arpeggio in the mid range (audible on phone speakers)
        e>0.3    hats         e>0.45  kick          e>0.65  bass + clap         e>0.85  bright octave pluck
  --stop a:b        full silence from a to b (e.g. under a "หยุดก่อน!" slam)
  --style NAME      classic (default, Am-F-C-G, 104 BPM) | bright (C-G-Am-F, 112) | chill (lo-fi 7th chords, soft bells, 90)
                    | retro (game-style square-wave arpeggio, 124). Added 2026-10-29: user was bored of the same bed.
                    Pick a style the user has not heard in their last clip; send 20 s previews (voice + bed) before rendering.
Lessons (user feedback 2026-10-24): one cheerful groove under a problem story feels wrong; switching moods per
section feels jumpy; a "dark" intro with only sub-bass is inaudible on phones. Same chords all the way, build up
gradually, keep the intro in the 200–800 Hz range. Mix under the voice with build.py --music.
"""
import argparse
import wave

import numpy as np

SR = 48000
PROG_CLASSIC = [(110.0, [220.0, 261.63, 329.63, 440.0]), (87.31, [174.61, 220.0, 261.63, 349.23]),
        (130.81, [196.0, 261.63, 329.63, 392.0]), (98.0, [196.0, 246.94, 293.66, 392.0])]   # Am F C G
PROG = PROG_CLASSIC
NOTE_IDX = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def nf(name):
    """'E5' -> Hz"""
    n, o = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((NOTE_IDX[n] + 12 * (o + 1) - 69) / 12)


def mel(*bars):
    """bars of {step: note}; 16 steps per bar"""
    return [{k: nf(v) for k, v in b.items()} for b in bars]


STYLES = {
    "classic": dict(prog=PROG_CLASSIC, bpm=104, wave="pluck"),
    "bright": dict(prog=[(130.81, [261.63, 329.63, 392.0, 523.25]), (98.0, [246.94, 293.66, 392.0, 493.88]),
                         (110.0, [220.0, 261.63, 329.63, 440.0]), (87.31, [220.0, 261.63, 349.23, 440.0])], bpm=112, wave="pluck",
                   arp=False, kick=(0, 6, 10), snare=(4, 12), hats=(0, 2, 4, 6, 8, 10, 12, 14), stab=(2, 6, 10, 14),
                   melody=mel({0: "E5", 3: "G5", 6: "E5", 8: "D5", 10: "C5", 13: "D5"}, {0: "D5", 3: "G5", 6: "B4", 8: "D5", 11: "G5", 14: "F5"},
                              {0: "C5", 3: "E5", 6: "A5", 8: "G5", 10: "E5", 13: "C5"}, {0: "A4", 3: "C5", 6: "F5", 8: "E5", 11: "C5", 14: "D5"})),   # C G Am F
    "chill": dict(prog=[(87.31, [261.63, 329.63, 349.23, 440.0]), (82.41, [246.94, 293.66, 329.63, 392.0]),
                        (73.42, [220.0, 261.63, 293.66, 349.23]), (65.41, [246.94, 261.63, 329.63, 392.0])], bpm=90, wave="bell",
                   arp=False, kick=(0, 10), snare=(8,), hats=(), stab=(),
                   melody=mel({0: "C5", 6: "A4", 10: "E5"}, {0: "B4", 6: "G4", 10: "D5"}, {0: "A4", 6: "F4", 10: "C5"}, {0: "G4", 6: "E5", 10: "B4"})),      # Fmaj7 Em7 Dm7 Cmaj7
    "groove": dict(prog=[(87.31, [220.0, 261.63, 329.63, 349.23]), (82.41, [196.0, 246.94, 293.66, 329.63]),
                         (73.42, [174.61, 220.0, 261.63, 293.66]), (65.41, [196.0, 261.63, 293.66, 329.63])], bpm=100, wave="pluck",
                   arp=False, kick=(0, 4, 8, 12), snare=(4, 12), hats=(2, 6, 10, 14), stab=(2, 7, 10, 14),
                   melody=[{}, {}, {}, {}]),   # no lead notes: warm chords + groove only, so nothing sits on the voice (2026-10-29)
    "retro": dict(prog=[(110.0, [220.0, 261.63, 329.63, 440.0]), (98.0, [196.0, 246.94, 293.66, 392.0]),
                        (87.31, [174.61, 220.0, 261.63, 349.23]), (82.41, [207.65, 246.94, 329.63, 415.3])], bpm=124, wave="square",
                  arp=False, kick=(0, 4, 8, 12), snare=(4, 12), hats=(0, 2, 4, 6, 8, 10, 12, 14), stab=(),
                  melody=mel({0: "E5", 2: "E5", 4: "D5", 6: "C5", 8: "A4", 10: "C5", 12: "D5", 14: "E5"},
                             {0: "D5", 2: "D5", 4: "C5", 6: "B4", 8: "G4", 10: "B4", 12: "C5", 14: "D5"},
                             {0: "C5", 2: "C5", 4: "B4", 6: "A4", 8: "F4", 10: "A4", 12: "B4", 14: "C5"},
                             {0: "B4", 2: "B4", 4: "G#4", 6: "B4", 8: "E5", 10: "B4", 12: "G#4", 14: "E4"})),  # Am G F E
}


def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def kick(n):
    t = np.arange(n) / SR
    f = 50 + 85 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .16)


def noise(n, rng, d):
    return rng.standard_normal(n) * env(n, .001, d)


def hat(n, rng):
    return np.diff(np.concatenate([[0], rng.standard_normal(n)])) * env(n, .0005, .02)


def pluck(freq, n, d=.18, harm=5):
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * freq * k * t) / k ** 1.3 for k in range(1, harm + 1)) * env(n, .003, d)


def square(freq, n, d=.12):
    t = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * freq * t)) * .55 * env(n, .002, d)


def bell(freq, n, d=.35):
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) + .35 * np.sin(2 * np.pi * freq * 2.01 * t)) * env(n, .004, d)


def sine(freq, n, d):
    return np.sin(2 * np.pi * freq * np.arange(n) / SR) * env(n, .004, d)


def pad(freqs, n):
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 1.003 * t) for f in freqs)
    return x * np.minimum(1, t / .3) * np.minimum(1, (n / SR - t) / .3)


def place(buf, x, at, g):
    i = int(at * SR)
    if g > 0.001 and 0 <= i < len(buf):
        x = x[:len(buf) - i]
        buf[i:i + len(x)] += x * g


def ramp(e, lo, width=.2):
    return float(np.clip((e - lo) / width, 0, 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--bpm", type=float, default=None)
    ap.add_argument("--style", default="classic", choices=list(STYLES))
    ap.add_argument("--energy", default="0:0.5")
    ap.add_argument("--stop", default="")
    a = ap.parse_args()
    st_ = STYLES[a.style]
    a.bpm = a.bpm or st_["bpm"]
    lead = {"pluck": lambda f, n: pluck(f, n), "bell": lambda f, n: bell(f, n), "square": lambda f, n: square(f, n)}[st_["wave"]]
    rng = np.random.default_rng(7)
    pts = sorted((float(t), float(e)) for t, e in (p.split(":") for p in a.energy.split(",")))
    energy = lambda t: float(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))
    stop = tuple(map(float, a.stop.split(":"))) if a.stop else None
    step = 60 / a.bpm / 4
    out = np.zeros(int(a.dur * SR))
    k, t = 0, 0.0
    while t < a.dur:
        bar, pos = divmod(k, 16)
        e = energy(t)
        root, ch = st_["prog"][bar % 4]
        if not (stop and stop[0] <= t < stop[1]):
            arp = st_.get("arp", True)
            if pos == 0:
                place(out, pad(ch[:3], int(16 * step * SR)), t, .09 + .02 * e)
            if arp and pos % 2 == 0:                            # 8th-note arpeggio (classic style only)
                place(out, lead(ch[(pos // 2) % 4], int(.3 * SR)), t, (.42 if st_["wave"] != "square" else .3) + .08 * e)
            if not arp:                                         # a real melody (different per style) + optional chord stabs
                m = st_["melody"][bar % 4].get(pos)
                if m:
                    place(out, lead(m, int(.45 * SR)), t, .5 + .1 * e)
                if pos in st_.get("stab", ()):
                    place(out, pluck(ch[0], int(.2 * SR), .1, 3) + pluck(ch[1], int(.2 * SR), .1, 3) + pluck(ch[2], int(.2 * SR), .1, 3), t, .16)
            if pos in st_.get("hats", tuple(range(0, 16, 2))):
                place(out, hat(int(.04 * SR), rng), t, ramp(e, .3) * (.10 if pos % 4 else .06))
            if pos in st_.get("kick", (0, 4, 8, 12)):
                place(out, kick(int(.32 * SR)), t, ramp(e, .45) * (.9 if len(st_.get("kick", (0, 4, 8, 12))) > 2 else .6))
            if pos in st_.get("snare", (4, 12)):
                place(out, noise(int(.18 * SR), rng, .06), t, ramp(e, .65 if arp else .45) * .4)
            if pos in (0, 3, 8, 11) if arp else pos in (0, 10):
                place(out, sine(root, int(.38 * SR), .2), t, ramp(e, .65 if arp else .4) * .5)
            if arp and pos % 4 == 2:
                place(out, pluck(ch[3] * 2, int(.25 * SR), .12, 3), t, ramp(e, .85, .15) * .1)
        t += step
        k += 1
    # level follow: keep loudness close to the energy curve (quiet intro must still be audible under a voice:
    # at most ~4 dB between the softest and the fullest part), smoothed over 2 s so it never pumps
    win = int(2 * SR)
    rms = np.sqrt(np.convolve(out ** 2, np.ones(win) / win, mode="same")) + 1e-6
    tt = np.arange(len(out)) / SR
    target = 10 ** ((-4 + 4 * np.interp(tt, [p[0] for p in pts], [p[1] for p in pts])) / 20)
    gain = target / rms
    gain = np.convolve(gain, np.ones(win) / win, mode="same")
    if stop:
        gain[int(stop[0] * SR):int(stop[1] * SR)] = 0
    out *= gain
    fade = int(1.2 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    out /= np.max(np.abs(out)) + 1e-9
    st = (np.stack([out, out], 1) * .9 * 32767).astype(np.int16)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())
    print(f"bed {a.out}: {a.dur:.1f}s {a.style} at {a.bpm} BPM, energy {pts}")


if __name__ == "__main__":
    main()
