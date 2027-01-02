"""Vídeos de 02/01/2027: periélio (1) e elefante-marinho (2), com os tempos exatos da voz.
Cenas desenhadas: "orbita" (elipse com o Sol fora do centro; modos perto, duas e rapido), "relogio" (ponteiros até 23h33), "inclina" (Terra inclinada e raios de luz),
"mergulho" (descida com medidor até o recorde) e "cristos" (estátuas empilhadas ao lado da profundidade).
Uso (na raiz do repositório): python3 automacao/edicoes/2027-01-02/run.py 1|2 saida.mp4"""
import json, math, pathlib, random, sys
import cairo
D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1]))
import motion_noticia as mn, games2d
n, out = sys.argv[1], sys.argv[2]
real = [float(x) for x in (D / f"redes/videos/tempos-{n}.txt").read_text().split()]
mn.word_times = lambda script, audio, dur: games2d.word_times(script, audio, dur, real)
CX, SY, SH, W = mn.CX, mn.SY, mn.SH, mn.W
mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))
VM, VD, AM, AZ = (1, .22, .18), (.25, .95, .38), (1, .80, .22), (.25, .50, 1)

def glow(cr, x, y, r, c, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *c, a); g.add_color_stop_rgba(1, *c, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 7); cr.fill()

def noite(cr, t, a=(.03, .03, .09), b=(.10, .08, .17)):
    g = cairo.LinearGradient(0, SY, 0, SY + SH); g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b); cr.set_source(g); cr.rectangle(0, SY, W, SH); cr.fill()
    r = random.Random(4)
    for i in range(70): cr.set_source_rgba(1, 1, 1, .25 + .3 * abs(math.sin(t * 1.5 + i))); cr.arc(r.random() * W, SY + r.random() * SH, 1 + 2 * r.random(), 0, 7); cr.fill()

def titulo(cr, sc, lt, cred="Ilustração: Percepção I.A"):
    g = cairo.LinearGradient(0, SY + SH - 420, 0, SY + SH)
    for p, a in ((0, 0), (.45, .82), (1, .96)): g.add_color_stop_rgba(p, .09, .09, .10, a)
    cr.set_source(g); cr.rectangle(0, SY + SH - 420, W, 420); cr.fill(); ab = sc.get("abre")
    mn.tag(cr, sc.get("chapeu", ""), CX, SY + SH - 285, 1 if ab else mn.pop(lt, .1))
    mn.text(cr, sc.get("titulo", ""), 72 if ab else 62, CX, SY + SH - 160, maxw=W - 120, hl=sc.get("destaque", ()), scale=1 if ab else mn.pop(lt, .25))
    mn.credit(cr, cred)

def terra(cr, x, y, r, luz=None):
    """Globo simples; `luz` = ângulo de onde vem o Sol (escurece o outro lado)."""
    cr.save(); cr.arc(x, y, r, 0, 7); cr.clip(); cr.set_source_rgb(.13, .42, .78); cr.paint(); cr.set_source_rgb(.30, .66, .34)
    for dx, dy, a, b in ((-.35, -.35, .42, .30), (-.10, .32, .26, .42), (.50, -.10, .28, .46), (.45, .62, .22, .14)): cr.save(); cr.translate(x + dx * r, y + dy * r); cr.scale(a * r, b * r); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.fill()
    cr.set_source_rgba(1, 1, 1, .9); cr.rectangle(x - r, y - r, 2 * r, r * .13); cr.fill(); cr.rectangle(x - r, y + r * .87, 2 * r, r * .13); cr.fill()
    if luz is not None:
        g = cairo.LinearGradient(x + r * math.cos(luz), y + r * math.sin(luz), x - r * math.cos(luz), y - r * math.sin(luz))
        for p, q in ((0, 0), (.48, .05), (.62, .62), (1, .78)): g.add_color_stop_rgba(p, 0, 0, .05, q)
        cr.set_source(g); cr.paint()
    cr.restore()

def sol(cr, x, y, r, t):
    glow(cr, x, y, r * (2.6 + .15 * math.sin(t * 3)), (1, .62, .12), .75); g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgb(0, 1, .95, .62); g.add_color_stop_rgb(.7, 1, .78, .17); g.add_color_stop_rgb(1, 1, .52, .08); cr.set_source(g); cr.arc(x, y, r, 0, 7); cr.fill()

def c_orbita(cr, sc, lt, d, t):
    """Elipse exagerada. Terra à direita = perto do Sol (periélio); à esquerda = longe."""
    noite(cr, t); ox, oy, A, B = CX, SY + 370, 430, 225; ex = .42; sx = ox + A * ex; m = sc.get("modo", "volta")
    cr.save(); cr.translate(ox, oy); cr.scale(A, B); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.set_source_rgba(1, 1, 1, .45); cr.set_line_width(4); cr.set_dash([16, 12]); cr.stroke(); cr.set_dash([])
    sol(cr, sx, oy, 62, t)
    def pos(M):                      # lei de Kepler: anda mais rápido perto do Sol
        e = M
        for _ in range(12): e = M + ex * math.sin(e)
        return ox + A * math.cos(e), oy - B * math.sin(e)
    if m == "perto": M = -1.9 + 1.9 * mn.eo(lt / max(.8, min(d * .75, 2.2)))
    elif m == "duas": M = 0 if lt < sc["t2"] else math.pi * mn.eo((lt - sc["t2"]) / 1.1)
    else: M = -math.pi + lt * 1.9
    x, y = pos(M)
    if m in ("volta", "rapido"):
        for j in range(14): a, b = pos(M - j * .07); cr.set_source_rgba(1, .78, .17, .5 * (1 - j / 14)); cr.arc(a, b, 15 * (1 - j / 16), 0, 7); cr.fill()
    if m == "duas":
        cr.set_source_rgb(1, .78, .17); cr.set_line_width(7); cr.move_to(sx, oy); cr.line_to(x, y); cr.stroke(); k2 = mn.eo((lt - sc["t2"] - .6) / .4)
        mn.text(cr, "HOJE", 40, ox + A - 70, oy - 290, color=mn.Y, scale=mn.pop(lt, .1)); mn.text(cr, "147 milhões de km", 36, ox + A - 110, oy - 242, scale=mn.pop(lt, .25))
        if k2 > 0: mn.text(cr, "JULHO", 40, ox - A + 90, oy + 245, color=mn.Y, scale=k2); mn.text(cr, "152 milhões de km", 36, ox - A + 130, oy + 295, scale=k2)
    if m == "volta": mn.text(cr, "LADO MAIS PERTO", 32, ox + A - 110, oy - 245, color=mn.Y, scale=mn.pop(lt, sc.get("tp", 1))); mn.text(cr, "LADO MAIS LONGE", 32, ox - A + 130, oy + 250, scale=mn.pop(lt, sc.get("tl", 2)))
    if m == "perto": glow(cr, ox + A, oy, 110 + 20 * math.sin(t * 6), (1, .78, .17), .7 * mn.cl((lt - 1.4) / .5))
    if m == "rapido": mn.text(cr, "MAIS RÁPIDA", 36, ox + A - 110, oy - 245, color=mn.Y, scale=mn.pop(lt, .4)); mn.text(cr, "MAIS DEVAGAR", 36, ox - A + 130, oy + 250, scale=mn.pop(lt, .8))
    terra(cr, x, y, 38, math.atan2(oy - y, sx - x)); mn.text(cr, "Fora de escala", 22, 130, SY + 30, weight="SemiBold", color=(190, 190, 190)); titulo(cr, sc, lt)

def c_inclina(cr, sc, lt, d, t):
    noite(cr, t); ox, oy, r = 690, SY + 370, 215; sol(cr, -40, oy, 190, t); inc = .41 * mn.eo(lt / 1.2)   # dezembro/janeiro: o sul aponta para o Sol
    cr.set_line_width(7)
    for j in range(7):
        y = oy - 180 + j * 60; x1 = ox - math.sqrt(max(0, r * r - (y - oy) ** 2)) - 14; cr.set_source_rgba(1, .78, .17, .75); cr.set_dash([34, 20], -t * 130); cr.move_to(190, y); cr.line_to(x1, y); cr.stroke()
    cr.set_dash([]); cr.save(); cr.translate(ox, oy); cr.rotate(inc); cr.set_source_rgb(1, 1, 1); cr.set_line_width(7); cr.move_to(0, -r - 65); cr.line_to(0, r + 65); cr.stroke(); terra(cr, 0, 0, r)
    k = mn.cl((lt - 1.0) / .5); cr.save(); cr.arc(0, 0, r, 0, math.pi); cr.close_path(); cr.set_source_rgba(1, .78, .17, .34 * k * (.8 + .2 * math.sin(t * 5))); cr.fill(); cr.restore()
    cr.set_source_rgb(1, .78, .17); cr.set_line_width(6); cr.move_to(-r, 0); cr.line_to(r, 0); cr.stroke(); cr.restore()
    cr.save(); cr.arc(ox, oy, r, 0, 7); cr.clip(); g = cairo.LinearGradient(ox - r, 0, ox + r, 0); g.add_color_stop_rgba(.45, 0, 0, .05, 0); g.add_color_stop_rgba(.7, 0, 0, .05, .62); cr.set_source(g); cr.paint(); cr.restore()
    for s, yy, c, tt in (("NORTE: INVERNO", oy - 282, mn.T, .5), ("SUL: VERÃO", oy + 282, mn.Y, 1.0)):
        kk = mn.pop(lt, tt)
        if kk > 0: cr.save(); cr.translate(370, yy); cr.scale(kk, kk); cr.set_source_rgba(.07, .07, .09, .85); mn.rrect(cr, -190, -34, 380, 68, 34); cr.fill(); cr.restore(); mn.text(cr, s, 38, 370, yy, color=c, scale=kk)
    titulo(cr, sc, lt)

def c_relogio(cr, sc, lt, d, t):
    """Relógio que gira até 23h33."""
    noite(cr, t); x, y, R = CX, SY + 360, 265; k = mn.eo(lt / 1.5); m = (23 * 60 + 33) * k + 1080 * (1 - k); glow(cr, x, y, R * 1.7, (1, .78, .17), .30)
    cr.set_source_rgb(.10, .10, .13); cr.arc(x, y, R, 0, 7); cr.fill_preserve(); cr.set_source_rgb(1, .78, .17); cr.set_line_width(12); cr.stroke(); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(12): a = i * math.pi / 6; cr.set_source_rgb(1, 1, 1); cr.set_line_width(8); cr.move_to(x + 215 * math.sin(a), y - 215 * math.cos(a)); cr.line_to(x + 238 * math.sin(a), y - 238 * math.cos(a)); cr.stroke()
    for a, L, w, c in ((m / 720 * 2 * math.pi, 130, 18, (1, 1, 1)), (m / 60 * 2 * math.pi, 195, 11, (1, .78, .17))): cr.set_source_rgb(*c); cr.set_line_width(w); cr.move_to(x, y); cr.line_to(x + L * math.sin(a), y - L * math.cos(a)); cr.stroke()
    cr.set_source_rgb(1, 1, 1); cr.arc(x, y, 14, 0, 7); cr.fill(); titulo(cr, sc, lt)

def foca(cr, x, y, k, a=0.0, cor=(.50, .46, .42)):
    """Elefante-marinho nadando (silhueta simples, cabeça para a esquerda)."""
    cr.save(); cr.translate(x, y); cr.rotate(a); cr.scale(k, k); cr.set_source_rgb(*cor)
    cr.move_to(-120, -6); cr.curve_to(-112, -42, -70, -46, -30, -44); cr.curve_to(40, -44, 90, -22, 128, -4); cr.line_to(168, -26); cr.curve_to(158, -4, 158, 8, 170, 30); cr.line_to(126, 10); cr.curve_to(80, 36, 0, 46, -50, 34); cr.curve_to(-84, 26, -104, 20, -122, 22); cr.curve_to(-136, 18, -132, 0, -120, -6); cr.fill()
    cr.set_source_rgb(*mix(cor, (0, 0, 0), .25)); cr.move_to(-40, 22); cr.curve_to(-30, 50, -6, 66, 22, 70); cr.curve_to(14, 50, 8, 34, 0, 22); cr.fill(); cr.set_source_rgb(.05, .05, .05); cr.arc(-92, -16, 7, 0, 7); cr.fill(); cr.restore()

def c_mergulho(cr, sc, lt, d, t):
    p = mn.eo((lt - .2) / max(1.5, d * .7)); g = cairo.LinearGradient(0, SY, 0, SY + SH); c0 = mix((.10, .55, .72), (.01, .05, .12), p); c1 = mix((.03, .28, .46), (0, .01, .04), p)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1); cr.set_source(g); cr.rectangle(0, SY, W, SH); cr.fill(); r = random.Random(5); m = 2388 * p
    for i in range(46): yy = SY + (r.random() * 1100 - m * (.5 + r.random())) % 1100; cr.set_source_rgba(1, 1, 1, .10 + .2 * r.random()); cr.arc(r.random() * W, yy, 2 + 6 * r.random(), 0, 7); cr.fill()
    cr.set_source_rgba(1, 1, 1, .6); cr.set_line_width(4)
    for q in range(0, 3001, 100):
        yy = SY + 380 + (q - m) * .9
        if SY + 10 < yy < SY + 720: L = 70 if q % 500 == 0 else 34; cr.move_to(W - 40 - L, yy); cr.line_to(W - 40, yy); cr.stroke(); (q % 500 == 0) and mn.text(cr, f"{q:,} m".replace(",", "."), 32, W - 190, yy, weight="Bold")
    foca(cr, 420 + 14 * math.sin(t * 2), SY + 400 + 10 * math.sin(t * 3), 1.9, -.75 * (1 - p * .6)); mn.text(cr, f"{int(m):,} m".replace(",", "."), 120, 400, SY + 130, color=mn.Y); titulo(cr, sc, lt)

def cristo(cr, x, y, h):
    """Estátua estilizada com o pedestal; y = base."""
    cr.set_source_rgb(.86, .86, .82); u = h / 38; cr.rectangle(x - 4 * u, y - 8 * u, 8 * u, 8 * u); cr.fill(); cr.move_to(x - 3 * u, y - 8 * u); cr.line_to(x - 2.4 * u, y - 30 * u); cr.line_to(x + 2.4 * u, y - 30 * u); cr.line_to(x + 3 * u, y - 8 * u); cr.fill()
    cr.rectangle(x - 14 * u, y - 31 * u, 28 * u, 3.6 * u); cr.fill(); cr.arc(x, y - 34.6 * u, 2.6 * u, 0, 7); cr.fill()

def c_cristos(cr, sc, lt, d, t):
    noite(cr, t, (.03, .22, .34), (.01, .04, .10)); n = int(62 * mn.cl((lt - .1) / max(1.0, d * .6))) + 1; cols = 16
    for i in range(min(n, 62)): cristo(cr, 90 + (i % cols) * 60, SY + 700 - (i // cols) * 142, 125)
    mn.text(cr, f"{min(n, 62)}", 120, CX, SY + 95, color=mn.Y); titulo(cr, sc, lt)

def c_clipe(cr, sc, lt, d, t):
    s, _, _ = mn.img(sc["_clip"].frame(lt * sc.get("vel", 1) + sc.get("ini", 0)), 1200); cr.save(); cr.translate(0, SY); cr.set_source_surface(s, 0, 0); cr.paint(); cr.restore(); mn._img.clear(); titulo(cr, sc, lt, sc.get("credito", ""))

def c_foto(cr, sc, lt, d, t):
    F = sc["fotos"]; seg = d / len(F); i = min(int(lt / seg), len(F) - 1); u = lt - i * seg; mn.kb(F[i]["arquivo"], cr, u, seg, i)
    if i and u < .25: mn.kb(F[i - 1]["arquivo"], cr, seg + u, seg, i - 1, alpha=1 - u / .25)
    titulo(cr, sc, lt, F[i].get("credito", ""))

mn.SCENES.update(orbita=c_orbita, relogio=c_relogio, inclina=c_inclina, mergulho=c_mergulho, cristos=c_cristos, video=c_clipe, foto=c_foto)
A = "automacao/edicoes/2027-01-02/"; f = lambda k: A + "ref/" + k + ".jpg"; TR = "/mnt/project-files/edicoes/2026-12-19/musica/"
NA, CO = "Imagem: NASA/SDO", "Imagem ilustrativa · Vídeo: Coverr"
IN = "/iNaturalist (CC BY)"; AR = " · Foto de arquivo: "
CR = {"e44": "Campos dos Goytacazes (RJ)" + AR + "Henrique Nogueira" + IN, "e43": "Campos dos Goytacazes (RJ)" + AR + "Henrique Nogueira" + IN, "e24": "Praia de Picinguaba (SP)" + AR + "Carlos Otávio Gussoni" + IN, "e25": "Praia de Picinguaba (SP)" + AR + "Carlos Otávio Gussoni" + IN,
      "e7": "Florianópolis (SC)" + AR + "LPB" + IN, "e40": "Laguna (SC)" + AR + "JG" + IN, "e3": "Foto: Julia Palmer" + IN, "e59": "Foto: Valentín Alfano" + IN, "e72": "Foto: Flavien Saboureau" + IN, "e67": "Foto: iNaturalist (CC0)", "e69": "Foto: iNaturalist (CC0)", "e78": "Foto: iNaturalist (CC0)", "e92": "Animal na troca de pelo · Foto: iNaturalist (CC0)", "e93": "Animal na troca de pelo · Foto: iNaturalist (CC0)"}
def cena(tipo, ch, t, hl, de=None, **x): return {"tipo": tipo, "chapeu": ch, "titulo": t, "destaque": hl, **({"de": de} if de else {}), **x}
def foto(ks, *a, **x): return cena("foto", *a, fotos=[{"arquivo": f(k), "credito": CR[k]} for k in ks.split()], **x)
def clip(v, cred, *a, **x): return cena("video", *a, arquivo=A + f"ref/{v}.mp4", credito=cred, **x)
S1 = {"rotulo": "CURIOSIDADES", "script": A + "roteiro-1-perielio.txt", "audio": A + "redes/videos/voz-1.mp3", "trilha": TR + "misterio-a.mp3", "cotacao": False, "cenas": [
    clip("s2", NA, "Hoje à noite", "Está com calor? Olha isso", ["calor?"], abre=1),
    cena("orbita", "É hoje", "A Terra no ponto mais perto do Sol", ["perto"], "a Terra chega", modo="perto"),
    cena("relogio", "Anote a hora", "23h33, horário de Brasília", ["23h33,"], "Vai ser às"),
    cena("orbita", "Periélio", "O caminho não é um círculo perfeito", ["não"], "O nome disso", modo="volta"),
    cena("orbita", "A distância", "5 milhões de km de diferença", ["5", "milhões"], "Hoje, são cerca", modo="duas"),
    clip("b1", CO, "Então é por isso?", "Não é isso que faz o calor!", ["Não"], "Então é por"),
    clip("s1", NA, "Pensa bem", "Estaria quente no mundo inteiro", ["inteiro"], "Se fosse,"),
    cena("inclina", "O segredo", "A Terra é inclinada", ["inclinada"], "E agora é"),
    cena("orbita", "E tem mais", "Perto do Sol, ela corre mais", ["corre", "mais"], "E tem mais:", modo="rapido"),
    {"tipo": "lista", "de": "Por isso, o", "titulo": "Quanto dura no Brasil", "itens": ["Verão: cerca de 89 dias", "Inverno: quase 94 dias"], "fundo": A + "ref/praia.jpg", "credito": CO},
    clip("s4", NA, "Cuidado", "Nunca olhe direto para o Sol", ["Nunca"], "Só não vale"),
    {"tipo": "pergunta", "de": "Manda pra quem", "texto": "VERÃO OU INVERNO?", "destaque": ["VERÃO"], "cta": "MANDA PRA QUEM ESTÁ RECLAMANDO DO CALOR", "fundo": A + "ref/praia.jpg", "credito": CO}]}
S2 = {"rotulo": "CURIOSIDADES", "script": A + "roteiro-2-elefante.txt", "audio": A + "redes/videos/voz-2.mp3", "trilha": TR + "misterio-b.mp3", "cotacao": False, "cenas": [
    foto("e44", "Na praia", "Ele está passando mal?", ["mal?"], abre=1),
    foto("e25", "Calma", "Pode ser só um cochilo", ["cochilo"], "Muitas vezes,"),
    foto("e3", "Conheça", "Elefante-marinho", ["Elefante-marinho"], "Este é o"),
    {"tipo": "lista", "de": "Em dezembro, a", "titulo": "Visto em dezembro", "itens": ["Maricá (RJ)", "Niterói (RJ)", "São Mateus (ES)"], "fundo": f("e43"), "credito": CR["e43"]},
    foto("e59 e7", "A viagem", "Ele para na areia para descansar", ["descansar"], "Ele vive nos"),
    foto("e67", "O tamanho", "Mais de 3 toneladas", ["3", "toneladas"], "Um macho adulto"),
    cena("mergulho", "O recorde", "Fundo, muito fundo", ["Fundo,"], "E mergulha muito"),
    cena("cristos", "Dá para imaginar?", "Mais de 60 Cristos!", ["60"], "É como empilhar"),
    foto("e69", "O fôlego", "Até 2 horas sem respirar", ["2", "horas"], "E ele aguenta"),
    foto("e93 e92", "Troca de pelo", "A pele sai junto. E é normal!", ["normal!"], "Outra surpresa: quando"),
    {"tipo": "lista", "de": "Viu um na", "titulo": "Viu um na praia?", "itens": ["Fique a 50 metros", "Não jogue água", "Não faça barulho", "Não empurre para o mar"], "fundo": f("e24"), "credito": CR["e24"]},
    {"tipo": "pergunta", "de": "Manda pra", "texto": "JÁ VIU UM DE PERTO?", "destaque": ["PERTO?"], "cta": "MANDA PRA QUEM VAI À PRAIA NESTAS FÉRIAS", "fundo": f("e43"), "credito": CR["e43"]}]}
S = {"1": S1, "2": S2}[n]
if n == "1":   # tempos internos, contados do começo da cena (0,12 s antes da fala)
    import re
    P = [mn.norm(x) for x in re.sub(r"\[[^\]]*\]", "", (D / "roteiro-1-perielio.txt").read_text()).split()]
    ach = lambda fr: next(real[i] for i in range(len(P)) if P[i:i + len(fr.split())] == [mn.norm(x) for x in fr.split()])
    for c in S["cenas"]:
        if c.get("modo") == "duas": c["t2"] = ach("Em julho, serão") - ach("Hoje, são cerca") + .12
        if c.get("modo") == "volta": z = ach("O nome disso") - .12; c["tp"] = ach("lado mais perto") - z; c["tl"] = ach("lado mais longe") - z
json.dump(S, open(D / f"redes/videos/spec-{n}.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__": mn.render(str(D / f"redes/videos/spec-{n}.json"), out)
