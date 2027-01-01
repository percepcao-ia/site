"""Vídeos de 01/01/2027: cor dos fogos (1) e gambá (2), com os tempos exatos da voz.
Cenas desenhadas: "elem" (fogo na cor do metal + quadradinho da tabela periódica), "faixa" (régua de temperatura do azul),
"foguete" (pavio de atraso queima na subida e as estrelas se abrem) e "escudo" (proteínas travam as toxinas).
Uso (na raiz do repositório): python3 automacao/edicoes/2027-01-01/run.py 1|2 saida.mp4"""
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

def fogo(cr, x, y, u, c, R=380, s=1, a=1.0, n=46):
    """Explosão: u de 0 a 1 (abre, cai e apaga)."""
    if u <= 0 or u >= 1: return
    r = random.Random(s); k = 1 - (1 - u) ** 3; al = a * (1 if u < .55 else (1 - u) / .45); glow(cr, x, y, R * 1.1, c, .38 * al * (1 - u * .6)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        an = i / n * 2 * math.pi + r.random() * .12; q = R * (.45 + .55 * r.random() ** .4); dx, dy = math.cos(an), math.sin(an)
        p = lambda kk, uu: (x + q * kk * dx, y + q * kk * dy + 90 * uu * uu)
        x1, y1 = p(k, u); x0, y0 = p(max(0, k - .22), max(0, u - .12)); cr.set_source_rgba(*c, .55 * al); cr.set_line_width(7); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()
        cr.set_source_rgba(*mix(c, (1, 1, 1), .35), al); cr.arc(x1, y1, 7, 0, 7); cr.fill()

def c_elem(cr, sc, lt, d, t):
    noite(cr, t); c = tuple(sc["cor"])
    for j in range(8):
        u = (lt + .12 - j * .62) / 1.9; x = (CX + 150, 250, 860, CX)[j % 4]; fogo(cr, x, SY + (330, 250, 420, 300)[j % 4], u, c, 400 if j == 0 else 300, j + 3)
    k = max(.01, mn.pop(lt, .15)); cr.save(); cr.translate(235, SY + 560); cr.scale(k, k); cr.set_source_rgba(.09, .09, .11, .95); mn.rrect(cr, -150, -160, 300, 320, 26); cr.fill_preserve(); cr.set_source_rgb(*c); cr.set_line_width(9); cr.stroke()
    mn.text(cr, sc["simbolo"], 150, 0, -30); mn.text(cr, sc["nome"], 40, 0, 105, weight="Bold"); cr.restore(); titulo(cr, sc, lt)

def c_faixa(cr, sc, lt, d, t):
    noite(cr, t); q = mn.eo((lt - sc["t2"]) / .7); f = mn.eo((lt - sc["t3"]) / .8); v = .5 + .42 * q - .84 * f + .01 * math.sin(t * 5)
    c = mix(mix(AZ, (.95, .95, 1), q), (.10, .16, .34), f); al = 1 - .45 * f
    for j in range(14): fogo(cr, CX + (0, -190, 200)[j % 3], SY + (290, 250, 330)[j % 3], (lt + .25 - j * .6) / 1.8, c, 320, j + 9, al)
    x0, x1, y = 130, W - 130, SY + 610; g = cairo.LinearGradient(x0, 0, x1, 0)
    for p, k in ((0, (.12, .16, .30)), (.35, (.18, .32, .75)), (.5, AZ), (.65, (.65, .72, 1)), (1, (1, .96, .90))): g.add_color_stop_rgb(p, *k)
    cr.set_source(g); mn.rrect(cr, x0, y, x1 - x0, 56, 28); cr.fill(); cr.set_source_rgb(1, .78, .17); cr.set_line_width(7); mn.rrect(cr, CX - 90, y - 12, 180, 80, 30); cr.stroke()
    mn.text(cr, "FRIO DEMAIS", 32, x0 + 120, y + 100, weight="Bold"); mn.text(cr, "QUENTE DEMAIS", 32, x1 - 140, y + 100, weight="Bold"); mn.text(cr, "CERTO", 32, CX, y + 100, color=mn.Y)
    px = x0 + (x1 - x0) * v; cr.set_source_rgb(1, 1, 1); cr.move_to(px, y - 4); cr.line_to(px - 30, y - 54); cr.line_to(px + 30, y - 54); cr.close_path(); cr.fill()
    s = sc if lt < sc["t2"] else dict(sc, titulo="Quente demais: a cor some", destaque=["some"]) if lt < sc["t3"] else dict(sc, titulo="Frio demais: a cor fica apagada", destaque=["apagada"])
    titulo(cr, s, lt if lt < sc["t2"] else lt - (sc["t2"] if lt < sc["t3"] else sc["t3"]))

def c_foguete(cr, sc, lt, d, t):
    noite(cr, t); tb = sc["tb"]; up = mn.cl((lt - sc["t1"]) / (tb - sc["t1"])); y = SY + 560 - 280 * mn.eo(up)
    if lt < tb:
        x = CX - 60; fl = .8 + .2 * math.sin(t * 40); subindo = up > 0
        if subindo:
            glow(cr, x, y + 230, 150, (1, .6, .2), .7); cr.set_source_rgb(1, .72, .2); cr.move_to(x - 40, y + 175); cr.line_to(x, y + 175 + 130 * fl); cr.line_to(x + 40, y + 175); cr.fill()
            r = random.Random(int(t * 15))
            for i in range(24): cr.set_source_rgba(1, .75, .3, .7 * r.random()); cr.arc(x + (r.random() - .5) * 90, y + 260 + r.random() * 260, 3 + 4 * r.random(), 0, 7); cr.fill()
        cr.set_source_rgb(.80, .16, .14); cr.move_to(x - 105, y - 170); cr.line_to(x, y - 290); cr.line_to(x + 105, y - 170); cr.fill()
        cr.set_source_rgb(.93, .90, .82); mn.rrect(cr, x - 95, y - 172, 190, 350, 16); cr.fill(); cr.set_source_rgb(.16, .14, .18); mn.rrect(cr, x - 76, y - 154, 152, 314, 10); cr.fill()
        for i in range(12): cr.set_source_rgb(*(AZ, VM, VD, AM)[i % 4]); cr.arc(x - 48 + 32 * (i % 4), y - 122 + 36 * (i // 4), 14, 0, 7); cr.fill()
        ya, yb = y + 155, y - 20; yf = ya + (yb - ya) * up; cr.set_line_width(13); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgb(.38, .33, .28); cr.move_to(x, ya); cr.line_to(x, yb); cr.stroke()
        cr.set_source_rgb(1, .78, .17); cr.move_to(x, yf); cr.line_to(x, yb); cr.stroke(); glow(cr, x, yf, 46, (1, .7, .2), .95)
        k = mn.pop(lt, .5)
        if k > 0: cr.set_source_rgb(1, 1, 1); cr.set_line_width(4); cr.move_to(x + 30, y + 70); cr.line_to(x + 160, y + 70); cr.stroke(); mn.text(cr, "PAVIO DE ATRASO", 40, x + 300, y + 70, color=mn.Y, scale=k, maxw=340); mn.text(cr, "ESTRELAS", 40, x + 275, y - 100, scale=k); cr.move_to(x + 75, y - 100); cr.line_to(x + 160, y - 100); cr.stroke()
    else:
        for j, c in enumerate((AZ, VM, VD, AM) * 3): fogo(cr, CX + (0, -230, 230, 0)[j % 4], SY + (300, 360, 360, 230)[j % 4], (lt - tb - j * .28) / 2.0, c, 400 if j < 1 else 290, j + 2)
        sc = dict(sc, titulo="No alto, as estrelas se espalham", destaque=["estrelas"])
    titulo(cr, sc, lt if lt < tb else lt - tb)

def c_escudo(cr, sc, lt, d, t):
    """Toxinas chegam pela esquerda; proteínas amarelas em C encaixam e elas ficam cinza."""
    g = cairo.LinearGradient(0, SY, 0, SY + SH); g.add_color_stop_rgb(0, .20, .07, .10); g.add_color_stop_rgb(1, .10, .05, .09); cr.set_source(g); cr.rectangle(0, SY, W, SH); cr.fill(); r = random.Random(6)
    for i in range(26): x = (r.random() * W + t * 40 * (.4 + r.random())) % (W + 120) - 60; cr.set_source_rgba(.75, .18, .22, .28); cr.save(); cr.translate(x, SY + r.random() * 720); cr.scale(46, 30); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.fill()
    tr = sc.get("trava", 1.8)
    for i in range(9):
        col, lin = i % 3, i // 3; x = 190 + col * 320 + 40 * (lin % 2) + 16 * math.sin(t * 1.6 + i); y = SY + 150 + lin * 215 + 14 * math.cos(t * 1.9 + i * 2); a = mn.eo((lt - i * .07) / .5); x -= 260 * (1 - a); tk = tr + i * .13; k = mn.eo((lt - tk) / .45)
        c = mix((.55, .95, .30), (.50, .50, .52), k); cr.set_source_rgba(*c, a); R = 46
        for j in range(18): q = j / 18 * 2 * math.pi + t * (1 - k) * 1.5; rr = R * (1.28 if j % 2 else .86); (cr.line_to if j else cr.move_to)(x + rr * math.cos(q), y + rr * math.sin(q))
        cr.close_path(); cr.fill()
        if lt > tk - .5:
            dx = 230 * (1 - k); cr.set_source_rgba(1, .78, .17, mn.cl((lt - tk + .5) / .3)); cr.set_line_width(24); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.arc(x + dx, y - dx * .4, R + 32, -math.pi * .68, math.pi * .68); cr.stroke()
    cr.set_source_rgba(.07, .07, .09, .85); mn.rrect(cr, 130, SY + 22, 820, 62, 31); cr.fill(); cr.set_source_rgb(.55, .95, .30); cr.arc(176, SY + 53, 15, 0, 7); cr.fill(); mn.text(cr, "TOXINAS", 32, 282, SY + 53, weight="Bold"); cr.set_source_rgb(1, .78, .17); cr.arc(470, SY + 53, 15, 0, 7); cr.fill(); mn.text(cr, sc.get("quem", "PROTEÍNAS DO GAMBÁ"), 32, 708, SY + 53, weight="Bold")
    titulo(cr, sc, lt)

def c_clipe(cr, sc, lt, d, t):
    s, _, _ = mn.img(sc["_clip"].frame(lt * sc.get("vel", 1) + sc.get("ini", 0)), 1200); cr.save(); cr.translate(0, SY); cr.set_source_surface(s, 0, 0); cr.paint(); cr.restore(); mn._img.clear(); titulo(cr, sc, lt, sc.get("credito", ""))

def c_foto(cr, sc, lt, d, t):
    F = sc["fotos"]; seg = d / len(F); i = min(int(lt / seg), len(F) - 1); u = lt - i * seg; mn.kb(F[i]["arquivo"], cr, u, seg, i)
    if i and u < .25: mn.kb(F[i - 1]["arquivo"], cr, seg + u, seg, i - 1, alpha=1 - u / .25)
    titulo(cr, sc, lt, F[i].get("credito", ""))

mn.SCENES.update(elem=c_elem, faixa=c_faixa, foguete=c_foguete, escudo=c_escudo, video=c_clipe, foto=c_foto)
A = "automacao/edicoes/2027-01-01/"; f = lambda k: A + "ref/" + k + ".jpg"; TR = "/mnt/project-files/edicoes/2026-12-19/musica/"
MK = "Imagem ilustrativa · Vídeo: Mixkit"
CR = {"copa1": "Copacabana, virada de 2026 · Foto: Marco Terranova/Prefeitura do Rio", "copa2": "Rio de Janeiro · Foto: Fernando Maia/Riotur", "copa3": "Copacabana, virada de 2025 · Foto: Alexandre Macieira/Riotur",
      "gamba1": "Foto: B. Phalan/iNaturalist (CC BY)", "gamba2": "Foto: Reinaldo de Oliveira Elias/iNaturalist (CC BY)", "gamba3": "Foto: iNaturalist (CC0)", "gamba4": "Foto: Henrique Nogueira/iNaturalist (CC BY)", "gamba5": "Foto: Diogo Luiz/iNaturalist (CC BY)",
      "jara1": "Jararaca · Foto: Pedro Alvaro Neves/iNaturalist (CC BY)", "jara2": "Jararaca · Foto: Henrique Nogueira/iNaturalist (CC BY)", "jara3": "Jararaca · Foto: iNaturalist (CC0)", "familia": "Família de gambás · Foto: Laura Gaudette/iNaturalist (CC BY)"}
def foto(ks, ch, t, hl, de=None, **x): return {"tipo": "foto", "fotos": [{"arquivo": f(k), "credito": CR[k]} for k in ks.split()], "chapeu": ch, "titulo": t, "destaque": hl, **({"de": de} if de else {}), **x}
def clip(v, ch, t, hl, de=None, **x): return {"tipo": "video", "arquivo": A + f"ref/v{v}.mp4", "credito": MK, "chapeu": ch, "titulo": t, "destaque": hl, **({"de": de} if de else {}), **x}
def el(s, nome, cor, t, hl, de): return {"tipo": "elem", "simbolo": s, "nome": nome, "cor": cor, "chapeu": "Química no céu", "titulo": t, "destaque": hl, "de": de}
S1 = {"rotulo": "CURIOSIDADES", "script": A + "roteiro-1-fogos.txt", "audio": A + "redes/videos/voz-1.mp3", "trilha": TR + "misterio-a.mp3", "cotacao": False, "cenas": [
    clip(4064, "Ano-novo", "Você viu azul nos fogos da virada?", ["azul"], abre=1, ini=2),
    foto("copa1", "Repara", "Um azul forte é raro", ["raro"], "Então repara"),
    clip(28375, "O motivo", "É pura química", ["química"], "E o motivo", ini=6),
    foto("copa3", "As cores", "Cada cor nasce de um metal", ["metal"], "Cada cor"),
    el("Sr", "ESTRÔNCIO", VM, "Vermelho: estrôncio", ["Vermelho:"], "O vermelho"), el("Ba", "BÁRIO", VD, "Verde: bário", ["Verde:"], "O verde"),
    el("Na", "SÓDIO", AM, "Amarelo: sódio, o mesmo do sal", ["Amarelo:"], "O amarelo"), el("Cu", "COBRE", AZ, "Azul: cobre. E dá trabalho!", ["Azul:"], "Já o azul"),
    {"tipo": "faixa", "de": "Ele só aparece", "chapeu": "O segredo", "titulo": "Só na temperatura certa", "destaque": ["certa"]},
    clip(4157, "E tem mais", "Como elas se abrem lá no alto?", ["abrem"], "E como as", ini=1),
    {"tipo": "foguete", "de": "Dentro do foguete", "chapeu": "Por dentro", "titulo": "O pavio queima durante a subida", "destaque": ["pavio"]},
    clip(4151, "O nome delas", "As bolinhas se chamam estrelas", ["estrelas"], "É assim que", ini=1),
    foto("copa2", "Ideia antiga", "China, há mais de mil anos", ["China,"], "E a ideia"),
    {"tipo": "pergunta", "de": "Na próxima", "texto": "ACHOU O AZUL NO CÉU?", "destaque": ["AZUL"], "cta": "MANDA PRA QUEM VIU OS FOGOS COM VOCÊ", "fundo": f("copa3"), "credito": CR["copa3"]}]}
S2 = {"rotulo": "CURIOSIDADES", "script": A + "roteiro-2-gamba.txt", "audio": A + "redes/videos/voz-2.mp3", "trilha": TR + "misterio-b.mp3", "cotacao": False, "cenas": [
    foto("gamba2", "No quintal", "Você teria medo deste bichinho?", ["medo"], abre=1),
    foto("jara1", "Ele encara", "Até jararaca!", ["jararaca!"], "Pois ele"),
    foto("gamba1", "Gambá", "Come cobra, escorpião e caramujo", ["cobra,", "escorpião"], "Este é"),
    {"tipo": "numero", "de": "As jararacas", "valor": "7", "sufixo": " em 10", "legenda": "picadas de cobra no Brasil são do grupo das jararacas", "fundo": f("jara2"), "credito": "Dado de 2022, Ministério da Saúde · " + CR["jara2"]},
    foto("gamba4", "No gambá", "O veneno perde boa parte da força", ["perde"], "Só que"),
    {"tipo": "escudo", "de": "O organismo", "trava": 1.9, "chapeu": "O segredo", "titulo": "Proteínas que travam as toxinas", "destaque": ["travam"]},
    foto("gamba3", "De nascença", "Uma defesa de fábrica", ["fábrica"], "É como uma"),
    foto("jara3", "O teste", "Estudo com participação do Butantan", ["Butantan"], "E tem mais"),
    {"tipo": "escudo", "de": "que bagunçam", "trava": 1.7, "quem": "DEFESA DO GAMBÁ", "chapeu": "Resultado", "titulo": "No gambá, elas quase não funcionaram", "destaque": ["quase", "não"]},
    foto("familia", "Como o canguru", "A mãe carrega os filhotes na bolsa", ["bolsa"], "E a mãe"),
    {"tipo": "lista", "de": "Apareceu um", "titulo": "Apareceu um aí?", "itens": ["Mantenha distância", "Prenda o cachorro", "Espere ele ir embora"], "fundo": f("gamba5"), "credito": CR["gamba5"]},
    foto("gamba5", "Aliado", "Ele ajuda a controlar escorpiões", ["ajuda"], "Ele ajuda"),
    {"tipo": "pergunta", "de": "Manda pra", "texto": "JÁ VIU UM DE PERTO?", "destaque": ["PERTO?"], "cta": "MANDA PRA QUEM TEM MEDO DE GAMBÁ", "fundo": f("gamba1"), "credito": CR["gamba1"]}]}
S = {"1": S1, "2": S2}[n]
if n == "1":   # tempos internos das cenas, contados do começo de cada uma (0,12 s antes da fala)
    import re
    P = [mn.norm(x) for x in re.sub(r"\[[^\]]*\]", "", (D / "roteiro-1-fogos.txt").read_text()).split()]
    ach = lambda fr: next(real[i] for i in range(len(P)) if P[i:i + len(fr.split())] == [mn.norm(x) for x in fr.split()])
    for c in S["cenas"]:
        if c["tipo"] == "faixa": z = ach("Ele só aparece") - .12; c["t2"] = ach("Se esquenta demais,") - z; c["t3"] = ach("Se esquenta de") - z
        if c["tipo"] == "foguete": z = ach("Dentro do foguete") - .12; c["t1"] = ach("Ele queima") - z; c["tb"] = ach("acende e espalha") - z
json.dump(S, open(D / f"redes/videos/spec-{n}.json", "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__": mn.render(str(D / f"redes/videos/spec-{n}.json"), out)
