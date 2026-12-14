"""Render Percepção IA story (1080x1920) and carousel (1080x1350) from a JSON spec.
usage: python3 render.py spec.json outdir
"""
import json, sys, os, subprocess, html, pathlib
from icons import svg
HERE = pathlib.Path(__file__).resolve().parent
NAVY, NAVY2, YEL = "#0A1430", "#14254A", "#FFC72C"
E = html.escape

def hl(s):  # **text** -> yellow; keep "R$ 1.743" together
    s = s.replace("R$ ", "R$\u00a0")
    out = ""
    for i, part in enumerate(E(s).split("**")):
        out += (f'<span class="y">{part}</span>' if i % 2 else part)
    return out

BASE_CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:Inter;color:#fff;background:{NAVY};overflow:hidden}}
.y{{color:{YEL}}}
.brand{{display:flex;align-items:center;gap:16px;font-weight:900;font-size:34px;letter-spacing:-1px}}
.brand img{{width:64px;height:64px}}
.brand b{{background:{YEL};color:{NAVY};border-radius:8px;padding:0 10px 3px;margin-left:6px}}
.tag{{display:inline-block;background:{YEL};color:{NAVY};font-weight:900;font-size:56px;padding:10px 30px 14px;border-radius:14px;letter-spacing:-1px;text-transform:uppercase}}
"""

def hero_html(spec, h):
    if spec.get("hero_image"):
        return f'<div class="hero" style="height:{h}px;background:url(\'{spec["hero_image"]}\') center/cover"></div>'
    # graphic hero: big number/keyword on navy with glow + icon
    return f'''<div class="hero g" style="height:{h}px">
      <div class="glow"></div>
      <div class="hicon">{svg(spec.get("hero_icon","chart"), 520, "rgba(255,255,255,.06)", 1)}</div>
      <div class="big">{hl(spec.get("hero_text",""))}</div>
      <div class="bigsub">{E(spec.get("hero_sub",""))}</div></div>'''

def story(spec):
    stats = "".join(f'<div class="st">{svg(s["icon"],92)}<div class="sl">{hl(s["text"])}</div></div>' for s in spec["stats"])
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1080px;height:1920px}}
.hero{{position:relative;width:100%}}
.hero.g{{background:radial-gradient(120% 80% at 50% 30%,{NAVY2} 0%,{NAVY} 70%);display:flex;flex-direction:column;align-items:center;justify-content:center}}
.glow{{position:absolute;width:700px;height:700px;border-radius:50%;background:radial-gradient(circle,rgba(255,199,44,.22),transparent 65%);top:120px}}
.hicon{{position:absolute;top:150px;left:50%;transform:translateX(-50%)}}
.big{{position:relative;font-weight:900;font-size:190px;letter-spacing:-8px;line-height:1}}
.bigsub{{position:relative;font-weight:600;font-size:44px;color:#B8C4DE;margin-top:18px}}
.top{{position:absolute;top:56px;left:60px}}
.fade{{position:absolute;left:0;right:0;bottom:0;height:260px;background:linear-gradient(transparent,{NAVY})}}
.body{{padding:0 60px;margin-top:-40px;position:relative}}
h1{{font-weight:900;font-size:104px;line-height:.98;letter-spacing:-4px;text-transform:uppercase;margin-top:28px}}
h2{{font-weight:600;font-size:50px;line-height:1.15;margin-top:22px;color:#E6EBF5}}
.line{{height:5px;background:{YEL};margin:44px 0 38px;border-radius:3px}}
.stats{{display:flex}}
.st{{flex:1;display:flex;flex-direction:column;align-items:center;text-align:center;padding:0 14px;border-left:3px solid rgba(255,255,255,.18)}}
.st:first-child{{border-left:0}}
.sl{{font-weight:600;font-size:34px;line-height:1.2;margin-top:18px}}
.sl .y{{font-weight:900;font-size:46px;display:block}}
.call{{position:absolute;left:60px;right:60px;bottom:90px;border:5px solid {YEL};border-radius:28px;padding:34px 40px;display:flex;align-items:center;gap:30px;background:rgba(20,37,74,.7)}}
.call .t{{font-weight:800;font-size:44px;line-height:1.2;border-left:3px solid rgba(255,255,255,.3);padding-left:30px}}
.foot{{position:absolute;bottom:28px;width:100%;text-align:center;font-size:24px;color:#7F8DB0;font-weight:600;letter-spacing:4px}}
</style></head><body>
{hero_html(spec, 820)}
<div class="top brand"><img src="{HERE}/icon.svg">percepção<b>IA</b></div>
<div class="body">
 <span class="tag">{E(spec["tag"])}</span>
 <h1>{hl(spec["title"])}</h1>
 <h2>{hl(spec["subtitle"])}</h2>
 <div class="line"></div>
 <div class="stats">{stats}</div>
</div>
<div class="call">{svg(spec.get("callout_icon","scale"),96)}<div class="t">{hl(spec["callout"])}</div></div>
<div class="foot">PERCEPCAOIA.COM</div>
</body></html>'''

def slide(spec, i, s, n):
    num = f'<div class="num">{i+1}/{n}</div>'
    if i == 0:
        inner = f'''<span class="tag">{E(spec["tag"])}</span><h1>{hl(spec["title"])}</h1><h2>{hl(spec["subtitle"])}</h2>
        <div class="swipe">Arraste para o lado →</div>'''
    elif s.get("kind") == "end":
        inner = f'''<div class="endt">{hl(s["text"])}</div><div class="cta">{svg("chat",80)}<span>{E(s.get("cta","Comente o que você acha"))}</span></div>'''
    else:
        inner = f'''<div class="ic">{svg(s["icon"],130)}</div><h3>{hl(s["head"])}</h3><p>{hl(s["text"])}</p>'''
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1080px;height:1350px;background:radial-gradient(110% 70% at 80% 0%,{NAVY2},{NAVY} 70%);padding:70px 76px}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.num{{font-weight:800;font-size:30px;color:#7F8DB0}}
.c{{position:absolute;left:76px;right:76px;top:230px}}
h1{{font-weight:900;font-size:110px;line-height:.98;letter-spacing:-4px;text-transform:uppercase;margin-top:40px}}
h2{{font-weight:600;font-size:48px;line-height:1.2;margin-top:34px;color:#E6EBF5}}
.swipe{{margin-top:70px;font-weight:800;font-size:36px;color:{YEL}}}
.ic{{width:200px;height:200px;border-radius:40px;background:{NAVY2};border:3px solid rgba(255,199,44,.5);display:flex;align-items:center;justify-content:center}}
h3{{font-weight:900;font-size:76px;line-height:1.02;letter-spacing:-2px;margin-top:56px;text-transform:uppercase}}
p{{font-weight:500;font-size:46px;line-height:1.35;margin-top:36px;color:#E6EBF5}}
p .y{{font-weight:800}}
.endt{{font-weight:800;font-size:62px;line-height:1.18;letter-spacing:-1px}}
.cta{{margin-top:70px;border:5px solid {YEL};border-radius:28px;padding:30px 36px;display:flex;align-items:center;gap:28px;font-weight:800;font-size:42px}}
.bar{{position:absolute;left:76px;right:76px;bottom:70px;height:5px;background:{YEL};border-radius:3px}}
.site{{position:absolute;right:76px;bottom:96px;font-size:24px;color:#7F8DB0;font-weight:700;letter-spacing:4px}}
</style></head><body>
<div class="top"><div class="brand"><img src="{HERE}/icon.svg">percepção<b>IA</b></div>{num}</div>
<div class="c">{inner}</div><div class="site">PERCEPCAOIA.COM</div><div class="bar"></div>
</body></html>'''


def blog(spec):
    """Imagem do blog: 1536x1024 (3:2, mesmo padrão das imagens do blog antigo), nas cores do site."""
    big = spec.get("hero_text") or spec["title"]
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1536px;height:1024px;overflow:hidden;font-family:Inter;color:#F9F9F9;background:radial-gradient(90% 90% at 75% 30%,#3a3a3a,#272727 60%,#1c1c1c)}}
.b{{color:#0083FD}}
.ic{{position:absolute;right:-40px;top:40px;opacity:.10}}
.wrap{{position:absolute;inset:0;padding:96px 110px;display:flex;flex-direction:column;justify-content:center}}
.cat{{font-weight:800;font-size:34px;letter-spacing:6px;color:#0083FD;text-transform:uppercase}}
.big{{font-weight:900;font-size:180px;line-height:1;letter-spacing:-6px;margin-top:28px}}
.big .y{{color:#0083FD}}
.t{{font-weight:700;font-size:58px;line-height:1.12;margin-top:34px;max-width:1150px;letter-spacing:-1px}}
.t .y{{color:#0083FD}}
.line{{width:160px;height:8px;background:#0083FD;border-radius:4px;margin-top:48px}}
.ft{{position:absolute;left:110px;bottom:64px;font-weight:600;font-size:26px;color:#A8A8A8;letter-spacing:3px}}
</style></head><body>
<div class="ic">{svg(spec.get("hero_icon","chart"), 640, "#FFFFFF", 1)}</div>
<div class="wrap"><div class="cat">{E(spec["tag"])}</div>
{f'<div class="big">{hl(spec["hero_text"])}</div>' if spec.get("hero_text") else ''}
<div class="t">{hl(spec["title"])}</div><div class="line"></div></div>
<div class="ft">PERCEPCAOIA.COM</div>
</body></html>'''

def shot(htmlstr, out, w, h):
    p = pathlib.Path(out).resolve().with_suffix(".html"); p.write_text(htmlstr)
    subprocess.run(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars",
        "--force-device-scale-factor=1",f"--window-size={w},{h}",f"--screenshot={out}",p.as_uri()],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    p.unlink()

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    shot(story(spec), f"{out}/story.png", 1080, 1920)
    shot(blog(spec), f"{out}/blog.png", 1536, 1024)
    slides = [{}] + spec["carousel"]
    for i, s in enumerate(slides):
        shot(slide(spec, i, s, len(slides)), f"{out}/carrossel_{i+1:02d}.png", 1080, 1350)
    print("ok", out)
