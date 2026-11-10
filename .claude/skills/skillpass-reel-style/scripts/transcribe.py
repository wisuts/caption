"""ถอดเสียงไทยพร้อมเวลาทีละคำ ด้วย faster-whisper

ใช้:  .venv/bin/python scripts/transcribe.py <video> --out words.json [--model medium|large-v3]
- ส่งเสียงเข้าโมเดลเป็นอาร์เรย์ (ffmpeg -> float32) เพราะ faster-whisper รุ่นนี้เปิดไฟล์ตรงๆ ไม่ได้ (ข้อผิดพลาด av metadata_errors)
- medium: ราว 1 นาทีต่อคลิป 1 นาที ถูกพอสำหรับเวลา / large-v3 ช้ากว่า 5-10 เท่า แต่สะกดดีกว่า
- Whisper สะกดชื่อเฉพาะเพี้ยน (Skill Pass -> Skill Plus/Class) ดู asr_fixes ใน style.json และต้องอ่านทวนทุกบรรทัด
"""
import argparse
import subprocess

import numpy as np
from faster_whisper import WhisperModel
from pythainlp.tokenize import word_tokenize

from common import save

PROMPT = "Skill Pass FutureSkill AI Automation Data Excel SQL Power BI Webinar Discord Class Project"

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--out", required=True)
ap.add_argument("--model", default="medium")
ap.add_argument("--prompt-file", help="ไฟล์ข้อความสคริปต์จริง (ช่วยให้ Whisper สะกด/จับคำถูกขึ้นมาก)")
ap.add_argument("--vad", action="store_true", help="ตัดช่วงไม่มีเสียงพูดก่อนถอด ลดคำมั่ว")
a = ap.parse_args()

prompt = PROMPT
if a.prompt_file:
    prompt = open(a.prompt_file, encoding="utf-8").read().strip()[-800:]  # Whisper ใช้ท้ายพรอมต์ได้ ~224 โทเคน
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, dtype=np.float32)
model = WhisperModel(a.model, compute_type="int8")
segs, _ = model.transcribe(audio, language="th", word_timestamps=True, beam_size=1,
                           condition_on_previous_text=False, initial_prompt=prompt, vad_filter=a.vad,
                           no_speech_threshold=0.9, log_prob_threshold=-3, compression_ratio_threshold=3.0)
toks = []
for s in segs:
    for w in s.words:
        if w.word.strip():
            toks.append((w.word, w.start, w.end))
# Whisper ตัดไทยเป็นชิ้นย่อยกลางคำ (เช่น สิ่ + ง) -> ต่อเป็นข้อความเดียว กระจายเวลาตามตัวอักษร แล้วตัดคำด้วย PyThaiNLP
text, ctime = "", []
for raw, s0, e0 in toks:
    n = len(raw)
    for k, ch in enumerate(raw):
        ctime.append((s0 + (e0 - s0) * k / n, s0 + (e0 - s0) * (k + 1) / n))
    text += raw
words, pos = [], 0
for part in word_tokenize(text, engine="newmm", keep_whitespace=True):
    start, end = pos, pos + len(part)
    pos = end
    if not part.strip():
        if words:
            words[-1]["sp"] = True  # มีเว้นวรรคหลังคำนี้ (ใช้กับคำอังกฤษ)
        continue
    words.append({"w": part, "s": round(ctime[start][0], 3), "e": round(ctime[end - 1][1], 3), "sp": False})
save(a.out, {"duration": len(audio) / 16000, "words": words})
print(f"{len(words)} คำ  {words[0]['s']:.2f}-{words[-1]['e']:.2f}s -> {a.out}")
