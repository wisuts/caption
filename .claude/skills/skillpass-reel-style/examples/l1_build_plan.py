import json
d=json.load(open('cut_asr.json'))['words']
cut_dur=57.56
def seg(a,b,text,start=None,end=None):
    s=d[a]['s'] if start is None else start
    e=d[b]['e']+0.1 if end is None else end
    return {"start":round(s,2),"end":round(min(e,cut_dur),2),"text":text}
caps=[seg(0,4,"เขาบอกว่าทักษะผู้บริหาร",0.05),seg(5,8,"ต้องเรียนจากประสบการณ์"),
 seg(9,14,"แปลว่าคุณต้องพลาดก่อน"),seg(15,18,"ถึงจะเก่งขึ้น"),
 seg(19,24,"แล้วมันต้องเป็นแบบนั้น"),seg(25,27,"จริงเหรอคะ"),
 seg(28,35,"กว่าคุณจะรู้ว่าสั่งงานแบบไหน"),seg(36,40,"ทีมถึงจะเข้าใจตรงกัน"),
 seg(41,44,"แล้วก็มีคนลาออก"),seg(45,50,"ไปเยอะหลายคนแล้วค่ะ"),
 seg(51,55,"ใน Skill Pass Business Leader"),
 seg(56,60,"เราเลยรวมเรื่องที่"),seg(61,67,"ไม่มีใครสอนไว้ให้แล้ว"),
 seg(68,69,"อย่างแรก"),seg(70,76,"โค้ชลูกน้องยังไงให้เก่งขึ้นเอง"),
 seg(77,83,"ไม่ใช่แค่สั่งให้ทำตาม",end=23.15),seg(84,84,"อย่างที่สอง",23.2,23.95),
 seg(85,92,"บอกเขาว่างานยังไม่ดีพอ"),seg(93,96,"โดยที่เขาไม่เสียกำลังใจ"),
 seg(97,98,"อย่างที่สาม"),seg(99,107,"รั้งคนเก่งไม่ให้ไปอยู่กับคู่แข่ง"),
 seg(108,111,"และอย่างที่สี่ค่ะ"),seg(112,117,"เป็นผู้นำโดยไม่ต้องเสียงดัง"),
 seg(118,124,"สำหรับคนที่ไม่ใช่สายพูดเก่ง"),
 seg(125,131,"4 เรื่องนี้ไม่มีใครสอน"),seg(132,136,"คุณตอนได้เลื่อนขั้นค่ะ"),
 seg(137,144,"แต่เรียนได้ ไม่ต้องรอให้พลาดก่อน"),
 seg(145,149,"4 เรื่องนี้อยู่ใน"),seg(150,154,"Skill Pass Business Leader ค่ะ"),
 seg(155,160,"รวมไว้ให้แล้ว 81 คอร์ส"),seg(161,164,"ตอนนี้ลดราคา 50%"),
 seg(165,167,"จาก 11,980 บาท"),seg(168,170,"เหลือ 5,990 บาท"),
 seg(171,179,"จะรอให้พลาดก่อนแล้วค่อยเก่งขึ้น"),seg(180,184,"หรือเรียนก่อนที่จะพลาดค่ะ"),
 seg(185,191,"กดลิงก์ใต้คลิปได้เลยค่ะ",end=cut_dur)]
# no overlap
for i in range(len(caps)-1):
    if caps[i]['end']>caps[i+1]['start']: caps[i]['end']=caps[i+1]['start']
def S(a,b,small,big,key=False):
    o={"start":a,"end":b,"big":big,"small":small}
    if key:o["key"]=True
    return o
supers=[S(0.15,3.45,"ทักษะผู้บริหาร ต้องเรียนจาก","ประสบการณ์",True),
 S(3.8,6.2,"แปลว่าคุณต้อง","พลาดก่อน"),
 S(6.4,8.2,"แต่ต้องเป็นแบบนั้น","จริงเหรอ?",True),
 S(8.5,11.95,"กว่าทีมจะ","เข้าใจตรงกัน"),
 S(12.1,13.95,"ระหว่างทาง","คนลาออก"),
 S(14.3,16.0,"Skill Pass","Business Leader",True),
 S(16.4,18.5,"เรื่องที่","ไม่มีใครสอน"),
 S(18.6,23.1,"ข้อ 1  โค้ชลูกน้อง","ให้เก่งขึ้นเอง"),
 S(24.05,27.6,"ข้อ 2  งานยังไม่ดีพอ","ไม่เสียกำลังใจ"),
 S(27.7,31.0,"ข้อ 3","รั้งคนเก่งไว้"),
 S(31.1,35.7,"ข้อ 4  เป็นผู้นำ","ไม่ต้องเสียงดัง"),
 S(36.3,39.0,"ตอนเลื่อนขั้น","ไม่มีใครสอน",True),
 S(39.1,41.3,"ไม่ต้องรอพลาดก่อน","เรียนได้",True),
 S(41.5,44.2,"4 เรื่องนี้อยู่ใน","Business Leader"),
 S(44.35,46.1,"รวมไว้ให้แล้ว","81 คอร์ส",True),
 S(52.0,53.95,"จะรอให้พลาดก่อน","แล้วค่อยเก่ง?"),
 S(54.0,55.85,"หรือ","เรียนก่อนพลาด",True),
 S(55.95,57.56,"ดูรายละเอียด","กดลิงก์ใต้คลิป")]
B="/Users/artwisut/Desktop/marketingOS/workspace/docs/2026-10-14 - Skill Pass Reels 12 clips/_broll_A01/"
ST="/Users/artwisut/Desktop/Caption/temp/l1/stock/"
G2=open("grade.txt").read().strip()
GS="eq=contrast=1.06:saturation=1.12,vibrance=intensity=0.25"
def I(f,a,b,fr,cx=0.5): return {"file":f,"start":a,"end":b,"from":fr,"cx":cx,"cy":0.5,"zoom":1.0,"stab":False,"grade":GS}
inserts=[{"file":B+"A0022.MP4","start":6.28,"end":8.32,"from":55.6,"cx":0.5,"cy":0.5,"zoom":1.0,"stab":False,"grade":G2},
 {"file":B+"A0021.MP4","start":12.04,"end":13.5,"from":5.5,"cx":0.5,"cy":0.5,"zoom":1.0,"stab":False,"grade":G2},
 I(ST+"m48479.mp4",19.64,21.56,3.0,0.44),
 I(ST+"m50129.mp4",25.96,27.8,2.4,0.53),
 I(ST+"m46755.mp4",28.68,30.92,1.5,0.5),
 I(ST+"m49470.mp4",31.92,34.0,3.0,0.45),
 {"file":"/Users/artwisut/Desktop/Caption/temp/l1/ceo/c05.mp4","start":39.24,"end":41.44,"from":5.0,"cx":0.5,"cy":0.5,"zoom":1.0,"stab":False,"grade":None,"match":False},
 {"file":"/Users/artwisut/Desktop/marketingOS/workspace/content/2026-11-03-leader-broll/02_course_wall_tilt_9x16.mp4","start":13.5,"end":16.28,"from":2.0,"cx":0.5,"cy":0.5,"zoom":1.0,"stab":False,"grade":None,"match":False},
 {"file":"/Users/artwisut/Desktop/marketingOS/workspace/content/2026-11-03-leader-broll/01_course_wall_scroll_9x16.mp4","start":44.52,"end":46.24,"from":3.0,"cx":0.5,"cy":0.5,"zoom":1.0,"stab":False,"grade":None,"match":False},
 {"file":"/Users/artwisut/Desktop/Caption/temp/l1/ceo/c07.mp4","start":16.28,"end":17.08,"from":2.0,"cx":0.5,"cy":0.5,"zoom":1.0,"stab":False,"grade":None,"match":False},
 {"file":"/Users/artwisut/Desktop/Caption/temp/l1/ceo/c04.mp4","start":17.08,"end":17.84,"from":3.0,"cx":0.5,"cy":0.5,"zoom":1.0,"stab":False,"grade":None,"match":False},
 {"file":"/Users/artwisut/Desktop/Caption/temp/l1/ceo/c02.mp4","start":17.84,"end":18.64,"from":2.0,"cx":0.5,"cy":0.5,"zoom":1.0,"stab":False,"grade":None,"match":False}]
cards=[{"start":46.24,"end":51.92,"dim":0.88,"shift_y":-70,"lines":[
 {"text":"ตอนนี้ลดราคา","px":58,"color":"white","weight":500,"at":46.3},
 {"text":"ลด 50%","px":150,"color":"orange","weight":800,"anim":"stamp","at":47.2},
 {"text":"จากเดิม 11,980 บาท","px":60,"color":"grey","weight":500,"at":47.95,"strike_at":49.7},
 {"text":"เหลือเพียง","px":58,"color":"white","weight":500,"at":49.95},
 {"text":"5,990","px":190,"color":"orange","weight":800,"anim":"pop","at":50.22},
 {"text":"บาท / ปี","px":60,"color":"white","weight":500,"at":51.4}]}]
plan={"footage":"temp/l1/cut.mp4","duration":cut_dur,"logo":None,"text_style":"plain","music":None,
 "captions":caps,"supers":supers,"inserts":inserts,"cards":cards,
 "transitions":[{"t":x,"type":"flash"} for x in [6.28, 12.04, 13.5, 16.28, 19.64, 25.96, 28.68, 31.92, 34.0, 39.24, 44.52, 46.24, 51.92]],"dims":[{"start":13.5,"end":16.28,"opacity":0.3},{"start":16.28,"end":18.64,"opacity":0.2},{"start":44.52,"end":46.24,"opacity":0.3}],
 "sfx":[{"t": 0.1, "file": "hit.wav", "gain_db": -12}, {"t": 2.16, "file": "whoosh_fast_01.wav", "gain_db": -17}, {"t": 3.6, "file": "whoosh_fast_01.wav", "gain_db": -16}, {"t": 7.0, "file": "impact_low.wav", "gain_db": -14}, {"t": 14.7, "file": "ding.wav", "gain_db": -16}, {"t": 18.7, "file": "tick.wav", "gain_db": -14}, {"t": 24.1, "file": "tick.wav", "gain_db": -14}, {"t": 27.75, "file": "tick.wav", "gain_db": -14}, {"t": 31.15, "file": "tick.wav", "gain_db": -14}, {"t": 44.8, "file": "riser.wav", "gain_db": -17}, {"t": 45.27, "file": "pop_01.wav", "gain_db": -14}, {"t": 47.2, "file": "hit.wav", "gain_db": -11}, {"t": 48.0, "file": "tick.wav", "gain_db": -16}, {"t": 49.7, "file": "whoosh_fast_01.wav", "gain_db": -15}, {"t": 50.22, "file": "pop_02.wav", "gain_db": -12}, {"t": 50.3, "file": "coin_01.wav", "gain_db": -16}, {"t": 54.0, "file": "pop_02.wav", "gain_db": -14}, {"t": 55.95, "file": "success_ping.wav", "gain_db": -14}],
 "tags":[{"start":16.28,"end":17.08,"name":"จักกฤติ สายสมบูรณ์","sub":"MAGURO Group","y":1322},{"start":17.08,"end":17.84,"name":"คุณเล้ง","sub":"MFEC","y":1322},{"start":17.84,"end":18.64,"name":"รวิศ","sub":"ศรีจันทร์","y":1322},{"start":39.24,"end":41.44,"name":"คุณกอล์ฟ","sub":"Karmart","y":1322}],"color_match":"to_talk","insert_grade":None,
 "endcard":{"dur":2.3,"offer":{"title":"Skill Pass Business Leader","badge":"ลด 50%","was_label":"จากปกติ","was":"11,980","was_unit":"บาท",
   "now_label":"เหลือเพียง","now":"5,990","now_unit":"/ ปี","button":"ดูรายละเอียด","foot":"ลิงก์อยู่ใต้คลิป"}}}
json.dump(plan,open('plan.json','w'),ensure_ascii=False,indent=1)
print(len(caps),len(supers))
