"""Carrossel do Instagram (1080x1350) que resume a edição do dia e leva para o site.
Guia visual do site: fundo #272727, destaque amarelo #FFC72C do guia Percepção, texto #F9F9F9, Inter, logo oficial redonda.
Uso: python3 automacao/carrossel_edicao.py src/content/edicoes/AAAA-MM-DD.md saida_dir [resumos.json]
resumos.json: {"1": "resumo curto da matéria 1", ...} (sem ele, usa a 1ª frase do texto)
Edição de curiosidades (fins de semana e feriados): "tipo: curiosidades" no front matter troca os textos da capa e do fim.
"""
import sys, os, re, yaml, pathlib
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent; SITE = HERE.parent
W, H = 1080, 1350
BG, ACC, TXT, P, MUT = (39, 39, 39), (255, 199, 44), (249, 249, 249), (230, 230, 230), (168, 168, 168)
F = lambda w, s: ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", s)

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur] if cur else lines

def head(im, n=None, tot=None):
    d = ImageDraw.Draw(im)
    lg = Image.open(SITE / "public/marca/logo-percepcao.png").convert("RGBA").resize((76, 76), Image.LANCZOS)
    m = Image.new("L", (76, 76), 0); ImageDraw.Draw(m).ellipse((0, 0, 75, 75), fill=255)
    im.paste(lg, (60, 52), m)
    d.text((152, 62), "Percepção I.A", font=F("Bold", 32), fill=TXT)
    d.text((152, 100), "Panorama de Notícias", font=F("Medium", 22), fill=MUT)
    if n: d.text((W - 60, 90), f"{n}/{tot}", font=F("SemiBold", 28), fill=MUT, anchor="rm")
    d.text((W // 2, H - 52), "percepcaoia.com", font=F("SemiBold", 26), fill=MUT, anchor="mm")

def first_sentence(text):
    t = re.sub(r"\*\*", "", text.split("\n\n")[0]); s = re.split(r"(?<=[.!?])\s+", t)
    return s[1] if len(s) > 1 and len(s[0]) < 60 else s[0]

def main(md, out, resumos=None):
    rs = __import__("json").load(open(resumos)) if resumos else {}
    fm = yaml.safe_load(open(md).read().split("---")[1]); st = fm["stories"]; tot = len(st) + 2
    cur = fm.get("tipo") == "curiosidades"
    os.makedirs(out, exist_ok=True)
    # capa
    im = Image.new("RGB", (W, H), BG); head(im, 1, tot); d = ImageDraw.Draw(im)
    d.text((60, 250), " ".join(f"{len(st)} CURIOSIDADES" if cur else "EDIÇÃO DO DIA"), font=F("Bold", 30), fill=ACC)
    d.text((60, 300), fm["title"], font=F("ExtraBold", 120), fill=TXT)
    y = 470
    for s in st:
        d.text((60, y), s["category"].upper(), font=F("Bold", 24), fill=ACC); y += 36
        for ln in wrap(d, s["title"], F("SemiBold", 34), W - 120)[:2]:
            d.text((60, y), ln, font=F("SemiBold", 34), fill=P); y += 44
        y += 26
    d.text((60, H - 130), "Arraste e leia tudo no site  →", font=F("Bold", 32), fill=ACC)
    im.save(f"{out}/carrossel_01.png")
    # uma por matéria
    for i, s in enumerate(st):
        im = Image.new("RGB", (W, H), BG)
        ph = Image.open(SITE / "public" / s["image"].lstrip("/")).convert("RGB").resize((W, 720), Image.LANCZOS)
        im.paste(ph, (0, 0))
        g = Image.new("RGBA", (W, 260))
        for yy in range(260): ImageDraw.Draw(g).line([(0, yy), (W, yy)], fill=(0, 0, 0, int(170 * (1 - yy / 260))))
        im.paste(g, (0, 0), g); head(im, i + 2, tot); d = ImageDraw.Draw(im)
        y = 770
        d.text((60, y), " ".join(s["category"].upper()), font=F("Bold", 28), fill=ACC); y += 54
        for ln in wrap(d, s["title"], F("ExtraBold", 50), W - 120)[:3]:
            d.text((60, y), ln, font=F("ExtraBold", 50), fill=TXT); y += 62
        d.line((60, y + 18, 200, y + 18), fill=ACC, width=6); y += 52
        for ln in wrap(d, rs.get(str(i + 1)) or first_sentence(s["text"]), F("Regular", 32), W - 120)[:4]:
            d.text((60, y), ln, font=F("Regular", 32), fill=P); y += 44
        im.save(f"{out}/carrossel_{i + 2:02d}.png")
    # fim
    im = Image.new("RGB", (W, H), BG); head(im, tot, tot); d = ImageDraw.Draw(im)
    lg = Image.open(SITE / "public/marca/logo-percepcao.png").convert("RGBA").resize((300, 300), Image.LANCZOS)
    m = Image.new("L", (300, 300), 0); ImageDraw.Draw(m).ellipse((0, 0, 299, 299), fill=255); im.paste(lg, (390, 300), m)
    d.text((W // 2, 700), f"As {len(st)} curiosidades completas" if cur else "As 5 matérias completas", font=F("ExtraBold", 58), fill=TXT, anchor="mm")
    d.text((W // 2, 772), "estão no site, com áudio", font=F("ExtraBold", 58), fill=TXT, anchor="mm")
    d.rounded_rectangle((200, 880, 880, 990), 18, fill=ACC)
    d.text((W // 2, 935), "Link na bio", font=F("Bold", 46), fill=(20, 20, 20), anchor="mm")
    d.text((W // 2, 1080), "Qual delas você já sabia?" if cur else "Qual matéria de hoje mais chamou sua atenção?", font=F("Medium", 32), fill=P, anchor="mm")
    im.save(f"{out}/carrossel_{tot:02d}.png")
    print("ok", tot, "slides")

if __name__ == "__main__":
    main(*sys.argv[1:4])
