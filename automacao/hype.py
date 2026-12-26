"""Radar de hype para os vídeos das 17h e das 20h: games, entretenimento e mistério.

Junta sinais que a nuvem consegue ler sozinha e dá uma nota para cada candidato:
  1. Google Trends BR (RSS): termos que começaram a subir nas últimas horas, com volume aproximado de buscas.
  2. YouTube BR (API, token do canal): vídeos mais populares hoje em Games (20), Entretenimento (24),
     Filmes (1) e Música (10) + busca por mistério publicada nas últimas 48 h, medindo visualizações por hora.
A rotina usa esta lista como ponto de partida e depois confere o potencial nas IAs (ver ROTINA.md, "Tema").

Uso: python3 automacao/hype.py [--horas 48] [--json saida.json]
"""
import argparse, datetime as dt, json, os, re, sys, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

UA = {"User-Agent": "Mozilla/5.0 (radar Percepcao IA)"}
TEMAS = {
    "games": r"game|jogo|gta|playstation|ps5|xbox|nintendo|switch|steam|fortnite|minecraft|roblox|free fire|valorant|"
             r"league of legends|\blol\b|cs2|ea fc|fifa|pokémon|pokemon|zelda|call of duty|esports|the game awards|twitch",
    "entretenimento": r"filme|série|serie|netflix|prime video|disney|hbo|max\b|globoplay|novela|bbb|reality|show|turnê|"
                      r"cantor|cantora|ator|atriz|música|album|álbum|clipe|oscar|globo de ouro|trailer|estreia|anime|"
                      r"marvel|dc\b|star wars|famos|influenciador|podcast|sbt|record|globo",
    "misterio": r"mistério|misterio|misterios|ovni|óvni|uap|alien|extraterrestre|fenômeno|fenomeno|paranormal|"
                r"enigma|desaparec|caso|teoria|segredo|inexplic|assombr|pirâmide|egito|maia|atlântida|"
                r"bermudas|nasa|asteroide|cometa|buraco negro|arqueolog|descoberta",
}

def get(url, headers=None, data=None, timeout=25):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r: return r.read()

def tema(txt):
    t = txt.lower()
    return [k for k, rx in TEMAS.items() if re.search(rx, t)]

def trends(horas, todos=False):
    """todos=True devolve também os termos fora de games/entretenimento/mistério (usado por temas.py)."""
    ns = {"ht": "https://trends.google.com/trending/rss"}
    root = ET.fromstring(get("https://trends.google.com/trending/rss?geo=BR"))
    agora = dt.datetime.now(dt.timezone.utc); out = []
    for it in root.iter("item"):
        titulo = it.findtext("title", ""); pub = parsedate_to_datetime(it.findtext("pubDate"))
        idade = (agora - pub).total_seconds() / 3600
        if idade > horas: continue
        trafego = int(re.sub(r"\D", "", it.findtext("ht:approx_traffic", "0", ns)) or 0)
        manchetes = [n.findtext("ht:news_item_title", "", ns) for n in it.findall("ht:news_item", ns)]
        temas = tema(titulo + " " + " ".join(manchetes))
        if temas or todos:
            out.append({"fonte": "Google Trends", "termo": titulo, "temas": temas, "buscas": trafego,
                        "horas": round(idade, 1), "nota": trafego / max(idade, 0.5), "contexto": manchetes[:2]})
    return out

def yt_token():
    data = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                   "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    return json.loads(get("https://oauth2.googleapis.com/token", data=data))["access_token"]

def yt(path, tok, **q):
    return json.loads(get(f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode(q),
                          headers={"Authorization": f"Bearer {tok}"}))

def _videos(items, fonte, forca=None):
    agora = dt.datetime.now(dt.timezone.utc); out = []
    for v in items:
        sn, st = v["snippet"], v.get("statistics", {})
        pub = dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00")); h = max((agora - pub).total_seconds() / 3600, 1)
        views = int(st.get("viewCount", 0)); temas = forca or tema(sn["title"] + " " + " ".join(sn.get("tags", [])[:10]))
        if not temas: continue
        out.append({"fonte": fonte, "termo": sn["title"], "canal": sn["channelTitle"], "temas": temas, "views": views,
                    "horas": round(h, 1), "nota": views / h, "url": f"https://youtu.be/{v['id']}"})
    return out

def youtube(horas):
    tok = yt_token(); out = []
    for cat, forca in (("20", ["games"]), ("24", None), ("1", ["entretenimento"]), ("10", ["entretenimento"])):
        try:
            r = yt("videos", tok, part="snippet,statistics", chart="mostPopular", regionCode="BR", videoCategoryId=cat, maxResults=25)
            out += _videos(r.get("items", []), f"YouTube em alta (cat {cat})", forca)
        except Exception as e:
            print(f"aviso: YouTube cat {cat}: {e}", file=sys.stderr)
    depois = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=horas)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for q in ("mistério", "caso misterioso", "curiosidades"):
        try:
            s = yt("search", tok, part="id", q=q, type="video", regionCode="BR", relevanceLanguage="pt",
                   publishedAfter=depois, order="viewCount", maxResults=15)
            ids = ",".join(i["id"]["videoId"] for i in s.get("items", []))
            if ids: out += _videos(yt("videos", tok, part="snippet,statistics", id=ids).get("items", []), f"YouTube busca '{q}'", ["misterio"])
        except Exception as e:
            print(f"aviso: YouTube busca {q}: {e}", file=sys.stderr)
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--horas", type=float, default=48); ap.add_argument("--json")
    a = ap.parse_args(); cands = []
    for nome, fn in (("Trends", lambda: trends(min(a.horas, 24))), ("YouTube", lambda: youtube(a.horas))):
        try: cands += fn()
        except Exception as e: print(f"aviso: {nome} indisponível: {e}", file=sys.stderr)
    por_fonte = {}
    for c in cands: por_fonte.setdefault(c["fonte"].split(" (")[0].split(" busca")[0], []).append(c)
    for lst in por_fonte.values():
        mx = max(c["nota"] for c in lst) or 1
        for c in lst: c["hype"] = round(100 * c["nota"] / mx)
    cands.sort(key=lambda c: -c["hype"])
    for k in TEMAS:
        print(f"\n== {k.upper()} ==")
        for c in [c for c in cands if k in c["temas"]][:8]:
            extra = f"{c['buscas']}+ buscas" if "buscas" in c else f"{c['views']:,} views · {c['canal']}".replace(",", ".")
            print(f"  {c['hype']:3d}  {c['termo'][:70]}  ({extra}, {c['horas']} h, {c['fonte']})")
    if a.json: json.dump(cands, open(a.json, "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
