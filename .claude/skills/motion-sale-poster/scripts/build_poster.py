"""Build a HyperFrames project for one motion sale poster in the Skill Pass AI brand look
(near-black + purple/pink glow, glass cards, gradient words, offer dock that never leaves).

Usage:
    python build_poster.py --spec poster.json --out temp/motion-sale-poster/<name>/hf

poster.json (see examples/skillpass_ai_retarget.json):
    top          {name, tag}                       top line: "Skill Pass AI • คอร์สเรียน AI ออนไลน์ ครบ 250+ คอร์ส" + logo right
    dock         {old, new, unit, tag, cta, foot}  price glass box + gradient CTA pill + small line; on screen 100 %
    beats        played in order; beat 0 is on screen at frame 0 and comes back at the end (seamless loop)
      title  : {chip_pre, chip, chip_post, head, head_grad, screen}  urgency chip + 2-line headline + laptop showing a real page (scrolls)
      tools  : {label, head, head_grad, tools:[3-5 of chatgpt claude codex gemini n8n copilot cursor lovable]}
      cards  : {label, head, head_grad, images:[4 real covers]}
      ticket : {label, head, head_grad, big, small}   coupon prints out of a slot
      steps  : {label, head, head_grad, items:[2-4 lines]}   01 / 02 / 03 list with gradient numbers
    `head_grad` = the words painted with the purple->pink gradient (brand ads always colour the key words).
Writes <out>/index.html + assets/, and <out>/../beats.json (times for SFX + QA).
"""
import argparse, html, json, os, shutil, subprocess

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, "config.json")))
W, H = CFG["output"]["width"], CFG["output"]["height"]
C, L, Z, M = CFG["colors"], CFG["layout"], CFG["sizes_px"], CFG["motion"]
BAR = 60 / CFG["music"]["bpm"] * 4
DUR = CFG["output"]["duration_s"]
LOOK = {"accent": "pink", "bg": "glow", "cover": "tools", "worry": "bubble", "transition": "sweep"}  # set from spec["look"]
TOOL_NAMES = {"chatgpt": "ChatGPT", "claude": "Claude", "codex": "Codex", "gemini": "Gemini", "n8n": "n8n",
              "copilot": "Copilot", "cursor": "Cursor", "lovable": "Lovable"}


def y(pct):
    return round(H * pct / 100)


def esc(s):
    return html.escape(str(s))


def copy_img(src, out, name, width=900, crop_h=None):
    ext = ".png" if src.lower().endswith(".png") else ".jpg"
    dst = os.path.join(out, "assets", "img", name + ext)
    vf = f"scale='min({width},iw)':-2"
    if crop_h:  # keep the top part of a tall page screenshot
        vf = f"crop=iw:'min(ih,iw*{crop_h})':0:0,{vf}"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vf", vf, "-q:v", "3", dst], check=True)
    return "assets/img/" + name + ext


def head(b, cls="hd"):
    g = f' <span class="gr">{esc(b["head_grad"])}</span>' if b.get("head_grad") else ""
    return f'<div class="{cls} e">{esc(b["head"])}{g}</div>'


def label(b):
    if not b.get("label"):
        return ""
    thai = any("\u0e00" <= ch <= "\u0e7f" for ch in b["label"])  # letter-spacing breaks Thai marks apart
    return f'<div class="lbl{" th" if thai else ""} e"><span class="dot"></span>{esc(b["label"])}</div>'


def beat_html(i, b, out):
    t = b["type"]
    if t == "title":
        scr = copy_img(b["screen"], out, f"b{i}_scr", 900, crop_h=1.7) if b.get("screen") else ""
        chip = (f'<div class="chiprow e"><span class="hg">⏳</span> {esc(b.get("chip_pre", ""))} '
                f'<span class="chip">{esc(b["chip"])}</span> {esc(b.get("chip_post", ""))}</div>')
        def fit(txt):  # shrink a headline line so it fits 940 px (Thai marks above/below don't take width)
            base = sum(1 for ch in txt if not ("\u0e31" == ch or "\u0e34" <= ch <= "\u0e3a" or "\u0e47" <= ch <= "\u0e4e"))
            return min(Z["head_big"], int(940 / (base * 0.6)))
        hd = (f'<div class="big e" style="font-size:{fit(b["head"])}px">{esc(b["head"])}</div>'
              f'<div class="big gr2 e" style="font-size:{fit(b["head_grad"])}px">{esc(b["head_grad"])}</div>')
        if b.get("calendar"):  # month grid, every day stamped (e.g. "ฟรี")
            cal = b["calendar"]
            heads = "".join(f'<b>{d}</b>' for d in cal.get("weekdays", ["จ", "อ", "พ", "พฤ", "ศ", "ส", "อา"]))
            cells = '<i class="cc empty"></i>' * cal["first_weekday"]
            for dday in range(1, cal["days"] + 1):
                st = f'<em class="stp">{esc(cal["stamp"])}</em>' if dday >= cal.get("from_day", 1) else ""
                cells += f'<i class="cc"><span>{dday}</span>{st}</i>'
            return (chip + hd + f'<div class="cal e"><div class="calh">{esc(cal["title"])}</div><div class="calw">{heads}</div>'
                    f'<div class="calg">{cells}</div><i class="calsheen"></i></div>')
        if b.get("tools"):  # product shot = real AI-tool tiles + one line (no laptop)
            tiles = ""
            for n in b["tools"][:5]:
                shutil.copy(os.path.join(SK, "assets", "tools", n + ".svg"), os.path.join(out, "assets", "tools", n + ".svg"))
                tiles += f'<div class="tile sm e"><img src="assets/tools/{n}.svg"/><span>{TOOL_NAMES[n]}</span></div>'
            return chip + hd + f'<div class="tiles trow fl">{tiles}</div><div class="tsub e">{esc(b.get("sub", ""))}</div>'
        lap = (f'<div class="lap e"><div class="fl"><div class="lid"><div class="bar"><i></i><i></i><i></i><span>futureskill.co</span></div>'
               f'<div class="scr"><img class="scrimg" src="{scr}"/></div></div><div class="base"></div></div></div>')
        return chip + hd + lap
    if t == "tools":
        tiles = ""
        for n in b["tools"][:5]:
            shutil.copy(os.path.join(SK, "assets", "tools", n + ".svg"), os.path.join(out, "assets", "tools", n + ".svg"))
            tiles += f'<div class="tile e"><img src="assets/tools/{n}.svg"/><span>{TOOL_NAMES[n]}</span></div>'
        return label(b) + head(b) + f'<div class="tiles fl">{tiles}</div>'
    if t == "cards":
        imgs = [copy_img(p, out, f"b{i}_{k}", 700) for k, p in enumerate(b["images"][:4])]
        return label(b) + head(b) + '<div class="grid fl">' + "".join(f'<img class="card e" src="{p}"/>' for p in imgs) + "</div>"
    if t == "ticket":
        return (label(b) + head(b) + '<div class="slot e"></div><div class="tkclip"><div class="tk">'
                f'<div class="tkbig">{esc(b["big"])}</div><div class="tksm">{esc(b["small"])}</div>'
                '<div class="tkcut l"></div><div class="tkcut r"></div><div class="tkdash"></div></div></div>')
    if t == "steps":
        rows = "".join(f'<div class="st"><span class="sn">{k + 1:02d}</span>{esc(s)}</div>' for k, s in enumerate(b["items"][:4]))
        return label(b) + head(b) + f'<div class="steps">{rows}</div>'
    if t == "scene":  # picture-first beat: one short caption + one big moving picture (user 2026-11-30: "ตัวหนังสือเยอะเกิน")
        k = b["kind"]
        def fitc(txt):
            base = sum(1 for ch in txt if not ("\u0e31" == ch or "\u0e34" <= ch <= "\u0e3a" or "\u0e47" <= ch <= "\u0e4e"))
            return min(124, int(940 / (base * 0.6)))
        cap = f'<div class="scap e" style="font-size:{fitc(b["caption"])}px">{esc(b["caption"])}</div>'
        if k == "calendar_stamp":
            dots = "".join('<i></i>' for _ in range(35))
            v = (f'<div class="sv e"><div class="dcal fl"><div class="dring"><i></i><i></i><i></i><i></i></div>'
                 f'<div class="dhead">{esc(b["month"])}</div><div class="ddots">{dots}</div></div>'
                 f'<div class="stamp"><span>{esc(b["stamp"])}</span></div></div>')
        elif k == "months_fan":
            hot = f'<div class="mhot fl"><b>{esc(b["months"][0])}</b><span>{esc(b["first_tag"])}</span></div>'
            cards = "".join(f'<div class="mf"><b>{esc(m)}</b></div>' for m in b["months"][1:])
            v = f'<div class="sv e">{hot}<div class="mdeal">{cards}</div></div>'
        elif k == "coins":
            coins = "".join(f'<i class="coin" style="bottom:{j * 16}px"></i>' for j in range(24))
            v = (f'<div class="sv e"><div class="cstack">{coins}</div>'
                 f'<div class="bigcoin"><span>{esc(b["coin"])}</span><small>{esc(b.get("coin_unit", ""))}</small></div></div>')
        elif k == "clock":
            img = copy_img(b["image"], out, f"b{i}_ph", 600) if b.get("image") else ""
            ph = f'<div class="ph2 fl"><div class="phs"><img src="{img}"/><div class="play">▶</div><div class="pbar"><i class="pfill"></i></div></div></div>' if img else ""
            v = (f'<div class="sv e clockv">{ph}<div class="ring big"><svg viewBox="0 0 240 240"><defs><linearGradient id="rg{i}" x1="0" x2="1">'
                 f'<stop offset="0" stop-color="{C["grad_a"]}"/><stop offset="1" stop-color="{C["grad_b"]}"/></linearGradient></defs>'
                 f'<circle cx="120" cy="120" r="100" class="rbg"/><circle cx="120" cy="120" r="100" class="rfg" stroke="url(#rg{i})"/></svg>'
                 f'<div class="rt"><b>{esc(b["ring"])}</b><span>{esc(b["ring_unit"])}</span></div></div></div>')
        elif k == "wall":
            imgs = [copy_img(p, out, f"b{i}_w{j}", 420) for j, p in enumerate(b["images"][:24])]
            per = max(1, len(imgs) // 4)  # every picture once (the same picture twice confuses the renderer)
            col = lambda c: "".join(f'<img src="{imgs[c * per + r]}"/>' for r in range(per))
            v = '<div class="sv e wallv"><div class="wall">' + "".join(f'<div class="wcol c{c}">{col(c)}</div>' for c in range(4)) + "</div></div>"
        else:
            raise SystemExit(f"unknown scene kind {k}")
        return cap + v
    if t == "worry":
        v = b["visual"]
        if LOOK["worry"] == "chat":
            q = (f'<div class="wq chat e"><i class="wav">?</i><div class="wbody"><span class="typ"><i></i><i></i><i></i></span>'
                 f'<span class="wtx">{esc(b["worry"])}</span></div></div>')
        else:
            q = f'<div class="wq e"><span class="wqm">“</span>{esc(b["worry"])}<span class="wqm">”</span><i class="strk"></i></div>'
        top = (label(b) + q +
               f'<div class="wa ans" style="font-size:{120 if len(b["answer"]) <= 13 else 96}px">{esc(b["answer"])}</div><div class="ws ans">{esc(b["answer_small"])}</div>')
        k = v["kind"]
        if k == "bars":
            rows = "".join(f'<div class="brow"><span class="bl">{esc(a)}</span><div class="btrack"><div class="bfill" style="width:{w}%"></div>'
                           f'<span class="bv">{esc(val)}</span></div></div>' for (a, val), w in zip(v["rows"], (100, 52, 16)))
            vis = f'<div class="vis bars">{rows}</div>'
        elif k == "phone":
            img = copy_img(v["image"], out, f"b{i}_ph", 700)
            vis = (f'<div class="vis phonev"><div class="ph fl"><div class="phs"><img src="{img}"/><div class="play">▶</div>'
                   f'<div class="pbar"><i class="pfill"></i></div><div class="phl">{esc(v.get("caption", ""))}</div></div></div>'
                   f'<div class="ring"><svg viewBox="0 0 240 240"><defs><linearGradient id="rg{i}" x1="0" x2="1"><stop offset="0" stop-color="{C["grad_a"]}"/><stop offset="1" stop-color="{C["grad_b"]}"/></linearGradient></defs>'
                   f'<circle cx="120" cy="120" r="100" class="rbg"/><circle cx="120" cy="120" r="100" class="rfg" stroke="url(#rg{i})"/></svg>'
                   f'<div class="rt"><b>{esc(v["ring"])}</b><span>{esc(v["ring_unit"])}</span></div></div></div>')
        elif k == "path":
            imgs = [copy_img(p, out, f"b{i}_p{j}", 500) for j, p in enumerate(v["images"][:3])]
            nodes = "".join(f'<div class="pn"><img src="{p}"/><span class="pnum">{j + 1:02d}</span></div>' for j, p in enumerate(imgs))
            vis = f'<div class="vis pathv"><i class="pline"></i><div class="pnodes">{nodes}</div><div class="pchip">✦ {esc(v["chip"])}</div></div>'
        elif k == "months":
            first, rest = v["items"][0], v["items"][1:]
            cells = "".join(f'<i class="mc">{esc(m)}</i>' for m in rest)
            vis = (f'<div class="vis monthsv"><div class="mhero"><b>{esc(first[0])}</b><span>{esc(first[1])}</span></div>'
                   f'<div class="mgrid">{cells}</div><div class="mcap">{esc(v.get("caption", ""))}</div></div>')
        elif k == "stack":
            imgs = [copy_img(p, out, f"b{i}_s{j}", 420) for j, p in enumerate(v["images"][:8])]
            vis = '<div class="vis stackv">' + "".join(f'<img class="sc" src="{p}"/>' for p in imgs) + "</div>"
        else:
            raise SystemExit(f"unknown visual {k}")
        return top + vis
    raise SystemExit(f"unknown beat type {t}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    out = a.out
    LOOK.update(spec.get("look", {}))
    acc = CFG["looks"]["accent"][LOOK["accent"]]
    C.update(grad_a=acc[0], grad_b=acc[1], glow1=acc[2], glow2=acc[3])
    for sub in ("img", "tools", "logo"):
        os.makedirs(os.path.join(out, "assets", sub), exist_ok=True)
    shutil.copytree(os.path.join(SK, "assets", "fonts"), os.path.join(out, "assets", "fonts"), dirs_exist_ok=True)
    shutil.copy(spec.get("logo") or os.path.join(SK, "assets/logo/futureskill_logo_color_on_dark.png"), os.path.join(out, "assets/logo/logo.png"))

    global DUR
    beats = spec["beats"]
    bars = spec.get("bars", {})  # optional {"first":2,"each":2,"return":1}; default = config (15 s)
    first = bars.get("first", CFG["beats"]["first_hold_bars"]) * BAR
    each = bars.get("each", CFG["beats"]["bars_each"]) * BAR
    ret_at = first + (len(beats) - 1) * each
    ret_bars = bars.get("return", CFG["beats"].get("return_bars"))
    if ret_bars is not None:
        DUR = round(ret_at + ret_bars * BAR, 4)
    if ret_at > DUR - 0.9:  # the returning cover needs at least ~0.9 s to settle
        raise SystemExit(f"too many beats for {DUR}s: use at most {int((DUR - 1.2 - first) / each) + 1}, or set bars.return")
    sched = [(0, 0.0, first)] + [(k, first + (k - 1) * each, first + k * each) for k in range(1, len(beats))] + [(0, ret_at, DUR)]

    st, sb = y(L["stage_top"]), y(L["stage_bottom"])
    sm = L["side_margin_px"]
    gr = f"background:linear-gradient(90deg,{C['grad_a']},{C['grad_b']},{C['grad_a']});background-size:200% 100%;-webkit-background-clip:text;background-clip:text;color:transparent"
    glass = f"background:{C['glass_bg']};border:2px solid {C['glass_border']}"
    css = f"""
@font-face{{font-family:'Anuphan';src:url('assets/fonts/Anuphan.ttf');font-weight:100 700}}
@font-face{{font-family:'PJS';src:url('assets/fonts/PlusJakartaSans.ttf');font-weight:200 800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{C['bg']}}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:'PJS','Anuphan';color:{C['text']};background:{C['bg']}}}
.glow{{position:absolute;border-radius:50%;filter:blur(90px);opacity:.55}}
#g1{{width:900px;height:900px;left:-260px;top:620px;background:{C['glow1']}}}
#g2{{width:760px;height:760px;left:520px;top:980px;background:{C['glow2']};opacity:.38}}
#g3{{width:700px;height:520px;left:180px;top:60px;background:{C['glow3']};opacity:.22}}
#arc{{position:absolute;left:-300px;top:1080px;width:1680px;height:700px;border-radius:50%;border-top:3px solid rgba(201,184,255,.28)}}
#floor{{position:absolute;left:0;top:{y(62)}px;width:{W}px;height:{H}px;background:linear-gradient(180deg,rgba(11,9,18,0) 0%,rgba(11,9,18,.75) 30%,{C['bg']} 70%)}}
#top{{position:absolute;left:{sm-20}px;right:{sm-20}px;top:{y(L['top_bar'])}px;height:60px;display:flex;align-items:center;gap:14px;font-size:{Z['top_line']}px;white-space:nowrap}}
#top b{{font-weight:800}} #top .tdot{{width:14px;height:14px;border-radius:50%;background:{C['lilac']}}} #top .tt{{color:{C['lilac']};font-family:'Anuphan';font-weight:600}}
#top img{{margin-left:auto;height:38px}}
#top.solo{{justify-content:center}} #top.solo img{{margin-left:0;height:46px}}
#stage{{position:absolute;left:0;top:{st}px;width:{W}px;height:{sb-st}px}}
.beat{{position:absolute;inset:0;opacity:0}}
.gr{{{gr}}}
.lbl{{position:absolute;left:0;width:{W}px;top:20px;text-align:center;font-weight:700;font-size:{Z['label']}px;letter-spacing:.28em;color:{C['lilac']};text-transform:uppercase}}
.lbl.th{{letter-spacing:0;font-family:'Anuphan';font-size:{Z['label']+6}px}}
.lbl .dot{{display:inline-block;width:12px;height:12px;border-radius:50%;margin:0 16px 4px 0;background:linear-gradient(90deg,{C['grad_a']},{C['grad_b']})}}
.hd{{position:absolute;left:{sm}px;width:{W-2*sm}px;top:78px;text-align:center;font-family:'Anuphan';font-weight:700;font-size:{Z['head']}px;line-height:1.32}}
.hd .gr{{display:block}}
.chiprow{{position:absolute;left:0;width:{W}px;top:6px;text-align:center;font-family:'Anuphan';font-weight:700;font-size:{Z['chip']}px;line-height:1.5}}
.chip{{display:inline-block;padding:0 34px 6px;border-radius:30px;background:linear-gradient(90deg,{C['grad_a']},{C['grad_b']},{C['grad_a']});background-size:200% 100%;line-height:1.45}}
.hg{{font-size:{Z['chip']-8}px}}
.big{{position:absolute;left:0;width:{W}px;text-align:center;font-family:'Anuphan';font-weight:700;font-size:{Z['head_big']}px;line-height:1.3;top:118px}}
.big.gr2{{top:300px;{gr}}}
.lap{{position:absolute;left:{(W-860)//2}px;top:540px;width:860px;perspective:1400px}}
.lid{{width:860px;height:470px;border-radius:24px;background:#16141d;border:3px solid #4a4656;padding:12px;transform:rotateX(6deg);
  box-shadow:0 0 60px rgba(155,92,255,.45),0 30px 60px rgba(0,0,0,.6);overflow:hidden}}
.bar{{height:30px;display:flex;align-items:center;gap:8px;padding:0 10px;background:#24212d;border-radius:12px 12px 0 0;font-size:16px;color:{C['muted']}}}
.bar i{{width:11px;height:11px;border-radius:50%;background:#5b566a}} .bar span{{margin-left:16px}}
.scr{{height:404px;overflow:hidden;border-radius:0 0 12px 12px;background:#0b0912}}
.scrimg{{width:100%;display:block}}
.base{{width:960px;height:26px;margin-left:-50px;border-radius:0 0 40px 40px;background:linear-gradient(180deg,#d9d7e0,#8c8996)}}
.tiles{{position:absolute;left:{sm}px;width:{W-2*sm}px;top:380px;display:flex;flex-wrap:wrap;justify-content:center;gap:28px;perspective:1300px}}
.tile{{width:270px;height:270px;border-radius:40px;{glass};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;
  box-shadow:inset 0 1px 0 {C['glass_hi']},0 18px 40px rgba(0,0,0,.45),0 0 34px rgba(155,92,255,.25)}}
.tile img{{width:120px;height:120px}} .tile span{{font-weight:700;font-size:{Z['tile_label']}px}}
.grid{{position:absolute;left:{sm}px;width:{W-2*sm}px;top:340px;display:grid;grid-template-columns:1fr 1fr;gap:24px;perspective:1400px}}
.card{{width:100%;border-radius:22px;border:2px solid {C['glass_border']};box-shadow:0 0 30px rgba(155,92,255,.35),0 18px 36px rgba(0,0,0,.5)}}
.slot{{position:absolute;left:{(W-880)//2}px;top:330px;width:880px;height:56px;border-radius:28px;background:linear-gradient(180deg,#3a3646,#1a1822);
  box-shadow:inset 0 -10px 0 #0b0912,0 0 40px rgba(155,92,255,.5)}}
.tkclip{{position:absolute;left:{(W-800)//2}px;top:358px;width:800px;height:560px;overflow:hidden}}
.tk{{position:absolute;left:0;top:0;width:800px;height:520px;border-radius:0 0 34px 34px;
  background:linear-gradient(180deg,#f7f3ff,#e3d6fb);color:#1D1730;text-align:center;padding-top:70px;box-shadow:0 30px 60px rgba(0,0,0,.5)}}
.tkbig{{font-weight:800;font-size:200px;line-height:1.05;{gr}}}
.tksm{{font-family:'Anuphan';font-weight:700;font-size:46px;margin-top:10px;color:#2B2442}}
.tkdash{{position:absolute;left:40px;right:40px;top:400px;border-top:4px dashed rgba(43,36,66,.25)}}
.tkcut{{position:absolute;top:380px;width:44px;height:44px;border-radius:50%;background:{C['bg']}}} .tkcut.l{{left:-22px}} .tkcut.r{{right:-22px}}
.steps{{position:absolute;left:{sm+30}px;width:{W-2*sm-60}px;top:420px}}
.st{{display:flex;align-items:center;gap:34px;padding:34px 0 40px;border-bottom:2px solid rgba(201,184,255,.18);font-family:'Anuphan';font-weight:600;font-size:{Z['step_text']}px}}
.sn{{font-family:'PJS';font-weight:800;font-size:{Z['step_num']}px;width:96px;{gr}}}
#price{{position:absolute;left:{sm}px;width:{W-2*sm}px;top:{y(L['price_top'])}px;height:{y(L['price_h'])}px;border-radius:34px;{glass};
  display:flex;flex-direction:column;align-items:center;justify-content:center;overflow:hidden;box-shadow:inset 0 1px 0 {C['glass_hi']},0 0 40px rgba(155,92,255,.28)}}
.prod{{display:flex;align-items:center;gap:16px;white-space:nowrap;padding-bottom:4px}}
.prod b{{font-weight:800;font-size:{Z['prod_name']}px}} .prod i{{width:10px;height:10px;border-radius:50%;background:{C['lilac']}}}
.prod span{{font-family:'Anuphan';font-weight:600;font-size:{Z['prod_tag']}px;color:{C['lilac']}}}
.prow{{display:flex;align-items:center;justify-content:center;gap:22px;margin-top:-6px}}
.psep{{width:82%;height:2px;margin:10px 0 0;background:linear-gradient(90deg,rgba(201,184,255,0),rgba(201,184,255,.45),rgba(201,184,255,0))}}
.pold{{font-weight:600;font-size:{Z['price_old']}px;color:{C['muted']};text-decoration:line-through;text-decoration-thickness:4px}}
.pnew{{font-weight:800;font-size:{Z['price_new']}px;letter-spacing:-.02em}}
.punit{{font-family:'Anuphan';font-weight:700;font-size:{Z['price_unit']}px;margin-left:-8px}}
.pdiv{{width:3px;height:90px;background:rgba(255,255,255,.6)}}
.ptag{{font-family:'Anuphan';font-weight:700;font-size:{Z['price_tag']}px}}
.shine{{position:absolute;top:-60px;left:-260px;width:140px;height:400px;transform:rotate(20deg);
  background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.22),rgba(255,255,255,0))}}
#cta{{position:absolute;left:{sm+20}px;width:{W-2*sm-40}px;top:{y(L['cta_top'])}px;height:{y(L['cta_h'])}px;border-radius:60px;overflow:hidden;
  background:linear-gradient(90deg,{C['grad_a']},{C['grad_b']},{C['grad_a']});background-size:200% 100%;display:flex;align-items:center;justify-content:center;
  font-family:'Anuphan';font-weight:700;font-size:{Z['cta']}px;box-shadow:0 0 40px rgba(242,32,121,.45),0 14px 30px rgba(0,0,0,.4)}}
#cta span{{padding-bottom:6px}}
#foot{{position:absolute;left:0;width:{W}px;top:{y(L['foot_top'])}px;text-align:center;font-family:'Anuphan';font-weight:500;font-size:{Z['foot']}px;color:{C['muted']}}}
.tile.sm{{width:150px;height:170px;border-radius:30px;gap:12px}} .tile.sm img{{width:70px;height:70px}} .tile.sm span{{font-size:28px}}
.trow{{top:560px;flex-wrap:nowrap;gap:16px}}
.tsub{{position:absolute;left:0;width:{W}px;top:820px;text-align:center;font-family:'Anuphan';font-weight:700;font-size:56px;color:{C['text_soft']}}}
.wq{{position:absolute;left:{sm+40}px;width:{W-2*sm-80}px;top:90px;text-align:center;font-family:'Anuphan';font-weight:600;font-size:60px;line-height:1.4;
  padding:22px 30px 30px;border-radius:40px;{glass};color:{C['text_soft']};overflow:hidden}}
.wqm{{color:{C['lilac']};font-family:'PJS';font-weight:800;margin:0 8px}}
.strk{{position:absolute;left:40px;right:40px;top:52%;height:7px;border-radius:4px;background:{C['grad_b']};transform-origin:0 50%}}
.wa{{position:absolute;left:0;width:{W}px;top:270px;text-align:center;font-family:'PJS','Anuphan';font-weight:800;font-size:120px;line-height:1.3;{gr}}}
.ws{{position:absolute;left:{sm}px;width:{W-2*sm}px;top:440px;text-align:center;font-family:'Anuphan';font-weight:600;font-size:44px;line-height:1.4;color:{C['text_soft']}}}
.vis{{position:absolute;left:{sm}px;width:{W-2*sm}px;top:560px;height:430px}}
.brow{{display:flex;align-items:center;gap:24px;margin:18px 0 34px}}
.bl{{width:170px;text-align:right;font-family:'Anuphan';font-weight:700;font-size:40px;color:{C['muted']}}}
.btrack{{position:relative;flex:1;height:96px;border-radius:24px;{glass}}}
.bfill{{position:absolute;left:0;top:0;bottom:0;border-radius:22px;background:linear-gradient(90deg,{C['grad_a']},{C['grad_b']});transform-origin:0 50%;opacity:.9}}
.bv{{position:absolute;right:28px;top:8px;font-weight:800;font-size:58px}}
.phonev{{display:flex;align-items:center;justify-content:center;gap:70px}}
.ph{{width:300px;height:420px;border-radius:44px;background:#16141d;border:3px solid #4a4656;padding:14px;box-shadow:0 0 50px rgba(155,92,255,.45)}}
.phs{{position:relative;width:100%;height:100%;border-radius:32px;overflow:hidden;background:#0b0912}}
.phs img{{width:100%;display:block;margin-top:40px}}
.play{{position:absolute;left:50%;top:95px;transform:translate(-50%,-50%);width:70px;height:70px;border-radius:50%;background:rgba(0,0,0,.55);text-align:center;line-height:70px;font-size:30px}}
.pbar{{position:absolute;left:18px;right:18px;top:200px;height:8px;border-radius:4px;background:rgba(255,255,255,.2)}}
.pfill{{position:absolute;left:0;top:0;bottom:0;width:100%;border-radius:4px;background:{C['grad_b']};transform-origin:0 50%;transform:scaleX(.05)}}
.phl{{position:absolute;left:18px;right:18px;top:230px;font-family:'Anuphan';font-weight:600;font-size:24px;line-height:1.45;color:{C['text_soft']}}}
.ring{{position:relative;width:300px;height:300px}} .ring svg{{width:100%;height:100%;transform:rotate(-90deg)}}
.rbg{{fill:none;stroke:rgba(201,184,255,.18);stroke-width:18}} .rfg{{fill:none;stroke-width:18;stroke-linecap:round;stroke-dasharray:628;stroke-dashoffset:628}}
.rt{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.rt b{{font-weight:800;font-size:110px;line-height:1}} .rt span{{font-family:'Anuphan';font-weight:700;font-size:40px;color:{C['lilac']}}}
.pathv .pline{{position:absolute;left:120px;right:120px;top:110px;height:6px;border-radius:3px;background:linear-gradient(90deg,{C['grad_a']},{C['grad_b']});transform-origin:0 50%}}
.pnodes{{position:absolute;left:0;right:0;top:0;display:flex;justify-content:space-between}}
.pn{{position:relative;width:280px}} .pn img{{width:100%;border-radius:18px;border:2px solid {C['glass_border']};box-shadow:0 0 30px rgba(155,92,255,.4)}}
.pnum{{position:absolute;left:-14px;top:-24px;width:68px;height:68px;border-radius:50%;background:linear-gradient(135deg,{C['grad_a']},{C['grad_b']});font-weight:800;font-size:30px;text-align:center;line-height:68px}}
.pchip{{position:absolute;left:0;right:0;top:260px;margin:0 auto;width:max-content;padding:14px 40px 20px;border-radius:40px;{glass};font-family:'Anuphan';font-weight:700;font-size:42px;color:{C['text_soft']}}}
.stackv{{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;padding-top:30px}}
.sc{{width:100%;border-radius:14px;border:2px solid {C['glass_border']};box-shadow:0 10px 24px rgba(0,0,0,.5)}}
.beam{{position:absolute;top:-420px;width:170px;height:{H+400}px;transform:rotate(16deg);transform-origin:50% 0;filter:blur(18px);
  background:linear-gradient(180deg,{C['grad_a']}88 0%,{C['grad_b']}33 45%,rgba(0,0,0,0) 80%)}}
.cal{{position:absolute;left:{(W-820)//2}px;top:500px;width:820px;padding:14px 20px 18px;border-radius:34px;{glass};overflow:hidden}}
.calh{{text-align:center;font-family:'Anuphan';font-weight:700;font-size:34px;margin-bottom:4px}}
.calw,.calg{{display:grid;grid-template-columns:repeat(7,1fr);gap:6px}}
.calw b{{text-align:center;font-family:'Anuphan';font-weight:600;font-size:24px;color:{C['muted']};padding-bottom:2px}}
.cc{{position:relative;height:54px;border-radius:14px;background:rgba(255,255,255,.05);border:1px solid rgba(201,184,255,.22)}}
.cc.empty{{background:none;border:none}}
.cc span{{position:absolute;left:9px;top:2px;font-weight:700;font-size:20px;color:{C['muted']}}}
.stp{{position:absolute;right:8px;bottom:2px;font-style:normal;font-family:'Anuphan';font-weight:700;font-size:26px;{gr}}}
.calsheen{{position:absolute;top:-100px;left:-300px;width:160px;height:900px;transform:rotate(20deg);
  background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.14),rgba(255,255,255,0))}}
.wq.chat{{left:{sm+20}px;width:auto;max-width:{W-2*sm-60}px;text-align:left;display:flex;align-items:center;gap:22px;padding:0;
  background:none;border:none;border-radius:0;overflow:visible}}
.wav{{flex:none;width:84px;height:84px;border-radius:50%;background:#2B2442;border:2px solid {C['glass_border']};font-style:normal;
  font-family:'PJS';font-weight:800;font-size:44px;line-height:80px;text-align:center;color:{C['lilac']}}}
.wbody{{position:relative;padding:18px 34px 26px;border-radius:40px 40px 40px 10px;background:rgba(255,255,255,.10);border:2px solid {C['glass_border']};min-width:220px}}
.typ{{position:absolute;left:34px;top:34px;display:flex;gap:10px}} .typ i{{width:16px;height:16px;border-radius:50%;background:{C['lilac']}}}
.monthsv{{display:flex;flex-direction:column;align-items:center}}
.mhero{{display:flex;align-items:center;gap:20px;padding:12px 40px 18px;border-radius:30px;background:linear-gradient(90deg,{C['grad_a']},{C['grad_b']});
  box-shadow:0 0 40px {C['grad_b']}66}}
.mhero b{{font-family:'Anuphan';font-weight:700;font-size:46px}} .mhero span{{font-family:'Anuphan';font-weight:700;font-size:56px}}
.mgrid{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;width:100%;margin-top:26px}}
.mc{{font-style:normal;text-align:center;padding:12px 0 16px;border-radius:18px;{glass};font-family:'Anuphan';font-weight:600;font-size:30px;color:{C['text_soft']}}}
.mcap{{margin-top:22px;font-family:'Anuphan';font-weight:700;font-size:40px;color:{C['lilac']}}}
.scap{{position:absolute;left:0;width:{W}px;top:30px;text-align:center;font-family:'Anuphan';font-weight:700;line-height:1.3;{gr}}}
.sv{{position:absolute;left:0;width:{W}px;top:250px;height:720px}}
.dcal{{position:absolute;left:{(W-560)//2}px;top:40px;width:560px;height:600px;border-radius:40px;{glass};overflow:visible;
  box-shadow:inset 0 1px 0 {C['glass_hi']},0 30px 60px rgba(0,0,0,.5),0 0 50px {C['grad_a']}44}}
.dring{{position:absolute;left:90px;right:90px;top:-26px;display:flex;justify-content:space-between}}
.dring i{{width:22px;height:56px;border-radius:12px;background:linear-gradient(180deg,#e9e6f2,#8f8b9c)}}
.dhead{{margin:0;padding:44px 0 22px;border-radius:40px 40px 0 0;text-align:center;font-family:'Anuphan';font-weight:700;font-size:64px;
  background:linear-gradient(90deg,{C['grad_a']},{C['grad_b']})}}
.ddots{{display:grid;grid-template-columns:repeat(7,1fr);gap:18px;padding:34px 40px}}
.ddots i{{height:44px;border-radius:12px;background:rgba(255,255,255,.10)}}
.stamp{{position:absolute;left:{(W-430)//2}px;top:250px;width:430px;height:250px;border-radius:40px;border:12px solid {C['grad_b']};
  transform:rotate(-12deg);display:flex;align-items:center;justify-content:center;background:rgba(11,9,18,.55);
  box-shadow:0 0 60px {C['grad_b']}99}}
.stamp span{{font-family:'Anuphan';font-weight:700;font-size:170px;line-height:1;padding-bottom:20px;{gr}}}
.mhot{{position:absolute;left:{(W-300)//2}px;top:10px;width:300px;height:250px;border-radius:36px;display:flex;flex-direction:column;align-items:center;justify-content:center;
  background:linear-gradient(160deg,{C['grad_a']},{C['grad_b']});box-shadow:0 0 60px {C['grad_b']}99;z-index:2}}
.mhot b{{font-family:'Anuphan';font-weight:700;font-size:64px;line-height:1.3}} .mhot span{{font-family:'Anuphan';font-weight:700;font-size:80px;line-height:1.2}}
.mdeal{{position:absolute;left:{sm}px;width:{W-2*sm}px;top:320px;display:grid;grid-template-columns:repeat(6,1fr);gap:16px}}
.mf{{height:120px;border-radius:22px;{glass};background:#1b1528;display:flex;align-items:center;justify-content:center;box-shadow:0 12px 26px rgba(0,0,0,.45)}}
.mf b{{font-family:'Anuphan';font-weight:700;font-size:38px}}
.cstack{{position:absolute;left:{W//2-150}px;top:120px;width:300px;height:520px}}
.coin{{position:absolute;left:0;width:300px;height:70px;border-radius:50%;background:linear-gradient(180deg,{C['grad_a']},{C['bg2']});
  border:3px solid {C['lilac']}88;box-shadow:0 6px 0 {C['bg2']}}}
.bigcoin{{position:absolute;left:{W//2-190}px;top:180px;width:380px;height:380px;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;
  background:radial-gradient(circle at 35% 30%,{C['grad_a']},{C['bg2']} 75%);border:8px solid {C['lilac']}aa;box-shadow:0 0 70px {C['grad_a']}99}}
.bigcoin span{{font-weight:800;font-size:170px;line-height:1}} .bigcoin small{{font-family:'Anuphan';font-weight:700;font-size:48px;color:{C['lilac']}}}
.clockv{{display:flex;align-items:center;justify-content:center;gap:60px}}
.ph2{{width:300px;height:520px;border-radius:48px;background:#16141d;border:3px solid #4a4656;padding:14px;box-shadow:0 0 50px {C['grad_a']}66;transform:rotate(-6deg)}}
.ring.big{{width:420px;height:420px}} .ring.big .rt b{{font-size:180px}} .ring.big .rt span{{font-size:52px}}
.wallv{{overflow:hidden;perspective:1200px;-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 14%,#000 86%,transparent 100%)}}
.wall{{position:absolute;left:-60px;top:-260px;width:{W+120}px;display:flex;gap:22px;transform:rotateX(22deg) rotateZ(-8deg)}}
.wcol{{flex:1;display:flex;flex-direction:column;gap:22px}}
.wcol img{{width:100%;border-radius:18px;border:2px solid {C['glass_border']};box-shadow:0 0 24px {C['grad_a']}55}}
#pbadge{{position:absolute;right:{sm+26}px;top:{y(L['price_top'])-30}px;padding:6px 26px 12px;border-radius:30px;
  background:linear-gradient(90deg,{C['grad_a']},{C['grad_b']});font-family:'Anuphan';font-weight:700;font-size:34px;box-shadow:0 8px 24px rgba(0,0,0,.45)}}
#sweep{{position:absolute;top:-300px;left:-700px;width:380px;height:{H+600}px;transform:rotate(18deg);opacity:0;
  background:linear-gradient(90deg,rgba(201,184,255,0),rgba(201,184,255,.28),rgba(201,184,255,0))}}
"""
    tp, d = spec.get("top", {}), spec["dock"]
    beats_html = "".join(f'<div class="beat" id="bt{k}">{beat_html(k, b, out)}</div>' for k, b in enumerate(beats))
    beams = "".join(f'<div class="beam" id="bm{k}" style="left:{x}px"></div>' for k, x in enumerate([60, 330, 600, 870])) if LOOK["bg"] == "beams" else ""
    g3 = '' if LOOK["bg"] == "beams" else '<div class="glow" id="g3"></div>'
    body = (f'<div class="glow" id="g1"></div><div class="glow" id="g2"></div>{g3}{beams}<div id="floor"></div>'
            + (f'<div id="top"><b>{esc(tp["name"])}</b><span class="tdot"></span><span class="tt">{esc(tp["tag"])}</span><img src="assets/logo/logo.png"/></div>'
               if tp.get("name") else '<div id="top" class="solo"><img src="assets/logo/logo.png"/></div>') +
            f'<div id="stage">{beats_html}</div>'
            f'<div id="price"><div class="shine"></div>'
            + (f'<div class="prod"><b>{esc(d["product"])}</b>' + (f'<i></i><span>{esc(d["product_tag"])}</span>' if d.get("product_tag") else "")
               + '</div><div class="psep"></div>' if d.get("product") else "")
            + '<div class="prow">' + (f'<span class="pold">{esc(d["old"])}</span>' if d.get("old") else "") + f'<span class="pnew">{esc(d["new"])}</span>'
            f'<span class="punit">{esc(d["unit"])}</span><span class="pdiv"></span><span class="ptag">{esc(d["tag"])}</span></div></div>'
            + (f'<div id="pbadge">{esc(d["badge"])}</div>' if d.get("badge") else "") +
            f'<div id="cta"><div class="shine"></div><span>{esc(d["cta"])}</span></div><div id="foot">{esc(d["foot"])}</div><div id="sweep"></div>')

    js = [f"const tl=gsap.timeline({{paused:true}});const E='{M['enter_ease']}';"]

    def loop(half):  # yoyo half-period near `half` that fits a whole number of cycles in DUR -> seamless loop
        n = max(1, round(DUR / (2 * half)))
        return round(DUR / (2 * n), 4), 2 * n - 1
    gh, gr_ = loop(M["glow_period_s"] / 2)
    for gid, dx, dy in (("#g1", 260, -160), ("#g2", -280, 120), ("#g3", 180, 90)):  # slow drifting light
        js.append(f"tl.fromTo('{gid}',{{x:0,y:0}},{{x:{dx},y:{dy},duration:{gh},ease:'sine.inOut',yoyo:true,repeat:{gr_}}},0);")
    if LOOK["bg"] == "beams":
        bh, br = loop(BAR)
        for k, (dx, op) in enumerate(((230, .95), (-250, .7), (210, .9), (-220, .65))):
            js.append(f"tl.fromTo('#bm{k}',{{x:0,rotation:16,opacity:{op}}},{{x:{dx},rotation:{10 if k % 2 else 22},opacity:{round(op * .45, 2)},duration:{bh},ease:'sine.inOut',yoyo:true,repeat:{br}}},0);")
    ch, cr = loop(BAR)
    js.append(f"tl.fromTo('.calsheen',{{x:0}},{{x:1500,duration:{2 * ch},ease:'power1.inOut',repeat:{(cr + 1) // 2 - 1}}},0);")
    fh, fr = loop(BAR)
    js.append(f"gsap.utils.toArray('.fl').forEach((el,i)=>{{tl.fromTo(el,{{y:-{M['float_px']}}},{{y:{M['float_px']},duration:{fh},ease:'sine.inOut',yoyo:true,repeat:{fr}}},0);}});")
    # gradient words / chip / CTA keep flowing (the colour slides along the text)
    js.append(f"tl.fromTo('.gr,.big.gr2,.tkbig,.sn,.chip,#cta,.wa',{{backgroundPosition:'0% 50%'}},{{backgroundPosition:'100% 50%',duration:{fh},ease:'sine.inOut',yoyo:true,repeat:{fr}}},0);")
    sh, sr = loop(2 * BAR)
    js.append(f"tl.fromTo('.scrimg',{{y:0}},{{y:-{M['screen_scroll_px']},duration:{sh},ease:'sine.inOut',yoyo:true,repeat:{sr}}},0);")
    events, t, first_p = [], BAR * M["dock_pulse_every_bars"], True
    while t < DUR - 0.5:
        ir = "" if first_p else ",immediateRender:false"
        first_p = False
        js.append(f"tl.fromTo('#price .shine',{{x:0}},{{x:1400,duration:0.8,ease:'power1.inOut'{ir}}},{t:.3f});")
        js.append(f"tl.fromTo('#cta .shine',{{x:0}},{{x:1400,duration:0.8,ease:'power1.inOut'{ir}}},{t+0.15:.3f});")
        js.append(f"tl.fromTo('#cta',{{scale:1}},{{scale:{M['dock_pulse_scale']},duration:0.2,yoyo:true,repeat:1{ir}}},{t+0.15:.3f});")
        if d.get("badge"):
            js.append(f"tl.fromTo('#pbadge',{{scale:1}},{{scale:1.08,duration:0.2,yoyo:true,repeat:1{ir}}},{t+0.3:.3f});")
        events.append({"t": round(t, 3), "sfx": "sparkle"})
        t += BAR * M["dock_pulse_every_bars"]
    js.append("tl.set('.tile',{rotationY:-10},0);tl.set('.card',{rotationX:8},0);tl.set('#bt0',{opacity:1},0);")
    js.append("tl.set('.bigcoin',{opacity:1,scale:1},0);")

    for idx, (k, t0, t1) in enumerate(sched):
        sel, typ = f"#bt{k}", beats[k]["type"]
        if idx > 0:
            if LOOK["transition"] == "zoom":  # new scene grows in from slightly big, old one shrinks away
                fr_, to_ = "{y:0,scale:1.22,opacity:0}", "{y:0,scale:1,opacity:1"
            else:
                fr_, to_ = "{y:70,scale:1,opacity:0}", "{y:0,scale:1,opacity:1"
            js.append(f"tl.set('{sel} .e',{fr_},{t0:.3f});tl.set('{sel}',{{opacity:1}},{t0:.3f});")
            js.append(f"tl.fromTo('{sel} .e',{fr_},{to_},duration:{M['enter_s']},ease:E,stagger:{M['enter_stagger_s']},immediateRender:false}},{t0:.3f});")
            if typ == "title" and beats[k].get("calendar"):
                js.append(f"tl.set('{sel} .stp',{{opacity:0,scale:2}},{t0:.3f});")
                js.append(f"tl.fromTo('{sel} .stp',{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:0.25,ease:E,stagger:0.018,immediateRender:false}},{t0+0.3:.3f});")
            if LOOK["transition"] == "sweep":
                js.append(f"tl.fromTo('#sweep',{{x:0,opacity:1}},{{x:2400,opacity:1,duration:{M['whip_s']},ease:'power2.inOut',immediateRender:false}},{t0-0.18:.3f});tl.set('#sweep',{{opacity:0}},{t0+0.2:.3f});")
            events += [{"t": round(t0 - 0.15, 3), "sfx": "whoosh"}, {"t": round(t0 + 0.2, 3), "sfx": "pop"}]
            if typ == "tools":
                js.append(f"tl.fromTo('{sel} .tile',{{rotationY:-70}},{{rotationY:-10,duration:0.8,ease:E,stagger:0.08,immediateRender:false}},{t0:.3f});")
            if typ == "cards":
                js.append(f"tl.fromTo('{sel} .card',{{rotationX:45}},{{rotationX:8,duration:0.7,ease:E,stagger:0.09,immediateRender:false}},{t0:.3f});")
            if typ == "ticket":
                js.append(f"tl.fromTo('{sel} .tk',{{y:-540}},{{y:0,duration:0.8,ease:'power2.out',immediateRender:false}},{t0+0.05:.3f});")
                events.append({"t": round(t0 + 0.6, 3), "sfx": "ding"})
            if typ == "steps":
                js.append(f"tl.fromTo('{sel} .st',{{x:-120,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:E,stagger:0.3,immediateRender:false}},{t0+0.15:.3f});")
                events += [{"t": round(t0 + 0.25 + 0.3 * j, 3), "sfx": "pop"} for j in range(len(beats[k]["items"][:4]))]
            if typ == "scene":
                kind = beats[k]["kind"]
                ta = t0 + 0.35  # caption first, then the picture acts
                if kind == "calendar_stamp":
                    js.append(f"tl.set('{sel} .stamp',{{opacity:0,scale:2.6}},{t0:.3f});")
                    js.append(f"tl.fromTo('{sel} .stamp',{{opacity:0,scale:2.6}},{{opacity:1,scale:1,duration:0.28,ease:'power4.in',immediateRender:false}},{ta+0.2:.3f});")
                    js.append(f"tl.fromTo('{sel} .dcal',{{x:0}},{{x:10,duration:0.05,yoyo:true,repeat:5,immediateRender:false}},{ta+0.48:.3f});")
                    events.append({"t": round(ta + 0.48, 3), "sfx": "ding"})
                if kind == "months_fan":
                    # the 12 months are dealt out from behind the free December card, one by one
                    js.append(f"tl.set('{sel} .mf',{{opacity:0,x:0,y:-260,scale:0.5,rotation:-20}},{t0:.3f});")
                    js.append(f"tl.fromTo('{sel} .mf',{{opacity:0,y:-260,scale:0.5,rotation:-20}},{{opacity:1,y:0,scale:1,rotation:0,duration:0.45,ease:E,stagger:0.07,immediateRender:false}},{ta+0.15:.3f});")
                    events += [{"t": round(ta + 0.1, 3), "sfx": "whoosh"}, {"t": round(ta + 0.8, 3), "sfx": "ding"}]
                if kind == "coins":
                    js.append(f"tl.set('{sel} .coin',{{opacity:1,x:0,y:0,rotation:0}},{t0:.3f});tl.set('{sel} .bigcoin',{{opacity:0,scale:0.2}},{t0:.3f});")
                    js.append(f"tl.fromTo('{sel} .coin',{{x:0,y:0,rotation:0,opacity:1}},{{x:(i)=>(i%2?1:-1)*(500+i*12),y:(i)=>-200+i*9,rotation:(i)=>(i%2?1:-1)*90,opacity:0,duration:0.6,ease:'power2.in',stagger:{{each:0.025,from:'end'}},immediateRender:false}},{ta+0.3:.3f});")
                    js.append(f"tl.fromTo('{sel} .bigcoin',{{opacity:0,scale:0.2}},{{opacity:1,scale:1,duration:0.5,ease:E,immediateRender:false}},{ta+1.0:.3f});")
                    events += [{"t": round(ta + 0.35, 3), "sfx": "whoosh"}, {"t": round(ta + 1.05, 3), "sfx": "ding"}]
                if kind == "clock":
                    js.append(f"tl.set('{sel} .rfg',{{strokeDashoffset:628}},{t0:.3f});")
                    js.append(f"tl.fromTo('{sel} .rfg',{{strokeDashoffset:628}},{{strokeDashoffset:0,duration:1.6,ease:'power2.inOut',immediateRender:false}},{ta:.3f});")
                    js.append(f"tl.fromTo('{sel} .pfill',{{scaleX:0.05}},{{scaleX:0.8,duration:2.2,ease:'none',immediateRender:false}},{ta:.3f});")
                    events.append({"t": round(ta + 1.6, 3), "sfx": "ding"})
                if kind == "wall":
                    js.append(f"tl.fromTo('{sel} .wcol.c0,{sel} .wcol.c2',{{y:0}},{{y:-420,duration:{t1 - t0:.3f},ease:'none',immediateRender:false}},{t0:.3f});")
                    js.append(f"tl.fromTo('{sel} .wcol.c1,{sel} .wcol.c3',{{y:-420}},{{y:0,duration:{t1 - t0:.3f},ease:'none',immediateRender:false}},{t0:.3f});")
            if typ == "worry":
                tw = t0 + (1.05 if LOOK["worry"] == "chat" else 0.75)  # worry readable, then crossed out / dimmed, then the answer
                if LOOK["worry"] == "chat":  # typing dots, then the message
                    js.append(f"tl.set('{sel} .wtx',{{opacity:0}},{t0:.3f});tl.set('{sel} .typ',{{opacity:1}},{t0:.3f});")
                    js.append(f"tl.fromTo('{sel} .typ i',{{y:0}},{{y:-8,duration:0.12,yoyo:true,repeat:1,stagger:0.07,immediateRender:false}},{t0+0.1:.3f});")
                    js.append(f"tl.set('{sel} .typ',{{opacity:0}},{t0+0.42:.3f});tl.set('{sel} .wtx',{{opacity:1}},{t0+0.42:.3f});")
                    events.append({"t": round(t0 + 0.42, 3), "sfx": "pop"})
                if beats[k]["visual"]["kind"] == "months":
                    js.append(f"tl.set('{sel} .mc,{sel} .mhero,{sel} .mcap',{{opacity:0}},{t0:.3f});")
                js.append(f"tl.set('{sel} .sc,{sel} .pn,{sel} .pchip',{{opacity:0}},{t0:.3f});")
                js.append(f"tl.set('{sel} .ans,{sel} .vis',{{opacity:0}},{t0:.3f});tl.set('{sel} .strk,{sel} .bfill,{sel} .pline',{{scaleX:0}},{t0:.3f});")
                js.append(f"tl.fromTo('{sel} .strk',{{scaleX:0}},{{scaleX:1,duration:0.3,ease:'power2.out',immediateRender:false}},{tw:.3f});")
                js.append(f"tl.fromTo('{sel} .wq',{{opacity:1,scale:1}},{{opacity:0.45,scale:0.9,duration:0.3,immediateRender:false}},{tw+0.25:.3f});")
                js.append(f"tl.fromTo('{sel} .ans',{{y:50,opacity:0}},{{y:0,opacity:1,duration:0.45,ease:E,stagger:0.12,immediateRender:false}},{tw+0.35:.3f});")
                js.append(f"tl.fromTo('{sel} .vis',{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:E,immediateRender:false}},{tw+0.5:.3f});")
                events += [{"t": round(tw, 3), "sfx": "whoosh"}, {"t": round(tw + 0.4, 3), "sfx": "ding"}]
                kind = beats[k]["visual"]["kind"]
                if kind == "bars":
                    js.append(f"tl.fromTo('{sel} .bfill',{{scaleX:0}},{{scaleX:1,duration:0.6,ease:E,stagger:0.25,immediateRender:false}},{tw+0.6:.3f});")
                    events += [{"t": round(tw + 0.65 + 0.25 * j, 3), "sfx": "pop"} for j in range(3)]
                if kind == "phone":
                    js.append(f"tl.fromTo('{sel} .rfg',{{strokeDashoffset:628}},{{strokeDashoffset:0,duration:1.6,ease:'power2.inOut',immediateRender:false}},{tw+0.6:.3f});")
                    js.append(f"tl.fromTo('{sel} .pfill',{{scaleX:0.05}},{{scaleX:0.8,duration:2.2,ease:'none',immediateRender:false}},{tw+0.5:.3f});")
                if kind == "path":
                    js.append(f"tl.fromTo('{sel} .pline',{{scaleX:0}},{{scaleX:1,duration:0.9,ease:'power2.inOut',immediateRender:false}},{tw+0.6:.3f});")
                    js.append(f"tl.fromTo('{sel} .pn',{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:E,stagger:0.3,immediateRender:false}},{tw+0.6:.3f});")
                    js.append(f"tl.fromTo('{sel} .pchip',{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:E,immediateRender:false}},{tw+1.6:.3f});")
                    events += [{"t": round(tw + 0.65 + 0.3 * j, 3), "sfx": "pop"} for j in range(3)]
                if kind == "months":
                    js.append(f"tl.fromTo('{sel} .mhero',{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:E,immediateRender:false}},{tw+0.55:.3f});")
                    js.append(f"tl.fromTo('{sel} .mc',{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.3,ease:E,stagger:0.05,immediateRender:false}},{tw+0.85:.3f});")
                    js.append(f"tl.fromTo('{sel} .mcap',{{opacity:0}},{{opacity:1,duration:0.3,immediateRender:false}},{tw+1.5:.3f});")
                    events.append({"t": round(tw + 0.6, 3), "sfx": "ding"})
                if kind == "stack":
                    js.append(f"tl.fromTo('{sel} .sc',{{y:-500,rotation:-25,opacity:0}},{{y:0,rotation:(i)=>[-8,5,-3,9,-6,4,-9,6][i%8],opacity:1,duration:0.45,ease:E,stagger:0.09,immediateRender:false}},{tw+0.55:.3f});")
        if idx < len(sched) - 1:
            ex = f"{sel} .e,{sel} .tkclip,{sel} .st,{sel} .ans,{sel} .vis"
            out_ = "{y:0,scale:0.86,opacity:0" if LOOK["transition"] == "zoom" else "{y:-60,scale:1,opacity:0"
            js.append(f"tl.fromTo('{ex}',{{y:0,scale:1,opacity:1}},{out_},duration:{M['exit_s']},ease:'{M['exit_ease']}',immediateRender:false}},{t1-M['exit_s']:.3f});tl.set('{sel}',{{opacity:0}},{t1:.3f});")
            js.append(f"tl.set('{ex}',{{y:0,scale:1,opacity:1}},{t1+0.01:.3f});")
    js.append(f"tl.set('#root',{{}},{DUR});")
    js.append("window.__timelines=window.__timelines||{};window.__timelines['main']=tl;")
    js.append("document.fonts.ready.then(()=>{for(const f of ['700 60px Anuphan','800 60px PJS'])if(!document.fonts.check(f))throw new Error('font failed: '+f);});")

    page = f"""<!doctype html>
<html lang="th"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="{CFG['output']['fps']}">
{body}
</div>
<script>
{chr(10).join(js)}
</script></body></html>"""
    open(os.path.join(out, "index.html"), "w").write(page)
    json.dump({"id": "motion-sale-poster", "name": "motion-sale-poster"}, open(os.path.join(out, "meta.json"), "w"))
    json.dump({}, open(os.path.join(out, "hyperframes.json"), "w"))
    bj = {"duration": DUR, "bar_s": BAR,
          "beats": [{"beat": k, "type": beats[k]["type"], "start": round(t0, 3), "end": round(t1, 3)} for k, t0, t1 in sched],
          "sfx": sorted(events, key=lambda e: e["t"])}
    json.dump(bj, open(os.path.join(os.path.dirname(out.rstrip("/")), "beats.json"), "w"), ensure_ascii=False, indent=1)
    print("built", out, [(b["type"], b["start"]) for b in bj["beats"]])


if __name__ == "__main__":
    main()
