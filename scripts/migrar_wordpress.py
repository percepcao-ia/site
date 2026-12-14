"""Exporta as edições do WordPress (Elementor) para posts Markdown do Astro.

Cada edição antiga (ex.: /17-04-2025/) vira uma matéria por notícia em
src/content/posts/legado/, com a imagem baixada para public/midia/legado/.
Também gera public/_redirects para os links antigos continuarem funcionando.

Uso: python3 scripts/migrar_wordpress.py [--site https://percepcaoia.com] [--sem-imagens]
Precisa de acesso de rede ao site (requests + beautifulsoup4).
"""
import argparse, json, os, re, sys, unicodedata, pathlib
import requests
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTS = ROOT / "src/content/posts/legado"
MEDIA = ROOT / "public/midia/legado"
STOP = ("assista as noticias", "assista as notícias", "assista via", "shop percepção", "lorem ipsum")
SKIP = ("se preferir escute", "as notícias em um curto vídeo", "audio", "http")
CAT_MAP = {"ECONOMIA": "Economia", "BRASIL": "Brasil", "MUNDO": "Mundo", "ESPORTES": "Esportes", "ESPORTE": "Esportes",
           "TECNOLOGIA": "Tecnologia", "GAMES": "Games", "ENTRETENIMENTO": "Entretenimento", "CIÊNCIA": "Tecnologia",
           "ESTADOS UNIDOS": "Mundo", "POLÍTICA": "Brasil", "POLITICA": "Brasil", "SÃO PAULO": "Brasil", "RIO DE JANEIRO": "Brasil",
           "NEGÓCIOS": "Economia", "EUA": "Mundo", "EUROPA": "Mundo", "SAÚDE": "Brasil", "POLITICA E SAÚDE": "Brasil",
           "MINAS GERAIS": "Brasil", "SELEÇÃO BRASILEIRA": "Esportes", "INOVAÇÃO": "Tecnologia", "INOVAÇÂO": "Tecnologia"}

def slugify(s, n=70):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:n].rstrip("-")

def text(el):
    for br in el.find_all("br"):
        br.replace_with(" ")
    return re.sub(r"\s+", " ", el.get_text("")).strip()

def paras(el):
    """Texto do widget com um parágrafo Markdown por <p>/<li>/<h*>."""
    blocks = [b for b in el.find_all(["p", "li", "h2", "h3", "h4"]) if not b.find(["p", "li"])]
    out = [("- " if b.name == "li" else "") + text(b) for b in blocks if text(b)] or [text(el)]
    return "\n\n".join(out).replace("\n\n- ", "\n- ")  # listas compactas

def clean_title(t):
    t = t.strip().strip("*").strip()
    if t.endswith(("\u201d", '"')) and "\u201c" not in t and t.count('"') < 2:
        t = t[:-1].rstrip()
    return t

def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    secs, cur, pending = [], None, None
    for w in soup.select("[data-widget_type]"):
        t = w["data-widget_type"]
        if t.startswith("social-icons"):
            break
        if t.startswith("image."):
            img = w.find("img")
            cur = {"img": img.get("src") if img else None, "cat": pending, "title": None, "ps": []}
            secs.append(cur); pending = None
            continue
        if t.startswith("heading."):
            if cur and not cur["title"]:
                cur["title"] = text(w)
            continue
        if not t.startswith("text-editor."):
            continue
        tx = paras(w)
        if not tx:
            continue
        if tx.lower().startswith(STOP):
            break
        if tx.upper().startswith(("IMAGEM", "FOTO", "CRÉDITO")) or tx.lower().startswith(SKIP):
            continue
        if tx.upper() in CAT_MAP:
            if cur and not cur["title"] and not cur["ps"] and not cur["cat"]:
                cur["cat"] = tx
            else:
                pending = tx
            continue
        if not cur:
            continue
        if len(tx) < 40 and not tx.endswith((".", "!", "?", ":")):
            continue  # crédito de imagem solto ("Nasa", "Peter Parks _ AFP")
        if not cur["title"]:
            s = w.find(["strong", "b", "h2", "h3"])
            st = text(s) if s else ""
            if len(st) > 15 and tx.startswith(st[:10]):
                cur["title"] = st
                rest = tx[len(st):].strip()
                if rest:
                    cur["ps"].append(rest)
                continue
        cur["ps"].append(tx)
    return [s for s in secs if len("".join(s["ps"])) > 200]

def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="https://percepcaoia.com")
    ap.add_argument("--sem-imagens", action="store_true")
    a = ap.parse_args()
    ses = requests.Session(); ses.headers["User-Agent"] = "percepcaoia-migracao"
    posts, page = [], 1
    while True:
        r = ses.get(f"{a.site}/wp-json/wp/v2/posts", params={"per_page": 100, "page": page, "_fields": "id,date,slug,link,content"}, timeout=60)
        r.raise_for_status(); posts += r.json()
        if page >= int(r.headers.get("X-WP-TotalPages", 1)): break
        page += 1
    POSTS.mkdir(parents=True, exist_ok=True); MEDIA.mkdir(parents=True, exist_ok=True)
    redirects, total = [], 0
    for p in posts:
        date = p["date"][:10]
        secs = parse(p["content"]["rendered"])
        first = None
        for i, s in enumerate(secs, 1):
            title = clean_title(s["title"] or s["ps"][0].split(". ")[0][:110])
            slug = f"{date}-{slugify(title)}"
            first = first or slug
            image = None
            if s["img"] and not a.sem_imagens:
                orig = s["img"].split("?")[0].rsplit("/", 1)[-1]
                stem, _, ext = orig.rpartition(".")
                name = f"{slugify(stem, 80) or 'imagem'}.{ext.lower()}"  # nome ASCII curto
                dest = MEDIA / date[:7] / name
                if not dest.exists():
                    try:
                        ir = ses.get(s["img"], timeout=60); ir.raise_for_status()
                        dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(ir.content)
                    except requests.RequestException as e:
                        print("imagem falhou:", s["img"], e, file=sys.stderr); dest = None
                if dest: image = f"/midia/legado/{date[:7]}/{name}"
            body = "\n\n".join(s["ps"])
            desc = re.sub(r"\s+", " ", body)[:180].rsplit(" ", 1)[0] + "…"
            cat = CAT_MAP.get((s["cat"] or "").strip().upper(), "Brasil")
            fm = ["---", f"title: {yaml_str(title)}", f"description: {yaml_str(desc)}",
                  f"date: {date}T09:{i:02d}:00-03:00", f"category: {cat}", "legacy: true"]
            if image: fm.append(f"image: {image}")
            fm.append("---")
            (POSTS / f"{slug}.md").write_text("\n".join(fm) + "\n\n" + body + "\n", encoding="utf-8")
            total += 1
        if first:
            old = "/" + p["link"].split("://", 1)[1].split("/", 1)[1].strip("/") + "/"
            redirects.append(f"{old} /posts/legado/{first}/ 301")
    (ROOT / "public/_redirects").write_text("\n".join(redirects) + "\n", encoding="utf-8")
    print(f"{len(posts)} edições → {total} matérias; {len(redirects)} redirecionamentos")

if __name__ == "__main__":
    main()
