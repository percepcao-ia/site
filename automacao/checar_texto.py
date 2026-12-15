#!/usr/bin/env python3
"""Aponta palavras que as redes punem (ver LINGUAGEM.md).

Uso: python3 automacao/checar_texto.py arquivo1 [arquivo2 ...]
Sai com código 1 se encontrar algo.
"""
import re
import sys
import unicodedata

TERMOS = {
    "morte/matar": r"mort[eo]s?|morreu|morrer|mat(ou|ar|aram)|assassin\w*|homic[ií]dio",
    "suicídio": r"suic[ií]d\w*|se matar",
    "violência sexual": r"estupr\w*|abuso sexual|pedofil\w*",
    "armas": r"\barmas?\b|tiros?\b|baleado\w*|fuzil|pistola|revólver",
    "drogas": r"drogas?\b|coca[ií]na|maconha|crack\b|tr[aá]fico de drogas",
    "corpo/sangue": r"sangue|cad[aá]ver\w*|\bcorpos?\b",
    "adulto": r"\bsexo\b|nud[ea]z?|porn\w*|\bnua\b|\bnu\b",
    "apostas": r"\bbets?\b|cassino|apostas? (esportiv|online)\w*",
    "isca": r"clique aqui|ganhe dinheiro|100% garantid\w*|renda extra",
    "acusação": r"\bladr[aã]o\w*|\bfraude\w*|\bgolpista\w*",
    "preconceito (revisar tom)": r"racis\w*|injúria racial|xenof\w*|homof\w*|transf[oó]b\w*|machis\w*|mis[oó]gin\w*|capacit\w*|gordof\w*|etaris\w*|intoler[aâ]ncia religiosa|preconceit\w*|discrimina\w*",
    "estereótipo": r"coisa de (pobre|preto|mulher|gay|baiano|nordestino|paraíba|velho)|típico de (pobre|preto|mulher|gay|baiano|nordestino|paraíba)|\bmacac[oa]s?\b|\bfavelad[oa]s?\b|\bretardad[oa]s?\b|\bdenegrir\b|\bmulat[oa]s?\b|\bopção sexual\b|\bhomossexualismo\b|\baleijad[oa]s?\b|\bdébil mental\b",
    "palavrão": r"\bporra\b|\bcaralho\b|\bmerda\b|\bfdp\b|\bput[ao]\b",
}


def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def main(arquivos):
    achou = 0
    for arq in arquivos:
        linhas = open(arq, encoding="utf-8").read().splitlines()
        for n, linha in enumerate(linhas, 1):
            for tema, padrao in TERMOS.items():
                for m in re.finditer(padrao, linha, re.I):
                    achou += 1
                    ini = max(0, m.start() - 40)
                    print(f"{arq}:{n} [{tema}] …{linha[ini:m.end() + 40]}…")
    print(f"{achou} ponto(s) para revisar" if achou else "OK: nenhuma palavra sensível")
    return 1 if achou else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
