"""HERO mode (user-approved direction 2026-11-30): every scene = one big bright 3D picture on black + a 2-line headline
(white line, pink line) + the white ticket price card. Made after the user said the glass/purple version "ไม่สวย ม่วงเต็มไปหมด
ไม่หยุดนิ้ว ไม่รู้ต้องอ่านอะไร". Rules: black background, white + ONE pink for the key words, one focal picture per scene,
something strong happens in the first second (burst / slam), price on a white ticket.

Usage:  python build_hero.py --spec poster.json --out <work>/hf      (render.sh picks this when spec has "mode": "hero")

spec:
  bars    {"first":1,"each":1.5,"return":1}
  ticket  {product, product_tag, price, unit, tag, stub_label, stub_value, cta}
  beats   [{image, chip?, l1, l2, rays?, overlays:[{text, x, y, size, rot?, dark?}]} | {wall:[covers...], chip?, l1, l2}]
          image = square 3D render (1024 px, black background). overlay x/y are pixels on that 1024 image.
Writes <out>/index.html and <out>/../beats.json.
"""
import argparse, html, json, os, shutil, subprocess

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(SK, "config.json")))
H_ = CFG["hero"]
W, H = 1080, 1920
BAR = 60 / CFG["music"]["bpm"] * 4
P1, P2, BG = H_["pink_a"], H_["pink_b"], H_["bg"]
HX, HY, HW = H_["hero_left"], H_["hero_top"], H_["hero_width"]
SC = HW / 1024


def esc(s):
    return html.escape(str(s))


def fit(txt, mx, width=980):
    base = sum(1 for ch in txt if not (ch == "ั" or "ิ" <= ch <= "ฺ" or "็" <= ch <= "๎"))
    return min(mx, int(width / (max(base, 1) * 0.6)))


def img(src, out, name, w=1100):
    dst = os.path.join(out, "assets", name + (".png" if src.endswith(".png") else ".jpg"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vf", f"scale='min({w},iw)':-2", dst], check=True)
    return "assets/" + os.path.basename(dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec, out = json.load(open(a.spec)), a.out
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    for f in ("Anuphan.ttf", "PlusJakartaSans.ttf"):
        shutil.copy(os.path.join(SK, "assets/fonts", f), os.path.join(out, "assets", f))
    shutil.copy(os.path.join(SK, "assets/logo/futureskill_logo_color_on_dark.png"), os.path.join(out, "assets/logo.png"))

    beats, bars = spec["beats"], spec.get("bars", {"first": 1, "each": 1.5, "return": 1})
    first, each = bars["first"] * BAR, bars["each"] * BAR
    ret = first + (len(beats) - 1) * each
    DUR = round(ret + bars["return"] * BAR, 4)
    sched = [(0, 0.0, first)] + [(k, first + (k - 1) * each, first + k * each) for k in range(1, len(beats))] + [(0, ret, DUR)]

    def loop(half):
        n = max(1, round(DUR / (2 * half)))
        return round(DUR / (2 * n), 4), 2 * n - 1

    scenes = ""
    for k, b in enumerate(beats):
        chip = f'<div class="chip e"><span>{esc(b["chip"])}</span></div>' if b.get("chip") else ""
        sub = f'<div class="sub e">{esc(b["sub"])}</div>' if b.get("sub") else ""
        txt = sub + (f'<div class="h h1 e" style="font-size:{fit(b["l1"], H_["l1_max"])}px">{esc(b["l1"])}</div>'
               f'<div class="h h2 e" style="font-size:{fit(b["l2"], H_["l2_max"])}px">{esc(b["l2"])}</div>')
        if b.get("wall"):
            ims = [img(p, out, f"w{k}_{j}", 420) for j, p in enumerate(b["wall"][:24])]
            per = max(1, len(ims) // 4)
            cols = "".join('<div class="wcol c%d">' % c + "".join(f'<img src="{ims[c * per + r]}"/>' for r in range(per)) + "</div>" for c in range(4))
            pic = f'<div class="pic wallv"><div class="wall">{cols}</div></div>'
        elif b.get("video"):  # real motion: an AI image-to-video clip (kie_video.py), sped up to fit the scene
            spans = [(t0_, t1_ - t0_) for kk, t0_, t1_ in sched if kk == k]
            sp = b.get("speed", 1.5)
            vids = ""
            for n, (vs, vd) in enumerate(spans):
                rev = n > 0 and k == 0  # the returning cover plays its opening backwards, so the last frame == frame 0
                name = f"v{k}_{n}.mp4"
                nf = round(vd * 30) + (0 if rev else 3)  # exact frame count at 30 fps; reversed -> its LAST frame is source frame 0
                vf = f"setpts=PTS/{sp},fps=30,trim=end_frame={nf},setpts=PTS-STARTPTS" + (",reverse" if rev else "") + ",scale=1080:1080"
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", b["video"], "-vf", vf, "-an", "-c:v", "libx264", "-crf", "16",
                                "-pix_fmt", "yuv420p", os.path.join(out, "assets", name)], check=True)
                vids += (f'<video id="vid{k}_{n}" class="clip vclip" src="assets/{name}" data-start="{vs:.3f}" data-duration="{vd:.3f}" data-track-index="{2 + n}" '
                         f'muted playsinline></video>')
            rays = '<div class="rays"></div>' if b.get("rays") else ""
            pic = f'<div class="pic">{rays}<div class="glow"></div><div class="hero hv">{vids}</div></div>'
        else:
            src = img(b["image"], out, f"hero{k}")
            rays = '<div class="rays"></div>' if b.get("rays") else ""
            ov = ""
            for o in b.get("overlays", []):
                ov += (f'<div class="ov" style="left:{HX + o["x"] * SC:.0f}px;top:{HY + o["y"] * SC:.0f}px;font-size:{o["size"]}px;'
                       f'transform:translate(-50%,-50%) rotate({o.get("rot", 0)}deg);color:{"#1D1730" if o.get("dark") else "#fff"}">{esc(o["text"])}</div>')
            pic = f'<div class="pic">{rays}<div class="glow"></div><img class="hero" src="{src}"/>{ov}</div>'
        scenes += f'<div class="beat" id="bt{k}">{pic}<div class="txt">{chip}{txt}</div></div>'

    t = spec["ticket"]
    css = f"""
@font-face{{font-family:A;src:url(assets/Anuphan.ttf);font-weight:100 700}}@font-face{{font-family:P;src:url(assets/PlusJakartaSans.ttf);font-weight:200 800}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:{W}px;height:{H}px;background:{BG};overflow:hidden}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:P,A;color:#fff;background:{BG}}}
.logo{{position:absolute;top:70px;left:0;width:{W}px;text-align:center;z-index:5}} .logo img{{height:46px}}
.beat{{position:absolute;inset:0;opacity:0}}
.txt{{position:absolute;inset:0;z-index:3}}
.chip{{position:absolute;left:0;width:{W}px;top:158px;text-align:center}}
.chip span{{display:inline-block;padding:6px 34px 14px;border-radius:40px;border:2px solid rgba(255,255,255,.55);font-family:A;font-weight:700;font-size:44px;background:rgba(5,4,8,.5)}}
.h{{position:absolute;left:0;width:{W}px;text-align:center;font-family:A;font-weight:700;line-height:1.15;letter-spacing:-1px}}
.h1{{top:222px;color:#fff;text-shadow:0 10px 40px rgba(0,0,0,.7)}}
.h2{{top:410px;background:linear-gradient(90deg,{P1},{P2},{P1});background-size:200% 100%;-webkit-background-clip:text;color:transparent;
  filter:drop-shadow(0 0 30px {P2}77)}}
.pic{{position:absolute;inset:0}}
.sub{{position:absolute;left:60px;width:{W - 120}px;top:628px;text-align:center;font-family:A;font-weight:600;font-size:44px;line-height:1.4;color:#EDE8F5}}
.hero{{position:absolute;left:{HX}px;top:{HY}px;width:{HW}px;-webkit-mask-image:radial-gradient(ellipse 50% 50% at 50% 50%,#000 62%,transparent 100%)}}
.hv{{height:{HW}px}} .vclip{{position:absolute;left:0;top:0;width:{HW}px;height:{HW}px;object-fit:cover}}
.glow{{position:absolute;left:{W // 2 - 450}px;top:{HY - 40}px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,{P2}55,transparent 65%)}}
.rays{{position:absolute;left:{W // 2 - 900}px;top:{HY + HW // 2 - 900}px;width:1800px;height:1800px;opacity:.55;
  background:repeating-conic-gradient(from 0deg,rgba(255,79,163,.22) 0deg 6deg,transparent 6deg 22deg);
  -webkit-mask-image:radial-gradient(circle,#000 10%,transparent 60%)}}
.ov{{position:absolute;font-family:P,A;font-weight:800;line-height:1;white-space:nowrap;text-align:center;text-shadow:0 0 24px rgba(255,79,163,.6)}}
.wallv{{overflow:hidden;perspective:1200px;-webkit-mask-image:linear-gradient(180deg,transparent 0,transparent 36%,#000 44%,#000 68%,transparent 76%)}}
.wall{{position:absolute;left:-60px;top:520px;width:{W + 120}px;display:flex;gap:22px;transform:rotateX(22deg) rotateZ(-8deg)}}
.wcol{{flex:1;display:flex;flex-direction:column;gap:22px}} .wcol img{{width:100%;border-radius:18px;box-shadow:0 0 30px {P2}55}}
.fade{{position:absolute;left:0;top:1240px;width:{W}px;height:240px;background:linear-gradient(180deg,rgba(5,4,8,0),{BG});z-index:4}}
.flash{{position:absolute;left:{W // 2 - 600}px;top:{HY + HW // 2 - 600}px;width:1200px;height:1200px;border-radius:50%;opacity:0;z-index:2;
  background:radial-gradient(circle,rgba(255,255,255,.95),rgba(255,79,163,.5) 30%,transparent 65%)}}
.tk{{position:absolute;left:70px;top:1330px;width:940px;height:250px;display:flex;z-index:6;filter:drop-shadow(0 20px 40px rgba(0,0,0,.6)) drop-shadow(0 0 40px {P2}44)}}
.main,.stub{{background:#F7F5FB;color:#0B0912;position:relative;overflow:hidden}}
.main{{flex:1;border-radius:30px 0 0 30px;padding:30px 40px}} .stub{{width:250px;border-radius:0 30px 30px 0;border-left:5px dashed #C9C3D6;padding:34px 0 0;text-align:center}}
.cut{{position:absolute;left:-27px;width:44px;height:44px;border-radius:50%;background:{BG};z-index:2}} .cut.t{{top:-22px}} .cut.b{{bottom:-22px}}
.pn{{font-weight:800;font-size:34px}} .pn small{{font-family:A;font-weight:600;font-size:28px;color:#6B6478;margin-left:12px}}
.price{{display:flex;align-items:baseline;gap:16px;margin-top:8px}} .price b{{font-weight:800;font-size:118px;line-height:1;letter-spacing:-3px}}
.price span{{font-family:A;font-weight:700;font-size:44px}}
.price i{{font-style:normal;white-space:nowrap;font-family:A;font-weight:700;font-size:38px;color:#fff;background:{P2};border-radius:30px;padding:2px 20px 8px}}
.stub small{{display:block;font-family:A;font-weight:600;font-size:30px;color:#6B6478}} .stub b{{display:block;font-family:A;font-weight:700;font-size:64px;color:{P2};line-height:1.2}}
.bar{{margin:10px auto 0;width:170px;height:44px;background:repeating-linear-gradient(90deg,#0B0912 0 3px,transparent 3px 7px,#0B0912 7px 12px,transparent 12px 15px)}}
.tshine{{position:absolute;top:-80px;left:-300px;width:140px;height:420px;transform:rotate(20deg);background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.9),rgba(255,255,255,0));opacity:.6}}
.cta{{position:absolute;left:120px;top:1630px;width:840px;height:110px;border-radius:60px;z-index:6;overflow:hidden;
  background:linear-gradient(90deg,{P2},#9B5CFF,{P2});background-size:200% 100%;text-align:center;font-family:A;font-weight:700;font-size:54px;line-height:100px;
  box-shadow:0 0 50px {P2}88}}
.cta i{{display:inline-block;font-style:normal;margin-left:14px}}
"""
    tk = (f'<div class="tk"><div class="main"><div class="pn">{esc(t["product"])}<small>{esc(t.get("product_tag", ""))}</small></div>'
          f'<div class="price"><b>{esc(t["price"])}</b><span>{esc(t["unit"])}</span>' + (f'<i>{esc(t["tag"])}</i>' if t.get("tag") else "") +
          f'</div><i class="tshine"></i></div><div class="stub"><i class="cut t"></i><i class="cut b"></i><small>{esc(t["stub_label"])}</small>'
          f'<b>{esc(t["stub_value"])}</b><div class="bar"></div></div></div>'
          f'<div class="cta">{esc(t["cta"])}<i>→</i></div>')
    body = f'{scenes}<div class="flash" id="flash"></div><div class="fade"></div><div class="logo"><img src="assets/logo.png"/></div>{tk}'

    js = ["const tl=gsap.timeline({paused:true});const E='power3.out';", "tl.set('#bt0',{opacity:1},0);"]
    gh, gr = loop(BAR)
    js.append(f"tl.fromTo('.h2,.cta',{{backgroundPosition:'0% 50%'}},{{backgroundPosition:'100% 50%',duration:{gh},ease:'sine.inOut',yoyo:true,repeat:{gr}}},0);")
    js.append(f"tl.fromTo('.glow',{{scale:0.9,opacity:.7}},{{scale:1.1,opacity:1,duration:{gh},ease:'sine.inOut',yoyo:true,repeat:{gr}}},0);")
    rh, rr = loop(2 * BAR)
    js.append(f"tl.fromTo('.rays',{{rotation:0}},{{rotation:30,duration:{rh},ease:'sine.inOut',yoyo:true,repeat:{rr}}},0);")
    ah, ar = loop(BAR / 2)
    js.append(f"tl.fromTo('.cta i',{{x:0}},{{x:12,duration:{ah},ease:'sine.inOut',yoyo:true,repeat:{ar}}},0);")
    events, tt, fp = [], 2 * BAR, True
    while tt < DUR - 0.5:  # ticket shine + stub pulse every 2 bars
        ir = "" if fp else ",immediateRender:false"
        fp = False
        js.append(f"tl.fromTo('.tshine',{{x:0}},{{x:1100,duration:0.8,ease:'power1.inOut'{ir}}},{tt:.3f});")
        js.append(f"tl.fromTo('.stub b',{{scale:1}},{{scale:1.12,duration:0.2,yoyo:true,repeat:1{ir}}},{tt + 0.2:.3f});")
        events.append({"t": round(tt, 3), "sfx": "sparkle"})
        tt += 2 * BAR
    for idx, (k, t0, t1) in enumerate(sched):
        sel = f"#bt{k}"
        span = t1 - t0
        # slow push-in on the picture for the whole time it is on screen (starts at 1 so frame 0 == last frame)
        if idx == 0 and not beats[k].get("video"):
            js.append(f"tl.fromTo('{sel} .hero,{sel} .ov',{{scale:1}},{{scale:1.06,duration:{span - 0.3:.3f},ease:'none'}},0);")
        if idx > 0:
            js.append(f"tl.set('{sel} .e',{{opacity:0,scale:1.5}},{t0:.3f});tl.set('{sel} .hero',{{opacity:0,scale:0.6,y:120}},{t0:.3f});"
                      f"tl.set('{sel} .ov,{sel} .wcol',{{opacity:0}},{t0:.3f});tl.set('{sel}',{{opacity:1}},{t0:.3f});")
            js.append(f"tl.fromTo('{sel} .e',{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:0.35,ease:'power4.out',stagger:0.08,immediateRender:false}},{t0:.3f});")
            js.append(f"tl.fromTo('{sel} .hero',{{opacity:0,scale:0.6,y:120}},{{opacity:1,scale:1,y:0,duration:0.55,ease:E,immediateRender:false}},{t0 + 0.15:.3f});")
            js.append(f"tl.fromTo('#flash',{{opacity:0,scale:0.6}},{{opacity:0.85,scale:1,duration:0.12,yoyo:true,repeat:1,immediateRender:false}},{t0 + 0.5:.3f});")
            js.append(f"tl.fromTo('{sel} .ov',{{opacity:0,scale:0.3}},{{opacity:1,scale:1,duration:0.4,ease:E,stagger:0.1,immediateRender:false}},{t0 + 0.7:.3f});")
            js.append(f"tl.fromTo('{sel} .wcol',{{opacity:0,y:200}},{{opacity:1,y:0,duration:0.5,ease:E,stagger:0.08,immediateRender:false}},{t0 + 0.15:.3f});")
            push_end = t1 - 0.3
            if idx < len(sched) - 1 and not beats[k].get("video"):  # returning cover stays at scale 1 so the last frame equals frame 0
              js.append(f"tl.fromTo('{sel} .hero,{sel} .ov',{{scale:1}},{{scale:1.06,duration:{push_end - t0 - 0.7:.3f},ease:'none',immediateRender:false}},{t0 + 0.7:.3f});")
            events += [{"t": round(t0, 3), "sfx": "whoosh"}, {"t": round(t0 + 0.5, 3), "sfx": "ding"}]
        if beats[k].get("wall"):
            js.append(f"tl.fromTo('{sel} .wcol.c0,{sel} .wcol.c2',{{yPercent:0}},{{yPercent:-25,duration:{span:.3f},ease:'none',immediateRender:false}},{t0:.3f});")
            js.append(f"tl.fromTo('{sel} .wcol.c1,{sel} .wcol.c3',{{yPercent:-25}},{{yPercent:0,duration:{span:.3f},ease:'none',immediateRender:false}},{t0:.3f});")
        if idx < len(sched) - 1:
            ex = f"{sel} .e,{sel} .pic"
            js.append(f"tl.fromTo('{ex}',{{opacity:1,scale:1}},{{opacity:0,scale:1.25,duration:0.3,ease:'power2.in',immediateRender:false}},{t1 - 0.3:.3f});"
                      f"tl.set('{sel}',{{opacity:0}},{t1:.3f});tl.set('{ex}',{{opacity:1,scale:1}},{t1 + 0.01:.3f});")
    # return of the cover must end exactly like frame 0: hero scale back at 1 at DUR
    js.append(f"tl.set('#root',{{}},{DUR});")
    js.append("window.__timelines=window.__timelines||{};window.__timelines['main']=tl;")
    js.append("document.fonts.ready.then(()=>{for(const f of ['700 60px A','800 60px P'])if(!document.fonts.check(f))throw new Error('font failed: '+f);});")
    page = (f'<!doctype html><html lang="th"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>'
            f'<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{css}</style></head><body>'
            f'<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}" data-fps="30">{body}</div>'
            f'<script>{chr(10).join(js)}</script></body></html>')
    open(os.path.join(out, "index.html"), "w").write(page)
    json.dump({"id": "motion-sale-poster", "name": "motion-sale-poster"}, open(os.path.join(out, "meta.json"), "w"))
    json.dump({}, open(os.path.join(out, "hyperframes.json"), "w"))
    bj = {"duration": DUR, "bar_s": BAR, "beats": [{"beat": k, "type": "hero", "start": round(a_, 3), "end": round(b_, 3)} for k, a_, b_ in sched],
          "sfx": sorted(events, key=lambda e: e["t"])}
    json.dump(bj, open(os.path.join(os.path.dirname(out.rstrip("/")), "beats.json"), "w"), ensure_ascii=False, indent=1)
    print("built", out, DUR, "s")


if __name__ == "__main__":
    main()
