"""Confere e suaviza a abertura da voz nas NOTÍCIAS (pedido do Lipe, 22/12: o áudio começava "gritando").
Compara o volume dos primeiros segundos com o do resto da fala; se a abertura estiver mais de 1 dB acima,
abaixa só esse trecho, voltando ao normal aos poucos. Não muda a duração (os tempos das palavras continuam valendo).

Uso: python3 automacao/suavizar_inicio.py voz.mp3 voz-suave.mp3
Isto só corrige VOLUME. O tom exagerado se evita no roteiro: nunca abrir notícia com [excited] nem com "!".
"""
import subprocess, sys
import numpy as np

SR, JANELA, ABERTURA, VOLTA, FOLGA = 44100, 0.1, 3.0, 1.5, 1.0


def volumes(x):
    n = int(SR * JANELA)
    q = x[: len(x) // n * n].reshape(-1, n)
    return 20 * np.log10(np.sqrt((q ** 2).mean(1)) + 1e-9)


def media_fala(db, piso):
    fala = db[db > piso]                      # ignora as pausas
    return 10 * np.log10((10 ** (fala / 10)).mean()) if len(fala) else None


def diferenca(x):
    """dB da abertura acima do resto da fala."""
    db = volumes(x); corte = int(ABERTURA / JANELA); piso = np.percentile(db, 95) - 25
    a, r = media_fala(db[:corte], piso), media_fala(db[corte:], piso)
    return 0.0 if a is None or r is None else a - r


def main(ent, sai):
    if ent == sai:
        sys.exit("Use um nome de saída diferente do de entrada.")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", ent, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    antes = diferenca(x); baixa = antes if antes > FOLGA else 0.0
    t = np.arange(len(x)) / SR
    ganho = -baixa * np.clip((ABERTURA + VOLTA - t) / VOLTA, 0, 1)
    y = (x * 10 ** (ganho / 20)).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-b:a", "192k", sai], check=True, input=y.tobytes())
    print(f"abertura {antes:+.1f} dB em relação ao resto -> {diferenca(y):+.1f} dB")


if __name__ == "__main__":
    main(*sys.argv[1:3])
