"""ร่าง 4: หน้าเว็บ Skill Pass Data จริงในมือถือ -> ผนังปกคอร์ส Data จริงเลื่อนทั้งจอ"""
import base64, glob
import excel

def _b64(p):
    return "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()

PAGE = _b64("web/page.jpg")
COVERS = [_b64(p) for p in sorted(glob.glob("web/cv/*.jpg"))]

CSS = """
.wbt{position:absolute;left:0;width:1080px;text-align:center;font-family:Kanit;color:#fff;text-shadow:0 4px 14px rgba(0,0,0,.55),0 0 2px rgba(0,0,0,.6)}
.wbt .s{font-size:52px;font-weight:700;line-height:1.15}
.wbt .b{font-size:104px;font-weight:800;color:#F8A808;line-height:1.1}
.wph{position:absolute;left:260px;top:530px;width:560px;height:880px;border-radius:58px;background:#0d0d12;padding:14px;box-shadow:0 30px 80px rgba(0,0,0,.6),0 0 0 3px #2a2a33}
.wph .scr{width:532px;height:852px;border-radius:46px;overflow:hidden;position:relative;background:#fff}
.wph img{position:absolute;left:0;top:0;width:532px}
.wbwall{position:absolute;left:0;top:0;width:1080px;height:1920px;transform:rotate(-9deg)}
.wbcol{position:absolute;top:-420px;width:440px}
.wbcol img{display:block;margin-bottom:26px;width:440px;height:231px;border-radius:20px;box-shadow:0 12px 30px rgba(0,0,0,.5);object-fit:cover}
.wtop{position:absolute;left:0;top:0;width:1080px;height:700px;background:linear-gradient(#14082Ef2 0%,#14082Ecc 55%,transparent)}
"""

def scene(t0, t_wall, t_title, t1):
    cols = ""
    for k in range(3):
        order = COVERS[k * 3:] + COVERS[:k * 3]
        imgs = "".join(f'<img src="{c}">' for c in (order * 2)[:14])
        cols += f'<div class="wbcol" id="wc{k}" style="left:{-146 + 466 * k}px">{imgs}</div>'
    inner = (f'<div id="wwl" style="position:absolute;inset:0;opacity:0"><div class="wbwall">{cols}</div><div class="wtop"></div></div>'
             f'<div class="wph" id="wph"><div class="scr"><img id="wpg" src="{PAGE}"></div></div>'
             f'<div class="wbt" id="wt1" style="top:280px"><div class="s">เรื่องแบบนี้อยู่ใน</div><div class="b">Skill Pass Data</div></div>'
             f'<div class="wbt" id="wt2" style="top:280px;opacity:0"><div class="s">คอร์ส Data จริงใน Skill Pass</div><div class="b">เรียนไม่จำกัดทั้งปี</div></div>')
    h = excel.scene("gwb", t0, t1, inner)
    J = excel.glow_js("gwb", t0, t1)
    J += [f'tl.fromTo("#wph",{{y:260,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"power3.out",immediateRender:false}},{t0:.2f});',
          f'tl.fromTo("#wph",{{scale:1}},{{scale:1.04,duration:{t_wall - t0:.2f},ease:"none",immediateRender:false}},{t0:.2f});',
          f'tl.fromTo("#wpg",{{y:0}},{{y:-1150,duration:{t_wall - t0 - 0.6:.2f},ease:"power1.inOut",immediateRender:false}},{t0 + 0.5:.2f});',
          f'tl.to("#wph",{{scale:0.6,y:-200,opacity:0,duration:0.25,ease:"power2.in"}},{t_wall - 0.1:.2f});',
          f'tl.set("#wwl",{{opacity:1}},{t_wall:.2f});',
          f'tl.fromTo("#wwl",{{scale:1.25}},{{scale:1,duration:0.4,ease:"power2.out",immediateRender:false}},{t_wall:.2f});',
          f'tl.set("#wt1",{{opacity:0}},{t_title:.2f});', f'tl.set("#wt2",{{opacity:1}},{t_title:.2f});']
    d = t1 - t_wall
    for k in range(3):
        a, b = (0, -520) if k != 1 else (-520, 0)
        J.append(f'tl.fromTo("#wc{k}",{{y:{a}}},{{y:{b},duration:{d:.2f},ease:"none",immediateRender:false}},{t_wall:.2f});')
    return h, J
