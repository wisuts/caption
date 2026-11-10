"""ฉากกราฟิก L3: ฮุควันในสัปดาห์ / คอขวด / แชททีมรุมถาม / เส้นแบ่ง ตัดสินใจเอง-ต้องถาม / แชทงานเดินต่อ"""

CHECK = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><circle cx="12" cy="12" r="11" fill="#22C55E"/><path d="M6.5 12.5l3.5 3.5 7.5-8" stroke="#fff" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
XMARK = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><path d="M5 5l14 14M19 5L5 19" stroke="#FF3B3B" stroke-width="3.6" stroke-linecap="round"/></svg>'
PERSON = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><circle cx="12" cy="8.2" r="4.2" fill="#fff"/><path d="M3.5 21c.8-4.6 4.2-7 8.5-7s7.7 2.4 8.5 7z" fill="#fff"/></svg>'

CSS = """
.g{position:absolute;inset:0;font-family:Kanit;color:#fff}
.scene{position:absolute;inset:0;background:radial-gradient(ellipse 80% 45% at 50% 30%,#6F31FA44 0%,rgba(111,49,250,0) 100%),linear-gradient(180deg,#14082E 0%,#3A1A5C 100%)}
/* ฮุค: 7 วันในสัปดาห์ ถูกขีดทีละวัน */
.days{position:absolute;left:0;width:1080px;top:930px;display:flex;justify-content:center;gap:12px}
.day{position:relative;width:110px;height:96px;border-radius:22px;background:rgba(255,255,255,.92);color:#14082E;font-weight:700;font-size:40px;
  display:flex;align-items:center;justify-content:center;box-shadow:0 8px 20px rgba(0,0,0,.35)}
.day.off{background:rgba(40,26,60,.82);color:#8E82A6}
.day .x{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}
/* คอขวด */
.team{position:absolute;left:0;width:1080px;top:285px;display:flex;justify-content:center;gap:56px}
.av{width:124px;height:124px;border-radius:50%;background:#6F31FA;display:flex;align-items:center;justify-content:center;border:5px solid #B79CFF}
.tl{position:absolute;left:0;width:1080px;top:402px;text-align:center;font-weight:600;font-size:36px;color:#C9C0D9}
.fun{position:absolute;left:0;top:0}
.you{position:absolute;left:470px;top:880px;width:140px;height:140px;border-radius:50%;background:#F8A808;color:#14082E;font-weight:900;font-size:48px;
  display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 8px rgba(248,168,8,.25)}
.tk{position:absolute;width:176px;height:60px;margin-left:-88px;margin-top:-30px;border-radius:30px;background:#fff;color:#3B2A5C;font-weight:800;font-size:34px;
  display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px rgba(0,0,0,.35);white-space:nowrap}
/* แชททีม */
.chat{position:absolute;left:60px;width:960px;top:280px;height:1110px;background:#F4F1FA;border-radius:40px;overflow:hidden;color:#1E1433;box-shadow:0 26px 70px rgba(0,0,0,.5)}
.chh{height:120px;background:#6F31FA;color:#fff;display:flex;align-items:center;padding:0 40px;gap:22px;font-weight:700;font-size:42px}
.chh .gi{width:72px;height:72px;border-radius:50%;background:rgba(255,255,255,.22);display:flex;align-items:center;justify-content:center}
.chh .bd{position:relative;margin-left:auto;min-width:64px;height:64px;border-radius:32px;background:#FF3B3B;font-size:36px;display:flex;align-items:center;justify-content:center;padding:0 14px}
.chh .ok{margin-left:auto;font-size:34px;background:#22C55E;border-radius:30px;padding:4px 24px 10px}
.msgs{padding:26px 30px 0}
.m{display:flex;gap:18px;margin-bottom:22px;align-items:flex-start;position:relative}
.m .a{flex:none;width:80px;height:80px;border-radius:50%;color:#fff;font-weight:800;font-size:36px;display:flex;align-items:center;justify-content:center}
.m .n{font-size:28px;font-weight:600;color:#7A6E92;margin-bottom:4px}
.m .b{background:#fff;border-radius:6px 30px 30px 30px;padding:14px 28px 20px;font-size:38px;font-weight:500;line-height:1.3;max-width:700px;box-shadow:0 3px 8px rgba(40,20,80,.08)}
.m .st{position:absolute;right:6px;top:30px}
.m.done .b{background:#E7F8EE}
/* เส้นแบ่ง */
.rule{position:absolute;left:60px;width:960px;top:280px;height:960px;background:#fff;border-radius:40px;color:#1E1433;box-shadow:0 26px 70px rgba(0,0,0,.5);overflow:hidden}
.rule .hd{position:absolute;left:0;width:960px;top:36px;text-align:center;font-weight:800;font-size:46px;color:#3B2A5C}
.col{position:absolute;top:150px;width:430px}
.col.l{left:30px}.col.r{left:500px}
.ch2{border-radius:26px;padding:14px 0 20px;text-align:center;font-weight:800;font-size:40px;color:#fff;margin-bottom:26px}
.l .ch2{background:#16A34A}.r .ch2{background:#F08A00}
.it{background:#F4F1FA;border-radius:22px;padding:26px 26px 34px;font-size:40px;font-weight:600;line-height:1.3;margin-bottom:20px}
.l .it{border-left:10px solid #22C55E}.r .it{border-left:10px solid #F8A808}
.ln{position:absolute;left:477px;top:140px;width:6px;height:670px;border-radius:3px;background:#CFC6DE;transform-origin:50% 0}
.lnt{position:absolute;left:0;width:960px;top:850px;text-align:center}
.lnt span{display:inline-block;background:#F8A808;color:#14082E;font-weight:800;font-size:40px;border-radius:30px;padding:6px 30px 12px}
"""


def hook():
    """เฟรม 0 ภาพครบ: 7 วันขึ้นอยู่แล้ว แล้วขีดทีละวัน (ผู้บริหารหายไป 1 อาทิตย์)"""
    days = ["จ", "อ", "พ", "พฤ", "ศ", "ส", "อา"]
    html = '<div class="g"><div class="days">' + "".join(
        f'<div class="day" id="d{k}">{t}<div class="x">{XMARK.format(s=84)}</div></div>' for k, t in enumerate(days)) + '</div></div>'
    J = []
    for k in range(7):
        t = round(0.35 + 0.27 * k, 2)
        J.append(f'tl.set("#d{k} .x",{{opacity:0}},0);')
        J.append(f'tl.set("#d{k}",{{attr:{{class:"day off"}}}},{t});')
        J.append(f'tl.fromTo("#d{k} .x",{{scale:1.8,opacity:0}},{{scale:1,opacity:1,duration:0.14,ease:"power2.in",immediateRender:false}},{t});')
    J.append('tl.to("#gh .days",{opacity:0,duration:0.25},4.3);')
    return {"id": "gh", "start": 0.0, "end": 4.62, "html": html, "js": J}


def bottleneck(t0, t1):
    """ทีม 5 คนส่งเรื่องลงกรวย ไปกองรอที่ 'คุณ' ตรงคอขวด"""
    xs = [180, 360, 540, 720, 900]
    av = "".join(f'<div class="av">{PERSON.format(s=78)}</div>' for _ in xs)
    fun = ('<svg class="fun" width="1080" height="1920"><path d="M120,450 L960,450 L612,875 L612,935 L468,935 L468,875 Z" '
           'fill="rgba(255,255,255,.07)" stroke="#fff" stroke-width="7" stroke-linejoin="round" id="fp"/></svg>')
    slots = [(540, 818), (450, 718), (630, 718), (360, 618), (540, 618), (720, 618)]
    labels = ["อนุมัติงบ", "ตอบลูกค้า", "เลื่อนส่ง", "รับคนเพิ่ม", "ปรับแผน", "ลดราคา"]
    tks = "".join(f'<div class="tk" id="tk{k}" style="left:{x}px;top:{y}px">{labels[k]}</div>' for k, (x, y) in enumerate(slots))
    html = (f'<div class="g"><div class="scene"></div><div class="team">{av}</div>{fun}'
            f'<div class="you">คุณ</div>{tks}</div>')
    J = []
    step = (t1 - t0 - 0.6) / len(slots)
    for k, (x, y) in enumerate(slots):
        t = round(t0 + 0.15 + step * k, 2)
        sx = xs[k % 5]
        J.append(f'tl.set("#tk{k}",{{opacity:0}},0);')
        J.append(f'tl.fromTo("#tk{k}",{{x:{sx - x},y:{360 - y},opacity:1,scale:0.7}},{{x:0,y:0,scale:1,duration:0.32,ease:"power2.in",immediateRender:false}},{t});')
    J.append(f'tl.to("#gb .you",{{scale:1.12,duration:0.18,yoyo:true,repeat:7,ease:"sine.inOut"}},{t0 + 0.4:.2f});')
    J.append(f'tl.to("#gb .you",{{backgroundColor:"#FF3B3B",color:"#fff",duration:0.3}},{t1 - 1.0:.2f});')
    J.append(f'tl.to("#fp",{{attr:{{stroke:"#FF3B3B"}},duration:0.3}},{t1 - 1.0:.2f});')
    return {"id": "gb", "start": t0, "end": t1, "html": html}, J


MSGS = [("ม", "#E1306C", "มายด์", "พี่คะ ลูกค้าขอเลื่อนส่งงาน รับได้ไหมคะ"),
        ("บ", "#0EA5E9", "บอส", "พี่ครับ ปกนี้ใช้แบบไหนดีครับ"),
        ("จ", "#F08A00", "เจ", "ซัพพลายเออร์ไม่ตอบ ทำไงดีครับพี่"),
        ("ฝ", "#16A34A", "ฝน", "รอพี่ตัดสินใจก่อนนะคะ"),
        ("น", "#6F31FA", "นัท", "อันนี้อนุมัติได้เลยไหมครับพี่")]


def chat_html(cid, header_right):
    ms = "".join(f'<div class="m" id="{cid}m{k}"><div class="a" style="background:{c}">{a}</div><div><div class="n">{n}</div>'
                 f'<div class="b">{t}</div></div><div class="st">{CHECK.format(s=64)}</div></div>' for k, (a, c, n, t) in enumerate(MSGS))
    return (f'<div class="g"><div class="chat"><div class="chh"><div class="gi">{PERSON.format(s=46)}</div>แชททีมงาน{header_right}</div>'
            f'<div class="msgs">{ms}</div></div></div>')


def chat_ask(t0, t1, times):
    """ลูกน้องทักมาถามทีละคน ป้ายแดงนับเพิ่ม"""
    html = chat_html("c", '<div class="bd" id="cbd">' + "".join(f'<i id="cbn{k}" style="font-style:normal;position:absolute">{k + 1}</i>' for k in range(len(times))) + '</div>')
    J = ['tl.set("#gc .st",{opacity:0},0);', 'tl.set("#cbd",{opacity:0},0);']
    for k, t in enumerate(times):
        J.append(f'tl.set("#cm{k}",{{opacity:0}},0);')
        J.append(f'tl.fromTo("#cm{k}",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.22,ease:"power2.out",immediateRender:false}},{t:.2f});')
        J.append(f'tl.set("#cbn{k}",{{opacity:0}},0);')
        J.append(f'tl.set("#cbd",{{opacity:1}},{t:.2f});')
        J.append(f'tl.set("#cbn{k}",{{opacity:1}},{t:.2f});')
        if k: J.append(f'tl.set("#cbn{k - 1}",{{opacity:0}},{t:.2f});')
    J.append(f'tl.fromTo("#cbd",{{scale:1}},{{scale:1.25,duration:0.12,yoyo:true,repeat:3,immediateRender:false}},{times[-1]:.2f});')
    return {"id": "gc", "start": t0, "end": t1, "html": html}, J


def chat_done(t0, t1, times, t_ok):
    """แชทเดิม แต่ทีมจัดการเองได้แล้ว ติ๊กเขียวทีละเรื่อง แล้วหัวแชทขึ้น 'ไม่มีงานค้าง'"""
    html = chat_html("e", '<div class="ok" id="eok">ไม่มีงานค้าง</div>')
    J = ['tl.set("#gd .st",{opacity:0},0);', 'tl.set("#eok",{opacity:0},0);']
    for k, t in enumerate(times):
        J.append(f'tl.set("#em{k}",{{attr:{{class:"m done"}}}},{t:.2f});')
        J.append(f'tl.fromTo("#em{k} .st",{{scale:1.8,opacity:0}},{{scale:1,opacity:1,duration:0.16,ease:"power2.in",immediateRender:false}},{t:.2f});')
    J.append(f'tl.fromTo("#eok",{{x:30,opacity:0}},{{x:0,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t_ok:.2f});')
    return {"id": "gd", "start": t0, "end": t1, "html": html}, J


def rule(t0, t1, t_left, t_right, t_glow, chip="เส้นนี้เส้นเดียว"):
    """ตกลงกันตั้งแต่แรก: ซ้าย ตัดสินใจเองได้เลย / ขวา ต้องถามก่อน / เส้นกลางสว่างตอน 'แค่เส้นนี้เส้นเดียว'"""
    L = ["ตอบคำถามลูกค้าทั่วไป", "เลือกวิธีทำงานเอง", "แก้ปัญหาหน้างาน"]
    R = ["ใช้งบเกินแผน", "ลูกค้ารายใหญ่", "เปลี่ยนเป้าของทีม"]
    col = lambda cls, h, items, p: (f'<div class="col {cls}"><div class="ch2" id="{p}h">{h}</div>' +
                                    "".join(f'<div class="it" id="{p}{k}">{t}</div>' for k, t in enumerate(items)) + '</div>')
    html = (f'<div class="g"><div class="scene"></div><div class="rule"><div class="hd">ตกลงกันตั้งแต่แรก</div>'
            f'<div class="ln" id="rln"></div>{col("l", "ตัดสินใจเองได้เลย", L, "rl")}{col("r", "ต้องถามก่อน", R, "rr")}'
            f'<div class="lnt" id="rlt"><span>{chip}</span></div></div></div>')
    J = ['tl.set("#rlt",{opacity:0},0);']
    J.append(f'tl.fromTo("#gl .rule",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.28,ease:"power2.out",immediateRender:false}},{t0 + 0.02:.2f});')
    J.append(f'tl.fromTo("#rln",{{scaleY:0}},{{scaleY:1,duration:0.6,ease:"power1.inOut",immediateRender:false}},{t0 + 0.3:.2f});')
    for p, t in (("rl", t_left), ("rr", t_right)):
        for k, sel in enumerate([f"#{p}h", f"#{p}0", f"#{p}1", f"#{p}2"]):
            J.append(f'tl.set("{sel}",{{opacity:0}},0);')
            J.append(f'tl.fromTo("{sel}",{{x:{-40 if p == "rl" else 40},opacity:0}},{{x:0,opacity:1,duration:0.22,ease:"power2.out",immediateRender:false}},{t + 0.22 * k:.2f});')
    J.append(f'tl.to("#rln",{{backgroundColor:"#F8A808",width:12,x:-3,boxShadow:"0 0 30px 8px rgba(248,168,8,.75)",duration:0.25}},{t_glow:.2f});')
    J.append(f'tl.fromTo("#rlt",{{y:20,opacity:0}},{{y:0,opacity:1,duration:0.25,immediateRender:false}},{t_glow:.2f});')
    return {"id": "gl", "start": t0, "end": t1, "html": html}, J


# ---------- ร่าง 4: ฉากเพิ่มให้ช่วงคนพูดนิ่งๆ ----------
CSS += """
.cal{position:absolute;left:60px;width:960px;top:270px;background:#fff;border-radius:40px;color:#1E1433;box-shadow:0 26px 70px rgba(0,0,0,.5);padding:30px 0 36px;transform-origin:50% 0}
.cal .ct{display:flex;align-items:center;justify-content:space-between;padding:0 40px 24px;font-weight:800;font-size:44px;color:#3B2A5C}
.cal .lv{font-size:32px;font-weight:700;color:#fff;background:#FF3B3B;border-radius:26px;padding:4px 24px 10px}
.cal .row{display:flex;justify-content:center;gap:12px}
.cal .day{box-shadow:none;background:#F1ECFA;color:#3B2A5C}
.cal .day.off{background:#E9E4F1;color:#B3A9C6}
.toasts{position:absolute;left:60px;width:960px;top:640px}
.ts{display:flex;align-items:center;gap:20px;background:rgba(255,255,255,.96);border-radius:28px;padding:16px 26px 20px;margin-bottom:14px;color:#1E1433;box-shadow:0 10px 26px rgba(0,0,0,.35)}
.ts .a{flex:none;width:64px;height:64px;border-radius:50%;color:#fff;font-weight:800;font-size:30px;display:flex;align-items:center;justify-content:center}
.ts .tx{font-size:34px;font-weight:600;line-height:1.25}
.ts .tx b{color:#E5484D;font-weight:800}
.mem{position:absolute;left:0;width:1080px;top:300px;display:flex;justify-content:center;gap:16px}
.mc{width:196px;height:290px;border-radius:30px;background:rgba(255,255,255,.95);color:#1E1433;display:flex;flex-direction:column;align-items:center;padding-top:22px;box-shadow:0 12px 28px rgba(0,0,0,.4)}
.mc .a{width:124px;height:124px;border-radius:50%;color:#fff;font-weight:800;font-size:44px;display:flex;align-items:center;justify-content:center}
.mc .nm{font-size:38px;font-weight:700;margin-top:8px}
.mc .gd{margin-top:8px;font-size:32px;font-weight:700;color:#fff;background:#16A34A;border-radius:20px;padding:0 16px 5px}
.wt{position:absolute;width:150px;height:52px;margin-left:-75px;border-radius:26px;background:#F8A808;color:#14082E;font-weight:800;font-size:27px;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px rgba(0,0,0,.35)}
.you2{position:absolute;left:440px;top:800px;width:200px;height:200px;border-radius:50%;background:#F8A808;color:#14082E;font-weight:900;font-size:64px;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 10px rgba(248,168,8,.22)}
.you2 .cn{position:absolute;right:-10px;top:-10px;width:76px;height:76px;border-radius:50%;background:#FF3B3B;color:#fff;font-size:44px;display:flex;align-items:center;justify-content:center}
.qrow{position:absolute;left:0;width:1080px;top:690px;display:flex;justify-content:center;gap:40px}
.qa{position:relative;width:132px;height:132px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:5px solid rgba(255,255,255,.7)}
.qa .q{position:absolute;right:-18px;top:-22px;width:62px;height:62px;border-radius:50%;background:#fff;color:#6F31FA;font-weight:900;font-size:42px;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px rgba(0,0,0,.35)}
"""
DAYS = ["จ", "อ", "พ", "พฤ", "ศ", "ส", "อา"]
TEAM = [("ม", "มายด์", "#E5484D"), ("บ", "บอส", "#3E7BFA"), ("จ", "เจ", "#F08A00"), ("ฝ", "ฝน", "#16A34A"), ("น", "นัท", "#8B5CF6")]


def _cal(pid, title, t_cross, step):
    html = (f'<div class="cal" id="{pid}c"><div class="ct"><span>{title}</span><span class="lv">คุณลา</span></div><div class="row">' +
            "".join(f'<div class="day" id="{pid}d{k}">{t}<div class="x">{XMARK.format(s=84)}</div></div>' for k, t in enumerate(DAYS)) + '</div></div>')
    J = []
    for k in range(7):
        t = round(t_cross + step * k, 2)
        J.append(f'tl.set("#{pid}d{k} .x",{{opacity:0}},0);')
        J.append(f'tl.set("#{pid}d{k}",{{attr:{{class:"day off"}}}},{t});')
        J.append(f'tl.fromTo("#{pid}d{k} .x",{{scale:1.8,opacity:0}},{{scale:1,opacity:1,duration:0.14,ease:"power2.in",immediateRender:false}},{t});')
    return html, J


def hook2(t1, toast_t):
    """เฟรม 0 ภาพเต็ม: ปฏิทินสัปดาห์นี้ (คุณลา) ขีดทีละวัน แล้วแจ้งเตือนลูกทีมเด้งต่อคิว 'รอหัวหน้า'"""
    cal, J = _cal("h", "สัปดาห์นี้", 0.35, 0.27)
    T = [("ม", "#E5484D", "มายด์: งบโปรเจกต์ <b>รอพี่อนุมัติ</b>ค่ะ"), ("บ", "#3E7BFA", "บอส: ลูกค้าถามส่วนลด <b>ตอบไงดี</b>ครับ"),
         ("จ", "#F08A00", "เจ: งานค้าง <b>12 เรื่อง</b> รอหัวหน้า")]
    ts = '<div class="toasts">' + "".join(f'<div class="ts" id="ht{k}"><div class="a" style="background:{c}">{a}</div><div class="tx">{x}</div></div>'
                                          for k, (a, c, x) in enumerate(T)) + '</div>'
    html = f'<div class="g"><div class="scene"></div>{cal}{ts}</div>'
    J.append(f'tl.fromTo("#hc",{{scale:1}},{{scale:1.03,duration:{t1:.2f},ease:"none",immediateRender:false}},0);')
    for k, t in enumerate(toast_t):
        J.append(f'tl.set("#ht{k}",{{opacity:0}},0);')
        J.append(f'tl.fromTo("#ht{k}",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.22,ease:"power2.out",immediateRender:false}},{t:.2f});')
    return {"id": "gh", "start": 0.0, "end": t1, "html": html, "js": J}


def team(t0, t1, t_good, t_wait, t_you):
    """ทีมเก่งครบ (ป้ายเขียว) แต่ทุกการตัดสินใจต้องผ่านคุณ: เส้นจากทุกคนวิ่งเข้าวง 'คุณ' แล้ววงแดงขึ้นเลข 5"""
    xs = [540 + (k - 2) * 208 for k in range(5)]
    cards = '<div class="mem">' + "".join(f'<div class="mc" id="tm{k}"><div class="a" style="background:{c}">{a}</div><div class="nm">{n}</div>'
                                          f'<div class="gd" id="tg{k}">เก่ง ✓</div></div>' for k, (a, n, c) in enumerate(TEAM)) + '</div>'
    lines = '<svg class="fun" width="1080" height="1920">' + "".join(
        f'<path id="tln{k}" d="M{x},600 L540,880" stroke="#F8A808" stroke-width="10" stroke-linecap="round" fill="none" stroke-dasharray="600" stroke-dashoffset="600"/>'
        for k, x in enumerate(xs)) + '</svg>'
    you = '<div class="you2" id="tyo">คุณ<div class="cn" id="tcn">5</div></div>'
    html = f'<div class="g"><div class="scene"></div>{lines}{cards}{you}</div>'
    J = [f'tl.fromTo("#gt .mem",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t0 + 0.02:.2f});',
         'tl.set("#tcn",{opacity:0},0);', 'tl.set("#tyo",{opacity:0},0);',
         f'tl.fromTo("#tyo",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t_wait:.2f});']
    for k in range(5):
        J.append(f'tl.set("#tg{k}",{{opacity:0}},0);')
        J.append(f'tl.fromTo("#tg{k}",{{scale:0.7,opacity:0}},{{scale:1,opacity:1,duration:0.18,immediateRender:false}},{t_good + 0.12 * k:.2f});')
        J.append(f'tl.to("#tln{k}",{{attr:{{"stroke-dashoffset":0}},duration:0.4,ease:"power1.inOut"}},{t_wait + 0.15 + 0.1 * k:.2f});')
    J.append(f'tl.fromTo("#tcn",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.2,immediateRender:false}},{t_you:.2f});')
    J.append(f'tl.to("#tyo",{{backgroundColor:"#FF3B3B",color:"#fff",boxShadow:"0 0 50px 16px rgba(255,59,59,.55)",duration:0.3}},{t_you:.2f});')
    J.append(f'tl.to("#gt .fun path",{{attr:{{stroke:"#FF3B3B"}},duration:0.3}},{t_you:.2f});')
    return {"id": "gt", "start": t0, "end": t1, "html": html}, J


def nextweek(t0, t1, t_q):
    """ปิดท้ายวนกลับฮุค: ปฏิทินอาทิตย์หน้า (คุณลา) + ลูกทีม 5 คน มีเครื่องหมายคำถามขึ้นทีละคน"""
    cal, J = _cal("n", "อาทิตย์หน้า", t0 + 0.25, 0.12)
    row = '<div class="qrow">' + "".join(f'<div class="qa" style="background:{c}">{PERSON.format(s=80)}<div class="q" id="nq{k}">?</div></div>'
                                         for k, (a, n, c) in enumerate(TEAM)) + '</div>'
    html = f'<div class="g"><div class="scene"></div>{cal}{row}</div>'
    J.append(f'tl.fromTo("#nc",{{y:50,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t0 + 0.02:.2f});')
    J.append(f'tl.fromTo("#gn .qrow",{{y:50,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t0 + 0.1:.2f});')
    for k in range(5):
        J.append(f'tl.set("#nq{k}",{{opacity:0}},0);')
        J.append(f'tl.fromTo("#nq{k}",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.18,immediateRender:false}},{t_q + 0.15 * k:.2f});')
    return {"id": "gn", "start": t0, "end": t1, "html": html}, J


# ---------- ร่าง 6: เล่าด้วยภาพคอขวดเรื่องเดียวตั้งแต่ต้นจนจบ ----------
CSS += """
.sb.red{color:#FF4B4B}
.warn{position:absolute;inset:0;box-shadow:inset 0 0 140px 40px rgba(255,40,40,.75)}
.wtri{position:absolute;left:440px;top:840px;width:200px;height:200px}
.wpill{position:absolute;left:640px;top:915px;height:70px;border-radius:35px;background:#FF3B3B;color:#fff;font-weight:800;font-size:38px;padding:0 30px 6px;display:flex;align-items:center;white-space:nowrap;box-shadow:0 8px 20px rgba(0,0,0,.4)}
.wpill.ok{background:#16A34A}
"""
FSLOTS = [(540, 818), (450, 718), (630, 718), (360, 618), (540, 618), (720, 618)]
FLAB = ["อนุมัติงบ", "ตอบลูกค้า", "เลื่อนส่ง", "รับคนเพิ่ม", "ปรับแผน", "ลดราคา"]
NARROW = "M120,450 L960,450 L612,875 L612,935 L468,935 L468,875 Z"
WIDE = "M120,450 L960,450 L900,875 L900,935 L180,935 L180,875 Z"


def _funnel(p, pill):
    xs = [180, 360, 540, 720, 900]
    av = "".join(f'<div class="av">{PERSON.format(s=78)}</div>' for _ in xs)
    fun = (f'<svg class="fun" width="1080" height="1920"><path d="{NARROW}" fill="rgba(255,255,255,.07)" stroke="#fff" stroke-width="7" '
           f'stroke-linejoin="round" id="{p}fp"/></svg>')
    tks = "".join(f'<div class="tk" id="{p}tk{k}" style="left:{x}px;top:{y}px">{FLAB[k]}</div>' for k, (x, y) in enumerate(FSLOTS))
    html = (f'<div class="g"><div class="scene"></div><div class="team">{av}</div>{fun}{tks}'
            f'<div class="you" id="{p}yo">คุณ</div><div class="wpill" id="{p}pl">{pill}</div></div>')
    return html, xs


def jam(t0, t1, t_you, t_jam):
    """ทีมส่งเรื่องลงกรวยไม่หยุด ทุกเรื่องต้องลอดคอขวด 'คุณ' -> กองติด กรวย/คุณกลายเป็นสีแดง ป้าย 'รอคุณ 6 เรื่อง'"""
    html, xs = _funnel("j", "รอคุณ 6 เรื่อง")
    J = [f'tl.fromTo("#gj .team",{{y:-40,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t0 + 0.02:.2f});',
         'tl.set("#jpl",{opacity:0},0);']
    step = (t_jam - t0 - 0.5) / len(FSLOTS)
    for k, (x, y) in enumerate(FSLOTS):
        t = round(t0 + 0.3 + step * k, 2)
        J.append(f'tl.set("#jtk{k}",{{opacity:0}},0);')
        J.append(f'tl.fromTo("#jtk{k}",{{x:{xs[k % 5] - x},y:{360 - y},opacity:1,scale:0.7}},{{x:0,y:0,scale:1,duration:0.35,ease:"power2.in",immediateRender:false}},{t});')
    J.append(f'tl.to("#jyo",{{scale:1.15,duration:0.18,yoyo:true,repeat:3,ease:"sine.inOut"}},{t_you:.2f});')
    J.append(f'tl.to("#jyo",{{backgroundColor:"#FF3B3B",color:"#fff",duration:0.3}},{t_jam:.2f});')
    J.append(f'tl.to("#jfp",{{attr:{{stroke:"#FF3B3B"}},duration:0.3}},{t_jam:.2f});')
    J.append(f'tl.fromTo("#jpl",{{x:-30,opacity:0}},{{x:0,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t_jam + 0.2:.2f});')
    J.append(f'tl.to("#gj .tk",{{x:"+=6",duration:0.06,yoyo:true,repeat:5}},{t_jam:.2f});')
    return {"id": "gj", "start": t0, "end": t1, "html": html}, J


def unjam(t0, t1, t_flow):
    """ภาพคอขวดเดิม (ติดอยู่) -> ตอน 'เดินต่อได้ทันที' คอกรวยกว้างขึ้น งานไหลออกหมด คุณเป็นสีเขียว ป้าย 'งานเดินต่อ'"""
    html, xs = _funnel("u", "รอคุณ 6 เรื่อง")
    html = html[:-6] + '<div class="wpill ok" id="uok" style="left:0;right:0;margin:auto;width:max-content;top:640px;font-size:52px;height:96px;border-radius:48px">งานเดินต่อ ✓</div></div>' 
    J = ['tl.set("#uyo",{backgroundColor:"#FF3B3B",color:"#fff"},0);', 'tl.set("#ufp",{attr:{stroke:"#FF3B3B"}},0);']
    J.append(f'tl.to("#ufp",{{attr:{{d:"{WIDE}",stroke:"#22C55E"}},duration:0.4,ease:"power2.out"}},{t_flow:.2f});')
    J.append(f'tl.to("#uyo",{{x:330,y:-20,scale:0.8,backgroundColor:"#22C55E",duration:0.4,ease:"power2.out"}},{t_flow:.2f});')
    J.append(f'tl.to("#upl",{{opacity:0,duration:0.15}},{t_flow:.2f});')
    J.append('tl.set("#uok",{opacity:0},0);')
    J.append(f'tl.fromTo("#uok",{{scale:0.7,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t_flow + 0.6:.2f});')
    for k in range(len(FSLOTS)):
        J.append(f'tl.to("#utk{k}",{{y:"+=260",opacity:0,duration:0.35,ease:"power1.in"}},{t_flow + 0.15 + 0.09 * k:.2f});')
    return {"id": "gu", "start": t0, "end": t1, "html": html}, J


def warn(t0, t1):
    """ทับภาพคนพูด (โปร่ง): ขอบแดงกะพริบ + ป้ายเตือนสามเหลี่ยม ตอน 'ถ้าคำตอบคือ ไม่ได้'"""
    tri = ('<svg class="wtri" viewBox="0 0 100 100"><path d="M50 6 L96 90 L4 90 Z" fill="#FF3B3B" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>'
           '<rect x="45" y="32" width="10" height="34" rx="5" fill="#fff"/><circle cx="50" cy="77" r="6" fill="#fff"/></svg>')
    html = f'<div class="g"><div class="warn" id="wv"></div>{tri}</div>'
    J = [f'tl.fromTo("#wv",{{opacity:0}},{{opacity:1,duration:0.18,yoyo:true,repeat:3,immediateRender:false}},{t0 + 0.4:.2f});',
         'tl.set("#gw .wtri",{opacity:0},0);',
         f'tl.fromTo("#gw .wtri",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.2,ease:"power2.in",immediateRender:false}},{t0 + 0.4:.2f});']
    return {"id": "gw", "start": t0, "end": t1, "html": html}, J
