"""Stories do Instagram (1080x1920) no guia visual do site. Não gasta créditos de voz.

Manhã, os 5 assuntos do dia (vídeo de 10 s com a trilha A + JPG parado):
  python3 automacao/stories.py manha src/content/edicoes/AAAA-MM-DD.md saida_dir titulos.json
  titulos.json: {"1": "título curto da matéria 1", ...} (até ~55 letras; sem ele, usa o título do site)
Vídeos das 17h e 20h, começo do vídeo + "Veja completo no perfil":
  python3 automacao/stories.py video video.mp4 saida.mp4 --chapeu GAMES --titulo "..." --corte 21.4
  --corte: segundo em que uma frase termina, de preferência deixando a curiosidade no ar (15 a 25 s)

Tudo que importa fica entre y=250 e y=1580: fora disso o Instagram cobre com o nome da conta e a resposta.
"""
import argparse, json, pathlib, re, subprocess, tempfile
import yaml
from PIL import Image, ImageDraw
from carrossel_edicao import ACC, BG, F, MUT, P, SITE, TXT, wrap

W, H, FPS = 1080, 1920, 30
PRETO = (20, 20, 20)
TRILHA = SITE / "automacao/trilha/trilha.mp3"
X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
        "-ar", "48000", "-movflags", "+faststart"]


def redondo(im, raio):
    m = Image.new("L", (im.width * 2, im.height * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), raio * 2, fill=255)
    im = im.convert("RGBA"); im.putalpha(m.resize(im.size, Image.LANCZOS))
    return im


def logo(t):
    lg = Image.open(SITE / "public/marca/logo-percepcao.png").convert("RGBA").resize((t, t), Image.LANCZOS)
    return redondo(lg, t // 2)


def botao(d, y, texto, alt=100, tam=42):
    f = F("Bold", tam); w = d.textlength(texto, font=f) + 100
    d.rounded_rectangle(((W - w) / 2, y, (W + w) / 2, y + alt), 22, fill=ACC)
    d.text((W / 2, y + alt / 2), texto, font=f, fill=PRETO, anchor="mm")


def suave(t):
    t = min(1, max(0, t))
    return 1 - (1 - t) ** 3


def manha(md, saida, titulos=None, dur=10):
    curtos = json.load(open(titulos, encoding="utf-8")) if titulos else {}
    fm = yaml.safe_load(open(md, encoding="utf-8").read().split("---")[1]); st = fm["stories"]
    cur = fm.get("tipo") == "curiosidades"
    out = pathlib.Path(saida); out.mkdir(parents=True, exist_ok=True)
    base = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(base)
    lg = logo(120); base.paste(lg, (60, 256), lg)
    d.text((206, 262), f"{len(st)} CURIOSIDADES DE HOJE" if cur else f"{len(st)} ASSUNTOS DE HOJE", font=F("Bold", 32), fill=ACC)
    d.text((204, 300), fm["title"], font=F("ExtraBold", 72), fill=TXT)
    # créditos das fotos: a miniatura corta a faixa de crédito da imagem do site
    cred = []
    for s in st:
        c = re.split(r"(?:Fotos?|Imagem|Imagens|Arte):\s*", s.get("credit") or "")[-1].strip()
        if c and c not in cred: cred.append(c)
    y = 1604
    for ln in wrap(d, "Imagens: " + " · ".join(cred), F("Regular", 20), W - 120)[:3]:
        d.text((W / 2, y), ln, font=F("Regular", 20), fill=MUT, anchor="ma"); y += 27
    # uma faixa por matéria
    y0, passo, tw, th = 424, 204, 252, 184
    faixas = []
    for i, s in enumerate(st):
        fx = Image.new("RGB", (W, th), BG); fd = ImageDraw.Draw(fx)
        ph = Image.open(SITE / "public" / s["image"].lstrip("/")).convert("RGB")
        ph = ph.crop((0, 0, ph.width, int(ph.height * .91)))
        lw = min(ph.width, int(ph.height * tw / th)); x = (ph.width - lw) // 2
        ph = redondo(ph.crop((x, 0, x + lw, ph.height)).resize((tw, th), Image.LANCZOS), 20)
        fx.paste(ph, (60, 0), ph)
        tit = curtos.get(str(i + 1)) or s["title"]
        for tam in (42, 38, 34, 30):
            lns = wrap(fd, tit, F("Bold", tam), W - 60 - 344)
            if len(lns) * tam * 1.2 <= 132: break
        yy = (th - 38 - len(lns) * tam * 1.2) / 2
        fd.text((344, yy), s["category"].upper(), font=F("Bold", 25), fill=ACC); yy += 38
        for ln in lns:
            fd.text((344, yy), ln, font=F("Bold", tam), fill=TXT); yy += tam * 1.2
        faixas.append(fx)
    bt = base.copy(); botao(ImageDraw.Draw(bt), 1466, "Leia e ouça no site: link na bio", 104, 40)
    bt = bt.crop((0, 1466, W, 1571))

    def quadro(t):
        im = base.copy()
        for i, fx in enumerate(faixas):
            k = suave((t - .25 - i * .4) / .5)
            if k > 0:
                f = fx if k >= 1 else Image.blend(Image.new("RGB", fx.size, BG), fx, k)
                im.paste(f, (int((1 - k) * 90), y0 + i * passo))
        k = suave((t - .5 - len(faixas) * .4) / .5)
        if k > 0: im.paste(Image.blend(Image.new("RGB", bt.size, BG), bt, k), (0, 1466))
        return im

    quadro(dur).save(out / "story-manha.jpg", quality=93)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(TRILHA), "-t", str(dur), "-af", f"loudnorm=I=-20:TP=-2,afade=t=out:st={dur - 1.2}:d=1.2",
                          *X264, str(out / "story-manha.mp4")], stdin=subprocess.PIPE)
    parado = None
    for n in range(dur * FPS):
        t = n / FPS
        if t < 1.2 + len(faixas) * .4: b = quadro(t).tobytes()
        else: b = parado = parado or quadro(dur).tobytes()
        p.stdin.write(b)
    p.stdin.close()
    if p.wait(): raise SystemExit("ffmpeg falhou")
    print("ok", out / "story-manha.mp4")


def video(origem, destino, chapeu, titulo, corte, fim=3.0):
    # recorte sem o topo (logo/cotação) e sem o rodapé vazio do vídeo original
    cy, ch = 216, 1464  # até y=1680, para caber legenda de duas linhas
    vh = 924; vw = round(vh * W / ch / 2) * 2; vx, vy = (W - vw) // 2, 516
    moldura = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(moldura)
    f = F("Bold", 30); rot = f"NOVO VÍDEO  ·  {chapeu.upper()}"; w = d.textlength(rot, font=f) + 56
    d.rounded_rectangle(((W - w) / 2, 256, (W + w) / 2, 314), 14, fill=ACC)
    d.text((W / 2, 285), rot, font=f, fill=PRETO, anchor="mm")
    for tam in (64, 58, 52, 46):
        lns = wrap(d, titulo, F("ExtraBold", tam), W - 120)
        if len(lns) <= 2: break
    y = 412 - (len(lns) - 1) * tam * .59
    for ln in lns:
        d.text((W / 2, y), ln, font=F("ExtraBold", tam), fill=TXT, anchor="mm"); y += tam * 1.18
    botao(d, 1472, "Veja completo no perfil", 104, 44)
    furo = Image.new("L", (vw * 2, vh * 2), 255)
    ImageDraw.Draw(furo).rounded_rectangle((0, 0, vw * 2 - 1, vh * 2 - 1), 60, fill=0)
    al = Image.new("L", (W, H), 255); al.paste(furo.resize((vw, vh), Image.LANCZOS), (vx, vy)); moldura.putalpha(al)
    # tela final, dentro da mesma janela
    final = Image.new("RGBA", (vw, vh), PRETO + (225,)); fd = ImageDraw.Draw(final)
    lg = logo(230); final.paste(lg, ((vw - 230) // 2, 190), lg)
    fd.text((vw / 2, 520), "A continuação", font=F("ExtraBold", 62), fill=TXT, anchor="mm")
    fd.text((vw / 2, 594), "está no perfil", font=F("ExtraBold", 62), fill=ACC, anchor="mm")
    fd.text((vw / 2, 690), "@percepcao.ia", font=F("SemiBold", 36), fill=P, anchor="mm")
    tot = corte + fim
    with tempfile.TemporaryDirectory() as tmp:
        moldura.save(f"{tmp}/m.png"); final.save(f"{tmp}/f.png")
        fc = (f"color=c=black:s={W}x{H}:r={FPS}:d={tot}[bg];"
              f"[0:v]trim=0:{corte},setpts=PTS-STARTPTS,fps={FPS},crop={W}:{ch}:0:{cy},scale={vw}:{vh}:flags=lanczos,"
              f"tpad=stop_mode=clone:stop_duration={fim}[v];"
              f"[bg][v]overlay={vx}:{vy}[a];[2:v]format=rgba,fade=t=in:st={corte}:d=0.35:alpha=1[f];"
              f"[a][f]overlay={vx}:{vy}[b];[b][1:v]overlay=0:0,format=yuv420p[o];"
              f"[0:a]atrim=0:{corte},afade=t=out:st={corte - .12}:d=0.12,apad=whole_dur={tot}[voz];"
              f"[3:a]atrim=0:{fim},loudnorm=I=-22:TP=-2,aresample=48000,afade=t=in:d=0.3,afade=t=out:st={fim - 1}:d=1,"
              f"adelay={int(corte * 1000)}:all=1[tr];[voz][tr]amix=inputs=2:duration=longest:normalize=0[s]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", origem, "-loop", "1", "-t", str(tot), "-r", str(FPS), "-i", f"{tmp}/m.png",
                        "-loop", "1", "-t", str(tot), "-r", str(FPS), "-i", f"{tmp}/f.png", "-i", str(TRILHA),
                        "-filter_complex", fc, "-map", "[o]", "-map", "[s]", "-t", str(tot), *X264, destino], check=True)
    print("ok", destino, f"{tot:.1f}s")


if __name__ == "__main__":
    a = argparse.ArgumentParser(); s = a.add_subparsers(dest="modo", required=True)
    m = s.add_parser("manha"); m.add_argument("md"); m.add_argument("saida"); m.add_argument("titulos", nargs="?")
    v = s.add_parser("video"); v.add_argument("origem"); v.add_argument("destino")
    v.add_argument("--chapeu", required=True); v.add_argument("--titulo", required=True); v.add_argument("--corte", type=float, required=True)
    o = a.parse_args()
    if o.modo == "manha": manha(o.md, o.saida, o.titulos)
    else: video(o.origem, o.destino, o.chapeu, o.titulo, o.corte)
