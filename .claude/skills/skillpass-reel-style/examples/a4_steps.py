"""ฉาก 3 ขั้น (5.05-15.28): แชทแบบ ChatGPT ตอบรายงานจริง (ตัวเลขเป็นช่องว่าง) -> คัดลอกจาก Excel เองด้วยมือ -> ต้องสั่งใหม่ทุกเดือน"""
import re

LOCK = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><circle cx="12" cy="12" r="11.5" fill="#FF3B3B"/><rect x="7" y="11" width="10" height="7.5" rx="1.6" fill="#fff"/><path d="M9 11V8.8a3 3 0 0 1 6 0V11" stroke="#fff" stroke-width="2" fill="none"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><circle cx="12" cy="12" r="11" fill="#22C55E"/><path d="M6.5 12.5l3.5 3.5 7.5-8" stroke="#fff" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CURSOR = '<svg viewBox="0 0 24 24" width="84" height="84"><path d="M4 2l14 9-6.5 1.3L15 20l-3 1.5-3.6-7.6L4 18z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>'

CSS = """
@font-face{font-family:'KanitR';src:url('assets/fonts/Kanit-Regular.ttf');font-weight:400}
@font-face{font-family:'KanitM';src:url('assets/fonts/Kanit-Medium.ttf');font-weight:500}
.gpt{position:absolute;left:50px;width:980px;top:400px;height:980px;background:#fff;border-radius:34px;overflow:hidden;box-shadow:0 26px 70px rgba(0,0,0,.5);color:#0D0D0D;font-family:NotoThai;transform-origin:50% 0}
.gtop{height:96px;display:flex;align-items:center;justify-content:space-between;padding:0 30px;border-bottom:1px solid #ECECEC}
.gtop b{font-family:KanitM;font-weight:500;font-size:38px;color:#0D0D0D}
.gtop b i{font-style:normal;color:#8E8E8E;font-size:30px;margin-left:8px}
.gico{width:44px;height:44px}
.gu{margin:30px 30px 0 auto;width:fit-content;max-width:760px;background:#F4F4F4;border-radius:30px;padding:16px 28px 20px;font-size:38px;line-height:1.45}
.ga{margin:28px 40px 0 40px;font-size:37px;line-height:1.55}
.ga h5{font-family:KanitM;font-weight:500;font-size:46px;margin:0 0 8px}
.ga .li{margin-left:6px}
.ph{display:inline-block;background:#ECECF1;color:#6E6E80;border-radius:10px;padding:0 12px;font-family:KanitM;font-weight:500}
.ph.fill{background:#DCFCE7;color:#15803D;box-shadow:0 0 0 3px #22C55E}
.ph.bad{background:#FFE1E3;color:#E11D2E;box-shadow:0 0 0 3px #FF3B3B}
.gin{position:absolute;left:30px;right:30px;bottom:26px;height:96px;border-radius:48px;border:1px solid #E3E3E3;box-shadow:0 2px 10px rgba(0,0,0,.06);display:flex;align-items:center;padding:0 18px 0 30px;gap:18px;font-size:32px;color:#8E8E8E}
.gin .sp{flex:1}
.gsend{width:62px;height:62px;border-radius:50%;background:#0D0D0D;display:flex;align-items:center;justify-content:center}
.gok{position:absolute;left:50%;transform:translateX(-50%);bottom:150px;display:flex;align-items:center;gap:10px;background:#DCFCE7;color:#15803D;font-family:KanitM;font-weight:500;font-size:36px;padding:8px 24px 12px;border-radius:40px}
.xl{position:absolute;left:50px;width:980px;top:880px;height:500px;background:#fff;border-radius:30px;overflow:hidden;box-shadow:0 26px 70px rgba(0,0,0,.55);font-family:NotoThai;color:#222}
.xlh{height:78px;background:#107C41;color:#fff;display:flex;align-items:center;gap:16px;padding:0 28px;font-family:KanitM;font-weight:500;font-size:34px}
.xlh .xi{width:46px;height:46px;border-radius:8px;background:#fff;color:#107C41;font-family:Kanit;font-weight:900;font-size:32px;display:flex;align-items:center;justify-content:center}
.xg{display:grid;grid-template-columns:70px repeat(4,1fr);font-size:32px}
.xg div{height:66px;border-right:1px solid #E1E1E1;border-bottom:1px solid #E1E1E1;display:flex;align-items:center;justify-content:flex-end;padding:0 14px;position:relative}
.xg .hd{background:#F3F3F3;color:#666;justify-content:center;font-size:26px}
.xg .th{font-family:KanitM;font-weight:500;justify-content:center;background:#F7FBF8}
.xg .sel{outline:5px solid #107C41;outline-offset:-4px;background:#E8F4EC}
.cur{position:absolute;left:0;top:0;width:84px;height:84px;filter:drop-shadow(0 4px 6px rgba(0,0,0,.4))}
.fly{position:absolute;left:0;top:0;font-family:KanitM;font-weight:500;font-size:40px;color:#107C41;background:#fff;border:3px solid #107C41;border-radius:12px;padding:0 12px 4px;box-shadow:0 10px 20px rgba(0,0,0,.3)}
.manual{position:absolute;right:70px;top:886px;text-align:right}
.manual span{display:inline-block;font-family:Kanit;font-weight:700;font-size:38px;color:#fff;background:#E11D2E;border-radius:16px;padding:6px 26px 12px}
.lk{position:absolute;left:50px;width:980px;top:400px;height:980px;border-radius:34px;background:rgba(40,0,10,.9);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px}
.lk p{font-family:Kanit;font-weight:900;font-size:70px;color:#fff;background:#FF3B3B;padding:10px 42px 22px;border-radius:24px}
.lk small{font-family:Kanit;font-weight:700;font-size:44px;color:#FFD0D0;text-align:center;line-height:1.3}
.calw{position:absolute;left:290px;width:500px;top:420px;height:440px;perspective:1600px}
.cal1{position:absolute;inset:0;background:#fff;border-radius:30px;overflow:hidden;box-shadow:0 22px 50px rgba(0,0,0,.5);text-align:center;transform-origin:50% 0;backface-visibility:hidden}
.cal1 .m{height:120px;background:#E11D2E;color:#fff;font-family:Kanit;font-weight:700;font-size:56px;display:flex;align-items:center;justify-content:center}
.cal1 .d{font-family:Kanit;font-weight:900;font-size:230px;line-height:1.25;color:#1E1433}
.reb{position:absolute;left:90px;width:900px;font-family:NotoThai;font-size:32px;color:#0D0D0D;display:flex;justify-content:flex-end;align-items:center;gap:16px}
.reb span{background:#F4F4F4;border-radius:28px;padding:12px 26px 16px}
.reb em{font-style:normal;font-family:Kanit;font-weight:700;font-size:30px;color:#fff;background:#E11D2E;border-radius:30px;padding:2px 16px 6px;white-space:nowrap}
.tgl{position:absolute;left:90px;width:900px;top:1230px;height:110px;background:#fff;border-radius:28px;display:flex;align-items:center;justify-content:space-between;padding:0 30px;font-family:Kanit;font-weight:700;font-size:40px;color:#1E1433;box-shadow:0 14px 34px rgba(0,0,0,.4)}
.sw2{width:130px;height:70px;border-radius:35px;background:#CFC6DE;position:relative}
.sw2 i{position:absolute;top:8px;left:8px;width:54px;height:54px;border-radius:50%;background:#fff;box-shadow:0 2px 6px rgba(0,0,0,.25)}
"""

ICO_MENU = '<svg class="gico" viewBox="0 0 24 24"><path d="M4 7h16M4 12h11M4 17h16" stroke="#5D5D5D" stroke-width="2" stroke-linecap="round"/></svg>'
ICO_NEW = '<svg class="gico" viewBox="0 0 24 24"><path d="M4 20h4l10-10-4-4L4 16z" fill="none" stroke="#5D5D5D" stroke-width="1.8" stroke-linejoin="round"/></svg>'
ICO_PLUS = '<svg width="40" height="40" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14" stroke="#5D5D5D" stroke-width="2" stroke-linecap="round"/></svg>'
ICO_UP = '<svg width="30" height="30" viewBox="0 0 24 24"><path d="M12 19V6M6 11l6-6 6 6" stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'

COMB = set(chr(c) for c in list(range(0x0E31, 0x0E32)) + list(range(0x0E34, 0x0E3B)) + list(range(0x0E47, 0x0E4F)))


def chunks(text, n=3):
    """ตัดข้อความเป็นก้อนเล็ก ไม่แยกสระบน/ล่าง/วรรณยุกต์ออกจากพยัญชนะ"""
    g = []
    for ch in text:
        if g and ch in COMB: g[-1] += ch
        else: g.append(ch)
    return ["".join(g[i:i + n]) for i in range(0, len(g), n)]


def build(ws):
    H, J, sfx = "", [], []
    t1, t2, t3, tend = 5.05, 8.64, 11.88, 15.28
    def hide(sel): J.append(f'tl.set("{sel}",{{opacity:0}},0);')

    # ---------- ขั้น 1: ChatGPT ----------
    lines = [("h5", "รายงานยอดขาย เดือนตุลาคม"),
             ("p", "ภาพรวม: ยอดขายเดือนนี้เติบโตต่อเนื่อง สินค้ากลุ่มหลักยังทำรายได้มากที่สุด"),
             ("li", "• ยอดขายรวม: [P] บาท"), ("li", "• กำไรสุทธิ: [P] บาท"), ("li", "• เทียบเดือนก่อน: [P] %"),
             ("p", "ข้อเสนอแนะ: เพิ่มงบโฆษณาให้สินค้าขายดี และติดตามสต็อกทุกสัปดาห์")]
    body, idx, nph = "", 0, 0
    for tag, txt in lines:
        inner = ""
        for part in re.split(r"(\[P\])", txt):
            if part == "[P]":
                inner += f'<span class="tk ph" id="ph{nph}" data-i="{idx}">ใส่ตัวเลข</span>'; idx += 1; nph += 1
            else:
                for c in chunks(part):
                    inner += f'<span class="tk" data-i="{idx}">{c}</span>'; idx += 1
        body += f'<h5>{inner}</h5>' if tag == "h5" else f'<div class="{"li" if tag == "li" else ""}">{inner}</div>'
    ntok = idx
    gpt = (f'<div class="gpt" id="gpt"><div class="gtop">{ICO_MENU}<b>ChatGPT<i>⌄</i></b>{ICO_NEW}</div>'
           f'<div class="gu" id="gu">ช่วยเขียนรายงานยอดขายเดือนตุลาคมให้หน่อย</div>'
           f'<div class="ga" id="ga">{body}</div>'
           f'<div class="gok" id="gok">{CHECK.format(s=40)} เขียนให้ได้</div>'
           f'<div class="gin">{ICO_PLUS}<span class="sp" id="gtyp">ถามอะไรก็ได้</span><span class="gsend">{ICO_UP}</span></div></div>')
    # พิมพ์คำถามในช่องก่อน แล้วส่ง แล้ว AI ไหลคำตอบ
    hide("#gu"); hide("#gok"); J.append('tl.set("#ga .tk",{opacity:0},0);')
    J.append(f'tl.fromTo("#gpt",{{y:80,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t1 + 0.02:.2f});')
    J.append(f'tl.set("#gtyp",{{color:"#0D0D0D",textContent:"ช่วยเขียนรายงานยอดขาย…"}},{t1 + 0.25:.2f});')
    J.append(f'tl.set("#gtyp",{{color:"#8E8E8E",textContent:"ถามอะไรก็ได้"}},{t1 + 0.6:.2f});')
    J.append(f'tl.fromTo("#gu",{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.2,immediateRender:false}},{t1 + 0.6:.2f});')
    s0, s1 = t1 + 0.95, ws(29) - 0.15            # ไหลจบก่อนพูด "มันก็เขียนให้ได้"
    for k in range(ntok):
        J.append(f'tl.set("#ga .tk[data-i=\\"{k}\\"]",{{opacity:1}},{s0 + (s1 - s0) * k / ntok:.3f});')
    J.append(f'tl.fromTo("#gok",{{scale:1.8,opacity:0}},{{scale:1,opacity:1,duration:0.18,ease:"power3.in",immediateRender:false}},{ws(29):.2f});')
    sfx += [{"t": round(s0, 2), "file": "/Users/artwisut/Desktop/Caption/temp/a4/sfx/typing.wav", "gain_db": -19},
            {"t": round(ws(29), 2), "file": "ding.wav", "gain_db": -15}]

    # ---------- ขั้น 2: ช่องตัวเลขแดง -> Excel ขึ้นมา -> คัดลอกเองทีละช่อง ----------
    J.append(f'tl.set("#ga .ph",{{attr:{{class:"tk ph bad"}}}},{t2:.2f});')
    J.append(f'tl.fromTo("#ga .ph",{{scale:1}},{{scale:1.12,duration:0.18,yoyo:true,repeat:3,immediateRender:false}},{t2:.2f});')
    J.append(f'tl.to("#gok",{{opacity:0,duration:0.15}},{t2:.2f});')
    J.append(f'tl.to("#gpt",{{scale:0.86,y:-40,duration:0.35,ease:"power2.inOut"}},{t2 + 0.45:.2f});')
    rows = [("", "A", "B", "C", "D"), ("1", "เดือน", "ยอดขาย", "กำไร", "เติบโต"),
            ("2", "ส.ค.", "412,500", "123,750", "+4%"), ("3", "ก.ย.", "455,200", "145,700", "+10%"), ("4", "ต.ค.", "498,900", "164,700", "+9.6%")]
    cells = ""
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            cls = "hd" if (r == 0 or c == 0) else ("th" if r == 1 else "")
            cells += f'<div class="{cls}" id="x{r}{c}">{v}</div>'
    xl = (f'<div class="xl" id="xl"><div class="xlh"><span class="xi">X</span>ยอดขาย.xlsx</div><div class="xg">{cells}</div>'
          f'<div class="cur" id="cur">{CURSOR}</div></div>')
    flies = "".join(f'<div class="fly" id="fl{k}">{v}</div>' for k, v in enumerate(["498,900", "164,700"]))
    manual = '<div class="manual" id="man"><span>ต้องคัดลอกเองทีละช่อง</span></div>'
    hide("#xl"); hide("#man")
    for k in range(2): hide(f"#fl{k}")
    tx = t2 + 0.6
    J.append(f'tl.fromTo("#xl",{{y:500,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"power2.out",immediateRender:false}},{tx:.2f});')
    # เคอร์เซอร์: ตำแหน่งในกรอบ Excel (เซลล์ B4 / C4) -> ลากตัวเลขลอยขึ้นไปช่องในรายงาน
    cell_xy = [(470, 400), (690, 400)]       # จุดกึ่งกลางเซลล์ใน .xl (x, y)
    target_y = [-235, -185]                  # ตำแหน่งช่องในรายงาน (สัมพัทธ์กับ .xl หลังย่อ)
    J.append(f'tl.set("#cur",{{x:820,y:440}},0);')
    for k, ((cx, cy), ty) in enumerate(zip(cell_xy, target_y)):
        tk = tx + 0.45 + 0.75 * k
        J.append(f'tl.to("#cur",{{x:{cx},y:{cy},duration:0.28,ease:"power2.inOut"}},{tk:.2f});')
        J.append(f'tl.set("#x4{2 + k}",{{attr:{{class:"sel"}}}},{tk + 0.28:.2f});')
        J.append(f'tl.set("#fl{k}",{{x:{50 + cx - 60},y:{880 + cy - 30},opacity:1}},{tk + 0.32:.2f});')
        J.append(f'tl.to("#fl{k}",{{x:{395 - 50 * k},y:{735 + 50 * k},scale:0.75,duration:0.35,ease:"power2.in"}},{tk + 0.34:.2f});')
        J.append(f'tl.to("#fl{k}",{{opacity:0,duration:0.1}},{tk + 0.69:.2f});')
        J.append(f'tl.set("#ph{k}",{{textContent:"{["498,900", "164,700"][k]}",attr:{{class:"tk ph fill"}}}},{tk + 0.69:.2f});')
        sfx.append({"t": round(tk + 0.3, 2), "file": "tick.wav", "gain_db": -16})
    J.append(f'tl.fromTo("#man",{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.2,immediateRender:false}},{tx + 0.45:.2f});')
    tl2 = round(ws(44), 2)                   # "Excel เอง"
    lk2 = f'<div class="lk" id="lk2">{LOCK.format(s=170)}<p>ต้องซื้ออีกคอร์ส</p><small>AI ตัวนี้ดึงตัวเลขจาก Excel<br>ให้เองไม่ได้</small></div>'
    hide("#lk2")
    J.append(f'tl.fromTo("#lk2",{{opacity:0}},{{opacity:1,duration:0.12,immediateRender:false}},{tl2});')
    J.append(f'tl.fromTo("#lk2 svg",{{scale:2.4}},{{scale:1,duration:0.18,ease:"power3.in",immediateRender:false}},{tl2});')
    J.append(f'tl.to("#man",{{opacity:0,duration:0.1}},{tl2});')
    sfx += [{"t": tl2, "file": "impact_low.wav", "gain_db": -13},
            {"t": tl2, "file": "/Users/artwisut/Desktop/Caption/temp/a4/sfx/denied.wav", "gain_db": -17}]
    # ปิดขั้น 1-2 ตอนเข้าขั้น 3
    for sel in ("#gpt", "#xl", "#lk2"):
        J.append(f'tl.set("{sel}",{{opacity:0}},{t3:.2f});')

    # ---------- ขั้น 3: ปฏิทินพลิก ต้องสั่งใหม่ทุกเดือน -> สวิตช์ทำเองไม่ได้ ----------
    months = ["พ.ย.", "ธ.ค.", "ม.ค."]
    cal = "".join(f'<div class="cal1" id="cm{k}"><div class="m">{m}</div><div class="d">1</div></div>' for k, m in enumerate(months))
    rebs = "".join(f'<div class="reb" id="rb{k}" style="top:{900 + 96 * k}px"><em>ครั้งที่ {k + 2}</em><span>ช่วยเขียนรายงานเดือน {m} อีกที</span></div>'
                   for k, m in enumerate(months))
    tg = '<div class="tgl" id="tg">ให้ทำเองทุกเดือน<div class="sw2" id="sw2"><i></i></div></div>'
    lk3 = f'<div class="lk" id="lk3">{LOCK.format(s=170)}<p>ต้องซื้ออีกคอร์ส</p><small>ทำเองทุกเดือน<br>ต้องใช้ AI อีกตัวหนึ่ง</small></div>'
    for k in range(3):
        hide(f"#cm{k}"); hide(f"#rb{k}")
    hide("#tg"); hide("#lk3")
    flip_t = [t3 + 0.05, t3 + 0.6, t3 + 1.15]
    for k, t in enumerate(flip_t):
        J.append(f'tl.fromTo("#cm{k}",{{rotationX:-90,opacity:1}},{{rotationX:0,duration:0.25,ease:"power2.out",immediateRender:false}},{t:.2f});')
        if k: J.append(f'tl.set("#cm{k - 1}",{{opacity:0}},{t + 0.25:.2f});')
        J.append(f'tl.fromTo("#rb{k}",{{x:80,opacity:0}},{{x:0,opacity:1,duration:0.2,immediateRender:false}},{t + 0.2:.2f});')
        sfx.append({"t": round(t, 2), "file": "whoosh_fast_01.wav", "gain_db": -20})
        sfx.append({"t": round(t + 0.2, 2), "file": "pop_01.wav", "gain_db": -18})
    ttg = round(ws(56), 2)                   # "ก็ต้องใช้..."
    J.append(f'tl.fromTo("#tg",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.2,immediateRender:false}},{ttg - 0.5:.2f});')
    J.append(f'tl.to("#sw2 i",{{x:30,duration:0.12,yoyo:true,repeat:3}},{ttg - 0.15:.2f});')   # พยายามกดแต่ไม่ติด
    tl3 = round(ws(59), 2)                   # "อีกตัวหนึ่ง"
    J.append(f'tl.fromTo("#lk3",{{opacity:0}},{{opacity:1,duration:0.12,immediateRender:false}},{tl3});')
    J.append(f'tl.fromTo("#lk3 svg",{{scale:2.4}},{{scale:1,duration:0.18,ease:"power3.in",immediateRender:false}},{tl3});')
    sfx += [{"t": tl3, "file": "impact_low.wav", "gain_db": -13},
            {"t": tl3, "file": "/Users/artwisut/Desktop/Caption/temp/a4/sfx/denied.wav", "gain_db": -17}]

    # ป้ายขั้นด้านบน
    chips = "".join(f'<div class="chip" id="c{k}">{k + 1} {n}</div>' for k, n in enumerate(["เขียนรายงาน", "ดึงตัวเลข", "รันทุกเดือน"]))
    J += [f'tl.set("#c0",{{attr:{{class:"chip on"}}}},{t1});',
          f'tl.set("#c0",{{attr:{{class:"chip ok"}}}},{t2});tl.set("#c1",{{attr:{{class:"chip on"}}}},{t2});',
          f'tl.set("#c1",{{attr:{{class:"chip no"}}}},{tl2});',
          f'tl.set("#c2",{{attr:{{class:"chip on"}}}},{t3});',
          f'tl.set("#c2",{{attr:{{class:"chip no"}}}},{tl3});']
    html = f'<div class="g scene"><div class="chips">{chips}</div>{gpt}{xl}{flies}{manual}{lk2}<div class="calw">{cal}</div>{rebs}{tg}{lk3}</div>'
    return {"id": "g2", "start": t1, "end": tend, "html": html}, J, sfx, CSS
