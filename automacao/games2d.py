"""Vídeo vertical de GAMES em animação 2D pixel art (estilo próprio, pedido do Lipe em 22/12).
Herói próprio do canal (moletom amarelo e fone), cenários de fase, chefão, menu, placar e efeitos sonoros 8-bit.
Tudo é desenhado e sintetizado aqui: sem personagem, logo ou som de jogo real (direito autoral).

Uso: python3 automacao/games2d.py spec.json saida.mp4
     ONLY=1,8.5,20 python3 automacao/games2d.py spec.json x.mp4   -> só salva esses quadros em /tmp/quadro_*.jpg

Aceita o MESMO spec do motion_noticia.py (foto, frase, numero, lista, comparacao, pergunta), já em 2D,
e estas cenas a mais. "de" = trecho da fala em que a cena entra (a 1ª começa em 0):
  {"tipo": "abertura", "objeto": "console", "titulo": "XBOX CAIU!", "destaque": ["CAIU!"], "aviso": "ERRO"}
  {"tipo": "chefao", "de": "...", "chefe": "bug", "nome": "PANE NO LOGIN", "titulo": "...", "vida": 0.7}   # vida final do chefe (1 = invencível)
  {"tipo": "trancado", "de": "...", "titulo": "SEM LOGIN, SEM JOGO", "aviso": "ACESSO NEGADO"}
  {"tipo": "corrida", "de": "...", "titulo": "...", "itens": "cartucho"}          # herói corre e coleta
  {"tipo": "versus", "de": "...", "a": {"nome": "DISCO", "icone": "disco"}, "b": {"nome": "DIGITAL", "icone": "nuvem"},
   "cta": "COMENTA AÍ"}                                           # cta: até 22 letras
"lista": cada item pode ser {"texto": "...", "de": "trecho da fala"} para o cursor andar junto com a voz.
"frase": aceita "quem" (nome na caixa de diálogo) e "icone" (quem fala).
Ícones: console, controle, servidor, bug, disco, nuvem, cartucho, moeda, trofeu, coracao.
Cenários ("cenario" na cena): cidade, servidores, caverna, arcade.
"tempos" (opcional, no spec): início em segundos de cada palavra da fala, para sincronia exata.
Fotos reais continuam valendo (cena "foto", com crédito): usar pelo menos 2 por vídeo, por ser notícia.
"""
import functools, json, math, os, pathlib, random, re, subprocess, sys, tempfile, unicodedata, wave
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

def text(im, lines, x, y, size=8, color=WH, hl=(), center=True, shadow=True, gap=4, n=None):
    """Linhas de texto; palavras de hl em amarelo; n = quantas letras já apareceram (máquina de escrever)."""
    if isinstance(lines, str): lines = [lines]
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

@functools.lru_cache(None)
def hero(pose="parado", f=0, scale=1, flip=False):
    """Herói próprio: moletom amarelo, fone e cabelo escuro. Poses: parado, corre, pula, ataca, susto, festa."""
    im = Image.new("RGBA", (30, 36)); d = ImageDraw.Draw(im); R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1, y1), fill=c)
    sk, sk2, hr, jn, yd = (232, 183, 150), (194, 133, 105), (62, 39, 49), (58, 68, 102), (247, 150, 23)
    b = {"corre": f % 2, "parado": f % 2, "pula": 0, "ataca": 0, "susto": 0, "festa": 0}[pose]
    if pose == "corre":
        l = [((9, 27, 12, 31), (6, 30, 10, 32)), ((11, 27, 14, 32), (11, 32, 16, 34)),
             ((16, 27, 19, 31), (18, 30, 22, 32)), ((12, 27, 15, 32), (12, 32, 17, 34))]
        for q in ((f + 2) % 4, f % 4): R(*l[q][0], jn); R(*l[q][1], WH); R(l[q][1][0], l[q][1][3], l[q][1][2], l[q][1][3], RED)
    elif pose in ("pula", "festa"):
        R(9, 27, 12, 30, jn); R(6, 30, 11, 32, WH); R(6, 32, 11, 32, RED); R(16, 26, 20, 29, jn); R(19, 28, 24, 30, WH); R(19, 30, 24, 30, RED)
    else:
        for x in (9, 16): R(x, 27, x + 3, 32, jn); R(x, 32, x + 5, 34, WH); R(x, 34, x + 5, 34, RED)
    R(8, 17 + b, 20, 27, Y); R(8, 25, 20, 27, yd); R(8, 17 + b, 9, 27, yd); R(12, 23, 17, 25, yd)       # moletom e bolso
    d.polygon([(14, 18 + b), (16, 20 + b), (14, 22 + b), (12, 20 + b)], fill=WH)                       # estrela da marca
    if pose == "ataca": R(18, 18, 26, 21, Y); R(26, 18, 28, 21, sk)
    elif pose in ("festa", "susto"): R(21, 10, 24, 20, Y); R(21, 7, 24, 10, sk); R(4, 10, 7, 20, Y); R(4, 7, 7, 10, sk)
    elif pose == "pula": R(20, 14, 25, 18, Y); R(24, 11, 27, 14, sk)
    else:
        s = (f % 4 in (0, 3)) if pose == "corre" else 0
        R(12 + 4 * s, 20 + b, 15 + 5 * s, 25 + b, yd); R(13 + 5 * s, 25 + b, 16 + 5 * s, 27 + b, sk)
    R(6, 4 + b, 22, 16 + b, sk); R(6, 14 + b, 22, 16 + b, sk2)                                          # cabeça
    R(5, 1 + b, 22, 5 + b, hr); R(4, 3 + b, 9, 12 + b, hr); R(19, 5 + b, 23, 6 + b, hr); R(8, 0 + b, 18, 1 + b, hr)
    R(9, 0 + b, 11, 7 + b, (240, 240, 240)); R(7, 7 + b, 12, 13 + b, DK); R(8, 8 + b, 11, 12 + b, Y)    # fone
    if pose == "susto":
        R(14, 8, 16, 11, WH); R(19, 8, 21, 11, WH); R(15, 9, 15, 10, DK); R(20, 9, 20, 10, DK); R(16, 13, 19, 15, DK)
    else:
        R(15, 8 + b, 16, 11 + b, DK); R(20, 8 + b, 21, 11 + b, DK); R(15, 8 + b, 15, 8 + b, WH); R(20, 8 + b, 20, 8 + b, WH)
        R(16, 13 + b, 20, 13 + b, DK)
        if pose in ("festa", "ataca", "pula"): R(16, 13, 20, 15, DK); R(17, 15, 19, 15, RED)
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
    put(im, icon(sc.get("objeto", "console"), int(t * 6) % 2, 2), 118, by - bob)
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
    bx = 132 + 60 * (1 - eo(lt / .35)); b = icon(sc.get("chefe", "bug"), int(t * 5) % 2, 2)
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
        if lt < (i + .5) * per: put(im, icon(sc.get("itens", "moeda"), f10(t) % 4 if sc.get("itens", "moeda") == "moeda" else 0), x, GY - 58)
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
    tl = sc.get("titulo", ""); put(im, hero("festa" if .3 < lt < .7 else "parado", int(t * 3) % 2, 1), 22, GY + 1 - (8 * math.sin((lt - .3) / .4 * 3.14) if .3 < lt < .7 else 0))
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
    scenario(im, sc.get("cenario", "servidores"), t, 0); dr = ImageDraw.Draw(im); ic = sc.get("icone", "servidor")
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
    jp = abs(math.sin(lt * 5)) * 10 if lt > up else 0; put(im, hero("festa" if jp > 2 else "parado", 0), 90, GY + 1 - jp)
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
    put(im, hero("festa" if int(t * 3) % 2 else "parado", 0), 90, GY + 1 - (int(t * 3) % 2) * 6)
    if lt > .8 and int(lt * 4) % 4 < 3: text(im, sc.get("cta", "COMENTA AÍ").upper(), W / 2, GY + 10, 8, Y)
    return None, 0

SCENES = {"abertura": s_abertura, "chefao": s_chefao, "trancado": s_trancado, "corrida": s_corrida, "foto": s_foto, "frase": s_frase,
          "numero": s_numero, "lista": s_lista, "comparacao": s_comparacao, "versus": s_versus, "pergunta": s_pergunta}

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
              f"[2:a]aresample=44100,volume={spec.get('volume_trilha', -20)}dB,afade=t=in:d=0.5,afade=t=out:st={D - 1.5:.2f}:d=1.5[m0];[m0][k1]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=400[m1];"
              f"[3:a]lowpass=f=8000,volume=-13dB,atrim=0:{D:.2f}[s0];[s0][k2]sidechaincompress=threshold=0.05:ratio=2:attack=10:release=200[s1];"
              f"[vz][m1][s1]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.89[a]")
        enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W * K}x{H * K}", "-r", str(FPS), "-i", "-", "-i", voice,
            "-stream_loop", "-1", "-t", f"{D:.2f}", "-i", music, "-i", f"{tmp}/sfx.wav", "-filter_complex", af, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{D:.2f}", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    rd = random.Random(1); TW, TH = 9, 16; order = [[(x + y) / (TW + TH) * .7 + rd.random() * .3 for x in range(TW)] for y in range(TH)]; TR = .26
    def scene_img(j, t):
        s0, s1, sc = scenes[j]; im = Image.new("RGB", (W, H)); ph, shake = SCENES[sc["tipo"]](im, sc, t - s0, s1 - s0, t)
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
    else: render(sys.argv[1], sys.argv[2])
