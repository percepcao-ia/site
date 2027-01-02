"""Ilustrações próprias das matérias 4 (2027 primo) e 5 (celular na água). Uso: python3 imagens.py pasta_saida"""
import sys, math, random, pathlib
D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D.parents[1]))
import cairo, motion_noticia as mn
out = sys.argv[1]; W, H = 1536, 1024
def base(a, b):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(s); g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b); cr.set_source(g); cr.paint(); return s, cr
def prm(n): return n > 1 and all(n % i for i in range(2, int(n ** .5) + 1))
s, cr = base((.17, .17, .17), (.08, .08, .08)); n = 1979   # tabela de números em que os primos acendem
for l in range(8):
    for c in range(12):
        x, y = 64 + c * 128, 64 + l * 128; p = prm(n)
        if not (2 <= l <= 5 and 2 <= c <= 9): mn.text(cr, str(n), 40, x, y, weight="Bold", color=mn.Y if p else (95, 95, 95))
        n += 1
g = cairo.RadialGradient(W / 2, H / 2, 0, W / 2, H / 2, 640); g.add_color_stop_rgba(0, 1, .78, .17, .22); g.add_color_stop_rgba(1, 1, .78, .17, 0); cr.set_source(g); cr.paint()
mn.text(cr, "2027", 340, W / 2, H / 2 - 20, color=mn.Y); mn.text(cr, "SÓ DIVIDE POR 1 E POR 2027", 44, W / 2, H / 2 + 185, weight="Bold"); s.write_to_png(out + "/a4.png")
s, cr = base((.05, .34, .42), (.02, .12, .20)); r = random.Random(3)
for i in range(5):
    cr.set_source_rgba(1, 1, 1, .05); x = 150 + i * 300; cr.move_to(x, 0); cr.line_to(x + 110, 0); cr.line_to(x - 120, H); cr.line_to(x - 380, H); cr.fill()
for i in range(70):
    x, y, q = r.random() * W, r.random() * H, 6 + 22 * r.random(); cr.set_source_rgba(.8, .97, 1, .45); cr.set_line_width(3); cr.arc(x, y, q, 0, 7); cr.stroke(); cr.arc(x - q * .3, y - q * .3, q * .18, 0, 7); cr.fill()
cr.save(); cr.translate(W / 2, H / 2 + 10); cr.rotate(-.24); cr.set_source_rgb(.08, .08, .09); mn.rrect(cr, -205, -400, 410, 800, 58); cr.fill_preserve(); cr.set_source_rgb(.62, .66, .70); cr.set_line_width(9); cr.stroke()
g = cairo.LinearGradient(0, -370, 0, 370); g.add_color_stop_rgb(0, .22, .22, .24); g.add_color_stop_rgb(1, .13, .13, .14); cr.set_source(g); mn.rrect(cr, -180, -374, 360, 748, 40); cr.fill()
cr.set_source_rgb(.05, .05, .05); mn.rrect(cr, -55, -355, 110, 28, 14); cr.fill()
cr.set_source_rgb(1, .78, .17); cr.move_to(0, -210); cr.curve_to(30, -130, 95, -85, 95, -15); cr.arc(0, -15, 95, 0, math.pi); cr.curve_to(-95, -85, -30, -130, 0, -210); cr.fill()
mn.text(cr, "!", 120, 0, -8, color=(25, 25, 25)); mn.text(cr, "ENTROU ÁGUA", 42, 0, 160); mn.text(cr, "E agora?", 38, 0, 225, weight="Bold", color=(190, 190, 190)); cr.restore(); s.write_to_png(out + "/a5.png")
