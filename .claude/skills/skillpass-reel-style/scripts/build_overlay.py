"""plan.json -> โปรเจกต์ HyperFrames ที่มีแต่ "ชั้นกราฟิก" (พื้นหลังโปร่งใส) แล้วเรนเดอร์เป็นไฟล์โปร่งใส overlay.mov

ใช้:  python3 build_overlay.py plan.json --out work/hf [--render work/overlay.mov]
ชั้นกราฟิก (ล่าง -> บน): ฟิลเตอร์หรี่ภาพ (cards.dim) -> การ์ดข้อความ -> ข้อความตัวใหญ่ (pops) -> ซับล่าง -> โลโก้ -> ทรานสิชัน -> เอนด์การ์ด
ทุกอย่างอยู่บน timeline GSAP อันเดียวแบบ paused (เรนเดอร์ซ้ำได้เหมือนเดิมทุกครั้ง)
ข้อความไทยเรนเดอร์ด้วยเบราว์เซอร์ จึงสระ/วรรณยุกต์ซ้อนถูกต้อง (ffmpeg เครื่องนี้ไม่มี drawtext/libass)
"""
import argparse
import html
import json
import shutil
from pathlib import Path

from common import ASSETS, STYLE, W, H, FPS, load, run, probe

C, F, L, PM = STYLE["colors"], STYLE["fonts"], STYLE["layout"], STYLE["pop_motion"]
HL = {"grey": "#B9B0C6", "pink": C["brand_pink"], "orange": C["hl_orange"], "cream": C["hl_cream"], "lavender": C["hl_lavender"], "yellow": C["brand_yellow"],
      "white": C["text"]}


def esc(s):
    return html.escape(s, quote=True)


def line_html(text, hl, hl_color, typewriter, uid):
    """คืน (html, จำนวนตัวอักษร) ถ้า typewriter ให้ห่อทีละตัว"""
    parts = []
    if hl and hl in text:
        pre, post = text.split(hl, 1)
        parts = [(pre, None), (hl, hl_color), (post, None)]
    else:
        parts = [(text, None)]
    out, n = "", 0
    for seg, col in parts:
        style = f' style="color:{col}"' if col else ""
        if typewriter:
            chars = ""
            for ch in seg:
                # สระ/วรรณยุกต์ต้องอยู่ใน span ของพยัญชนะตัวหน้า ไม่งั้นสระลอย
                if chars and ch in "ิีึืุูั็่้๊๋์ํ" or ch in "ะาำๅ" and chars:
                    chars = chars[:-7] + ch + "</span>"
                    continue
                chars += f'<span class="c" data-i="{n}">{esc(ch)}</span>'
                n += 1
            out += f"<span{style}>{chars}</span>"
        else:
            out += f"<span{style}>{esc(seg)}</span>"
    return out, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("--out", required=True); ap.add_argument("--render")
    ap.add_argument("--draft", action="store_true")
    a = ap.parse_args()
    plan = load(a.plan)
    out = Path(a.out)
    (out / "assets/fonts").mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / "fonts").glob("*.ttf"):
        shutil.copy(f, out / "assets/fonts" / f.name)
    logo_src = ASSETS / "logo" / f"futureskill_logo_{plan.get('logo') or 'color_on_dark'}.png"
    shutil.copy(logo_src, out / "assets/logo.png")
    dur = plan["duration"]
    end_d = plan["endcard"]["dur"]
    total = round(dur + end_d, 3)
    ff = "".join(f"@font-face{{font-family:'{v['family']}';src:url('assets/fonts/{v['file']}');font-weight:{v['weight']};}}"
                 for v in F.values())
    els, js = [], []

    # ---------- ฉากกราฟิกที่เขียนเอง (plan.html = [{id,start,end,html,js:[...]}] + plan.css) ----------
    # อยู่ใต้ซับ/ซุปเปอร์/การ์ด (ใส่ก่อน = อยู่ล่าง) ใช้ทำ UI จำลอง กล่องติ๊ก/ล็อก แจ้งเตือนตัดบัตร ฯลฯ
    # js ใช้ตัวแปร tl (timeline หลัก) เวลาเป็นวินาทีของคลิป; อย่าใช้ fromTo กับของที่ต้องซ่อนก่อนเวลา (ใช้ tl.set opacity:0 ที่ 0)
    for h in plan.get("html", []):
        els.append(f'<div id="{h["id"]}" class="clip" data-start="{h["start"]}" data-duration="{round(h["end"] - h["start"], 3)}" '
                   f'data-track-index="1" style="position:absolute;inset:0{";z-index:" + str(h["z"]) if h.get("z") else ""}">{h["html"]}</div>')
        js.extend(h.get("js", []))   # "z": 1 = ให้ฉากนี้อยู่เหนือการ์ดราคา (เช่น จุดแสง/ไอคอนบนการ์ด)

    # ---------- การ์ด (พื้นหลังหรี่/ดำ + ข้อความกลางจอ) ----------
    for i, cd in enumerate(plan.get("cards", [])):
        s, d = cd["start"], round(cd["end"] - cd["start"], 3)
        lines, anims = "", []
        for j, ln in enumerate(cd["lines"]):
            col = HL.get(ln.get("color", "white"), ln.get("color", "#fff"))
            txt = esc(ln["text"])
            if ln.get("strike_at") is not None:  # เส้นขีดฆ่าวาดจากซ้ายไปขวาตามจังหวะพูด
                txt = (f'<span style="position:relative;display:inline-block">{txt}<i id="cd{i}k{j}" style="position:absolute;left:-3%;top:54%;'
                       f'width:106%;height:8px;border-radius:4px;background:#FF4D6D;transform-origin:left center;transform:scaleX(0)"></i></span>')
            lines += (f'<div id="cd{i}l{j}" style="font-family:Kanit;font-weight:{ln.get("weight", 600)};font-size:{ln.get("px", 100)}px;'
                      f'color:{col};line-height:1.15;margin:6px 0;opacity:0;text-shadow:0 6px 14px rgba(0,0,0,.6)">{txt}</div>')
            at = ln.get("at", s + 0.1 + 0.12 * j)
            an = ln.get("anim", "rise")
            el = f"#cd{i}l{j}"
            if an == "stamp":  # ตราประทับ: ใหญ่ -> ตกลงมาที่ขนาดจริง + สั่นเล็กน้อย
                anims.append(f'tl.fromTo("{el}",{{scale:2.4,rotation:-9,opacity:0}},{{scale:1,rotation:-3,opacity:1,duration:0.22,ease:"back.out(2)"}},{at});')
                anims.append(f'tl.fromTo("{el}",{{x:-7}},{{x:7,duration:0.05,yoyo:true,repeat:5,ease:"none"}},{round(at + 0.22, 3)});')
                anims.append(f'tl.to("{el}",{{x:0,duration:0.05}},{round(at + 0.56, 3)});')
            elif an == "pop":  # เด้งขึ้นแล้วหายใจเบาๆ
                anims.append(f'tl.fromTo("{el}",{{scale:0.5,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2.6)"}},{at});')
                anims.append(f'tl.to("{el}",{{scale:1.06,duration:0.4,yoyo:true,repeat:7,ease:"sine.inOut"}},{round(at + 0.4, 3)});')
            else:
                anims.append(f'tl.fromTo("{el}",{{y:36,opacity:0}},{{y:0,opacity:1,duration:{PM["rise_in_s"]},ease:"power2.out"}},{at});')
            if ln.get("strike_at") is not None:
                k = f"#cd{i}k{j}"
                anims.append(f'tl.to("{k}",{{scaleX:1,duration:0.28,ease:"power2.out"}},{ln["strike_at"]});')
                anims.append(f'tl.to("{el}",{{opacity:0.55,duration:0.2}},{ln["strike_at"]});')
        els.append(f'<div id="cd{i}" class="clip" data-start="{s}" data-duration="{d}" data-track-index="1" style="position:absolute;inset:0;'
                   f'background:rgba(8,8,24,{cd.get("dim", 0.88)});display:flex;flex-direction:column;align-items:center;'
                   f'justify-content:center;text-align:center;padding-top:{cd.get("shift_y", 0)}px">{lines}</div>')
        js.append(f'tl.fromTo("#cd{i}",{{backgroundColor:"rgba(8,8,24,0)"}},{{backgroundColor:"rgba(8,8,24,{cd.get("dim", 0.88)})",duration:0.15}},{s});')
        js.extend(anims)

    # ---------- การ์ดปกคอร์ส (ออกแบบเอง ไม่ใช่แคปหน้าเว็บ): ปกคอร์สลอยบนพื้นไล่สีแบรนด์ ตัดแข็งทีละปก ----------
    for i, cc in enumerate(plan.get("coursecards", [])):
        shutil.copy(ASSETS / "logo" / "futureskill_logo_color_on_dark.png", out / "assets/logo_dark.png")
        src = Path(cc["image"]); dst = f"assets/cc{i}{src.suffix}"
        shutil.copy(src, out / dst)
        iw_, ih_ = (lambda q: (q["width"], q["height"]))(probe(src))
        cw_ = cc.get("w", 900); ch_ = round(cw_ * ih_ / iw_)
        s0, d0 = cc["start"], round(cc["end"] - cc["start"], 3)
        els.append(f'<div id="cc{i}" class="clip" data-start="{s0}" data-duration="{d0}" data-track-index="1" style="position:absolute;inset:0;'
                   f'background:radial-gradient(ellipse 95% 40% at 50% 36%,rgba(111,49,250,.45) 0%,rgba(111,49,250,0) 100%),linear-gradient(180deg,#14082E 0%,#2B1250 100%)">'
                   f'<div class="ccw" style="position:absolute;left:{(W - cw_) // 2}px;top:{cc.get("y", 560)}px;width:{cw_}px;height:{ch_}px;transform:rotate({cc.get("tilt", -2)}deg)">'
                   f'<img src="{dst}" style="width:{cw_}px;height:{ch_}px;border-radius:30px;box-shadow:0 34px 70px rgba(0,0,0,.6),0 0 0 3px rgba(255,255,255,.12);display:block"></div>'
                   f'<div style="position:absolute;left:0;width:{W}px;top:{cc.get("y", 560) + ch_ + 60}px;text-align:center;color:#fff;font-family:Kanit;font-weight:700;'
                   f'font-size:42px;text-shadow:0 4px 12px rgba(0,0,0,.6)">{esc(cc.get("title", ""))}</div>'
                   + (f'<img src="assets/logo_dark.png" style="position:absolute;left:{(W - 400) // 2}px;top:{cc.get("logo_y", 300)}px;width:400px;height:{round(400 * 312 / 2000)}px">' if cc.get("logo", True) else "")
                   + '</div>')
        js.append(f'tl.fromTo("#cc{i} .ccw",{{scale:1}},{{scale:1.05,duration:{d0},ease:"none"}},{s0});')

    # ---------- ฉากมืดลงใต้ซุปเปอร์ (เช่นตอนซุปเปอร์ขึ้นบนภาพหน้าเว็บ) ----------
    for i, dm in enumerate(plan.get("dims", [])):
        els.append(f'<div class="clip" data-start="{dm["start"]}" data-duration="{round(dm["end"] - dm["start"], 3)}" data-track-index="1" '
                   f'style="position:absolute;inset:0;background:rgba(0,0,0,{dm.get("opacity", 0.35)})"></div>')

    # ---------- ป้ายชื่อ (เช่นชื่อผู้สอนตอนขึ้นรูปบุคคล): ตัวขาวขอบมืดบาง ไม่มีกล่อง ตัดแข็ง ----------
    for i, tg in enumerate(plan.get("tags", [])):
        d_ = round(tg["end"] - tg["start"], 3)
        els.append(f'<div id="tg{i}" class="clip" data-start="{tg["start"]}" data-duration="{d_}" data-track-index="2" '
                   f'style="position:absolute;left:0;width:{W}px;top:{tg.get("y", 1290)}px;text-align:center;font-family:Kanit;color:#fff;'
                   f'text-shadow:0 5px 12px rgba(0,0,0,.7);-webkit-text-stroke:4px rgba(10,6,25,.8);paint-order:stroke fill">'
                   f'<div style="font-weight:700;font-size:46px;line-height:1.2">{esc(tg["name"])}</div>'
                   f'<div style="font-weight:500;font-size:34px;color:#D8B8F8;line-height:1.2">{esc(tg.get("sub", ""))}</div></div>')

    # ---------- ซุปเปอร์ (บรีฟโฆษณา): 2-5 คำ คำหลักใหญ่ 2 เท่าของคำรอง สไตล์เดียวกับป้าย คุณ/เขา แถบทึบ ตัดแข็ง ----------
    SU = L["super"]
    for i, sp in enumerate(plan.get("supers", [])):
        s, d = sp["start"], round(sp["end"] - sp["start"], 3)
        if d < SU.get("min_hold_s", 0.8) - 1e-6:
            print(f"!! ซุปเปอร์ {i} อยู่บนจอ {d}s น้อยกว่า {SU.get('min_hold_s', 0.8)}s")
        if "big" in sp:
            nw = len((sp["big"] + " " + sp.get("small", "")).split())
            if nw > SU.get("max_words", 5): print(f"!! ซุปเปอร์ {i} มี {nw} คำ (เกิน {SU.get('max_words', 5)})")
            big = f'<div class="sl"><span class="sb{" k" if sp.get("key") else ""}{" " + sp["cls"] if sp.get("cls") else ""}">{esc(sp["big"])}</span></div>'
            small = f'<div class="sl"><span class="ss">{esc(sp["small"])}</span></div>' if sp.get("small") else ""
            lines = (big + small) if sp.get("small_below") else (small + big)
        else:  # รูปแบบเก่า: lines + hl
            lines = ""
            for ln in sp["lines"][:2]:
                h = esc(ln)
                if sp.get("hl") and sp["hl"] in ln:
                    h = esc(ln).replace(esc(sp["hl"]), f'<b style="color:{HL[sp.get("hl_color", "yellow")]}">{esc(sp["hl"])}</b>', 1)
                lines += f'<div class="sl"><span>{h}</span></div>'
        els.append(f'<div id="su{i}" class="clip sup" data-start="{s}" data-duration="{d}" data-track-index="2" '
                   f'style="top:{sp.get("y", SU["y_center"])}px;font-size:{round(SU["small_px"] * sp.get("scale", 1.0))}px">{lines}</div>')
        if not sp.get("instant", True):
            js.append(f'tl.fromTo("#su{i}",{{y:{SU["rise_px"]},opacity:0}},{{y:0,opacity:1,duration:{PM["rise_in_s"]},ease:"power2.out"}},{s});')
            js.append(f'tl.to("#su{i}",{{opacity:0,duration:{PM["fade_out_s"]}}},{round(s + d - PM["fade_out_s"], 3)});')

    # ---------- ป้ายหัวข้อด้านบนการ์ดเทียบ (บอกว่ากำลังเทียบงานอะไร) ----------
    for i, cp in enumerate(plan.get("compares", [])):
        if cp.get("label") and not cp.get("bars"):
            lb = cp["label"]
            els.append(f'<div class="clip lbl" data-start="{cp["start"]}" data-duration="{round(cp["end"] - cp["start"], 3)}" data-track-index="2" '
                       f'style="top:{lb.get("y", L["label"]["y"])}px"><span>{esc(lb["text"])}</span></div>')

    # ---------- การ์ดเทียบ คุณ vs เขา ----------
    # แบบแท่ง (bars: true): แท่งยาว = ใช้เวลานาน แท่งสั้น = เร็ว ให้เห็นความต่างทันที (เทียบสัดส่วนจริง เช่น 20 นาที : ทั้งบ่าย ~ 1 : 12)
    for i, cp in enumerate(plan.get("compares", [])):
        s, d = cp["start"], round(cp["end"] - cp["start"], 3)
        if cp.get("bars"):
            BW = cp.get("bar_max", 560)
            rows = ""
            for k_, r_ in enumerate(cp["rows"]):
                tone = "hot" if r_.get("tone") == "hot" else "mute"
                bw = max(70, round(BW * r_["bar"]))
                rows += (f'<div id="cp{i}r{k_}" class="br"><span class="bl {tone}">{esc(r_["tag"])}</span>'
                         f'<span class="trk" style="width:{BW}px"><i class="bar {tone}" style="width:{bw}px"></i></span>'
                         f'<span class="bv {tone}">{esc(r_["text"])}</span></div>')
            head = f'<div class="bh">{esc(cp["label"]["text"])}</div>' if cp.get("label") else ""
            foot = f'<div class="bf"><span>{esc(cp["foot"]["text"])}</span></div>' if cp.get("foot") else ""
            els.append(f'<div id="cp{i}" class="clip cmpb" data-start="{s}" data-duration="{d}" data-track-index="2" '
                       f'style="top:{cp.get("y", 1130)}px">{head}{rows}{foot}</div>')
            js.append(f'tl.set("#cp{i} .bf",{{opacity:0}},0);')
            for k, r_ in enumerate(cp["rows"]):
                show = round(s + r_.get("show", 0), 3)       # แถว+ราง โผล่ก่อน ให้คนอ่านรู้ว่ามีสองแถวเทียบกัน
                at = round(s + r_.get("at", 0), 3)           # แท่งเริ่มวิ่ง + ค่าขึ้น
                fill = r_.get("fill_s", 0.3)
                js.append(f'tl.set("#cp{i}r{k}",{{opacity:0}},0);')
                js.append(f'tl.set("#cp{i}r{k}",{{opacity:1}},{show});')
                js.append(f'tl.set("#cp{i}r{k} .bv",{{opacity:0}},0);')
                js.append(f'tl.set("#cp{i}r{k} .bv",{{opacity:1}},{at});')
                js.append(f'tl.fromTo("#cp{i}r{k} .bar",{{scaleX:0.001}},{{scaleX:1,duration:{fill},ease:"{r_.get("ease", "power1.out")}"}},{at});')
            if cp.get("foot"):
                js.append(f'tl.set("#cp{i} .bf",{{opacity:1}},{round(s + cp["foot"].get("at", 0), 3)});')
            continue
        rows = ""
        for r in cp["rows"]:
            tone = "hot" if r.get("tone") == "hot" else "mute"
            rows += (f'<div class="cr"><em class="tag {tone}">{esc(r["tag"])}</em>'
                     f'<span class="val {tone}">{esc(r["text"])}</span></div>')
        foot = f'<div class="cf"><span>{esc(cp["foot"]["text"])}</span></div>' if cp.get("foot") else ""
        els.append(f'<div id="cp{i}" class="clip cmp" data-start="{s}" data-duration="{d}" data-track-index="2" '
                   f'style="top:{cp.get("y", L["compare"]["y_center"])}px">{rows}{foot}</div>')
        js.append(f'tl.set("#cp{i} .cr,#cp{i} .cf",{{opacity:0}},0);')
        for k, r in enumerate(cp["rows"]):
            js.append(f'tl.set("#cp{i} .cr:nth-child({k + 1})",{{opacity:1}},{round(s + r.get("at", 0), 3)});')
        if cp.get("foot"):
            js.append(f'tl.set("#cp{i} .cf",{{opacity:1}},{round(s + cp["foot"].get("at", 0), 3)});')

    # ---------- ข้อความตัวใหญ่ ----------
    for i, p in enumerate(plan.get("pops", [])):
        s, d = p["start"], round(p["end"] - p["start"], 3)
        font = F[p.get("font", "pop")]
        px = L["pop"]["font_px_big"] if p.get("size", "big") == "big" else L["pop"]["font_px_mid"]
        col = HL.get(p.get("hl", "orange"))
        tw = bool(p.get("typewriter"))
        body, idx = "", 0
        for k, ln in enumerate(p["lines"]):
            h, n = line_html(ln, p.get("highlight") if (p.get("highlight") or "") in ln else None, col, tw, f"p{i}")
            if tw:  # ใส่ index ต่อเนื่องข้ามบรรทัด
                import re
                h = re.sub(r'data-i="(\d+)"', lambda m: f'data-i="{int(m.group(1)) + idx}"', h)
            idx += n
            body += f'<div class="pl">{h}</div>'
        y = p.get("y", L["pop"]["y_center"])
        els.append(f'<div id="pp{i}" class="clip pop" data-start="{s}" data-duration="{d}" data-track-index="2" '
                   f'style="top:{y}px;font-family:{font["family"]};font-weight:{font["weight"]};font-size:{px}px;'
                   f'font-style:{"italic" if font["italic"] else "normal"}">{body}</div>')
        if tw:
            cps = PM["typewriter_chars_per_s"]
            js.append(f'tl.set("#pp{i} .c",{{opacity:0}},0);')
            for k in range(idx):
                js.append(f'tl.set("#pp{i} .c[data-i=\\"{k}\\"]",{{opacity:1}},{round(s + k / cps, 3)});')
        else:
            js.append(f'tl.fromTo("#pp{i} .pl",{{y:{PM["rise_px"]},opacity:0}},{{y:0,opacity:1,duration:{PM["rise_in_s"]},'
                      f'ease:"power2.out",stagger:0.08}},{s});')

    # ---------- ซับล่าง ----------
    S = L["sub"]
    for c in plan["captions"]:
        d = round(c["end"] - c["start"], 3)
        if d <= 0:
            continue
        els.append(f'<div class="clip sub" data-start="{c["start"]}" data-duration="{d}" data-track-index="3" '
                   f'style="top:{S["box_top"]}px"><span>{esc(c["text"])}</span></div>')

    # ---------- โลโก้มุมขวาบน ----------
    lg = L["logo"]
    logo_from = plan.get("logo_from", 0.2)
    if plan.get("logo") is not None:
        lw0, lh0 = (lambda i: (i["width"], i["height"]))(probe(logo_src))
        lh = round(lg["width"] * lh0 / lw0)
        # .clip ให้กล่องเต็มจอ -> ต้องกำหนดกว้าง/สูงของกล่องโลโก้เอง ไม่งั้นภาพถูกยืดเป็นเส้นยาว
        els.append(f'<div id="logo" class="clip" data-start="{logo_from}" data-duration="{round(dur - logo_from, 3)}" data-track-index="4" '
                   f'style="position:absolute;left:{lg["x_right"] - lg["width"]}px;top:{lg["y_top"]}px;width:{lg["width"]}px;height:{lh}px">'
                   f'<img src="assets/logo.png" style="width:{lg["width"]}px;height:{lh}px;display:block"></div>')
        js.append(f'tl.fromTo("#logo",{{opacity:0}},{{opacity:{lg["opacity"]},duration:0.3}},{logo_from});')

    # ---------- ทรานสิชัน ----------
    T = STYLE["transitions"]
    for i, tr in enumerate(plan.get("transitions", [])):
        t, kind = tr["t"], tr.get("type", "flash")
        if kind == "flash":
            # ไลท์ลีค: แสงอุ่นไหลเข้าจากมุมหนึ่ง โปร่งใสตรงกลาง เห็นภาพข้างล่างตลอด (ไม่ใช่สีทึบเต็มจอ) สั้น ~0.3 วิ
            d = T["flash"]["dur_s"]
            ang = tr.get("corner", ["12% 88%", "88% 12%", "10% 20%", "90% 85%"][i % 4])
            els.append(f'<div id="tr{i}" class="clip" data-start="{round(max(0, t - d), 3)}" data-duration="{round(2 * d, 3)}" data-track-index="5" '
                       f'style="position:absolute;inset:0;background:radial-gradient(ellipse 85% 60% at {ang},rgba(255,236,190,.95) 0%,rgba(255,150,60,.75) 22%,'
                       f'rgba(255,60,140,.45) 45%,rgba(255,60,140,0) 78%)"></div>')
            js.append(f'tl.fromTo("#tr{i}",{{opacity:0,scale:1.0}},{{opacity:1,scale:1.12,duration:{d * 0.45},ease:"power2.in",transformOrigin:"{ang}"}},{round(t - d * 0.45, 3)});')
            js.append(f'tl.to("#tr{i}",{{opacity:0,scale:1.3,duration:{d * 0.9},ease:"power2.out"}},{t});')
        elif kind == "ring":
            d = T["ring"]["dur_s"]
            els.append(f'<div id="tr{i}" class="clip" data-start="{round(max(0, t - d / 2), 3)}" data-duration="{round(d * 1.5, 3)}" data-track-index="5" '
                       f'style="position:absolute;inset:0;overflow:hidden"><div class="ring"></div><div class="disc"></div></div>')
            js.append(f'tl.fromTo("#tr{i} .ring",{{scale:0.1,opacity:1}},{{scale:3.2,opacity:0.9,duration:{d},ease:"power2.in"}},{round(t - d / 2, 3)});')
            js.append(f'tl.fromTo("#tr{i} .disc",{{opacity:0}},{{opacity:1,duration:{d * 0.3},ease:"power2.in"}},{round(t - d * 0.25, 3)});')
            js.append(f'tl.to("#tr{i} .disc",{{opacity:0,duration:{d * 0.6}}},{round(t + d * 0.05, 3)});')
        elif kind == "whip":
            d = T["whip"]["dur_s"]
            els.append(f'<div id="tr{i}" class="clip" data-start="{round(max(0, t - d), 3)}" data-duration="{round(2 * d, 3)}" data-track-index="5" '
                       f'style="position:absolute;inset:0;overflow:hidden"><div class="whip"></div></div>')
            js.append(f'tl.fromTo("#tr{i} .whip",{{x:-{W * 1.2},opacity:1}},{{x:{W * 1.2},opacity:1,duration:{2 * d},ease:"power2.inOut"}},{round(t - d, 3)});')
        elif kind == "tiles":
            d = T["tiles"]["dur_s"]
            tiles = "".join(f'<i style="left:{c * W // 6}px;top:{r * H // 8}px"></i>' for r in range(8) for c in range(6))
            els.append(f'<div id="tr{i}" class="clip tiles" data-start="{round(max(0, t - d), 3)}" data-duration="{round(2 * d, 3)}" data-track-index="5" '
                       f'style="position:absolute;inset:0">{tiles}</div>')
            js.append(f'tl.set("#tr{i} i",{{opacity:0}},0);')
            js.append(f'tl.to("#tr{i} i",{{opacity:1,duration:{d * 0.5},stagger:{{each:{d * 0.5 / 48},from:"random"}}}},{round(t - d, 3)});')
            js.append(f'tl.to("#tr{i} i",{{opacity:0,duration:{d * 0.5},stagger:{{each:{d * 0.5 / 48},from:"random"}}}},{t});')

    # ---------- เอนด์การ์ด ----------
    ec = STYLE["endcard"]
    of = plan["endcard"].get("offer")
    if of:
        # การ์ดปิดแบบข้อเสนอ (บรีฟ A3): ชื่อสินค้า + ป้ายลด + ราคาเต็มขีดฆ่าตัวเล็ก + ราคาลดตัวใหญ่สีชมพู + ปุ่ม + บรรทัดล่าง
        shutil.copy(ASSETS / "logo" / "futureskill_logo_color_on_dark.png", out / "assets/logo_dark.png")
        # ไม่มีราคาเต็ม ("was" ว่าง) = บรรทัด oo เป็นข้อความธรรมดา; "after" = บรรทัดใต้ราคา (เช่น ตกเดือนละ 499 บาท) แล้วดันปุ่มลง
        oo_html = (f'<div class="oo">{of["was_label"]} <s>{esc(of["was"])}</s> {of["was_unit"]}</div>' if of.get("was")
                   else f'<div class="oo" style="color:#fff">{esc(of.get("was_label", ""))}</div>')
        oa_html = f'<div class="oa">{esc(of["after"])}</div>\n' if of.get("after") else ""
        top = {"obt": 1290, "ofoot": 1470}
        dy = lambda k: f' style="top:{top[k] + 90}px"' if of.get("after") else ""
        els.append(f'''<div id="end" class="clip offer" data-start="{dur}" data-duration="{end_d}" data-track-index="6">
<img src="assets/logo_dark.png" class="ol" style="width:520px;height:{round(520 * 312 / 2000)}px">
<div class="ot">{esc(of["title"])}</div>
<div class="ob">{esc(of["badge"])}</div>
{oo_html}
<div class="on">{esc(of["now_label"])}</div>
<div class="op"><span>{esc(of["now"])}</span><small>{esc(of["now_unit"])}</small></div>
{oa_html}<div class="obt"{dy("obt")}>{esc(of["button"])}</div>
<div class="ofoot"{dy("ofoot")}>{esc(of["foot"])}</div></div>''')
        js.append(f'tl.fromTo("#end > *",{{y:20,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"power2.out",stagger:0.09}},{dur});')
    else:
        shutil.copy(ASSETS / "logo" / "futureskill_icon_color.png", out / "assets/icon.png")
        shutil.copy(ASSETS / "logo" / "futureskill_wordmark_on_dark.png", out / "assets/wordmark.png")
        iw, ww = ec["icon_w"], ec["wordmark_w"]
        # เอนด์การ์ดตามคลิปอ้างอิง: ไอคอนอยู่บน ชื่อ FutureSkill อยู่ล่าง ตรงกลางจอ พื้นเข้ม + แสงม่วงมุมขวาล่าง
        els.append(f'<div id="end" class="clip" data-start="{dur}" data-duration="{end_d}" data-track-index="6" style="position:absolute;inset:0;'
                   f'background:radial-gradient(ellipse 70% 38% at 88% 100%,{C["card_glow"]} 0%,rgba(155,63,234,0) 100%),linear-gradient(180deg,#080828 0%,{C["card_bg"]} 70%)">'
                   f'<img src="assets/icon.png" style="position:absolute;left:{(W - iw) // 2}px;top:{ec["icon_top"]}px;width:{iw}px;height:{round(iw * 313 / 324)}px">'
                   f'<img src="assets/wordmark.png" style="position:absolute;left:{(W - ww) // 2}px;top:{ec["wordmark_top"]}px;width:{ww}px;height:{round(ww * 312 / 1660)}px"></div>')
    js.append(f'tl.fromTo("#end",{{opacity:0}},{{opacity:1,duration:{ec["fade_s"]}}},{dur});')

    plain = "plain" if plan.get("text_style") == "plain" else ""
    SU_SMALL, SU_BIG, LBL_PX = L["super"]["small_px"], L["super"]["big_px"], L["label"]["font_px"]
    page = f"""<!doctype html>
<html lang="th"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
{ff}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:transparent}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:transparent}}
.pop{{position:absolute;left:0;width:{W}px;text-align:center;transform:translateY(-50%);color:{C["text"]};
  line-height:{L["pop"]["line_gap"]};text-shadow:0 6px 18px {C["shadow"]},0 2px 4px {C["shadow"]}}}
.pl{{white-space:nowrap}}
.cur{{display:inline-block;width:0;position:relative}}
.sub{{position:absolute;left:0;width:{W}px;text-align:center}}
.sub span{{display:inline-block;background:{C["sub_box"]};border-radius:{S["radius"]}px;padding:{(S["box_h"] - 56) // 2}px {S["pad_x"]}px;
  font-family:NotoThai;font-weight:400;font-size:{S["font_px"]}px;line-height:56px;color:#fff;white-space:nowrap}}
.sup{{position:absolute;left:0;width:1080px;text-align:center;transform:translateY(-50%);font-family:Kanit;font-weight:600;color:#fff}}
.sl{{margin:8px 0}}
.ss{{font-weight:700;font-size:1em}}
.sb{{font-weight:900;font-size:{SU_BIG / SU_SMALL:.4f}em;line-height:1.15}}
.lbl{{position:absolute;left:0;width:1080px;text-align:center;font-family:Kanit;font-weight:700;font-size:{LBL_PX}px;color:#fff}}
.lbl span{{display:inline-block;background:{C["super_band"]};border-radius:14px;padding:6px 28px 12px}}
.sl span{{display:inline-block;background:{C["super_band"]};border-radius:16px;padding:8px 30px 16px;line-height:1.25;white-space:nowrap}}
.cmp{{position:absolute;left:0;width:1080px;transform:translateY(-50%);display:flex;flex-direction:column;align-items:center;gap:18px}}
.cr{{display:flex;align-items:center;gap:20px}}
.tag{{font-style:normal;font-family:Kanit;font-weight:700;font-size:46px;color:#fff;padding:6px 26px 12px;border-radius:14px;min-width:150px;text-align:center}}
.tag.mute{{background:{C["tag_mute"]}}}.tag.hot{{background:{C["brand_magenta"]}}}
.val{{font-family:Kanit;font-weight:900;font-size:92px;color:#fff;background:{C["super_band"]};border-radius:16px;padding:0 30px 10px;line-height:1.2}}
.val.hot{{color:{C["brand_pink"]}}}
.cf span{{display:inline-block;font-family:Kanit;font-weight:700;font-size:62px;color:#fff;background:{C["brand_magenta"]};border-radius:16px;padding:6px 34px 14px}}
.offer{{position:absolute;inset:0;text-align:center;color:#fff;font-family:Kanit;background:radial-gradient(ellipse 80% 40% at 50% 28%,#6F31FA55 0%,rgba(111,49,250,0) 100%),linear-gradient(180deg,#14082E 0%,#482269 100%)}}
.offer > *{{position:absolute;left:0;width:1080px}}
.offer .ol{{left:280px;width:520px;top:320px}}
.ot{{top:455px;font-weight:900;font-size:104px;line-height:1.1}}
.ob{{top:715px;left:330px!important;width:420px!important;background:{C["brand_magenta"]};border-radius:60px;font-weight:700;font-size:70px;padding-bottom:12px}}
.oo{{top:838px;font-weight:600;font-size:54px;color:#B9B0C6}}
.oo s{{font-size:54px;color:#B9B0C6}}
.on{{top:918px;font-weight:600;font-size:60px}}
.op{{top:980px;font-weight:900;font-size:270px;color:{C["brand_pink"]};line-height:1.1}}
.op small{{font-size:80px;font-weight:700;color:#fff;margin-left:14px}}
.obt{{top:1290px;left:200px!important;width:680px!important;height:140px;line-height:130px;background:#fff;color:#482269;border-radius:70px;font-weight:700;font-size:66px}}
.oa{{top:1268px;font-weight:700;font-size:62px;color:#fff}}
.ofoot{{top:1470px;font-weight:600;font-size:46px;color:#B9B0C6}}
/* รูปแบบตัวอักษรตามคลิปตัวอย่าง (text_style: "plain"): ไม่มีแถบหลังตัวหนังสือ ขาว Kanit หนา คำเน้นสีส้ม เงานุ่ม + ขอบมืดบางให้อ่านออกบนพื้นสว่าง (บรีฟอนุญาต "ขอบมืด") */
.plain .sup,.plain .cmp,.plain .lbl{{text-shadow:0 6px 14px rgba(0,0,0,.6);-webkit-text-stroke:5px rgba(10,6,25,.85);paint-order:stroke fill}}
.plain .sl span,.plain .lbl span{{background:none;padding:0}}
.plain .sb.k{{color:{C["hl_orange"]}}}
.plain .val{{background:none;padding:0}}
.plain .tag{{background:none;padding:0;color:#fff;opacity:.9;min-width:0;font-size:44px}}
.plain .cr{{align-items:baseline;gap:18px;justify-content:center}}
.plain .cmp{{gap:6px}}
.plain .tag.hot{{color:{C["hl_orange"]};opacity:1}}
.plain .val.hot{{color:{C["hl_orange"]}}}
.plain .cf span{{background:none;padding:0;color:{C["brand_pink"]}}}
.cmpb{{position:absolute;left:60px;width:960px;transform:translateY(-50%);font-family:Kanit;color:#fff;text-shadow:0 6px 14px rgba(0,0,0,.6);-webkit-text-stroke:5px rgba(10,6,25,.85);paint-order:stroke fill}}
.cmpb .bh{{font-weight:700;font-size:54px;text-align:center;margin-bottom:26px}}
.cmpb .br{{display:flex;align-items:center;gap:22px;margin:14px 0}}
.cmpb .bl{{width:120px;text-align:right;font-weight:700;font-size:50px}}
.cmpb .trk{{display:block;height:46px;border-radius:23px;background:rgba(255,255,255,.18);border:3px solid rgba(10,6,25,.55);box-sizing:border-box}}
.cmpb .bar{{display:block;height:46px;border-radius:23px;transform-origin:0 50%;box-shadow:0 6px 16px rgba(0,0,0,.5);border:4px solid rgba(10,6,25,.85);box-sizing:border-box}}
.cmpb .bar.mute{{background:rgba(255,255,255,.92)}}.cmpb .bar.hot{{background:{C["hl_orange"]}}}
.cmpb .bv{{font-weight:900;font-size:78px;white-space:nowrap}}
.cmpb .bl.hot,.cmpb .bv.hot{{color:{C["hl_orange"]}}}
.cmpb .bf{{text-align:center;margin-top:22px}}
.cmpb .bf span{{font-weight:900;font-size:66px;color:{C["brand_pink"]}}}
.ring{{position:absolute;left:{W // 2 - 300}px;top:{H // 2 - 300}px;width:600px;height:600px;border-radius:50%;border:26px solid #fff;
  box-shadow:0 0 90px 30px rgba(255,200,255,.9)}}
.disc{{position:absolute;inset:0;background:radial-gradient(circle at 50% 50%,#fff 0%,#fff 55%,rgba(255,255,255,.0) 100%)}}
.whip{{position:absolute;top:0;left:0;width:{W}px;height:{H}px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.85) 50%,rgba(255,255,255,0));filter:blur(18px)}}
{plan.get('css', '')}
#root .tiles i{{position:absolute;width:{W // 6 + 1}px;height:{H // 8 + 1}px;background:#fff}}
</style></head><body>
<div id="root" class="{plain}" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{''.join(els)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["main"] = tl;
document.fonts.ready.then(()=>{{
  for (const f of ["700 60px Kanit","900 60px Kanit","400 40px NotoThai"]) if (!document.fonts.check(f)) throw new Error("font failed: "+f);
}});
</script></body></html>
"""
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "meta.json").write_text(json.dumps({"id": "skillpass-overlay", "name": "skillpass-overlay"}), encoding="utf-8")
    (out / "hyperframes.json").exists() or (out / "hyperframes.json").write_text("{}", encoding="utf-8")
    print(f"เขียน {out/'index.html'} ความยาว {total}s  ซับ {len(plan['captions'])}  ข้อความใหญ่ {len(plan.get('pops', []))}  ทรานสิชัน {len(plan.get('transitions', []))}")
    if a.render:
        run(["npx", "--yes", "hyperframes", "render", str(out), "--format", "mov", "-o", a.render, "--fps", str(FPS),
             "--quality", "draft" if a.draft else "delivery", "--quiet"])
        print("เรนเดอร์แล้ว:", a.render)


if __name__ == "__main__":
    main()
