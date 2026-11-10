import json
W = json.load(open('cut_words.json'))
d, dur = W['words'], W['duration']
def ws(i): return d[i]['s']
def we(i): return d[i]['e']

caps_def = [(0,7,"เพื่อนๆ ระวังเสียเงินฟรีกันนะครับ"),(8,15,"ซื้อคอร์ส AI คอร์สเดียวแล้วจบเนี่ย"),
 (16,21,"มันไม่มีจริงหรอกครับ"),(22,28,"คุณใช้ AI ช่วยเขียนรายงาน"),(29,33,"มันก็เขียนให้ได้แหละ"),
 (34,38,"แต่ตัวเลขในรายงาน"),(39,45,"คุณต้องไปดึงจาก Excel เอง"),(46,55,"แล้วถ้าอยากให้มันทำงานเองทุกเดือน"),
 (56,61,"ก็ต้องใช้อีกตัวหนึ่ง"),(62,64,"ซื้อทีละคอร์ส"),(65,72,"ก็คือจ่าย 3 รอบนั่นเองครับ"),
 (73,80,"Skill Pass AI ได้เรียน 190 กว่าคอร์ส"),(81,82,"ตลอดทั้งปี"),(83,87,"มีตั้งแต่คอร์ส Claude Cowork"),
 (88,93,"Copilot, OpenClaw"),(94,103,"และถ้ายังไม่รู้ว่าจะเริ่มคอร์สไหน"),(104,109,"มี Learning Path 90 กว่าเส้นทาง"),
 (110,111,"เหลือ 5,990"),
 (112,114,"จากปกติ 11,980"),(115,118,"กดลิงก์ใต้คลิป"),(119,124,"ไปดูก่อนว่าได้อะไรบ้าง")]
EARLY = {}  # คำแรกที่ ASR จับช้า (แต่ / แล้ว / ซื้อ / จบ)
caps = [{"start": round(max(0.03, ws(a) - 0.04 - EARLY.get(a, 0)), 2), "end": round(min(we(b) + 0.12, dur), 2), "text": t} for a, b, t in caps_def]
for i in range(len(caps) - 1):
    if caps[i]['end'] > caps[i + 1]['start']:
        caps[i]['end'] = caps[i + 1]['start']

def S(a, b, small, big, key=False, **kw):
    o = {"start": round(a, 2), "end": round(b, 2), "big": big, "small": small}
    if key: o["key"] = True
    o.update(kw); return o
supers = [S(0.1, 1.85, "เพื่อนๆ ระวัง", "เสียเงินฟรี", True),
 S(18.07, 21.55, "Skill Pass AI ได้เรียน", "190+ คอร์ส ทั้งปี", True),
 S(21.6, 23.25, "มีตั้งแต่", "Claude Cowork", y=1300),
 S(23.25, 24.1, "", "Copilot", y=1300),
 S(24.1, 25.1, "", "OpenClaw", y=1300),
 S(25.15, 26.9, "ยังไม่รู้จะ", "เริ่มคอร์สไหน?"),
 S(26.98, 29.05, "Learning Path", "90+ เส้นทาง", True),
 S(33.22, dur, "ลิงก์อยู่ใต้คลิป", "ไปดูก่อน", True)]

compares = []

INS = "/Users/artwisut/Desktop/Caption/temp/a4/ins/"
BR = "/Users/artwisut/Desktop/marketingOS/temp/footage/skillpass-14oct2026/2_BROLL/"
G = open('/Users/artwisut/Desktop/Caption/.claude/skills/skillpass-reel-style/examples/l1_grade.txt').read().strip()
def R(f, a, b, fr): return {"file": BR + f, "start": a, "end": b, "from": fr, "cx": 0.5, "cy": 0.5, "zoom": 1.0, "stab": False, "grade": G}
def P(f, a, b, fr=0.0): return {"file": INS + f, "start": a, "end": b, "from": fr, "cx": 0.5, "cy": 0.5, "zoom": 1.0, "stab": False, "grade": None, "match": False}
WALL = "/Users/artwisut/Desktop/marketingOS/temp/footage/skillpass-ai-inserts/1_covers/walls_9x16/cover_wall_scroll_10s.mp4"
inserts = [{"file": WALL, "start": 18.01, "end": 21.58, "from": 0.0, "cx": 0.5, "cy": 0.5, "zoom": 1.0, "stab": False, "grade": None, "match": False},
 P("cowork.mp4", 21.58, 23.25), P("copilot.mp4", 23.25, 24.1), P("openclaw.mp4", 24.1, 25.1),
 P("a13_still.mp4", 25.1, 27.06)]

p0 = 29.07
cards = [{"start": p0, "end": 33.2, "dim": 0.88, "shift_y": -70, "lines": [
 {"text": "จากปกติ 11,980 บาท", "px": 60, "color": "grey", "weight": 500, "at": round(ws(112), 2), "strike_at": round(ws(114) + 0.6, 2)},
 {"text": "เหลือเพียง", "px": 58, "color": "white", "weight": 500, "at": 29.12},
 {"text": "5,990", "px": 190, "color": "orange", "weight": 800, "anim": "pop", "at": round(ws(111), 2)},
 {"text": "ประหยัด 5,990 บาท", "px": 70, "color": "cream", "weight": 700, "anim": "stamp", "at": 32.35}]}]

trans = [5.05, 15.28, 18.01, 21.58, 27.06]
plan = {"footage": "temp/a4/cut_z.mp4", "duration": dur, "logo": None, "text_style": "plain", "music": {"file": "/Users/artwisut/Desktop/Caption/temp/a4/bed.wav", "start": 0}, "music_below_db": 13,
 "captions": caps, "supers": supers, "compares": compares, "inserts": inserts, "cards": cards,
 "transitions": [{"t": t, "type": "flash"} for t in trans] + [{"t": p0, "type": "flash"}],
 "dims": [{"start": 18.01, "end": 21.58, "opacity": 0.3}, {"start": 21.58, "end": 25.1, "opacity": 0.15}],
 "sfx": [{"t": 0.0, "file": "hit.wav", "gain_db": -11}, {"t": 0.0, "file": "impact_low.wav", "gain_db": -12}, {"t": 0.0, "file": "/Users/artwisut/Desktop/Caption/temp/a4/sfx/alarm.wav", "gain_db": -21}, {"t": 0.2, "file": "/Users/artwisut/Desktop/Caption/temp/a4/sfx/flutter.wav", "gain_db": -20}, {"t": 0.66, "file": "coin_01.wav", "gain_db": -19}, {"t": 0.92, "file": "coin_01.wav", "gain_db": -21}, {"t": 1.2, "file": "coin_01.wav", "gain_db": -22},
  {"t": 21.65, "file": "pop_01.wav", "gain_db": -16}, {"t": 23.3, "file": "pop_01.wav", "gain_db": -16}, {"t": 24.15, "file": "pop_01.wav", "gain_db": -16},
  {"t": 27.0, "file": "sparkle.wav", "gain_db": -17},
  {"t": round(ws(111), 2), "file": "pop_02.wav", "gain_db": -12}, {"t": round(ws(111) + 0.08, 2), "file": "coin_01.wav", "gain_db": -16},
  {"t": round(ws(112), 2), "file": "tick.wav", "gain_db": -16},
  {"t": round(ws(114) + 0.6, 2), "file": "whoosh_fast_01.wav", "gain_db": -15},
  {"t": 32.35, "file": "hit.wav", "gain_db": -12},
  {"t": 33.2, "file": "success_ping.wav", "gain_db": -14},
  {"t": 35.76, "file": "impact_low.wav", "gain_db": -14}],
 "color_match": "to_talk", "insert_grade": None,
 "endcard": {"dur": 2.0, "offer": {"title": "Skill Pass AI", "badge": "ลด 50%", "was_label": "จากปกติ", "was": "11,980", "was_unit": "บาท",
   "now_label": "เหลือเพียง", "now": "5,990", "now_unit": "/ ปี", "button": "ดูรายละเอียด", "foot": "ลิงก์อยู่ใต้คลิป"}}}
assert len(plan["sfx"]) == 18
import scenes; scenes.apply(plan, ws)
json.dump(plan, open('plan.json', 'w'), ensure_ascii=False, indent=1)
print(len(caps), len(supers), dur + 2.0)
