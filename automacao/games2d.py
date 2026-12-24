"""Vídeo vertical de GAMES em animação 2D pixel art (estilo próprio, pedido do Lipe em 22/12).
Elenco próprio do canal (gente e bichos com a estrela da marca), cenários de fase, chefão, menu, placar e efeitos sonoros 8-bit.
Tudo é desenhado e sintetizado aqui: sem personagem, logo ou som de jogo real (direito autoral).

Uso: python3 automacao/games2d.py spec.json saida.mp4
     ONLY=1,8.5,20 python3 automacao/games2d.py spec.json x.mp4   -> só salva esses quadros em /tmp/quadro_*.jpg

Aceita o MESMO spec do motion_noticia.py (foto, frase, numero, lista, comparacao, pergunta), já em 2D,
e estas cenas a mais. "de" = trecho da fala em que a cena entra (a 1ª começa em 0):
  {"tipo": "abertura", "titulo": "XBOX CAIU!", "destaque": ["CAIU!"], "aviso": "ERRO"}
  {"tipo": "chefao", "de": "...", "nome": "PANE NO LOGIN", "titulo": "...", "vida": 0.7}   # vida final do chefe (1 = invencível)
  {"tipo": "trancado", "de": "...", "titulo": "SEM LOGIN, SEM JOGO", "aviso": "ACESSO NEGADO"}
  {"tipo": "corrida", "de": "...", "titulo": "..."}                               # herói corre e coleta
  {"tipo": "versus", "de": "...", "a": {"nome": "DISCO", "icone": "disco"}, "b": {"nome": "DIGITAL", "icone": "nuvem"},
   "cta": "COMENTA AÍ"}                                           # cta: até 22 letras
"lista": cada item pode ser {"texto": "...", "de": "trecho da fala"} para o cursor andar junto com a voz.
"frase": aceita "quem" (nome na caixa de diálogo) e "icone" (quem fala).
PERSONAGENS VARIAM (pedido do Lipe, 23/12): herói, coadjuvante, vilão e item são sorteados entre os menos usados e anotados em
/mnt/project-files/automacao/games2d-usados.json. O normal é NÃO preencher "personagem", "objeto", "chefe", "itens" nem o "icone" da
"frase"; preencher só quando a notícia pedir (ex.: "objeto": "console"). Para fixar: "personagem": "lula", "coadjuvante": "gato" no spec.
     python3 automacao/games2d.py elenco folha.png    -> imagem com todos + lista do que já saiu
Elenco (vale também como "icone"): fone, black, trancas, ruiva, franja, bone, vovo, careca, lenco, cachos, moicano, boina, cadeira,
lula, capivara, gato, sapo, et, tucano, onca, pinguim, tubarao, dino, axolote, coruja.
POSIÇÕES também variam sozinhas: a cada cena os personagens trocam de lado, de lugar e de entrada, e o coadjuvante divide as cenas.
Para fixar o lado do herói numa cena: "lado": "esquerda" ou "direita".
Ícones: console, controle, servidor, disco, nuvem, trofeu, presente, espada, escudo; vilões: bug, slime, dragao, olho, lata;
itens: moeda, cartucho, gema, estrela, pocao, chave, raio, coracao.
Cenários ("cenario" na cena): cidade, servidores, caverna, arcade.
"tempos" (opcional, no spec): início em segundos de cada palavra da fala, para sincronia exata.
Fotos reais continuam valendo (cena "foto", com crédito): usar pelo menos 2 por vídeo, por ser notícia.
"""
import functools, hashlib, json, math, os, pathlib, random, re, subprocess, sys, tempfile, time, unicodedata, wave
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import video_materia as vm

K, W, H, FPS, SR = 6, 180, 320, 30, 44100          # 1 pixel do jogo = 6x6 na tela
GY = 222                                           # chão
Y, DK, WH = (255, 199, 44), (24, 20, 37), (249, 249, 249)
RED, GRN, GRY = (228, 59, 68), (99, 199, 77), (139, 155, 180)
FONT = str(HERE / "fontes/PressStart2P-Regular.ttf")
LOGO = HERE.parent / "public/marca/logo-percepcao.png"

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): return 1 - (1 - cl(x)) ** 3
def norm(s): return re.sub(r"[^\wà-ú0-9ª%]", "", s.lower())

# ---------------- texto em pixel ----------------
@functools.lru_cache(None)
def font(s): return ImageFont.truetype(FONT, s)

ACC = {"\u0301": ((4, -3), (3, -2)), "\u0300": ((2, -3), (3, -2)), "\u0302": ((3, -3), (2, -2), (4, -2)), "\u0303": ((2, -3), (5, -3), (1, -2), (3, -2), (4, -2)),
       "\u0308": ((1, -2), (4, -2)), "\u0327": ((3, 7), (4, 8), (3, 9))}

def glyphs(d, x, y, s, size, fill):
    """Maiúsculas com acento: a fonte encolhe a letra, então desenha a letra cheia e o acento por cima."""
    q = size / 8
    for i, c in enumerate(s):
        n = unicodedata.normalize("NFD", c); up = c.isupper() and len(n) == 2 and n[1] in ACC
        d.text((x + i * size, y), n[0] if up else c, font=font(size), fill=fill)
        for px, py in (ACC[n[1]] if up else ()):
            d.rectangle((x + i * size + px * q, y + py * q, x + i * size + (px + 1) * q - 1, y + (py + 1) * q - 1), fill=fill)

def wrap(s, size, maxw):
    out = []
    for par in s.split("\n"):
        cur = ""
        for w in par.split():
            if cur and len(cur + " " + w) * size > maxw: out.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        out.append(cur)
    return out

def fit(s, maxw, maxlines, sizes=(16, 8)):
    for z in sizes:
        ls = wrap(s, z, maxw)
        if len(ls) <= maxlines and max(len(l) for l in ls) * z <= maxw: return z, ls
    return sizes[-1], wrap(s, sizes[-1], maxw)

@functools.lru_cache(None)
def word(s, size, color, shadow):
    im = Image.new("RGBA", (len(s) * size + 4, size + 8)); d = ImageDraw.Draw(im); d.fontmode = "1"
    if shadow:
        for ox, oy in ((0, 1), (2, 1), (1, 0), (1, 2), (0, 0), (2, 0), (0, 2), (2, 2), (1, 3), (2, 3)):
            glyphs(d, ox, oy + 3, s, size, DK)
    glyphs(d, 1, 4, s, size, color)
    return im

ESPELHO = {"fila": None}                           # lista = cena espelhada: os textos esperam para não sair ao contrário

def espelhar(im, cena):
    """Desenha a cena virada (herói do outro lado) e escreve os textos por cima, no sentido certo."""
    ESPELHO["fila"] = []
    try: res = cena(im); fila = ESPELHO["fila"]
    finally: ESPELHO["fila"] = None
    im.paste(im.transpose(Image.FLIP_LEFT_RIGHT))
    for fn in fila: fn()
    return res

def text(im, lines, x, y, size=8, color=WH, hl=(), center=True, shadow=True, gap=4, n=None):
    """Linhas de texto; palavras de hl em amarelo; n = quantas letras já apareceram (máquina de escrever)."""
    if isinstance(lines, str): lines = [lines]
    if ESPELHO["fila"] is not None:
        x2 = W - x - (0 if center else max(map(len, lines), default=0) * size)
        ESPELHO["fila"].append(lambda: text(im, lines, x2, y, size, color, hl, center, shadow, gap, n)); return
    hs = {norm(h) for h in hl}; left = 10 ** 6 if n is None else n
    for ln in lines:
        cx = int(x - len(ln) * size / 2) if center else int(x)
        for w in ln.split(" "):
            if left <= 0: return
            p = w[:left]; left -= len(w) + 1
            if p: s = word(p, size, Y if norm(w) in hs else color, shadow); im.paste(s, (cx - 1, int(y) - 4), s)
            cx += (len(w) + 1) * size
        y += size + gap

def title(im, s, lt, y, hl=(), maxw=172, maxlines=3):
    """Título que cai palavra por palavra (já inteiro em ~0,4 s)."""
    if ESPELHO["fila"] is not None: ESPELHO["fila"].append(lambda: title(im, s, lt, y, hl, maxw, maxlines)); return
    z, ls = fit(s.upper(), maxw, maxlines); hs = {norm(h) for h in hl}; k = 0
    for ln in ls:
        cx = int(W / 2 - len(ln) * z / 2)
        for w in ln.split():
            a = cl((lt - 0.06 * k) / 0.14)
            if a > 0:
                p = word(w, z, Y if norm(w) in hs else WH, True); im.paste(p, (cx - 1, int(y - 4 - 26 * (1 - a))), p)
            cx += (len(w) + 1) * z; k += 1
        y += z + (5 if z == 16 else 4)
    return y

# ---------------- sprites ----------------
def outline(s, col=DK):
    b = Image.new("RGBA", (s.width + 2, s.height + 2)); b.paste(s, (1, 1))
    a = b.getchannel("A"); o = a
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): o = ImageChops.lighter(o, ImageChops.offset(a, dx, dy))
    r = Image.new("RGBA", b.size, col + (0,)); r.paste(col + (255,), (0, 0), o); r.alpha_composite(b); return r

# Elenco próprio do canal. Mesmo traço para todos; mudam pele, cabelo, roupa e espécie. Nada copiado de jogo real.
# (tipo, pele ou pelo, sombra, cabelo, casaco, sombra do casaco, calça, corte do cabelo ou espécie, extras)
AZ, RX, VD, TQ = (58, 68, 102), (124, 77, 190), (62, 137, 72), (0, 149, 149)
ELENCO = {
    "fone":      ("pessoa", (232, 183, 150), (194, 133, 105), (62, 39, 49), Y, (247, 150, 23), AZ, "curto", ("fone",)),
    "black":     ("pessoa", (122, 74, 50), (92, 54, 38), (34, 24, 30), TQ, (0, 104, 110), AZ, "black", ("fone",)),
    "trancas":   ("pessoa", (150, 94, 62), (116, 70, 46), (44, 28, 36), RX, (88, 50, 146), (70, 60, 84), "trancas", ()),
    "ruiva":     ("pessoa", (246, 205, 176), (214, 158, 128), (196, 78, 40), VD, (38, 92, 66), AZ, "rabo", ("oculos",)),
    "franja":    ("pessoa", (240, 198, 158), (204, 154, 116), (30, 26, 44), RED, (158, 40, 53), (52, 52, 66), "franja", ("fone",)),
    "bone":      ("pessoa", (190, 128, 88), (152, 98, 64), (52, 34, 30), (224, 118, 40), (176, 82, 24), (52, 76, 70), "bone", ()),
    "vovo":      ("pessoa", (142, 92, 66), (110, 70, 50), (226, 226, 232), (214, 92, 140), (164, 58, 104), (70, 60, 84), "coque", ("oculos",)),
    "lula":      ("bicho", (240, 112, 104), (196, 72, 84), None, None, None, None, "lula", ()),
    "capivara":  ("bicho", (164, 108, 66), (122, 78, 48), None, TQ, (0, 104, 110), None, "capivara", ()),
    "gato":      ("bicho", (240, 150, 60), (196, 104, 36), None, RX, (88, 50, 146), None, "gato", ()),
    "sapo":      ("bicho", (112, 192, 84), (66, 140, 66), None, RED, (158, 40, 53), None, "sapo", ()),
    "et":        ("bicho", (150, 214, 200), (96, 164, 160), None, Y, (247, 150, 23), None, "et", ()),
    "tucano":    ("bicho", (44, 42, 60), (30, 28, 42), None, VD, (38, 92, 66), None, "tucano", ()),
    "careca":    ("pessoa", (100, 60, 42), (76, 44, 32), (28, 20, 24), (52, 96, 176), (36, 66, 130), (52, 52, 66), "careca", ()),
    "lenco":     ("pessoa", (214, 160, 120), (176, 122, 88), (150, 60, 120), (222, 150, 60), (180, 112, 36), (70, 60, 84), "lenco", ()),
    "cachos":    ("pessoa", (250, 214, 186), (220, 168, 138), (232, 178, 76), (0, 118, 190), (0, 84, 144), AZ, "cachos", ("fone",)),
    "moicano":   ("pessoa", (206, 148, 108), (168, 112, 78), (60, 40, 48), (66, 66, 84), (44, 44, 60), (90, 40, 60), "moicano", ()),
    "boina":     ("pessoa", (238, 196, 168), (204, 154, 126), (232, 232, 238), (132, 90, 60), (98, 64, 44), (58, 62, 74), "boina", ("oculos",)),
    "cadeira":   ("pessoa", (170, 112, 78), (134, 84, 56), (40, 26, 32), (214, 70, 110), (164, 44, 82), AZ, "rabo", ("cadeira",)),
    "onca":      ("bicho", (240, 184, 78), (200, 136, 44), None, (40, 120, 90), (28, 88, 66), None, "onca", ()),
    "pinguim":   ("bicho", (44, 56, 92), (30, 38, 66), None, RED, (158, 40, 53), None, "pinguim", ()),
    "tubarao":   ("bicho", (112, 146, 178), (78, 108, 142), None, (224, 118, 40), (176, 82, 24), None, "tubarao", ()),
    "dino":      ("bicho", (164, 126, 214), (122, 88, 172), None, Y, (247, 150, 23), None, "dino", ()),
    "axolote":   ("bicho", (250, 184, 202), (224, 140, 168), None, TQ, (0, 104, 110), None, "axolote", ()),
    "coruja":    ("bicho", (150, 108, 78), (112, 78, 56), None, (70, 90, 180), (48, 62, 136), None, "coruja", ()),
}
ATUAL = {"heroi": "fone", "par": "lula"}           # personagens do vídeo (o sorteio troca)

def hero(pose="parado", f=0, scale=1, flip=False, nome=None): return _hero(nome or ATUAL["heroi"], pose, f, scale, flip)

@functools.lru_cache(None)
def _hero(nome, pose, f, scale, flip):
    """Personagem do elenco. Poses: parado, corre, pula, ataca, susto, festa."""
    tipo, sk, sk2, hr, co, co2, jn, corte, extra = ELENCO[nome]; OX, OY = 5, 10
    im = Image.new("RGBA", (40, 46)); d = ImageDraw.Draw(im)
    def R(x0, y0, x1, y1, c): d.rectangle((x0 + OX, y0 + OY, x1 + OX, y1 + OY), fill=c)
    def E(x0, y0, x1, y1, c): d.ellipse((x0 + OX, y0 + OY, x1 + OX, y1 + OY), fill=c)
    def P(c, *q): d.polygon([(x + OX, y + OY) for x, y in q], fill=c)
    b = f % 2 if pose in ("corre", "parado") else 0; alegre = pose in ("festa", "ataca", "pula"); assusta = pose == "susto"
    def olhos(x1=15, x2=20, y=8, bico=False):
        if assusta:
            for x in (x1, x2): R(x - 1, y, x + 1, y + 3, WH); R(x, y + 1, x, y + 2, DK)
            if not bico: R(x1 + 1, y + 5, x2 - 1, y + 7, DK)
            return
        for x in (x1, x2): R(x, y + b, x + 1, y + 3 + b, DK); R(x, y + b, x, y + b, WH)
        if not bico:
            R(x1 + 1, y + 5 + b, x2, y + 5 + b, DK)
            if alegre: R(x1 + 1, y + 5, x2, y + 7, DK); R(x1 + 2, y + 7, x2 - 1, y + 7, RED)
    if corte == "lula":                                            # corpo próprio: manto, barbatanas e tentáculos
        for i in range(6):
            x = 4 + i * 4; w = (i + f) % 2 if pose in ("corre", "parado") else i % 2; up = pose in ("festa", "susto") and i in (0, 5)
            if up: R(x - 2 if i == 0 else x + 2, 10, x if i == 0 else x + 4, 24, sk2)
            elif pose == "ataca" and i == 5: R(x, 21, x + 6, 23, sk)
            elif pose == "pula": R(x, 23, x + 2, 29 + w, sk if i % 2 else sk2); R(x - 1, 29 + w, x + 1, 30 + w, sk2)
            else: R(x, 23, x + 2, 32, sk if i % 2 else sk2); R(x + 2 * w - 1, 32, x + 2 * w + 1, 34, sk if i % 2 else sk2)
        P(sk2, (14, -8 + b), (0, 5 + b), (28, 5 + b)); P(sk, (14, -9 + b), (5, 4 + b), (23, 4 + b))
        E(4, -2 + b, 24, 26, sk); R(5, 15, 7, 21, sk2); R(9, -2 + b, 10, 2 + b, (255, 170, 156)); R(8, 21, 9, 22, sk2); R(12, 23, 13, 24, sk2)
        P(WH, (10, 16 + b), (12, 18 + b), (10, 20 + b), (8, 18 + b)); olhos(14, 20, 9)
        return _fim(im, scale, flip)
    pe, sola = (WH, RED) if tipo == "pessoa" else (sk2, sk2); jn = jn or sk
    if corte == "gato":                                            # rabos ficam atrás do corpo
        w = f % 2; R(2, 22 - w, 8, 24 - w, sk); R(0, 13 - w, 2, 24 - w, sk); R(0, 11 - w, 2, 14 - w, WH)
    elif corte == "tucano": P(sk, (8, 24), (1, 31), (4, 32), (10, 28))
    elif corte == "dino": P(sk, (8, 22), (-2, 30), (-4, 34), (3, 34), (10, 29))
    if "cadeira" in extra:                                         # cadeira de rodas esportiva
        g = f % 2 if pose == "corre" else 0; R(5, 17 + b, 7, 27, (90, 105, 136)); R(7, 26, 21, 28, jn); R(19, 27, 22, 31, jn); R(19, 31, 24, 33, pe); R(19, 33, 24, 33, sola); R(5, 28, 20, 29, (90, 105, 136)); E(18, 31, 21, 34, GRY)
    elif pose == "corre":
        l = [((9, 27, 12, 31), (6, 30, 10, 32)), ((11, 27, 14, 32), (11, 32, 16, 34)), ((16, 27, 19, 31), (18, 30, 22, 32)), ((12, 27, 15, 32), (12, 32, 17, 34))]
        for q in ((f + 2) % 4, f % 4): R(*l[q][0], jn); R(*l[q][1], pe); R(l[q][1][0], l[q][1][3], l[q][1][2], l[q][1][3], sola)
    elif pose in ("pula", "festa"):
        R(9, 27, 12, 30, jn); R(6, 30, 11, 32, pe); R(6, 32, 11, 32, sola); R(16, 26, 20, 29, jn); R(19, 28, 24, 30, pe); R(19, 30, 24, 30, sola)
    else:
        for x in (9, 16): R(x, 27, x + 3, 32, jn); R(x, 32, x + 5, 34, pe); R(x, 34, x + 5, 34, sola)
    ch = "cadeira" in extra; R(8, 17 + b, 20, 27, co); R(8, 25, 20, 27, co2); R(8, 17 + b, 9, 27, co2); R(12, 23, 17, 25, co2)       # moletom e bolso
    P(WH, (14, 18 + b), (16, 20 + b), (14, 22 + b), (12, 20 + b))                                      # estrela da marca
    if pose == "ataca": R(18, 18, 26, 21, co); R(26, 18, 28, 21, sk)
    elif pose in ("festa", "susto"): R(21, 10, 24, 20, co); R(21, 7, 24, 10, sk); R(4, 10, 7, 20, co); R(4, 7, 7, 10, sk)
    elif pose == "pula": R(20, 14, 25, 18, co); R(24, 11, 27, 14, sk)
    else:
        s = (f % 4 in (0, 3)) if pose == "corre" else 0
        R(12 + 4 * s, 20 + b, 15 + 5 * s, 25 + b, co2); R(13 + 5 * s, 25 + b, 16 + 5 * s, 27 + b, sk)
    if ch:
        d.ellipse((3 + OX, 22 + OY, 15 + OX, 34 + OY), outline=GRY, width=2); R(8, 27, 10, 29, Y)
        for q in (((9, 24), (9, 32)), ((5, 28), (13, 28))) if not g else (((6, 25), (12, 31)), ((12, 25), (6, 31))): d.line([(x + OX, y + OY) for x, y in q], fill=GRY)
    if tipo == "pessoa":
        if corte == "black": E(-1, -8 + b, 26, 16 + b, hr); [R(x, y + b, x + 1, y + b, (66, 46, 54)) for x, y in ((3, -1), (8, -5), (14, -6), (20, -3), (1, 5), (11, -2), (17, -1))]
        elif corte == "rabo": E(-3, 2 + b, 6, 12 + b, hr); R(-3, 8 + b, 1, 17 + b, hr); R(3, 5 + b, 5, 8 + b, Y)
        elif corte == "coque": E(-1, -3 + b, 9, 7 + b, hr); R(5, 0 + b, 6, 5 + b, RED)
        elif corte == "cachos": [E(x, y + b, x + 9, y + 9 + b, hr) for x, y in ((0, 2), (1, 8), (2, -4), (9, -6), (16, -3))]
        elif corte == "moicano": P((255, 90, 150), (4, 4 + b), (3, -5 + b), (8, -3 + b), (10, -9 + b), (14, -4 + b), (18, -8 + b), (19, 3 + b))
        R(6, 4 + b, 22, 16 + b, sk); R(6, 14 + b, 22, 16 + b, sk2)                                      # cabeça
        if corte in ("curto", "rabo", "coque"):
            R(5, 1 + b, 22, 5 + b, hr); R(4, 3 + b, 9, 12 + b if corte == "curto" else 9 + b, hr); R(19, 5 + b, 23, 6 + b, hr); R(8, 0 + b, 18, 1 + b, hr)
        elif corte == "black": R(4, 0 + b, 23, 5 + b, hr); R(3, 4 + b, 8, 11 + b, hr)
        elif corte == "franja": R(5, 0 + b, 22, 6 + b, hr); R(3, 2 + b, 9, 18 + b, hr); R(22, 3 + b, 23, 12 + b, hr); R(12, 1 + b, 17, 1 + b, (74, 66, 104))
        elif corte == "trancas":
            R(5, 0 + b, 22, 5 + b, hr); R(4, 2 + b, 9, 10 + b, hr); [R(x, 0 + b, x, 4 + b, (84, 56, 62)) for x in (9, 13, 17, 21)]
            for x in (1, 5):
                for k in range(5): R(x + k % 2, 7 + k * 3 + b, x + 2 + k % 2, 9 + k * 3 + b, hr if k % 2 else (84, 56, 62))
                R(x, 22 + b, x + 2, 23 + b, Y)
        elif corte == "bone": R(5, 6 + b, 8, 11 + b, hr); R(5, -1 + b, 22, 5 + b, Y); R(8, -2 + b, 18, -1 + b, Y); R(5, 4 + b, 22, 5 + b, (247, 150, 23)); R(0, 4 + b, 6, 6 + b, (247, 150, 23)); R(13, 0 + b, 16, 2 + b, WH)
        elif corte == "careca": R(7, 1 + b, 21, 4 + b, sk); R(9, 0 + b, 19, 0 + b, sk); R(16, 2 + b, 18, 2 + b, (156, 104, 78)); R(6, 9 + b, 8, 16 + b, hr); R(8, 14 + b, 21, 17 + b, hr)
        elif corte == "lenco": R(6, -1 + b, 21, 5 + b, hr); R(4, 1 + b, 10, 18 + b, hr); R(8, 16 + b, 21, 19 + b, hr); R(22, 3 + b, 23, 16 + b, hr); R(7, 0 + b, 8, 17 + b, (188, 92, 156)); R(10, 17 + b, 18, 17 + b, (188, 92, 156))
        elif corte == "cachos": [E(x, y + b, x + 6, y + 6 + b, hr) for x, y in ((4, 0), (9, -1), (14, 0), (18, 0), (3, 5))]; [R(x, y + b, x + 1, y + b, (250, 212, 128)) for x, y in ((6, -2), (13, -4), (19, -1), (3, 5))]
        elif corte == "moicano": R(6, 2 + b, 21, 4 + b, hr); R(6, 5 + b, 8, 9 + b, hr); R(8, 13 + b, 8, 14 + b, GRY)
        elif corte == "boina": R(5, 5 + b, 8, 11 + b, hr); R(4, -1 + b, 20, 4 + b, (98, 106, 122)); R(6, -2 + b, 17, -1 + b, (98, 106, 122)); R(14, 4 + b, 25, 5 + b, (70, 76, 92))
        if corte == "boina": R(15, 12 + b, 22, 12 + b, hr)
        if corte == "bone": R(14, 15 + b, 21, 16 + b, hr)                                               # barba curta
        if "fone" in extra:
            t = -8 if corte == "black" else 0; R(9, t + b, 11, 7 + b, (240, 240, 240)); R(7, 7 + b, 12, 13 + b, DK); R(8, 8 + b, 11, 12 + b, Y if co != Y or nome == "fone" else WH)
        olhos()
        if "oculos" in extra and not assusta:
            for x in (14, 19): d.rectangle((x + OX - 1, 7 + b + OY, x + OX + 3, 12 + b + OY), outline=(240, 240, 240))
            R(9, 9 + b, 12, 9 + b, (240, 240, 240))
        if nome in ("trancas", "vovo"): R(8, 13 + b, 8, 14 + b, Y)                                       # brinco
    elif corte == "capivara":
        R(6, 0 + b, 9, 4 + b, sk2); R(5, 3 + b, 20, 16 + b, sk); R(17, 6 + b, 26, 16 + b, sk); R(22, 6 + b, 26, 9 + b, sk2); R(25, 7 + b, 25, 8 + b, DK); R(5, 14 + b, 26, 16 + b, sk2)
        R(5, 3 + b, 20, 4 + b, (188, 132, 84)); olhos(13, 18, 6, True); R(20, 13 + b, 25, 13 + b, DK)
        if alegre or assusta: R(20, 13 + b, 24, 15 + b, DK)
        E(9, -5 + b, 16, 2 + b, (246, 140, 40)); R(12, -6 + b, 13, -5 + b, GRN)                          # laranja na cabeça
    elif corte == "gato":
        P(sk, (4, 5 + b), (5, -4 + b), (11, 2 + b)); P(sk, (17, 2 + b), (23, -4 + b), (24, 5 + b)); P((246, 157, 176), (6, 3 + b), (6, -1 + b), (9, 2 + b)); P((246, 157, 176), (20, 2 + b), (22, -1 + b), (22, 3 + b))
        R(4, 3 + b, 24, 16 + b, sk); R(4, 14 + b, 24, 16 + b, sk2); [R(x, 3 + b, x + 1, 6 + b, sk2) for x in (10, 14, 18)]; R(13, 12 + b, 23, 15 + b, WH); olhos(14, 20, 7); R(17, 11 + b, 19, 11 + b, (246, 117, 122))
        R(0, 11 + b, 4, 11 + b, WH); R(0, 14 + b, 4, 14 + b, WH)
    elif corte == "sapo":
        E(5, -4 + b, 14, 6 + b, sk); E(15, -4 + b, 24, 6 + b, sk); E(7, -2 + b, 13, 4 + b, WH); E(17, -2 + b, 23, 4 + b, WH); R(10, 0 + b, 12, 2 + b, DK); R(20, 0 + b, 22, 2 + b, DK)
        R(3, 4 + b, 25, 15 + b, sk); R(5, 15 + b, 23, 16 + b, sk2); R(8, 11 + b, 24, 11 + b, DK); R(7, 10 + b, 7, 10 + b, DK); R(5, 6 + b, 7, 7 + b, sk2); R(9, 5 + b, 10, 6 + b, sk2)
        if alegre or assusta: R(11, 11 + b, 22, 14 + b, DK); R(14, 13 + b, 20, 14 + b, RED)
    elif corte == "et":
        R(8, -5 + b, 8, 1 + b, sk2); R(20, -5 + b, 20, 1 + b, sk2); R(7, -7 + b, 9, -5 + b, Y); R(19, -7 + b, 21, -5 + b, Y)
        E(3, 0 + b, 25, 17 + b, sk); R(8, 1 + b, 12, 2 + b, (200, 240, 230)); E(9, 5 + b, 14, 12 + b, DK); E(18, 5 + b, 23, 12 + b, DK); R(11, 6 + b, 12, 7 + b, WH); R(20, 6 + b, 21, 7 + b, WH)
        R(15, 14 + b, 18, 14 + b if not (alegre or assusta) else 16 + b, DK)
    elif corte == "onca":
        E(3, -4 + b, 11, 4 + b, sk); E(17, -4 + b, 25, 4 + b, sk); E(5, -2 + b, 9, 2 + b, DK); E(19, -2 + b, 23, 2 + b, DK); R(4, 1 + b, 24, 16 + b, sk); R(4, 14 + b, 24, 16 + b, sk2)
        [(R(x, y + b, x + 2, y + 1 + b, (96, 58, 36)), R(x + 1, y + b, x + 1, y + b, sk2)) for x, y in ((6, 4), (10, 2), (15, 3), (20, 2), (5, 9), (8, 12), (10, 7))]
        R(13, 11 + b, 23, 15 + b, WH); olhos(14, 20, 6); R(17, 10 + b, 19, 11 + b, (96, 58, 36))
    elif corte == "pinguim":
        E(4, -2 + b, 24, 18 + b, sk); R(9, -1 + b, 13, 0 + b, (84, 100, 144)); E(10, 3 + b, 23, 16 + b, WH); olhos(13, 19, 6, True); P((247, 150, 23), (16, 10 + b), (27, 11 + b), (16, 14 + b))
        if alegre or assusta: P((158, 40, 53), (16, 13 + b), (24, 13 + b), (16, 16 + b))
    elif corte == "tubarao":
        P(sk2, (7, 2 + b), (10, -9 + b), (17, 1 + b)); E(3, -2 + b, 27, 17 + b, sk); R(5, 6 + b, 5, 11 + b, sk2); R(7, 6 + b, 7, 11 + b, sk2); E(10, 9 + b, 26, 17 + b, WH); olhos(14, 21, 4, True)
        a = 2 if alegre or assusta else 0; R(13, 11 + b, 24, 13 + b + a, DK); [R(x, 11 + b, x + 1, 11 + b, WH) for x in (14, 17, 20, 23)]; [R(x, 13 + a + b, x, 13 + a + b, WH) for x in (15, 18, 21)]
    elif corte == "dino":
        for x, y in ((9, -1), (4, 3), (3, 9)): P((255, 120, 90), (x - 3, y + 2 + b), (x, y - 5 + b if y < 0 else y - 2 + b), (x + 4, y + 2 + b))
        R(5, 1 + b, 21, 16 + b, sk); R(18, 6 + b, 28, 16 + b, sk); R(5, 14 + b, 28, 16 + b, sk2); R(26, 7 + b, 26, 8 + b, DK); R(7, 3 + b, 9, 4 + b, sk2); R(9, 6 + b, 10, 7 + b, sk2); olhos(14, 19, 4, True)
        a = 1 if alegre or assusta else 0; R(18, 12 + b, 27, 12 + a * 2 + b, DK); [R(x, 12 + b, x, 12 + b, WH) for x in (19, 22, 25)]
    elif corte == "axolote":
        for k, y in enumerate((2, 7, 12)): w = (k + f) % 2; R(-2 + w, y - 2 + b, 5, y - 1 + b, (226, 70, 130)); R(23, y - 2 + b, 30 - w, y - 1 + b, (226, 70, 130)); R(-2 + w, y - 3 + b, 0 + w, y + b, (226, 70, 130)); R(28 - w, y - 3 + b, 30 - w, y + b, (226, 70, 130))
        E(3, -1 + b, 25, 17 + b, sk); R(7, 11 + b, 9, 12 + b, (246, 130, 160)); R(21, 11 + b, 23, 12 + b, (246, 130, 160)); R(9, 6 + b, 10, 9 + b, DK); R(20, 6 + b, 21, 9 + b, DK); R(9, 6 + b, 9, 6 + b, WH); R(20, 6 + b, 20, 6 + b, WH)
        R(12, 11 + b, 18, 11 + b, DK)
        if alegre or assusta: R(13, 11 + b, 17, 14 + b, DK); R(14, 13 + b, 16, 14 + b, RED)
    elif corte == "coruja":
        P(sk2, (4, 5 + b), (3, -5 + b), (12, 0 + b)); P(sk2, (16, 0 + b), (25, -5 + b), (24, 5 + b)); E(3, -1 + b, 25, 18 + b, sk); [R(x, 15 + b, x + 1, 15 + b, (190, 150, 112)) for x in (8, 12, 16, 20)]
        for x in (6, 15): E(x, 2 + b, x + 9, 11 + b, Y); E(x + 1, 3 + b, x + 8, 10 + b, WH); E(x + 3, 4 + b, x + 7, 8 + b, DK); R(x + 4, 5 + b, x + 4, 5 + b, WH)
        P((247, 150, 23), (13, 9 + b), (18, 9 + b), (15, 14 + b if not (alegre or assusta) else 16 + b))
    elif corte == "tucano":
        R(5, 1 + b, 19, 16 + b, sk); R(8, -1 + b, 16, 1 + b, sk); R(12, 4 + b, 20, 16 + b, WH); E(13, 4 + b, 19, 10 + b, (0, 153, 219)); R(16, 6 + b, 17, 8 + b, DK); R(16, 6 + b, 16, 6 + b, WH)
        g = 2 if alegre or assusta else 0; P((247, 150, 23), (19, 5 + b), (29, 6 + b), (33, 11 + b), (32, 13 + b), (19, 11 + b)); P(DK, (30, 7 + b), (33, 11 + b), (32, 14 + b), (30, 12 + b)); R(19, 12 + b + g, 28, 13 + b + g, (228, 118, 20))
        if g: R(19, 12 + b, 26, 13 + b, (158, 40, 53))
    return _fim(im, scale, flip)

def _fim(im, scale, flip):
    im = outline(im)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST) if scale > 1 else im

def face(d, x, y, f, mad=True):
    """Rosto bravo dos vilões."""
    for ex in (x, x + 13):
        d.rectangle((ex, y, ex + 6, y + 6), fill=WH); d.rectangle((ex + 2 + f % 2, y + 3, ex + 4 + f % 2, y + 5), fill=RED)
    if mad: d.line((x - 1, y - 3, x + 6, y), fill=DK, width=2); d.line((x + 20, y - 3, x + 13, y), fill=DK, width=2)
    d.rectangle((x + 1, y + 11, x + 18, y + 16), fill=DK)
    for i in range(4): d.rectangle((x + 2 + i * 4, y + 11, x + 4 + i * 4, y + 12 + (i + f) % 2), fill=WH)

@functools.lru_cache(None)
def icon(name, f=0, scale=1):
    if name in ELENCO:                                            # gente e bichos do elenco também servem de ícone
        im = _hero(name, "parado", f, 1, True); return im.resize((int(im.width * scale), int(im.height * scale)), Image.NEAREST)
    im = Image.new("RGBA", (44, 48)); d = ImageDraw.Draw(im); R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1, y1), fill=c)
    if name == "console":                                         # console genérico, sem marca
        R(6, 2, 37, 45, (58, 68, 102)); R(6, 2, 10, 45, (90, 105, 136)); R(33, 2, 37, 45, (38, 43, 68))
        for i in range(5): R(13, 5 + i * 2, 30, 5 + i * 2, (38, 43, 68))
        face(d, 12, 19, f); R(14, 40, 26, 41, DK); R(30, 40, 31, 41, RED if f % 2 else GRN)
    elif name == "servidor":
        R(5, 1, 38, 46, (90, 105, 136)); R(5, 1, 8, 46, GRY)
        for i in (0, 1, 6, 7):
            y = 3 + i * 5.4; R(10, int(y), 35, int(y) + 3, (38, 43, 68))
            for j in range(4): R(12 + j * 4, int(y) + 1, 13 + j * 4, int(y) + 2, (RED, Y, GRN)[(i + j + f) % 3])
        R(10, 14, 35, 33, (58, 68, 102)); face(d, 13, 16, f)
    elif name == "bug":
        for s in (0, 1):
            for i in range(3):
                x0, x1 = (8, 1) if s == 0 else (35, 42); y = 20 + i * 8; d.line((x0, y, x1, y - 4 + 5 * ((i + f) % 2)), fill=(104, 56, 108), width=2)
        d.line((15, 9, 10, 1 + f % 2), fill=(104, 56, 108), width=2); d.line((28, 9, 33, 1 + f % 2), fill=(104, 56, 108), width=2)
        d.ellipse((6, 7, 37, 45), fill=(181, 80, 136)); d.ellipse((9, 9, 24, 22), fill=(246, 117, 122)); d.ellipse((10, 11, 34, 45), fill=(181, 80, 136))
        face(d, 12, 19, f); R(18, 39, 20, 41, (104, 56, 108)); R(27, 38, 30, 41, (104, 56, 108))
    elif name == "disco":
        d.ellipse((2, 4, 41, 43), fill=(192, 203, 220)); d.pieslice((2, 4, 41, 43), 200 + f * 40, 235 + f * 40, fill=WH)
        d.pieslice((2, 4, 41, 43), 20 + f * 40, 55 + f * 40, fill=(246, 157, 176)); d.pieslice((2, 4, 41, 43), 55 + f * 40, 75 + f * 40, fill=(139, 214, 230))
        d.ellipse((14, 16, 29, 31), fill=GRY); d.ellipse((18, 20, 25, 27), fill=DK)
    elif name == "nuvem":
        for q in ((3, 18, 21, 36), (11, 8, 31, 30), (24, 17, 41, 36)): d.ellipse(q, fill=WH)
        R(11, 24, 33, 36, WH); R(9, 33, 35, 36, (192, 203, 220)); o = f % 2 * 2
        R(20, 20 + o, 24, 32 + o, Y); d.polygon([(14, 32 + o), (30, 32 + o), (22, 41 + o)], fill=Y)
    elif name == "controle":
        d.ellipse((1, 16, 18, 42), fill=GRY); d.ellipse((25, 16, 42, 42), fill=GRY); R(8, 13, 35, 32, GRY); R(8, 13, 35, 15, (192, 203, 220))
        R(8, 21, 16, 23, DK); R(11, 18, 13, 26, DK)
        for x, y, c in ((32, 18, Y), (36, 22, RED), (28, 22, (0, 153, 219)), (32, 26, GRN)): d.ellipse((x - 2, y - 2, x + 1, y + 1), fill=c)
    elif name == "cartucho":
        R(9, 8, 34, 40, GRY); R(9, 8, 11, 40, (192, 203, 220)); R(13, 12, 30, 28, Y); d.polygon([(22, 14), (28, 20), (22, 26), (16, 20)], fill=WH)
        for i in range(5): R(12 + i * 4, 34, 13 + i * 4, 40, (90, 105, 136))
    elif name == "moeda":
        w = (17, 11, 3, 11)[f % 4]; d.ellipse((21 - w, 6, 22 + w, 41), fill=Y); d.ellipse((21 - w * .7, 10, 22 + w * .7, 37), fill=(247, 150, 23)); R(20, 14, 23, 33, Y)
    elif name == "trofeu":
        d.arc((3, 7, 18, 25), 90, 270, fill=Y, width=3); d.arc((25, 7, 40, 25), 270, 90, fill=Y, width=3)
        d.pieslice((9, -10, 34, 32), 0, 180, fill=Y); R(9, 5, 34, 12, Y); R(20, 30, 23, 38, (247, 150, 23)); R(12, 38, 31, 43, (247, 150, 23)); R(13, 8, 15, 20, WH)
    elif name == "coracao":
        d.ellipse((3, 7, 22, 26), fill=RED); d.ellipse((21, 7, 40, 26), fill=RED); d.polygon([(4, 20), (39, 20), (22, 42)], fill=RED); R(9, 12, 13, 16, WH)
    elif name == "slime":
        o = f % 2 * 2; d.pieslice((2, 8 + o, 41, 80), 180, 360, fill=(62, 137, 72)); d.pieslice((4, 10 + o, 39, 78), 180, 360, fill=GRN); R(4, 40, 39, 45, GRN); R(2, 43, 41, 45, (62, 137, 72))
        R(12, 14 + o, 17, 16 + o, WH); R(10, 17 + o, 12, 19 + o, WH); face(d, 12, 23, f)
    elif name == "dragao":
        for x in (1, 32): d.polygon([(x + 5, 20), (x + (0 if x == 1 else 10), 8 + f % 2 * 5), (x + (0 if x == 1 else 10), 30)], fill=(158, 40, 53))
        d.polygon([(11, 9), (8, 0), (17, 6)], fill=(234, 212, 170)); d.polygon([(32, 9), (35, 0), (26, 6)], fill=(234, 212, 170))
        R(9, 6, 34, 36, RED); R(6, 26, 37, 38, RED); R(12, 38, 31, 46, (247, 150, 23)); [R(12, y, 31, y, (200, 104, 20)) for y in (41, 44)]; face(d, 12, 13, f); R(9, 33, 11, 34, DK); R(32, 33, 34, 34, DK)
    elif name == "olho":
        for i in range(4): x = 8 + i * 8; R(x, 36, x + 2, 42 + (i + f) % 2 * 4, (88, 50, 146))
        d.ellipse((2, 2, 41, 41), fill=(124, 77, 190)); d.ellipse((7, 7, 36, 34), fill=WH); d.ellipse((14 + f % 2 * 3, 12, 28 + f % 2 * 3, 28), fill=RED); d.ellipse((18 + f % 2 * 3, 16, 24 + f % 2 * 3, 24), fill=DK)
        d.pieslice((2, 2, 41, 34), 195, 345, fill=(88, 50, 146)); d.pieslice((8, 11, 35, 32), 180, 360, fill=WH); d.ellipse((14 + f % 2 * 3, 14, 28 + f % 2 * 3, 28), fill=RED); d.ellipse((18 + f % 2 * 3, 17, 24 + f % 2 * 3, 24), fill=DK); R(16, 37, 27, 38, DK)
    elif name == "lata":                                          # robô enferrujado
        R(21, 0, 22, 6, GRY); R(19, 0, 24, 2, RED if f % 2 else Y); R(7, 6, 36, 34, (184, 111, 80)); R(7, 6, 36, 8, (228, 166, 114)); R(2, 14, 6, 24, GRY); R(37, 14, 41, 24, GRY)
        face(d, 12, 13, f); R(12, 35, 31, 46, (116, 63, 57)); [R(x, 9, x + 1, 10, (116, 63, 57)) for x in (9, 33)]; R(15, 38, 20, 42, Y); R(23, 38, 28, 42, GRN if f % 2 else RED)
    elif name == "gema":
        d.polygon([(12, 8), (31, 8), (40, 20), (22, 43), (3, 20)], fill=TQ); d.polygon([(12, 8), (31, 8), (28, 20), (15, 20)], fill=(150, 236, 228)); d.polygon([(15, 20), (28, 20), (22, 43)], fill=(44, 196, 190)); R(10, 13, 12, 16, WH)
    elif name == "estrela":
        d.polygon([(22 + (19 if i % 2 == 0 else 8) * math.sin(i * math.pi / 5), 24 - (19 if i % 2 == 0 else 8) * math.cos(i * math.pi / 5)) for i in range(10)], fill=Y); R(18, 16, 20, 20, WH)
    elif name == "pocao":
        R(17, 3, 26, 7, (184, 111, 80)); R(18, 7, 25, 18, (192, 203, 220)); d.ellipse((6, 14, 37, 45), fill=(192, 203, 220)); d.pieslice((8, 16, 35, 43), 0, 180, fill=(214, 92, 200)); R(8, 26, 35, 30, (214, 92, 200)); R(15, 33 - f % 2 * 3, 17, 35 - f % 2 * 3, WH); R(25, 36, 27, 38, WH)
    elif name == "chave":
        d.ellipse((3, 14, 21, 32), fill=Y); d.ellipse((8, 19, 16, 27), fill=DK); R(20, 21, 41, 25, Y); R(32, 25, 35, 31, Y); R(38, 25, 41, 33, Y)
    elif name == "presente":
        R(5, 18, 38, 45, RED); R(3, 13, 40, 20, (246, 117, 122)); R(19, 13, 24, 45, Y); d.ellipse((9, 3, 21, 14), outline=Y, width=3); d.ellipse((22, 3, 34, 14), outline=Y, width=3)
    elif name == "raio": d.polygon([(25, 2), (8, 26), (20, 26), (15, 46), (36, 19), (24, 19), (31, 2)], fill=Y); d.polygon([(25, 2), (17, 14), (20, 14), (29, 2)], fill=WH)
    elif name == "espada":
        d.polygon([(38, 3), (41, 6), (18, 32), (12, 26)], fill=(192, 203, 220)); d.line((39, 5, 16, 29), fill=WH, width=2); d.line((8, 22, 22, 36), fill=Y, width=4); d.line((13, 31, 5, 40), fill=(116, 63, 57), width=5)
    elif name == "escudo": d.polygon([(4, 6), (22, 2), (39, 6), (37, 28), (22, 45), (6, 28)], fill=(192, 203, 220)); d.polygon([(8, 10), (22, 6), (35, 10), (33, 27), (22, 39), (10, 27)], fill=RX); star(d, 22, 21, 7)
    else: raise SystemExit(f"ícone desconhecido: {name}")
    im = outline(im)
    return im.resize((int(im.width * scale), int(im.height * scale)), Image.NEAREST) if scale != 1 else im

def put(im, s, cx, bottom): im.paste(s, (int(cx - s.width / 2), int(bottom - s.height)), s)

def star(d, x, y, r, c=Y):
    x, y = int(x), int(y); d.rectangle((x - r, y - 1, x + r, y + 1), fill=c); d.rectangle((x - 1, y - r, x + 1, y + r), fill=c)
    d.rectangle((x - r // 2, y - r // 2, x + r // 2, y + r // 2), fill=c); d.point((x, y), fill=WH)

def burst(d, x, y, age, seed=0, n=14, dur=0.5, cols=(Y, WH, (247, 150, 23))):
    if not 0 <= age < dur: return
    rd = random.Random(seed)
    for i in range(n):
        a, v = rd.random() * 6.28, rd.uniform(40, 110); px = x + math.cos(a) * v * age; py = y + math.sin(a) * v * age + 90 * age * age
        s = 2 if age < dur * .6 else 1; d.rectangle((px, py, px + s, py + s), fill=cols[i % len(cols)])

def box(d, x0, y0, x1, y1, fill=DK, edge=WH):
    """Janela de jogo com cantos cortados."""
    d.rectangle((x0 + 1, y0, x1 - 1, y1), fill=edge); d.rectangle((x0, y0 + 1, x1, y1 - 1), fill=edge)
    d.rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), fill=fill)

# ---------------- cenários ----------------
PAL = {"cidade": [(38, 20, 72), (84, 33, 107), (168, 52, 110), (240, 110, 88), (255, 190, 110)],
       "servidores": [(12, 14, 34), (20, 26, 56), (26, 42, 82), (28, 66, 104)],
       "caverna": [(20, 14, 34), (38, 24, 56), (62, 34, 74), (92, 46, 84)],
       "arcade": [(30, 12, 60), (54, 18, 92), (96, 28, 124), (150, 40, 140)]}
SOLO = {"cidade": ((62, 39, 49), (99, 199, 77), (38, 92, 66)), "servidores": ((30, 34, 58), (90, 105, 136), (58, 68, 102)),
        "caverna": ((48, 28, 52), (150, 90, 120), (92, 46, 84)), "arcade": ((34, 16, 60), Y, (150, 40, 140))}

@functools.lru_cache(None)
def sky(name):
    p = np.array(PAL[name], float); n = len(p) - 1; b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
    yy, xx = np.mgrid[0:GY, 0:W]; v = yy / GY * n; i = np.minimum(np.floor(v + (b[yy % 4, xx % 4] - .5) * .9 + .5).clip(0, n), n).astype(int)
    im = Image.fromarray(p[i].astype(np.uint8)).convert("RGB"); d = ImageDraw.Draw(im); rd = random.Random(4)
    if name in ("cidade", "arcade"):
        for _ in range(40): d.point((rd.randrange(W), rd.randrange(110)), fill=(255, 235, 200))
    if name == "cidade": d.ellipse((112, 120, 160, 168), fill=(255, 225, 140)); [d.line((110, y, 162, y), fill=PAL[name][3]) for y in (146, 152, 153, 158, 159, 160)]
    return im

@functools.lru_cache(None)
def layer(name, k):
    """Camadas que correm em velocidades diferentes (parallax); 360 px de largura, em laço."""
    im = Image.new("RGBA", (360, GY)); d = ImageDraw.Draw(im); rd = random.Random(f"{name}{k}"); x = 0
    if name == "cidade":
        c, lit = ((92, 36, 98), (150, 66, 110)) if k == 0 else ((48, 24, 66), (255, 199, 44))
        while x < 360:
            w = min(rd.randrange(18, 36), 360 - x); h = rd.randrange(50, 95) if k == 0 else rd.randrange(22, 62)
            d.rectangle((x, GY - h, x + w - 2, GY), fill=c)
            for wy in range(GY - h + 4, GY - 4, 7):
                for wx in range(x + 3, x + w - 5, 6):
                    if rd.random() < .35: d.rectangle((wx, wy, wx + 1, wy + 2), fill=lit)
            x += w
    elif name == "servidores":
        w = 30 if k == 0 else 45; c = (24, 34, 66) if k == 0 else (34, 44, 78); top = 70 if k == 0 else 110
        for x in range(0, 360, w):
            if k == 1 and (x // w) % 2: continue
            d.rectangle((x + 2, top, x + w - 3, GY), fill=c)
            for y in range(top + 5, GY - 6, 9):
                d.rectangle((x + 5, y, x + w - 7, y + 5), fill=(14, 18, 40))
                for j in range(3): d.rectangle((x + 7 + j * 4, y + 2, x + 8 + j * 4, y + 3), fill=rd.choice([GRN, GRN, Y, RED, (40, 60, 90)]))
    elif name == "caverna":
        c = (52, 28, 64) if k == 0 else (32, 18, 46)
        for x in range(0, 360, 24):
            h = rd.randrange(30, 80) if k == 0 else rd.randrange(14, 50); d.polygon([(x, 36), (x + 24, 36), (x + 12, 36 + h)], fill=c)
            h = rd.randrange(20, 60) if k == 0 else rd.randrange(8, 34); d.polygon([(x - 4, GY), (x + 28, GY), (x + 12, GY - h)], fill=c)
    else:
        for x in range(0, 360, 60 if k == 0 else 90):
            if k == 0: d.line((x, 40, x + 60, GY), fill=(120, 36, 140)); d.line((x + 60, 40, x, GY), fill=(120, 36, 140))
            else:
                d.rectangle((x + 10, GY - 62, x + 40, GY), fill=(44, 18, 74)); d.rectangle((x + 14, GY - 54, x + 36, GY - 34), fill=rd.choice([(0, 153, 219), (228, 59, 68), GRN]))
                d.rectangle((x + 10, GY - 28, x + 40, GY - 25), fill=Y)
    return im

@functools.lru_cache(None)
def ground(name):
    im = Image.new("RGB", (W + 240, H - GY), SOLO[name][0]); d = ImageDraw.Draw(im); rd = random.Random(7); _, a, b = SOLO[name]
    for x in range(0, W + 240, 24):                               # padrão em laço de 240 px
        d.rectangle((x, 0, x + 23, 3), fill=a); d.rectangle((x, 4, x + 23, 6), fill=b)
        for i in range(0, 24, 6): d.rectangle((x + i, 6, x + i + 2, 8), fill=b)
        for y in range(14, H - GY, 12): d.rectangle((x + (y // 12 % 2) * 12 + 2, y, x + (y // 12 % 2) * 12 + 6, y + 1), fill=tuple(int(v * 1.25) for v in SOLO[name][0]))
    for _ in range(16):                                           # pedras e gemas enterradas
        x, y, g = rd.randrange(4, 236), rd.randrange(58, H - GY - 8), rd.random(); c = Y if g < .2 else a if g < .4 else tuple(int(v * 1.35) for v in SOLO[name][0])
        for q in (x, x + 240):
            if g < .4: d.polygon([(q, y - 3), (q + 3, y), (q, y + 3), (q - 3, y)], fill=c); d.point((q - 1, y - 1), fill=WH)
            else: d.rectangle((q - 4, y - 2, q + 4, y + 2), fill=c); d.rectangle((q - 3, y - 3, q + 3, y - 3), fill=c)
    return im

def scenario(im, name, t, speed=14):
    im.paste(sky(name), (0, 0)); s = t * speed
    for k, v in ((0, .35), (1, .8)):
        l = layer(name, k); o = int(s * v) % 360; im.paste(l, (-o, 0), l)
        if o > 180: im.paste(l, (360 - o, 0), l)
    im.paste(ground(name), (-(int(s) % 240), GY))

# ---------------- cenas (im = quadro pequeno; devolvem foto em alta e tremor) ----------------
def f10(t): return int(t * 10)

def s_abertura(im, sc, lt, d, t):
    scenario(im, sc.get("cenario", "cidade"), t, 10); dr = ImageDraw.Draw(im); f = f10(t)
    k = cl(lt / 0.22); by = GY + 2 - 60 * (1 - k) ** 2; hit = lt - 0.22
    bob = abs(math.sin(lt * 5)) * 3 if hit > .5 else 0
    put(im, icon(sc["objeto"], int(t * 6) % 2, 2), 118, by - bob)
    put(im, hero("susto" if lt < 1.6 else "ataca", 0, 2), 36, GY + 2 - (max(0, math.sin(cl(hit / .4) * math.pi)) * 14 if hit > 0 else 0))
    if hit > 0: burst(dr, 96, GY, hit, 1, 18); burst(dr, 140, GY, hit, 2, 18)
    av = sc.get("aviso", "ERRO"); w = len(av) * 8 + 12
    for i, (x, y) in enumerate(((112, 100), (66, 122), (128, 142))):                # janelinhas de erro
        if lt > .45 + i * .3:
            x0 = min(x - w // 2, W - w - 4); box(dr, x0, y, x0 + w, y + 18, RED if (f // 3 + i) % 2 else (158, 40, 53)); text(im, av, x0 + w / 2, y + 6, shadow=False)
    title(im, sc["titulo"], lt + .5, 46, sc.get("destaque", ()))
    return None, 3 if 0 < hit < .25 else 0

def s_chefao(im, sc, lt, d, t):
    scenario(im, sc.get("cenario", "servidores"), t, 0); dr = ImageDraw.Draw(im); per, fly = .9, .32
    n = int(max(0, lt - .5) // per); ph = max(0, lt - .5) % per; hitage = ph - fly if lt > .5 else -1
    total = max(1, int((d - .5 - fly) // per) + 1); end = sc.get("vida", .6); done = n + (1 if hitage > 0 else 0)
    hp = 1 - (1 - end) * cl(done / total); inv = end >= 1
    put(im, hero("ataca" if ph < .2 and lt > .5 else "parado", int(t * 3) % 2, 2), 34, GY + 2)
    bx = 132 + 60 * (1 - eo(lt / .35)); b = icon(sc["chefe"], int(t * 5) % 2, 2)
    if 0 < hitage < .1 and not inv: b = Image.composite(Image.new("RGBA", b.size, WH + (255,)), b, b.getchannel("A"))
    put(im, b, bx + (3 if 0 < hitage < .12 else 0), GY + 2 - abs(math.sin(lt * 4)) * 5)
    if lt > .5:
        if ph < fly: star(dr, 64 + (110 - 64) * ph / fly, GY - 40 - 10 * math.sin(ph / fly * 3.14), 5)
        elif inv and ph < fly + .3: q = (ph - fly) / .3; star(dr, 108 - 50 * q, GY - 42 - 44 * q, 4, GRY)
        if not inv: burst(dr, 112, GY - 44, hitage, n)
    nm = sc.get("nome", "").upper(); text(im, nm, W / 2, 46, 8, RED if inv else WH)
    dr.rectangle((14, 58, 166, 68), fill=DK); dr.rectangle((16, 60, 164, 66), fill=(94, 28, 40))
    dr.rectangle((16, 60, 16 + 148 * hp * eo(lt / .4), 66), fill=RED); dr.rectangle((16, 60, 16 + 148 * hp * eo(lt / .4), 61), fill=(246, 117, 122))
    title(im, sc.get("titulo", ""), lt - .15, 78, sc.get("destaque", ()))
    return None, 2 if 0 < hitage < .1 and not inv else 0

def s_trancado(im, sc, lt, d, t):
    scenario(im, sc.get("cenario", "caverna"), t, 0); dr = ImageDraw.Draw(im); hx, hit = 96, .55
    dr.rectangle((112, GY - 92, 172, GY), fill=(38, 43, 68)); dr.rectangle((116, GY - 88, 168, GY), fill=(116, 63, 57))
    for x in (128, 141, 154): dr.line((x, GY - 88, x, GY), fill=(75, 40, 44), width=2)
    for y in (GY - 74, GY - 16): dr.rectangle((116, y, 168, y + 4), fill=GRY)
    jig = int(2 * math.sin(lt * 60)) if 0 < lt - hit < .3 else 0; x, y = 142 + jig, GY - 48
    dr.arc((x - 9, y - 16, x + 9, y + 6), 180, 360, fill=WH, width=3); dr.rectangle((x - 13, y - 5, x + 13, y + 15), fill=DK); dr.rectangle((x - 12, y - 4, x + 12, y + 14), fill=Y)
    dr.rectangle((x - 2, y + 1, x + 1, y + 9), fill=DK)
    if lt < hit: put(im, hero("corre", f10(t * 1.2) % 4, 2), -20 + (hx - 20) * lt / hit, GY + 2)
    else:
        q = cl((lt - hit) / .4); put(im, hero("susto" if lt < hit + .9 else "parado", int(t * 3) % 2, 2), hx - 20 - 36 * eo(q), GY + 2 - 22 * math.sin(q * math.pi))
        burst(dr, 108, GY - 40, lt - hit, 3)
        if int((lt - hit) * 5) % 3 < 2:
            av = sc.get("aviso", "ACESSO NEGADO"); w = len(av) * 8 + 14; box(dr, W // 2 - w // 2, 106, W // 2 + w // 2, 124, RED); text(im, av, W / 2, 112, shadow=False)
    title(im, sc.get("titulo", ""), lt, 48, sc.get("destaque", ()))
    return None, 2 if 0 < lt - hit < .15 else 0

def s_corrida(im, sc, lt, d, t):
    scenario(im, sc.get("cenario", "cidade"), t, 95); dr = ImageDraw.Draw(im); per = .8; ph = (lt % per) / per; n = int(lt // per)
    up = math.sin(cl((ph - .15) / .7) * math.pi) * 42; hx = 58
    for i in range(n, n + 3):                                     # itens chegam na hora do pulo
        x = hx + ((i + .5) * per - lt) * 130 + 4
        if lt < (i + .5) * per: put(im, icon(sc["itens"], f10(t) % (4 if sc["itens"] == "moeda" else 2)), x, GY - 58)
        elif i == n: text(im, "+1", hx + 24, GY - 96 - (lt - (i + .5) * per) * 40, 8, Y); burst(dr, hx, GY - 78, lt - (i + .5) * per, i)
    put(im, hero("pula" if up > 3 else "corre", f10(t * 1.3) % 4, 2), hx, GY + 2 - up)
    if up <= 3: [dr.rectangle((hx - 26 - j * 6, GY - 3 - (f10(t) + j) % 3, hx - 24 - j * 6, GY - 1), fill=WH) for j in range(3)]
    title(im, sc.get("titulo", ""), lt, 48, sc.get("destaque", ()))
    return None, 0

def s_foto(im, sc, lt, d, t):
    """Foto REAL dentro de uma TV de tubo; o herói comenta no balão."""
    scenario(im, sc.get("cenario", "arcade"), t, 8); dr = ImageDraw.Draw(im); fs = sc["fotos"]; seg = d / len(fs); i = min(int(lt / seg), len(fs) - 1)
    k = eo(lt / .25); oy = int(-140 * (1 - k)); x0, y0, x1, y1 = 10, 48 + oy, 170, 164 + oy
    dr.line((78, y0, 60, y0 - 12), fill=GRY, width=2); dr.line((100, y0, 118, y0 - 12), fill=GRY, width=2)
    dr.rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), fill=DK); dr.rectangle((x0, y0, x1, y1), fill=(116, 63, 57)); dr.rectangle((x0, y0, x1, y0 + 2), fill=(184, 111, 80)); dr.rectangle((x0 + 4, y0 + 5, x1 - 4, y1 - 9), fill=DK)
    dr.rectangle((x1 - 22, y1 - 6, x1 - 19, y1 - 3), fill=GRN); dr.rectangle((x1 - 14, y1 - 6, x1 - 6, y1 - 3), fill=DK)
    tl = sc.get("titulo", ""); quem = sc["_quem"]; ent = sc["_entrada"]; q = cl(lt / .3)
    if ent == 1 and q < 1: put(im, hero("corre", f10(t * 1.5) % 4, nome=quem), -16 + 38 * q, GY + 1)                     # chega correndo
    elif ent == 2 and q < 1: put(im, hero("pula", 0, nome=quem), 22, GY + 1 - 70 * (1 - q * q))                          # cai do alto
    else: put(im, hero("festa" if .3 < lt < .7 else "parado", int(t * 3) % 2, nome=quem), 22, GY + 1 - (8 * math.sin((lt - .3) / .4 * 3.14) if .3 < lt < .7 else 0))
    if tl and lt > .3:
        ls = wrap(tl, 8, 124)[:4]; h = len(ls) * 11 + 10; by = 217 - h
        dr.rectangle((40, by - 1, 176, by + h + 1), fill=DK); dr.rectangle((41, by, 175, by + h), fill=WH); dr.polygon([(41, by + h - 10), (34, by + h - 5), (41, by + h - 4)], fill=WH)
        n = int((lt - .3) * 45); hs = {norm(q) for q in sc.get("destaque", ())}; text(im, ls, 46, by + 6, 8, DK, center=False, shadow=False, gap=3, n=n)
    if sc.get("chapeu") and lt > .15:
        c = sc["chapeu"].upper(); w = len(c) * 8 + 10; dr.rectangle((W // 2 - w // 2 - 1, y0 - 9, W // 2 + w // 2 + 1, y0 + 6), fill=DK); dr.rectangle((W // 2 - w // 2, y0 - 8, W // 2 + w // 2, y0 + 5), fill=Y); text(im, c, W / 2 + 1, y0 - 5, 8, DK, shadow=False)
    p = (lt - i * seg) / seg
    return dict(path=fs[i]["arquivo"], credit=fs[i].get("credito", ""), box=((x0 + 5) * K, (y0 + 7) * K, (x1 - 5) * K, (y1 - 10) * K), p=p, age=lt - i * seg - (.12 if i == 0 else 0)), 0

def s_frase(im, sc, lt, d, t):
    """Caixa de diálogo de RPG, letra por letra."""
    scenario(im, sc.get("cenario", "servidores"), t, 0); dr = ImageDraw.Draw(im); ic = sc["icone"]
    s = sc["texto"].upper(); z, ls = fit(s, 160, 4, (16, 8)); hh = len(ls) * (z + 5) + 14; y0 = 150 - hh
    n = int(lt * max(26, len(s) / max(.8, d * .55))); talk = n < len(s)
    put(im, icon(ic, int(t * (9 if talk else 2)) % 2, 1.5), 136, GY + 2 - (f10(t) % 2 * 2 if talk else 0)); put(im, hero("parado", int(t * 3) % 2, 2), 38, GY + 2)
    k = eo(lt / .15); box(dr, 4, int(y0 + hh / 2 * (1 - k)), 175, int(y0 + hh - hh / 2 * (1 - k)))
    if k >= 1:
        dr.polygon([(128, y0 + hh), (140, y0 + hh), (134, y0 + hh + 8)], fill=WH); text(im, ls, W / 2, y0 + 9, z, WH, sc.get("destaque", ()), shadow=False, gap=5, n=n)
        if not talk and int(t * 4) % 2: dr.polygon([(162, y0 + hh - 7), (168, y0 + hh - 7), (165, y0 + hh - 4)], fill=Y)
    if sc.get("quem"): q = sc["quem"].upper(); dr.rectangle((8, y0 - 12, 14 + len(q) * 8, y0), fill=Y); text(im, q, 12, y0 - 9, 8, DK, center=False, shadow=False)
    return None, 0

def s_numero(im, sc, lt, d, t):
    scenario(im, sc.get("cenario", "arcade"), t, 8); dr = ImageDraw.Draw(im); raw = sc["valor"]; up = 1.0
    try:
        v = float(raw.replace(".", "").replace(",", ".")); dec = len(raw.split(",")[1]) if "," in raw else 0
        s = f"{v * eo(lt / up):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except ValueError: s = raw
    box(dr, 8, 48, 171, 168, DK, Y); text(im, sc.get("chapeu", "PLACAR").upper(), W / 2, 56, 8, RED if int(t * 3) % 2 else WH)
    pre, suf = sc.get("prefixo", "").strip(), sc.get("sufixo", "").strip().upper(); full = len(pre + raw)
    z = next((q for q in (48, 40, 32, 24, 16) if full * q <= 156), 8); text(im, pre + s, W / 2, 72 + (48 - z) / 2, z, Y)
    if suf: text(im, suf, W / 2, 124, 16 if len(suf) < 10 else 8, WH)
    text(im, wrap(sc.get("legenda", "").upper(), 8, 154)[:2], W / 2, 145 if suf else 132, 8, WH)
    rd = random.Random(9)
    for i in range(12):
        t0 = rd.uniform(.1, 1.6); x = rd.randrange(12, 168)
        if lt > t0: y = 172 + (lt - t0) * 70; (y < GY - 2) and dr.ellipse((x - 3, y - 4, x + 3, y + 4), fill=Y, outline=(247, 150, 23))
    jp = abs(math.sin(lt * 5)) * 10 if lt > up else 0; xa, xb = sc["_lugares"]
    jb = abs(math.sin(lt * 5 + 1.2)) * 10 if lt > up else 0; put(im, hero("festa" if jb > 2 else "parado", 0, 1, xb > 90, ATUAL["par"]), xb, GY + 1 - jb); put(im, hero("festa" if jp > 2 else "parado", 0, 1, xa > 90), xa, GY + 1 - jp)
    if lt > up: burst(dr, 40, 100, lt - up, 5, 20, .6); burst(dr, 140, 100, lt - up, 6, 20, .6)
    return None, 2 if 0 < lt - up < .15 else 0

def s_lista(im, sc, lt, d, t):
    scenario(im, sc.get("cenario", "arcade"), t, 8); dr = ImageDraw.Draw(im); its = sc["itens"]; ts = sc["_t"]
    text(im, wrap(sc.get("titulo", "").upper(), 8, 170), W / 2, 44, 8, Y); n = len(its); st = min(32, 128 // max(n, 1)); y0 = 62
    box(dr, 6, y0, 173, y0 + st * n + 8); cur = max([i for i in range(n) if lt >= ts[i]] or [0])
    for i, it in enumerate(its):
        s = (it["texto"] if isinstance(it, dict) else it).upper(); y = y0 + 5 + i * st; on = i == cur and lt >= ts[0]
        if on: dr.rectangle((10, y, 169, y + st - 3), fill=Y)
        ls = wrap(s, 8, 122)[:2]; ty = y + (st - 3) / 2 - len(ls) * 5 + 1
        text(im, ls, 28, ty, 8, DK if on else (WH if i < cur or lt < ts[0] else GRY), center=False, shadow=False, gap=2)
        if on: q = int(t * 5) % 2; dr.polygon([(14 + q, y + st / 2 - 6), (21 + q, y + st / 2 - 2), (14 + q, y + st / 2 + 2)], fill=DK)
        if i < cur or (i == cur == n - 1 and lt > ts[i] + .5): c = DK if on else GRN; yy = int(y + st / 2 - 2); dr.line((156, yy, 159, yy + 3), fill=c, width=2); dr.line((159, yy + 3, 165, yy - 4), fill=c, width=2)
    if st * n <= 96: put(im, hero("ataca" if lt - ts[cur] < .2 else "parado", int(t * 3) % 2), 90, GY + 1)
    return None, 0

def s_comparacao(im, sc, lt, d, t):
    scenario(im, sc.get("cenario", "cidade"), t, 8); dr = ImageDraw.Draw(im); its = sc["itens"]; mx = max(abs(float(i["valor"])) for i in its) or 1; n = len(its)
    title(im, sc.get("titulo", ""), lt, 46, maxlines=2)
    for i, it in enumerate(its):                                  # pilhas de moedas
        x = int(16 + 148 * (i + .5) / n); tot = max(1, round(15 * abs(float(it["valor"])) / mx)); m = int(tot * eo((lt - .3 - i * .3) / .8))
        for j in range(m): y = GY - 16 - j * 6; dr.rectangle((x - 15, y - 6, x + 15, y), fill=DK); dr.rectangle((x - 14, y - 5, x + 14, y - 1), fill=Y if i == n - 1 else GRY); dr.rectangle((x - 14, y - 5, x + 14, y - 4), fill=WH)
        text(im, it.get("texto", str(it["valor"])), x, GY - 34 - m * 6, 8, Y if i == n - 1 else WH); text(im, it["rotulo"].upper(), x, GY - 11, 8)
    return None, 0

def s_versus(im, sc, lt, d, t):
    dr = ImageDraw.Draw(im); im.paste((58, 18, 92), (0, 0, W, H)); k = eo(lt / .25); o = int(W * (1 - k)); s = int(t * 40) % 16
    dr.polygon([(0 - o, 0), (W - o, 0), (W - o, 100), (0 - o, 170)], fill=(158, 40, 73)); dr.polygon([(o, 170), (W + o, 100), (W + o, GY), (o, GY)], fill=(18, 78, 137))
    for x in range(-16, W + 16, 16): dr.rectangle((x + s, 38, x + s + 3, 39), fill=(228, 90, 110)); dr.rectangle((x - s + 16, GY - 8, x - s + 19, GY - 7), fill=(0, 153, 219))
    im.paste(ground("arcade"), (0, GY)); dr.line((0 - o, 170, W - o, 100), fill=WH, width=3); a, b = sc["a"], sc["b"]; f = int(t * 6) % 4
    put(im, icon(a["icone"], f, 1.5), 40 - o, 138); put(im, icon(b["icone"], f, 1.5), 140 + o, 214)
    for q, x, y in ((a, 118 - o, 70), (b, 56 + o, 192)): z = 16 if len(q["nome"]) <= 6 else 8; text(im, q["nome"].upper(), x, y - (z - 8) / 2, z, WH)
    if lt > .3:
        z = 48 if lt < .36 else 32; text(im, "VS", W / 2 + 1, 137 - z / 2, z, Y); burst(dr, W / 2, 135, lt - .3, 8, 24, .6)
    if sc.get("cta") and lt > .9 and int(lt * 4) % 4 < 3: text(im, sc["cta"].upper(), W / 2, 46, 8, Y)
    return None, 3 if 0 < lt - .3 < .2 else 0

def s_pergunta(im, sc, lt, d, t):
    scenario(im, sc.get("cenario", "arcade"), t, 8); dr = ImageDraw.Draw(im); text(im, "CONTINUA?", W / 2, 48, 16, WH)
    c = max(0, 9 - int(lt * 9 / max(d, 1))); text(im, str(c), W / 2, 70, 40, Y); title(im, sc.get("texto", ""), lt - .1, 122, sc.get("destaque", ()))
    for x, q, k in ((sc["_lugares"][1], ATUAL["par"], 1), (sc["_lugares"][0], None, 0)): k = (int(t * 3) + k) % 2; put(im, hero("festa" if k else "parado", 0, 1, x > 90, q), x, GY + 1 - k * 6)
    if lt > .8 and int(lt * 4) % 4 < 3: text(im, sc.get("cta", "COMENTA AÍ").upper(), W / 2, GY + 10, 8, Y)
    return None, 0

SCENES = {"abertura": s_abertura, "chefao": s_chefao, "trancado": s_trancado, "corrida": s_corrida, "foto": s_foto, "frase": s_frase,
          "numero": s_numero, "lista": s_lista, "comparacao": s_comparacao, "versus": s_versus, "pergunta": s_pergunta}

# ---------------- sorteio: não repetir personagem, vilão nem item (pedido do Lipe, 23/12) ----------------
VIRA = ("abertura", "chefao", "trancado", "corrida", "foto", "frase")       # cenas que podem ser espelhadas
VILOES = ["bug", "slime", "dragao", "olho", "lata"]
ITENS = ["moeda", "cartucho", "gema", "estrela", "pocao", "chave", "raio", "coracao"]
_pf = pathlib.Path("/mnt/project-files/automacao")
USADOS = pathlib.Path(os.environ.get("GAMES2D_USADOS") or (_pf if _pf.is_dir() else HERE) / "games2d-usados.json")

def ler_usados(): return json.loads(USADOS.read_text()) if USADOS.exists() else []

def sortear(spec, script):
    """Escolhe quem está há mais tempo sem aparecer e anota em USADOS. O mesmo roteiro mantém sempre a mesma escolha."""
    hist = ler_usados(); key = hashlib.sha1(norm(script).encode()).hexdigest()[:12]; antes = [h for h in hist if h["roteiro"] != key]
    meu = next((h for h in hist if h["roteiro"] == key), {}); rd = random.Random(key)
    def menos_usado(opcoes, campo, fora=()):
        ult = {v: i for i, h in enumerate(antes) for v in h.get(campo, [])}
        return min((o for o in opcoes if o not in fora), key=lambda o: (ult.get(o, -1), rd.random()))
    for n in [q for q in (spec.get("personagem"), spec.get("coadjuvante")) if q]:
        if n not in ELENCO: raise SystemExit(f"personagem desconhecido: {n} (use: {', '.join(ELENCO)})")
        if any(n in h.get("elenco", []) for h in antes[-3:]): print(f"AVISO: '{n}' apareceu nos últimos 3 vídeos de games; prefira deixar o sorteio escolher")
    el = meu.get("elenco") or []
    heroi = spec.get("personagem") or (el[0] if el else None)
    if not heroi:                                                 # alterna gente e bicho em relação ao vídeo anterior
        tipo = ELENCO[antes[-1]["elenco"][0]][0] if antes and antes[-1].get("elenco") else None
        heroi = menos_usado([n for n in ELENCO if ELENCO[n][0] != tipo], "elenco")
    par = spec.get("coadjuvante") or (el[1] if len(el) > 1 and el[1] != heroi else None) or menos_usado([n for n in ELENCO if ELENCO[n][0] != ELENCO[heroi][0]], "elenco", (heroi,))
    vl, it = list(meu.get("viloes", [])), list(meu.get("itens", [])); vilao = vl[0] if vl else menos_usado(VILOES, "viloes"); item = it[0] if it else menos_usado(ITENS, "itens")
    for sc in spec["cenas"]:
        for tipo, campo, v in (("abertura", "objeto", vilao), ("chefao", "chefe", vilao), ("corrida", "itens", item), ("frase", "icone", par)):
            if sc["tipo"] == tipo: sc.setdefault(campo, v)
    cenas = spec["cenas"]; todos = lambda t, c: [s[c] for s in cenas if s["tipo"] == t]
    novo = {"data": meu.get("data") or time.strftime("%Y-%m-%d", time.gmtime(time.time() - 3 * 3600)), "roteiro": key, "titulo": next((s["titulo"] for s in cenas if s.get("titulo")), ""), "elenco": [heroi, par],
            "viloes": sorted(set([vilao] + [v for v in todos("abertura", "objeto") + todos("chefao", "chefe") if v in VILOES]), key=lambda v: v != vilao), "itens": [item] + [v for v in todos("corrida", "itens") if v != item]}
    if novo != meu:
        hist = [novo if h["roteiro"] == key else h for h in hist] + ([] if meu else [novo])
        USADOS.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    ATUAL.update(heroi=heroi, par=par)
    lado, ft = rd.randrange(2), rd.randrange(2); ent = rd.randrange(3); lug = [(36, 144), (90, 38), (142, 90), (144, 36), (38, 90), (90, 142)]; rd.shuffle(lug); k = {True: lado, False: rd.randrange(2)}
    for sc in spec["cenas"]:                                      # posições: fotos e cenas de ação trocam de lado cada uma na sua vez
        if sc["tipo"] in VIRA:
            sc["_vira"] = {"esquerda": False, "direita": True}.get(sc.get("lado"), bool(k[sc["tipo"] == "foto"] % 2)); k[sc["tipo"] == "foto"] += 1
        if sc["tipo"] == "foto": sc["_quem"] = (heroi, par)[ft % 2]; sc["_entrada"] = ent % 3; ft += 1; ent += 1
        if sc["tipo"] in ("numero", "pergunta"): sc["_lugares"] = lug[0]; lug.append(lug.pop(0))
    print(f"elenco: {heroi} + {par} | vilão: {vilao} | item: {item}  (para fixar: \"personagem\" e \"coadjuvante\" no spec)")

def folha(out):
    """Imagem com todo o elenco, vilões e itens, para escolher."""
    im = Image.new("RGB", (W, 364), (38, 20, 72)); n = 0
    def grade(titulo, nomes, y, col, fn, dy, escala=1):
        text(im, titulo, W / 2, y, 8, Y); y += 14
        for i, q in enumerate(nomes): s = fn(q); put(im, s, W / col * (i % col + .5), y + dy * (i // col + 1) - 4)
        return y + dy * -(-len(nomes) // col) + 4
    y = grade("ELENCO", ELENCO, 6, 5, lambda q: hero("parado", 0, 1, nome=q), 48)
    y = grade("VILÕES", VILOES, y, 5, lambda q: icon(q, 0, .75), 40); grade("ITENS", ITENS, y, 8, lambda q: icon(q, 0, .45), 26)
    im.resize((W * K, 364 * K), Image.NEAREST).save(out)

# ---------------- som 8-bit (sintetizado aqui, sem direito autoral de terceiros) ----------------
def tone(fr, dur, duty=.5, vol=.5, end=None, dec=6):
    n = int(SR * dur); f = np.linspace(fr, end or fr, n); ph = np.cumsum(f) / SR % 1; tt = np.arange(n) / SR
    return (np.where(ph < duty, 1.0, -1.0)) * np.exp(-tt * dec) * vol * np.minimum(1, tt * 400) * np.minimum(1, (dur - tt) * 300)

def noise(dur, vol=.5, dec=14, hold=6):
    n = int(SR * dur); r = np.random.default_rng(3).uniform(-1, 1, n // hold + 1).repeat(hold)[:n]; return r * np.exp(-np.arange(n) / SR * dec) * vol

SFX = {"moeda": lambda: np.concatenate([tone(988, .07, .5, .4, dec=1), tone(1319, .25, .5, .4, dec=9)]), "pulo": lambda: tone(260, .16, .25, .35, 620, 4),
       "tiro": lambda: tone(1200, .12, .25, .28, 400, 8), "hit": lambda: noise(.18, .6), "queda": lambda: noise(.4, .9, 9, 14), "nao": lambda: tone(150, .3, .5, .45, 110, 4),
       "cursor": lambda: tone(660, .07, .5, .35, 880, 8), "troca": lambda: tone(300, .13, .25, .2, 900, 5),
       "vitoria": lambda: np.concatenate([tone(x, .08, .5, .38, dec=2) for x in (523, 659, 784)] + [tone(1047, .3, .5, .38, dec=6)])}

def events(sc, d):
    k = sc["tipo"]
    if k == "abertura": return [(.2, "queda")] + [(.45 + i * .3, "nao") for i in range(3)]
    if k == "chefao": return [e for i in range(int((d - .5) // .9) + 1) for e in ((.5 + i * .9, "tiro"), (.82 + i * .9, "nao" if sc.get("vida", .6) >= 1 else "hit"))]
    if k == "trancado": return [(.55, "queda"), (.8, "nao")]
    if k == "corrida": return [e for i in range(int(d // .8)) for e in ((i * .8 + .1, "pulo"), (i * .8 + .4, "moeda"))]
    if k == "numero": return [(x * .1, "cursor") for x in range(1, 10)] + [(1.0, "vitoria")]
    if k == "lista": return [(x, "cursor") for x in sc["_t"]] + [(sc["_t"][-1] + .5, "moeda")]
    if k == "frase": n = len(sc["texto"]) / max(26, len(sc["texto"]) / max(.8, d * .55)); return [(x * .09, "letra") for x in range(int(n / .09))]
    if k == "comparacao": return [(.3 + i * .12, "moeda") for i in range(5)]
    if k == "versus": return [(.3, "queda"), (.5, "vitoria")]
    if k == "pergunta": return [(.05, "vitoria")]
    return [(.02, "troca")]

def sfx_track(scenes, D, path):
    a = np.zeros(int(SR * (D + 1))); bank = {k: v() for k, v in SFX.items()}; bank["letra"] = tone(520, .03, .5, .16, dec=4)
    for i, (s0, s1, sc) in enumerate(scenes):
        for lt, n in ([(0, "troca")] if i else []) + events(sc, s1 - s0):
            if lt < s1 - s0: p = int((s0 + lt) * SR); w = bank[n][:len(a) - p]; a[p:p + len(w)] += w
    save(np.clip(a, -1, 1), path)

def save(a, path):
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32000).astype("<i2").tobytes())

def compose(path, reps=4):
    """Trilha 8-bit própria (Lá menor, 132 bpm): baixo, arpejo, melodia e bateria."""
    b = 60 / 132; st = b / 4; hz = lambda m: 440 * 2 ** ((m - 69) / 12); bars = [(45, 0), (41, 1), (48, 1), (43, 1)] * 2; L = int(SR * b * 4 * 8); a = np.zeros(L + SR)
    mel = [76, 0, 72, 0, 69, 0, 72, 74, 72, 0, 69, 0, 65, 0, 69, 0, 67, 0, 72, 0, 76, 0, 74, 72, 74, 0, 71, 0, 67, 0, 71, 0,
           76, 0, 76, 79, 81, 0, 76, 0, 77, 0, 76, 0, 72, 0, 69, 0, 72, 0, 74, 0, 76, 0, 79, 0, 74, 0, 74, 76, 74, 0, 71, 0]
    def add(w, s): p = int(s * SR); a[p:p + len(w)] += w
    for bi, (root, maj) in enumerate(bars):
        ch = [root + 12, root + 12 + (4 if maj else 3), root + 19, root + 24]
        for i in range(16):
            s = (bi * 16 + i) * st; add(tone(hz(ch[i % 4] + 12), st * .9, .25, .10, dec=12), s)
            if i % 2 == 0:
                add(tone(hz(root - (0 if i % 4 else 12) + 0), st * 1.8, .5, .22, dec=5), s); m = mel[(bi * 8 + i // 2) % 64]
                if m: add(tone(hz(m), st * 1.9, .5, .15, dec=5), s)
            if i % 8 == 0: add(tone(150, .12, .5, .4, 45, 16), s)
            if i % 8 == 4: add(noise(.12, .22, 26, 3), s)
            if i % 4 == 2: add(noise(.04, .10, 60, 1), s)
    a[:SR] += a[L:L + SR]; a = np.tile(a[:L], reps); a = a / np.abs(a).max() * .8
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        save(a, f.name); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f.name, "-af", "lowpass=f=7000", "-b:a", "96k", path], check=True)

# ---------------- cabeçalho, legenda e montagem ----------------
@functools.lru_cache(None)
def big(s, size, color):
    im = Image.new("RGBA", (len(s) * size, size * 13 // 8)); d = ImageDraw.Draw(im); d.fontmode = "1"; glyphs(d, 0, size * 3 // 8, s, size, color); return im

def header(rotulo):
    im = Image.new("RGBA", (W * K, 210)); lg = Image.open(LOGO).convert("RGBA").resize((108, 108), Image.LANCZOS); m = Image.new("L", (432, 432)); ImageDraw.Draw(m).ellipse((0, 0, 431, 431), fill=255)
    lg.putalpha(m.resize((108, 108), Image.LANCZOS)); im.alpha_composite(lg, (48, 60))
    for ox, oy, c1, c2 in ((4, 4, DK, DK), (0, 0, WH, Y)): im.alpha_composite(big("Percepção I.A", 32, c1), (176 + ox, 64 + oy)); im.alpha_composite(big(rotulo.upper(), 24, c2), (176 + ox, 116 + oy))
    return im

@functools.lru_cache(256)
def caption(txt):
    z = 56; ls = wrap(txt.upper(), z, 960); im = Image.new("RGBA", (W * K, len(ls) * 100 + 20)); d = ImageDraw.Draw(im)
    for i, l in enumerate(ls):
        w = len(l) * z; x = (W * K - w) // 2; y = 6 + i * 100
        d.rectangle((x - 18, y + 8, x + w + 26, y + 92), fill=DK); d.rectangle((x - 26, y, x + w + 18, y + 84), fill=Y); s = big(l, z, DK); im.alpha_composite(s, (x, y + 2))
    return im

_ph = {}
def photo(hi, p):
    x0, y0, x1, y1 = p["box"]; w, h = x1 - x0, y1 - y0
    if y1 <= 0 or p["age"] < 0: return
    if p["path"] not in _ph:
        s = Image.open(p["path"]).convert("RGB"); q = max(w * 1.14 / s.width, h * 1.14 / s.height); _ph[p["path"]] = s.resize((math.ceil(s.width * q), math.ceil(s.height * q)), Image.LANCZOS)
    s = _ph[p["path"]]; z = 1.13 - .11 * cl(p["p"]); cw, ch = w * z, h * z; cx, cy = s.width / 2, s.height / 2
    im = s.resize((w, h), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    if p["age"] < .45: m = max(2, int(60 * (1 - p["age"] / .45))); im = im.resize((max(1, w // m), max(1, h // m)), Image.BOX).resize((w, h), Image.NEAREST)   # foto "carrega" em pixels
    hi.paste(im, (x0, y0))
    if p["credit"]:
        f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 22); d = ImageDraw.Draw(hi); tw = d.textlength(p["credit"], font=f)
        d.rectangle((x1 - tw - 20, y1 - 36, x1, y1), fill=(0, 0, 0)); d.text((x1 - tw - 10, y1 - 32), p["credit"], font=f, fill=(235, 235, 235))

def find(words, phrase, after=0.0):
    ph = [norm(x) for x in phrase.split()]
    for i in range(len(words) - len(ph) + 1):
        if words[i][1] >= after - .01 and all(words[i + k][0] == ph[k] for k in range(len(ph))): return words[i][1]
    raise SystemExit(f"trecho não achado na fala: {phrase!r} (use palavras exatas do roteiro, sem as tags)")

def word_times(script, audio, dur, real=None):
    chunks, words, i = vm.timings(script, audio, dur), [], 0
    if real:
        n = sum(len(c[0].split()) for c in chunks)
        if n != len(real): raise SystemExit(f"'tempos' tem {len(real)} valores e a fala tem {n} palavras")
        st = []
        for c in chunks: w = c[0].split(); st.append(real[i]); words += [(norm(x), real[i + k]) for k, x in enumerate(w)]; i += len(w)
        return [(c[0], a, b) for c, a, b in zip(chunks, st, st[1:] + [dur])], words
    for txt, a, b in chunks:
        ws = txt.split(); L = sum(len(w) + 1 for w in ws); t = a
        for w in ws: words.append((norm(w), t)); t += (b - a) * (len(w) + 1) / L
    return chunks, words

def render(spec_path, out):
    spec = json.load(open(spec_path)); root = pathlib.Path(spec_path).resolve().parent
    P = lambda p: str(p if os.path.isabs(p) or os.path.exists(p) else root / p)
    script = spec["script"]
    if script.endswith(".txt"): script = open(P(script)).read()
    sortear(spec, re.sub(r"\[[^\]]*\]", "", script))
    voice = P(spec["audio"]); music = P(spec["trilha"]) if spec.get("trilha") else str(HERE / "trilha/games-8bit.mp3")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice], capture_output=True, text=True, check=True).stdout); D = dur + .6
    chunks, words = word_times(script.strip(), voice, dur, spec.get("tempos")); starts, after = [], 0.0
    for i, sc in enumerate(spec["cenas"]):
        if sc["tipo"] not in SCENES: raise SystemExit(f"cena desconhecida: {sc['tipo']}")
        for f in sc.get("fotos", []): f["arquivo"] = P(f["arquivo"])
        s = find(words, sc["de"], after) if i else 0.0; starts.append(max(0, s - .12)); after = s
    scenes = [(s, e, sc) for s, e, sc in zip(starts, starts[1:] + [D], spec["cenas"])]
    for s, e, sc in scenes:
        if sc["tipo"] == "lista":
            n = len(sc["itens"]); sc["_t"] = [max(0, find(words, it["de"], s) - s - .05) if isinstance(it, dict) and it.get("de") else .4 + i * min(.9, (e - s - .8) / n) for i, it in enumerate(sc["itens"])]
    hd = header(spec.get("rotulo", "GAMES")); only = os.environ.get("ONLY"); tmp = tempfile.mkdtemp(); enc = None
    if not only:
        sfx_track(scenes, D, f"{tmp}/sfx.wav")
        af = (f"[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,apad,atrim=0:{D:.2f},asplit=3[vz][k1][k2];"
              f"[2:a]aresample=44100,volume={spec.get('volume_trilha', -16)}dB,afade=t=in:d=0.5,afade=t=out:st={D - 1.5:.2f}:d=1.5[m0];[m0][k1]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=400[m1];"
              f"[3:a]lowpass=f=8000,volume=-6dB,atrim=0:{D:.2f}[s0];[s0][k2]sidechaincompress=threshold=0.05:ratio=2:attack=10:release=200[s1];"
              f"[vz][m1][s1]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.89[a]")
        enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W * K}x{H * K}", "-r", str(FPS), "-i", "-", "-i", voice,
            "-stream_loop", "-1", "-t", f"{D:.2f}", "-i", music, "-i", f"{tmp}/sfx.wav", "-filter_complex", af, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{D:.2f}", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    rd = random.Random(1); TW, TH = 9, 16; order = [[(x + y) / (TW + TH) * .7 + rd.random() * .3 for x in range(TW)] for y in range(TH)]; TR = .26
    def scene_img(j, t):
        s0, s1, sc = scenes[j]; im = Image.new("RGB", (W, H)); cena = lambda im: SCENES[sc["tipo"]](im, sc, t - s0, s1 - s0, t); ph, shake = espelhar(im, cena) if sc.get("_vira") else cena(im)
        if shake: im = ImageChops.offset(im, int(shake * math.sin(t * 95)), int(shake * math.cos(t * 80)))
        hi = im.resize((W * K, H * K), Image.NEAREST)
        if ph: photo(hi, ph)
        return hi
    for fi in ([int(float(x) * FPS) for x in only.split(",")] if only else range(int(D * FPS))):
        t = fi / FPS; idx = max(i for i, s in enumerate(starts) if s <= t); hi = scene_img(idx, t); k = (t - starts[idx]) / TR
        if idx and k < 1:                                         # troca de fase em blocos
            old = scene_img(idx - 1, starts[idx] - 1 / FPS); m = Image.new("L", (TW, TH)); m.putdata([255 if order[y][x] > k else 0 for y in range(TH) for x in range(TW)]); hi.paste(old, (0, 0), m.resize(hi.size, Image.NEAREST))
        hi.paste(hd, (0, 0), hd); d = ImageDraw.Draw(hi)
        txt = f"x{sum(1 for q in words if q[1] <= t):03d}"; c = icon("moeda", int(t * 8) % 4).resize((44, 48), Image.NEAREST); hi.paste(c, (846, 82), c)   # moedas = palavras faladas
        for o, col in ((4, DK), (0, WH)): b = big(txt, 32, col); hi.paste(b, (900 + o, 82 + o), b)
        for tx, a, b in chunks:
            if a <= t < b: s = caption(tx); hi.paste(s, (0, 1450 - (14 if t - a < .05 else 6 if t - a < .1 else 0)), s); break
        d.rectangle((0, H * K - 18, W * K, H * K), fill=DK); d.rectangle((0, H * K - 12, int(W * K * t / D) // K * K, H * K), fill=Y)
        if only: hi.save(f"/tmp/quadro_{t:05.1f}.jpg", quality=85)
        else: enc.stdin.write(hi.tobytes())
    if only: print("quadros em /tmp/quadro_*.jpg"); return
    enc.stdin.close()
    if enc.wait() != 0: sys.exit("ffmpeg falhou")
    print("ok", out, f"{D:.1f}s", [f"{s:.1f}" for s in starts])

if __name__ == "__main__":
    if sys.argv[1] == "trilha": compose(sys.argv[2])
    elif sys.argv[1] == "elenco": folha(sys.argv[2]); print("nomes:", ", ".join(ELENCO)); [print(h["data"], h["titulo"], h["elenco"], h["viloes"], h["itens"]) for h in ler_usados()[-8:]]
    else: render(sys.argv[1], sys.argv[2])
