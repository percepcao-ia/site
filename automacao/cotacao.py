"""Cotação do dólar e do euro (PTAX do Banco Central, último boletim disponível).

Uso: python3 automacao/cotacao.py  ->  imprime "Dólar R$ 5,77 · Euro R$ 6,05 (PTAX 14/12)"
"""
import datetime as dt
import json
import urllib.parse
import urllib.request

URL = ("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
       "CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)")


def ultima(moeda):
    hoje = dt.date.today()
    q = {"@moeda": f"'{moeda}'", "@dataInicial": f"'{(hoje - dt.timedelta(days=10)):%m-%d-%Y}'",
         "@dataFinalCotacao": f"'{hoje:%m-%d-%Y}'", "$format": "json",
         "$select": "cotacaoVenda,dataHoraCotacao,tipoBoletim"}
    with urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(q, safe="@'$"), timeout=20) as r:
        v = json.load(r)["value"]
    fech = [x for x in v if x["tipoBoletim"] == "Fechamento"] or v
    x = fech[-1]
    return x["cotacaoVenda"], dt.datetime.strptime(x["dataHoraCotacao"][:10], "%Y-%m-%d").date()


def brl(v):
    return f"R$ {v:.2f}".replace(".", ",")


def texto():
    usd, d1 = ultima("USD")
    eur, _ = ultima("EUR")
    return f"Dólar {brl(usd)} · Euro {brl(eur)}", f"PTAX {d1:%d/%m}"


if __name__ == "__main__":
    a, b = texto()
    print(f"{a} ({b})")
