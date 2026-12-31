"""Vídeo vertical de IA apresentado pelo ROBÔ 3D da Percepção I.A (pedido do Lipe, 23/12).
O robô mexe a boca com a voz, faz gestos e expressões, usa um telão com fotos reais e tem um elenco de robozinhos
que encenam a notícia. Tudo é desenhado aqui (three.js, licença MIT, em robo_ia/vendor): sem custo de IA de vídeo.

Uso: python3 automacao/robo_ia.py spec.json saida.mp4
     ONLY=1,8.5,20 python3 automacao/robo_ia.py spec.json x.mp4   -> só salva esses instantes em /tmp/robo_ia/quadro_*.jpg

spec = {"rotulo": "NOTÍCIA DE IA", "script": "roteiro.txt", "audio": "voz.mp3", "cotacao": true,
        "tempos": "w.json",      # opcional: [[palavra, início, fim], ...]; se faltar, é medido com faster-whisper e salvo aqui
        "cenas": [ ... ]}        # cada cena começa quando a voz diz "de" (a 1ª começa em 0); trocar a cada 2,5-5 s
O robô fica PEQUENO, no canto inferior esquerdo, em todas as cenas (pedido do Lipe, 23/12): "pose" e "humor" valem para ele; "mini": false esconde.
O vídeo mistura VÍDEOS REAIS com elementos animados:
  {"tipo": "video", "video": "clip.mp4", "ini": 2.5, "vel": 1, "foco": 0.5, "credito": "Vídeo: Bosch", "titulo": "...", "grafico": "rede"}
       ini = segundo de início; foco = parte da largura que aparece (0 esquerda, 1 direita); brilho = gama (1.3 clareia); escurece = 0 a 1; no lugar de "video" aceita "foto"
       grafico (opcional, por cima): rede, chat, notas, papeis, coracoes, pausa, alerta, numero (com "numero", "sufixo"), barra (IA sobe até um limite, sem números), selo (carimbo, com "selo": "PROPOSTA"), porta (porta que fecha, com "placa"), falta (barras esperado x hoje em escala, com "numero" e "fonte"), empilha (fotos do céu que se juntam até sobrar um ponto), mira (trava num ponto), tamanho (dois astros em escala, com "maior", "menor" e "razao")
  {"tipo": "elenco", "elenco": "casamento", "video": "clip.mp4", ...}     # robozinhos em cima de um vídeo real
Outras cenas (todas aceitam titulo, destaque [palavras em amarelo], chapeu):
  {"tipo": "robo", "pose": "explica", "humor": "curioso", "plano": "perto|medio", "cta": "COMENTA AQUI"}   # robô grande: usar pouco
  {"tipo": "telao", "foto": "a.jpg", "credito": "Foto: Nome (CC BY 4.0)", "titulo": "...", "pose": "aponta"}  # foto real no telão
  {"tipo": "telao", "numero": "2", "sufixo": " dias", "titulo": "legenda do número"}
  {"tipo": "telao", "lista": ["um", "dois", "três"], "titulo": "..."}
  {"tipo": "telao", "titulo": "FRASE GRANDE NO TELÃO"}      {"tipo": "telao", "chat": true, "titulo": "..."}
  {"tipo": "elenco", "elenco": "trabalho|arte|filha|casamento|alerta|desligados|inspecao|teto", "titulo": "..."}         # encenação
Poses: parado, explica, aponta, festa, susto, pensa, para, maos. Humores: normal, feliz, curioso, surpreso, serio, amor.
Elenco novo: criar em robo_ia/palco.js (grupo + agente + função e.f), só com personagens próprios, nunca marca ou robô famoso.
"""
import difflib, functools, http.server, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, wave
import numpy as np
from PIL import Image, ImageOps
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import video_materia as vm
FPS, SR = 30, 44100
norm = lambda s: re.sub(r"[^\wà-ú0-9ª%]", "", s.lower())
run = functools.partial(subprocess.run, check=True)

def pcm(path, sr):
    return np.frombuffer(run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)

def ouvir(audio, salvar):
    from faster_whisper import WhisperModel          # pip install faster-whisper
    seg, _ = WhisperModel("small", compute_type="int8").transcribe(pcm(audio, 16000), language="pt", word_timestamps=True)
    w = [[x.word.strip(), float(x.start), float(x.end)] for s in seg for x in s.words]
    json.dump(w, open(salvar, "w"), ensure_ascii=False); return w

def tempos(script, audio, dur, ouvidas):
    """Casa as palavras do roteiro com as ouvidas: legenda e cenas no tempo real da voz."""
    ch = vm.timings(script, audio, dur); ws = [x for c in ch for x in c[0].split()]; A = [norm(x) for x in ws]; R = [None] * len(A)
    for i, j, n in difflib.SequenceMatcher(None, A, [norm(x[0]) for x in ouvidas], False).get_matching_blocks():
        for k in range(n): R[i + k] = ouvidas[j + k][1]
    print("palavras sem tempo exato:", [w for w, r in zip(ws, R) if r is None]); R[0] = R[0] or 0.0
    for i in range(len(R)):
        if R[i] is None:
            j = next((k for k in range(i, len(R)) if R[k] is not None), None); R[i] = R[i - 1] + ((R[j] - R[i - 1]) / (j - i + 1) if j else .2)
    leg, i = [], 0
    for c in ch: leg.append([c[0], R[i], 0]); i += len(c[0].split())
    for k, c in enumerate(leg): c[2] = leg[k + 1][1] if k + 1 < len(leg) else dur
    return leg, list(zip(A, R))

def achar(words, frase, depois):
    ph = [norm(x) for x in frase.split()]
    for i in range(len(words) - len(ph) + 1):
        if words[i][1] >= depois - .01 and all(words[i + k][0] == p for k, p in enumerate(ph)): return words[i][1]
    raise SystemExit(f"trecho não achado na fala: {frase!r} (use palavras exatas do roteiro, sem as tags)")

def efeitos(cortes, D, path):
    """Um 'vush' curto em cada troca de cena, sintetizado aqui."""
    x = np.zeros(int(D * SR)); rd = np.random.default_rng(3); n = int(.34 * SR); u = np.linspace(0, 1, n)
    r = np.convolve(rd.standard_normal(n), np.ones(14) / 14, "same") * np.sin(np.pi * u) ** 2 * .5
    for c in cortes:
        a = max(0, int((c - .14) * SR)); m = min(n, len(x) - a); x[a:a + m] += r[:m]
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).clip(-32767, 32767).astype("<i2").tobytes())

class Quieto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main(spec_path, out):
    spec = json.load(open(spec_path)); raiz = pathlib.Path(spec_path).resolve().parent; P = lambda p: str(p if os.path.isabs(p) else raiz / p)
    script = open(P(spec["script"])).read().strip() if spec["script"].endswith(".txt") else spec["script"]; voz = P(spec["audio"])
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voz], capture_output=True, text=True).stdout); D = dur + .6
    tp = P(spec.get("tempos", "w.json")); leg, words = tempos(script, voz, dur, json.load(open(tp)) if os.path.exists(tp) else ouvir(voz, tp))
    a = pcm(voz, 24000); hop = 24000 // FPS; e = np.array([np.sqrt((a[i:i + hop] ** 2).mean()) for i in range(0, len(a) - hop, hop)])
    env = ((e / np.percentile(e, 93)).clip(0, 1) ** .8).round(3).tolist() + [0] * FPS          # abertura da boca
    tmp = pathlib.Path(tempfile.mkdtemp()); shutil.copytree(HERE / "robo_ia", tmp / "p"); p = tmp / "p"; shutil.copy(HERE.parent / "public/marca/logo-percepcao.png", p / "logo.png"); (p / "fontes").mkdir()
    for f in ("Black", "Bold", "SemiBold"): shutil.copy(f"/usr/share/fonts/opentype/inter/Inter-{f}.otf", p / "fontes")
    t = 0.0
    for i, c in enumerate(spec["cenas"]):
        if i: t = achar(words, c["de"], t); c["t0"] = max(0, t - .1)
        else: c["t0"] = 0.0
        if c.get("foto"): im = ImageOps.exif_transpose(Image.open(P(c["foto"]))).convert("RGB"); im.thumbnail((1600, 1600)); c["foto"] = f"foto{i}.jpg"; im.save(p / c["foto"], quality=92)
    for c, n in zip(spec["cenas"], spec["cenas"][1:] + [{"t0": D}]): c["t1"] = n["t0"]
    for i, c in enumerate(spec["cenas"]):                      # vídeo real: vira quadros 1080x1440, sem som
        if not c.get("video"): continue
        nq = int((c["t1"] - c["t0"]) * FPS) + 2; c["quadros"], c["nq"] = f"v{i}", nq; (p / f"v{i}").mkdir(); f = c.get("foco", .5)
        run(["ffmpeg", "-loglevel", "error", "-stream_loop", "-1", "-ss", str(c.get("ini", 0)), "-i", P(c["video"]), "-an", "-vf",
             f"setpts=PTS/{c.get('vel', 1)},fps={FPS},scale=1080:1440:force_original_aspect_ratio=increase,crop=1080:1440:(iw-1080)*{f}:(ih-1440)/2" + (f",eq=gamma={c['brilho']}" if c.get("brilho") else ""), "-frames:v", str(nq), "-q:v", "3", str(p / f"v{i}/%05d.jpg")])
    cot = ""
    if spec.get("cotacao"): import cotacao; cot = cotacao.texto()[0]
    json.dump(dict(fps=FPS, dur=D, cenas=spec["cenas"], legendas=leg, env=env, rotulo=spec.get("rotulo", "NOTÍCIA DE IA"), cotacao=cot), open(p / "job.json", "w"), ensure_ascii=False)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quieto, directory=str(p))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    node = lambda *x: ["node", str(HERE / "robo_ia/render.cjs"), f"http://127.0.0.1:{srv.server_port}/palco.html", *map(str, x)]; amb = {**os.environ, "NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}
    print("cenas:", [(c["t0"].__round__(1), c.get("elenco") or c["tipo"]) for c in spec["cenas"]])
    if os.environ.get("ONLY"):
        o = pathlib.Path("/tmp/robo_ia"); o.mkdir(exist_ok=True); run(node(o, ",".join(str(int(float(x) * FPS)) for x in os.environ["ONLY"].split(","))), env=amb); print("quadros em /tmp/robo_ia"); return
    N = int(D * FPS); k = os.cpu_count() or 2; lim = [N * i // k for i in range(k + 1)]
    ps = [subprocess.Popen(node(tmp, f"{lim[i]}-{lim[i + 1]}", tmp / f"s{i}.mjpeg"), env=amb) for i in range(k)]
    if any([q.wait() for q in ps]): sys.exit("a renderização falhou")
    with open(tmp / "v.mjpeg", "wb") as f:
        for i in range(k): f.write((tmp / f"s{i}.mjpeg").read_bytes())
    efeitos([c["t0"] for c in spec["cenas"][1:]], D, str(tmp / "fx.wav")); mus = P(spec["trilha"]) if spec.get("trilha") else str(HERE / "trilha/trilha.mp3")
    af = (f"[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR},apad,atrim=0:{D:.2f},asplit[vz][sc];[2:a]aresample={SR},volume=-18dB,afade=t=in:st=0:d=1,afade=t=out:st={D - 1.8:.2f}:d=1.8[m0];"
          f"[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=500[m1];[3:a]volume=-15dB[fx];[vz][m1][fx]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.89[a]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "mjpeg", "-framerate", str(FPS), "-i", str(tmp / "v.mjpeg"), "-i", voz, "-stream_loop", "-1", "-t", f"{D:.2f}", "-i", mus, "-i", str(tmp / "fx.wav"), "-filter_complex", af,
         "-map", "0:v", "-map", "[a]", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-t", f"{D:.2f}", "-movflags", "+faststart", out]); shutil.rmtree(tmp); print("ok", out, f"{D:.1f}s")

if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
