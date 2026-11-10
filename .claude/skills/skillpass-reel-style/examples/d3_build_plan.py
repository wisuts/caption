"""ร่าง 2: ตัดตามแบบ B (~47 วิ) + ฉาก Excel เหมือนจริง 3 ฉาก + คนพูดจัดกลางทีละก้อน"""
import json
import scenes
import excel
import motion
import web

W = json.load(open('cut_words.json'))
d, talk = W['words'], W['duration']
def ws(i): return d[i]['s']
def we(i): return d[i]['e']

caps_def = [(0, 5, "สินค้าที่ขายดีที่สุดของคุณ"), (6, 9, "ไม่ได้แปลว่า"), (10, 15, "ทำกำไรได้มากที่สุดนะครับ"),
 (16, 19, "เพราะยอดขายมันโชว์"), (20, 23, "แค่เงินที่เข้ามา"), (24, 27, "ไม่ได้โชว์ว่า"), (28, 31, "แต่ละชิ้นเหลือเท่าไหร่"),
 (32, 35, "ลองนึกถึงสินค้า"), (36, 39, "สองตัวนะครับ"), (40, 46, "ตัว A ขายได้เดือนละล้าน"), (47, 54, "ตัว B ขายเดือนละ 3 แสน"),
 (55, 60, "ก็ต้องดัน A ใช่ไหมครับ"), (61, 67, "แต่พอเปิดดูแล้วตัวไหน"), (68, 71, "ลดราคาบ่อยกว่าเนี่ย"), (72, 74, "ค่าส่งเท่าไหร่"),
 (75, 78, "คืนของกี่ชิ้น"), (79, 84, "บางทีกำไรจริงของ B เนี่ย"), (85, 89, "มากกว่า A ด้วยซ้ำครับ"),
 (90, 94, "ข้อมูลพวกนี้บริษัทคุณ"), (95, 97, "มีอยู่แล้วครับ"), (98, 104, "แค่ไม่มีใครเอามาต่อกัน"),
 (105, 108, "เรื่องแบบนี้อยู่ใน"), (109, 112, "Skill Pass Data ครับ"), (113, 116, "เรียนไม่จำกัดทั้งปี"), (117, 120, "ตอนนี้ลดราคา 50%"),
 (121, 122, "จาก 9,980"), (123, 125, "เหลือ 4,990 ครับ"), (126, 130, "เดือนหน้าคุณจะ"), (131, 134, "ดันตัวที่ขายดี"),
 (135, 140, "หรือดันตัวที่ทำกำไรครับ"), (141, 146, "กดลิงก์ใต้คลิปได้เลย")]
assert len(d) == 147, len(d)
caps = [{"start": round(max(0.0, ws(a) - 0.04), 2), "end": round(min(we(b) + 0.12, talk), 2), "text": t} for a, b, t in caps_def]
caps[0]["start"] = 0.0
for i in range(len(caps) - 1):
    if caps[i]['end'] > caps[i + 1]['start']:
        caps[i]['end'] = caps[i + 1]['start']

SH = json.load(open('cut_shots.json'))
T_HOOK = SH[0]['end']
E1 = (SH[2]['start'], ws(55) - 0.05)          # ตัว A / ตัว B ยอดขาย (ซ่อนรอยเปลี่ยนขนาดภาพ 8.41)
E2 = (ws(61) - 0.05, ws(90) - 0.06)           # เปิดดูข้างใน -> กำไร -> เรียงใหม่ (ซ่อนรอยตัดท่อนพูดผิด)
E3 = (E2[1], ws(107) - 0.05)                  # คนละไฟล์ -> ต่อกัน (ซ่อนรอยเปลี่ยนขนาดภาพ 29.85)
T_CARD = (ws(117) - 0.06, SH[3]['end'] + 0.02)
jump = [m for m in json.load(open('cutA_micro.json')) if m['vdiff'] > 3]
assert all(E2[0] < m['t_out'] < E2[1] for m in jump), jump
assert E3[0] < SH[3]['start'] < E3[1]

def S(a, b, small, big, key=False):
    o = {"start": round(a, 2), "end": round(b, 2), "big": big, "small": small}
    if key: o["key"] = True
    return o
supers = [S(0.0, T_HOOK, "สินค้าขายดีที่สุด", "≠ กำไรมากที่สุด", True),
 S(T_HOOK, ws(24) - 0.05, "ยอดขายโชว์แค่", "เงินที่เข้ามา"),
 S(ws(24) - 0.05, E1[0], "ไม่ได้โชว์ว่า", "แต่ละชิ้นเหลือเท่าไหร่?", True),
 S(T_CARD[1], ws(141) - 0.05, "เดือนหน้าคุณจะดัน", "ขายดี หรือ กำไร?", True),
 S(ws(141) - 0.05, talk, "ดูรายละเอียด", "ลิงก์ใต้คลิป", True)]

cards = [{"start": round(T_CARD[0], 2), "end": round(T_CARD[1], 2), "dim": 0.88, "shift_y": -70, "lines": [
 {"text": "Skill Pass Data · เรียนไม่จำกัดทั้งปี", "px": 54, "color": "white", "weight": 700, "anim": "rise", "at": round(T_CARD[0] + 0.03, 2)},
 {"text": "ลด 50%", "px": 130, "color": "white", "weight": 900, "anim": "rise", "at": round(ws(119) - 0.05, 2)},
 {"text": "9,980 บาท", "px": 60, "color": "white", "weight": 500, "anim": "rise", "at": round(ws(121) - 0.05, 2), "strike_at": round(we(122) - 0.1, 2)},
 {"text": "เหลือเพียง", "px": 58, "color": "white", "weight": 500, "anim": "rise", "at": round(ws(123) - 0.05, 2)},
 {"text": "4,990 / ปี", "px": 180, "color": "orange", "weight": 800, "anim": "rise", "at": round(ws(124) - 0.05, 2)},
 {"text": "ประหยัด 4,990 บาท", "px": 56, "color": "white", "weight": 700, "anim": "rise", "at": round(we(124) + 0.25, 2)}]}]

t_a, t_b = ws(46) - 0.25, ws(54) - 0.2
h1, j1 = excel.e1(E1[0], E1[1], (ws(36), ws(37) + 0.15), t_a, t_b, ws(54) + 0.35)
cols_t = [ws(68) - 0.1, ws(72) - 0.1, ws(75) - 0.1]
t_f2, t_f3, t_sort = ws(81) + 0.1, ws(83), ws(85) - 0.05
h2, j2 = excel.e2(E2[0], E2[1], cols_t, ws(80) - 0.15, t_f2, t_f3, t_sort)
t_join = ws(103) + 0.05
h3, j3 = excel.e3(E3[0], E3[1], [E3[0] + 0.12, E3[0] + 0.47, E3[0] + 0.82, E3[0] + 1.17], ws(98), t_join)
html = [scenes.hook(), dict(h1, js=j1), dict(h2, js=j2), dict(h3, js=j3)]
for h, j in [motion.money2(T_HOOK, E1[0], ws(28) - 0.1), motion.poll(E1[1], E2[0]), web.scene(E3[1], ws(112) + 0.1, ws(113) - 0.06, T_CARD[0]),
             motion.closing(T_CARD[1], talk, ws(134), ws(139), ws(141))]:
    html.append(dict(h, js=j))
html[-1]["js"].append(f'tl.fromTo("#cd0",{{scale:1}},{{scale:1.05,duration:{T_CARD[1] - T_CARD[0]:.2f},ease:"none",immediateRender:false}},{T_CARD[0]:.2f});')
html[-1]["js"].append(f'tl.to(".obt",{{scale:1.06,duration:0.35,yoyo:true,repeat:4,ease:"sine.inOut"}},{talk + 0.5:.2f});')

trans = [E1[0], E1[1], E2[0], E3[0], E3[1], T_CARD[0], T_CARD[1]]
sfx = [{"t": 0.0, "file": "hit.wav", "gain_db": -12},
 {"t": round(t_a, 2), "file": "tick.wav", "gain_db": -18}, {"t": round(t_b, 2), "file": "tick.wav", "gain_db": -18}] + \
 [{"t": round(t, 2), "file": "pop_02.wav", "gain_db": -19} for t in cols_t] + \
 [{"t": round(t_f2, 2), "file": "tick.wav", "gain_db": -18},
  {"t": round(t_sort + 0.35, 2), "file": "success_ping.wav", "gain_db": -15},
  {"t": round(t_join, 2), "file": "ding.wav", "gain_db": -16},
  {"t": round(ws(28) - 0.1 + 0.25, 2), "file": "pop_02.wav", "gain_db": -18},
  {"t": round(ws(112) + 0.1, 2), "file": "pop_02.wav", "gain_db": -17},
] + [{"t": round(E1[1] + 0.1 + 0.3 * k, 2), "file": "/Users/artwisut/Desktop/Caption/temp/d3/sfx/clock_" + ("tick" if k % 2 == 0 else "tock") + ".wav",
        "gain_db": -12 if E1[1] + 0.1 + 0.3 * k > we(60) else -19}
       for k in range(int((E2[0] - E1[1] - 0.15) / 0.3) + 1)] + [

  {"t": round(ws(121) - 0.05, 2), "file": "tick.wav", "gain_db": -18},
  {"t": round(ws(124) - 0.05, 2), "file": "coin_01.wav", "gain_db": -16},
  {"t": round(talk, 2), "file": "success_chime.wav", "gain_db": -15}]
print("sfx", len(sfx)), len(sfx)

plan = {"footage": "temp/d3/cut.mp4", "duration": talk, "logo": None, "text_style": "plain", "music": {"file": "temp/d3/bed.wav", "start": 0, "gain_db": -15.4}, "music_below_db": 14.0,
 "captions": caps, "supers": supers, "compares": [], "inserts": [], "cards": cards,
 "transitions": [{"t": round(t, 2), "type": "flash"} for t in trans], "dims": [],
 "sfx": sfx, "html": html, "css": scenes.CSS + excel.CSS + motion.CSS + web.CSS + ".op{color:#F8A808 !important}.ob{background:none !important;box-shadow:inset 0 0 0 4px #fff}", "color_match": "to_talk", "insert_grade": None,
 "endcard": {"dur": 2.0, "offer": {"title": "Skill Pass Data", "badge": "ลด 50%", "was_label": "จากปกติ", "was": "9,980", "was_unit": "บาท",
   "now_label": "เหลือเพียง", "now": "4,990", "now_unit": "/ ปี", "button": "ดูรายละเอียด", "foot": "ลิงก์อยู่ใต้คลิป"}}}
json.dump(plan, open('plan.json', 'w'), ensure_ascii=False, indent=1)
print(len(caps), "ซับ", len(supers), "ซุปเปอร์", "ยาวรวม", round(talk + 2.0, 2))
for k, v in [("E1", E1), ("E2", E2), ("E3", E3), ("CARD", T_CARD), ("sort", t_sort), ("join", t_join)]:
    print(k, v)
