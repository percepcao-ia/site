"""Renderiza os vídeos de 24/12 com os tempos exatos da voz e 2 cenas desenhadas ("cadeado" e "cofre").
Uso (na raiz do repositório): python3 automacao/edicoes/2026-12-24/run.py 1|2 saida.mp4"""
import math, pathlib, random, sys
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1]))
import motion_noticia as mn, games2d

n, out = sys.argv[1], sys.argv[2]
real = [float(x) / 1.08 for x in (D / f"redes/videos/tempos-{n}.txt").read_text().split()]
mn.word_times = lambda script, audio, dur: games2d.word_times(script, audio, dur, real)


def lock(cr, x, y, s, col, scale=1.0, aberto=0.0):
    if scale <= 0.01: return
    cr.save(); cr.translate(x, y); cr.scale(s * scale, s * scale)
    cr.set_line_width(26); cr.set_source_rgba(*mn.C(col))
    cr.move_to(-62, 10); cr.line_to(-62, -60 - 30 * aberto); cr.arc(0, -60 - 30 * aberto, 62, math.pi, 0); cr.line_to(62, 10 - 60 * aberto); cr.stroke()
    mn.rrect(cr, -100, 0, 200, 160, 26); cr.fill()
    cr.set_source_rgba(0.12, 0.12, 0.12, 1); cr.arc(0, 66, 20, 0, 2 * math.pi); cr.fill(); cr.rectangle(-9, 70, 18, 46); cr.fill()
    cr.restore()


def c_cadeado(cr, sc, lt, d, t):
    """Cadeado de hoje; o segundo entra por cima no segundo "entra2"."""
    cinza, k = (205, 205, 205), sc.get("entra2", 1.2)
    p = mn.eo((lt - k) / 0.5); dx = 190 * p
    for i in range(3):
        r = 250 + 90 * i + 14 * math.sin(t * 2 + i)
        cr.set_source_rgba(*mn.C(mn.Y, 0.16 - 0.04 * i)); cr.set_line_width(5); cr.arc(mn.CX, mn.CY - 90, r, 0, 2 * math.pi); cr.stroke()
    lock(cr, mn.CX - dx, mn.CY - 130, 1.45, cinza, mn.pop(lt, 0.05))
    lock(cr, mn.CX + 190, mn.CY - 130 - 500 * (1 - p), 1.45, mn.Y, mn.pop(lt, k))
    mn.text(cr, "HOJE", 42, mn.CX - dx, mn.CY + 160, color=cinza, scale=mn.pop(lt, 0.3))
    mn.text(cr, "NOVO", 42, mn.CX + 190, mn.CY + 160, color=mn.Y, scale=mn.pop(lt, k + 0.3))
    mn.text(cr, sc["titulo"].upper(), 72, mn.CX, mn.SY + mn.SH - 200, maxw=mn.W - 140, scale=mn.pop(lt, 0.4), hl=sc.get("destaque", ()))


def c_cofre(cr, sc, lt, d, t):
    """Mensagem embaralhada: letras trocando sem parar dentro do balão."""
    rnd = random.Random(int(t * 9)); letras = "AX7K#Q9ZR4%WM2&TJ8"
    p = mn.eo(lt / 0.4); x, y, w, h = 110, mn.SY + 210, mn.W - 220, 430
    cr.set_source_rgba(*mn.C((60, 60, 60), p)); mn.rrect(cr, x, y, w, h, 44); cr.fill()
    cr.move_to(x + 90, y + h - 4); cr.line_to(x + 60, y + h + 70); cr.line_to(x + 190, y + h - 4); cr.fill()
    for l in range(3):
        s = "".join(rnd.choice(letras) for _ in range(11 if l < 2 else 7))
        cr.select_font_face("DejaVu Sans Mono"); cr.set_font_size(84); cr.set_source_rgba(*mn.C(mn.Y if l == 1 else mn.T, p * 0.95))
        cr.move_to(x + 85, y + 125 + l * 120); cr.show_text(s)
    lock(cr, x + w - 60, y + h - 40, 0.85, mn.Y, mn.pop(lt, 0.35))
    mn.text(cr, sc["titulo"].upper(), 68, mn.CX, mn.SY + mn.SH - 220, maxw=mn.W - 140, scale=mn.pop(lt, 0.4), hl=sc.get("destaque", ()))


mn.SCENES.update(cadeado=c_cadeado, cofre=c_cofre)
mn.render(str(D / f"redes/videos/spec-{n}.json"), out)
