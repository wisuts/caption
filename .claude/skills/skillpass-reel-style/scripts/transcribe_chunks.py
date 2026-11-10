"""ถอดเสียงทีละท่อน (คั่นด้วยช่วงเงียบจริงจากความดังเสียง) -> chunks.json

ใช้:  .venv/bin/python scripts/transcribe_chunks.py <video> --out chunks.json [--prompt-file script.txt] [--thr -34] [--min-pause 0.2]
ทำไมต้องทำ: ถอดทั้งไฟล์ในทีเดียว Whisper มักรวมประโยคที่พูดซ้ำ/พูดผิดแล้วพูดใหม่ เป็นประโยคเดียว และเวลารายคำเลื่อน
ทีละท่อนทำให้เห็นทุกครั้งที่พูด เวลาแม่นกว่า และบอกเทคที่มีประโยคซ้ำได้ ท่อน = ช่วงเสียงพูดต่อเนื่องระหว่างช่วงเงียบ >= min-pause
ผลลัพธ์ chunks: [{"s","e","text","words":[{"w","s","e"}]}]  ใช้เลือกว่าท่อนไหนเก็บ/ทิ้ง แล้วทำ spans.json ให้ cut_silence.py --spans
"""
import argparse
import subprocess

import numpy as np
from faster_whisper import WhisperModel
from pythainlp.tokenize import word_tokenize

from common import save

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--out", required=True)
ap.add_argument("--model", default="medium")
ap.add_argument("--thr", type=float, default=-34.0, help="dB ต่ำกว่านี้ถือว่าเงียบ")
ap.add_argument("--min-pause", type=float, default=0.2)
ap.add_argument("--min-chunk", type=float, default=0.5)
ap.add_argument("--prompt-file")
a = ap.parse_args()

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32)
n = 320  # 20 ms
k = len(audio) // n
rms = 20 * np.log10(np.sqrt((audio[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9)
sil = rms < a.thr
chunks, i = [], 0
while i < k:
    if not sil[i]:
        j = i
        while j < k:
            if sil[j]:  # หาช่วงเงียบที่ยาวพอ
                m = j
                while m < k and sil[m]:
                    m += 1
                if (m - j) * 0.02 >= a.min_pause:
                    break
                j = m
            else:
                j += 1
        if (j - i) * 0.02 >= a.min_chunk:
            chunks.append((i * 0.02, j * 0.02))
        i = j
    else:
        i += 1

prompt = open(a.prompt_file, encoding="utf-8").read().strip()[-800:] if a.prompt_file else None
model = WhisperModel(a.model, compute_type="int8")
out = []
for s, e in chunks:
    seg = audio[int(max(0, s - 0.15) * 16000):int((e + 0.15) * 16000)]
    segs, _ = model.transcribe(seg, language="th", word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                               initial_prompt=prompt, no_speech_threshold=0.9, log_prob_threshold=-3, compression_ratio_threshold=3.0)
    toks = [(w.word, w.start + max(0, s - 0.15), w.end + max(0, s - 0.15)) for x in segs for w in x.words if w.word.strip()]
    text, ct = "", []
    for raw_w, s0, e0 in toks:
        L = len(raw_w)
        for q, _ch in enumerate(raw_w):
            ct.append((s0 + (e0 - s0) * q / L, s0 + (e0 - s0) * (q + 1) / L))
        text += raw_w
    words, pos = [], 0
    for part in word_tokenize(text, engine="newmm", keep_whitespace=True):
        st, en = pos, pos + len(part)
        pos = en
        if not part.strip():
            if words:
                words[-1]["sp"] = True
            continue
        words.append({"w": part, "s": round(ct[st][0], 3), "e": round(ct[en - 1][1], 3), "sp": False})
    out.append({"s": round(s, 2), "e": round(e, 2), "text": text.strip(), "words": words})
save(a.out, out)
for c in out:
    print("%6.2f-%6.2f  %s" % (c["s"], c["e"], c["text"]))
