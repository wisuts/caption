"""ฉาก Excel จำลองให้เหมือนจริง (ร่าง 2): แถบชื่อเขียว แท็บเมนู ริบบอน แถบสูตร หัวคอลัมน์ A-F เลขแถว เส้นตาราง
กรอบเลือกเซลล์สีเขียว แท็บชีต แถบสถานะ ไฮไลต์แบบ Conditional Formatting ของ Excel (แดงอ่อน/เขียวอ่อน)
ตัวเลขกำไร/ส่วนลด/ค่าส่ง/คืนของ = ตัวเลขสมมติ (ผู้ใช้อนุญาต 2026-11-10) ยอดขาย 1 ล้าน / 3 แสน = ที่พูดจริง"""

X0, Y0, WW = 30, 320, 1020
TB, MT, RB, FB, CH, RH, NR, ST, SB = 62, 50, 86, 56, 44, 76, 6, 50, 34
RN = 60
COLW = [130, 166, 166, 166, 166, 166]
COLS = "ABCDEF"
GY = TB + MT + RB + FB                     # ขอบบนหัวคอลัมน์ (ในหน้าต่าง)
WH = GY + CH + NR * RH + ST + SB           # ความสูงหน้าต่าง


def colx(c): return RN + sum(COLW[:COLS.index(c)])
def colw(c): return COLW[COLS.index(c)]
def rowy(r): return GY + CH + (r - 1) * RH


# ข้อมูล: แถว 2 = ตัว A, แถว 3 = ตัว B
HEAD = {"A": "สินค้า", "B": "ยอดขาย", "C": "ส่วนลด", "D": "ค่าส่ง", "E": "คืนของ", "F": "กำไร"}
DATA = {2: {"A": "ตัว A", "B": "1,000,000", "C": "400,000", "D": "300,000", "E": "220,000", "F": "80,000"},
        3: {"A": "ตัว B", "B": "300,000", "C": "60,000", "D": "70,000", "E": "50,000", "F": "120,000"}}
RED = ("#FFC7CE", "#9C0006")      # Excel: Light Red Fill with Dark Red Text
GREEN = ("#C6EFCE", "#006100")    # Excel: Green Fill with Dark Green Text

ICON_SHEET = ('<svg viewBox="0 0 24 24" width="30" height="30"><rect x="3" y="3" width="18" height="18" rx="2" fill="#fff"/>'
              '<path d="M3 9h18M3 15h18M9 3v18M15 3v18" stroke="#217346" stroke-width="1.6"/></svg>')
IC = {
    "paste": '<svg viewBox="0 0 24 24" width="34" height="34"><rect x="5" y="4" width="14" height="17" rx="2" fill="none" stroke="#555" stroke-width="1.6"/><rect x="9" y="2.5" width="6" height="4" rx="1" fill="#555"/></svg>',
    "sum": '<svg viewBox="0 0 24 24" width="34" height="34"><path d="M17 5H7l6 7-6 7h10" fill="none" stroke="#555" stroke-width="2"/></svg>',
    "sort": '<svg viewBox="0 0 24 24" width="34" height="34"><path d="M7 4v16M4 17l3 3 3-3" fill="none" stroke="#217346" stroke-width="2"/><text x="13" y="10" font-size="8" font-family="Arial" font-weight="700" fill="#555">Z</text><text x="13" y="20" font-size="8" font-family="Arial" font-weight="700" fill="#555">A</text></svg>',
    "filter": '<svg viewBox="0 0 24 24" width="34" height="34"><path d="M4 5h16l-6 7v6l-4 2v-8z" fill="none" stroke="#555" stroke-width="1.6"/></svg>',
    "chart": '<svg viewBox="0 0 24 24" width="34" height="34"><path d="M5 20V11M10 20V6M15 20v-6M20 20V9" stroke="#217346" stroke-width="3"/></svg>',
}

CSS = """
.xglow{position:absolute;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,#6F31FA66,transparent 70%)}
.xw{position:absolute;background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.55);font-family:NotoThai,Arial,sans-serif;color:#222}
.xw *{box-sizing:border-box}
.xt{position:absolute;left:0;top:0;width:100%;background:#217346;color:#fff;display:flex;align-items:center;font-size:25px}
.xt .ic{margin:0 14px 0 18px;display:flex}
.xt .nm{flex:1;text-align:center;padding-right:120px}
.xt .ctl{position:absolute;right:18px;top:0;height:100%;display:flex;align-items:center;gap:30px;font-family:Arial;font-size:24px;opacity:.95}
.xm{position:absolute;left:0;width:100%;background:#F3F2F1;display:flex;align-items:flex-end;gap:30px;padding-left:22px;font-size:23px;color:#444}
.xm span{padding-bottom:9px}
.xm span.xon{color:#217346;font-weight:700;border-bottom:4px solid #217346;padding-bottom:5px}
.xr{position:absolute;left:0;width:100%;background:#F3F2F1;border-bottom:1px solid #D4D4D4;display:flex;align-items:center;gap:8px;padding-left:16px}
.xr .bt{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:4px 14px;border-radius:6px;font-size:19px;color:#444;height:76px}
.xr .sep{width:1px;height:58px;background:#D4D4D4;margin:0 6px}
.xr .biu{font-family:Arial;font-size:26px;color:#444;display:flex;gap:16px;padding:0 10px}
.xf{position:absolute;left:0;width:100%;background:#fff;border-bottom:1px solid #D4D4D4;display:flex;align-items:center}
.xf .nb{position:relative;width:118px;height:38px;margin-left:10px;border:1px solid #C8C8C8;font-family:Arial;font-size:23px}
.xf .nb span,.xf .ft span{position:absolute;left:10px;top:4px;white-space:nowrap}
.xf .fx{margin:0 16px 0 22px;font-family:'Times New Roman',serif;font-style:italic;font-size:27px;color:#666}
.xf .ft{position:relative;flex:1;height:44px;border-left:1px solid #D4D4D4;font-size:27px}
.xf .ft span{left:14px;top:3px}
.xh{position:absolute;background:#F3F3F3;border-right:1px solid #D4D4D4;border-bottom:1px solid #C8C8C8;color:#555;font-family:Arial;font-size:22px;display:flex;align-items:center;justify-content:center}
.xg{position:absolute;border-right:1px solid #E1E1E1;border-bottom:1px solid #E1E1E1}
.xrow{position:absolute;left:0;width:100%}
.xc{position:absolute;top:0;display:flex;align-items:center;padding:0 12px;font-size:33px;border-right:1px solid #E1E1E1;border-bottom:1px solid #E1E1E1;white-space:nowrap;overflow:hidden}
.xc.n{justify-content:flex-end;font-family:Arial,NotoThai}
.xc.xhd{background:#E2EFDA;font-weight:700;font-size:29px;justify-content:center}
.xc .tx{display:inline-block}
.xsel{position:absolute;border:3px solid #217346;pointer-events:none}
.xsel i{position:absolute;right:-6px;bottom:-6px;width:9px;height:9px;background:#217346;border:1px solid #fff}
.xs{position:absolute;left:0;width:100%;background:#F3F2F1;border-top:1px solid #D4D4D4;display:flex;align-items:center;gap:22px;padding-left:20px;font-size:21px;color:#666}
.xs .tab{background:#fff;color:#217346;font-weight:700;padding:8px 26px 8px;border-bottom:4px solid #217346;font-size:22px}
.xs .pl{width:30px;height:30px;border-radius:50%;border:1px solid #999;display:flex;align-items:center;justify-content:center;font-family:Arial;font-size:22px}
.xb{position:absolute;left:0;width:100%;background:#F3F2F1;display:flex;align-items:center;justify-content:space-between;padding:0 20px;font-size:19px;color:#666}
.xnote{position:absolute;left:44px;font-family:NotoThai,Arial;font-size:24px;color:rgba(255,255,255,.7)}
.xpill{position:absolute;left:0;width:1080px;text-align:center;font-family:Kanit}
.xpill span{display:inline-block;background:#fff;color:#1E1433;font-weight:800;font-size:52px;border-radius:40px;padding:6px 38px 14px;box-shadow:0 12px 30px rgba(0,0,0,.45)}
.xpill.big span{font-size:78px;padding:6px 46px 18px}
.xpill b{color:#16A34A}
.xpill.red span{background:#FFC7CE;color:#9C0006}
/* หน้าต่างไฟล์ย่อย */
.mw{position:absolute;width:470px;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 18px 44px rgba(0,0,0,.5);font-family:NotoThai,Arial,sans-serif;color:#222}
.mw *{box-sizing:border-box}
.mw .mt{height:52px;background:#217346;color:#fff;display:flex;align-items:center;gap:10px;padding-left:14px;font-size:24px}
.mw .mh{display:flex;height:34px;background:#F3F3F3;border-bottom:1px solid #C8C8C8;font-family:Arial;font-size:19px;color:#555}
.mw .mh div,.mw .mr div{display:flex;align-items:center;border-right:1px solid #E1E1E1}
.mw .mh div{justify-content:center}
.mw .mr{display:flex;height:62px;border-bottom:1px solid #E1E1E1;font-size:29px}
.mw .mr div{padding:0 12px}
.mw .mr .rn{background:#F3F3F3;justify-content:center;font-family:Arial;font-size:19px;color:#555;padding:0}
.mw .mr.xhd div:not(.rn){background:#E2EFDA;font-weight:700;font-size:26px}
.mw .mr .n{justify-content:flex-end;font-family:Arial,NotoThai}
"""


class Sheet:
    """หน้าต่าง Excel หนึ่งบาน: filled = เซลล์ที่มีค่าตั้งแต่ต้นฉาก, J = คำสั่งแอนิเมชัน (เวลาเดียวกับคลิป)"""

    def __init__(self, p, t0, t1, filled, sel0, fbar0, fname="ยอดขายรายสินค้า.xlsx", fills=None):
        self.p, self.t0, self.t1, self.J = p, t0, t1, []
        self.filled, self.fills = set(filled), dict(fills or {})
        self.fb = [(t0, sel0, fbar0)]          # (เวลา, ชื่อเซลล์, ข้อความในแถบสูตร)
        self.sel0, self.fname, self.anim = sel0, fname, {}
        self.cur = []                         # (เวลา, x, y) ลูกศรเมาส์ในหน้าต่าง

    def cursor(self, t, x, y): self.cur.append((t, x, y))

    def cid(self, c, r): return f"{self.p}{c}{r}"

    def text(self, c, r): return HEAD[c] if r == 1 else DATA.get(r, {}).get(c, "")

    def select(self, ref, t):
        c, r = ref[0], int(ref[1:])
        self.J.append(f'tl.set("#{self.p}sel",{{left:{colx(c) - 2},top:{rowy(r) - 2},width:{colw(c) + 3},height:{RH + 3}}},{t:.2f});')

    def type(self, c, r, t, fbar=None):
        """เลือกเซลล์ -> พิมพ์ทีละตัว (ข้อความโผล่ในแถบสูตรด้วย)"""
        s = self.text(c, r)
        d = max(0.16, min(0.5, 0.045 * len(s)))
        self.select(f"{c}{r}", t - 0.06)
        self.cursor(t - 0.1, colx(c) + colw(c) * 0.55, rowy(r) + RH * 0.62)
        self.anim[(c, r)] = (t, d, len(s))
        self.fb.append((t - 0.06, f"{c}{r}", fbar or s))
        if r == 1:
            self.J.append(f'tl.to("#{self.cid(c, r)}",{{backgroundColor:"#E2EFDA",duration:0.15}},{t:.2f});')
        return t + d

    def fill(self, c, r, t, col):
        bg, fg = col
        self.J.append(f'tl.to("#{self.cid(c, r)}",{{backgroundColor:"{bg}",color:"{fg}",duration:0.2}},{t:.2f});')

    def html(self):
        p = self.p
        h = [f'<div class="xw" id="{p}w" style="left:{X0}px;top:{Y0}px;width:{WW}px;height:{WH}px">']
        h.append(f'<div class="xt" style="height:{TB}px"><span class="ic">{ICON_SHEET}</span><span class="nm">{self.fname} - Excel</span>'
                 f'<span class="ctl"><span>&#8212;</span><span>&#9744;</span><span>&#10005;</span></span></div>')
        tabs = ["ไฟล์", "หน้าแรก", "แทรก", "สูตร", "ข้อมูล", "รีวิว", "มุมมอง"]
        h.append(f'<div class="xm" style="top:{TB}px;height:{MT}px">' + "".join(
            f'<span class="{"xon" if t == "หน้าแรก" else ""}">{t}</span>' for t in tabs) + '</div>')
        h.append(f'<div class="xr" style="top:{TB + MT}px;height:{RB}px">'
                 f'<div class="bt">{IC["paste"]}วาง</div><div class="sep"></div>'
                 f'<div class="biu"><b>B</b><i>I</i><u>U</u></div><div class="sep"></div>'
                 f'<div class="bt">{IC["sum"]}ผลรวม</div><div class="bt" id="{p}srt">{IC["sort"]}เรียงลำดับ</div>'
                 f'<div class="bt">{IC["filter"]}ตัวกรอง</div><div class="bt">{IC["chart"]}แผนภูมิ</div></div>')
        nb = "".join(f'<span id="{p}nb{k}">{ref}</span>' for k, (_, ref, _) in enumerate(self.fb))
        ft = "".join(f'<span id="{p}ft{k}">{txt}</span>' for k, (_, _, txt) in enumerate(self.fb))
        h.append(f'<div class="xf" style="top:{TB + MT + RB}px;height:{FB}px"><div class="nb">{nb}</div><div class="fx">fx</div><div class="ft">{ft}</div></div>')
        h.append(f'<div class="xh" style="left:0;top:{GY}px;width:{RN}px;height:{CH}px"></div>')
        for c in COLS:
            h.append(f'<div class="xh" style="left:{colx(c)}px;top:{GY}px;width:{colw(c)}px;height:{CH}px">{c}</div>')
        for r in range(1, NR + 1):
            h.append(f'<div class="xh" style="left:0;top:{rowy(r)}px;width:{RN}px;height:{RH}px">{r}</div>')
            for c in COLS:
                h.append(f'<div class="xg" style="left:{colx(c)}px;top:{rowy(r)}px;width:{colw(c)}px;height:{RH}px"></div>')
        for r in (1, 2, 3):
            h.append(f'<div class="xrow" id="{p}r{r}" style="top:{rowy(r)}px;height:{RH}px">')
            for c in COLS:
                s = self.text(c, r)
                cls = "xhd" if r == 1 else ("n" if c != "A" else "")
                bg, fg = self.fills.get((c, r), ("#E2EFDA" if r == 1 and (c, r) in self.filled else "#fff", "#222"))
                show = (c, r) in self.filled or (c, r) in self.anim
                h.append(f'<div class="xc {cls}" id="{self.cid(c, r)}" style="left:{colx(c)}px;width:{colw(c)}px;height:{RH}px;background:{bg};color:{fg}">'
                         f'<span class="tx">{s if show else ""}</span></div>')
            h.append('</div>')
        c, r = self.sel0[0], int(self.sel0[1:])
        h.append(f'<div class="xsel" id="{p}sel" style="left:{colx(c) - 2}px;top:{rowy(r) - 2}px;width:{colw(c) + 3}px;height:{RH + 3}px"><i></i></div>')
        if self.cur:
            h.append(f'<svg id="{p}cur" style="position:absolute;left:0;top:0;width:46px;height:46px;z-index:5;filter:drop-shadow(0 3px 4px rgba(0,0,0,.35))" viewBox="0 0 24 24">'
                     '<path d="M4 2l15 11-6.5 1 3.5 7-3 1.5-3.5-7L4 20z" fill="#fff" stroke="#111" stroke-width="1.3"/></svg>')
        sy = GY + CH + NR * RH
        h.append(f'<div class="xs" style="top:{sy}px;height:{ST}px"><span style="font-family:Arial">&#9664;&nbsp;&nbsp;&#9654;</span>'
                 f'<span class="tab">ยอดขาย</span><span class="pl">+</span></div>')
        h.append(f'<div class="xb" style="top:{sy + ST}px;height:{SB}px"><span>พร้อม</span><span>100%</span></div>')
        h.append('</div>')
        return "".join(h)

    def js(self):
        J = [f'tl.fromTo("#{self.p}w",{{scale:0.94,opacity:0.6}},{{scale:1,opacity:1,duration:0.3,ease:"power2.out",immediateRender:false}},{self.t0:.2f});',
             f'tl.to("#{self.p}w",{{scale:1.05,y:-12,duration:{self.t1 - self.t0 - 0.3:.2f},ease:"none"}},{self.t0 + 0.3:.2f});']
        for (c, r), (t, d, n) in self.anim.items():
            sel = f"#{self.cid(c, r)} .tx"
            J.append(f'tl.set("{sel}",{{clipPath:"inset(0% 100% 0% 0%)"}},0);')
            J.append(f'tl.to("{sel}",{{clipPath:"inset(0% 0% 0% 0%)",duration:{d:.2f},ease:"steps({max(2, n)})"}},{t:.2f});')
        fb = sorted(self.fb, key=lambda x: x[0])
        order = {id(x): k for k, x in enumerate(self.fb)}
        for k, x in enumerate(fb):
            i = order[id(x)]
            nxt = fb[k + 1][0] if k + 1 < len(fb) else None
            for part in ("nb", "ft"):
                J.append(f'tl.set("#{self.p}{part}{i}",{{opacity:0}},0);')
                J.append(f'tl.set("#{self.p}{part}{i}",{{opacity:1}},{max(x[0], 0.001):.2f});')
                if nxt is not None:
                    J.append(f'tl.set("#{self.p}{part}{i}",{{opacity:0}},{nxt:.2f});')
        if self.cur:
            cur = sorted(self.cur)
            x0, y0 = WW * 0.8, WH * 0.75
            J.append(f'tl.set("#{self.p}cur",{{x:{x0:.0f},y:{y0:.0f}}},0);')
            pt, px, py = self.t0, x0, y0
            for t, x, y in cur:
                if t - pt > 0.05:
                    J.append(f'tl.fromTo("#{self.p}cur",{{x:{px:.0f},y:{py:.0f}}},{{x:{x:.0f},y:{y:.0f},duration:{min(t - pt, 0.9):.2f},ease:"power2.inOut",immediateRender:false}},{max(pt, t - 0.9):.2f});')
                pt, px, py = t, x, y
            # ค้างท้าย: ส่ายเบาๆ จนจบฉาก
            if self.t1 - pt > 0.4:
                J.append(f'tl.to("#{self.p}cur",{{x:{px + 40:.0f},y:{py + 30:.0f},duration:0.6,yoyo:true,repeat:{int((self.t1 - pt) / 0.6)},ease:"sine.inOut"}},{pt + 0.05:.2f});')
        return J + self.J


def scene(id_, t0, t1, inner):
    glow = (f'<div class="xglow" id="{id_}g0" style="left:-300px;top:200px"></div>'
            f'<div class="xglow" id="{id_}g1" style="left:500px;top:1100px;background:radial-gradient(circle,#FF5FA244,transparent 70%)"></div>')
    return {"id": id_, "start": round(t0, 2), "end": round(t1, 2), "html": f'<div class="g"><div class="scene"></div>{glow}{inner}</div>'}


def glow_js(id_, t0, t1):
    d = t1 - t0
    return [f'tl.fromTo("#{id_}g0",{{x:0,y:0}},{{x:420,y:260,duration:{d:.2f},ease:"sine.inOut",immediateRender:false}},{t0:.2f});',
            f'tl.fromTo("#{id_}g1",{{x:0,y:0}},{{x:-380,y:-300,duration:{d:.2f},ease:"sine.inOut",immediateRender:false}},{t0:.2f});']


def pill(id_, text, y, cls=""):
    return f'<div class="xpill {cls}" id="{id_}" style="top:{y}px"><span>{text}</span></div>'


def pill_in(id_, t):
    return [f'tl.set("#{id_}",{{opacity:0}},0);',
            f'tl.fromTo("#{id_}",{{y:24,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t:.2f});']


NOTE_Y = Y0 + WH + 14
NOTE = f'<div class="xnote" style="top:{NOTE_Y}px">*ตัวเลขสมมติ</div>'
PILL_Y = Y0 + WH + 70


def e1(t0, t1, t_names, t_a, t_b, t_pill):
    """ตัว A / ตัว B + ยอดขายที่พูดจริง"""
    s = Sheet("ea", t0, t1, filled=[("A", 1), ("B", 1)], sel0="A2", fbar0="")
    s.type("A", 2, t_names[0]); s.type("A", 3, t_names[1])
    s.type("B", 2, t_a); s.type("B", 3, t_b)
    s.select("B2", t_pill - 0.3)
    s.J.append(f'tl.set("#easel",{{height:{2 * RH + 3}}},{t_pill - 0.3:.2f});')
    inner = s.html() + pill("eap", "ยอดขาย A มากกว่า <b>3 เท่า</b>", PILL_Y)
    return scene("gx1", t0, t1, inner), s.js() + pill_in("eap", t_pill) + glow_js("gx1", t0, t1)


def e2(t0, t1, cols_t, t_f1, t_f2, t_f3, t_sort):
    """เพิ่มส่วนลด/ค่าส่ง/คืนของ -> สูตรกำไร -> เรียงใหม่ B ขึ้นบน"""
    filled = [("A", 1), ("B", 1)] + [(c, r) for r in (2, 3) for c in "AB"]
    s = Sheet("eb", t0, t1, filled=filled, sel0="B3", fbar0="300,000")
    for c, t in zip("CDE", cols_t):
        e = s.type(c, 1, t)
        e = s.type(c, 2, e + 0.08)
        s.type(c, 3, e + 0.08)
        s.fill(c, 2, e + 0.25, RED)
    s.type("F", 1, t_f1)
    s.type("F", 2, t_f2, fbar="=B2-C2-D2-E2")
    s.fill("F", 2, t_f2 + 0.35, RED)
    s.type("F", 3, t_f3, fbar="=B3-C3-D3-E3")
    s.fill("F", 3, t_f3 + 0.3, GREEN)
    s.cursor(t_sort - 0.32, 372, 150)
    s.J.append(f'tl.to("#ebsrt",{{backgroundColor:"#CDE6D0",duration:0.12,yoyo:true,repeat:1}},{t_sort - 0.3:.2f});')
    s.J.append(f'tl.to("#ebr3 .xc",{{boxShadow:"inset 0 0 0 9999px rgba(198,239,206,.15)",duration:0.3,yoyo:true,repeat:{max(1, int((t1 - t_sort - 0.7) / 0.3))},ease:"sine.inOut"}},{t_sort + 0.7:.2f});')
    s.J.append(f'tl.to("#ebsel",{{opacity:0,duration:0.1}},{t_sort - 0.1:.2f});')
    s.J.append(f'tl.to("#ebr2",{{y:{RH},duration:0.38,ease:"power2.inOut"}},{t_sort:.2f});')
    s.J.append(f'tl.to("#ebr3",{{y:{-RH},duration:0.38,ease:"power2.inOut"}},{t_sort:.2f});')
    s.J.append(f'tl.to("#ebr3 .xc",{{boxShadow:"inset 0 0 0 9999px rgba(198,239,206,.55)",duration:0.25}},{t_sort + 0.4:.2f});')
    inner = s.html() + NOTE + pill("ebp", "กำไรจริง <b>B &gt; A</b>", PILL_Y, "big")
    return scene("gx2", t0, t1, inner), s.js() + pill_in("ebp", t_sort + 0.4) + glow_js("gx2", t0, t1)


def mini(id_, name, x, y, rot, col, vals):
    rows = (f'<div class="mr xhd"><div class="rn" style="width:44px">1</div><div style="width:150px">สินค้า</div><div style="width:200px">{col}</div><div style="flex:1"></div></div>'
            + "".join(f'<div class="mr"><div class="rn" style="width:44px">{k + 2}</div><div style="width:150px">ตัว {n}</div>'
                      f'<div class="n" style="width:200px">{v}</div><div style="flex:1"></div></div>' for k, (n, v) in enumerate(zip("AB", vals))))
    head = '<div class="mh"><div style="width:44px"></div><div style="width:150px">A</div><div style="width:200px">B</div><div style="flex:1">C</div></div>'
    return (f'<div class="mw" id="{id_}" style="left:{x}px;top:{y}px;transform:rotate({rot}deg)">'
            f'<div class="mt">{ICON_SHEET}{name}</div>{head}{rows}</div>')


def e3(t0, t1, t_pops, t_apart, t_join):
    """ข้อมูลมีอยู่แล้วแต่อยู่คนละไฟล์ -> เอามาต่อกัน = ตารางเดียวที่เห็นว่า B ทำเงินจริง"""
    files = [("ยอดขาย.xlsx", "ยอดขาย", "B", (40, 370, -3)), ("ส่วนลด.xlsx", "ส่วนลด", "C", (570, 410, 3)),
             ("ค่าส่ง.xlsx", "ค่าส่ง", "D", (50, 750, 2)), ("คืนของ.xlsx", "คืนของ", "E", (560, 790, -2))]
    inner = "".join(mini(f"m{k}", n, x, y, r, col, [DATA[2][c], DATA[3][c]]) for k, (n, col, c, (x, y, r)) in enumerate(files))
    # ตารางรวม (สถานะสุดท้ายของฉาก 2: B อยู่บน กำไรมีสี)
    fills = {("C", 2): RED, ("D", 2): RED, ("E", 2): RED, ("F", 2): RED, ("F", 3): GREEN}
    s = Sheet("ec", t_join, t1, filled=[(c, r) for r in (1, 2, 3) for c in COLS], sel0="F2", fbar0="=B2-C2-D2-E2",
              fname="รวมข้อมูลทุกไฟล์.xlsx", fills=fills)
    sheet_html = s.html().replace(f'id="ecr2" style="top:{rowy(2)}px', f'id="ecr2" style="top:{rowy(3)}px') \
                         .replace(f'id="ecr3" style="top:{rowy(3)}px', f'id="ecr3" style="top:{rowy(2)}px')
    inner += f'<div id="ecwrap" style="position:absolute;inset:0">{sheet_html}</div>'
    inner += pill("ecp0", "อยู่คนละไฟล์ ไม่เคยเอามาต่อกัน", 1180, "red")
    J = ['tl.set("#ecwrap",{opacity:0},0);']
    for k, t in enumerate(t_pops):
        J.append(f'tl.set("#m{k}",{{opacity:0}},0);')
        J.append(f'tl.fromTo("#m{k}",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:"power2.out",immediateRender:false}},{t:.2f});')
        J.append(f'tl.to("#m{k}",{{y:-10,duration:0.6,yoyo:true,repeat:3,ease:"sine.inOut"}},{t + 0.3:.2f});')
    J += pill_in("ecp0", t_apart)
    for k, (_, _, _, (x, y, _)) in enumerate(files):
        J.append(f'tl.to("#m{k}",{{x:{300 - x},y:{630 - y},rotation:0,scale:0.5,opacity:0,duration:0.32,ease:"power2.in"}},{t_join - 0.3:.2f});')
    J.append(f'tl.to("#ecp0",{{opacity:0,duration:0.15}},{t_join - 0.3:.2f});')
    J.append(f'tl.fromTo("#ecwrap",{{scale:0.85,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"power2.out",immediateRender:false}},{t_join:.2f});')
    J.append(f'tl.to("#ecr3 .xc",{{boxShadow:"inset 0 0 0 9999px rgba(198,239,206,.6)",duration:0.3,yoyo:true,repeat:{max(1, int((t1 - t_join - 0.4) / 0.3))},ease:"sine.inOut"}},{t_join + 0.4:.2f});')
    inner += pill("ecp1", "ต่อกันแล้ว เห็นทันที <b>B ทำเงินจริง</b>", PILL_Y)
    J += pill_in("ecp1", t_join + 0.35)
    J.append(f'tl.to("#ecwrap",{{scale:1.04,duration:{max(0.3, t1 - t_join - 0.3):.2f},ease:"none"}},{t_join + 0.3:.2f});')
    return scene("gx3", t0, t1, inner), J + glow_js("gx3", t0, t1)
