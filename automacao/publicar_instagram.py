#!/usr/bin/env python3
"""Publica o carrossel e os Reels da edição direto no Instagram (Graph API).

O token NÃO aparece aqui: ele é um "Segredo de rede" (Bearer) do ambiente
"Percepção IA (automação diária)", que o proxy injeta em toda chamada a
graph.facebook.com. O ID da conta vem da variável IG_USER_ID.

O Instagram baixa as mídias por URL pública, então as imagens e vídeos
precisam já estar no site publicado (ex.: https://site.percepcaoia.workers.dev/midia/...).
Por isso este script roda DEPOIS do merge da edição na main.
Atenção: o Instagram só aceita imagens JPEG no carrossel (converter os PNG antes).

Uso (padrão é só simular, sem postar):
  python3 automacao/publicar_instagram.py carrossel --base URL --legenda arquivo.txt img1.png img2.png ...
  python3 automacao/publicar_instagram.py reel --base URL --legenda arquivo.txt video.mp4
  Acrescente --publicar para postar de verdade (só com aprovação do Lipe).
  python3 automacao/publicar_instagram.py teste   # confere a conexão
"""
import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

API = "https://graph.facebook.com/v21.0"


def chamar(metodo, caminho, **params):
    url = f"{API}/{caminho}"
    dados = urllib.parse.urlencode(params).encode() if params else None
    if metodo == "GET" and params:
        url += "?" + urllib.parse.urlencode(params)
        dados = None
    req = urllib.request.Request(url, data=dados, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Erro da API ({e.code}): {e.read().decode()[:500]}")


def esperar_pronto(container_id, limite=300):
    inicio = time.time()
    while time.time() - inicio < limite:
        st = chamar("GET", container_id, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram recusou a mídia: {st}")
        time.sleep(10)
    sys.exit("Tempo esgotado esperando o Instagram processar a mídia.")


def url_publica(base, arquivo):
    return base.rstrip("/") + "/" + os.path.basename(arquivo)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tipo", choices=["carrossel", "reel", "teste"])
    p.add_argument("arquivos", nargs="*")
    p.add_argument("--base", help="URL pública da pasta das mídias no site")
    p.add_argument("--legenda", help="arquivo .txt com a legenda")
    p.add_argument("--publicar", action="store_true", help="posta de verdade")
    p.add_argument("--so-reels", action="store_true",
                   help="Reel só na aba Reels (share_to_feed=false). Sem a opção, o Reel aparece também no feed")
    a = p.parse_args()

    ig = os.environ.get("IG_USER_ID")
    if not ig:
        sys.exit("Falta a variável IG_USER_ID no ambiente.")

    if a.tipo == "teste":
        print(chamar("GET", ig, fields="username,followers_count,media_count"))
        return

    if not a.base or not a.arquivos:
        sys.exit("Informe --base e os arquivos.")
    legenda = open(a.legenda, encoding="utf-8").read().strip() if a.legenda else ""
    urls = [url_publica(a.base, f) for f in a.arquivos]

    print(f"Conta {ig} | {a.tipo} | {len(urls)} mídia(s)")
    for u in urls:
        print("  ", u)
    print("Legenda:", legenda[:200] + ("…" if len(legenda) > 200 else ""))
    if not a.publicar:
        print("\nSimulação: nada foi postado. Use --publicar depois da aprovação.")
        return

    if a.tipo == "reel":
        c = chamar("POST", f"{ig}/media", media_type="REELS", video_url=urls[0],
                   caption=legenda, share_to_feed="false" if a.so_reels else "true")
        esperar_pronto(c["id"])
        criacao = c["id"]
    else:
        if not 2 <= len(urls) <= 10:
            sys.exit("Carrossel precisa de 2 a 10 imagens.")
        filhos = []
        for u in urls:
            filhos.append(chamar("POST", f"{ig}/media", image_url=u,
                                 is_carousel_item="true")["id"])
        for f in filhos:
            esperar_pronto(f)
        c = chamar("POST", f"{ig}/media", media_type="CAROUSEL",
                   children=",".join(filhos), caption=legenda)
        esperar_pronto(c["id"])
        criacao = c["id"]

    post = chamar("POST", f"{ig}/media_publish", creation_id=criacao)
    link = chamar("GET", post["id"], fields="permalink").get("permalink")
    print("Publicado:", link or post["id"])


if __name__ == "__main__":
    main()
