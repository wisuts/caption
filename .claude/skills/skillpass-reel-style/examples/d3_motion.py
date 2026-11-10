"""ร่าง 3: ให้ทุกช่วงมีของขยับ (ผู้ใช้: "ทุกเฟรมมีการเคลื่อนไหว คนดูจะได้สนุก มีอะไรให้มอง")
ช่วงคนพูด = วิดเจ็ตเล็กใต้ซุปเปอร์ (y ~1318 เหนือซับ 1440), ช่วงเงียบหลัง "ต้องดัน A ใช่ไหม" = โพลให้คนดูเดา
บรีฟห้ามตัวหนังสือเด้ง/หมุน -> ใช้เลื่อน/เติมแถบ/ลอย/เรืองแสง แทน"""
import random

UP = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><path d="M12 3l8 9h-5v9H9v-9H4z" fill="#22C55E"/></svg>'
DOWNW = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><path d="M12 21l-8-9h5V3h6v9h5z" fill="#fff"/></svg>'
SHEET = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><rect x="3" y="2" width="18" height="20" rx="2.5" fill="#217346"/><path d="M7 7h10M7 11h10M7 15h10M12 7v12" stroke="#fff" stroke-width="1.6"/></svg>'
CHART = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><rect x="1" y="1" width="22" height="22" rx="5" fill="#6F31FA"/><path d="M6 18v-5M10 18V8M14 18v-7M18 18V6" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/></svg>'

CSS = """
.m3mw1{position:absolute;left:0;width:1080px;top:1318px;text-align:center}
.m3mp{display:inline-flex;align-items:center;gap:12px;padding:8px 32px 14px 24px;border-radius:44px;background:rgba(20,8,46,.82);
  font-family:Kanit;font-weight:800;font-size:50px;color:#fff;box-shadow:0 8px 22px rgba(0,0,0,.45);position:relative}
.m3coin{position:absolute;top:1328px;font-family:Kanit;font-weight:800;font-size:52px;color:#4ADE80;text-shadow:0 3px 10px rgba(0,0,0,.6)}
.m3reel{display:inline-block;height:60px;overflow:hidden;vertical-align:middle;font-family:Kanit;color:#F8A808;width:34px;text-align:center}
.m3reel div{line-height:60px}
.m3poll{position:absolute;left:130px;top:1040px;width:820px;padding:26px 34px 34px;border-radius:38px;background:rgba(20,8,46,.88);
  box-shadow:0 18px 50px rgba(0,0,0,.5);font-family:Kanit;color:#fff}
.m3poll .m3pt{font-weight:800;font-size:54px;text-align:center;margin-bottom:22px}
.m3poll .m3po{position:relative;height:92px;border-radius:46px;background:rgba(255,255,255,.16);margin-top:18px;overflow:hidden}
.m3poll .m3pf{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:46px}
.m3poll .m3pl{position:absolute;left:32px;top:0;line-height:86px;font-weight:700;font-size:44px}
.m3poll .m3ring{position:absolute;right:30px;top:26px}
.m3tapc{position:absolute;width:70px;height:70px;border-radius:50%;border:5px solid #fff;opacity:0}
.m3flo{position:absolute}
.m3uline{position:absolute;left:190px;top:1278px;width:700px;height:10px;border-radius:5px;background:#F8A808;transform-origin:0 50%;box-shadow:0 0 18px rgba(248,168,8,.8)}
.m3dot{position:absolute;border-radius:50%}
.m3inf{position:absolute;left:390px;top:745px}
.m3chp{position:absolute;top:1318px;display:flex;align-items:center;gap:10px;padding:8px 32px 14px;border-radius:44px;background:rgba(20,8,46,.82);
  font-family:Kanit;font-weight:800;font-size:52px;color:#fff;box-shadow:0 8px 22px rgba(0,0,0,.45)}
.m3arr{position:absolute;left:0;width:1080px;top:1300px;text-align:center}
"""


def _rise(id_, t, y=0):
    return f'tl.fromTo("#{id_}",{{y:{y + 30},opacity:0}},{{y:{y},opacity:1,duration:0.22,ease:"power2.out",immediateRender:false}},{t:.2f});'


def money(t0, t1, t_split, t_stop):
    """'ยอดขายโชว์แค่เงินที่เข้ามา' -> เงิน +฿ ลอยขึ้นต่อเนื่อง / 'แต่ละชิ้นเหลือเท่าไหร่' -> ตัวเลขหมุนแบบสล็อต แล้วจบที่ ???"""
    xs = [60, 860, 110, 820, 60, 860]
    coins = "".join(f'<div class="m3coin" id="cn{k}" style="left:{x}px">+฿</div>' for k, x in enumerate(xs))
    reels = ""
    for k in range(3):
        col = "".join(f"<div>{d}</div>" for d in "0123456789" * 2) + "<div>?</div>"
        reels += f'<span class="m3reel"><div id="rl{k}">{col}</div></span>'
    html = (f'<div class="g">{coins}<div class="m3mw1" id="mi"><span class="m3mp">{UP.format(s=60)}ยอดขาย</span></div>'
            f'<div class="m3mw1" id="mq"><span class="m3mp">เหลือจริง ฿ {reels}</span></div></div>')
    J = ['tl.set("#mq",{opacity:0},0);', _rise("mi", t0 + 0.05)]
    J.append(f'tl.to("#mi svg",{{y:-10,duration:0.3,yoyo:true,repeat:{int((t_split - t0) / 0.3)},ease:"sine.inOut"}},{t0:.2f});')
    for k in range(6):
        st = t0 + 0.15 + 0.33 * k
        n = max(0, int((t_split - 0.8 - st) / 0.95))
        J.append(f'tl.set("#cn{k}",{{opacity:0}},0);')
        dx = (490 if xs[k] < 540 else 560) - xs[k]
        J.append(f'tl.fromTo("#cn{k}",{{x:0,opacity:1}},{{x:{dx},opacity:0,duration:0.95,ease:"power1.in",repeat:{n},immediateRender:false}},{st:.2f});')
    J.append(f'tl.to("#mi",{{opacity:0,duration:0.15}},{t_split - 0.15:.2f});')
    J.append(_rise("mq", t_split))
    for k in range(3):
        st, en = t_split + 0.05 * k, t_stop + 0.12 * k
        J.append(f'tl.fromTo("#rl{k}",{{y:0}},{{y:-600,duration:0.42,ease:"none",repeat:{max(0, int((en - st) / 0.42) - 1)},immediateRender:false}},{st:.2f});')
        J.append(f'tl.set("#rl{k}",{{y:-1200}},{en:.2f});')
    return {"id": "gm1", "start": round(t0, 2), "end": round(t1, 2), "html": html}, J


def poll(t0, t1):
    """ช่วงเงียบให้คนดูเดา: โพล 'ฟังแล้ว ต้องดันตัวไหน?' แถบ A เติมเยอะ + วงนับถอยหลัง + นิ้วแตะ A"""
    R = 26
    C = 2 * 3.1416 * R
    ring = (f'<svg class="m3ring" width="64" height="64" viewBox="0 0 64 64"><circle cx="32" cy="32" r="{R}" stroke="rgba(255,255,255,.25)" stroke-width="7" fill="none"/>'
            f'<circle id="prg" cx="32" cy="32" r="{R}" stroke="#F8A808" stroke-width="7" fill="none" stroke-linecap="round" '
            f'stroke-dasharray="{C:.1f}" stroke-dashoffset="0" transform="rotate(-90 32 32)"/></svg>')
    html = (f'<div class="g"><div class="m3poll" id="pol">{ring}<div class="m3pt">ฟังแล้ว ต้องดันตัวไหน?</div>'
            f'<div class="m3po"><div class="m3pf" id="pfa" style="background:#F8A808"></div><div class="m3pl">A · ขาย 1 ล้าน</div></div>'
            f'<div class="m3po"><div class="m3pf" id="pfb" style="background:rgba(255,255,255,.45)"></div><div class="m3pl">B · ขาย 3 แสน</div></div>'
            f'<div class="m3tapc" id="tap" style="left:640px;top:138px"></div></div></div>')
    d = t1 - t0
    J = [f'tl.fromTo("#pol",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.2,ease:"power2.out",immediateRender:false}},{t0:.2f});',
         f'tl.fromTo("#prg",{{attr:{{"stroke-dashoffset":0}}}},{{attr:{{"stroke-dashoffset":{C:.1f}}},duration:{d - 0.1:.2f},ease:"none",immediateRender:false}},{t0 + 0.05:.2f});',
         f'tl.fromTo("#pfa",{{width:"0%"}},{{width:"78%",duration:{d * 0.75:.2f},ease:"power2.out",immediateRender:false}},{t0 + 0.12:.2f});',
         f'tl.fromTo("#pfb",{{width:"0%"}},{{width:"22%",duration:{d * 0.6:.2f},ease:"power2.out",immediateRender:false}},{t0 + 0.2:.2f});',
         f'tl.fromTo("#tap",{{scale:0.4,opacity:0.9}},{{scale:1.6,opacity:0,duration:0.5,ease:"power1.out",repeat:{max(0, int((d - 0.5) / 0.55))},repeatDelay:0.05,immediateRender:false}},{t0 + 0.35:.2f});']
    return {"id": "gpl", "start": round(t0, 2), "end": round(t1, 2), "html": html}, J


def spd(t0, t1):
    """'เรื่องแบบนี้อยู่ใน Skill Pass Data': เส้นส้มลากใต้ชื่อ + ไอคอนตาราง/กราฟลอยขึ้นลงสองข้าง"""
    html = (f'<div class="g"><div class="m3uline" id="ul"></div>'
            f'<div class="m3flo" id="fl0" style="left:150px;top:1010px">{SHEET.format(s=110)}</div>'
            f'<div class="m3flo" id="fl1" style="left:820px;top:1000px">{CHART.format(s=110)}</div></div>')
    n = int((t1 - t0) / 0.5)
    J = [f'tl.fromTo("#ul",{{scaleX:0}},{{scaleX:1,duration:0.45,ease:"power2.out",immediateRender:false}},{t0 + 0.9:.2f});',
         f'tl.set("#ul",{{scaleX:0}},0);',
         f'tl.to("#ul",{{opacity:0.55,duration:0.3,yoyo:true,repeat:3,ease:"sine.inOut"}},{t0 + 1.4:.2f});']
    for k in range(2):
        J.append(f'tl.fromTo("#fl{k}",{{y:50,opacity:0,rotation:{-8 if k == 0 else 8}}},{{y:0,opacity:1,rotation:0,duration:0.3,ease:"power2.out",immediateRender:false}},{t0 + 0.1 + 0.15 * k:.2f});')
        J.append(f'tl.to("#fl{k}",{{y:-22,duration:0.5,yoyo:true,repeat:{n},ease:"sine.inOut"}},{t0 + 0.45 + 0.25 * k:.2f});')
    return {"id": "gsp", "start": round(t0, 2), "end": round(t1, 2), "html": html}, J


def card_fx(t0, t1, t_inf_out):
    """การ์ดราคา: จุดแสงลอยช้าๆ ทั้งการ์ด + สัญลักษณ์ ∞ วาดเส้นตอน 'เรียนไม่จำกัดทั้งปี'"""
    rnd = random.Random(7)
    dots, J = "", []
    for k in range(16):
        x, y, s = rnd.randint(40, 1000), rnd.randint(260, 1500), rnd.choice([10, 14, 18, 24])
        col = rnd.choice(["#F8A808", "#D8B8F8", "#FF5FA2", "#ffffff"])
        dots += f'<div class="m3dot" id="dt{k}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;background:{col};opacity:.0;filter:blur(1px)"></div>'
        dur = rnd.uniform(1.4, 2.4)
        J.append(f'tl.fromTo("#dt{k}",{{opacity:0,y:0}},{{opacity:{rnd.uniform(0.35, 0.7):.2f},y:{-rnd.randint(60, 140)},duration:{dur:.2f},yoyo:true,repeat:{int((t1 - t0) / dur)},ease:"sine.inOut",immediateRender:false}},{t0 + rnd.uniform(0, 0.6):.2f});')
    path = "M150 60 C150 10 80 10 80 60 C80 110 150 110 150 60 C150 10 220 10 220 60 C220 110 150 110 150 60 Z"
    inf = (f'<svg class="m3inf" id="m3inf" width="300" height="130" viewBox="0 0 300 130"><path id="infp" d="{path}" transform="translate(0,5)" '
           f'stroke="#F8A808" stroke-width="12" fill="none" stroke-linecap="round" stroke-dasharray="560" stroke-dashoffset="560" '
           f'style="filter:drop-shadow(0 0 10px rgba(248,168,8,.8))"/></svg>')
    if t_inf_out is None:
        return {"id": "gcf", "start": round(t0, 2), "end": round(t1, 2), "z": 1, "html": f'<div class="g">{dots}</div>'}, J
    J += [f'tl.fromTo("#infp",{{attr:{{"stroke-dashoffset":560}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.9,ease:"power1.inOut",immediateRender:false}},{t0 + 0.4:.2f});',
          f'tl.to("#infp",{{attr:{{"stroke-dashoffset":-560}},duration:0.9,ease:"power1.inOut"}},{t0 + 1.4:.2f});',
          f'tl.to("#inf",{{opacity:0,duration:0.15}},{t_inf_out:.2f});']
    return {"id": "gcf", "start": round(t0, 2), "end": round(t1, 2), "z": 1, "html": f'<div class="g">{dots}{inf}</div>'}, J


def closing(t0, t1, t_sell, t_profit, t_link):
    """'เดือนหน้าคุณจะดันตัวที่ขายดี หรือดันตัวที่ทำกำไร': ป้ายขายดี/กำไร สลับเรืองตามคำพูด -> 'กดลิงก์ใต้คลิป' ลูกศรชี้ลงขยับ"""
    html = (f'<div class="g"><div class="m3chp" id="ch0" style="left:150px">ขายดี</div><div class="m3chp" id="ch1" style="right:150px">กำไร</div>'
            f'<div class="m3arr" id="arw">{DOWNW.format(s=96)}</div></div>')
    J = ['tl.set("#arw",{opacity:0},0);', _rise("ch0", t0 + 0.1), _rise("ch1", t0 + 0.25)]
    # ก่อนพูดถึง: แสงวิ่งสลับซ้ายขวาเหมือนลังเลเลือก
    n = max(1, int((t_sell - t0 - 0.4) / 0.4))
    J.append(f'tl.to("#ch0",{{boxShadow:"0 0 0 5px #F8A808",duration:0.2,yoyo:true,repeat:{n},ease:"none"}},{t0 + 0.4:.2f});')
    J.append(f'tl.to("#ch1",{{boxShadow:"0 0 0 5px #F8A808",duration:0.2,yoyo:true,repeat:{n},ease:"none"}},{t0 + 0.6:.2f});')
    J.append(f'tl.to("#ch0",{{backgroundColor:"#F8A808",color:"#14082E",boxShadow:"0 0 30px 6px rgba(248,168,8,.7)",duration:0.2}},{t_sell:.2f});')
    J.append(f'tl.to("#ch0",{{backgroundColor:"rgba(20,8,46,.82)",color:"#fff",boxShadow:"0 8px 22px rgba(0,0,0,.45)",duration:0.2}},{t_profit:.2f});')
    J.append(f'tl.to("#ch1",{{backgroundColor:"#16A34A",boxShadow:"0 0 30px 6px rgba(22,163,74,.7)",duration:0.2}},{t_profit:.2f});')
    J.append(f'tl.to("#ch0,#ch1",{{opacity:0,duration:0.15}},{t_link - 0.1:.2f});')
    J.append(f'tl.fromTo("#arw",{{y:-20,opacity:0}},{{y:0,opacity:1,duration:0.2,immediateRender:false}},{t_link:.2f});')
    J.append(f'tl.to("#arw",{{y:22,duration:0.3,yoyo:true,repeat:{int((t1 - t_link) / 0.3)},ease:"sine.inOut"}},{t_link + 0.2:.2f});')
    return {"id": "gcl", "start": round(t0, 2), "end": round(t1, 2), "html": html}, J


def money2(t0, t1, t_stop):
    """ร่าง 4: ป้าย 'ยอดขาย' กับ 'เหลือจริง ฿ ???' ขึ้นคู่กันตั้งแต่จบฮุค เงินไหลเข้าฝั่งยอดขาย ตัวเลขฝั่งเหลือจริงหมุนจนหยุดที่ ??? แล้วเต้นค้างไว้"""
    ys = [1300, 1350, 1325, 1300, 1350, 1325]
    coins = "".join(f'<div class="m3coin" id="cn{k}" style="left:-60px;top:{y}px">+฿</div>' for k, y in enumerate(ys))
    reels = ""
    for k in range(3):
        col = "".join(f"<div>{d}</div>" for d in "0123456789" * 2) + "<div>?</div>"
        reels += f'<span class="m3reel"><div id="rl{k}">{col}</div></span>'
    html = (f'<div class="g">{coins}<div class="m3mw1"><span style="display:inline-flex;gap:26px">'
            f'<span class="m3mp" id="mi">{UP.format(s=60)}ยอดขาย</span>'
            f'<span class="m3mp" id="mq" style="outline:4px solid rgba(248,168,8,0)">เหลือจริง ฿ {reels}</span></span></div></div>')
    J = [_rise("mi", t0 + 0.02), _rise("mq", t0 + 0.18)]
    J.append(f'tl.to("#mi svg",{{y:-10,duration:0.3,yoyo:true,repeat:{int((t1 - t0) / 0.3) - 1},ease:"sine.inOut"}},{t0:.2f});')
    for k in range(6):
        st = t0 + 0.2 + 0.3 * k
        n = max(0, int((t1 - 0.6 - st) / 0.9))
        J.append(f'tl.set("#cn{k}",{{opacity:0}},0);')
        J.append(f'tl.fromTo("#cn{k}",{{x:0,opacity:1}},{{x:300,opacity:0,duration:0.9,ease:"power1.in",repeat:{n},immediateRender:false}},{st:.2f});')
    for k in range(3):
        st, en = t0 + 0.25 + 0.05 * k, t_stop + 0.12 * k
        J.append(f'tl.fromTo("#rl{k}",{{y:0}},{{y:-600,duration:0.42,ease:"none",repeat:{max(0, int((en - st) / 0.42) - 1)},immediateRender:false}},{st:.2f});')
        J.append(f'tl.set("#rl{k}",{{y:-1200}},{en:.2f});')
    tp = t_stop + 0.3
    J.append(f'tl.to("#mq",{{outlineColor:"rgba(248,168,8,1)",duration:0.2}},{tp:.2f});')
    J.append(f'tl.to("#mq",{{scale:1.08,duration:0.3,yoyo:true,repeat:{max(1, int((t1 - tp) / 0.3) - 1)},ease:"sine.inOut"}},{tp:.2f});')
    return {"id": "gm1", "start": round(t0, 2), "end": round(t1, 2), "html": html}, J
