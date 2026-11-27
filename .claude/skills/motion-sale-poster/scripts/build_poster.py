"""Build a HyperFrames project for one motion sale poster (one frame that keeps moving, offer dock always on screen).

Usage:
    python build_poster.py --spec poster.json --out temp/motion-sale-poster/<name>/hf

poster.json (see examples/skillpass_ai_retarget.json):
    logo            path to a logo PNG for a dark/colour background (default: assets/logo/futureskill_logo_badge.png)
    dock            {label, old, new, unit, save_label, save, foot}   <- always on screen, never leaves
    beats           list, played in order; the FIRST beat is on screen at frame 0 and comes back at the end (loop)
        title     : {kicker, title, big, images:[3 paths]}            big headline + fan of 3 pictures
        cards     : {badge, sub, images:[4 paths]}  (2x2; more would run into the price card)                  badge + grid of pictures flying in
        ticket    : {badge, big, small}                               coupon stamps down + 2 small coupons behind
        checklist : {badge, items:[2-4 short lines]}                  ticks pop in one by one
        phone     : {badge, image}                                    phone slides up showing a screenshot
Writes <out>/index.html, assets/, meta.json, hyperframes.json and <out>/../beats.json (times for SFX + QA).
"""
import argparse, json, os, shutil, subprocess, html

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, "config.json")))
W, H = CFG["output"]["width"], CFG["output"]["height"]
C, L, Z, M = CFG["colors"], CFG["layout"], CFG["sizes_px"], CFG["motion"]
BAR = 60 / CFG["music"]["bpm"] * 4
DUR = CFG["output"]["duration_s"]


def y(pct):
    return round(H * pct / 100)


def esc(s):
    return html.escape(str(s))


def copy_img(src, out_dir, name, width=900):
    """Resize any picture to <=width px JPG/PNG inside the project (covers are often 8000 px wide)."""
    ext = ".png" if src.lower().endswith(".png") else ".jpg"
    dst = os.path.join(out_dir, "assets", "img", name + ext)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vf", f"scale='min({width},iw)':-2", "-q:v", "3", dst], check=True)
    return "assets/img/" + name + ext


def badge(text, sub=None):
    s = f'<div class="badge"><span class="spark">✦</span>{esc(text)}</div>'
    if sub:
        s += f'<div class="bsub">{esc(sub)}</div>'
    return f'<div class="bwrap e">{s}</div>'


def beat_html(i, b, out):
    t = b["type"]
    if t == "title":
        imgs = [copy_img(p, out, f"b{i}_{k}") for k, p in enumerate(b.get("images", [])[:3])]
        fan = "".join(f'<img class="fan f{k} e fl" src="{p}"/>' for k, p in enumerate(imgs))
        return (f'<div class="kicker e">{esc(b["kicker"])}</div><div class="ttl e">{esc(b["title"])}</div>'
                f'<div class="big e">{esc(b["big"])}</div><div class="fanbox">{fan}</div>')
    if t == "cards":
        imgs = [copy_img(p, out, f"b{i}_{k}", 700) for k, p in enumerate(b["images"][:4])]
        grid = "".join(f'<img class="card e" src="{p}"/>' for p in imgs)
        return badge(b["badge"], b.get("sub")) + f'<div class="grid fl">{grid}</div>'
    if t == "ticket":
        small = "".join(f'<div class="tk mini m{k} e"><div class="stub"></div><div class="tb">{esc(b["big"])}</div></div>' for k in range(2))
        return (badge(b["badge"]) + f'<div class="tkbox">{small}<div class="tk main e fl"><div class="stub"></div>'
                f'<div class="tb">{esc(b["big"])}</div><div class="ts">{esc(b["small"])}</div></div></div>')
    if t == "checklist":
        rows = "".join(f'<div class="ck"><span class="tick">✓</span>{esc(s)}</div>' for s in b["items"][:4])
        return badge(b["badge"]) + f'<div class="cklist">{rows}</div>'
    if t == "phone":
        p = copy_img(b["image"], out, f"b{i}_ph", 700)
        return badge(b["badge"]) + f'<div class="phone e fl"><img src="{p}"/></div>'
    raise SystemExit(f"unknown beat type {t}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    out = a.out
    os.makedirs(os.path.join(out, "assets", "img"), exist_ok=True)
    shutil.copytree(os.path.join(SK, "assets", "fonts"), os.path.join(out, "assets", "fonts"), dirs_exist_ok=True)
    logo_src = spec.get("logo") or os.path.join(SK, "assets/logo/futureskill_logo_badge.png")
    logo = copy_img(logo_src, out, "logo", 700)

    beats = spec["beats"]
    # timing: beat 0 holds first_hold_bars, others bars_each; beat 0 returns as the last beat
    first = CFG["beats"]["first_hold_bars"] * BAR
    each = CFG["beats"]["bars_each"] * BAR
    n_mid = len(beats) - 1
    ret_at = first + n_mid * each
    if ret_at > DUR - 1.2:
        raise SystemExit(f"too many beats for {DUR}s: use at most {int((DUR - 1.2 - first) / each) + 1}")
    sched = [(0, 0.0, first)] + [(k, first + (k - 1) * each, first + k * each) for k in range(1, len(beats))] + [(0, ret_at, DUR)]

    d = spec["dock"]
    beats_html = "".join(f'<div class="beat" id="bt{k}">{beat_html(k, b, out)}</div>' for k, b in enumerate(beats))
    st, sb = y(L["stage_top"]), y(L["stage_bottom"])
    css = f"""
@font-face{{font-family:'Kanit';src:url('assets/fonts/Kanit-Black.ttf');font-weight:900}}
@font-face{{font-family:'Kanit';src:url('assets/fonts/Kanit-Bold.ttf');font-weight:700}}
@font-face{{font-family:'Kanit';src:url('assets/fonts/Kanit-SemiBold.ttf');font-weight:600}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{C['bg']}}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:Kanit;color:{C['text']};
  background:radial-gradient(ellipse 70% 45% at 50% 38%,{C['bg_light']} 0%,{C['bg']} 55%,{C['bg_dark']} 100%)}}
.streak{{position:absolute;top:-400px;width:180px;height:{H+800}px;transform:rotate(24deg);
  background:linear-gradient(90deg,rgba(255,255,255,0) 0%,rgba(255,255,255,.18) 50%,rgba(255,255,255,0) 100%)}}
#band{{position:absolute;left:0;top:{y(L['band_top'])}px;width:{W}px;height:{H}px;background:{C['band']}}}
#logo{{position:absolute;left:0;width:{W}px;top:{y(L['logo_top'])}px;height:{y(L['logo_h'])}px;display:flex;justify-content:center}}
#logo img{{height:100%}}
#stage{{position:absolute;left:0;top:{st}px;width:{W}px;height:{sb-st}px}}
.beat{{position:absolute;inset:0;opacity:0}}
.bwrap{{position:absolute;left:0;width:{W}px;top:{y(L['badge_top'])-st}px;text-align:center}}
.badge{{display:inline-block;position:relative;background:{C['badge_bg']};border:4px solid {C['badge_border']};border-radius:18px;
  padding:10px 56px 22px;font-weight:900;font-size:{Z['badge']}px;line-height:1.25;box-shadow:0 14px 30px rgba(0,0,0,.35)}}
.spark{{position:absolute;left:16px;top:6px;font-size:34px;color:{C['accent']}}}
.bsub{{margin-top:18px;font-weight:600;font-size:{Z['badge_sub']}px;text-shadow:0 4px 12px rgba(0,0,0,.4)}}
.kicker{{position:absolute;left:0;width:{W}px;top:50px;text-align:center;font-weight:600;font-size:{Z['title_kicker']}px;line-height:1.4}}
.ttl{{position:absolute;left:0;width:{W}px;top:150px;text-align:center;font-weight:900;font-size:{Z['title']}px;line-height:1.35;text-shadow:0 8px 22px rgba(0,0,0,.35)}}
.big{{position:absolute;left:0;width:{W}px;top:330px;text-align:center;font-weight:900;font-size:{Z['title_big']}px;line-height:1.3;color:{C['accent']};
  -webkit-text-stroke:10px {C['band']};paint-order:stroke fill;text-shadow:0 14px 30px rgba(0,0,0,.35)}}
.fanbox{{position:absolute;left:0;top:640px;width:{W}px;height:300px}}
.fan{{position:absolute;width:380px;border-radius:18px;box-shadow:0 16px 34px rgba(0,0,0,.4);border:5px solid #fff}}
.f0{{left:90px;top:36px;transform:rotate(-6deg)}}.f1{{left:350px;top:0;z-index:2}}.f2{{left:610px;top:36px;transform:rotate(6deg)}}
.grid{{position:absolute;left:{L['side_margin_px']-20}px;top:290px;width:{W-2*L['side_margin_px']+40}px;display:grid;grid-template-columns:1fr 1fr;gap:26px}}
.card{{width:100%;border-radius:16px;border:4px solid #fff;box-shadow:0 12px 26px rgba(0,0,0,.35)}}
.tkbox{{position:absolute;left:0;top:260px;width:{W}px;height:600px}}
.tk{{position:absolute;display:flex;flex-direction:column;justify-content:center;align-items:center;background:#fff;color:{C['cta_text']};
  border-radius:26px;box-shadow:0 18px 40px rgba(0,0,0,.4);overflow:hidden}}
.tk .stub{{position:absolute;left:0;top:0;bottom:0;width:70px;background:{C['accent']};border-right:6px dashed #fff}}
.tk.main{{left:150px;top:120px;width:780px;height:380px;padding-left:70px}}
.tk.mini{{width:380px;height:180px;padding-left:60px;opacity:.95}}
.tk.mini .stub{{width:50px}}.tk.mini .tb{{font-size:84px}}
.m0{{left:40px;top:0}}.m1{{left:660px;top:30px}}
.tb{{font-weight:900;font-size:{Z['ticket_big']}px;line-height:1.1}}
.ts{{font-weight:700;font-size:{Z['ticket_small']}px;color:{C['band']}}}
.cklist{{position:absolute;left:{L['side_margin_px']}px;top:300px;width:{W-2*L['side_margin_px']}px;display:flex;flex-direction:column;gap:30px}}
.ck{{background:#fff;color:{C['band']};border-radius:60px;padding:18px 34px 26px;font-weight:700;font-size:{Z['check_item']}px;display:flex;align-items:center;gap:24px;
  box-shadow:0 12px 26px rgba(0,0,0,.3)}}
.tick{{flex:none;width:76px;height:76px;border-radius:50%;background:{C['accent']};color:{C['band']};font-weight:900;font-size:52px;line-height:76px;text-align:center}}
.phone{{position:absolute;left:310px;top:250px;width:460px;height:700px;border-radius:56px;background:#111;padding:18px;box-shadow:0 20px 44px rgba(0,0,0,.45)}}
.phone img{{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:40px}}
#price{{position:absolute;left:{L['side_margin_px']-10}px;width:{W-2*L['side_margin_px']+20}px;top:{y(L['price_top'])}px;height:{y(L['price_h'])}px;
  background:{C['band']};border:5px solid {C['accent']};border-radius:30px;text-align:center;overflow:hidden;box-shadow:0 18px 40px rgba(0,0,0,.4)}}
.plabel{{margin-top:10px;line-height:1.4;font-weight:600;font-size:{Z['price_label']}px;color:{C['text_muted']}}}
.prow{{display:flex;justify-content:center;align-items:baseline;gap:22px;margin-top:0}}
.pold{{font-weight:600;font-size:{Z['price_old']}px;color:{C['text_muted']};text-decoration:line-through;text-decoration-thickness:5px}}
.pnew{{font-weight:900;font-size:{Z['price_new']}px;line-height:1.3;color:{C['accent']}}}
.punit{{font-weight:700;font-size:{Z['price_unit']}px}}
.shine{{position:absolute;top:-40px;left:-300px;width:160px;height:400px;transform:rotate(20deg);
  background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.35),rgba(255,255,255,0))}}
#cta{{position:absolute;left:{L['side_margin_px']-10}px;width:{W-2*L['side_margin_px']+20}px;top:{y(L['cta_top'])}px;height:{y(L['cta_h'])}px;
  background:{C['cta_bg']};border-radius:22px;display:flex;overflow:hidden;box-shadow:0 12px 30px rgba(0,0,0,.35)}}
.clabel{{flex:none;background:{C['cta_label_bg']};color:{C['cta_label_text']};font-weight:900;font-size:{Z['cta_label']}px;display:flex;align-items:center;padding:0 34px 8px}}
.ctext{{flex:1;color:{C['cta_text']};font-weight:900;font-size:{Z['cta_text']}px;display:flex;align-items:center;justify-content:center;padding-bottom:8px}}
#foot{{position:absolute;left:0;width:{W}px;top:{y(L['foot_top'])}px;text-align:center;font-weight:600;font-size:{Z['foot']}px;color:{C['text_muted']}}}
#whip{{position:absolute;top:-300px;left:-700px;width:420px;height:{H+600}px;transform:rotate(18deg);opacity:0;
  background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.55),rgba(255,255,255,0))}}
"""
    streaks = "".join(f'<div class="streak" id="sk{k}" style="left:{x}px"></div>' for k, x in enumerate([-200, 260, 720]))
    dock = (f'<div id="price"><div class="shine"></div><div class="plabel">{esc(d["label"])}</div>'
            f'<div class="prow"><span class="pold">{esc(d["old"])}</span><span class="pnew">{esc(d["new"])}</span>'
            f'<span class="punit">{esc(d["unit"])}</span></div></div>'
            f'<div id="cta"><div class="clabel">{esc(d["save_label"])}</div><div class="ctext">{esc(d["save"])}</div></div>'
            f'<div id="foot">{esc(d["foot"])}</div>')

    js = [f"const tl=gsap.timeline({{paused:true}});const E='{M['enter_ease']}';"]
    # background streaks drift for the whole clip, period divides the duration -> seamless loop
    per = M["streak_period_s"]
    for k in range(3):
        js.append(f"tl.fromTo('#sk{k}',{{x:-500}},{{x:900,duration:{per},ease:'none',repeat:{int(DUR/per)-1}}},{-k*per/3 if k else 0});")
    # gentle float on every .fl element, one cycle per 2 bars -> whole cycles in 15 s
    js.append(f"gsap.utils.toArray('.fl').forEach((el,i)=>{{tl.fromTo(el,{{y:-{M['float_px']}}},{{y:{M['float_px']},duration:{BAR},ease:'sine.inOut',yoyo:true,repeat:{int(DUR/BAR)-1}}},0);}});")
    # dock: never moves away; pulse + shine every N bars
    nb = M["dock_pulse_every_bars"]
    t = BAR * nb
    events = []
    first_pulse = True
    while t < DUR - 0.5:
        ir = "" if first_pulse else ",immediateRender:false"
        first_pulse = False
        js.append(f"tl.fromTo('#price',{{scale:1}},{{scale:{M['dock_pulse_scale']},duration:0.18,yoyo:true,repeat:1,ease:'power1.inOut'{ir}}},{t:.3f});")
        js.append(f"tl.fromTo('#price .shine',{{x:0}},{{x:1300,duration:0.7,ease:'power1.inOut'{ir}}},{t:.3f});")
        js.append(f"tl.fromTo('#cta',{{scale:1}},{{scale:1.03,duration:0.15,yoyo:true,repeat:1{ir}}},{t+0.12:.3f});")
        events.append({"t": round(t, 3), "sfx": "sparkle"})
        t += BAR * nb
    # beats
    js.append("tl.set('#bt0',{opacity:1},0);")
    for idx, (k, t0, t1) in enumerate(sched):
        sel = f"#bt{k}"
        if idx > 0:  # enter (beat 0 at idx 0 is already on screen at frame 0: post-cover rule)
            js.append(f"tl.set('{sel}',{{opacity:1}},{t0:.3f});")
            js.append(f"tl.fromTo('{sel} .e',{{x:320,scale:0.85,opacity:0}},{{x:0,scale:1,opacity:1,duration:{M['enter_s']},ease:E,stagger:{M['enter_stagger_s']},immediateRender:false}},{t0:.3f});")
            js.append(f"tl.fromTo('#whip',{{x:0,opacity:1}},{{x:2400,opacity:1,duration:{M['whip_s']},ease:'power2.inOut',immediateRender:false}},{t0-0.15:.3f});tl.set('#whip',{{opacity:0}},{t0+0.16:.3f});")
            events.append({"t": round(t0 - 0.12, 3), "sfx": "whoosh"})
            events.append({"t": round(t0 + 0.25, 3), "sfx": "pop"})
            if beats[k]["type"] == "ticket":
                js.append(f"tl.fromTo('{sel} .main',{{rotation:-14}},{{rotation:-5,duration:0.4,ease:'back.out(3)',immediateRender:false}},{t0+0.1:.3f});")
                events.append({"t": round(t0 + 0.35, 3), "sfx": "ding"})
            if beats[k]["type"] == "checklist":
                js.append(f"tl.fromTo('{sel} .ck',{{x:-700,opacity:0}},{{x:0,opacity:1,duration:0.4,ease:E,stagger:0.28,immediateRender:false}},{t0+0.05:.3f});")
                for j in range(len(beats[k]["items"][:4])):
                    events.append({"t": round(t0 + 0.2 + 0.28 * j, 3), "sfx": "pop"})
        if idx < len(sched) - 1:  # exit
            te = t1 - M["exit_s"]
            ex = f"{sel} .e,{sel} .ck"
            js.append(f"tl.fromTo('{ex}',{{x:0,scale:1,opacity:1}},{{x:-360,scale:0.9,opacity:0,duration:{M['exit_s']},ease:'{M['exit_ease']}',immediateRender:false}},{te:.3f});tl.set('{sel}',{{opacity:0}},{t1:.3f});")
            js.append(f"tl.set('{ex}',{{x:0,scale:1,opacity:1}},{t1+0.01:.3f});")
    # hold the very end for an exact loop
    js.append(f"tl.set('#root',{{}},{DUR});")
    js.append("window.__timelines=window.__timelines||{};window.__timelines['main']=tl;")
    js.append("document.fonts.ready.then(()=>{for(const f of ['900 60px Kanit','700 60px Kanit','600 60px Kanit'])if(!document.fonts.check(f))throw new Error('font failed: '+f);});")

    page = f"""<!doctype html>
<html lang="th"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="{CFG['output']['fps']}">
{streaks}<div id="band"></div><div id="logo"><img src="{logo}"/></div>
<div id="stage">{beats_html}</div>
{dock}<div id="whip"></div>
</div>
<script>
{chr(10).join(js)}
</script></body></html>"""
    open(os.path.join(out, "index.html"), "w").write(page)
    json.dump({"id": "motion-sale-poster", "name": "motion-sale-poster"}, open(os.path.join(out, "meta.json"), "w"))
    json.dump({}, open(os.path.join(out, "hyperframes.json"), "w"))
    beats_out = {"duration": DUR, "bar_s": BAR,
                 "beats": [{"beat": k, "type": beats[k]["type"], "start": round(t0, 3), "end": round(t1, 3)} for k, t0, t1 in sched],
                 "sfx": sorted(events, key=lambda e: e["t"])}
    json.dump(beats_out, open(os.path.join(os.path.dirname(out.rstrip("/")), "beats.json"), "w"), ensure_ascii=False, indent=1)
    print("built", out, "beats:", [(b["type"], b["start"]) for b in beats_out["beats"]])


if __name__ == "__main__":
    main()
