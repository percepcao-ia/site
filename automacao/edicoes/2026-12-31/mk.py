"""Recorta as fotos dos vídeos e grava os specs de 31/12."""
import json, pathlib
from PIL import Image
D = pathlib.Path(__file__).resolve().parent; A = "automacao/edicoes/2026-12-31/"; R = A + "ref/"
# nome: (arquivo, centro horizontal 0-1)
C = {"telhado": .62, "dinheiro1": .5, "cedulas": .6, "nota": .45, "ruas": .4, "u17": .66, "u09": .62, "u15": .45, "u19": .5,
     "u18": .5, "u02": .5, "fogos-copa": .5, "u11": .72, "u13": .55, "u14": .52}
for k, cx in C.items():
    im = Image.open(D / f"ref/{k}.jpg").convert("RGB"); w, h = im.size; nw = min(w, int(h * 1080 / 1100))
    x = max(0, min(w - nw, int(w * cx - nw / 2))); im.crop((x, 0, x + nw, h)).resize((1296, 1320), Image.LANCZOS).save(D / f"ref/v-{k}.jpg", quality=90)
f = lambda k: R + f"v-{k}.jpg"
MC, JC, FF = "Foto: Marcello Casal Jr/Agência Brasil", "Foto: José Cruz/Agência Brasil", "Dia de Iemanjá no Arpoador, 2024 · Foto: Fernando Frazão/Agência Brasil"
TR, FZ = "Imagem ilustrativa · Foto: Tânia Rêgo/Agência Brasil", "Rio de Janeiro · Foto: Fernando Frazão/Agência Brasil"
SR = "Copacabana · Foto: Agência SRCOM/Divulgação"; UR = "Urca, Rio, 30/12/2025 · Foto: Tânia Rêgo/Agência Brasil"
foto = lambda k, c, ch, t, hl, de=None: {"tipo": "foto", "fotos": [{"arquivo": f(k), "credito": c}], "chapeu": ch, "titulo": t, "destaque": hl, **({"de": de} if de else {})}
S1 = {"rotulo": "NOTÍCIAS", "script": A + "roteiro-1-mei.txt", "audio": A + "redes/videos/voz-1.mp3", "trilha": "automacao/trilha/trilha.mp3", "cotacao": True, "cenas": [
    foto("telhado", FZ, "MEI", "Trabalha por conta própria?", ["própria?"]),
    {"tipo": "boleto", "de": "Então avisa", "titulo": "O boleto do MEI sobe em 2027", "destaque": ["sobe", "2027"]},
    {"tipo": "numero", "de": "O salário mínimo", "valor": "1.743", "prefixo": "R$ ", "legenda": "salário mínimo em 2027", "fundo": f("dinheiro1"), "credito": JC},
    {"tipo": "numero", "de": "e a contribuição", "valor": "5", "sufixo": "%", "legenda": "do salário mínimo vai para o INSS", "fundo": f("cedulas"), "credito": MC},
    {"tipo": "comparacao", "de": "Por isso", "titulo": "Parte do INSS, por mês", "itens": [{"rotulo": "2026", "valor": 81.05, "texto": "R$ 81,05"}, {"rotulo": "2027", "valor": 87.15, "texto": "R$ 87,15"}]},
    {"tipo": "frase", "de": "E o boleto", "texto": "E o boleto completo?", "destaque": ["completo?"], "fundo": f("nota"), "credito": MC},
    {"tipo": "valores", "de": "Comércio e indústria", "titulo": "Boleto em 2027", "itens": [["Comércio e indústria", "R$ 89,15", "Comércio e indústria"], ["Serviços", "R$ 93,15", "Serviços"], ["Comércio + serviços", "R$ 94,15", "Quem faz os"]]},
    {"tipo": "frase", "de": "Para o MEI", "texto": "MEI caminhoneiro: de R$ 211 a R$ 216", "destaque": ["211", "216"], "fundo": f("ruas"), "credito": TR},
    {"tipo": "vencimentos", "de": "Mas calma", "segundo": "O novo só", "titulo": "Quando muda", "destaque": ["muda"]},
    {"tipo": "lista", "de": "E vale manter", "titulo": "Em dia, abre caminho para", "itens": ["Aposentadoria por idade", "Auxílio-doença", "Salário-maternidade"], "fundo": f("ruas"), "credito": TR},
    {"tipo": "pergunta", "de": "O que você achou", "texto": "O que achou do novo valor?", "destaque": ["valor?"], "cta": "Manda pra quem é MEI"}]}
S2 = {"rotulo": "CURIOSIDADES", "script": A + "roteiro-2-branco.txt", "audio": A + "redes/videos/voz-2.mp3", "trilha": "automacao/trilha/trilha.mp3", "cotacao": False, "cenas": [
    foto("u17", FF, "Réveillon", "Por que a gente usa branco?", ["branco?"]),
    foto("u09", FF, "A origem", "Um costume que nasceu da fé", ["fé"], "Ele nasceu"),
    {"tipo": "frase", "de": "o branco é a", "texto": "Branco: a cor de Oxalá", "destaque": ["Oxalá"], "fundo": f("u15"), "credito": FF},
    {"tipo": "frase", "de": "A partir dos", "texto": "Anos 1950, praia de Copacabana", "destaque": ["1950", "Copacabana"], "fundo": f("u19"), "credito": FF},
    foto("u18", FF, "Homenagem", "Iemanjá, a Rainha do Mar", ["Rainha", "Mar"], "homenagear"),
    foto("u02", UR, "Tata Tancredo", "Ele ajudou a levar a cerimônia para a areia", ["areia"], "Quem ajudou"),
    foto("fogos-copa", SR, "Pegou", "O branco virou costume de todo mundo", ["todo", "mundo"], "Quem passava"),
    {"tipo": "ondas", "de": "E pular sete", "titulo": "Um pedido em cada onda", "destaque": ["pedido"]},
    foto("u11", FF, "As flores", "Um presente para Iemanjá", ["presente"], "As flores"),
    {"tipo": "frase", "de": "Já a palavra", "texto": "Réveillon vem do francês: acordar", "destaque": ["Réveillon", "acordar"], "fundo": f("fogos-copa"), "credito": SR},
    foto("u13", FF, "Na praia hoje", "Respeite e não mexa nas oferendas", ["Respeite"], "Se encontrar"),
    {"tipo": "pergunta", "de": "E você", "texto": "Vai pular as sete ondas?", "destaque": ["sete", "ondas?"], "cta": "Manda pra quem vai virar o ano com você"}]}
for i, s in ((1, S1), (2, S2)): json.dump(s, open(D / f"redes/videos/spec-{i}.json", "w"), ensure_ascii=False, indent=1)
