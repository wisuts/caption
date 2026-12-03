"""GLANCE mode (user 2026-12-03, Happy New Skill 2027, option "ข้อความเดียว ย้ำด้วยภาพ"): understood without paying attention.
Every scene = ONE full-screen picture + 2-3 huge words (or the number itself is the picture). People only on the cover;
the rest is real product: course wall, a real lesson on a phone, the price cut, the deadline stamp.
A slim cream ticket (product + discount) and a heat ticket-stub CTA stay at the bottom.

Usage:  python build_glance.py --spec poster.json --out <work>/hf      (render.sh picks this when spec has "mode": "glance")

spec:
  bars, bg, ticket {name, tag, save}, cta {text, tag}
  beats [{kind: video|logos|tools|wall|unlock|phone|price|calendar|stamp, word?, ...}]
"""
import argparse, html, json, math, os, shutil, subprocess

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, "config.json")))
W, H = 1080, 1920
BAR = 60 / CFG["music"]["bpm"] * 4
BG = "#070711"
PH = 1460
FONTS = {"BebasNeue-Regular.ttf": ("Bebas", 400), "Oswald-Variable.ttf": ("Osw", "200 700"),
         "LINESeedSansTH_Rg.otf": ("Seed", 400), "LINESeedSansTH_Bd.otf": ("Seed", 700), "LINESeedSansTH_XBd.otf": ("Seed", 800)}
HEAT = "linear-gradient(90deg,#FFC46B,#FF8A45 30%,#F0503A 50%,#FF8A45 70%,#FFC46B)"


def esc(s):
    return html.escape(str(s))


def ff(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def shrink(src, dst, w):
    ff("-i", src, "-vf", f"scale={w}:-2", "-q:v", "3", dst)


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
    for k, b in enumerate(beats):
        sel = f"#bt{k}"
        spans = [(t0, t1 - t0) for kk, t0, t1 in sched if kk == k]
        t0k, sp = spans[0]
        bgimg = ""
        if b["kind"] != "video":
            shrink(spec["bg"], os.path.join(A, f"bg{k}.jpg"), 1400)
            bgimg = f'<img class="fill bgs" src="assets/bg{k}.jpg"/><div class="dim"></div>'
            js.append(f"tl.fromTo('{sel} .bgs',{{scale:1.12,x:-30}},{{scale:1.12,x:30,duration:{sp:.3f},ease:'none',immediateRender:false}},{t0k:.3f});")
            for vs, vd in spans[1:]:  # returning cover drifts back, so the last frame matches frame 0
                js.append(f"tl.fromTo('{sel} .bgs',{{scale:1.12,x:30}},{{scale:1.12,x:-30,duration:{vd:.3f},ease:'none',immediateRender:false}},{vs:.3f});")
        if b["kind"] == "video":
            vis = ""
            for n, (vs, vd) in enumerate(spans):
                rev = n > 0
                name = f"v{k}_{n}.mp4"
                nf = round(vd * 30) + (0 if rev else 3)
                ff("-i", b["src"], "-vf", f"fps=30,trim=end_frame={nf},setpts=PTS-STARTPTS" + (",reverse" if rev else "")
                   + f",scale={W}:{PH}:force_original_aspect_ratio=increase,crop={W}:{PH}:(iw-{W})/2:0",
                   "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", os.path.join(A, name))
                vis += (f'<video id="v{k}_{n}" class="clip fill" src="assets/{name}" data-start="{vs:.3f}" data-duration="{vd:.3f}" '
                        f'data-track-index="{2 + n}" muted playsinline></video>')
        elif b["kind"] == "wall":
            covs = []
            for j, c in enumerate(b["covers"]):
                shrink(c, os.path.join(A, f"w{k}_{j}.jpg"), 440)
                covs.append(f"assets/w{k}_{j}.jpg")
            per = max(1, len(covs) // 5)
            vis = '<div class="wallm"><div class="wall">'
            for r in range(5):
                ims = covs[r * per:(r + 1) * per] * 2
                vis += f'<div class="wrow r{r}" style="top:{150 + r * 236}px">' + "".join(f'<i style="background-image:url({x})"></i>' for x in ims) + "</div>"
                a_, b_ = (0, -600) if r % 2 == 0 else (-600, 0)
                js.append(f"tl.fromTo('{sel} .wrow.r{r}',{{x:{a_}}},{{x:{b_},duration:{sp:.3f},ease:'none',immediateRender:false}},{t0k:.3f});")
            vis += "</div></div>"
        elif b["kind"] == "phone":
            name = f"les{k}.mp4"
            ff("-ss", str(b.get("from", 0)), "-i", b["src"], "-t", f"{sp + 0.1:.3f}", "-vf", "fps=30,scale=960:-2", "-an", "-c:v", "libx264",
               "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(A, name))
            vis = (f'<div class="phone"><video id="les{k}" class="clip" src="assets/{name}" data-start="{t0k:.3f}" data-duration="{sp:.3f}" '
                   f'data-track-index="5" muted playsinline></video></div>')
            js.append(f"tl.set('{sel} .phone',{{opacity:0,y:160,rotation:-6,scale:0.9}},{t0k:.3f});")
            js.append(f"tl.fromTo('{sel} .phone',{{opacity:0,y:160,rotation:-6,scale:0.9}},{{opacity:1,y:0,rotation:-3,scale:1,duration:0.5,ease:E,immediateRender:false}},{t0k + 0.05:.3f});")
            js.append(f"tl.fromTo('{sel} .phone',{{rotation:-3}},{{rotation:0,duration:{sp - 0.6:.3f},ease:'sine.inOut',immediateRender:false}},{t0k + 0.55:.3f});")
        elif b["kind"] == "price":
            vis = (f'<div class="pr"><div class="lab">{esc(b["label"])}</div><div class="old">{esc(b["old"])}</div>'
                   f'<div class="new heat">{esc(b["new"])}</div><div class="unit">{esc(b["unit"])}</div></div>')
            js.append(f"tl.set('{sel} .old',{{'--cut':0,opacity:0,y:60}},{t0k:.3f});tl.set('{sel} .new,{sel} .unit',{{opacity:0,scale:2}},{t0k:.3f});")
            js.append(f"tl.fromTo('{sel} .old',{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.3,ease:E,immediateRender:false}},{t0k + 0.1:.3f});")
            js.append(f"tl.fromTo('{sel} .old',{{'--cut':0}},{{'--cut':1,duration:0.3,ease:'power2.out',immediateRender:false}},{t0k + 0.5:.3f});")
            js.append(f"tl.fromTo('{sel} .new,{sel} .unit',{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:0.22,ease:'power4.in',stagger:0.06,immediateRender:false}},{t0k + 0.85:.3f});")
            js.append(f"tl.fromTo('{sel} .pr',{{y:0}},{{y:14,duration:0.06,yoyo:true,repeat:1,immediateRender:false}},{t0k + 1.07:.3f});")
            ev.append({"t": round(t0k + 1.05, 3), "sfx": "ding"})
        elif b["kind"] == "unlock":  # every course unlocks: grey + padlock -> colour, in a wave
            lock = ('<svg class="lk" viewBox="0 0 60 70"><path class="sh" d="M16 32 V20 a14 14 0 0 1 28 0 V32" fill="none" stroke="#F3EDE5" stroke-width="7"/>'
                    '<rect x="8" y="30" width="44" height="36" rx="4" fill="#F3EDE5"/><circle cx="30" cy="46" r="5" fill="#16121C"/></svg>')
            vis = '<div class="ugrid">'
            for j, c in enumerate(b["covers"][:12]):
                shrink(c, os.path.join(A, f"u{k}_{j}.jpg"), 420)
                u = f"assets/u{k}_{j}.jpg"
                vis += f'<div class="ut" id="ut{k}_{j}"><i class="g" style="background-image:url({u})"></i><i class="c" style="background-image:url({u})"></i>{lock}</div>'
            vis += "</div>"
            order = sorted(range(12), key=lambda j: (j // 3 + j % 3, j))  # diagonal wave
            js.append(f"tl.set('{sel} .ut .c',{{opacity:0}},{t0k:.3f});tl.set('{sel} .ut .lk',{{opacity:1,scale:1}},{t0k:.3f});tl.set('{sel} .ut .sh',{{y:0}},{t0k:.3f});")
            for n, j in enumerate(order):
                tu, u = t0k + 0.45 + n * 0.08, f"#ut{k}_{j}"
                js.append(f"tl.fromTo('{u} .sh',{{y:0}},{{y:-10,duration:0.12,ease:'power2.out',immediateRender:false}},{tu:.3f});"
                          f"tl.fromTo('{u} .lk',{{opacity:1,scale:1}},{{opacity:0,scale:1.5,duration:0.22,ease:'power2.in',immediateRender:false}},{tu + 0.12:.3f});"
                          f"tl.fromTo('{u} .c',{{opacity:0}},{{opacity:1,duration:0.2,immediateRender:false}},{tu + 0.12:.3f});"
                          f"tl.fromTo('{u}',{{scale:1}},{{scale:1.08,duration:0.1,yoyo:true,repeat:1,immediateRender:false}},{tu + 0.12:.3f});")
                if n % 4 == 0:
                    ev.append({"t": round(tu + 0.1, 3), "sfx": "pop"})
        elif b["kind"] == "calendar":  # tear-off calendar: days ripped off faster and faster, stops on the last day
            days = b["days"]
            pages = ""
            for j, d in enumerate(days):
                last = j == len(days) - 1
                pages += (f'<div class="pg{" last" if last else ""}" id="pg{k}_{j}" style="z-index:{100 - j}"><b>{esc(d)}</b>'
                          + (f'<span>{esc(b["last_note"])}</span>' if last else "") + "</div>")
            vis = (f'<div class="cal"><div class="calh">{esc(b["month"])}<i class="ring r1"></i><i class="ring r2"></i></div>'
                   f'<div class="pages">{pages}</div></div>')
            js.append(f"tl.set('{sel} .pg',{{x:0,y:0,rotation:0,opacity:1}},{t0k:.3f});tl.set('{sel} .pg.last b',{{scale:1}},{t0k:.3f});")
            tt, gap = t0k + 0.45, 0.3
            for j in range(len(days) - 1):
                pg = f"#pg{k}_{j}"
                side = 1 if j % 2 == 0 else -1
                js.append(f"tl.to('{pg}',{{x:{220 * side},y:460,rotation:{28 * side},opacity:0,duration:0.28,ease:'power2.in'}},{tt:.3f});")
                if j % 2 == 0:
                    ev.append({"t": round(tt, 3), "sfx": "whoosh" if j == 0 else "pop"})
                tt += gap
                gap = max(0.1, gap * 0.8)
            js.append(f"tl.fromTo('{sel} .pg.last b',{{scale:1}},{{scale:1.12,duration:0.14,yoyo:true,repeat:1,ease:'power2.out',immediateRender:false}},{tt + 0.05:.3f});")
            js.append(f"tl.fromTo('{sel} .cal',{{y:0}},{{y:14,duration:0.06,yoyo:true,repeat:1,immediateRender:false}},{tt + 0.05:.3f});")
            js.append(f"tl.fromTo('#flare',{{x:0,opacity:0}},{{x:2100,opacity:1,duration:0.45,ease:'power2.inOut',immediateRender:false}},{tt:.3f});tl.set('#flare',{{opacity:0}},{tt + 0.46:.3f});")
            ev.append({"t": round(tt + 0.05, 3), "sfx": "ding"})
        elif b["kind"] == "logos":  # no-people cover (user 2026-12-03): 3D tool logos (no tiles, no neon) around a campaign ticket; they burst out of it when the cover returns
            n_ = len(b["tools"])
            bars_ = "".join(f'<b style="width:{[2, 1, 3, 1, 2, 4, 1, 2, 1, 3][q % 10]}px;margin-right:{[2, 3, 1, 2, 4, 1, 3, 2, 1, 2][(q * 3) % 10]}px"></b>' for q in range(38))
            vis = (f'<div class="lring"><div class="ctk"><div class="ctkin"><div class="ct" style="background-image:linear-gradient(180deg,rgba(7,7,17,.2),rgba(7,7,17,.85)),url(assets/bg{k}.jpg)">'
                   f'<i class="clogo"></i><div class="cov">TICKET 03 · ANNUAL</div><div class="ctt">SKILL<br>PASS AI</div></div>'
                   f'<div class="cb"><div class="crow"><span>{esc(b.get("ticket_left", "ทุกแพ็ก"))}</span><em>ลด <strong>{esc(spec["ticket"]["save"])}</strong></em></div>'
                   f'<div class="cft"><div class="csn">NO. FS27–03<br>ADMIT ONE</div><div class="cbc">{bars_}</div></div></div></div></div>')
            pos = []
            for j, tname in enumerate(b["tools"]):
                shutil.copy(os.path.join(SK, "assets/tools", tname + ".svg"), os.path.join(A, tname + ".svg"))
                ang = -90 + 180 / n_ + j * 360 / n_
                x, y = round(410 * math.cos(math.radians(ang))), round(350 * math.sin(math.radians(ang)))
                pos.append((x, y))
                ry, rx = round(-x / 410 * 30), round(y / 350 * 16)
                u = f"assets/{tname}.svg"
                layers = "".join(f'<i style="background-image:url({u});transform:translateZ({-q * 2}px);filter:brightness({0.42 - q * 0.02:.2f})"></i>' for q in range(1, 12))
                vis += (f'<div class="lf f{j % 2}" style="left:{540 + x - 75}px;top:{570 + y - 75}px"><div class="lb" id="lg{k}_{j}">'
                        f'<div class="l3 s{j % 2}" style="transform:rotateX({rx}deg) rotateY({ry}deg)">{layers}<i class="fr" style="background-image:url({u})"></i></div>'
                        f'<div class="lsh"></div></div></div>')
            vis += "</div>"
            fh, fr = loop(BAR / 2)
            js.append(f"tl.fromTo('{sel} .lf.f0',{{y:-12}},{{y:12,duration:{fh},ease:'sine.inOut',yoyo:true,repeat:{fr}}},0);")
            js.append(f"tl.fromTo('{sel} .lf.f1',{{y:12}},{{y:-12,duration:{fh},ease:'sine.inOut',yoyo:true,repeat:{fr}}},0);")
            sh, sr = loop(BAR)  # logos turn left/right in 3D
            js.append(f"tl.fromTo('{sel} .l3.s0',{{rotationY:'-=18'}},{{rotationY:'+=36',duration:{sh},ease:'sine.inOut',yoyo:true,repeat:{sr}}},0);")
            js.append(f"tl.fromTo('{sel} .l3.s1',{{rotationY:'+=18'}},{{rotationY:'-=36',duration:{sh},ease:'sine.inOut',yoyo:true,repeat:{sr}}},0);")
            js.append(f"tl.fromTo('{sel} .ctkin',{{rotationY:-10}},{{rotationY:10,duration:{sh},ease:'sine.inOut',yoyo:true,repeat:{sr}}},0);")
            js.append(f"tl.fromTo('{sel} .lring',{{scale:1}},{{scale:1.08,duration:0.18,yoyo:true,repeat:1,ease:'power2.out'}},0.35);")
            for vs, vd in spans[1:]:  # returning cover: logos shoot out of the ticket, land where frame 0 has them
                for j, (x, y) in enumerate(pos):
                    js.append(f"tl.set('#lg{k}_{j}',{{x:{-x},y:{-y},scale:0.2,opacity:0}},{vs:.3f});")
                    js.append(f"tl.fromTo('#lg{k}_{j}',{{x:{-x},y:{-y},scale:0.2,opacity:0}},{{x:0,y:0,scale:1,opacity:1,duration:0.45,ease:'back.out(1.6)',immediateRender:false}},{vs + 0.1 + j * 0.04:.3f});")
                js.append(f"tl.fromTo('{sel} .ctk',{{scale:1.3}},{{scale:1,duration:0.3,ease:E,immediateRender:false}},{vs + 0.05:.3f});")
                ev.append({"t": round(vs + 0.12, 3), "sfx": "pop"})
        elif b["kind"] == "tools":  # 20+ tools: 3D logos drop into a grid one by one, last cell = "+N"
            vis = '<div class="tgrid">'
            for j, (tname, label) in enumerate(b["tools"]):
                shutil.copy(os.path.join(SK, "assets/tools", tname + ".svg"), os.path.join(A, tname + ".svg"))
                u = f"assets/{tname}.svg"
                layers = "".join(f'<i style="background-image:url({u});transform:translateZ({-q * 2}px);filter:brightness({0.42 - q * 0.02:.2f})"></i>' for q in range(1, 10))
                vis += (f'<div class="tt" id="tt{k}_{j}"><div class="l3 t" style="transform:rotateX(14deg) rotateY({(j % 3 - 1) * -22}deg)">{layers}'
                        f'<i class="fr" style="background-image:url({u})"></i></div><span>{esc(label)}</span></div>')
            vis += f'<div class="tt more" id="tt{k}_{len(b["tools"])}"><b class="heat">{esc(b["more"])}</b><span>{esc(b["more_label"])}</span></div></div>'
            js.append(f"tl.set('{sel} .tt',{{opacity:0,y:-220,rotation:-8}},{t0k:.3f});")
            for j in range(len(b["tools"]) + 1):
                tu = t0k + 0.35 + j * 0.09
                js.append(f"tl.fromTo('#tt{k}_{j}',{{opacity:0,y:-220,rotation:-8}},{{opacity:1,y:0,rotation:0,duration:0.32,ease:'back.out(1.8)',immediateRender:false}},{tu:.3f});")
                if j % 3 == 0:
                    ev.append({"t": round(tu + 0.1, 3), "sfx": "pop"})
            js.append(f"tl.fromTo('{sel} .tgrid',{{rotationY:-6}},{{rotationY:6,duration:{sp:.3f},ease:'sine.inOut',immediateRender:false}},{t0k:.3f});")
        else:  # stamp
            vis = f'<div class="stampw"><div class="stamp"><span>{esc(b["top"])}</span><b>{esc(b["text"])}</b></div></div>'
            js.append(f"tl.set('{sel} .stamp',{{opacity:0,scale:2.6}},{t0k:.3f});")
            js.append(f"tl.fromTo('{sel} .stamp',{{opacity:0,scale:2.6}},{{opacity:1,scale:1,duration:0.2,ease:'power4.in',immediateRender:false}},{t0k + 0.3:.3f});")
            js.append(f"tl.fromTo('{sel} .stampw',{{y:0}},{{y:16,duration:0.06,yoyo:true,repeat:1,immediateRender:false}},{t0k + 0.5:.3f});")
            ev.append({"t": round(t0k + 0.48, 3), "sfx": "ding"})
        word = ""
        if b.get("hook"):
            hk = b["hook"]
            word = f'<div class="hook e"><span class="ld">{esc(hk[0])}</span><span class="n heat">{esc(hk[1])}</span><span class="u">{esc(hk[2])}</span></div>'
        elif b.get("word"):
            w1, w2 = b["word"]
            word = f'<div class="word e"><span class="num heat">{esc(w1)}</span><span class="th">{esc(w2)}</span></div>'
        scenes += f'<div class="beat" id="bt{k}"><div class="pw">{bgimg}{vis}</div><div class="shade"></div>{word}</div>'

    for idx, (k, t0, t1) in enumerate(sched):
        sel = f"#bt{k}"
        if idx == 0:
            js.append(f"tl.set('{sel}',{{opacity:1}},0);")
        else:
            js.append(f"tl.set('{sel} .e',{{opacity:0,scale:1.4}},{t0:.3f});tl.set('{sel} .pw',{{opacity:0,scale:1.1}},{t0:.3f});tl.set('{sel}',{{opacity:1}},{t0:.3f});")
            js.append(f"tl.fromTo('{sel} .pw',{{opacity:0,scale:1.1}},{{opacity:1,scale:1,duration:0.45,ease:E,immediateRender:false}},{t0:.3f});")
            js.append(f"tl.fromTo('{sel} .e',{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:0.35,ease:'power4.out',immediateRender:false}},{t0 + 0.15:.3f});")
            js.append(f"tl.fromTo('#flare',{{x:0,opacity:0}},{{x:2100,opacity:1,duration:0.5,ease:'power2.inOut',immediateRender:false}},{t0 - 0.2:.3f});tl.set('#flare',{{opacity:0}},{t0 + 0.31:.3f});")
            ev += [{"t": round(t0 - 0.2, 3), "sfx": "whoosh"}, {"t": round(t0 + 0.15, 3), "sfx": "pop"}]
        if idx < len(sched) - 1:
            ex = f"{sel} .e,{sel} .pw"
            js.append(f"tl.fromTo('{ex}',{{opacity:1}},{{opacity:0,duration:0.26,ease:'power2.in',immediateRender:false}},{t1 - 0.27:.3f});"
                      f"tl.set('{sel}',{{opacity:0}},{t1:.3f});tl.set('{ex}',{{opacity:1}},{t1 + 0.01:.3f});")
    js.append("tl.fromTo('#flare',{x:0,opacity:0},{x:2100,opacity:1,duration:0.6,ease:'power2.inOut'},0.15);tl.set('#flare',{opacity:0},0.76);")
    js.append("tl.fromTo('#bt0 .hook .n',{scale:1},{scale:1.1,duration:0.18,yoyo:true,repeat:1,ease:'power2.out'},0.35);")
    ev.append({"t": 0.15, "sfx": "whoosh"})
    gh, gr = loop(BAR)
    js.append(f"tl.fromTo('.heat,.cta',{{backgroundPosition:'0% 50%'}},{{backgroundPosition:'100% 50%',duration:{gh},ease:'sine.inOut',yoyo:true,repeat:{gr}}},0);")
    ah, ar = loop(BAR / 2)
    js.append(f"tl.fromTo('.cta em',{{x:0}},{{x:12,duration:{ah},ease:'sine.inOut',yoyo:true,repeat:{ar}}},0);")
    tt, fp = 2 * BAR, True
    while tt < DUR - 0.5:
        ir = "" if fp else ",immediateRender:false"
        fp = False
        js.append(f"tl.fromTo('.shine',{{x:0}},{{x:1400,duration:0.8,ease:'power1.inOut'{ir}}},{tt:.3f});")
        js.append(f"tl.fromTo('.save',{{scale:1}},{{scale:1.12,duration:0.2,yoyo:true,repeat:1{ir}}},{tt + 0.2:.3f});")
        ev.append({"t": round(tt, 3), "sfx": "sparkle"})
        tt += 2 * BAR
    js.append(f"tl.set('#root',{{}},{DUR});")
    js.append("window.__timelines=window.__timelines||{};window.__timelines['main']=tl;")
    js.append("document.fonts.ready.then(()=>{for(const f of ['800 60px Seed','400 60px Bebas','400 20px Osw'])if(!document.fonts.check(f))throw new Error('font failed: '+f);});")

    t, c = spec["ticket"], spec["cta"]
    fonts = "".join(f'@font-face{{font-family:{n};src:url(assets/{f});font-weight:{w}}}' for f, (n, w) in FONTS.items())
    css = fonts + f"""
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:{W}px;height:{H}px;background:{BG};overflow:hidden}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:Seed;color:#F3EDE5;background:{BG}}}
.beat{{position:absolute;inset:0;opacity:0}}
.pw{{position:absolute;left:0;top:0;width:{W}px;height:{PH}px;overflow:hidden}}
.fill{{position:absolute;left:0;top:0;width:{W}px;height:{PH}px;object-fit:cover}}
.dim{{position:absolute;inset:0;background:rgba(7,7,17,.45)}}
.shade{{position:absolute;left:0;top:0;width:{W}px;height:{PH + 2}px;background:linear-gradient(180deg,rgba(7,7,17,.6) 0%,rgba(7,7,17,0) 14%,rgba(7,7,17,0) 55%,rgba(7,7,17,.88) 82%,{BG} 100%)}}
.logo{{position:absolute;top:84px;left:0;width:{W}px;text-align:center;z-index:5}} .logo img{{height:44px}}
.heat{{background:{HEAT};background-size:200% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 4px 0 rgba(0,0,0,.5)) drop-shadow(0 0 40px rgba(240,80,58,.5))}}
.hook,.word{{position:absolute;left:0;width:{W}px;top:1080px;display:flex;align-items:flex-end;justify-content:center;gap:20px;white-space:nowrap}}
.hook .ld{{font-weight:800;font-size:110px;line-height:1;margin-bottom:36px}} .hook .u{{font-weight:800;font-size:60px;margin-bottom:36px}}
.hook .n{{font-family:Bebas;font-size:300px;line-height:.8}}
.word .num{{font-family:Bebas;font-size:280px;line-height:.8}} .word .th{{font-weight:800;font-size:104px;line-height:1;margin-bottom:28px;text-shadow:0 6px 30px rgba(0,0,0,.6)}}
.word .num:empty{{display:none}}
.wallm{{position:absolute;inset:0;-webkit-mask-image:linear-gradient(180deg,transparent 0,transparent 9%,#000 17%,#000 100%)}}
.wall{{position:absolute;inset:0;transform:rotate(-6deg) scale(1.15);transform-origin:50% 40%}}
.wrow{{position:absolute;left:-200px;display:flex;gap:18px}} .wrow i{{display:block;flex:none;width:380px;height:214px;background-size:cover;background-position:center;box-shadow:0 0 30px rgba(193,38,112,.45)}}
.phone{{position:absolute;left:40px;top:330px;width:1000px;height:580px;border-radius:64px;background:#0b0a12;padding:26px;
  box-shadow:0 0 0 5px #2a2635,0 0 70px rgba(105,41,168,.7),0 40px 60px rgba(0,0,0,.6)}}
.phone video{{width:100%;height:100%;object-fit:cover;border-radius:40px;display:block}}
.pr{{position:absolute;left:0;top:260px;width:{W}px;text-align:center}}
.pr .lab{{font-weight:800;font-size:60px}}
.pr .old{{position:relative;display:inline-block;margin-top:20px;font-family:Bebas;font-size:200px;line-height:1;color:rgba(243,237,229,.55);--cut:1}}
.pr .old::after{{content:"";position:absolute;left:-10px;top:48%;height:16px;width:calc((100% + 20px) * var(--cut));background:#D93636;transform:rotate(-8deg);box-shadow:0 0 20px rgba(217,54,54,.7)}}
.pr .new{{display:block;font-family:Bebas;font-size:400px;line-height:.85;margin-top:10px}} .pr .unit{{font-weight:800;font-size:70px}}
.stampw{{position:absolute;left:0;top:380px;width:{W}px;display:flex;justify-content:center}}
.stamp{{padding:30px 60px 40px;border:14px solid #D93636;color:#D93636;text-align:center;transform:rotate(-8deg);background:rgba(246,241,234,.95);
  box-shadow:0 0 80px rgba(217,54,54,.45),0 30px 50px rgba(0,0,0,.6)}}
.stamp span{{display:block;font-family:Osw;font-weight:500;font-size:40px;letter-spacing:.3em;padding-left:.3em}} .stamp b{{display:block;font-weight:800;font-size:190px;line-height:1.1}}
.ugrid{{position:absolute;left:44px;top:190px;width:992px;display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.ut{{position:relative;aspect-ratio:16/9}} .ut i{{position:absolute;inset:0;background-size:cover;background-position:center}}
.ut .g{{filter:grayscale(1) brightness(.4)}} .ut .c{{box-shadow:0 0 30px rgba(255,138,69,.55)}}
.lk{{position:absolute;left:50%;top:50%;width:64px;height:74px;margin:-37px 0 0 -32px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.6))}}
.cal{{position:absolute;left:{W // 2 - 300}px;top:210px;width:600px;height:760px;filter:drop-shadow(0 0 50px rgba(105,41,168,.6)) drop-shadow(0 30px 40px rgba(0,0,0,.6))}}
.calh{{position:relative;height:150px;background:linear-gradient(180deg,#7a34c2,#4a1d7e);color:#F3EDE5;font-weight:800;font-size:64px;display:flex;align-items:center;justify-content:center;z-index:200}}
.ring{{position:absolute;top:-26px;width:30px;height:64px;border-radius:15px;background:linear-gradient(90deg,#9c95a8,#F3EDE5,#9c95a8)}} .ring.r1{{left:130px}} .ring.r2{{right:130px}}
.pages{{position:absolute;left:0;top:150px;width:600px;height:610px}}
.pg{{position:absolute;left:0;top:0;width:600px;height:610px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#16121C;transform-origin:50% 0;
  background:repeating-linear-gradient(90deg,rgba(22,18,28,.035) 0 1px,transparent 1px 3px),linear-gradient(180deg,#F6F1EA,#E4DACF 70%,#d3c7ba);border-top:3px dashed rgba(22,18,28,.3)}}
.pg b{{font-family:Bebas;font-weight:400;font-size:400px;line-height:.9}}
.pg.last b{{color:#D93636;text-shadow:0 0 40px rgba(217,54,54,.45)}} .pg.last span{{font-weight:800;font-size:56px;color:#D93636;margin-top:-10px}}
.lring{{position:absolute;left:0;top:0;width:{W}px;height:1200px;transform-origin:540px 570px;perspective:1200px;perspective-origin:540px 570px}}
.ctk{{position:absolute;left:{540 - 175}px;top:{570 - 270}px;width:350px;height:540px;transform-style:preserve-3d}}
.ctkin{{position:absolute;left:0;top:0;width:350px;height:540px;transform:rotate(-4deg);filter:drop-shadow(0 30px 40px rgba(0,0,0,.65)) drop-shadow(0 0 1px rgba(193,128,255,.9)) drop-shadow(0 0 36px rgba(105,41,168,.6));
  -webkit-mask:radial-gradient(circle 7px at 50% 0,#0000 96%,#000) 50% 0/18px 51% repeat-x,radial-gradient(circle 7px at 50% 100%,#0000 96%,#000) 50% 100%/18px 51% repeat-x}}
.ct{{position:absolute;left:0;top:0;width:350px;height:330px;background-size:cover;background-position:40% 30%;text-align:center;color:#F3EDE5}}
.clogo{{display:block;height:30px;margin:34px auto 0;background:url(assets/logo.png) center/contain no-repeat}}
.cov{{font-family:Osw;font-size:15px;letter-spacing:.42em;padding-left:.42em;margin-top:42px;opacity:.85}}
.ctt{{font-family:Bebas;font-size:100px;line-height:.92;letter-spacing:.08em;padding-left:.08em;margin-top:10px;background:linear-gradient(180deg,#fff 0%,#F3EDE5 40%,#9c95a8 56%,#efe8e0 70%,#b8afc0 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 3px 0 rgba(0,0,0,.5))}}
.cb{{position:absolute;left:0;top:330px;width:350px;height:210px;padding:24px 28px 0;color:#16121C;
  background:linear-gradient(115deg,rgba(255,255,255,0) 30%,rgba(255,255,255,.7) 46%,rgba(255,255,255,0) 60%),repeating-linear-gradient(90deg,rgba(22,18,28,.035) 0 1px,transparent 1px 3px),linear-gradient(180deg,#F6F1EA,#E4DACF 60%,#d3c7ba)}}
.cb::before{{content:"";position:absolute;left:18px;right:18px;top:0;border-top:3px dashed rgba(22,18,28,.35)}}
.crow{{display:flex;justify-content:space-between;align-items:baseline;font-weight:800;font-size:24px}} .crow em{{font-style:normal;color:#D93636}} .crow strong{{font-family:Bebas;font-weight:400;font-size:66px}}
.cft{{display:flex;justify-content:space-between;align-items:flex-end;margin-top:18px}}
.csn{{font-family:Osw;font-size:13px;letter-spacing:.26em;line-height:1.7;color:rgba(22,18,28,.62)}} .cbc{{display:flex;height:52px}} .cbc b{{display:block;background:#16121C;height:100%}}
.lf,.lb{{position:absolute;width:150px;height:150px;transform-style:preserve-3d}} .lb{{left:0;top:0}}
.l3{{position:absolute;left:0;top:0;width:150px;height:150px;transform-style:preserve-3d}}
.l3 i{{position:absolute;left:6%;top:6%;width:88%;height:88%;background-size:contain;background-repeat:no-repeat;background-position:center}}
.l3 .fr{{filter:brightness(1.08) contrast(1.05)}}
.lsh{{position:absolute;left:15%;top:100%;width:70%;height:26px;margin-top:10px;background:radial-gradient(ellipse,rgba(0,0,0,.55),transparent 70%)}}
.tgrid{{position:absolute;left:90px;top:190px;width:900px;display:grid;grid-template-columns:repeat(3,1fr);gap:34px 30px;perspective:1200px;transform-style:preserve-3d}}
.tt{{position:relative;height:250px;transform-style:preserve-3d}} .l3.t{{left:60px;top:10px;width:160px;height:160px}}
.tt span{{position:absolute;left:0;bottom:6px;width:100%;text-align:center;font-weight:800;font-size:34px;text-shadow:0 4px 16px rgba(0,0,0,.7)}}
.tt.more{{display:flex;flex-direction:column;align-items:center;justify-content:center}}
.tt.more b{{font-family:Bebas;font-weight:400;font-size:170px;line-height:.9}} .tt.more span{{position:static;font-size:32px}}
#flare{{position:absolute;left:-500px;top:0;width:260px;height:{PH}px;z-index:4;mix-blend-mode:screen;opacity:0;
  background:linear-gradient(90deg,transparent,rgba(255,196,107,.55),rgba(255,255,255,.8),rgba(240,80,58,.5),transparent);filter:blur(10px)}}
.tk{{position:absolute;left:56px;top:1470px;width:968px;height:160px;z-index:6;--s:10px;--n:24px;filter:drop-shadow(0 0 30px rgba(105,41,168,.55)) drop-shadow(0 16px 26px rgba(0,0,0,.6))}}
.paper{{position:relative;width:100%;height:100%;overflow:hidden;padding:0 46px;display:flex;align-items:center;justify-content:space-between;color:#16121C;
  background:repeating-linear-gradient(90deg,rgba(22,18,28,.035) 0 1px,transparent 1px 3px),linear-gradient(180deg,#F6F1EA,#E4DACF 60%,#d3c7ba);
  -webkit-mask:radial-gradient(circle var(--s) at 50% 0,#0000 97%,#000) 50% 0/calc(var(--s)*2.6) 100% repeat-x,radial-gradient(circle var(--n) at 0 0,#0000 97%,#000),radial-gradient(circle var(--n) at 100% 0,#0000 97%,#000);
  -webkit-mask-composite:source-in}}
.pn{{font-family:Bebas;font-size:66px;letter-spacing:.12em;color:#6929A8;line-height:1}} .pt{{font-weight:800;font-size:28px;margin-top:4px}}
.save{{display:flex;align-items:baseline;gap:8px;color:#D93636;transform-origin:100% 70%}} .save b{{font-weight:800;font-size:40px}} .save strong{{font-family:Bebas;font-weight:400;font-size:104px;line-height:.9}}
.shine{{position:absolute;top:-80px;left:-300px;width:160px;height:360px;transform:rotate(20deg);background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.85),rgba(255,255,255,0));opacity:.55}}
.cta{{position:absolute;left:56px;top:1660px;width:968px;height:112px;z-index:6;display:flex;align-items:center;justify-content:space-between;padding:0 64px;
  background:{HEAT};background-size:200% 100%;color:#1a0a06;font-weight:800;font-size:48px;
  -webkit-mask:radial-gradient(circle 16px at 0 50%,#0000 97%,#000) left/51% 100% no-repeat,radial-gradient(circle 16px at 100% 50%,#0000 97%,#000) right/51% 100% no-repeat}}
.cta i{{font-style:normal;font-family:Osw;font-size:20px;letter-spacing:.36em;opacity:.75}} .cta em{{display:inline-block;font-style:normal}}
.grain{{position:absolute;inset:0;z-index:7;opacity:.14;mix-blend-mode:overlay;pointer-events:none;
  background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .55 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}}
"""
    tk = (f'<div class="tk"><div class="paper"><div><div class="pn">{esc(t["name"])}</div><div class="pt">{esc(t["tag"])}</div></div>'
          f'<div class="save"><b>ลด</b><strong>{esc(t["save"])}</strong></div><i class="shine"></i></div></div>'
          f'<div class="cta"><span>{esc(c["text"])}</span><i>{esc(c["tag"])} <em>→</em></i></div>')
    body = f'{scenes}<div id="flare"></div><div class="logo"><img src="assets/logo.png"/></div>{tk}<div class="grain"></div>'
    page = (f'<!doctype html><html lang="th"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>'
            f'<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{css}</style></head><body>'
            f'<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="30">{body}</div>'
            f'<script>{chr(10).join(js)}</script></body></html>')
    open(os.path.join(out, "index.html"), "w").write(page)
    json.dump({"id": "motion-sale-poster", "name": "motion-sale-poster"}, open(os.path.join(out, "meta.json"), "w"))
    json.dump({}, open(os.path.join(out, "hyperframes.json"), "w"))
    bj = {"duration": DUR, "bar_s": BAR, "beats": [{"beat": k, "type": "glance", "start": round(a_, 3), "end": round(b_, 3)} for k, a_, b_ in sched],
          "sfx": sorted(ev, key=lambda e: e["t"])}
    json.dump(bj, open(os.path.join(os.path.dirname(out.rstrip("/")), "beats.json"), "w"), ensure_ascii=False, indent=1)
    print("built", out, DUR, "s")


if __name__ == "__main__":
    main()
