"""Vídeos de 26/12: sensação térmica (1) e panda branco (2), com os tempos exatos da voz.
Cenas desenhadas: "termo" (termômetro 32 que sobe para 40), "suor" (gota evapora e leva o calor; umido=1 = não evapora),
"duplo" (ar seco x ar úmido) e "mata" (panda comum some na sombra; o branco aparece). "clipe" = vídeo já em 1080x1100.
Uso (na raiz do repositório): python3 automacao/edicoes/2026-12-26/run.py 1|2 saida.mp4"""
import math, pathlib, random, sys
import cairo
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1]))
import motion_noticia as mn, games2d

n, out = sys.argv[1], sys.argv[2]
real = [float(x) for x in (D / f"redes/videos/tempos-{n}.txt").read_text().split()]
mn.word_times = lambda script, audio, dur: games2d.word_times(script, audio, dur, real)
CX, SY, SH, W = mn.CX, mn.SY, mn.SH, mn.W
FRIO, QUENTE, AGUA = (.35, .72, 1), (1, .42, .16), (.45, .80, 1)
mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))


def lin(cr, y0, y1, a, b):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b)
    cr.set_source(g); cr.rectangle(0, y0, W, y1 - y0 + 1); cr.fill()


def glow(cr, x, y, r, c, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *c, a); g.add_color_stop_rgba(1, *c, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 7); cr.fill()


def titulo(cr, sc, lt, cred=None):
    g = cairo.LinearGradient(0, SY + SH - 420, 0, SY + SH)
    for p, a in ((0, 0), (.45, .82), (1, .96)): g.add_color_stop_rgba(p, .09, .09, .10, a)
    cr.set_source(g); cr.rectangle(0, SY + SH - 420, W, 420); cr.fill(); ab = sc.get("abre")
    mn.tag(cr, sc.get("chapeu", ""), CX, SY + SH - 285, 1 if ab else mn.pop(lt, .1))
    mn.text(cr, sc.get("titulo", ""), 72 if ab else 62, CX, SY + SH - 160, maxw=W - 120, hl=sc.get("destaque", ()), scale=1 if ab else mn.pop(lt, .25))
    mn.credit(cr, cred if cred is not None else "Ilustração: Percepção I.A")


def termometro(cr, x, y, h, v, larg=1.0, vmin=20, vmax=45):
    """Termômetro com o bulbo embaixo; v em graus."""
    k = (v - vmin) / (vmax - vmin); c = mix((1, .72, .25), (1, .25, .15), mn.cl((v - 30) / 10)); lw = 62 * larg; r = 72 * larg
    glow(cr, x, y + h, r * 3.2, c, .45)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgba(1, 1, 1, .92); cr.set_line_width(lw + 22); cr.move_to(x, y); cr.line_to(x, y + h); cr.stroke(); cr.arc(x, y + h, r + 12, 0, 7); cr.fill()
    cr.set_source_rgb(.17, .18, .22); cr.set_line_width(lw); cr.move_to(x, y); cr.line_to(x, y + h); cr.stroke()
    cr.set_source_rgb(*c); cr.arc(x, y + h, r, 0, 7); cr.fill(); cr.set_line_width(lw - 18); cr.move_to(x, y + h); cr.line_to(x, y + h - (h - 10) * k); cr.stroke()
    cr.set_source_rgba(1, 1, 1, .75); cr.set_line_width(5)
    for i in range(6): yy = y + h - (h - 10) * i / 5 * .98 - 8; cr.move_to(x + lw / 2 + 22, yy); cr.line_to(x + lw / 2 + (54 if i % 2 else 40), yy); cr.stroke()


def sol(cr, x, y, r, t):
    glow(cr, x, y, r * 3, (1, .8, .3), .5); cr.set_source_rgb(1, .80, .25); cr.arc(x, y, r, 0, 7); cr.fill(); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(12):
        a = i * math.pi / 6 + t * .35; q = r * (1.55 + .08 * math.sin(t * 4 + i)); cr.move_to(x + r * 1.25 * math.cos(a), y + r * 1.25 * math.sin(a)); cr.line_to(x + q * math.cos(a), y + q * math.sin(a)); cr.stroke()


def c_termo(cr, sc, lt, d, t):
    k = mn.eo((lt - sc.get("sobe", 2.4)) / .9); v = 32 + 8 * k
    lin(cr, SY, SY + SH, mix((.98, .62, .22), (.80, .16, .08), k), mix((.80, .30, .12), (.42, .05, .06), k)); sol(cr, 985, SY + 85, 52, t)
    tr = 5 * math.sin(t * 40) * k * mn.cl(1 - (lt - sc.get("sobe", 2.4) - .9) / .5)
    termometro(cr, 300 + tr, SY + 110, 500, v)
    mn.text(cr, "TERMÔMETRO", 42, 690, SY + 210, weight="Bold", alpha=1 - .45 * k); mn.text(cr, "32°", 190 - int(70 * k) // 10 * 10, 690, SY + 330, alpha=1 - .45 * k)
    if k > 0: mn.text(cr, "PARECE", 46, 690, SY + 470, weight="Bold", color=mn.Y, scale=mn.pop(lt, sc.get("sobe", 2.4))); mn.text(cr, f"{v:.0f}°", 230, 690, SY + 610, color=mn.Y, scale=mn.pop(lt, sc.get("sobe", 2.4)))
    titulo(cr, sc, lt)


def gota(cr, x, y, r, a=1.0):
    cr.move_to(x, y - r * 1.7); cr.curve_to(x + r * .5, y - r * .8, x + r, y - r * .3, x + r, y + r * .15); cr.arc(x, y + r * .15, r, 0, math.pi); cr.curve_to(x - r, y - r * .3, x - r * .5, y - r * .8, x, y - r * 1.7)
    cr.set_source_rgba(*AGUA, .92 * a); cr.fill(); cr.set_source_rgba(1, 1, 1, .8 * a); cr.arc(x - r * .35, y, r * .2, 0, 7); cr.fill()


def c_suor(cr, sc, lt, d, t):
    um = sc.get("umido"); q = mn.eo(lt / 1.4) if um else 0; py = SY + 560
    lin(cr, SY, SY + SH, mix((.10, .20, .34), (.16, .30, .40), q), mix((.22, .34, .50), (.28, .44, .52), q))
    rnd = random.Random(5)
    for i in range(130 if um else 10):                                          # umidade no ar
        x, y, r = rnd.random() * W, rnd.random() * 500, 7 + rnd.random() * 9; cr.set_source_rgba(*AGUA, (.55 * mn.cl(q * 1.6 - i / 130 * .6)) if um else .3)
        cr.arc(x + 14 * math.sin(t * 1.3 + i), SY + 20 + y + 10 * math.cos(t + i * 2), r, 0, 7); cr.fill()
    g = cairo.LinearGradient(0, py, 0, py + 330); g.add_color_stop_rgb(0, .86, .58, .42); g.add_color_stop_rgb(.25, *mix((.80, .46, .34), (.92, .34, .22), q)); g.add_color_stop_rgb(1, *mix((.62, .30, .26), (.80, .16, .10), q))
    cr.set_source(g); cr.move_to(0, py); [cr.line_to(x, py + 9 * math.sin(x / 70)) for x in range(0, W + 20, 20)]; cr.line_to(W, SY + SH); cr.line_to(0, SY + SH); cr.fill()
    mn.text(cr, "PELE", 34, 90, py + 62, weight="Bold", alpha=.85); mn.text(cr, "AR ÚMIDO" if um else "AR", 34, 125 if um else 70, SY + 50, weight="Bold", alpha=.9)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(6):
        x = 130 + i * 165
        if um:                                                                  # escorre e o calor bate e volta
            u = (t * .22 + i * .37) % 1; gota(cr, x + 60 * u, py - 14 + 34 * u, 30 + 5 * math.sin(t * 2 + i))
            v = .5 + .5 * math.sin(t * 5 + i); cr.set_source_rgba(1, .85, .35, .85); cr.set_line_width(13); y1 = py + 190; y2 = py + 100 - 24 * v
            cr.move_to(x, y1); cr.line_to(x, y2); cr.stroke(); cr.move_to(x - 24, y2 + 26); cr.line_to(x, y2); cr.line_to(x + 24, y2 + 26); cr.stroke()
        else:                                                                   # a gota encolhe, vira vapor e leva o calor
            u = (t * .42 + i * .29) % 1; r = 36 * (1 - .85 * u); gota(cr, x, py - 10, r)
            for j in range(4):
                w = (u * 1.1 + j * .22) % 1; al = math.sin(math.pi * w) * (.35 + .65 * u); yy = py - 60 - 420 * w; xx = x + 22 * math.sin(w * 9 + i + j)
                cr.set_source_rgba(*mix(QUENTE, (1, .85, .5), w), al); cr.set_line_width(10); cr.move_to(xx, yy + 42); cr.curve_to(xx + 22, yy + 26, xx - 22, yy + 14, xx, yy); cr.stroke()
                if j == 0: cr.move_to(xx - 16, yy + 16); cr.line_to(xx, yy - 4); cr.line_to(xx + 16, yy + 16); cr.stroke()
    titulo(cr, sc, lt)


def c_duplo(cr, sc, lt, d, t):
    t2 = sc.get("t2", 4.5); k1 = mn.eo((lt - sc.get("t1", 2.6)) / .7); k2 = mn.eo((lt - sc.get("t3", 7)) / .9)
    cr.set_source_rgb(.52, .33, .16); cr.rectangle(0, SY, CX, SH); cr.fill(); cr.set_source_rgb(.10, .30, .42); cr.rectangle(CX, SY, CX, SH); cr.fill()
    rnd = random.Random(2)
    for i in range(60):
        x, y = CX + rnd.random() * CX, SY + rnd.random() * SH; cr.set_source_rgba(*AGUA, .35); cr.arc(x + 9 * math.sin(t + i), y + 9 * math.cos(t * 1.2 + i), 5 + rnd.random() * 8, 0, 7); cr.fill()
    for x, nome, v, on, p in ((CX / 2, "AR SECO", 32 - k1, True, k1), (CX * 1.5, "70% DE UMIDADE", 32 + 8 * k2, lt > t2, k2)):
        a = 1 if on else .35; mn.text(cr, nome, 46, x, SY + 70, color=mn.Y, alpha=a); termometro(cr, x - 130, SY + 170, 430, v, .8)
        mn.text(cr, "32°", 84, x + 110, SY + 250, alpha=a * (1 - .4 * p)); 
        if p > 0: mn.text(cr, "PARECE", 34, x + 110, SY + 380, weight="Bold", alpha=p); mn.text(cr, f"{v:.0f}°", 150, x + 110, SY + 480, color=mn.Y if x > CX else mn.T, scale=mn.pop(lt, sc.get("t3", 7) if x > CX else sc.get("t1", 2.6)))
    cr.set_source_rgba(1, 1, 1, .8); cr.rectangle(CX - 3, SY, 6, SH - 330); cr.fill(); titulo(cr, sc, lt)


def panda(cr, x, y, s, branco):
    """Panda sentado, desenho próprio; branco 0 = manchas pretas, 1 = todo claro."""
    P = mix((.04, .06, .05), (.95, .92, .84), branco); B = (.95, .94, .90); cr.save(); cr.translate(x, y); cr.scale(s, s)
    def el(cx, cy, rx, ry, c, rot=0): cr.save(); cr.translate(cx, cy); cr.rotate(rot); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.set_source_rgb(*c); cr.fill()
    el(-88, -205, 40, 40, P); el(88, -205, 40, 40, P); el(0, 60, 150, 165, B); el(0, -20, 150, 62, P); el(-128, 50, 44, 100, P, .35); el(128, 50, 44, 100, P, -.35)
    el(-82, 195, 64, 50, P); el(82, 195, 64, 50, P); el(0, -120, 128, 108, B); el(-52, -118, 30, 38, P, .5); el(52, -118, 30, 38, P, -.5)
    O = mix((1, 1, 1), (.86, .42, .46), branco); el(-48, -118, 11, 11, O); el(48, -118, 11, 11, O); el(0, -78, 20, 13, mix((.05, .05, .05), (.88, .55, .56), branco)); cr.restore()


def c_mata(cr, sc, lt, d, t):
    t2 = sc.get("t2", 3.2); k = mn.eo((lt - t2) / .7); lin(cr, SY, SY + SH, (.05, .15, .10), (.03, .08, .06)); rnd = random.Random(9)
    for i in range(16):                                                         # bambus ao fundo
        x = i * 72 + rnd.random() * 30; g = .16 + .16 * rnd.random(); cr.set_source_rgb(g * .5, g, g * .55); cr.rectangle(x + 5 * math.sin(t + i), SY, 22, SH); cr.fill()
        for j in range(9): cr.set_source_rgba(0, 0, 0, .35); cr.rectangle(x + 5 * math.sin(t + i), SY + j * 125 + rnd.random() * 30, 22, 5); cr.fill()
    glow(cr, CX, SY + 400, 420, (.95, .95, .7), .05 + .30 * k); panda(cr, CX, SY + 430, 1.25 + .03 * math.sin(t * 2), k)
    cr.set_source_rgba(.02, .07, .05, .74 * (1 - .92 * k)); cr.rectangle(0, SY, W, SH); cr.fill()
    for i in range(22):                                                         # folhas na frente
        x, y, a = rnd.random() * W, SY + 480 + rnd.random() * 300, rnd.random() * 3; cr.save(); cr.translate(x, y); cr.rotate(a + .08 * math.sin(t * 1.5 + i)); cr.scale(92, 15); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.set_source_rgba(.10, .30 + .1 * rnd.random(), .15, .95); cr.fill()
    if k > .5: sc = dict(sc, titulo=sc["titulo2"], destaque=sc.get("destaque2", ()))
    titulo(cr, sc, lt if k <= .5 else lt - t2)


def c_clipe(cr, sc, lt, d, t):
    s, _, _ = mn.img(sc["_clip"].frame(lt * sc.get("vel", 1) + sc.get("ini", 0)), 1200); z = 1 + .05 * mn.cl(lt / d)
    cr.save(); cr.translate(CX, SY); cr.scale(z, z); cr.translate(-CX, 0); cr.set_source_surface(s, 0, 0); cr.paint(); cr.restore(); mn._img.clear(); titulo(cr, sc, lt, sc.get("credito", ""))


def c_fotos(cr, sc, lt, d, t):
    F = sc["fotos"]; seg = d / len(F); i = min(int(lt / seg), len(F) - 1); u = lt - i * seg; mn.kb(F[i]["arquivo"], cr, u, seg, i)
    if i and u < .25: mn.kb(F[i - 1]["arquivo"], cr, seg + u, seg, i - 1, alpha=1 - u / .25)
    if F[i].get("ano"): mn.tag(cr, F[i]["ano"], 140, SY + 70, mn.pop(u, 0, .25))
    titulo(cr, sc, lt, F[i].get("credito", ""))


mn.SCENES.update(termo=c_termo, suor=c_suor, duplo=c_duplo, mata=c_mata, video=c_clipe, foto=c_fotos)
if __name__ == "__main__": mn.render(str(D / f"redes/videos/spec-{n}.json"), out)
