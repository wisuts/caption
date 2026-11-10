"""ฉากขยี้ความกลัว (แบบ ข): ไม่มีจริง / งาน 3 กล่องล็อก 2 / จำลอง 3 ขั้น / ตัดบัตร 3 รอบ"""

CHECK = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><circle cx="12" cy="12" r="11" fill="#22C55E"/><path d="M6.5 12.5l3.5 3.5 7.5-8" stroke="#fff" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
LOCK = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><circle cx="12" cy="12" r="11.5" fill="#FF3B3B"/><rect x="7" y="11" width="10" height="7.5" rx="1.6" fill="#fff"/><path d="M9 11V8.8a3 3 0 0 1 6 0V11" stroke="#fff" stroke-width="2" fill="none"/></svg>'

CSS = """
.hk{position:absolute;inset:0;font-family:Kanit}
.hkv{position:absolute;inset:0;background:radial-gradient(ellipse 85% 75% at 50% 42%,rgba(255,0,0,0) 62%,rgba(220,0,30,.8) 100%)}
.hkt{position:absolute;left:0;width:1080px;top:1180px;transform:translateY(-50%);text-align:center;color:#fff;
  text-shadow:0 6px 14px rgba(0,0,0,.6);-webkit-text-stroke:5px rgba(10,6,25,.85);paint-order:stroke fill}
.hkt .s{font-weight:700;font-size:56px;display:flex;align-items:center;justify-content:center;gap:14px}
.hkt .b{font-weight:900;font-size:128px;line-height:1.1;color:#F8A808;display:inline-block}
.bn{position:absolute;width:170px;height:84px;border-radius:10px;background:linear-gradient(135deg,#F06C7A,#C8323F);border:4px solid #FFE0E4;
  box-shadow:0 8px 18px rgba(0,0,0,.35);color:#FFE6EA;font-weight:900;font-size:44px;display:flex;align-items:center;justify-content:center}

.g{position:absolute;inset:0;font-family:Kanit;color:#fff}
.stamp{position:absolute;left:0;width:1080px;top:1060px;text-align:center}
.stamp span{display:inline-block;font-weight:900;font-size:176px;line-height:1.05;color:#FF3B3B;border:12px solid #FF3B3B;border-radius:28px;
  padding:0 46px 22px;background:rgba(255,255,255,.92);transform:rotate(-7deg);box-shadow:0 18px 50px rgba(0,0,0,.45)}
.redv{position:absolute;inset:0;background:radial-gradient(ellipse 70% 60% at 50% 45%,rgba(255,0,0,0) 40%,rgba(200,0,20,.75) 100%)}
.panel{position:absolute;left:50px;width:980px;top:1000px;background:rgba(12,6,30,.82);border-radius:34px;padding:30px 30px 34px;box-shadow:0 20px 60px rgba(0,0,0,.5)}
.ptitle{font-weight:800;font-size:54px;text-align:center;margin-bottom:24px}
.ptitle b{color:#F8A808}
.boxes{display:flex;gap:24px;justify-content:center}
.bx{width:290px;height:250px;border-radius:26px;background:rgba(255,255,255,.1);border:5px solid rgba(255,255,255,.35);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;position:relative}
.bx .n{font-weight:900;font-size:40px;width:64px;height:64px;border-radius:50%;background:#fff;color:#14082E;display:flex;align-items:center;justify-content:center}
.bx .l{font-weight:700;font-size:40px;line-height:1.15;text-align:center}
.bx .st{position:absolute;top:-30px;right:-22px}
.bx .sl{font-weight:700;font-size:32px}
.bx.ok{border-color:#22C55E;background:rgba(34,197,94,.18)}
.bx.no{border-color:#FF3B3B;background:rgba(255,59,59,.18)}
.ok .sl{color:#4ADE80}.no .sl{color:#FF7A7A}
.scene{position:absolute;inset:0;background:radial-gradient(ellipse 80% 45% at 50% 30%,#6F31FA44 0%,rgba(111,49,250,0) 100%),linear-gradient(180deg,#14082E 0%,#3A1A5C 100%)}
.chips{position:absolute;top:280px;left:0;width:1080px;display:flex;justify-content:center;gap:18px}
.chip{font-weight:700;font-size:38px;padding:10px 26px 16px;border-radius:40px;background:rgba(255,255,255,.12);color:#C9C0D9;border:4px solid transparent;display:flex;align-items:center;gap:10px}
.chip.on{background:#F8A808;color:#14082E}
.chip.ok{background:rgba(34,197,94,.22);color:#86EFAC;border-color:#22C55E}
.chip.no{background:rgba(255,59,59,.22);color:#FFB4B4;border-color:#FF3B3B}
.card{position:absolute;left:70px;width:940px;top:420px;height:880px;background:#fff;border-radius:36px;color:#1E1433;overflow:hidden;box-shadow:0 26px 70px rgba(0,0,0,.5)}
.ch{height:96px;background:#F3F0F8;display:flex;align-items:center;padding:0 34px;font-weight:700;font-size:38px;gap:16px;color:#3B2A5C}
.dot{width:22px;height:22px;border-radius:50%;background:#6F31FA}
.ub{margin:34px 34px 0 auto;width:fit-content;max-width:720px;background:#6F31FA;color:#fff;font-size:38px;font-weight:500;padding:18px 30px 24px;border-radius:30px 30px 6px 30px}
.ab{margin:26px 34px 0 34px;background:#F3F0F8;border-radius:30px 30px 30px 6px;padding:26px 30px}
.ab h4{font-size:40px;font-weight:800;margin-bottom:16px}
.bar{height:26px;border-radius:13px;background:#CFC6DE;margin:16px 0;transform-origin:0 50%}
.badge{position:absolute;left:0;width:940px;bottom:40px;text-align:center}
.badge span{display:inline-flex;align-items:center;gap:14px;font-weight:800;font-size:44px;padding:12px 34px 18px;border-radius:50px}
.badge.ok span{background:#DCFCE7;color:#15803D}
.lockov{position:absolute;inset:0;background:rgba(40,0,10,.88);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px}
.lockov p{font-weight:900;font-size:66px;color:#fff;background:#FF3B3B;padding:10px 40px 20px;border-radius:24px}
.lockov small{font-weight:700;font-size:44px;color:#FFD0D0}
.grid{display:grid;grid-template-columns:repeat(4,1fr);margin:30px 34px 0;border:3px solid #D9D2E6;border-radius:14px;overflow:hidden}
.grid div{font-size:34px;font-weight:500;padding:14px 16px;border-right:2px solid #E6E0F0;border-bottom:2px solid #E6E0F0;text-align:right}
.grid div.h{background:#E9F7EF;color:#166534;font-weight:700;text-align:center}
.rep{margin:34px 34px 0;background:#F3F0F8;border-radius:24px;padding:24px 30px;font-size:40px;font-weight:700}
.rep i{font-style:normal;color:#FF3B3B}
.cal{display:grid;grid-template-columns:repeat(7,1fr);gap:10px;margin:26px 34px 0}
.cal div{height:78px;border-radius:14px;background:#F3F0F8;font-size:30px;font-weight:600;padding:8px 12px;color:#6B5E85}
.cal div.d1{background:#6F31FA;color:#fff}
.tg{margin:30px 34px 0;display:flex;align-items:center;justify-content:space-between;background:#F3F0F8;border-radius:24px;padding:22px 30px;font-size:38px;font-weight:700}
.sw{width:120px;height:66px;border-radius:33px;background:#CFC6DE;position:relative}
.sw i{position:absolute;top:7px;left:7px;width:52px;height:52px;border-radius:50%;background:#fff;box-shadow:0 2px 6px rgba(0,0,0,.25)}
.dim{position:absolute;inset:0;background:rgba(8,6,22,.66)}
.nt{position:absolute;left:60px;width:960px;height:170px;background:rgba(250,248,255,.97);border-radius:36px;display:flex;align-items:center;gap:26px;padding:0 34px;color:#1E1433;box-shadow:0 16px 40px rgba(0,0,0,.45)}
.nt .ic{width:104px;height:104px;border-radius:26px;background:#6F31FA;color:#fff;font-weight:900;font-size:60px;display:flex;align-items:center;justify-content:center}
.nt .tx{flex:1}
.nt .t1{font-weight:800;font-size:38px}.nt .t2{font-weight:500;font-size:34px;color:#5B4E75}
.nt .am{font-weight:900;font-size:52px;color:#E11D2E}
.tot{position:absolute;left:0;width:1080px;top:960px;text-align:center}
.tot .a{font-weight:700;font-size:60px}
.tot .b{font-weight:900;font-size:170px;line-height:1.05;color:#FF3B3B;text-shadow:0 10px 30px rgba(0,0,0,.6),0 0 2px #fff}
"""


def hook():
    """2 วิแรก: ของครบตั้งแต่เฟรมแรก (ปกโพสต์) + ขยับต่อเนื่อง: ขอบแดงกะพริบ, ตัวหนังสือหายใจ, ธนบัตรร่วงสองข้าง"""
    import random
    rnd = random.Random(7)
    WARN = '<svg viewBox="0 0 24 24" width="62" height="62"><path d="M12 2L1 21h22z" fill="#FF3B3B" stroke="#fff" stroke-width="1.2"/><rect x="11" y="8" width="2" height="7" fill="#fff"/><rect x="11" y="16.5" width="2" height="2" fill="#fff"/></svg>'
    notes, J = "", []
    for k in range(12):
        left = rnd.choice([rnd.randint(-70, 70), rnd.randint(880, 990)])
        y0 = rnd.randint(-250, 1500); r0 = rnd.randint(-40, 40)
        notes += f'<div class="bn" id="bn{k}" style="left:{left}px;top:0px">฿</div>'
        J.append(f'tl.set("#bn{k}",{{y:{y0},rotation:{r0},opacity:0.95}},0);')
        J.append(f'tl.to("#bn{k}",{{y:{y0 + rnd.randint(900, 1300)},rotation:{r0 + rnd.choice([-1, 1]) * rnd.randint(60, 160)},duration:1.85,ease:"none"}},0);')
    html = (f'<div class="hk"><div class="hkv"></div>{notes}<div class="hkt"><div class="s">{WARN}เพื่อนๆ ระวัง</div>'
            f'<div class="b">เสียเงินฟรี</div></div></div>')
    J += ['tl.set("#gh .hkv",{opacity:0.6},0);',
          'tl.to("#gh .hkv",{opacity:0.05,duration:0.22,yoyo:true,repeat:7,ease:"sine.inOut"},0);',
          'tl.set("#gh .hkt .b",{scale:1},0);',
          'tl.to("#gh .hkt .b",{scale:1.06,duration:0.3,yoyo:true,repeat:5,ease:"sine.inOut"},0);']
    return {"id": "gh", "start": 0.0, "end": 1.85, "html": html, "js": J}


def build(ws):
    """ws(i) = เวลาเริ่มคำที่ i ใน cut_words.json"""
    H, J = [], []
    def hide(sel): J.append(f'tl.set("{sel}",{{opacity:0}},0);')
    def show(sel, t, **kw):
        J.append(f'tl.set("{sel}",{{opacity:1}},{t:.2f});')

    # G0 "ไม่มีจริง" ตราประทับแดง + ขอบจอแดง
    t0 = round(ws(17) - 0.04, 2)
    H.append({"id": "g0", "start": 3.84, "end": 5.05,
              "html": '<div class="g"><div class="redv"></div><div class="stamp"><span>ไม่มีจริง</span></div></div>'})
    hide("#g0 .stamp"); hide("#g0 .redv")
    J.append(f'tl.fromTo("#g0 .stamp",{{scale:2.6,opacity:0}},{{scale:1,opacity:1,duration:0.16,ease:"power3.in",immediateRender:false}},{t0});')
    J.append(f'tl.fromTo("#g0 .stamp span",{{x:0}},{{x:10,duration:0.04,yoyo:true,repeat:5,immediateRender:false}},{t0 + 0.16:.2f});')
    J.append(f'tl.fromTo("#g0 .redv",{{opacity:0}},{{opacity:1,duration:0.12,immediateRender:false}},{t0 + 0.1:.2f});')
    J.append(f'tl.to("#g0 .redv",{{opacity:0.35,duration:0.6}},{t0 + 0.3:.2f});')

    # G1 งานจริงของคุณ = 3 กล่อง: 1 ทำได้ / 2 ล็อก
    bx = ""
    for k, (lab, cls, st, sl) in enumerate([("เขียน<br>รายงาน", "ok", CHECK, "คอร์สที่ซื้อ"),
                                            ("ดึงตัวเลข<br>Excel", "no", LOCK, "ยังทำไม่ได้"),
                                            ("ตั้งให้รัน<br>ทุกเดือน", "no", LOCK, "ยังทำไม่ได้")]):
        bx += (f'<div class="bx" id="b{k}"><div class="n">{k + 1}</div><div class="l">{lab}</div>'
               f'<div class="sl">{sl}</div><div class="st">{st.format(s=84)}</div></div>')
    if False: H.append({"id": "g1", "start": 5.2, "end": 8.3,
              "html": f'<div class="g"><div class="panel"><div class="ptitle">งานจริงของคุณ ใช้ AI <b>3 ตัว</b></div><div class="boxes">{bx}</div></div></div>'})
    if False:
        J.append(f'tl.fromTo("#g1 .panel",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.3,ease:"power2.out",immediateRender:false}},5.22);')
        hide("#g1 .panel")
        for k in range(3):
            hide(f"#b{k}"); hide(f"#b{k} .st"); hide(f"#b{k} .sl")
            J.append(f'tl.fromTo("#b{k}",{{scale:0.7,opacity:0}},{{scale:1,opacity:1,duration:0.22,ease:"back.out(2)",immediateRender:false}},{ws(23) + 0.12 * k:.2f});')
        marks = [ws(27) + 0.05, ws(29), ws(31)]
        for k, t in enumerate(marks):
            cls = "ok" if k == 0 else "no"
            J.append(f'tl.set("#b{k}",{{attr:{{class:"bx {cls}"}}}},{t:.2f});')
            J.append(f'tl.fromTo("#b{k} .st",{{scale:2.2,opacity:0}},{{scale:1,opacity:1,duration:0.18,ease:"power3.in",immediateRender:false}},{t:.2f});')
            show(f"#b{k} .sl", t)

    # G2 จำลอง 3 ขั้น (เต็มจอ) -> steps.py (แชทแบบ ChatGPT / คัดลอกจาก Excel เอง / สั่งใหม่ทุกเดือน)
    import steps
    h2, j2, sfx2, css2 = steps.build(ws)
    H.append(h2); J.extend(j2)

    # G3 ตัดบัตร 3 รอบ -> รวม -15,000
    nts = "".join(f'<div class="nt" id="n{k}" style="top:{300 + 196 * k}px"><div class="ic">฿</div><div class="tx">'
                  f'<div class="t1">ตัดบัตรสำเร็จ</div><div class="t2">ค่าคอร์ส AI คอร์สที่ {k + 1}</div></div><div class="am">-5,000</div></div>'
                  for k in range(3))
    H.append({"id": "g3", "start": 15.28, "end": 18.01,
              "html": f'<div class="g"><div class="dim"></div>{nts}<div class="tot"><div class="a">จ่ายไปแล้ว</div><div class="b">-15,000</div></div></div>'})
    hide("#g3 .dim"); hide("#g3 .tot")
    J.append('tl.fromTo("#g3 .dim",{opacity:0},{opacity:1,duration:0.2,immediateRender:false},15.30);')
    nt_t = [ws(63) - 0.05, ws(66), ws(67) + 0.1]
    for k, t in enumerate(nt_t):
        hide(f"#n{k}")
        J.append(f'tl.fromTo("#n{k}",{{y:-90,opacity:0}},{{y:0,opacity:1,duration:0.22,ease:"power2.out",immediateRender:false}},{t:.2f});')
    tt = round(ws(69) - 0.05, 2)
    J.append(f'tl.fromTo("#g3 .tot",{{scale:2.2,opacity:0}},{{scale:1,opacity:1,duration:0.18,ease:"power3.in",immediateRender:false}},{tt});')

    sfx = [{"t": round(t0 - 0.55, 2), "file": "riser.wav", "gain_db": -18},
           {"t": t0, "file": "impact_low.wav", "gain_db": -9}, {"t": t0, "file": "hit.wav", "gain_db": -13},
          ] + sfx2 + \
          [{"t": round(t, 2), "file": "ding.wav", "gain_db": -12} for t in nt_t] + \
          [{"t": tt, "file": "impact_low.wav", "gain_db": -10}, {"t": tt, "file": "hit.wav", "gain_db": -13}]
    return H, J, CSS + css2, sfx


def apply(plan, ws):
    H, J, CSS_, sfx = build(ws)
    # ซุปเปอร์/ภาพแทรก/เสียงเดิมในช่วงที่ฉากใหม่แทน
    def gone(a, b): return lambda x: not (a - 0.01 <= x["start"] < b)
    for a, b in ((1.85, 5.05), (5.05, 15.28), (15.28, 18.0)):
        plan["supers"] = [s for s in plan["supers"] if gone(a, b)(s)]
        plan["inserts"] = [s for s in plan["inserts"] if gone(a, b)(s)]
    plan["supers"].append({"start": 1.9, "end": 3.84, "big": "คอร์สเดียวแล้วจบ?", "small": "ซื้อคอร์ส AI"})
    plan["supers"].sort(key=lambda s: s["start"])
    plan["sfx"] = [s for s in plan["sfx"] if not (3.0 <= s["t"] < 18.0)] + sfx
    plan["html"] = [dict(h, js=[]) for h in H]
    plan["html"][0]["js"] = J
    plan["html"].insert(0, hook())
    plan["supers"] = [x for x in plan["supers"] if x["start"] > 0.5]
    plan["captions"][0]["start"] = 0.0
    plan["css"] = CSS_
