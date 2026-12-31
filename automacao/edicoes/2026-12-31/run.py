"""Vídeos de 31/12, com os tempos exatos da voz (já no ritmo final) e 4 cenas desenhadas:
boleto (guia com valor subindo), valores (cartões que entram com a fala), vencimentos (duas guias) e ondas (contador de 7).
Uso (na raiz do repositório): python3 automacao/edicoes/2026-12-31/run.py 1|2 saida.mp4"""
import math, pathlib, sys
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1]))
import motion_noticia as mn, games2d
n, out = sys.argv[1], sys.argv[2]
real = [float(x) for x in (D / f"redes/videos/tempos-{n}.txt").read_text().split()]
W_ = []
def wt(script, audio, dur):
    c, w = games2d.word_times(script, audio, dur, real); W_[:] = w; return c, w
mn.word_times = wt
C, CX, CY, SY, SH, W = mn.C, mn.CX, mn.CY, mn.SY, mn.SH, mn.W
ESC = (30, 30, 30)

def guia(cr, x, y, w, h, topo, valor, rodape, k, cor=mn.T, rot=0):
    """Papel de boleto com código de barras."""
    if k <= .01: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(k, k)
    cr.set_source_rgba(0, 0, 0, .35); mn.rrect(cr, -w / 2 + 10, -h / 2 + 14, w, h, 22); cr.fill()
    cr.set_source_rgba(*C((245, 243, 236))); mn.rrect(cr, -w / 2, -h / 2, w, h, 22); cr.fill()
    cr.set_source_rgba(*C(cor)); mn.rrect(cr, -w / 2, -h / 2, w, 92, 22); cr.fill(); cr.rectangle(-w / 2, -h / 2 + 50, w, 42); cr.fill()
    mn.text(cr, topo, 40, 0, -h / 2 + 50, color=ESC)
    mn.text(cr, valor, int(w / 5.6), 0, -20, color=ESC)
    mn.text(cr, rodape, 38, 0, h / 2 - 165, weight="Bold", color=(70, 70, 70), maxw=w - 60)
    cr.set_source_rgba(*C(ESC)); bx = -w / 2 + 40; i = 0
    while bx < w / 2 - 44:
        b = (4, 9, 3, 6, 12, 5)[i % 6]; cr.rectangle(bx, h / 2 - 100, b, 66); cr.fill(); bx += b + (6, 4, 8, 5)[i % 4]; i += 1
    cr.restore()

def tit(cr, sc, lt, y=SY + SH - 130):
    mn.text(cr, sc["titulo"].upper(), 68, CX, y, maxw=W - 140, scale=mn.pop(lt, .3), hl=sc.get("destaque", ()))

def c_boleto(cr, sc, lt, d, t):
    p = mn.eo((lt - .9) / 1.6)
    guia(cr, CX, CY - 110 + 10 * math.sin(t * 2), 760, 560, "DAS · MEI", "2027", "Contribuição mensal", mn.pop(lt, .05), mn.Y, -.03 + .02 * math.sin(t * 1.5))
    if p > 0:
        x, y = CX + 330, CY + 60 - 260 * p; s = 70
        cr.set_source_rgba(0, 0, 0, .3 * p); cr.arc(x + 6, y + 8, 100, 0, 7); cr.fill()
        cr.set_source_rgba(*C(mn.Y, p)); cr.arc(x, y, 100, 0, 7); cr.fill()
        cr.set_source_rgba(*C(ESC, p)); cr.move_to(x, y - s); cr.line_to(x + s * .8, y); cr.line_to(x + 26, y); cr.line_to(x + 26, y + s * .8); cr.line_to(x - 26, y + s * .8); cr.line_to(x - 26, y); cr.line_to(x - s * .8, y); cr.close_path(); cr.fill()
    tit(cr, sc, lt)

def c_valores(cr, sc, lt, d, t):
    mn.text(cr, sc["titulo"].upper(), 74, CX, SY + 130, color=mn.Y, scale=mn.pop(lt, .05))
    t0 = t - lt
    for i, (nome, val, fala) in enumerate(sc["itens"]):
        a = mn.eo((t - mn.find(W_, fala, t0) + .1) / .35); y = SY + 340 + i * 255
        if a <= 0: continue
        cr.save(); cr.translate(-120 * (1 - a), 0)
        cr.set_source_rgba(*C((60, 60, 60), .9 * a)); mn.rrect(cr, 80, y - 108, W - 160, 216, 28); cr.fill()
        cr.set_source_rgba(*C(mn.Y, a)); mn.rrect(cr, 80, y - 108, 16, 216, 8); cr.fill()
        mn.text(cr, nome, 48, CX, y - 54, weight="Bold", alpha=a); mn.text(cr, val, 98, CX, y + 40, color=mn.Y, alpha=a); cr.restore()

def c_vencimentos(cr, sc, lt, d, t):
    k2 = mn.find(W_, sc["segundo"], t - lt) - (t - lt)
    guia(cr, CX - 240, CY - 90, 430, 560, "JANEIRO", "Antigo", "Ainda com o valor de 2026", mn.pop(lt, .2), (190, 190, 190), -.03)
    guia(cr, CX + 240, CY - 90, 430, 560, "22 DE FEV.", "Novo", "Já com o valor de 2027", mn.pop(lt, k2), mn.Y, .03)
    tit(cr, sc, lt)

def c_ondas(cr, sc, lt, d, t):
    """Sete ondas: o contador sobe e a pessoa pula cada onda."""
    q = min(max(lt - .25, 0) / max((d - .9) / 7, .1), 6.999); num = int(q) + 1; f = q - int(q)
    base = CY + 130
    for j, (col, amp, vel, dy) in enumerate((((70, 70, 70), 26, 1.4, 0), ((110, 110, 110), 30, 2.0, 60), ((235, 235, 235), 22, 2.8, 125))):
        cr.set_source_rgba(*C(col, .95)); cr.move_to(0, SY + SH)
        for x in range(0, W + 20, 20): cr.line_to(x, base + dy + amp * math.sin(x / 85 + t * vel + j))
        cr.line_to(W, SY + SH); cr.close_path(); cr.fill()
        if j == 1:
            y = base - 40 - 190 * math.sin(math.pi * f) * (1 if lt < d - .6 else 0); s = 1 if f < .5 else -1
            cr.set_source_rgba(*C(mn.T)); cr.set_line_width(30); cr.set_line_cap(1)
            cr.arc(CX, y - 225, 40, 0, 7); cr.fill()
            cr.move_to(CX, y - 165); cr.line_to(CX, y - 55); cr.stroke()
            cr.move_to(CX, y - 150); cr.line_to(CX - 80, y - 215); cr.stroke(); cr.move_to(CX, y - 150); cr.line_to(CX + 80, y - 215); cr.stroke()
            cr.move_to(CX, y - 55); cr.line_to(CX - 42, y + 35); cr.stroke(); cr.move_to(CX, y - 55); cr.line_to(CX + 42, y + 35); cr.stroke()
    cr.set_source_rgba(*C(mn.BG)); cr.rectangle(0, SY + SH - 260, W, 260); cr.fill()
    for i in range(7):
        x = CX + (i - 3) * 125; on = i < num
        cr.set_source_rgba(*C(mn.Y if on else (75, 75, 75))); cr.arc(x, SY + 110, 46 if not (i == num - 1) else 46 + 10 * (1 - f), 0, 7); cr.fill()
        mn.text(cr, str(i + 1), 50, x, SY + 112, color=ESC if on else (150, 150, 150))
    tit(cr, sc, lt)

mn.SCENES.update(boleto=c_boleto, valores=c_valores, vencimentos=c_vencimentos, ondas=c_ondas)
mn.render(str(D / f"redes/videos/spec-{n}.json"), out)
