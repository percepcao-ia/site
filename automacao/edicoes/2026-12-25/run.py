"""Renderiza os vídeos de 25/12 com os tempos exatos da voz e 4 cenas desenhadas:
"espelho" (18 peças douradas), "quadra" (escudo x quadra de tênis), "olho" (dourado para azul) e "artico" (noite polar).
Uso (na raiz do repositório): python3 automacao/edicoes/2026-12-25/run.py 1|2 saida.mp4"""
import math, pathlib, random, sys
import cairo
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1]))
import motion_noticia as mn, games2d

n, out = sys.argv[1], sys.argv[2]
real = [float(x) for x in (D / f"redes/videos/tempos-{n}.txt").read_text().split()]
mn.word_times = lambda script, audio, dur: games2d.word_times(script, audio, dur, real)
CX, CY, SY, SH, W = mn.CX, mn.CY, mn.SY, mn.SH, mn.W


def titulo(cr, sc, lt, y=170, tam=68):
    mn.text(cr, sc["titulo"].upper(), tam, CX, SY + SH - y, maxw=W - 130, scale=mn.pop(lt, 0.3), hl=sc.get("destaque", ()))


def estrelas(cr, t, qtd=90, a=1.0):
    rnd = random.Random(7)
    for i in range(qtd):
        x, y, r, f = rnd.random() * W, SY + rnd.random() * SH, 1 + rnd.random() * 3, rnd.random() * 6
        cr.set_source_rgba(1, 1, 1, a * (0.35 + 0.35 * math.sin(t * 2 + f))); cr.arc((x - t * 6 * r) % W, y, r, 0, 2 * math.pi); cr.fill()


def hexa(cr, x, y, r):
    for k in range(6):
        a = math.pi / 3 * k
        (cr.move_to if k == 0 else cr.line_to)(x + r * math.cos(a), y + r * math.sin(a))
    cr.close_path()


def c_espelho(cr, sc, lt, d, t):
    """As 18 peças hexagonais do espelho entram uma a uma e o brilho passa por cima."""
    estrelas(cr, t); R = 98; pos = []
    for q in range(-2, 3):
        for r in range(-2, 3):
            if abs(q + r) <= 2 and (q, r) != (0, 0):
                pos.append((1.5 * R * q, math.sqrt(3) * R * (r + q / 2)))
    pos.sort(key=lambda p: math.hypot(*p)); cy = CY - 130
    for i, (x, y) in enumerate(pos):
        p = mn.pop(lt, 0.06 * i)
        if p <= 0.01: continue
        br = max(0, 1 - abs((x + y) / 420 - ((lt * 0.9) % 3 - 1.2)) * 2.2)
        g = cairo.LinearGradient(CX + x - R, cy + y - R, CX + x + R, cy + y + R)
        g.add_color_stop_rgba(0, 1, 0.86 + 0.1 * br, 0.42 + 0.45 * br, 1); g.add_color_stop_rgba(1, 0.80 + 0.2 * br, 0.55 + 0.3 * br, 0.10 + 0.5 * br, 1)
        hexa(cr, CX + x, cy + y, (R - 5) * p); cr.set_source(g); cr.fill()
    titulo(cr, sc, lt)


def c_quadra(cr, sc, lt, d, t):
    """Quadra de tênis em perspectiva e, por cima, as 5 camadas do escudo."""
    estrelas(cr, t, 50, 0.6); cy = CY - 60
    def quad(pts): cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]; cr.close_path()
    a = mn.eo(lt / 0.5); P = lambda u, v: (CX + (u - 0.5) * (620 + 300 * v), cy + 40 + 300 * v)
    quad([P(0, 0), P(1, 0), P(1, 1), P(0, 1)]); cr.set_source_rgba(0.16, 0.45, 0.33, a); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.9 * a); cr.set_line_width(6)
    for l in ([(.05, .06), (.95, .06), (.95, .94), (.05, .94), (.05, .06)], [(.05, .19), (.95, .19)], [(.05, .81), (.95, .81)],
              [(.27, .19), (.27, .81)], [(.73, .19), (.73, .81)], [(.27, .5), (.73, .5)], [(.5, .0), (.5, 1)]):
        for i, p in enumerate(l): (cr.move_to if i == 0 else cr.line_to)(*P(*p))
        cr.stroke()
    for i in range(5):
        p = mn.eo((lt - 0.5 - i * 0.16) / 0.5)
        if p <= 0: continue
        y = cy - 90 - i * 44 - 500 * (1 - p) + 8 * math.sin(t * 2 + i); w = 440 - i * 14
        cr.move_to(CX - w, y); cr.line_to(CX - w * 0.45, y - 62); cr.line_to(CX + w * 0.45, y - 62); cr.line_to(CX + w, y)
        cr.line_to(CX + w * 0.45, y + 62); cr.line_to(CX - w * 0.45, y + 62); cr.close_path()
        c = 0.62 + 0.07 * i; cr.set_source_rgba(c, c * 0.93, c * 0.98, 0.96 * p); cr.fill_preserve()
        cr.set_source_rgba(0.25, 0.2, 0.3, 0.6); cr.set_line_width(3); cr.stroke()
    titulo(cr, sc, lt)


def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))


def c_olho(cr, sc, lt, d, t):
    """Olho da rena (desenho): a pupila abre e o reflexo do fundo vai de "de_cor" a "ate_cor" (0 = dourado, 1 = azul)."""
    k0, k1 = sc.get("de_cor", 0), sc.get("ate_cor", 0); ini, dur = sc.get("muda", 0.6), sc.get("dur", 1.2)
    k = k0 + (k1 - k0) * mn.eo((lt - ini) / dur); y = CY - 130; s = 1.0 if t < 1 else max(0.02, mn.pop(lt, 0.0, 0.4))
    claro = mix((1, .84, .32), (.32, .62, 1), k); escuro = mix((.72, .42, .05), (.03, .12, .48), k)
    g = cairo.RadialGradient(CX, y, 100, CX, y, 560); g.add_color_stop_rgba(0, *claro, 0.30); g.add_color_stop_rgba(1, *claro, 0)
    cr.set_source(g); cr.paint()
    cr.save(); cr.translate(CX, y); cr.scale(s, s)
    cr.move_to(-440, 20); cr.curve_to(-250, -330, 250, -330, 440, 20); cr.curve_to(250, 290, -250, 290, -440, 20); cr.close_path()
    cr.set_source_rgba(0.27, 0.19, 0.14, 1); cr.set_line_width(46); cr.stroke_preserve(); cr.set_source_rgba(0.13, 0.08, 0.06, 1); cr.fill_preserve(); cr.clip()
    cr.set_source_rgba(0.30, 0.19, 0.12, 1); cr.arc(0, 0, 262, 0, 2 * math.pi); cr.fill()
    for i in range(48):
        a = i * math.pi / 24; cr.set_source_rgba(0.45, 0.30, 0.18, 0.55); cr.set_line_width(4)
        cr.move_to(150 * math.cos(a), 150 * math.sin(a)); cr.line_to(250 * math.cos(a), 250 * math.sin(a)); cr.stroke()
    rp = 150 + 75 * k + 5 * math.sin(t * 2.4)
    g = cairo.RadialGradient(-30, -30, 10, 0, 0, rp); g.add_color_stop_rgba(0, *claro, 1); g.add_color_stop_rgba(0.6, *mix(claro, escuro, .55), 1); g.add_color_stop_rgba(1, *escuro, 1)
    cr.save(); cr.scale(1.12, 0.86); cr.arc(0, 0, rp, 0, 2 * math.pi); cr.restore(); cr.set_source(g); cr.fill()
    if sc.get("raios"):                                          # luz espalhando no fundo do olho
        for i in range(4):
            q = (lt * 0.45 + i / 4) % 1
            cr.save(); cr.scale(1.12, 0.86); cr.arc(0, 0, 12 + (rp - 12) * q, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(0.88, 0.95, 1, 0.8 * (1 - q)); cr.set_line_width(9); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.9); cr.arc(-88, -96, 30, 0, 2 * math.pi); cr.fill(); cr.set_source_rgba(1, 1, 1, 0.5); cr.arc(74, 70, 13, 0, 2 * math.pi); cr.fill()
    cr.restore()
    if sc.get("selo"): mn.tag(cr, sc["selo"], CX, SY + SH - 330, mn.pop(lt, 0.2))
    titulo(cr, sc, lt)


def c_artico(cr, sc, lt, d, t):
    """Noite polar: aurora, neve caindo e montanhas."""
    g = cairo.LinearGradient(0, SY, 0, SY + SH); g.add_color_stop_rgb(0, 0.02, 0.04, 0.13); g.add_color_stop_rgb(1, 0.09, 0.16, 0.33); cr.set_source(g); cr.paint()
    estrelas(cr, t * 0.2, 110)
    for j, col in enumerate([(0.25, 0.95, 0.62), (0.32, 0.75, 0.95)]):
        for i in range(54):
            x = i * 20.5; y = SY + 250 + j * 90 + 70 * math.sin(i * 0.16 + t * 0.8 + j * 2) + 24 * math.sin(i * 0.5 - t)
            g = cairo.LinearGradient(0, y - 190, 0, y + 40); g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(0.8, *col, 0.30); g.add_color_stop_rgba(1, *col, 0)
            cr.set_source(g); cr.rectangle(x, y - 190, 21, 230); cr.fill()
    for pts, c in (([0, 690, 190, 520, 330, 640, 540, 450, 760, 650, 900, 540, 1080, 700], 0.20), ([0, 800, 250, 700, 520, 790, 800, 690, 1080, 800], 0.86)):
        cr.move_to(0, SY + SH)
        for x, y in zip(pts[::2], pts[1::2]): cr.line_to(x, SY + y)
        cr.line_to(W, SY + SH); cr.close_path(); cr.set_source_rgb(c * 0.75, c * 0.85, c); cr.fill()
    rnd = random.Random(3)
    for i in range(80):
        x, y, r = rnd.random() * W, rnd.random() * SH, 2 + rnd.random() * 4
        cr.set_source_rgba(1, 1, 1, 0.75); cr.arc((x + 20 * math.sin(t + i)) % W, SY + (y + t * 34 * r) % SH, r, 0, 2 * math.pi); cr.fill()
    mn.shade(cr, 0.0, 0.8); titulo(cr, sc, lt)


mn.SCENES.update(espelho=c_espelho, quadra=c_quadra, olho=c_olho, artico=c_artico)
if __name__ == "__main__": mn.render(str(D / f"redes/videos/spec-{n}.json"), out)
