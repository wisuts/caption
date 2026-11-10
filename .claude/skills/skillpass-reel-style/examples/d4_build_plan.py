import json
import scenes

W = json.load(open('cut_words.json'))
d, dur = W['words'], W['duration']
def ws(i): return d[i]['s']
def we(i): return d[i]['e']

# ซับล่าง = คำพูดจริง (แก้สะกดแล้ว)
caps_def = [(0, 4, "เรียน Data แบบเหมาคอร์ส"), (5, 8, "สอนครบทุกเครื่องมือ"), (9, 13, "ตั้งแต่ Excel, SQL"),
            (14, 18, "Power BI ไปจนถึง Python"), (19, 22, "ทำไมต้องเหมาคะ"), (23, 26, "เพราะงาน Data จริงๆ"),
            (27, 32, "ไม่ได้จบแค่เครื่องมือเดียว"), (33, 38, "คุณดึงข้อมูลด้วยตัวหนึ่ง"), (39, 42, "วิเคราะห์ด้วยตัวหนึ่ง"),
            (43, 46, "แล้วทำให้คนอื่นเข้าใจ"), (47, 49, "อีกตัวนึง"), (50, 52, "ซื้อทีละคอร์ส"),
            (53, 58, "นอกจากจะจ่ายหลายรอบแล้ว"), (59, 64, "คุณยังต้องเดาเองว่า"), (65, 70, "ควรเริ่มจากตัวไหนก่อน"),
            (71, 74, "ใน Skill Pass Data"), (75, 80, "เราเรียงไว้ให้แล้วค่ะ"), (81, 84, "Excel ทำงานกับไฟล์"), (85, 87, "ให้คล่องก่อน"),
            (88, 91, "SQL ดึงข้อมูลเอง"), (92, 94, "ไม่ต้องรอใคร"), (95, 98, "Power BI ทำ Dashboard"),
            (99, 101, "ที่อัปเดตตัวเอง"), (102, 104, "Python ทำงานซ้ำๆ"), (105, 108, "ให้มันรันเอง"),
            (109, 109, "Storytelling"), (110, 114, "เล่าตัวเลขให้คนฟังเข้าใจ"), (115, 118, "ทั้งเส้นทางนี้อยู่"),
            (119, 123, "ใน Skill Pass Data ค่ะ"), (124, 126, "มี Learning Path"), (127, 129, "90 กว่าเส้นทาง"), (130, 136, "ให้คุณเลือกตามงานของคุณ"),
            (137, 139, "เหลือ 4,990 บาท"), (140, 143, "จากปกติ 9,980 บาท"), (144, 146, "ซื้อทีละคอร์ส"), (147, 150, "คุณจ่ายหลายรอบ"),
            (151, 155, "แล้วยังต้องเดาลำดับ"), (156, 158, "เองอยู่ดีค่ะ"), (159, 165, "กดลิงก์ใต้คลิปนี้ได้เลย")]
caps = [{"start": round(max(0.0, ws(a) - 0.04), 2), "end": round(min(we(b) + 0.12, dur), 2), "text": t} for a, b, t in caps_def]
for i in range(len(caps) - 1):
    if caps[i]['end'] > caps[i + 1]['start']:
        caps[i]['end'] = caps[i + 1]['start']
for c in caps:
    assert len(c['text']) <= 26, c

# เวลาหลัก
TM = json.load(open('times.json'))          # จาก merge_parts.py
J_A, J_B, J_C = TM["J_A"], TM["J_B"], TM["J_C"]   # รอยตัดที่ท่าทางต่าง (ต้องซ่อน)
P2, P3, P4 = TM["P2"], TM["P3"], TM["P4"]       # รอยต่อระหว่างเทค/ก้อน
MC = [round(P2 + m["t_out"], 2) for m in json.load(open("parts/p2_micro.json"))]
GE = next((m for m in MC if we(70) <= m <= ws(71) + 0.05), round(ws(71) - 0.05, 2))
T = {"open_tools": [ws(10), ws(12), ws(14), ws(18)], "open_end": P2, "q": P2, "q_end": round(ws(23) - 0.05, 2),
     "flow": round(ws(33) - 0.04, 2), "flow_a": ws(33), "flow_b": ws(39), "flow_c": J_A, "flow_end": round(ws(50) - 0.05, 2),
     "buy": round(ws(50) - 0.05, 2), "buy_end": round(ws(59) - 0.11, 2),
     "guess": round(ws(59) - 0.11, 2), "guess_end": GE, "sort": ws(76), "sort_end": round(ws(76) + 0.9, 2),
     "row_in": ws(76), "bg_in": J_B, "tools": [ws(81), ws(88), ws(95), ws(102), ws(109)], "all5": P3, "path_end": round(ws(119) - 0.05, 2),
     "cov": round(P4 + 0.06, 2), "cov_end": round(ws(151) - 0.05, 2), "cov_t": [ws(144), ws(146) + 0.05, ws(147), ws(149)]}

def S(a, b, small, big, key=False, **kw):
    o = {"start": round(a, 2), "end": round(b, 2), "big": big, "small": small}
    if key: o["key"] = True
    o.update(kw); return o
YR = 1270   # ใต้แถวไอคอน (แถวอยู่ y 1000-1180 ตอนเห็นหน้าคนพูด)
YT = 1205   # ใต้หน้าต่างจำลองในฉากเส้นทาง
tl = T["tools"]
supers = [S(0.0, ws(9) - 0.05, "ครบ 5 เครื่องมือ Data", "จ่ายครั้งเดียว", True),   # ผู้ใช้: ฮุคต้องบอกว่าคนดูได้อะไร
          S(ws(19) - 0.03, ws(23) - 0.05, "ทำไมต้องเหมา", "ไม่ซื้อทีละตัว?", True, y=YR),   # ร่าง 6: ไอคอนยังอยู่ + แฟลชตอนเปลี่ยนเทค
          S(ws(23) - 0.05, T["flow"], "งานจริงใช้", "มากกว่า 1 เครื่องมือ", True),
          S(T["buy"], T["buy_end"], "ซื้อแยก 5 คอร์ส", "จ่าย 5 รอบ", True),
          S(T["guess"], T["guess_end"], "ต้องเดาเอง", "เริ่มตัวไหนก่อน?"),
          S(T["guess_end"], J_B, "Skill Pass Data", "เรียงไว้ให้แล้ว", True, y=YR),
          S(tl[0], tl[1], "Excel", "ใช้ไฟล์ให้คล่อง", y=YT),
          S(tl[1], tl[2], "SQL", "ดึงข้อมูลเอง", y=YT),
          S(tl[2], tl[3], "Power BI", "Dashboard อัปเดตเอง", y=YT),
          S(tl[3], tl[4], "Python", "งานซ้ำ รันเอง", y=YT),
          S(tl[4], P3, "Storytelling", "เล่าตัวเลขให้เข้าใจ", y=YT),
          S(P3, ws(119) - 0.05, "5 เครื่องมือ", "อยู่ในพาสเดียว", True, y=YR),
          S(ws(119) - 0.05, ws(124) - 0.05, "ทั้งหมดอยู่ใน", "Skill Pass Data", True),
          S(ws(124) - 0.05, ws(130) - 0.05, "Learning Path", "90+ เส้นทาง", True),
          S(ws(130) - 0.05, ws(137) - 0.06, "เลือกเรียน", "ตามงานของคุณ", True),
          S(P4 + 0.06, ws(151) - 0.05, "ซื้อทีละคอร์ส", "จ่ายหลายรอบ", y=1240),
          S(ws(151) - 0.05, ws(159) - 0.05, "แล้วยังต้อง", "เดาลำดับเอง"),
          S(ws(159) - 0.05, dur, "ลิงก์อยู่ใต้คลิป", "กดดูได้เลย", True)]

BR = "/Users/artwisut/Desktop/marketingOS/temp/footage/skillpass-14oct2026/2_BROLL/"
G = open('/Users/artwisut/Desktop/Caption/.claude/skills/skillpass-reel-style/examples/l1_grade.txt').read().strip()
D4 = "/Users/artwisut/Desktop/Caption/temp/d4/"
LM = round((ws(130) + ws(137)) / 2 - 0.05, 2)
def Q(f, a, b, fr): return {"file": D4 + f, "start": round(a, 2), "end": round(b, 2), "from": fr, "cx": 0.5, "cy": 0.5, "zoom": 1.0, "stab": False, "grade": None, "match": False}
def R(f, a, b, fr, cx=0.5, zoom=1.0): return {"file": BR + f, "start": round(a, 2), "end": round(b, 2), "from": fr, "cx": cx, "cy": 0.5, "zoom": zoom, "stab": False, "grade": G}
inserts = [R("A01_A0023.MP4", ws(23) - 0.05, T["flow"], 8.0),
           R("A01_A0021.MP4", T["guess"], T["guess_end"], 28.0),
           # ร่าง 6: หน้าเว็บ Skill Pass Data จริง + ครูสอนจริงจากคลิปตัวอย่างคอร์ส (ผู้ใช้ขอ)
           Q("ins/web_scroll.mp4", ws(119) - 0.05, ws(130) - 0.05, 0.0),   # ร่าง 7: อัดหน้าเว็บจริงเลื่อน (ผู้ใช้: ไม่เอารูปแปะ)
           Q("dl/trailers/excel.mp4", ws(130) - 0.05, LM, 20.0),
           Q("dl/trailers/sql.mp4", LM, ws(137) - 0.06, 38.0)]

c0 = round(ws(137) - 0.06, 2)
cards = [{"start": c0, "end": round(P4 + 0.06, 2), "dim": 0.88, "shift_y": -60, "lines": [
    {"text": "เหลือเพียง", "px": 62, "color": "white", "weight": 500, "at": round(c0 + 0.05, 2)},
    {"text": "4,990.-", "px": 190, "color": "orange", "weight": 800, "anim": "pop", "at": round(ws(138), 2)},
    {"text": "จากปกติ 9,980 บาท", "px": 64, "color": "grey", "weight": 500, "at": round(ws(140), 2), "strike_at": round(ws(143), 2)}]}]

trans = [P2, ws(119) - 0.05, ws(130) - 0.05, ws(23) - 0.05, T["flow"], T["buy"], T["guess"], J_B, J_C, P3, c0]   # buy: ซ่อนรอยเล็มที่ท่าต่าง (vdiff 6)
plan = {"footage": "temp/d4/cut.mp4", "duration": dur, "logo": None, "text_style": "plain",
        "captions": caps,  "supers": supers, "compares": [], "inserts": inserts, "cards": cards,
        "transitions": [{"t": round(t, 2), "type": "flash"} for t in trans],
        "dims": [{"start": ws(119) - 0.05, "end": ws(130) - 0.05, "opacity": 0.68}, {"start": ws(130) - 0.05, "end": c0, "opacity": 0.2}, {"start": T["guess"], "end": T["guess_end"], "opacity": 0.2}],
        "sfx": [{"t": 0.0, "file": "hit.wav", "gain_db": -12},
                {"t": round(ws(138), 2), "file": "pop_02.wav", "gain_db": -12}, {"t": round(ws(138) + 0.08, 2), "file": "coin_01.wav", "gain_db": -16},
                {"t": round(ws(140), 2), "file": "tick.wav", "gain_db": -16},
                {"t": round(ws(143), 2), "file": "whoosh_fast_01.wav", "gain_db": -16},
                {"t": round(ws(159), 2), "file": "success_ping.wav", "gain_db": -15}],
        "music": {"file": "temp/d4/bed7.wav", "start": 0}, "music_below_db": 18.0, "color_match": "to_talk", "insert_grade": None,
        "endcard": {"dur": 2.5, "offer": {"title": "Skill Pass Data", "badge": "ลด 50%", "was_label": "จากปกติ", "was": "9,980", "was_unit": "บาท",
                                          "now_label": "เหลือเพียง", "now": "4,990", "now_unit": "/ ปี", "button": "ดูรายละเอียด", "foot": "ลิงก์อยู่ใต้คลิป"}}}
assert len(plan["sfx"]) == 6
scenes.apply(plan, T)
json.dump(plan, open('plan.json', 'w'), ensure_ascii=False, indent=1)
print(len(caps), "caps", len(supers), "supers", "total", round(dur + 2.5, 2))
for s in supers: print(s["start"], s["end"], s["small"], "/", s["big"])
