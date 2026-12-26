"""Vídeo extra das 17h de 26/12 (pedido do Lipe): fim do Roupa Nova. Tempos reais da voz (w.json, já divididos pelo atempo 1.08)
e cena de foto que abre com o título desde o 1º quadro."""
import sys, json, difflib, os
sys.path.insert(0, '/home/user/percepcao/automacao')
import motion_noticia as m
AQUI = os.path.dirname(os.path.abspath(__file__))
H = json.load(open(os.path.join(AQUI, 'w.json')))

def wt(s, a, dur):
    ch = m.vm.timings(s, a, dur); ws = [x for c in ch for x in c[0].split()]
    A = [m.norm(x) for x in ws]; B = [m.norm(x[0]) for x in H]; R = [None] * len(A)
    for i, j, n in difflib.SequenceMatcher(None, A, B, False).get_matching_blocks():
        for k in range(n): R[i + k] = H[j + k][1]
    print("sem tempo exato:", [ws[i] for i, r in enumerate(R) if r is None])
    R[0] = R[0] or 0.0
    for i in range(len(R)):
        if R[i] is None:
            j = next((k for k in range(i, len(R)) if R[k] is not None), None)
            R[i] = R[i-1] + ((R[j] - R[i-1]) / (j - i + 1) if j else 0.2)
    out, words, i = [], [], 0
    for c in ch:
        w = c[0].split(); out.append([c[0], R[i], 0]); words += [(A[i+k], R[i+k]) for k in range(len(w))]; i += len(w)
    for k, c in enumerate(out): c[2] = out[k+1][1] if k + 1 < len(out) else dur
    return out, words

def c_fotoabre(cr, sc, lt, d, t):
    fotos = sc["fotos"]; n = len(fotos); seg = d / n; i = min(int(lt / seg), n - 1); llt = lt - i * seg
    m.kb(fotos[i]["arquivo"], cr, llt, seg, i)
    if i > 0 and llt < 0.3: m.kb(fotos[i - 1]["arquivo"], cr, seg + llt, seg, i - 1, alpha=1 - llt / 0.3)
    m.shade(cr, 0.0, 0.75); m.credit(cr, fotos[i].get("credito", ""))
    m.tag(cr, sc.get("chapeu", ""), m.CX, m.SY + m.SH - 300, 1)
    m.text(cr, sc.get("titulo", ""), 72, m.CX, m.SY + m.SH - 170, maxw=m.W - 140, scale=1, hl=sc.get("destaque", ()))

m.SCENES.update(fotoabre=c_fotoabre); m.word_times = wt
if __name__ == "__main__": m.render(os.path.join(AQUI, 'spec.json'), sys.argv[1])
