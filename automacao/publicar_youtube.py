#!/usr/bin/env python3
"""Envia um vídeo vertical (Shorts) para o canal da Percepção I.A.

Credenciais nas variáveis do ambiente "Percepção IA (automação diária)":
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (nunca no código ou no chat).

Até o Google aprovar a auditoria da API, todo envio fica PRIVADO; o Lipe
muda para público no app do YouTube.

Uso (padrão é só simular, sem enviar):
  python3 automacao/publicar_youtube.py teste
  python3 automacao/publicar_youtube.py video.mp4 --titulo "..." --descricao arquivo.txt [--tags a,b]
  Acrescente --publicar para enviar de verdade (só com aprovação do Lipe).
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request

TOKEN_URL = "https://oauth2.googleapis.com/token"
API = "https://www.googleapis.com/youtube/v3"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos"


INSCREVA = "https://youtube.com/@PercepcaoI.A?sub_confirmation=1"


def access_token():
    faltam = [v for v in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN") if not os.environ.get(v)]
    if faltam:
        sys.exit("Faltam variáveis: " + ", ".join(faltam))
    dados = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(TOKEN_URL, data=dados), timeout=30) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        sys.exit(f"Google recusou o acesso ({e.code}): {e.read().decode()[:300]}")


def req(url, token, metodo="GET", corpo=None, cabecalhos=None):
    h = {"Authorization": f"Bearer {token}"}
    h.update(cabecalhos or {})
    r = urllib.request.Request(url, data=corpo, method=metodo, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=600) as resp:
            return resp.read(), resp.headers
    except urllib.error.HTTPError as e:
        sys.exit(f"Erro da API ({e.code}): {e.read().decode()[:500]}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video", help="arquivo .mp4 ou 'teste'")
    p.add_argument("--titulo", default="")
    p.add_argument("--descricao", help="arquivo .txt com a descrição")
    p.add_argument("--tags", default="")
    p.add_argument("--publicar", action="store_true")
    a = p.parse_args()

    tok = access_token()
    if a.video == "teste":
        corpo, _ = req(f"{API}/channels?part=snippet,statistics&mine=true", tok)
        for c in json.loads(corpo).get("items", []):
            print(c["id"], c["snippet"]["title"], c["statistics"])
        return

    titulo = a.titulo[:100]
    if "#shorts" not in titulo.lower() and len(titulo) <= 91:
        titulo += " #Shorts"
    desc = open(a.descricao, encoding="utf-8").read().strip() if a.descricao else ""
    # Pedido do Lipe: link de inscrição sempre no topo da descrição.
    if INSCREVA not in desc:
        desc = f"🔔 Inscreva-se: {INSCREVA}\n\n{desc}".strip()
    meta = {
        "snippet": {"title": titulo, "description": desc[:5000],
                    "tags": [t.strip() for t in a.tags.split(",") if t.strip()],
                    "categoryId": "24", "defaultLanguage": "pt-BR",
                    "defaultAudioLanguage": "pt-BR"},  # sem isso o YouTube marcava pt-PT (17/12)
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False},
    }
    tam = os.path.getsize(a.video)
    print(f"Vídeo: {a.video} ({tam/1e6:.1f} MB)\nTítulo: {titulo}\nDescrição: {desc[:200]}")
    if not a.publicar:
        print("\nSimulação: nada foi enviado. Use --publicar depois da aprovação.")
        return

    _, cab = req(f"{UPLOAD}?uploadType=resumable&part=snippet,status", tok, "POST",
             json.dumps(meta).encode(),
             {"Content-Type": "application/json; charset=UTF-8",
              "X-Upload-Content-Type": "video/mp4",
              "X-Upload-Content-Length": str(tam)})
    with open(a.video, "rb") as f:
        corpo, _ = req(cab["Location"], tok, "PUT", f.read(), {"Content-Type": "video/mp4"})
    vid = json.loads(corpo)["id"]
    print(f"Enviado (privado): https://youtube.com/shorts/{vid}")


if __name__ == "__main__":
    main()
