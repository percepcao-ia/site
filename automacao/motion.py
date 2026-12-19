"""Motor de vídeo em motion graphics (Shorts/Reels de curiosidades) — Percepção I.A.
Desenha cada quadro com cairo (vetor com antialias): fundo animado, cenas animadas por tema,
legenda que pula, cabeçalho com logo e barra de progresso. Áudio: voz + trilha com ducking (igual video_materia.py).
Requer: pip install pycairo. Uso: python3 automacao/motion.py <video1|video2> voz.mp3 trilha.mp3 roteiro.txt saida.mp4
"""
import math, random, re, subprocess, sys, os, importlib.util
import numpy as np, cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BG = (39, 39, 39); Y = (255, 199, 44); T = (249, 249, 249)
FD = "/usr/share/fonts/opentype/inter/"
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
SITE = str(HERE.parent)
LOGO = SITE + "/public/marca/logo-percepcao.png"
REF = os.environ.get("REF", SITE + "/automacao/edicoes/extra-2026-12-19/ref")
spec = importlib.util.spec_from_file_location("vm", str(HERE / "video_materia.py"))
vm = importlib.util.module_from_spec(spec); spec.loader.exec_module(vm)

def C(rgb, a=1.0): return (rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a)
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = cl(x); return 1 - (1 - x) ** 3                       # ease out cubic
def eio(x): x = cl(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def eb(x):                                                          # ease out back (passa e volta)
    x = cl(x); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def seg(p, a, b): return cl((p - a) / (b - a)) if b > a else float(p >= a)

# ---------- texto (PIL -> superfície cairo, em cache) ----------
_fonts, _tcache = {}, {}
def font(w, s):
    k = (w, s)
    if k not in _fonts: _fonts[k] = ImageFont.truetype(FD + f"Inter-{w}.otf", s)
    return _fonts[k]

def pil2surf(im):
    a = np.asarray(im.convert("RGBA"), dtype=np.uint16)
    al = a[:, :, 3:4]
    pre = (a[:, :, :3] * al // 255).astype(np.uint8)
    bgra = np.dstack([pre[:, :, 2], pre[:, :, 1], pre[:, :, 0], a[:, :, 3].astype(np.uint8)]).copy()
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    if stride != w * 4:
        buf = np.zeros((h, stride), np.uint8); buf[:, :w * 4] = bgra.reshape(h, w * 4); bgra = buf
    s = cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, w, h, stride)
    return s

def tsurf(s, size, weight="Black", color=T, maxw=None, spacing=1.05, align="center"):
    k = (s, size, weight, color, maxw, align)
    if k in _tcache: return _tcache[k]
    f = font(weight, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines = vm.wrap(d, s, f, maxw) if maxw else s.split("\n")
    lh = int(size * spacing); w = int(max(d.textlength(l, font=f) for l in lines)) + 8
    im = Image.new("RGBA", (w, lh * len(lines) + int(size * 0.3)), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (w - d.textlength(l, font=f)) / 2 if align == "center" else 0
        dd.text((x, i * lh), l, font=f, fill=color)
    r = (pil2surf(im), im.width, im.height); _tcache[k] = r; return r

def text(cr, s, size, x, y, weight="Black", color=T, alpha=1.0, scale=1.0, maxw=None, rot=0.0, anchor="c"):
    if alpha <= 0.01 or scale <= 0.01: return
    surf, w, h = tsurf(s, size, weight, color, maxw)
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(scale, scale)
    ox = -w / 2 if anchor == "c" else 0
    cr.set_source_surface(surf, ox, -h / 2); cr.paint_with_alpha(alpha); cr.restore()
    return w, h

def pop(lt, t0, d=0.35): return eb((lt - t0) / d) if lt >= t0 else 0.0

# ---------- imagens ----------
_img = {}
def img(path, maxside=1600):
    if path not in _img:
        im = Image.open(path).convert("RGBA"); im.thumbnail((maxside, maxside)); _img[path] = (pil2surf(im), im.width, im.height)
    return _img[path]

def photo(cr, path, x0, y0, w, h, zoom=1.0, dx=0.0, dy=0.0, alpha=1.0):
    s, iw, ih = img(path)
    sc = max(w / iw, h / ih) * zoom
    cr.save(); cr.rectangle(x0, y0, w, h); cr.clip()
    cr.translate(x0 + w / 2 + dx, y0 + h / 2 + dy); cr.scale(sc, sc)
    cr.set_source_surface(s, -iw / 2, -ih / 2); cr.get_source().set_filter(cairo.FILTER_GOOD); cr.paint_with_alpha(alpha)
    cr.restore()

def credit(cr, s, alpha=1.0):
    surf, w, h = tsurf(s, 22, "SemiBold", (235, 235, 235))
    x = W - w - 50; y = 1288
    cr.save(); cr.set_source_rgba(0, 0, 0, 0.55 * alpha); rrect(cr, x - 12, y - 6, w + 24, h + 6, 6); cr.fill()
    cr.set_source_surface(surf, x, y - 2); cr.paint_with_alpha(alpha); cr.restore()

def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

def glow_stroke(cr, width, color=Y, alpha=1.0):
    path = cr.copy_path()
    for wmul, a in ((5.0, 0.10), (2.6, 0.22)):
        cr.new_path(); cr.append_path(path); cr.set_line_width(width * wmul); cr.set_source_rgba(*C(color, a * alpha)); cr.stroke()
    cr.new_path(); cr.append_path(path); cr.set_line_width(width); cr.set_source_rgba(*C(color, alpha)); cr.stroke()

def dot(cr, x, y, r, color=Y, alpha=1.0, glow=True):
    if glow:
        g = cairo.RadialGradient(x, y, 0, x, y, r * 4); g.add_color_stop_rgba(0, *C(color, 0.45 * alpha)); g.add_color_stop_rgba(1, *C(color, 0))
        cr.set_source(g); cr.arc(x, y, r * 4, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*C(color, alpha)); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()

# ---------- palco ----------
SX, SY, SW, SH = 0, 220, W, 1100          # área das cenas
CX, CY = W / 2, SY + SH / 2

random.seed(7)
STARS = [(random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.05, 1)) for _ in range(260)]
def starfield(cr, t, speed=0.35, alpha=1.0):
    for x, y, z in STARS:
        zz = (z - t * speed) % 1.0 + 0.02
        px, py = CX + x / zz * 260, CY + y / zz * 420
        if SY < py < SY + SH:
            r = cl(1.6 / zz, 0.6, 5); a = cl(1.2 - zz, 0.1, 1) * alpha
            cr.set_source_rgba(1, 1, 1, a); cr.arc(px, py, r, 0, 2 * math.pi); cr.fill()

def tesseract(cr, t, cx, cy, size, alpha=1.0, lw=4):
    pts = [(x, y, z, w) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for w in (-1, 1)]
    a1, a2, a3 = t * 0.9, t * 0.55, t * 0.35
    proj = []
    for x, y, z, w in pts:
        x, w = x * math.cos(a1) - w * math.sin(a1), x * math.sin(a1) + w * math.cos(a1)
        y, z = y * math.cos(a2) - z * math.sin(a2), y * math.sin(a2) + z * math.cos(a2)
        x, z = x * math.cos(a3) - z * math.sin(a3), x * math.sin(a3) + z * math.cos(a3)
        k = 1 / (2.6 - w); x, y, z = x * k, y * k, z * k
        k2 = 1 / (3.2 - z); proj.append((cx + x * k2 * size * 3, cy + y * k2 * size * 3))
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(16):
        for j in range(i + 1, 16):
            if bin(i ^ j).count("1") == 1:
                cr.move_to(*proj[i]); cr.line_to(*proj[j])
    glow_stroke(cr, lw, Y, alpha)
    for p in proj: dot(cr, p[0], p[1], lw * 1.3, Y, alpha, glow=False)

# ---------- fundo, cabeçalho, legenda ----------
def make_static():
    bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(bg)
    g = cairo.RadialGradient(CX, CY, 50, CX, CY, 1300); g.add_color_stop_rgb(0, *C(BG)[:3]); g.add_color_stop_rgb(1, 0.07, 0.07, 0.07)
    cr.set_source(g); cr.paint()
    grid = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 120, H + 120); gc = cairo.Context(grid)
    gc.set_source_rgba(1, 1, 1, 0.045)
    for x in range(0, W + 120, 60):
        for y in range(0, H + 120, 60): gc.arc(x, y, 2, 0, 2 * math.pi); gc.fill()
    hd = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 200); hc = cairo.Context(hd)
    lg = Image.open(LOGO).convert("RGBA").resize((96, 96), Image.LANCZOS)
    m = Image.new("L", (96, 96), 0); ImageDraw.Draw(m).ellipse((0, 0, 95, 95), fill=255); lg.putalpha(m)
    hc.set_source_surface(pil2surf(lg), 56, 56); hc.paint()
    s, w, h = tsurf("Percepção I.A", 38, "Bold"); hc.set_source_surface(s, 170, 66); hc.paint()
    s, w, h = tsurf("C U R I O S I D A D E S", 24, "Bold", Y); hc.set_source_surface(s, 172, 114); hc.paint()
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
            cr.restore()
            return

# ---------- cronologia ----------
def norm(s): return re.sub(r"[^\wà-ú0-9ª%]", "", s.lower())
def word_times(script, audio, dur):
    chunks = vm.timings(script, audio, dur); words = []
    for txt, a, b in chunks:
        ws = txt.split(); L = sum(len(w) + 1 for w in ws); t = a
        for w in ws: dt = (b - a) * (len(w) + 1) / L; words.append((norm(w), t)); t += dt
    return chunks, words

def find(words, phrase, after=0.0):
    ph = [norm(x) for x in phrase.split()]
    for i in range(len(words) - len(ph) + 1):
        if words[i][1] >= after - 0.01 and all(words[i + k][0] == ph[k] for k in range(len(ph))): return words[i][1]
    raise SystemExit(f"trecho não achado: {phrase}")

# =====================================================================================
#                                   CENAS — VÍDEO 1
# =====================================================================================
def v1_hook(cr, lt, d, t):
    starfield(cr, t, 0.5)
    tesseract(cr, t, CX, CY + 140, 190 + 50 * eo(lt / 1.5), eo(lt / 0.6))
    text(cr, "EXISTE UMA", 74, CX, SY + 150, scale=pop(lt, 0.15))
    text(cr, "5ª DIMENSÃO?", 120, CX, SY + 260, color=Y, scale=pop(lt, 0.45))

def v1_axes(cr, lt, d, t):
    p = lt / d; ox, oy = CX + 60, CY + 170
    rot = 0.25 * math.sin(t * 0.8)
    axes = [((1, 0, 0), "LARGURA", 0.05), ((0, -1, 0), "ALTURA", 0.18), ((0, 0, 1), "PROFUNDIDADE", 0.32)]
    def pr(x, y, z):
        xr = x * math.cos(0.6 + rot) - z * math.sin(0.6 + rot); zr = x * math.sin(0.6 + rot) + z * math.cos(0.6 + rot)
        return ox + xr * 330, oy + y * 330 - zr * 120
    cube_p = seg(p, 0.42, 0.6)
    if cube_p > 0:
        L = [(0, 0, 0), (1, 0, 0), (1, -1, 0), (0, -1, 0)]
        verts = [(x, y, z) for z in (0, 1) for (x, y, _) in L]
        edges = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]
        for a, b in edges:
            cr.move_to(*pr(*verts[a])); cr.line_to(*pr(*verts[b]))
        cr.set_line_width(2); cr.set_source_rgba(1, 1, 1, 0.25 * cube_p); cr.stroke()
    for (vx, vy, vz), lab, t0 in axes:
        q = eo(seg(p, t0, t0 + 0.12))
        if q <= 0: continue
        x1, y1 = pr(vx * 1.25 * q, vy * 1.25 * q, vz * 1.25 * q); cr.move_to(ox, oy); cr.line_to(x1, y1); glow_stroke(cr, 6)
        dot(cr, x1, y1, 9)
        lx, ly = pr(vx * 1.45, vy * 1.45, vz * 1.45)
        text(cr, lab, 40, cl(lx, 170, W - 170), ly, scale=pop(lt, t0 * d + 0.1))
    tp = seg(p, 0.62, 0.75)
    if tp > 0:
        cx, cy, r = CX + 140, SY + 960, 70
        cr.arc(cx, cy, r * eb(tp), 0, 2 * math.pi); glow_stroke(cr, 6)
        a = t * 4; cr.move_to(cx, cy); cr.line_to(cx + math.sin(a) * r * 0.7, cy - math.cos(a) * r * 0.7); glow_stroke(cr, 6)
        text(cr, "+ TEMPO", 64, cx - 260, cy, color=Y, scale=pop(lt, 0.64 * d))
    text(cr, "3 + 1", 110, CX, SY + 120, scale=pop(lt, 0.0) * (1 - seg(p, 0.6, 0.66)))

def v1_strings(cr, lt, d, t):
    p = lt / d
    for i in range(10):
        q = eo(seg(p, 0.05 + i * 0.04, 0.2 + i * 0.04))
        if q <= 0: continue
        y0 = SY + 380 + i * 62; amp = 26 * math.sin(t * 3 + i)
        for x in range(60, W - 59, 12):
            xx = 60 + (x - 60) * q
            yy = y0 + amp * math.sin((x / W) * math.pi * (i % 4 + 1) * 2 + t * 6 + i) * math.sin((x - 60) / (W - 120) * math.pi)
            (cr.move_to if x == 60 else cr.line_to)(xx, yy)
        glow_stroke(cr, 3, Y if i % 3 else T, 0.85)
    n = int(round(3 + 7 * eo(seg(p, 0.08, 0.45))))
    text(cr, str(n), 230, CX, SY + 170, color=Y, scale=pop(lt, 0.0) * (1 + 0.06 * (n == 10) * math.sin(t * 10)))
    text(cr, "DIMENSÕES", 64, CX, SY + 315, scale=pop(lt, 0.25))
    text(cr, "TEORIA DAS CORDAS", 42, CX, SY + 1050, weight="Bold", color=Y, scale=pop(lt, 0.5))

def v1_curled(cr, lt, d, t):
    p = lt / d
    s, iw, ih = img(REF + "/1c-calabi.png", 900)
    sc = (1.0 - 0.85 * eio(seg(p, 0.3, 0.85))) * 0.95
    cr.save(); cr.translate(CX, CY + 40); cr.rotate(t * 0.6); cr.scale(sc, sc)
    cr.set_source_surface(s, -iw / 2, -ih / 2); cr.paint_with_alpha(eo(lt / 0.4)); cr.restore()
    ap = seg(p, 0.55, 0.75)
    if ap > 0:                                                  # átomo aparece, maior que a dimensão encolhida
        R = 300 * eb(ap)
        for k in range(3):
            cr.save(); cr.translate(CX, CY + 40); cr.rotate(k * math.pi / 3); cr.scale(1, 0.33)
            cr.arc(0, 0, R, 0, 2 * math.pi); cr.restore(); glow_stroke(cr, 3, T, 0.7)
            a = t * 3 + k * 2; ex = math.cos(a) * R; ey = math.sin(a) * R * 0.33
            ca, sa = math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)
            dot(cr, CX + ex * ca - ey * sa, CY + 40 + ex * sa + ey * ca, 9, T)
        dot(cr, CX, CY + 40, 14 * eb(ap), Y)
    text(cr, "ENROLADAS", 92, CX, SY + 110, color=Y, scale=pop(lt, 0.1))
    text(cr, "MENORES QUE UM ÁTOMO", 54, CX, SY + 1020, scale=pop(lt, 0.55 * d))
    credit(cr, "Calabi-Yau: Jbourjai/Wikimedia Commons (domínio público)", eo(lt / 0.4))

def v1_gravity(cr, lt, d, t):
    p = lt / d; depth = 260 * eio(seg(p, 0.05, 0.4)); cx, cy = CX, CY + 60
    def z(x, y):
        r2 = ((x - cx) / 230) ** 2 + ((y - cy) / 150) ** 2
        return depth / (1 + r2 * 2.2)
    cr.set_line_width(2)
    for i in range(-9, 10):
        for horiz in (True, False):
            for j in range(-30, 31):
                u = j / 30 * 520
                x, y = (cx + u, cy + i * 34) if horiz else (cx + i * 58, cy + u * 0.58)
                yy = y + z(x, y)
                (cr.move_to if j == -30 else cr.line_to)(x, yy)
            cr.set_source_rgba(*C(Y, 0.55 - abs(i) * 0.04)); cr.stroke()
    random.seed(3)
    for k in range(40):                                         # partículas "escapando" pelo poço
        ph = (t * 0.5 + k / 40) % 1.0
        a = k * 2.4; r = 260 * (1 - ph)
        x = cx + math.cos(a + ph * 3) * r; y = cy + math.sin(a + ph * 3) * r * 0.55 + depth * ph ** 2 + 60 * ph ** 3
        dot(cr, x, y, 4 * (1 - ph) + 1, T, (1 - ph) * seg(p, 0.35, 0.5), glow=False)
    text(cr, "GRAVIDADE", 100, CX, SY + 110, scale=pop(lt, 0.05))
    text(cr, "FRACA?", 100, CX, SY + 215, color=Y, scale=pop(lt, 0.3))
    text(cr, "ESCAPANDO PRA OUTRAS DIMENSÕES?", 44, CX, SY + 1040, weight="Bold", scale=pop(lt, 0.5 * d))

def hud(cr, alpha):
    cr.set_line_width(5); cr.set_source_rgba(*C(Y, alpha))
    for x, y, sx, sy in ((70, SY + 60, 1, 1), (W - 70, SY + 60, -1, 1), (70, SY + SH - 80, 1, -1), (W - 70, SY + SH - 80, -1, -1)):
        cr.move_to(x, y + sy * 70); cr.line_to(x, y); cr.line_to(x + sx * 70, y); cr.stroke()

def v1_lhc(cr, lt, d, t):
    p = lt / d
    photo(cr, REF + "/p-CERN_LHC_Tunnel1.jpg", SX, SY, SW, SH, 1.15 + 0.25 * p, dx=-60 * p)
    cr.set_source_rgba(0, 0, 0, 0.35); cr.rectangle(SX, SY, SW, SH); cr.fill()
    hud(cr, eo(lt / 0.3))
    sy = SY + 60 + (SH - 140) * ((t * 0.6) % 1)
    g = cairo.LinearGradient(0, sy - 60, 0, sy); g.add_color_stop_rgba(0, *C(Y, 0)); g.add_color_stop_rgba(1, *C(Y, 0.25))
    cr.set_source(g); cr.rectangle(70, sy - 60, W - 140, 60); cr.fill()
    text(cr, "LHC", 130, CX, SY + 170, color=Y, scale=pop(lt, 0.1))
    text(cr, "27 KM DE TÚNEL", 48, CX, SY + 290, weight="Bold", scale=pop(lt, 0.35))
    cp = seg(p, 0.45, 1.0)
    if cp > 0:                                                  # colisões: rastros curvos saindo do centro
        for burst in range(2):
            bt = (cp * 2.2 - burst * 0.55)
            if not 0 < bt < 1.4: continue
            random.seed(11 + burst); cx, cy = CX, CY + 120
            fl = cl(1 - bt * 3); dot(cr, cx, cy, 30 * fl + 4, T, fl + 0.3)
            for k in range(18):
                a0 = random.uniform(0, 2 * math.pi); curv = random.uniform(-2.2, 2.2); L = random.uniform(180, 420) * eo(bt)
                for s in range(0, 21):
                    u = s / 20 * L; a = a0 + curv * u / 400
                    x = cx + math.cos(a) * u; y = cy + math.sin(a) * u
                    (cr.move_to if s == 0 else cr.line_to)(x, y)
                glow_stroke(cr, 3, Y if k % 2 else T, cl(1.4 - bt))
    credit(cr, "Túnel do LHC · Foto: Julian Herzog/Wikimedia Commons (CC BY-SA 3.0)")

def v1_nada(cr, lt, d, t):
    sh = 18 * cl(1 - lt / 0.5) * math.sin(lt * 70)
    s = pop(lt, 0.05, 0.25) * 1.0
    glitch = (int(t * 20) % 7 == 0)
    if glitch:
        text(cr, "NADA", 260, CX + 14 + sh, CY - 20, color=(255, 60, 60), alpha=0.6, scale=s)
        text(cr, "NADA", 260, CX - 14 + sh, CY - 20, color=(60, 200, 255), alpha=0.6, scale=s)
    text(cr, "NADA", 260, CX + sh, CY - 20, color=Y, scale=s)
    text(cr, "0 SINAIS DE DIMENSÕES EXTRAS", 46, CX, CY + 160, weight="Bold", scale=pop(lt, 0.35))
    text(cr, "ATÉ AGORA", 56, CX, CY - 230, scale=pop(lt, 0.2))

def v1_branches(cr, lt, d, t):
    p = lt / d; depth_f = 1 + 7 * eo(seg(p, 0.0, 0.7)); tips = []
    def br(x, y, a, L, k):
        if k >= depth_f: return
        g = cl(depth_f - k)
        x2, y2 = x + math.cos(a) * L * g, y + math.sin(a) * L * g
        cr.move_to(x, y); cr.line_to(x2, y2)
        if g >= 1 and k + 1 < depth_f: br(x2, y2, a - 0.42, L * 0.74, k + 1); br(x2, y2, a + 0.42, L * 0.74, k + 1)
        else: tips.append((x2, y2))
    cr.set_line_cap(cairo.LINE_CAP_ROUND); br(CX, SY + SH - 40, -math.pi / 2, 210, 0); glow_stroke(cr, 4, Y, 0.9)
    for i, (x, y) in enumerate(tips):
        dot(cr, x, y, 7 + 3 * math.sin(t * 4 + i), T if i % 2 else Y, 0.9)
    text(cr, "1957", 150, CX, SY + 130, color=Y, scale=pop(lt, 0.45 * d))
    text(cr, "UNIVERSOS PARALELOS?", 62, CX, SY + 30 + 0, scale=pop(lt, 0.05) * (1 - seg(p, 0.42, 0.46)))
    text(cr, "CADA POSSIBILIDADE, UM UNIVERSO", 42, CX, SY + 250, weight="Bold", scale=pop(lt, 0.55 * d))

def v1_question(cr, lt, d, t):
    p = lt / d
    photo(cr, REF + "/p-nasa-GSFC_20171208_Archive_e001651.jpg", SX, SY, SW, SH, 1.1 + 0.3 * p)
    cr.set_source_rgba(0, 0, 0, 0.35); cr.rectangle(SX, SY, SW, SH); cr.fill()
    text(cr, "?", 420, CX, CY - 40, color=Y, scale=pop(lt, 0.1) * (1 + 0.05 * math.sin(t * 5)), rot=0.08 * math.sin(t * 2))
    text(cr, "COMO TESTAR?", 76, CX, CY + 280, scale=pop(lt, 0.3))
    credit(cr, "Campo Ultra Profundo · Imagem: NASA/ESA (domínio público)")

def v1_theory(cr, lt, d, t):
    starfield(cr, t, 0.2, 0.6)
    tesseract(cr, t, CX, CY + 80, 170, 0.9)
    text(cr, "5ª DIMENSÃO", 100, CX, SY + 120, scale=pop(lt, 0.05))
    s = pop(lt, 0.35, 0.3)
    if s > 0:
        cr.save(); cr.translate(CX, CY + 80); cr.rotate(-0.12); cr.scale(max(s * 1.0, 1e-3), max(s * 1.0, 1e-3))
        cr.set_source_rgba(*C(Y)); rrect(cr, -300, -75, 600, 150, 20); cr.fill(); cr.restore()
        text(cr, "SÓ TEORIA", 100, CX, CY + 80, color=(20, 20, 20), scale=s, rot=-0.12)

def v1_share(cr, lt, d, t):
    starfield(cr, -t, 0.4, 0.7)                                  # estrelas voltando: "déjà vu"
    g = int(t * 14) % 5 == 0
    if g: text(cr, "DÉJÀ VU?", 150, CX + 12, SY + 200, color=(60, 200, 255), alpha=0.5, scale=pop(lt, 0.05))
    text(cr, "DÉJÀ VU?", 150, CX, SY + 200, color=Y, scale=pop(lt, 0.05))
    b = abs(math.sin(t * 4)) * 30; ax, ay = CX, CY + 150 - b
    cr.move_to(ax - 120, ay + 60); cr.line_to(ax - 120, ay - 20); cr.curve_to(ax - 120, ay - 120, ax, ay - 120, ax + 60, ay - 120)
    glow_stroke(cr, 16, T, pop(lt, 0.3))
    cr.move_to(ax + 30, ay - 180); cr.line_to(ax + 120, ay - 120); cr.line_to(ax + 30, ay - 60); glow_stroke(cr, 16, T, pop(lt, 0.3))
    text(cr, "MANDA PRO SEU AMIGO", 64, CX, CY + 330, scale=pop(lt, 0.5))
    text(cr, "@percepcao.ia", 48, CX, CY + 430, weight="Bold", color=Y, scale=pop(lt, 0.8))

V1 = [("E se existisse", v1_hook), ("A gente vive", v1_axes), ("Mas a teoria", v1_strings), ("As que faltam", v1_curled),
      ("Tem físico", v1_gravity), ("E isso já foi", v1_lhc), ("e até agora", v1_nada), ("E os universos", v1_branches),
      ("Só que ninguém", v1_question), ("Por enquanto", v1_theory), ("Manda pra", v1_share)]

# =====================================================================================
#                                   CENAS — VÍDEO 2
# =====================================================================================
def person(cr, x, y, s, color=T, alpha=1.0):
    cr.set_source_rgba(*C(color, alpha)); cr.arc(x, y - 55 * s, 38 * s, 0, 2 * math.pi); cr.fill()
    cr.arc(x, y + 60 * s, 70 * s, math.pi, 2 * math.pi); cr.fill()

def robot(cr, x, y, s, t, color=Y, alpha=1.0):
    cr.set_source_rgba(*C(color, alpha)); rrect(cr, x - 60 * s, y - 95 * s, 120 * s, 90 * s, 22 * s); cr.fill()
    cr.set_line_width(6 * s); cr.move_to(x, y - 95 * s); cr.line_to(x, y - 125 * s); cr.stroke()
    dot(cr, x, y - 130 * s, 10 * s, color, alpha, glow=False)
    blink = 0.15 if (t % 2.6) < 0.12 else 1.0
    cr.set_source_rgba(0.08, 0.08, 0.08, alpha)
    for ex in (-25, 25):
        cr.save(); cr.translate(x + ex * s, y - 52 * s); cr.scale(1, blink); cr.arc(0, 0, 13 * s, 0, 2 * math.pi); cr.restore(); cr.fill()
    cr.set_source_rgba(*C(color, alpha)); rrect(cr, x - 75 * s, y + 5 * s, 150 * s, 110 * s, 26 * s); cr.fill()

def network(cr, t, alpha=0.6):
    layers = [4, 6, 6, 3]; pts = []
    for i, n in enumerate(layers):
        x = 160 + i * (W - 320) / 3
        pts.append([(x, CY + 60 + (j - (n - 1) / 2) * 150) for j in range(n)])
    cr.set_line_width(2)
    for i in range(3):
        for a in pts[i]:
            for b in pts[i + 1]: cr.move_to(*a); cr.line_to(*b)
    cr.set_source_rgba(1, 1, 1, 0.12 * alpha / 0.6); cr.stroke()
    random.seed(5)
    for k in range(26):
        i = random.randrange(3); a = random.choice(pts[i]); b = random.choice(pts[i + 1])
        ph = (t * 0.9 + k / 26) % 1
        dot(cr, a[0] + (b[0] - a[0]) * ph, a[1] + (b[1] - a[1]) * ph, 5, Y, alpha)
    for L in pts:
        for x, y in L: dot(cr, x, y, 12, T, alpha, glow=False)

def v2_colleague(cr, lt, d, t):
    p = lt / d
    x1 = -200 + (CX - 230 + 200) * eo(lt / 0.5); x2 = W + 200 - (W + 200 - CX - 230) * eo((lt - 0.4 * d) / 0.5)
    person(cr, x1, CY + 120, 2.0, T)
    if lt > 0.4 * d: robot(cr, x2, CY + 150, 1.7, t)
    text(cr, "SEU NOVO", 90, CX, SY + 120, scale=pop(lt, 0.1))
    text(cr, "COLEGA?", 120, CX, SY + 235, color=Y, scale=pop(lt, 0.35))

def v2_agent(cr, lt, d, t):
    network(cr, t, 0.7 * eo(lt / 0.5))
    full = "AGENTE DE IA"; n = int(len(full) * eo(seg(lt / d, 0.15, 0.6)))
    s = full[:n] + ("|" if int(t * 3) % 2 else " ")
    cr.set_source_rgba(0.08, 0.08, 0.08, 0.85); rrect(cr, 90, SY + 90, W - 180, 190, 30); cr.fill()
    cr.set_line_width(4); cr.set_source_rgba(*C(Y)); rrect(cr, 90, SY + 90, W - 180, 190, 30); cr.stroke()
    surf, w, h = tsurf(full, 112, "Black", Y)
    text(cr, s, 112, 130 + 0, SY + 185, color=Y, anchor="l")

def v2_does(cr, lt, d, t):
    p = lt / d; bx, by = CX, CY - 60
    s = pop(lt, 0.05)
    cr.save(); cr.translate(bx, by); cr.scale(max(s, 1e-3), max(s, 1e-3))
    cr.set_source_rgba(1, 1, 1, 0.12); rrect(cr, -380, -110, 760, 220, 50); cr.fill()
    cr.move_to(-260, 105); cr.line_to(-300, 190); cr.line_to(-170, 105); cr.fill()
    cr.restore()
    text(cr, "RESPONDE", 110, bx, by, scale=s, alpha=1 - 0.5 * seg(p, 0.3, 0.4))
    sp = eo(seg(p, 0.28, 0.42))
    if sp > 0: cr.move_to(bx - 330, by); cr.line_to(bx - 330 + 660 * sp, by); glow_stroke(cr, 14, (255, 80, 80))
    s2 = pop(lt, 0.5 * d, 0.3)
    text(cr, "FAZ", 300, CX, CY + 300, color=Y, scale=s2 * (1 + 0.04 * math.sin(t * 8)))

def v2_tasks(cr, lt, d, t):
    p = lt / d
    for r in range(14):                                         # planilha se preenchendo ao fundo
        for c in range(6):
            x, y = 70 + c * 157, SY + 40 + r * 76
            cr.set_source_rgba(1, 1, 1, 0.08); cr.rectangle(x, y, 150, 68); cr.fill()
            if (r * 6 + c) / 84 < p * 1.2: cr.set_source_rgba(*C(Y, 0.18)); cr.rectangle(x + 14, y + 26, 90, 14); cr.fill()
    items = ["CONSULTA SISTEMAS", "PREENCHE PLANILHAS", "ENCAMINHA PEDIDOS"]
    for i, it in enumerate(items):
        t0 = (0.02 + i * 0.26) * d; q = eo((lt - t0) / 0.35)
        if q <= 0: continue
        y = SY + 300 + i * 210; x = 120 - 300 * (1 - q)
        cr.set_source_rgba(0.1, 0.1, 0.1, 0.92); rrect(cr, x, y - 80, W - 240, 160, 30); cr.fill()
        ck = eo((lt - t0 - 0.35) / 0.3); cr.set_source_rgba(*C(Y)); cr.arc(x + 90, y, 50, 0, 2 * math.pi); cr.fill()
        if ck > 0:
            cr.move_to(x + 65, y); cr.line_to(x + 65 + 18 * cl(ck * 2), y + 20 * cl(ck * 2))
            if ck > 0.5: cr.line_to(x + 83 + 40 * (ck - 0.5) * 2, y + 20 - 45 * (ck - 0.5) * 2)
            cr.set_line_width(12); cr.set_source_rgba(0.08, 0.08, 0.08, 1); cr.stroke()
        surf, w, h = tsurf(it, 54, "Black"); cr.set_source_surface(surf, x + 170, y - h / 2 + 4); cr.paint_with_alpha(q)

def v2_time(cr, lt, d, t):
    p = lt / d
    s1 = pop(lt, 0.05) * (1 - eio(seg(p, 0.42, 0.52)))
    if s1 > 0:
        cr.save(); cr.translate(CX, CY - 20); cr.scale(max(s1, 1e-3), max(s1, 1e-3))
        cr.set_source_rgba(*C(T)); rrect(cr, -230, -230, 460, 460, 40); cr.fill()
        cr.set_source_rgba(*C(Y)); rrect(cr, -230, -230, 460, 120, 40); cr.fill(); cr.rectangle(-230, -150, 460, 40); cr.fill()
        cr.restore()
        text(cr, "3-4", 160, CX, CY + 60, color=(25, 25, 25), scale=s1)
        text(cr, "DIAS", 60, CX, CY - 172, color=(25, 25, 25), scale=s1)
    s2 = pop(lt, 0.5 * d, 0.35)
    if s2 > 0:
        cr.save(); cr.translate(CX, CY + 20); cr.scale(max(s2, 1e-3), max(s2, 1e-3))
        cr.arc(0, 0, 250, 0, 2 * math.pi); glow_stroke(cr, 12)
        cr.rectangle(-30, -300, 60, 40); cr.set_source_rgba(*C(Y)); cr.fill()
        sweep = (lt - 0.5 * d) * 2.2
        cr.move_to(0, 0); cr.arc(0, 0, 220, -math.pi / 2, -math.pi / 2 + min(sweep, 2 * math.pi * 0.5)); cr.close_path()
        cr.set_source_rgba(*C(Y, 0.3)); cr.fill()
        cr.move_to(0, 0); cr.line_to(math.sin(sweep * 3) * 200, -math.cos(sweep * 3) * 200); glow_stroke(cr, 10, T)
        cr.restore()
        text(cr, "30 MIN", 120, CX, CY + 20, color=Y, scale=s2)
    text(cr, "ESTUDO IMOBILIÁRIO COM IA", 46, CX, SY + 1040, weight="Bold", scale=pop(lt, 0.3))
    text(cr, "3-4 DIAS  →  30 MIN", 70, CX, SY + 110, color=Y, scale=pop(lt, 0.6 * d))

def v2_half(cr, lt, d, t):
    p = eo(seg(lt / d, 0.08, 0.55)); cx, cy = CX, CY - 40
    cr.set_line_width(80); cr.set_source_rgba(1, 1, 1, 0.12); cr.arc(cx, cy, 280, 0, 2 * math.pi); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_BUTT); cr.arc(cx, cy, 280, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.5 * p); cr.set_source_rgba(*C(Y)); cr.stroke()
    text(cr, f"{int(round(50 * p))}%", 170, cx, cy, color=Y, scale=pop(lt, 0.0))
    text(cr, "DAS GRANDES EMPRESAS", 56, CX, SY + 900, scale=pop(lt, 0.3))
    text(cr, "JÁ USAM IA", 70, CX, SY + 985, color=Y, scale=pop(lt, 0.45))
    credit(cr, "Fonte: TIC Empresas, Cetic.br")

def v2_replace(cr, lt, d, t):
    p = lt / d
    for i in range(5):
        x = 150 + i * 195; y = CY + 120
        sw = seg(p, 0.15 + i * 0.1, 0.25 + i * 0.1)
        fl = sw > 0 and int(t * 18 + i) % 3 == 0 and sw < 1
        if sw >= 1 or fl: robot(cr, x, y, 0.95, t + i)
        else: person(cr, x, y, 1.0, T, pop(lt, i * 0.06))
    sh = 8 * math.sin(t * 30) * seg(p, 0.4, 0.6) * (1 - seg(p, 0.6, 0.7))
    text(cr, "SUBSTITUIR", 104, CX + sh, SY + 140, scale=pop(lt, 0.05))
    text(cr, "EQUIPES?", 120, CX - sh, SY + 260, color=Y, scale=pop(lt, 0.25))

def v2_cancel(cr, lt, d, t):
    p = lt / d
    for i in range(10):
        c, r = i % 5, i // 5; x = 140 + c * 200; y = CY - 10 + r * 200
        bad = i in (1, 4, 6, 8); fall = eio(seg(p, 0.45 + 0.06 * (i % 4), 0.7 + 0.06 * (i % 4))) if bad else 0
        s = pop(lt, 0.05 + i * 0.03, 0.3)
        cr.save(); cr.translate(x, y + fall * 500); cr.rotate(fall * (1.2 if i % 2 else -1.2)); cr.scale(max(s, 1e-3), max(s, 1e-3))
        cr.set_source_rgba(*C(Y if not bad or fall == 0 else (130, 130, 130), 1 - fall * 0.8)); rrect(cr, -75, -75, 150, 150, 24); cr.fill()
        if bad and p > 0.4:
            q = eo(seg(p, 0.38, 0.45)); cr.set_line_width(14); cr.set_source_rgba(0.85, 0.2, 0.2, 1 - fall)
            cr.move_to(-45, -45); cr.line_to(-45 + 90 * q, -45 + 90 * q); cr.move_to(45, -45); cr.line_to(45 - 90 * q, -45 + 90 * q); cr.stroke()
        cr.restore()
    n = int(round(40 * eo(seg(p, 0.35, 0.65))))
    text(cr, f"+{n}%", 190, CX, SY + 170, color=Y, scale=pop(lt, 0.3 * d))
    text(cr, "CALMA!", 110, CX, SY + 170, scale=pop(lt, 0.0) * (1 - seg(p, 0.28, 0.32)))
    text(cr, "DOS PROJETOS CANCELADOS ATÉ 2027", 46, CX, SY + 1000, weight="Bold", scale=pop(lt, 0.45 * d))
    credit(cr, "Previsão da Gartner (2025)")

def v2_role(cr, lt, d, t):
    p = lt / d; base = CY + 330
    bars = [("REPETIÇÃO", 1 - 0.75 * eo(seg(p, 0.35, 0.7)), T, CX - 220), ("DECISÃO", 0.25 + 0.75 * eo(seg(p, 0.45, 0.8)), Y, CX + 220)]
    for lab, v, col, x in bars:
        h = 600 * v * eo(lt / 0.4)
        cr.set_source_rgba(*C(col, 0.9)); rrect(cr, x - 120, base - h, 240, h + 1, 24); cr.fill()
        text(cr, lab, 52, x, base + 60, scale=pop(lt, 0.15))
    text(cr, "O PAPEL MUDA", 96, CX, SY + 110, scale=pop(lt, 0.05))

def v2_share(cr, lt, d, t):
    keys = ["CTRL", "C", "V"]
    for i, k in enumerate(keys):
        x = CX + (i - 1) * 290; pr = abs(math.sin(t * 5 + i * 1.3)) * 22; s = pop(lt, 0.05 + i * 0.12)
        cr.save(); cr.translate(x, CY - 40 + pr); cr.scale(max(s, 1e-3), max(s, 1e-3))
        cr.set_source_rgba(0.06, 0.06, 0.06, 1); rrect(cr, -125, -105, 250, 230, 30); cr.fill()
        cr.set_source_rgba(*C(T)); rrect(cr, -125, -125, 250, 230, 30); cr.fill(); cr.restore()
        text(cr, k, 90 if len(k) == 1 else 62, x, CY - 50 + pr, color=(25, 25, 25), scale=s)
    text(cr, "MANDA PRO COLEGA", 76, CX, CY + 280, scale=pop(lt, 0.5))
    text(cr, "@percepcao.ia", 48, CX, CY + 380, weight="Bold", color=Y, scale=pop(lt, 0.8))

V2 = [("Imagina chegar", v2_colleague), ("Isso já tem nome", v2_agent), ("A diferença", v2_does), ("Consulta sistemas", v2_tasks),
      ("No mercado", v2_time), ("E no Brasil", v2_half), ("Então ele vai", v2_replace), ("Calma", v2_cancel),
      ("O que está mudando", v2_role), ("Manda pra", v2_share)]

# =====================================================================================
def render(which, voice, music, script_path, out):
    script = open(script_path).read().strip()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice],
                               capture_output=True, text=True).stdout)
    D = dur + 0.6
    chunks, words = word_times(script, voice, dur)
    plan = V1 if which == "video1" else V2
    starts = []; after = 0.0
    for ph, fn in plan: s = find(words, ph, after) if starts else 0.0; starts.append(s); after = s
    starts = [max(0, s - 0.12) if i else 0 for i, s in enumerate(starts)]
    scenes = [(s, (starts[i + 1] if i + 1 < len(starts) else D), fn) for i, (s, (ph, fn)) in enumerate(zip(starts, plan))]
    bg, grid, hd = make_static()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    layer = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    mus_in, afc = ["-stream_loop", "-1", "-t", f"{D:.2f}", "-i", music], (
        f"[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,apad,atrim=0:{D:.2f},asplit[vz][sc];"
        f"[2:a]aresample=44100,volume=-18dB,afade=t=in:st=0:d=1.0,afade=t=out:st={D - 1.8:.2f}:d=1.8[m0];"
        f"[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=500[m1];"
        f"[vz][m1]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]")
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", voice, *mus_in, "-filter_complex", afc, "-map", "0:v", "-map", "[a]",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                            "-t", f"{D:.2f}", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    XF = 0.28
    only = os.environ.get("ONLY")
    frames = range(int(D * FPS)) if not only else [int(float(x) * FPS) for x in only.split(",")]
    for fi in frames:
        t = fi / FPS
        cr = cairo.Context(surf); cr.set_source_surface(bg); cr.paint()
        cr.set_source_surface(grid, -((t * 20) % 60), -((t * 35) % 60)); cr.paint()
        idx = max(i for i, s in enumerate(scenes) if s[0] <= t)
        for j in ([idx - 1, idx] if idx > 0 and t - scenes[idx][0] < XF else [idx]):
            s0, s1, fn = scenes[j]; lt = t - s0
            lc = cairo.Context(layer); lc.set_operator(cairo.OPERATOR_CLEAR); lc.paint(); lc.set_operator(cairo.OPERATOR_OVER)
            fn(lc, lt, s1 - s0, t)
            k = eo((t - scenes[idx][0]) / XF)
            if j == idx and idx > 0 and k < 1:                # entrada: zoom-punch + fade
                sc = 1.18 - 0.18 * k; a = k
            elif j != idx:                                   # saída: cresce e some
                sc = 1 + 0.25 * k; a = 1 - k
            else: sc, a = 1.0, 1.0
            cr.save(); cr.translate(CX, CY); cr.scale(sc, sc); cr.translate(-CX, -CY)
            cr.set_source_surface(layer); cr.paint_with_alpha(a); cr.restore()
        # vinheta de flash na troca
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
            Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB").save(f"/tmp/f_{which}_{t:.1f}.jpg", quality=80)
        else:
            enc.stdin.write(surf.get_data())
    enc.stdin.close()
    if only: enc.kill(); return
    if enc.wait() != 0: sys.exit("ffmpeg falhou")
    print("ok", out, f"{D:.1f}s", [f"{s:.1f}" for s, _, _ in scenes])

if __name__ == "__main__":
    render(*sys.argv[1:6])
