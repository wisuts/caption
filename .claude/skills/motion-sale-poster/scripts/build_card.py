"""CARD mode (user 2026-12-03, Happy New Skill 2027, look "ง บัตรสมาชิกพรีเมียม"): keep ONLY the campaign colours.
No people, no cinema ticket, no light streaks. One glossy black membership card "SKILL PASS AI" with a rainbow sheen
(campaign blue -> purple -> pink -> orange) stays on screen the whole clip and moves between scenes:
cover (card + ลด 2,000) -> courses fan out of the card -> tool logos pop around it -> card taps: ALL ACCESS ->
price (features row + 4,990) -> the card's "offer ends" field lights up 31.12.26 -> cover returns (seamless loop).
A heat-gradient pill CTA and one product line stay at the bottom.

Usage:  python build_card.py --spec poster.json --out <work>/hf     (render.sh picks it when spec has "mode": "card")

spec: bars, cta, sub_line, card {name, tag, ends},
      beats [{kind: cover|courses|tools|access|price|deadline, ...}]
"""
import argparse, html, json, math, os, shutil, subprocess

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, "config.json")))
W, H = 1080, 1920
BAR = 60 / CFG["music"]["bpm"] * 4
BG = "#070711"
FONTS = {"BebasNeue-Regular.ttf": ("Bebas", 400), "Oswald-Variable.ttf": ("Osw", "200 700"),
         "LINESeedSansTH_Rg.otf": ("Seed", 400), "LINESeedSansTH_Bd.otf": ("Seed", 700), "LINESeedSansTH_XBd.otf": ("Seed", 800)}
HEAT = "linear-gradient(90deg,#FFC46B,#FF8A45 30%,#F0503A 50%,#FF8A45 70%,#FFC46B)"
SPEC = "linear-gradient(120deg,#3D7BFF 0%,#8B3DFF 35%,#E0307A 65%,#FF8A45 100%)"
# where the card sits in each scene: x, y offset of its centre from the cover position, scale
STATE = {"cover": (0, 0, 1), "courses": (0, -230, 0.6), "tools": (0, -200, 0.62), "access": (0, -40, 0.92),
         "price": (0, -330, 0.5), "deadline": (0, -60, 0.92)}
CARD_W, CARD_H, CARD_TOP = 780, 490, 470


def esc(s):
    return html.escape(str(s))


def ff(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec, out = json.load(open(a.spec)), a.out
    A = os.path.join(out, "assets")
    os.makedirs(A, exist_ok=True)
    for f in FONTS:
        shutil.copy(os.path.join(SK, "assets/fonts/hns2027", f), os.path.join(A, f))
    shutil.copy(os.path.join(SK, "assets/logo/futureskill_logo_darktheme_hns.png"), os.path.join(A, "logo.png"))

    beats, bars = spec["beats"], spec.get("bars", {"first": 1, "each": 1.5, "return": 1})
    first, each = bars["first"] * BAR, bars["each"] * BAR
    ret = first + (len(beats) - 1) * each
    DUR = round(ret + bars["return"] * BAR, 4)
    sched = [(0, 0.0, first)] + [(k, first + (k - 1) * each, first + k * each) for k in range(1, len(beats))] + [(0, ret, DUR)]

    def loop(half):
        n = max(1, round(DUR / (2 * half)))
        return round(DUR / (2 * n), 4), 2 * n - 1

    js, ev, scenes = ["const tl=gsap.timeline({paused:true});const E='power3.out';"], [], ""
    cd = spec["card"]

    for k, b in enumerate(beats):
        sel = f"#bt{k}"
        t0k, sp = [(t0, t1 - t0) for kk, t0, t1 in sched if kk == k][0]
        kind = b["kind"]
        if kind == "cover":
            hk = b["hook"]
            vis = (f'<div class="top e">{esc(b["top"])}</div>'
                   f'<div class="hook e"><span class="ld">{esc(hk[0])}</span><span class="n heat">{esc(hk[1])}</span><span class="u">{esc(hk[2])}</span></div>'
                   f'<div class="sub e">{esc(b["sub"])}</div>')
        elif kind == "courses":  # covers fan out from behind the card like a dealt hand
            vis = '<div class="fan">'
            n = len(b["covers"])
            for j, c in enumerate(b["covers"]):
                ff("-i", c, "-vf", "scale=440:-2", "-q:v", "3", os.path.join(A, f"c{k}_{j}.jpg"))
                vis += f'<i class="fc" id="fc{k}_{j}" style="background-image:url(assets/c{k}_{j}.jpg)"></i>'
            vis += "</div>"
            js.append(f"tl.set('{sel} .fc',{{x:0,y:-260,rotation:0,scale:0.5,opacity:0}},{t0k:.3f});")
            for j in range(n):
                col, row = j % 3, j // 3
                x, y = (col - 1) * 330, row * 205
                rot = (col - 1) * 4
                tu = t0k + 0.3 + j * 0.06
                js.append(f"tl.fromTo('#fc{k}_{j}',{{x:0,y:-260,rotation:0,scale:0.5,opacity:0}},{{x:{x},y:{y},rotation:{rot},scale:1,opacity:1,duration:0.45,ease:'back.out(1.4)',immediateRender:false}},{tu:.3f});")
                if j % 3 == 0:
                    ev.append({"t": round(tu + 0.05, 3), "sfx": "pop"})
            js.append(f"tl.fromTo('{sel} .fan',{{y:0}},{{y:-40,duration:{sp:.3f},ease:'none',immediateRender:false}},{t0k:.3f});")
        elif kind == "tools":  # logos pop up in two rows under the card
            vis = '<div class="tools">'
            for j, (tname, label) in enumerate(b["tools"]):
                shutil.copy(os.path.join(SK, "assets/tools", tname + ".svg"), os.path.join(A, tname + ".svg"))
                u = f"assets/{tname}.svg"
                layers = "".join(f'<i style="background-image:url({u});transform:translateZ({-q * 2}px);filter:brightness({0.42 - q * 0.02:.2f})"></i>' for q in range(1, 10))
                vis += (f'<div class="tl" id="tl{k}_{j}"><div class="l3" style="transform:rotateX(12deg) rotateY({((j % 4) - 1.5) * -14:.0f}deg)">{layers}'
                        f'<i class="fr" style="background-image:url({u})"></i></div><span>{esc(label)}</span></div>')
            vis += "</div>"
            js.append(f"tl.set('{sel} .tl',{{opacity:0,y:80,scale:0.6}},{t0k:.3f});")
            for j in range(len(b["tools"])):
                tu = t0k + 0.3 + j * 0.07
                js.append(f"tl.fromTo('#tl{k}_{j}',{{opacity:0,y:80,scale:0.6}},{{opacity:1,y:0,scale:1,duration:0.38,ease:'back.out(1.8)',immediateRender:false}},{tu:.3f});")
                if j % 2 == 0:
                    ev.append({"t": round(tu + 0.05, 3), "sfx": "pop"})
        elif kind == "access":  # the card taps: rings spread, ALL ACCESS check lands on the card
            vis = '<div class="rip r1"></div><div class="rip r2"></div><div class="rip r3"></div>'
            tap = t0k + 0.55
            js.append(f"tl.set('{sel} .rip',{{scale:0.6,opacity:0}},{t0k:.3f});")
            for j in range(3):
                js.append(f"tl.fromTo('{sel} .rip.r{j + 1}',{{scale:0.6,opacity:0.9}},{{scale:1.9,opacity:0,duration:0.9,ease:'power2.out',immediateRender:false}},{tap + j * 0.14:.3f});")
            js.append(f"tl.set('#acc',{{opacity:0,scale:2.4}},{t0k:.3f});")
            js.append(f"tl.fromTo('#acc',{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:0.22,ease:'power4.in',immediateRender:false}},{tap:.3f});")
            js.append(f"tl.set('#acc',{{opacity:0}},{t0k + sp:.3f});")
            js.append(f"tl.fromTo('#cardt',{{scale:1}},{{scale:0.94,duration:0.12,yoyo:true,repeat:1,ease:'power2.inOut',immediateRender:false}},{tap - 0.12:.3f});")
            ev.append({"t": round(tap + 0.2, 3), "sfx": "ding"})
        elif kind == "price":
            feats = "".join(f'<div class="ft" id="ft{k}_{j}"><b class="{"" if j < 2 else "heat th"}">{esc(x)}</b><span>{esc(y)}</span></div>' for j, (x, y) in enumerate(b["feats"]))
            vis = (f'<div class="feats">{feats}</div><div class="hr"></div>'
                   f'<div class="pr"><div class="old">{esc(b["old"])}</div><div class="new heat">{esc(b["new"])}</div><div class="pl">{esc(b["line"])}</div></div>')
            js.append(f"tl.set('{sel} .ft',{{opacity:0,y:40}},{t0k:.3f});tl.set('{sel} .old',{{'--cut':0,opacity:0}},{t0k:.3f});tl.set('{sel} .new,{sel} .pl',{{opacity:0,scale:1.8}},{t0k:.3f});")
            js.append(f"tl.fromTo('{sel} .ft',{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.35,ease:E,stagger:0.1,immediateRender:false}},{t0k + 0.25:.3f});")
            js.append(f"tl.fromTo('{sel} .old',{{opacity:0}},{{opacity:1,duration:0.2,immediateRender:false}},{t0k + 0.6:.3f});")
            js.append(f"tl.fromTo('{sel} .old',{{'--cut':0}},{{'--cut':1,duration:0.25,ease:'power2.out',immediateRender:false}},{t0k + 0.85:.3f});")
            js.append(f"tl.fromTo('{sel} .new,{sel} .pl',{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:0.22,ease:'power4.in',stagger:0.08,immediateRender:false}},{t0k + 1.1:.3f});")
            ev.append({"t": round(t0k + 1.3, 3), "sfx": "ding"})
        else:  # deadline: the card's "offer ends" field lights up
            vis = f'<div class="dl"><div class="dd">{esc(b["date"])}</div><div class="dn">{esc(b["note"])}</div></div>'
            hi = t0k + 0.5
            js.append(f"tl.set('#ends',{{'--hi':0}},{t0k:.3f});tl.set('{sel} .dd,{sel} .dn',{{opacity:0,y:40}},{t0k:.3f});")
            js.append(f"tl.fromTo('#ends',{{'--hi':0}},{{'--hi':1,duration:0.3,ease:E,immediateRender:false}},{hi:.3f});")
            js.append(f"tl.set('#ends',{{'--hi':0}},{t0k + sp:.3f});")
            js.append(f"tl.fromTo('#ends',{{scale:1}},{{scale:1.25,duration:0.16,yoyo:true,repeat:1,ease:'power2.out',immediateRender:false}},{hi:.3f});")
            js.append(f"tl.fromTo('{sel} .dd,{sel} .dn',{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.35,ease:E,stagger:0.1,immediateRender:false}},{hi + 0.2:.3f});")
            ev.append({"t": round(hi + 0.05, 3), "sfx": "ding"})
        word = ""
        if b.get("word"):
            w1, w2 = b["word"]
            wt = f' style="top:{b["word_top"]}px"' if b.get("word_top") else ""
            word = f'<div class="word e"{wt}><span class="num heat">{esc(w1)}</span><span class="th">{esc(w2)}</span></div>'
        scenes += f'<div class="beat" id="bt{k}"><div class="pw">{vis}</div>{word}</div>'

    # the card moves between scene states; at every scene start, a sheen sweeps across it
    for idx, (k, t0, t1) in enumerate(sched):
        kind = beats[k]["kind"]
        x, y, s = STATE[kind]
        if idx == 0:
            js.append(f"tl.set('#cardm',{{x:{x},y:{y},scale:{s}}},0);")
            js.append("tl.set('#sheen',{x:-900},0);")
        else:
            px, py, ps = STATE[beats[sched[idx - 1][0]]["kind"]]
            js.append(f"tl.fromTo('#cardm',{{x:{px},y:{py},scale:{ps}}},{{x:{x},y:{y},scale:{s},duration:0.55,ease:'power3.inOut',immediateRender:false}},{t0 - 0.2:.3f});")
        js.append(f"tl.fromTo('#sheen',{{x:-900}},{{x:900,duration:0.7,ease:'power2.inOut',immediateRender:false}},{t0 + 0.05:.3f});")
        sel = f"#bt{k}"
        if idx == 0:
            js.append(f"tl.set('{sel}',{{opacity:1}},0);")
        else:
            js.append(f"tl.set('{sel} .e',{{opacity:0,y:50}},{t0:.3f});tl.set('{sel} .pw',{{opacity:0}},{t0:.3f});tl.set('{sel}',{{opacity:1}},{t0:.3f});")
            js.append(f"tl.fromTo('{sel} .pw',{{opacity:0}},{{opacity:1,duration:0.3,ease:E,immediateRender:false}},{t0:.3f});")
            js.append(f"tl.fromTo('{sel} .e',{{opacity:0,y:50}},{{opacity:1,y:0,duration:0.4,ease:'power4.out',stagger:0.06,immediateRender:false}},{t0 + 0.15:.3f});")
            ev += [{"t": round(t0 - 0.2, 3), "sfx": "whoosh"}]
        if idx < len(sched) - 1:
            ex = f"{sel} .e,{sel} .pw"
            js.append(f"tl.fromTo('{ex}',{{opacity:1}},{{opacity:0,duration:0.22,ease:'power2.in',immediateRender:false}},{t1 - 0.23:.3f});"
                      f"tl.set('{sel}',{{opacity:0}},{t1:.3f});tl.set('{ex}',{{opacity:1}},{t1 + 0.01:.3f});")
    # idle motion, all whole loops of the clip length
    fh, fr = loop(BAR)
    js.append(f"tl.fromTo('#cardf',{{y:-10}},{{y:10,duration:{fh},ease:'sine.inOut',yoyo:true,repeat:{fr}}},0);")
    sh, sr = loop(BAR * 2)
    js.append(f"tl.fromTo('#cardr',{{rotationY:-9,rotationX:6}},{{rotationY:9,rotationX:10,duration:{sh},ease:'sine.inOut',yoyo:true,repeat:{sr}}},0);")
    js.append(f"tl.fromTo('#rainbow',{{backgroundPosition:'0% 50%'}},{{backgroundPosition:'100% 50%',duration:{sh},ease:'sine.inOut',yoyo:true,repeat:{sr}}},0);")
    gh, gr = loop(BAR)
    js.append(f"tl.fromTo('.heat,.cta',{{backgroundPosition:'0% 50%'}},{{backgroundPosition:'100% 50%',duration:{gh},ease:'sine.inOut',yoyo:true,repeat:{gr}}},0);")
    ah, ar = loop(BAR / 2)
    js.append(f"tl.fromTo('.cta em',{{x:0}},{{x:12,duration:{ah},ease:'sine.inOut',yoyo:true,repeat:{ar}}},0);")
    bh, br = loop(BAR * 2)
    js.append(f"tl.fromTo('.gl.g1',{{x:-40,y:0}},{{x:40,y:30,duration:{bh},ease:'sine.inOut',yoyo:true,repeat:{br}}},0);")
    js.append(f"tl.fromTo('.gl.g2',{{x:40,y:20}},{{x:-40,y:-20,duration:{bh},ease:'sine.inOut',yoyo:true,repeat:{br}}},0);")
    js.append("tl.fromTo('#bt0 .hook .n',{scale:1},{scale:1.08,duration:0.18,yoyo:true,repeat:1,ease:'power2.out'},0.35);")
    ev.append({"t": 0.15, "sfx": "whoosh"})
    js.append(f"tl.set('#root',{{}},{DUR});")
    js.append("window.__timelines=window.__timelines||{};window.__timelines['main']=tl;")
    js.append("document.fonts.ready.then(()=>{for(const f of ['800 60px Seed','400 60px Bebas','400 20px Osw'])if(!document.fonts.check(f))throw new Error('font failed: '+f);});")

    cx, cy = W // 2, CARD_TOP + CARD_H // 2
    fonts = "".join(f'@font-face{{font-family:{n};src:url(assets/{f});font-weight:{w}}}' for f, (n, w) in FONTS.items())
    css = fonts + f"""
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:{W}px;height:{H}px;background:{BG};overflow:hidden}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:Seed;color:#F3EDE5;background:{BG}}}
.gl{{position:absolute;border-radius:50%;filter:blur(130px)}}
.gl.g1{{left:120px;top:380px;width:820px;height:700px;background:#8B3DFF;opacity:.42}} .gl.g2{{left:420px;top:760px;width:640px;height:520px;background:#F0503A;opacity:.26}}
.beat{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;opacity:0}}
.pw{{position:absolute;left:0;top:0;width:{W}px;height:1600px}}
.logo{{position:absolute;top:84px;left:0;width:{W}px;height:44px;background:url(assets/logo.png) center/contain no-repeat;z-index:5}}
.heat{{background:{HEAT};background-size:200% 100%;-webkit-background-clip:text;background-clip:text;color:transparent}}
.spec{{background:{SPEC};-webkit-background-clip:text;background-clip:text;color:transparent}}
.top{{position:absolute;left:0;top:300px;width:{W}px;text-align:center;font-weight:700;font-size:46px;color:#F3EDE5}}
.hook{{position:absolute;left:0;top:1110px;width:{W}px;display:flex;align-items:flex-end;justify-content:center;gap:18px;white-space:nowrap}}
.hook .ld{{font-weight:800;font-size:96px;line-height:1;margin-bottom:34px}} .hook .n{{font-family:Bebas;font-size:270px;line-height:.8}} .hook .u{{font-weight:800;font-size:58px;margin-bottom:34px}}
.sub{{position:absolute;left:0;top:1400px;width:{W}px;text-align:center;font-weight:700;font-size:38px;color:rgba(243,237,229,.92)}}
.word{{position:absolute;left:0;width:{W}px;top:1250px;display:flex;align-items:flex-end;justify-content:center;gap:18px;white-space:nowrap}}
.word .num{{font-family:Bebas;font-size:230px;line-height:.8}} .word .num:empty{{display:none}} .word .th{{font-weight:800;font-size:96px;line-height:1;margin-bottom:22px}}
#cardf{{position:absolute;left:{cx - CARD_W // 2}px;top:{CARD_TOP}px;width:{CARD_W}px;height:{CARD_H}px;z-index:3}}
#cardm{{position:absolute;left:0;top:0;width:{CARD_W}px;height:{CARD_H}px}}
#cardp{{position:absolute;left:0;top:0;width:{CARD_W}px;height:{CARD_H}px;perspective:1600px}}
#cardr{{position:absolute;left:0;top:0;width:{CARD_W}px;height:{CARD_H}px;transform-style:preserve-3d}}
#cardt{{position:absolute;left:0;top:0;width:{CARD_W}px;height:{CARD_H}px;border-radius:36px;overflow:hidden;
  background:linear-gradient(135deg,#2c2150 0%,#17132a 55%,#251536 100%);box-shadow:0 0 0 3px rgba(255,255,255,.38),inset 0 2px 0 rgba(255,255,255,.35),0 60px 120px rgba(0,0,0,.75),0 0 90px rgba(255,138,69,.22),0 0 160px rgba(139,61,255,.4)}}
#rainbow{{position:absolute;left:0;top:0;width:{CARD_W}px;height:{CARD_H}px;background:{SPEC};background-size:220% 100%;opacity:.85;
  -webkit-mask:linear-gradient(115deg,transparent 28%,#000 48%,transparent 64%)}}
#sheen{{position:absolute;left:0;top:-100px;width:260px;height:{CARD_H + 200}px;transform:rotate(18deg);background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.4),rgba(255,255,255,0))}}
.cfs{{position:absolute;left:58px;top:52px;width:240px;height:40px;background:url(assets/logo.png) 0 50%/contain no-repeat}}
.cai{{position:absolute;right:54px;top:40px;font-family:Bebas;font-size:74px;line-height:1}}
.chip{{position:absolute;left:58px;top:150px;width:110px;height:84px;border-radius:16px;background:linear-gradient(135deg,#f6e2b0,#b08840 55%,#f2d690);box-shadow:inset 0 0 0 2px rgba(80,50,10,.25)}}
.chip::after{{content:"";position:absolute;left:36px;top:0;width:38px;height:84px;border-left:2px solid rgba(80,50,10,.35);border-right:2px solid rgba(80,50,10,.35)}}
.cnm{{position:absolute;left:58px;bottom:72px;font-family:Bebas;font-size:112px;line-height:.9;letter-spacing:.06em}}
.ctg{{position:absolute;left:60px;bottom:44px;font-family:Osw;font-size:22px;letter-spacing:.36em;color:rgba(243,237,229,.92)}}
#ends{{--hi:0;position:absolute;right:54px;bottom:44px;text-align:right;transform-origin:100% 100%}}
#ends span{{display:block;font-family:Osw;font-size:18px;letter-spacing:.3em;color:rgba(243,237,229,calc(.85 + .15 * var(--hi)))}}
#ends b{{display:block;font-family:Bebas;font-weight:400;font-size:52px;line-height:1;color:rgb(calc(243 + 12 * var(--hi)),calc(237 - 145 * var(--hi)),calc(229 - 150 * var(--hi)))}}
#acc{{position:absolute;left:0;top:0;width:{CARD_W}px;height:{CARD_H}px;display:flex;align-items:center;justify-content:center;opacity:0}}
#acc b{{padding:18px 40px 10px;border-radius:60px;background:rgba(7,7,17,.8);box-shadow:0 0 0 3px #FF8A45;font-family:Bebas;font-weight:400;font-size:92px;letter-spacing:.08em;color:#FF8A45}}
.rip{{position:absolute;left:{cx - 420}px;top:{cy - 40 - 420}px;width:840px;height:840px;border-radius:50%;border:4px solid rgba(255,138,69,.7);opacity:0}}
.fan{{position:absolute;left:{cx - 200}px;top:620px;width:400px;height:225px}}
.fc{{position:absolute;left:0;top:0;width:400px;height:225px;border-radius:18px;background-size:cover;background-position:center;box-shadow:0 20px 40px rgba(0,0,0,.55),0 0 0 2px rgba(255,255,255,.1)}}
.tools{{position:absolute;left:60px;top:700px;width:960px;display:grid;grid-template-columns:repeat(4,1fr);gap:30px 0;perspective:1200px}}
.tl{{position:relative;height:250px;transform-style:preserve-3d}} .tl span{{position:absolute;left:0;top:186px;width:100%;text-align:center;font-weight:800;font-size:30px}}
.l3{{position:absolute;left:50px;top:20px;width:140px;height:140px;transform-style:preserve-3d}}
.l3 i{{position:absolute;left:0;top:0;width:100%;height:100%;background-size:contain;background-repeat:no-repeat;background-position:center}}
.feats{{position:absolute;left:60px;top:720px;width:960px;display:flex;justify-content:space-between}}
.ft{{width:310px;text-align:center}} .ft b{{display:block;font-family:Bebas;font-weight:400;font-size:130px;line-height:1}} .ft b.th{{font-family:Seed;font-weight:800;font-size:72px;line-height:1.8}}
.ft span{{font-weight:700;font-size:32px;color:#F3EDE5}}
.hr{{position:absolute;left:60px;top:960px;width:960px;height:2px;background:linear-gradient(90deg,transparent,rgba(243,237,229,.45),transparent)}}
.pr{{position:absolute;left:0;top:1000px;width:{W}px;text-align:center}}
.pr .old{{position:relative;display:inline-block;font-family:Bebas;font-size:110px;line-height:1;color:rgba(243,237,229,.72);--cut:1}}
.pr .old::after{{content:"";position:absolute;left:-10px;top:46%;height:10px;width:calc((100% + 20px) * var(--cut));background:#FF5C4F;transform:rotate(-6deg)}}
.pr .new{{display:block;font-family:Bebas;font-size:320px;line-height:.85}} .pr .pl{{font-weight:700;font-size:36px;color:rgba(243,237,229,.95);margin-top:10px}}
.dl{{position:absolute;left:0;top:930px;width:{W}px;text-align:center}}
.dd{{font-family:Bebas;font-size:200px;line-height:.9;color:#FF5C4F;filter:drop-shadow(0 6px 0 rgba(0,0,0,.5))}} .dn{{font-weight:800;font-size:46px;margin-top:6px}}
.cta{{position:absolute;left:140px;top:1640px;width:800px;height:120px;border-radius:60px;z-index:6;background:{HEAT};background-size:200% 100%;color:#1a0a06;font-weight:800;font-size:50px;
  display:flex;align-items:center;justify-content:center;gap:18px;box-shadow:0 20px 60px rgba(240,80,58,.35)}}
.cta em{{display:inline-block;font-style:normal}}
.under{{position:absolute;left:0;top:1790px;width:{W}px;text-align:center;font-weight:700;font-size:30px;color:rgba(243,237,229,.88);z-index:6}}
"""
    card = (f'<div id="cardf"><div id="cardm"><div id="cardp"><div id="cardr"><div id="cardt"><div id="rainbow"></div><i id="sheen"></i>'
            f'<div class="cfs"></div><div class="cai spec">AI</div><div class="chip"></div><div class="cnm">{esc(cd["name"])}</div><div class="ctg">{esc(cd["tag"])}</div>'
            f'<div id="ends"><span>OFFER ENDS</span><b>{esc(cd["ends"])}</b></div><div id="acc"><b><span class="heat">ALL ACCESS</span> ✓</b></div>'
            '</div></div></div></div></div>')
    c = spec["cta"]
    body = (f'<div class="gl g1"></div><div class="gl g2"></div>{scenes}{card}<div class="logo"></div>'
            f'<div class="cta"><span>{esc(c)}</span><em>→</em></div><div class="under">{esc(spec["sub_line"])}</div>')
    page = (f'<!doctype html><html lang="th"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>'
            f'<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{css}</style></head><body>'
            f'<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="30">{body}</div>'
            f'<script>{chr(10).join(js)}</script></body></html>')
    open(os.path.join(out, "index.html"), "w").write(page)
    json.dump({"id": "motion-sale-poster", "name": "motion-sale-poster"}, open(os.path.join(out, "meta.json"), "w"))
    json.dump({}, open(os.path.join(out, "hyperframes.json"), "w"))
    bj = {"duration": DUR, "bar_s": BAR, "beats": [{"beat": k, "type": "card", "start": round(a_, 3), "end": round(b_, 3)} for k, a_, b_ in sched],
          "sfx": sorted(ev, key=lambda e: e["t"])}
    json.dump(bj, open(os.path.join(os.path.dirname(out.rstrip("/")), "beats.json"), "w"), ensure_ascii=False, indent=1)
    print("built", out, DUR, "s")


if __name__ == "__main__":
    main()
