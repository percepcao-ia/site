"""Vídeo vertical (TikTok, Reels, Shorts) de UMA matéria, no guia visual do site Percepção I.A.
Fundo #272727, destaque amarelo #FFC72C do guia Percepção, Inter, logo oficial redonda. Foto com movimento lento, título,
legenda sincronizada com a voz (por pausas + proporção de caracteres) e barra de progresso amarela.
Uso: python3 automacao/video_materia.py spec.json saida.mp4
spec: {"photo": "ref_sem_credito.jpg", "credit": "Foto: ...", "category": "Política",
       "title": "...", "script": "texto falado (tags [..] são ignoradas)", "audio": "voz.mp3",
       "cotacao": true,   # faixa com dólar e euro do dia (PTAX/BCB); false para esconder
       "music": true,     # trilha própria (automacao/trilha/trilha.mp3) baixinha sob a voz; false para tirar
       "music_db": -20}   # volume da trilha em relação à voz (dB; mais negativo = mais baixa)
Trilha: gerada no ElevenLabs (efeitos sonoros v3, loop de 30 s), própria da Percepção, sem direitos de terceiros.
Ela repete em loop, abaixa sozinha quando a voz fala (sidechain) e entra/sai com fade.
"""
import json, re, subprocess, sys, os, tempfile, pathlib
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
W, H, PH = 1080, 1920, 1150           # PH = altura da janela da foto
BG, ACC, TXT, MUT = (39, 39, 39), (255, 199, 44), (249, 249, 249), (168, 168, 168)
FD = "/usr/share/fonts/opentype/inter/"
F = lambda w, s: ImageFont.truetype(FD + f"Inter-{w}.otf", s)
LOGO = HERE.parent / "public/marca/logo-percepcao.png"
TRILHA = HERE / "trilha/trilha.mp3"

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur] if cur else lines

def base(spec, out):
    im = Image.new("RGBA", (W, H), BG + (255,))
    im.paste((0, 0, 0, 0), (0, 0, W, PH))                       # janela transparente da foto
    g = Image.new("RGBA", (W, 420))                              # degradê foto -> fundo
    for y in range(420): ImageDraw.Draw(g).line([(0, y), (W, y)], fill=BG + (int(255 * (y / 420) ** 1.6),))
    im.alpha_composite(g, (0, PH - 420))
    top = Image.new("RGBA", (W, 260))
    for y in range(260): ImageDraw.Draw(top).line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (1 - y / 260))))
    im.alpha_composite(top, (0, 0))
    d = ImageDraw.Draw(im)
    lg = Image.open(LOGO).convert("RGBA").resize((104, 104), Image.LANCZOS)
    m = Image.new("L", (104, 104), 0); ImageDraw.Draw(m).ellipse((0, 0, 103, 103), fill=255)
    im.paste(lg, (56, 56), m)
    d.text((180, 72), "Percepção I.A", font=F("Bold", 40), fill=TXT)
    d.text((180, 122), "Panorama de Notícias", font=F("Medium", 26), fill=(230, 230, 230))
    cf = F("SemiBold", 22); cw = d.textlength(spec["credit"], font=cf)
    d.rounded_rectangle((W - cw - 56, PH - 470, W - 32, PH - 432), 6, fill=(0, 0, 0, 140))
    d.text((W - cw - 44, PH - 465), spec["credit"], font=cf, fill=(255, 255, 255, 220))
    y = PH - 330
    cat = spec["category"].upper(); kf = F("Bold", 34)
    d.text((64, y), " ".join(cat), font=kf, fill=ACC)   # categoria espaçada, como no site
    y += 66
    tf = F("ExtraBold", 74)
    for ln in wrap(d, spec["title"], tf, W - 128)[:4]:
        d.text((64, y), ln, font=tf, fill=TXT); y += 86
    d.line((64, y + 22, 224, y + 22), fill=ACC, width=8)
    if spec.get("cotacao", True):                                # pedido do Lipe: dólar e euro do dia
        try:
            sys.path.insert(0, str(HERE)); import cotacao
            txt, fonte = spec["cotacao"] if isinstance(spec.get("cotacao"), list) else cotacao.texto()
            qf, sf = F("Bold", 34), F("Medium", 22)
            tw = d.textlength(txt, font=qf); x0 = (W - tw) / 2
            d.rounded_rectangle((x0 - 28, H - 178, x0 + tw + 28, H - 118), 30, fill=(24, 24, 24), outline=ACC, width=3)
            d.text((W / 2, H - 148), txt, font=qf, fill=ACC, anchor="mm")
            d.text((W / 2, H - 100), fonte, font=sf, fill=MUT, anchor="mm")
        except Exception as e:
            print("cotação indisponível:", e)
    d.text((W // 2, H - 52), "percepcaoia.com", font=F("SemiBold", 30), fill=MUT, anchor="mm")
    im.save(out)
    return max(y + 90, 1400)                                     # onde as legendas começam

def silences(audio):
    r = subprocess.run(["ffmpeg", "-i", audio, "-af", "silencedetect=n=-32dB:d=0.12", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    return [(a + b) / 2 for a, b in zip(st, en)], (st[0] if st and st[0] < 0.01 and en else 0.0)

def timings(script, audio, dur):
    text = re.sub(r"\[[^\]]*\]", "", script).replace("…", "...")
    clauses = [c.strip() for c in re.split(r"(?<=[.,!?:…])\s+", re.sub(r"\s+", " ", text)) if c.strip()]
    sil, _ = silences(audio)
    total = sum(len(c) for c in clauses); t0 = 0.0; acc = 0; bounds = []
    for c in clauses[:-1]:
        acc += len(c); est = dur * acc / total
        near = [s for s in sil if abs(s - est) < 1.3 and s > (bounds[-1] if bounds else 0) + 0.3]
        bounds.append(min(near, key=lambda s: abs(s - est)) if near else est)
    bounds = [0.0] + bounds + [dur]
    words = []
    for c, a, b in zip(clauses, bounds, bounds[1:]):
        ws = c.split(); L = sum(len(w) + 1 for w in ws); t = a
        for w in ws:
            dt = (b - a) * (len(w) + 1) / L; words.append((w, t, t + dt)); t += dt
    chunks, cur = [], []                                         # até 3 palavras / 18 letras por legenda
    for w in words:
        cur.append(w)
        if len(cur) >= 3 or sum(len(x[0]) for x in cur) > 16 or re.search(r"[.,!?:]$", w[0]):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    return [(" ".join(x[0] for x in c), c[0][1], c[-1][2]) for c in chunks]

def caption(text, out, ytop):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = F("Black", 70); lines = wrap(d, text.upper(), f, W - 160)   # legenda um pouco menor (pedido do Lipe)
    y = ytop + 40
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.rounded_rectangle(((W - tw) / 2 - 20, y - 6, (W + tw) / 2 + 20, y + 84), 16, fill=ACC + (255,))
        d.text((W / 2, y + 39), ln, font=f, fill=(20, 20, 20), anchor="mm"); y += 100
    im.save(out)

def main(spec_path, out):
    spec = json.load(open(spec_path))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", spec["audio"]],
                               capture_output=True, text=True).stdout)
    tmp = tempfile.mkdtemp()
    ycap = base(spec, f"{tmp}/base.png")
    caps = timings(spec["script"], spec["audio"], dur)
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(f"{tmp}/empty.png")
    lst = []; t = 0.0
    for i, (txt, a, b) in enumerate(caps):
        if a > t + 0.01: lst += [f"file '{tmp}/empty.png'", f"duration {a - t:.3f}"]
        caption(txt, f"{tmp}/c{i}.png", ycap); lst += [f"file '{tmp}/c{i}.png'", f"duration {b - a:.3f}"]; t = b
    lst += [f"file '{tmp}/empty.png'", "duration 0.5", f"file '{tmp}/empty.png'"]
    open(f"{tmp}/caps.txt", "w").write("\n".join(lst) + "\n")
    ph = Image.open(spec["photo"]).convert("RGB"); s = (PH + 40) / ph.height
    ph = ph.resize((max(int(ph.width * s), W + 160), PH + 40), Image.LANCZOS); ph.save(f"{tmp}/photo.jpg", quality=92)
    D = dur + 0.4
    fc = (f"[0:v]crop={W}:{PH}:x='(iw-{W})*t/{D:.2f}':y='20*t/{D:.2f}',pad={W}:{H}:0:0:color=0x272727[bg];"
          f"[bg][1:v]overlay=0:0[b1];[2:v]format=rgba[cp];[b1][cp]overlay=0:0:shortest=0[b2];"
          f"[b2][3:v]overlay=x='-W+W*t/{D:.2f}':y=H-10,format=yuv420p[v]")
    music = spec.get("music", True)
    music = str(TRILHA) if music is True else music
    if music and os.path.exists(music):
        mdb = spec.get("music_db", -20)
        mus_in = ["-stream_loop", "-1", "-t", f"{D:.2f}", "-i", music]
        afc = (f";[4:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,apad,atrim=0:{D:.2f},asplit[vz][sc];"
               f"[5:a]aresample=44100,volume={mdb}dB,afade=t=in:st=0:d=1.2,afade=t=out:st={max(D - 1.8, 0):.2f}:d=1.8[m0];"
               f"[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=500[m1];"
               f"[vz][m1]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]")
        amap = "[a]"
    else:
        mus_in, afc, amap = [], "", "4:a"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-t", f"{D:.2f}", "-i", f"{tmp}/photo.jpg",
                    "-loop", "1", "-framerate", "30", "-t", f"{D:.2f}", "-i", f"{tmp}/base.png",
                    "-f", "concat", "-safe", "0", "-i", f"{tmp}/caps.txt",
                    "-f", "lavfi", "-t", f"{D:.2f}", "-i", f"color=c=0xFFC72C:s={W}x10:r=30",
                    "-i", spec["audio"], *mus_in, "-filter_complex", fc + afc, "-map", "[v]", "-map", amap,
                    "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-c:a", "aac", "-b:a", "160k",
                    "-t", f"{D:.2f}", "-movflags", "+faststart", out], check=True)
    print("ok", out, f"{D:.1f}s", len(caps), "legendas")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
