"""Pesquisa única de temas do dia: compara Google Trends, YouTube, CNN Brasil e G1/Globo (capas e subseções).

Regra do Lipe (25/12/2026): nenhum tema é escolhido sem essa comparação. Desde 26/12 ela é feita uma vez,
pela rotina da manhã, e as rotinas das 17h e das 20h só leem o arquivo pronto.

Uso: python3 automacao/temas.py            grava /mnt/project-files/temas/AAAA-MM-DD.md e mostra na tela
     python3 automacao/temas.py --ver      mostra o arquivo de hoje (se não existir, faz a pesquisa)
     python3 automacao/temas.py --link 12 40          mostra o endereço das manchetes 12 e 40 de hoje
     python3 automacao/temas.py --yt "onda de calor" "simone mendes"   soma as views de 36 h de cada tema
"""
import argparse, datetime as dt, html, json, os, re, sys, unicodedata, urllib.request
from concurrent.futures import ThreadPoolExecutor
import hype

PASTA = "/mnt/project-files/temas/"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"}
G1, CNN = "https://g1.globo.com/", "https://www.cnnbrasil.com.br/"
# seção -> [(portal, endereço)]
SECOES = {
    "Capas": [("G1", G1), ("Globo", "https://www.globo.com/"), ("CNN", CNN)],
    "Política": [("G1", G1 + "politica/"), ("CNN", CNN + "politica/")],
    "Economia e negócios": [("G1", G1 + "economia/"), ("G1", G1 + "economia/negocios/"),
                            ("CNN", CNN + "economia/"), ("CNN", CNN + "economia/negocios/")],
    "Entretenimento": [("G1", G1 + "pop-arte/"), ("Globo", "https://gshow.globo.com/"), ("CNN", CNN + "pop/")],
    "Games": [("G1", G1 + "pop-arte/games/"), ("CNN", CNN + "tudo-sobre/games/")],
    "Tecnologia e IA": [("G1", G1 + "tecnologia/"), ("CNN", CNN + "tecnologia/"),
                        ("CNN", CNN + "tudo-sobre/inteligencia-artificial/")],
    "Ciência e mistério": [("G1", G1 + "ciencia/")],
}
COMUNS = set("""brasil brasileiro brasileira brasileiros governo presidente ministro justica video videos veja entenda saiba
    como para pela pelo sobre depois antes contra entre apos durante quando quem onde qual quais porque mais menos muito novo
    nova novos novas anos ano dias dia hoje ontem amanha semana dezembro janeiro primeiro primeira segundo milhoes milhao
    bilhoes homem mulher pessoas caso diz disse foto fotos natal feliz jogo jogos filme serie mundo casa vida morre morte
    morto morta mortos anuncia pode podem deve devem esta estao esse essa este isso seus suas feita feito fazer globo cnn
    agora ainda acesso abrir ajudar alerta carro cidade familia maior noite pedido quase quer show volta sobe fica
    google youtube oficial shorts viral curiosidades misterio 2025 2026 2027 paulo""".split())


def limpo(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def sem_acento(t):
    return unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()


def palavras(t):
    return {p for p in re.findall(r"[a-z0-9]{4,}", sem_acento(t)) if p not in COMUNS}


def manchetes(url, limite):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        pag = r.read().decode("utf-8", "replace")
    pag = re.sub(r"<(script|style|svg|header|footer|nav)\b.*?</\1>", " ", pag, flags=re.S)
    out, vistos = [], set()
    for link, miolo in re.findall(r'<a\b[^>]*?href="(https?://[^"]+)"[^>]*>(.*?)</a>', pag, re.S):
        titulo = limpo(miolo)
        chave = sem_acento(titulo)[:45]
        if not 28 <= len(titulo) <= 170 or chave in vistos or not re.search(r"globo\.com|cnnbrasil", link):
            continue
        vistos.add(chave)
        out.append((titulo, link.split("?")[0]))
    if not out:
        raise RuntimeError("a página abriu, mas sem manchetes")
    return out[:limite]


def tentar(nome, fn, falhas):
    try:
        return fn()
    except Exception as e:
        falhas.append(f"{nome}: {str(e)[:100]}")
        return []


def views_youtube(temas, horas=36):
    tok = hype.yt_token()
    depois = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=horas)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for t in temas:
        s = hype.yt("search", tok, part="id", q=t, type="video", regionCode="BR", relevanceLanguage="pt",
                    publishedAfter=depois, order="viewCount", maxResults=15)
        ids = ",".join(i["id"]["videoId"] for i in s.get("items", []))
        itens = hype.yt("videos", tok, part="statistics", id=ids).get("items", []) if ids else []
        total = sum(int(v["statistics"].get("viewCount", 0)) for v in itens)
        print(f"{t}: {total:,} views em {horas} h ({len(itens)} vídeos)".replace(",", "."))


def pesquisar():
    falhas = []
    pedidos = [(sec, portal, url) for sec, lst in SECOES.items() for portal, url in lst]
    with ThreadPoolExecutor(8) as ex:
        f_trends = ex.submit(tentar, "Google Trends", lambda: hype.trends(24, todos=True), falhas)
        f_yt = ex.submit(tentar, "YouTube", lambda: hype.youtube(48), falhas)
        paginas = list(ex.map(lambda p: tentar(p[2], lambda: manchetes(p[2], 14 if p[0] == "Capas" else 9), falhas), pedidos))
        trends, yt = f_trends.result(), f_yt.result()
    trends.sort(key=lambda c: -c["buscas"])
    yt.sort(key=lambda c: -c["nota"])

    # Em quais fontes cada palavra forte aparece: mostra o que está em alta em mais de um lugar.
    onde = {}
    def marcar(fonte, texto):
        for p in palavras(texto):
            onde.setdefault(p, {}).setdefault(fonte, texto)
    for c in trends: marcar("Trends", c["termo"] + " " + " ".join(c["contexto"]))
    for c in yt: marcar("YouTube", c["termo"])
    for (_, portal, _), itens in zip(pedidos, paginas):
        for titulo, _ in itens: marcar("CNN" if portal == "CNN" else "G1/Globo", titulo)
    cruz = sorted(((p, f) for p, f in onde.items() if len(f) >= 2), key=lambda x: (-len(x[1]), x[0]))

    agora = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3)))
    L = [f"# Temas de {agora:%d/%m/%Y}, pesquisa das {agora:%Hh%M} (Brasília)", ""]
    L += ["Fontes que falharam: " + ("; ".join(falhas) if falhas else "nenhuma"),
          "TikTok e Instagram não abrem da nuvem: só pelo computador do Lipe.", "",
          "## Palavras que aparecem em mais de uma fonte (pista automática, conferir o contexto)"]
    L += [f"- **{p}** ({', '.join(f)}): " + " | ".join(t[:80] for t in list(f.values())[:2]) for p, f in cruz[:18]] or ["- nenhuma"]
    L += ["", "## Google Trends (24 h)"]
    L += [f"- {c['termo']}: {c['buscas']}+ buscas, há {c['horas']} h. {' | '.join(c['contexto'])[:150]}" for c in trends[:15]] or ["- sem dados"]
    L += ["", "## YouTube em alta (views por hora)"]
    for area in hype.TEMAS:
        for c in [c for c in yt if area in c["temas"]][:6]:
            L.append(f"- [{area}] {c['termo'][:90]} ({c['canal']}): {c['views']:,} views em {c['horas']} h, {c['url']}".replace(",", "."))
    vistos, links = set(), []
    for sec in SECOES:
        L += ["", f"## {sec}"]
        for (s, portal, _), itens in zip(pedidos, paginas):
            if s != sec: continue
            for titulo, link in itens:
                if link in vistos: continue
                vistos.add(link)
                links.append(link)
                L.append(f"{len(links)}. {portal}: {titulo}")
    return "\n".join(L) + "\n", links


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", action="store_true")
    ap.add_argument("--link", nargs="+", type=int, metavar="N")
    ap.add_argument("--yt", nargs="+", metavar="TEMA")
    a = ap.parse_args()
    if a.yt:
        return views_youtube(a.yt)
    hoje = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).date().isoformat()
    arq, arq_links = os.path.join(PASTA, f"{hoje}.md"), os.path.join(PASTA, f"{hoje}-links.json")
    if a.link:
        links = json.load(open(arq_links, encoding="utf-8"))
        return print("\n".join(f"{n}. {links[n - 1]}" for n in a.link if 0 < n <= len(links)))
    if a.ver and os.path.exists(arq):
        print(open(arq, encoding="utf-8").read())
        return
    txt, links = pesquisar()
    os.makedirs(PASTA, exist_ok=True)
    escolhas = ""
    if os.path.exists(arq):  # refazer a pesquisa não apaga o que as rotinas já escolheram
        antigo = open(arq, encoding="utf-8").read()
        if "\n## ESCOLHAS DO DIA" in antigo:
            escolhas = "\n## ESCOLHAS DO DIA" + antigo.split("\n## ESCOLHAS DO DIA", 1)[1]
    with open(arq, "w", encoding="utf-8") as f:
        f.write(txt + escolhas)
    with open(arq_links, "w", encoding="utf-8") as f:
        json.dump(links, f)
    print(txt + escolhas)
    print(f"(gravado em {arq})", file=sys.stderr)


if __name__ == "__main__":
    main()
