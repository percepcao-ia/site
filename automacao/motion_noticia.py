"""Vídeo vertical em motion graphics para QUALQUER tema (notícias, games, entretenimento, mistério, curiosidades).
Mesmo estilo aprovado pelo Lipe em 19/12 (automacao/motion.py): fundo animado, cenas que entram com zoom + flash,
legenda amarela que pula, cabeçalho com logo e barra de progresso. A diferença: as cenas vêm de um JSON
(não precisa programar), e as notícias podem misturar FOTOS REAIS (com crédito) e trechos de vídeo licenciados.

Uso: python3 automacao/motion_noticia.py spec.json saida.mp4
     ONLY=1,8.5,20 python3 automacao/motion_noticia.py spec.json x.mp4   -> só salva esses quadros em /tmp (conferir)

spec = {
  "rotulo": "NOTÍCIAS",            # faixa sob o logo: NOTÍCIAS / GAMES / ENTRETENIMENTO / MISTÉRIO / CURIOSIDADES
  "script": "texto falado (tags [..] são ignoradas)",   # ou "roteiro.txt"
  "audio": "voz.mp3",
  "trilha": "automacao/trilha/trilha.mp3",             # notícias: trilha A; mistério/curiosidades: trilha de mistério
  "cotacao": true,                 # faixa com dólar e euro do dia (dias úteis, notícias)
  "cenas": [                       # cada cena começa quando a voz diz "de" (a 1ª começa em 0)
    {"tipo": "foto", "fotos": [{"arquivo": "a.jpg", "credito": "Nome · Foto: X/Agência Brasil"}],
     "chapeu": "STF", "titulo": "Título curto da cena"},
    {"tipo": "video", "de": "trecho da fala", "arquivo": "clip.mp4", "credito": "TV Brasil (CC BY)", "titulo": "..."},
    {"tipo": "numero", "de": "...", "valor": "1.518", "prefixo": "R$ ", "sufixo": "", "legenda": "novo salário mínimo",
     "fundo": "foto.jpg", "credito": "..."},
    {"tipo": "frase", "de": "...", "texto": "A FRASE DA CENA", "destaque": ["PALAVRA"], "fundo": "foto.jpg"},
    {"tipo": "lista", "de": "...", "titulo": "O que muda", "itens": ["um", "dois", "três"]},
    {"tipo": "comparacao", "de": "...", "titulo": "Preço", "itens": [{"rotulo": "2025", "valor": 10, "texto": "R$ 10"},
                                                                    {"rotulo": "2026", "valor": 15, "texto": "R$ 15"}]},
    {"tipo": "pergunta", "de": "...", "texto": "E VOCÊ, CONCORDA?", "cta": "MANDA PRO COLEGA"}
  ]
}
"fundo" (foto escurecida atrás da cena) vale para numero, frase, lista, comparacao e pergunta.
Fotos de pessoas: pôr o NOME no crédito. Só imagens com licença de reuso (ver ROTINA.md).
"""
import json, math, os, random, re, subprocess, sys, tempfile, pathlib, importlib.util
import numpy as np, cairo
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("vm", HERE / "video_materia.py")
vm = importlib.util.module_from_spec(_s); _s.loader.exec_module(vm)

W, H, FPS = 1080, 1920, 30
BG = (39, 39, 39); Y = (255, 199, 44); T = (249, 249, 249)
FD = "/usr/share/fonts/opentype/inter/"
LOGO = HERE.parent / "public/marca/logo-percepcao.png"
SX, SY, SW, SH = 0, 220, W, 1100          # palco das cenas
CX, CY = W / 2, SY + SH / 2

def C(rgb, a=1.0): return (rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a)
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eb(x):
    x = cl(x); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def pop(lt, t0, d=0.35): return eb((lt - t0) / d) if lt >= t0 else 0.0

# ---------------- texto ----------------
_fonts, _tc = {}, {}
def font(w, s):
    if (w, s) not in _fonts: _fonts[(w, s)] = ImageFont.truetype(FD + f"Inter-{w}.otf", s)
    return _fonts[(w, s)]

def pil2surf(im):
    a = np.asarray(im.convert("RGBA"), dtype=np.uint16); al = a[:, :, 3:4]
    pre = (a[:, :, :3] * al // 255).astype(np.uint8)
    bgra = np.dstack([pre[:, :, 2], pre[:, :, 1], pre[:, :, 0], a[:, :, 3].astype(np.uint8)])
    h, w = bgra.shape[:2]
    st = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, st), np.uint8); buf[:, :w * 4] = bgra.reshape(h, w * 4)
    return cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, w, h, st)

def tsurf(s, size, weight="Black", color=T, maxw=None, hl=(), spacing=1.08):
    """Texto (com quebra) em superfície; palavras de `hl` saem em amarelo."""
    k = (s, size, weight, color, maxw, tuple(hl))
    if k in _tc: return _tc[k]
    f = font(weight, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines = vm.wrap(d, s, f, maxw) if maxw else s.split("\n")
    lh = int(size * spacing); w = int(max(d.textlength(l, font=f) for l in lines)) + 8
    im = Image.new("RGBA", (w, lh * len(lines) + int(size * 0.3)), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    hln = {norm(x) for x in hl}
    for i, l in enumerate(lines):
        x = (w - d.textlength(l, font=f)) / 2
        for wd in l.split(" "):
            dd.text((x, i * lh), wd, font=f, fill=Y if norm(wd) in hln else color)
            x += d.textlength(wd + " ", font=f)
    r = (pil2surf(im), im.width, im.height); _tc[k] = r; return r

def text(cr, s, size, x, y, weight="Black", color=T, alpha=1.0, scale=1.0, maxw=None, hl=()):
    if alpha <= 0.01 or scale <= 0.01 or not s: return 0, 0
    surf, w, h = tsurf(s, size, weight, color, maxw, hl)
    cr.save(); cr.translate(x, y); cr.scale(scale, scale)
    cr.set_source_surface(surf, -w / 2, -h / 2); cr.paint_with_alpha(alpha); cr.restore()
    return w, h

def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

def tag(cr, s, x, y, scale=1.0):
    """Chapéu amarelo (ex.: 'STF', 'GTA 6')."""
    if scale <= 0.01 or not s: return
    surf, w, h = tsurf(s.upper(), 40, "Black", (20, 20, 20))
    cr.save(); cr.translate(x, y); cr.scale(scale, scale)
    cr.set_source_rgba(*C(Y)); rrect(cr, -w / 2 - 22, -h / 2 - 8, w + 44, h + 8, 12); cr.fill()
    cr.set_source_surface(surf, -w / 2, -h / 2 - 2); cr.paint(); cr.restore()

# ---------------- imagens e vídeo ----------------
_img = {}
def img(path, maxside=1700):
    if path not in _img:
        im = Image.open(path).convert("RGBA"); im.thumbnail((maxside, maxside)); _img[path] = (pil2surf(im), im.width, im.height)
    return _img[path]

def photo(cr, path, x0, y0, w, h, zoom=1.0, dx=0.0, dy=0.0, alpha=1.0):
    s, iw, ih = img(path); sc = max(w / iw, h / ih) * zoom
    cr.save(); cr.rectangle(x0, y0, w, h); cr.clip()
    cr.translate(x0 + w / 2 + dx, y0 + h / 2 + dy); cr.scale(sc, sc)
    cr.set_source_surface(s, -iw / 2, -ih / 2); cr.paint_with_alpha(alpha); cr.restore()

def shade(cr, a0=0.15, a1=0.85):
    g = cairo.LinearGradient(0, SY, 0, SY + SH)
    g.add_color_stop_rgba(0, 0.153, 0.153, 0.153, a0); g.add_color_stop_rgba(0.55, 0.153, 0.153, 0.153, (a0 + a1) / 2)
    g.add_color_stop_rgba(1, 0.153, 0.153, 0.153, 1.0)
    cr.set_source(g); cr.rectangle(SX, SY, SW, SH); cr.fill()

def credit(cr, s, alpha=1.0):
    if not s: return
    surf, w, h = tsurf(s, 22, "SemiBold", (235, 235, 235))
    x = W - w - 50; y = SY + SH - 40
    cr.save(); cr.set_source_rgba(0, 0, 0, 0.55 * alpha); rrect(cr, x - 12, y - 6, w + 24, h + 6, 6); cr.fill()
    cr.set_source_surface(surf, x, y - 2); cr.paint_with_alpha(alpha); cr.restore()

def kb(path, cr, lt, d, i=0, alpha=1.0):
    """Foto com Ken Burns: alterna zoom-in / zoom-out e deslize leve."""
    p = cl(lt / max(d, 0.1)); z = 1.04 + 0.12 * (p if i % 2 == 0 else 1 - p)
    photo(cr, path, SX, SY, SW, SH, zoom=z, dx=(-30 + 60 * p) * (1 if i % 2 else -1), alpha=alpha)

class Clip:
    """Trecho de vídeo (sem som) decodificado em quadros JPEG; precisa de licença de reuso."""
    def __init__(self, path):
        self.dir = tempfile.mkdtemp()
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-an", "-vf",
                        f"fps={FPS},scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH}",
                        "-q:v", "3", f"{self.dir}/%05d.jpg"], check=True)
        self.n = len(os.listdir(self.dir))
    def frame(self, lt): return f"{self.dir}/{(int(lt * FPS) % self.n) + 1:05d}.jpg"

def bg_photo(cr, sc, lt, d):
    if sc.get("fundo"):
        kb(sc["fundo"], cr, lt, d, alpha=0.9); shade(cr, 0.55, 0.92); credit(cr, sc.get("credito", ""))

# ---------------- cenas ----------------
def c_foto(cr, sc, lt, d, t):
    fotos = sc["fotos"]; n = len(fotos); seg = d / n; i = min(int(lt / seg), n - 1); llt = lt - i * seg
    kb(fotos[i]["arquivo"], cr, llt, seg, i)
    if i > 0 and llt < 0.3:                                  # transição suave entre fotos
        kb(fotos[i - 1]["arquivo"], cr, seg + llt, seg, i - 1, alpha=1 - llt / 0.3)
    shade(cr, 0.0, 0.75)
    credit(cr, fotos[i].get("credito", ""))
    tag(cr, sc.get("chapeu", ""), CX, SY + SH - 300, pop(lt, 0.1))
    text(cr, sc.get("titulo", ""), 64, CX, SY + SH - 170, maxw=W - 140, scale=pop(lt, 0.3), hl=sc.get("destaque", ()))

def c_video(cr, sc, lt, d, t):
    s, _, _ = img(sc["_clip"].frame(lt), 1200)
    cr.save(); cr.translate(SX, SY); cr.set_source_surface(s, 0, 0); cr.paint(); cr.restore(); _img.clear()
    shade(cr, 0.0, 0.7); credit(cr, sc.get("credito", ""))
    tag(cr, sc.get("chapeu", ""), CX, SY + SH - 300, pop(lt, 0.1))
    text(cr, sc.get("titulo", ""), 64, CX, SY + SH - 170, maxw=W - 140, scale=pop(lt, 0.3))

def c_numero(cr, sc, lt, d, t):
    bg_photo(cr, sc, lt, d)
    raw = sc["valor"]; num = re.sub(r"[^\d,]", "", raw).replace(",", ".")
    try:
        v = float(num); k = eo(lt / 1.1); cur = v * k
        dec = len(raw.split(",")[1]) if "," in raw else 0
        s = f"{cur:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except ValueError:
        s = raw
    s = sc.get("prefixo", "") + s + sc.get("sufixo", "")
    g = cairo.RadialGradient(CX, CY - 60, 0, CX, CY - 60, 420); g.add_color_stop_rgba(0, *C(Y, 0.22)); g.add_color_stop_rgba(1, *C(Y, 0))
    cr.set_source(g); cr.paint()
    text(cr, s, 170 if len(s) < 9 else 120, CX, CY - 80, color=Y, scale=pop(lt, 0.05, 0.4))
    text(cr, sc.get("legenda", "").upper(), 54, CX, CY + 110, maxw=W - 160, scale=pop(lt, 0.45))

def c_frase(cr, sc, lt, d, t):
    bg_photo(cr, sc, lt, d)
    words = sc["texto"].upper().split(); hl = [w.upper() for w in sc.get("destaque", [])]
    f = font("Black", 92); dd = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines = vm.wrap(dd, " ".join(words), f, W - 150); y = CY - (len(lines) - 1) * 55; k = 0
    for ln in lines:
        lw = dd.textlength(ln, font=f); x = CX - lw / 2
        for wd in ln.split():
            ww = dd.textlength(wd, font=f)
            text(cr, wd, 92, x + ww / 2, y, color=Y if norm(wd) in {norm(h) for h in hl} else T, scale=pop(lt, 0.08 * k, 0.3))
            x += dd.textlength(wd + " ", font=f); k += 1
        y += 110

def c_lista(cr, sc, lt, d, t):
    bg_photo(cr, sc, lt, d)
    text(cr, sc.get("titulo", "").upper(), 70, CX, SY + 150, color=Y, maxw=W - 140, scale=pop(lt, 0.05))
    its = sc["itens"]; step = min(190, (SH - 330) / max(len(its), 1)); gap = min(0.6, (d - 0.8) / max(len(its), 1))
    for i, it in enumerate(its):
        a = eo((lt - 0.35 - i * gap) / 0.35); y = SY + 320 + i * step
        if a <= 0: continue
        cr.save(); cr.translate(-80 * (1 - a), 0)
        cr.set_source_rgba(*C((60, 60, 60), 0.85 * a)); rrect(cr, 80, y - 70, W - 160, 140, 22); cr.fill()
        cr.set_source_rgba(*C(Y, a)); cr.arc(150, y, 26, 0, 2 * math.pi); cr.fill()
        text(cr, str(i + 1), 34, 150, y, color=(20, 20, 20), alpha=a)
        surf, w, h = tsurf(it, 44, "Bold", T, W - 330)
        cr.set_source_surface(surf, 205, y - h / 2 + 4); cr.paint_with_alpha(a); cr.restore()

def c_comparacao(cr, sc, lt, d, t):
    bg_photo(cr, sc, lt, d)
    text(cr, sc.get("titulo", "").upper(), 70, CX, SY + 150, color=Y, maxw=W - 140, scale=pop(lt, 0.05))
    its = sc["itens"]; mx = max(abs(float(i["valor"])) for i in its) or 1; n = len(its)
    bw = min(260, (W - 200) / n - 40); base = SY + SH - 200; hmax = SH - 520
    for i, it in enumerate(its):
        x = 100 + (W - 200) * (i + 0.5) / n; k = eo((lt - 0.3 - i * 0.35) / 0.8); h = hmax * abs(float(it["valor"])) / mx * k
        col = Y if i == n - 1 else (150, 150, 150)
        cr.set_source_rgba(*C(col)); rrect(cr, x - bw / 2, base - h, bw, max(h, 1), 18); cr.fill()
        text(cr, it.get("texto", str(it["valor"])), 54, x, base - h - 50, color=col, alpha=k)
        text(cr, it["rotulo"].upper(), 40, x, base + 50, weight="Bold", alpha=eo(lt / 0.4))

def c_pergunta(cr, sc, lt, d, t):
    bg_photo(cr, sc, lt, d)
    r = 150 + 12 * math.sin(t * 4)
    g = cairo.RadialGradient(CX, CY - 220, 0, CX, CY - 220, r * 2.2); g.add_color_stop_rgba(0, *C(Y, 0.35)); g.add_color_stop_rgba(1, *C(Y, 0))
    cr.set_source(g); cr.paint()
    text(cr, "?", 260, CX, CY - 220, color=Y, scale=pop(lt, 0.0, 0.45))
    text(cr, sc.get("texto", "").upper(), 76, CX, CY + 40, maxw=W - 150, scale=pop(lt, 0.3), hl=sc.get("destaque", ()))
    text(cr, sc.get("cta", "MANDA PRA QUEM PRECISA VER").upper(), 50, CX, CY + 300, color=Y, maxw=W - 160, scale=pop(lt, 0.8))
    text(cr, "@percepcao.ia", 44, CX, CY + 400, weight="Bold", scale=pop(lt, 1.1))

SCENES = {"foto": c_foto, "video": c_video, "numero": c_numero, "frase": c_frase, "lista": c_lista,
          "comparacao": c_comparacao, "pergunta": c_pergunta}

# ---------------- fundo, cabeçalho, legenda, cotação ----------------
def make_static(rotulo, ticker):
    bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(bg)
    g = cairo.RadialGradient(CX, CY, 50, CX, CY, 1300); g.add_color_stop_rgb(0, *C(BG)[:3]); g.add_color_stop_rgb(1, 0.07, 0.07, 0.07)
    cr.set_source(g); cr.paint()
    grid = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 120, H + 120); gc = cairo.Context(grid); gc.set_source_rgba(1, 1, 1, 0.045)
    for x in range(0, W + 120, 60):
        for y in range(0, H + 120, 60): gc.arc(x, y, 2, 0, 2 * math.pi); gc.fill()
    hd = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 200); hc = cairo.Context(hd)
    lg = Image.open(LOGO).convert("RGBA").resize((96, 96), Image.LANCZOS)
    m = Image.new("L", (96, 96), 0); ImageDraw.Draw(m).ellipse((0, 0, 95, 95), fill=255); lg.putalpha(m)
    hc.set_source_surface(pil2surf(lg), 56, 56); hc.paint()
    s, w, h = tsurf("Percepção I.A", 38, "Bold"); hc.set_source_surface(s, 170, 66); hc.paint()
    s, w, h = tsurf(" ".join(rotulo.upper()), 24, "Bold", Y); hc.set_source_surface(s, 172, 114); hc.paint()
    if ticker:
        s, w, h = tsurf(ticker, 26, "SemiBold", (220, 220, 220)); x = W - w - 56
        hc.set_source_rgba(0, 0, 0, 0.45); rrect(hc, x - 16, 78, w + 32, h + 12, 10); hc.fill()
        hc.set_source_surface(s, x, 82); hc.paint()
    return bg, grid, hd

def caption(cr, chunks, t):
    for txt, a, b in chunks:
        if a <= t < b:
            sc = eb((t - a) / 0.18) * 0.15 + 0.85 if t - a < 0.18 else 1.0
            f = font("Black", 66); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
            lines = vm.wrap(d, txt.upper(), f, W - 180); y = 1450
            cr.save(); cr.translate(CX, y + 50 * len(lines)); cr.scale(sc, sc); cr.translate(-CX, -(y + 50 * len(lines)))
            for ln in lines:
                s, w, h = tsurf(ln, 66, "Black", (20, 20, 20))
                cr.set_source_rgba(*C(Y)); rrect(cr, CX - w / 2 - 22, y - 4, w + 44, 92, 16); cr.fill()
                cr.set_source_surface(s, CX - w / 2, y + 6); cr.paint(); y += 104
            cr.restore(); return

def norm(s): return re.sub(r"[^\wà-ú0-9ª%]", "", s.lower())

def word_times(script, audio, dur):
    chunks = vm.timings(script, audio, dur); words = []
    for txt, a, b in chunks:
        ws = txt.split(); L = sum(len(w) + 1 for w in ws); t = a
        for w in ws: words.append((norm(w), t)); t += (b - a) * (len(w) + 1) / L
    return chunks, words

def find(words, phrase, after=0.0):
    ph = [norm(x) for x in phrase.split()]
    for i in range(len(words) - len(ph) + 1):
        if words[i][1] >= after - 0.01 and all(words[i + k][0] == ph[k] for k in range(len(ph))): return words[i][1]
    raise SystemExit(f"trecho não achado na fala: {phrase!r} (use palavras exatas do roteiro, sem as tags)")

# ---------------- render ----------------
def render(spec_path, out):
    spec = json.load(open(spec_path)); root = pathlib.Path(spec_path).resolve().parent
    def P(p): return str(p if os.path.isabs(p) or os.path.exists(p) else root / p)
    script = spec["script"]
    if script.endswith(".txt") and os.path.exists(P(script)): script = open(P(script)).read()
    script = script.strip(); voice = P(spec["audio"]); music = P(spec.get("trilha", str(HERE / "trilha/trilha.mp3")))
    for sc in spec["cenas"]:
        for f in sc.get("fotos", []): f["arquivo"] = P(f["arquivo"])
        for k in ("fundo", "arquivo"):
            if sc.get(k): sc[k] = P(sc[k])
        if sc["tipo"] == "video": sc["_clip"] = Clip(sc["arquivo"])
    ticker = ""
    if spec.get("cotacao"):
        sys.path.insert(0, str(HERE)); import cotacao
        ticker = cotacao.texto()[0]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice],
                               capture_output=True, text=True).stdout)
    D = dur + 0.6
    chunks, words = word_times(script, voice, dur)
    starts, after = [], 0.0
    for i, sc in enumerate(spec["cenas"]):
        s = find(words, sc["de"], after) if i else 0.0; starts.append(max(0, s - 0.12) if i else 0.0); after = s
    scenes = [(s, starts[i + 1] if i + 1 < len(starts) else D, sc) for i, (s, sc) in enumerate(zip(starts, spec["cenas"]))]
    bg, grid, hd = make_static(spec.get("rotulo", "NOTÍCIAS"), ticker)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); layer = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    only = os.environ.get("ONLY")
    afc = (f"[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,apad,atrim=0:{D:.2f},asplit[vz][sc];"
           f"[2:a]aresample=44100,volume=-18dB,afade=t=in:st=0:d=1.0,afade=t=out:st={D - 1.8:.2f}:d=1.8[m0];"
           f"[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=500[m1];"
           f"[vz][m1]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]")
    enc = None if only else subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", voice, "-stream_loop", "-1", "-t", f"{D:.2f}", "-i", music, "-filter_complex", afc, "-map", "0:v", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
         "-t", f"{D:.2f}", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    XF = 0.28
    frames = [int(float(x) * FPS) for x in only.split(",")] if only else range(int(D * FPS))
    for fi in frames:
        t = fi / FPS
        cr = cairo.Context(surf); cr.set_source_surface(bg); cr.paint()
        cr.set_source_surface(grid, -((t * 20) % 60), -((t * 35) % 60)); cr.paint()
        idx = max(i for i, s in enumerate(scenes) if s[0] <= t)
        for j in ([idx - 1, idx] if idx > 0 and t - scenes[idx][0] < XF else [idx]):
            s0, s1, sc = scenes[j]
            lc = cairo.Context(layer); lc.set_operator(cairo.OPERATOR_CLEAR); lc.paint(); lc.set_operator(cairo.OPERATOR_OVER)
            lc.rectangle(SX, SY, SW, SH); lc.clip()
            SCENES[sc["tipo"]](lc, sc, t - s0, s1 - s0, t)
            k = eo((t - scenes[idx][0]) / XF)
            if j == idx and idx > 0 and k < 1: z, a = 1.18 - 0.18 * k, k       # entra: zoom-punch + fade
            elif j != idx: z, a = 1 + 0.25 * k, 1 - k                           # sai: cresce e some
            else: z, a = 1.0, 1.0
            cr.save(); cr.rectangle(SX, SY, SW, SH); cr.clip()
            cr.translate(CX, CY); cr.scale(z, z); cr.translate(-CX, -CY)
            cr.set_source_surface(layer); cr.paint_with_alpha(a); cr.restore()
        fl = 1 - (t - scenes[idx][0]) / 0.12
        if idx > 0 and fl > 0: cr.set_source_rgba(1, 1, 1, 0.18 * fl); cr.paint()
        g = cairo.LinearGradient(0, 0, 0, 230); g.add_color_stop_rgba(0, 0, 0, 0, 0.6); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(g); cr.rectangle(0, 0, W, 230); cr.fill()
        cr.set_source_surface(hd, 0, 0); cr.paint()
        caption(cr, chunks, t)
        s, w, h = tsurf("percepcaoia.com", 28, "SemiBold", (170, 170, 170)); cr.set_source_surface(s, CX - w / 2, 1850); cr.paint()
        cr.set_source_rgba(*C(Y)); cr.rectangle(0, H - 10, W * t / D, 10); cr.fill()
        surf.flush()
        if only:
            Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(
                f"/tmp/quadro_{t:05.1f}.jpg", quality=80)
        else:
            enc.stdin.write(surf.get_data())
    if only: print("quadros em /tmp/quadro_*.jpg"); return
    enc.stdin.close()
    if enc.wait() != 0: sys.exit("ffmpeg falhou")
    print("ok", out, f"{D:.1f}s", [f"{s:.1f}" for s, _, _ in scenes])

if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
