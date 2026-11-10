"""ฉากกราฟิกของ D4 (Skill Pass Data) — ทุกฉากใช้ไอคอนเครื่องมือชุดเดียวกัน ให้รู้สึกเป็น "เส้นทางเดียว"
apply(plan, T) เติม plan["html"], plan["css"], plan["sfx"]; T = dict เวลาหลัก (วินาทีในคลิปที่ตัดแล้ว)
"""
COMB = set(chr(c) for c in list(range(0x0E31, 0x0E32)) + list(range(0x0E34, 0x0E3B)) + list(range(0x0E47, 0x0E4F)))
SFX = "/Users/artwisut/Desktop/Caption/temp/a4/sfx/"


def chunks(text, n=2):
    g = []
    for ch in text:
        if g and ch in COMB: g[-1] += ch
        else: g.append(ch)
    return ["".join(g[i:i + n]) for i in range(0, len(g), n)]


# ---------- ไอคอนเครื่องมือ (วาดเอง ไม่ใช้โลโก้จริง) ----------
import base64 as _b64, os as _os
_LOGO = {k: "data:image/svg+xml;base64," + _b64.b64encode(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "logos_dl", k + ".svg"), "rb").read()).decode()
         for k in ("excel", "pbi", "py")}   # โลโก้จริง (Wikimedia Commons) ผู้ใช้ขอ 2026-11-10


def ico(k, s=120):
    if k in _LOGO:   # โลโก้จริงบนพื้นขาวมน ให้เห็นชัดทั้งบนแถบสีและในกล่องขาว
        p = round(s * 0.12)
        return (f'<span style="display:inline-flex;align-items:center;justify-content:center;width:{s}px;height:{s}px;background:#fff;'
                f'border-radius:{round(s * 0.22)}px;box-sizing:border-box;padding:{p}px;flex:none"><img src="{_LOGO[k]}" style="width:100%;height:100%;object-fit:contain"></span>')
    if k == "excel":
        inner = '<rect x="4" y="4" width="40" height="40" rx="9" fill="#107C41"/><path d="M15 14l18 20M33 14L15 34" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
    elif k == "sql":
        inner = ('<rect x="4" y="4" width="40" height="40" rx="9" fill="#2563EB"/><ellipse cx="24" cy="14" rx="11" ry="4.5" fill="#fff"/>'
                 '<path d="M13 14v20c0 2.5 5 4.5 11 4.5s11-2 11-4.5V14" fill="none" stroke="#fff" stroke-width="3.2"/>'
                 '<path d="M13 24c0 2.5 5 4.5 11 4.5s11-2 11-4.5" fill="none" stroke="#fff" stroke-width="3.2"/>')
    elif k == "pbi":
        inner = ('<rect x="4" y="4" width="40" height="40" rx="9" fill="#F2C811"/><rect x="12" y="24" width="6" height="12" rx="2" fill="#3B2A00"/>'
                 '<rect x="21" y="17" width="6" height="19" rx="2" fill="#3B2A00"/><rect x="30" y="11" width="6" height="25" rx="2" fill="#3B2A00"/>')
    elif k == "py":
        inner = ('<rect x="4" y="4" width="40" height="40" rx="9" fill="#1E3A5F"/><path d="M24 10c-6 0-6 2.5-6 4.5V18h6.5v1.5H14c-3 0-5 2-5 6s2 6 5 6h3v-4c0-2.5 2-4.5 4.5-4.5h6c2 0 3.5-1.5 3.5-3.5v-5c0-2.5-2.5-4.5-7-4.5z" fill="#4B8BBE"/>'
                 '<path d="M24 38c6 0 6-2.5 6-4.5V30h-6.5v-1.5H34c3 0 5-2 5-6s-2-6-5-6h-3v4c0 2.5-2 4.5-4.5 4.5h-6c-2 0-3.5 1.5-3.5 3.5v5c0 2.5 2.5 4.5 7 4.5z" fill="#FFD43B"/>')
    else:  # storytelling
        inner = ('<rect x="4" y="4" width="40" height="40" rx="9" fill="#8B3DFF"/><path d="M11 33l9-9 6 5 11-12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
                 '<path d="M30 16h7v7" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    return f'<svg viewBox="0 0 48 48" width="{s}" height="{s}">{inner}</svg>'


TOOLS = [("excel", "Excel"), ("sql", "SQL"), ("pbi", "Power BI"), ("py", "Python"), ("story", "Storytelling")]
CHECK = '<svg viewBox="0 0 24 24" width="{s}" height="{s}"><circle cx="12" cy="12" r="11" fill="#22C55E"/><path d="M6.5 12.5l3.5 3.5 7.5-8" stroke="#fff" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CURSOR = '<svg viewBox="0 0 24 24" width="70" height="70"><path d="M4 2l14 9-6.5 1.3L15 20l-3 1.5-3.6-7.6L4 18z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>'

CSS = """
@font-face{font-family:'KanitM';src:url('assets/fonts/Kanit-Medium.ttf');font-weight:500}
.bgd{position:absolute;inset:0;background:radial-gradient(ellipse 90% 45% at 50% 40%,rgba(111,49,250,.42) 0%,rgba(111,49,250,0) 100%),linear-gradient(180deg,#120726 0%,#2B1250 100%)}
.row{position:absolute;left:40px;width:1000px;top:300px;height:200px}
.row .ln{position:absolute;left:100px;right:100px;top:58px;height:8px;border-radius:4px;background:rgba(255,255,255,.18)}
.row .lf{position:absolute;left:100px;top:58px;height:8px;border-radius:4px;background:linear-gradient(90deg,#F8A808,#FF7A00);width:0}
.nd{position:absolute;top:0;width:200px;text-align:center}
.nd .ic{width:124px;height:124px;margin:0 auto;border-radius:30px;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 26px rgba(0,0,0,.45);position:relative;filter:grayscale(1) brightness(.55)}
.nd.on .ic,.nd.done .ic{filter:none}
.nd.on .ic{box-shadow:0 0 0 6px #F8A808,0 0 40px rgba(248,168,8,.7)}
.nd .ck{position:absolute;right:-12px;top:-12px;opacity:0}
.nd.done .ck{opacity:1}
.nd .nm{font-family:Kanit;font-weight:700;font-size:34px;color:#fff;margin-top:12px;text-shadow:0 3px 10px rgba(0,0,0,.6);white-space:nowrap}
.nd .nm i{font-style:normal;color:#F8A808;margin-right:6px}
.win{position:absolute;left:70px;width:940px;top:530px;height:540px;background:#fff;border-radius:30px;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,.55);font-family:NotoThai;color:#1E1E1E}
.wh{height:74px;display:flex;align-items:center;gap:16px;padding:0 26px;font-family:KanitM;font-weight:500;font-size:32px;color:#fff}
.xg{display:grid;grid-template-columns:60px 1.3fr 1fr 1fr;font-size:31px}
.xg div{height:62px;border-right:1px solid #E1E1E1;border-bottom:1px solid #E1E1E1;display:flex;align-items:center;justify-content:flex-end;padding:0 14px}
.xg .hd{background:#F3F3F3;color:#777;justify-content:center;font-size:24px}
.xg .th{font-family:KanitM;font-weight:500;justify-content:center;background:#F2F8F4}
.xg .tx{justify-content:flex-start}
.xg .sel{outline:5px solid #107C41;outline-offset:-4px;background:#E8F4EC}
.fx{height:62px;display:flex;align-items:center;gap:16px;padding:0 22px;font-size:32px;border-bottom:1px solid #DDD;background:#FAFAFA}
.fx b{font-family:KanitM;font-weight:500;color:#107C41;font-style:italic}
.code{background:#1E1E2E;color:#E4E4F0;font-family:'Courier New',monospace;font-size:34px;line-height:1.55;padding:24px 30px;height:260px}
.code .k{color:#C792EA}.code .s{color:#C3E88D}.code .f{color:#82AAFF}.code .n{color:#F78C6C}
.res{display:grid;grid-template-columns:1fr 1fr;font-size:31px}
.res div{height:58px;border-bottom:1px solid #E5E7EB;display:flex;align-items:center;padding:0 24px}
.res .rh{font-family:KanitM;font-weight:500;background:#EEF2FF;color:#1E40AF}
.badge{position:absolute;right:30px;bottom:28px;display:flex;align-items:center;gap:10px;font-family:KanitM;font-weight:500;font-size:32px;padding:6px 22px 10px;border-radius:30px;background:#DCFCE7;color:#15803D}
.kp{display:flex;gap:18px;padding:22px 26px 0}
.kp div{flex:1;background:#F7F7FA;border-radius:18px;padding:12px 18px}
.kp small{display:block;font-size:24px;color:#666}
.kp b{font-family:Kanit;font-weight:700;font-size:46px;color:#1E1E1E}
.bars{position:absolute;left:30px;right:30px;bottom:30px;height:240px;display:flex;align-items:flex-end;gap:22px;border-bottom:3px solid #ddd}
.bars i{flex:1;background:#F2C811;border-radius:10px 10px 0 0;transform-origin:50% 100%}
.sync{display:inline-flex;align-items:center;gap:8px;font-size:26px;color:#1E1E1E;background:#FFF4C2;border-radius:20px;padding:2px 14px 6px;margin-left:auto}
.term{overflow:hidden;background:#0F172A;color:#A7F3D0;font-family:'Courier New',monospace;font-size:30px;line-height:1.5;padding:16px 30px;height:226px}
.slide{padding:26px 34px}
.slide h3{font-family:Kanit;font-weight:800;font-size:54px;margin:0;color:#1E1433;line-height:1.2}
.slide h3 em{font-style:normal;color:#8B3DFF}
.slide p{font-size:30px;color:#666;margin:6px 0 0}
.ttl{position:absolute;left:0;width:1080px;top:1170px;text-align:center;font-family:Kanit;font-weight:900;font-size:104px;color:#fff;text-shadow:0 6px 14px rgba(0,0,0,.6)}
.ttl small{display:block;font-weight:700;font-size:50px;color:#F8E898;line-height:1.1}
.cur{position:absolute;left:0;top:0;width:70px;height:70px;filter:drop-shadow(0 4px 6px rgba(0,0,0,.4))}
.chip{position:absolute;display:flex;flex-direction:column;align-items:center;gap:8px;font-family:Kanit;font-weight:700;font-size:36px;color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.7)}
.chip .ib{width:132px;height:132px;border-radius:32px;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 12px 28px rgba(0,0,0,.45)}
.pay{position:absolute;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:16px;background:#fff;border-radius:22px;padding:10px 26px 14px 14px;font-family:NotoThai;font-size:30px;color:#1E1E1E;box-shadow:0 14px 30px rgba(0,0,0,.45);width:720px}
.pay .pi{width:64px;height:64px;border-radius:16px;display:flex;align-items:center;justify-content:center}
.pay b{font-family:KanitM;font-weight:500;font-size:32px;display:block}
.pay em{font-style:normal;margin-left:auto;font-family:Kanit;font-weight:700;font-size:36px;color:#E11D2E;white-space:nowrap}
.stp{position:absolute;top:300px;width:330px;display:flex;align-items:center;gap:12px;font-family:Kanit;font-weight:700;font-size:36px;color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.6);white-space:nowrap}
.q{position:absolute;font-family:Kanit;font-weight:900;font-size:96px;color:#F8A808;text-shadow:0 6px 14px rgba(0,0,0,.6)}
"""


def node_row(rid, x0=40, top=300):
    nodes = "".join(f'<div class="nd" id="{rid}n{k}" style="left:{k * 200}px"><div class="ic">{ico(t, 92)}<span class="ck">{CHECK.format(s=46)}</span></div>'
                    f'<div class="nm"><i>{k + 1}</i>{n}</div></div>' for k, (t, n) in enumerate(TOOLS))
    return f'<div class="row" id="{rid}" style="left:{x0}px;top:{top}px"><div class="ln"></div><div class="lf" id="{rid}f"></div>{nodes}</div>'


# ---------- หน้าจอจำลองของแต่ละเครื่องมือ (คืน html, js, sfx) ----------
def win_excel(wid, t0, t1):
    rows = [("", "A", "B", "C"), ("1", "สาขา", "ยอดขาย", "กำไร"), ("2", "สยาม", "128,400", "38,500"), ("3", "บางนา", "96,250", "27,900"),
            ("4", "ลาดพร้าว", "112,800", "33,100"), ("5", "รวม", "", "")]
    cells = "".join(f'<div class="{"hd" if (r == 0 or c == 0) else ("th" if r == 1 else ("tx" if c == 1 else ""))}" id="{wid}c{r}{c}">{v}</div>'
                    for r, row in enumerate(rows) for c, v in enumerate(row))
    html = (f'<div class="win" id="{wid}"><div class="wh" style="background:#107C41">{ico("excel", 46)}ยอดขาย.xlsx</div>'
            f'<div class="fx"><b>fx</b><span id="{wid}fx"></span></div><div class="xg">{cells}</div>'
            f'<div class="cur" id="{wid}cu">{CURSOR}</div></div>')
    J, S = [], []
    J.append(f'tl.set("#{wid}cu",{{x:780,y:470}},0);')
    J.append(f'tl.to("#{wid}cu",{{x:520,y:440,duration:0.3,ease:"power2.inOut"}},{t0 + 0.3:.2f});')
    J.append(f'tl.set("#{wid}c52",{{attr:{{class:"sel"}}}},{t0 + 0.6:.2f});')
    f = "=SUM(B2:B4)"
    for k in range(1, len(f) + 1):
        J.append(f'tl.set("#{wid}fx",{{textContent:"{f[:k]}"}},{t0 + 0.65 + 0.045 * k:.3f});')
    tt = t0 + 0.65 + 0.045 * len(f) + 0.1
    J.append(f'tl.set("#{wid}c52",{{textContent:"337,450"}},{tt:.2f});')
    J.append(f'tl.fromTo("#{wid}c52",{{scale:1.25}},{{scale:1,duration:0.2,immediateRender:false}},{tt:.2f});')
    J.append(f'tl.to("#{wid}cu",{{x:700,y:440,duration:0.25}},{tt + 0.2:.2f});')
    J.append(f'tl.set("#{wid}c53",{{attr:{{class:"sel"}},textContent:"99,500"}},{tt + 0.45:.2f});')
    J.append(f'tl.set("#{wid}c52",{{attr:{{class:""}}}},{tt + 0.45:.2f});')
    S.append({"t": round(t0 + 0.6, 2), "file": "tick.wav", "gain_db": -18})
    S.append({"t": round(tt, 2), "file": "pop_01.wav", "gain_db": -17})
    S.append({"t": round(tt + 0.45, 2), "file": "pop_01.wav", "gain_db": -18})
    return html, J, S


def win_sql(wid, t0, t1):
    q = [("k", "SELECT "), ("f", "สาขา"), ("", ", "), ("f", "ยอดขาย"), ("br", ""), ("k", "FROM "), ("", "orders"), ("br", ""),
         ("k", "WHERE "), ("", "เดือน = "), ("s", "'ต.ค.'")]
    toks, i = "", 0
    for cls, txt in q:
        if cls == "br":
            toks += "<br>"; continue
        for c in chunks(txt, 2):
            toks += f'<span class="{cls} tq" data-i="{i}">{c}</span>'; i += 1
    n = i
    res = [("สาขา", "ยอดขาย"), ("สยาม", "128,400"), ("บางนา", "96,250"), ("ลาดพร้าว", "112,800")]
    rr = "".join(f'<div class="{"rh" if r == 0 else ""}" id="{wid}r{r}a">{a}</div><div class="{"rh" if r == 0 else ""}" id="{wid}r{r}b">{b}</div>'
                 for r, (a, b) in enumerate(res))
    html = (f'<div class="win" id="{wid}"><div class="wh" style="background:#2563EB">{ico("sql", 46)}ดึงข้อมูล.sql</div>'
            f'<div class="code" id="{wid}q">{toks}</div><div class="res">{rr}</div>'
            f'<div class="badge" id="{wid}bd">{CHECK.format(s=34)} ดึงเองได้</div></div>')
    J = [f'tl.set("#{wid} .tq",{{opacity:0}},0);', f'tl.set("#{wid}bd",{{opacity:0}},0);']
    for r in range(4):
        J.append(f'tl.set("#{wid}r{r}a, #{wid}r{r}b",{{opacity:0}},0);')
    s0, s1 = t0 + 0.2, t0 + 1.3
    for k in range(n):
        J.append(f'tl.set("#{wid} .tq[data-i=\\"{k}\\"]",{{opacity:1}},{s0 + (s1 - s0) * k / n:.3f});')
    for r in range(4):
        J.append(f'tl.fromTo("#{wid}r{r}a, #{wid}r{r}b",{{x:-30,opacity:0}},{{x:0,opacity:1,duration:0.15,immediateRender:false}},{s1 + 0.15 + 0.13 * r:.2f});')
    J.append(f'tl.fromTo("#{wid}bd",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.18,immediateRender:false}},{s1 + 0.8:.2f});')
    S = [{"t": round(s0, 2), "file": SFX + "typing.wav", "gain_db": -21}, {"t": round(s1 + 0.15, 2), "file": "tick.wav", "gain_db": -18},
         {"t": round(s1 + 0.8, 2), "file": "ding.wav", "gain_db": -17}]
    return html, J, S


def win_pbi(wid, t0, t1):
    hs = [0.45, 0.62, 0.55, 0.78, 0.7, 0.92]
    bars = "".join(f'<i id="{wid}b{k}" style="height:{int(h * 100)}%"></i>' for k, h in enumerate(hs))
    SYNC = '<svg id="{w}sy" viewBox="0 0 24 24" width="30" height="30"><path d="M20 12a8 8 0 1 1-2.3-5.6M20 4v5h-5" fill="none" stroke="#1E1E1E" stroke-width="2.4" stroke-linecap="round"/></svg>'.format(w=wid)
    html = (f'<div class="win" id="{wid}"><div class="wh" style="background:#3B2A00;color:#F2C811">{ico("pbi", 46)}<span style="color:#fff">Dashboard ยอดขาย</span>'
            f'<span class="sync">{SYNC}<span id="{wid}st">อัปเดตอัตโนมัติ</span></span></div>'
            f'<div class="kp"><div><small>ยอดขายวันนี้</small><b id="{wid}k1">48,200</b></div><div><small>ลูกค้าใหม่</small><b id="{wid}k2">126</b></div></div>'
            f'<div class="bars">{bars}</div></div>')
    J = []
    J.append(f'tl.fromTo("#{wid} .bars i",{{scaleY:0}},{{scaleY:1,duration:0.35,stagger:0.06,ease:"power2.out",immediateRender:false}},{t0 + 0.1:.2f});')
    # อัปเดตเอง 2 รอบ: ไอคอนหมุน ตัวเลขขึ้น แท่งสุดท้ายโต
    for r, (k1, k2, h) in enumerate([("52,900", "141", 1.0), ("57,350", "158", 1.08)]):
        tt = t0 + 0.9 + 0.75 * r
        if tt > t1 - 0.2: break
        J.append(f'tl.fromTo("#{wid}sy",{{rotation:0}},{{rotation:360,duration:0.4,ease:"power1.inOut",immediateRender:false}},{tt:.2f});')
        J.append(f'tl.set("#{wid}k1",{{textContent:"{k1}"}},{tt + 0.35:.2f});tl.set("#{wid}k2",{{textContent:"{k2}"}},{tt + 0.35:.2f});')
        J.append(f'tl.to("#{wid}b5",{{scaleY:{h},duration:0.25}},{tt + 0.3:.2f});')
        J.append(f'tl.fromTo("#{wid} .kp b",{{color:"#16A34A"}},{{color:"#1E1E1E",duration:0.5,immediateRender:false}},{tt + 0.35:.2f});')
    S = [{"t": round(t0 + 0.1, 2), "file": "whoosh_fast_01.wav", "gain_db": -20}, {"t": round(t0 + 1.25, 2), "file": "tick.wav", "gain_db": -18},
         {"t": round(t0 + 2.0, 2), "file": "tick.wav", "gain_db": -18}]
    return html, J, S


def win_py(wid, t0, t1):
    code = ('<span class="k">for</span> f <span class="k">in</span> <span class="f">files</span>:<br>'
            '&nbsp;&nbsp;&nbsp;&nbsp;<span class="f">clean</span>(f)<br>'
            '&nbsp;&nbsp;&nbsp;&nbsp;<span class="f">report</span>(f)')
    lines = [f"✓ รายงาน_สาขา_{k:02d}.xlsx" for k in range(1, 13)]
    out = "".join(f'<div id="{wid}o{k}">{t}</div>' for k, t in enumerate(lines))
    html = (f'<div class="win" id="{wid}"><div class="wh" style="background:#1E3A5F">{ico("py", 46)}รายงานทุกสาขา.py'
            f'<span class="sync" style="background:#DCFCE7;color:#15803D" id="{wid}cnt">เสร็จ 0 ไฟล์</span></div>'
            f'<div class="code" style="height:200px">{code}</div><div class="term"><div id="{wid}tw" style="position:relative">{out}</div></div></div>')
    J = [f'tl.set("#{wid} .term div div",{{opacity:0}},0);']
    s0 = t0 + 0.35
    step = max(0.12, min(0.2, (t1 - s0 - 0.2) / 12))
    for k in range(12):
        tk = s0 + step * k
        J.append(f'tl.set("#{wid}o{k}",{{opacity:1}},{tk:.3f});tl.set("#{wid}cnt",{{textContent:"เสร็จ {k + 1} ไฟล์"}},{tk:.3f});')
        if k >= 4:
            J.append(f'tl.set("#{wid}tw",{{y:{-45 * (k - 3)}}},{tk:.3f});')
    S = [{"t": round(s0 + step * j, 2), "file": "tick.wav", "gain_db": -22} for j in range(0, 12, 3)]
    return html, J, S


def win_story(wid, t0, t1):
    pts = [(40, 210), (170, 190), (300, 200), (430, 150), (560, 130), (700, 70)]
    path = "M" + " L".join(f"{x},{y}" for x, y in pts)
    html = (f'<div class="win" id="{wid}"><div class="wh" style="background:#8B3DFF">{ico("story", 46)}สรุปให้หัวหน้า</div>'
            f'<div class="slide"><h3 id="{wid}h">ยอดขาย ต.ค. <em>โต 9.6%</em></h3><p id="{wid}p">เพราะสาขาสยามขายดีขึ้น</p>'
            f'<svg viewBox="0 0 760 260" width="860" height="294" style="margin-top:6px"><path id="{wid}ln" d="{path}" fill="none" stroke="#8B3DFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1000" stroke-dashoffset="1000"/>'
            f'<circle id="{wid}dt" cx="700" cy="70" r="20" fill="#F8A808"/></svg></div></div>')
    J = [f'tl.set("#{wid}h, #{wid}p, #{wid}dt",{{opacity:0}},0);',
         f'tl.to("#{wid}ln",{{strokeDashoffset:0,duration:0.7,ease:"power1.inOut"}},{t0 + 0.1:.2f});',
         f'tl.fromTo("#{wid}dt",{{scale:0,opacity:0,transformOrigin:"50% 50%"}},{{scale:1,opacity:1,duration:0.25,ease:"back.out(3)",immediateRender:false}},{t0 + 0.8:.2f});',
         f'tl.fromTo("#{wid}h",{{y:20,opacity:0}},{{y:0,opacity:1,duration:0.2,immediateRender:false}},{t0 + 1.0:.2f});',
         f'tl.fromTo("#{wid}p",{{y:20,opacity:0}},{{y:0,opacity:1,duration:0.2,immediateRender:false}},{t0 + 1.5:.2f});']
    S = [{"t": round(t0 + 0.8, 2), "file": "pop_01.wav", "gain_db": -17}, {"t": round(t0 + 1.0, 2), "file": "sparkle.wav", "gain_db": -20}]
    return html, J, S


WINS = {"excel": win_excel, "sql": win_sql, "pbi": win_pbi, "py": win_py, "story": win_story}


def scene_flow(T):
    """10-18: ดึงข้อมูลด้วยตัวนึง (SQL) / วิเคราะห์อีกตัว (Excel) / ทำให้คนอื่นเข้าใจอีกตัว (Power BI) — หน้าต่างซ้อนกันทีละใบ"""
    s, e = T["flow"], T["flow_end"]
    steps = [("sql", T["flow_a"], "ดึงข้อมูล"), ("excel", T["flow_b"], "วิเคราะห์"), ("pbi", T["flow_c"], "ให้คนอื่นเข้าใจ")]
    H, J, S = '<div class="bgd"></div>', [], []
    for k, (tool, t, lab) in enumerate(steps):
        t_end = steps[k + 1][1] if k < 2 else e
        h, j, sx = WINS[tool](f"fw{k}", t, t_end)
        H += h.replace('class="win"', f'class="win" style="top:{480 + 70 * k}px;transform-origin:50% 0"', 1)
        H += f'<div class="stp" id="fs{k}" style="left:{40 + 340 * k}px">{ico(tool, 56)}<span>{lab}</span></div>'
        J += [f'tl.set("#fs{k}",{{opacity:0.35}},0);', f'tl.set("#fs{k}",{{opacity:1}},{t:.2f});',
              f'tl.fromTo("#fs{k}",{{scale:1.3}},{{scale:1,duration:0.2,immediateRender:false}},{t:.2f});']
        J += [f'tl.set("#fw{k}",{{opacity:0}},0);',
              f'tl.fromTo("#fw{k}",{{y:220,opacity:0}},{{y:0,opacity:1,duration:0.28,ease:"power2.out",immediateRender:false}},{t:.2f});']
        if k:
            J.append(f'tl.to("#fw{k - 1}",{{scale:0.9,opacity:0.45,y:-90,duration:0.28}},{t:.2f});')
            if k == 2: J.append(f'tl.to("#fw0",{{scale:0.82,opacity:0.25,y:-150,duration:0.28}},{t:.2f});')
        J += j; S += sx
        S.append({"t": round(t, 2), "file": "whoosh_fast_01.wav", "gain_db": -19})
    return {"id": "gflow", "start": s, "end": e, "html": H, "js": J}, S


def scene_buy(T):
    """18-21: ซื้อแยกทีละคอร์ส = ตัดบัตร 5 ครั้ง (ใบเสร็จซ้อนกันทีละใบ)"""
    s, e = T["buy"], T["buy_end"]
    H, J, S = '<div class="bgd"></div>', [], []
    gap = (e - s - 0.3) / 5
    for k, (t, n) in enumerate(TOOLS):
        tk = s + 0.1 + gap * k
        H += (f'<div class="pay" id="py{k}" style="top:{330 + 120 * k}px"><span class="pi">{ico(t, 64)}</span>'
              f'<span><b>คอร์ส {n}</b>ตัดบัตร ครั้งที่ {k + 1}</span><em>- ฿</em></div>')
        J += [f'tl.set("#py{k}",{{opacity:0}},0);',
              f'tl.fromTo("#py{k}",{{y:-60,opacity:0}},{{y:0,opacity:1,duration:0.18,ease:"power2.out",immediateRender:false}},{tk:.2f});']
        S.append({"t": round(tk, 2), "file": "coin_01.wav", "gain_db": -17})
    return {"id": "gbuy", "start": s, "end": e, "html": H, "js": J}, S


def scene_guess(T):
    """21-24 บน B-roll คนลังเล: ไอคอน 5 ตัวลอยสลับที่ + เครื่องหมายคำถาม (ไม่รู้จะเริ่มตัวไหน)
    24-27 บนคนพูด: ไอคอนเรียงเข้าแถวเป็นเส้นทาง (เรียงไว้ให้แล้ว) — แถวนี้คือแถวเดียวกับฉากเส้นทางถัดไป"""
    s, e, so = T["guess"], T["guess_end"], T["sort"]
    pos = [(50, 300), (850, 330), (40, 760), (870, 740), (470, 270)]
    H, J, S = "", [], []
    for k, (t, n) in enumerate(TOOLS):
        x, y = pos[k]
        H += f'<div class="chip" id="gq{k}" style="left:{x}px;top:{y}px"><div class="ib">{ico(t, 100)}</div>{n}</div>'
        J += [f'tl.set("#gq{k}",{{opacity:0}},0);',
              f'tl.fromTo("#gq{k}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"back.out(2.5)",immediateRender:false}},{s + 0.08 * k:.2f});',
              f'tl.to("#gq{k}",{{y:"+=26",rotation:{(-1) ** k * 8},duration:0.45,yoyo:true,repeat:{max(1, int((so - s) / 0.45))},ease:"sine.inOut"}},{s + 0.3:.2f});']
    H += '<div class="q" id="gqm1" style="left:260px;top:470px">?</div><div class="q" id="gqm2" style="left:760px;top:540px">?</div><div class="q" id="gqm3" style="left:250px;top:960px">?</div>'
    for k in range(3):
        J += [f'tl.set("#gqm{k + 1}",{{opacity:0}},0);',
              f'tl.fromTo("#gqm{k + 1}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.2,ease:"back.out(3)",immediateRender:false}},{s + 0.5 + 0.25 * k:.2f});']
    # ตอน "เรียงไว้ให้แล้ว": ไอคอนวิ่งเข้าแถวบน (top 300) ทีละตัว
    J.append(f'tl.to("#gqm1, #gqm2, #gqm3",{{opacity:0,duration:0.12}},{so:.2f});')
    for k in range(5):
        J.append(f'tl.to("#gq{k}",{{left:{40 + 200 * k + 34},top:950,y:0,rotation:0,scale:0.8,duration:0.32,ease:"power3.inOut",overwrite:true}},{so + 0.08 * k:.2f});')
    J.append(f'tl.to("#gq0, #gq1, #gq2, #gq3, #gq4",{{opacity:0,duration:0.05}},{so + 0.75:.2f});')
    S.append({"t": round(s, 2), "file": "pop_01.wav", "gain_db": -18})
    S.append({"t": round(so, 2), "file": "whoosh_medium_01.wav", "gain_db": -18})
    S.append({"t": round(so + 0.45, 2), "file": "success_ping.wav", "gain_db": -17})
    return {"id": "gguess", "start": s, "end": T["sort_end"], "html": H, "js": J}, S


def scene_path(T):
    """แถวเส้นทาง 5 ขั้น (ชุดเดียวกันตลอด) ตั้งแต่ 'เรียงไว้ให้แล้ว' จนจบช่วงสรุป 5 เครื่องมือ
    ช่วงไล่เครื่องมือมีพื้นม่วง + หน้าจอจำลองของเครื่องมือนั้น; ช่วงท้ายเห็นคนพูด + แถวครบ 5"""
    s, e = T["row_in"], T["path_end"]
    ts = T["tools"] + [T["all5"]]           # เวลาเริ่มพูดชื่อเครื่องมือแต่ละตัว + จุดสรุปครบ 5
    H = f'<div class="bgd" id="pbg"></div>{node_row("pr", top=950)}'
    J = [f'tl.set("#pbg",{{opacity:0}},0);', f'tl.set("#pr",{{opacity:0}},0);',
         f'tl.set("#pr",{{opacity:1}},{s + 0.75:.2f});']
    S = []
    J.append(f'tl.set("#pbg",{{opacity:1}},{T["bg_in"]:.2f});')
    J.append(f'tl.to("#pr",{{y:-650,duration:0.3,ease:"power2.inOut"}},{T["bg_in"]:.2f});')
    for k, (tool, name) in enumerate(TOOLS):
        t0, t1 = ts[k], ts[k + 1]
        J.append(f'tl.set("#prn{k}",{{attr:{{class:"nd on"}}}},{t0:.2f});')
        J.append(f'tl.fromTo("#prn{k} .ic",{{scale:1.35}},{{scale:1,duration:0.25,ease:"back.out(2)",immediateRender:false}},{t0:.2f});')
        if k: J.append(f'tl.set("#prn{k - 1}",{{attr:{{class:"nd done"}}}},{t0:.2f});')
        J.append(f'tl.to("#prf",{{width:{200 * k},duration:0.3}},{t0:.2f});')
        if k < 4 or True:
            h, j, sx = WINS[tool](f"pw{k}", t0, t1)
            H += h
            J += [f'tl.set("#pw{k}",{{opacity:0}},0);',
                  f'tl.fromTo("#pw{k}",{{x:300,opacity:0}},{{x:0,opacity:1,duration:0.22,ease:"power2.out",immediateRender:false}},{t0:.2f});',
                  f'tl.set("#pw{k}",{{opacity:0}},{t1:.2f});']
            J += j; S += sx
        S.append({"t": round(t0, 2), "file": "pop_02.wav", "gain_db": -16})
    ta = T["all5"]
    J.append(f'tl.set("#prn4",{{attr:{{class:"nd done"}}}},{ta:.2f});')
    J.append(f'tl.set("#pbg",{{opacity:0}},{ta:.2f});')
    J.append(f'tl.set("#pr",{{y:0}},{ta:.2f});')
    J.append(f'tl.fromTo("#pr .nd .ic",{{scale:1.25}},{{scale:1,duration:0.3,stagger:0.07,ease:"back.out(2)",immediateRender:false}},{ta:.2f});')
    S.append({"t": round(ta, 2), "file": "success_chime.wav", "gain_db": -15})
    return {"id": "gpath", "start": s, "end": e, "html": H, "js": J}, S


def scene_open_chips(T):
    """3-6: ไอคอนเครื่องมือเด้งทีละตัวตามคำพูด (Excel SQL Power BI Python) แถวเดียวกับแถวเส้นทาง"""
    H, J, S = "", [], []
    for k, t in enumerate(T["open_tools"]):
        tool, name = TOOLS[k]
        H += f'<div class="chip" id="oc{k}" style="left:{140 + 200 * k + 34}px;top:950px"><div class="ib">{ico(tool, 100)}</div>{name}</div>'
        J += [f'tl.set("#oc{k}",{{opacity:0}},0);',
              f'tl.fromTo("#oc{k}",{{scale:0.3,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"back.out(2.5)",immediateRender:false}},{t:.2f});']
        S.append({"t": round(t, 2), "file": "pop_01.wav", "gain_db": -17})
    return {"id": "gopen", "start": T["open_tools"][0] - 0.05, "end": T["open_end"], "html": H, "js": J}, S


def apply(plan, T):
    plan.setdefault("html", []); plan.setdefault("sfx", [])
    for fn in (scene_open_chips, scene_flow, scene_buy, scene_guess, scene_path):
        h, s = fn(T)
        plan["html"].append(h); plan["sfx"] += s
    plan["css"] = CSS


# ---- ร่าง 6: ปกคอร์สจริง (Data) ตอน "ซื้อทีละคอร์ส คุณจ่ายหลายรอบ" ----
def _cov(n):
    p = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "ins", f"cov_{n}.jpg")
    return "data:image/jpeg;base64," + _b64.b64encode(open(p, "rb").read()).decode()


def scene_covers(T):
    """ปกคอร์สจริง 4 ใบตกลงมาซ้อนกันทีละใบ แต่ละใบมีป้ายชมพู 'จ่ายรอบที่ n' = ซื้อแยกต้องจ่ายหลายรอบ"""
    s, e, ts = T["cov"], T["cov_end"], T["cov_t"]
    H = '<div class="bgd"></div>'
    J, S = [], []
    for k, n in enumerate(["excel", "sql", "analytics", "science"]):
        x, y = (150, 300 + 175 * k) if k % 2 == 0 else (230, 300 + 175 * k)
        H += (f'<div id="cv{k}" style="position:absolute;left:{x}px;top:{y}px;width:700px;transform:rotate({-3 if k % 2 == 0 else 3}deg)">'
              f'<img src="{_cov(n)}" style="width:700px;height:368px;object-fit:cover;border-radius:26px;display:block;box-shadow:0 26px 60px rgba(0,0,0,.6),0 0 0 3px rgba(255,255,255,.14)">'
              f'<div style="position:absolute;right:-26px;top:-24px;background:#FF4D6D;color:#fff;font-family:Kanit;font-weight:800;font-size:38px;'
              f'padding:6px 22px;border-radius:40px;box-shadow:0 8px 18px rgba(0,0,0,.45)">จ่ายรอบที่ {k + 1}</div></div>')
        J += [f'tl.set("#cv{k}",{{opacity:0}},0);',
              f'tl.fromTo("#cv{k}",{{y:-260,opacity:0,scale:1.08}},{{y:0,opacity:1,scale:1,duration:0.28,ease:"back.out(1.6)",immediateRender:false}},{ts[k]:.2f});']
        S.append({"t": round(ts[k], 2), "file": "coin_01.wav" if k else "pop_02.wav", "gain_db": -17})
    return {"id": "gcov", "start": s, "end": e, "html": H, "js": J}, S


_apply_v5 = apply


def apply(plan, T):
    _apply_v5(plan, T)
    h, s = scene_covers(T)
    plan["html"].append(h); plan["sfx"] += s


# ---- ร่าง 7: การ์ดคำถามเต็มจอ "ทำไมต้องเหมา" (ไม่เห็นหน้าคนพูด ซ่อนรอยเปลี่ยนเทค) ----
def scene_question(T):
    """พื้นม่วงเต็มจอ: ไอคอน 5 เครื่องมือเรียงแถว (ตำแหน่งเดียวกับช่วงเปิด) แล้วรวมเป็นกองเดียวกลางจอ + เครื่องหมาย ? ส้มเด้ง"""
    s, e = T["q"], T["q_end"]
    H = '<div class="bgd"></div>'
    J, S = [], []
    for k, (tool, name) in enumerate(TOOLS):
        H += f'<div class="chip" id="qc{k}" style="left:{40 + 200 * k + 34}px;top:950px"><div class="ib">{ico(tool, 100)}</div><span class="qn">{name}</span></div>'
        J.append(f'tl.to("#qc{k}",{{x:{(540 - 66) - (40 + 200 * k + 34) + (k - 2) * 46},y:{-40 + abs(k - 2) * 14},rotation:{(k - 2) * 7},duration:0.35,ease:"power3.inOut"}},{s + 0.12 + 0.03 * k:.2f});')
    J.append(f'tl.to("#gq .qn",{{opacity:0,duration:0.15}},{s + 0.1:.2f});')
    H += ('<div id="qm" style="position:absolute;left:400px;top:560px;width:280px;height:280px;border-radius:50%;background:#F8A808;'
          'display:flex;align-items:center;justify-content:center;font-family:Kanit;font-weight:800;font-size:230px;color:#fff;line-height:1;'
          'box-shadow:0 20px 50px rgba(0,0,0,.5);opacity:0">?</div>')
    J.append(f'tl.fromTo("#qm",{{scale:0.2,opacity:0,rotation:-20}},{{scale:1,opacity:1,rotation:0,duration:0.32,ease:"back.out(2.4)",immediateRender:false}},{s + 0.42:.2f});')
    J.append(f'tl.to("#qm",{{rotation:8,duration:0.18,yoyo:true,repeat:3,ease:"sine.inOut"}},{s + 0.75:.2f});')
    S.append({"t": round(s + 0.42, 2), "file": "pop_02.wav", "gain_db": -14})
    return {"id": "gq", "start": s, "end": e, "html": H, "js": J}, S


_apply_v6 = apply


def apply(plan, T):
    _apply_v6(plan, T)
    h, s = scene_question(T)
    plan["html"].append(h); plan["sfx"] += s
