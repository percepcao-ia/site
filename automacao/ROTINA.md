# Rotina diária (9h, America/Sao_Paulo)

1. **Trends:** ler https://trends.google.com/trending/rss?geo=BR e escolher 5 assuntos diversificados (no máximo 1 de cada categoria; evitar crimes contra vulneráveis e boatos).
2. **Pesquisa:** ler as matérias do feed + ao menos mais uma fonte confiável por assunto.
3. **Texto** (seguir PROMPT_LIPE.md): matéria ≤1400 caracteres, título, hashtags, `description` ≤180, e roteiro de voz ~900 caracteres (números por extenso, sem fontes).
4. **Arte:** gerar `spec.json` e rodar `python3 automacao/render.py spec.json public/midia/AAAA-MM-DD/<slug>` → story.png + carrossel_NN.png.
5. **Áudio:** ElevenLabs, voz TAKuKj9mZMza3cA9jgXT, modelo eleven_multilingual_v2, salvar `audio.mp3` na mesma pasta.
6. **Vídeo:** `automacao/video.sh story.png audio.mp3 video.mp4` (≤60s).
7. **Post:** criar `src/content/posts/AAAA-MM-DD-<slug>.md` com image/audio/video/sources.
8. **Aprovação:** abrir PR "Panorama AAAA-MM-DD" e avisar o Lipe. Ao aprovar: merge → site publica sozinho.
9. **Redes (Metricool):** agendar Reels/TikTok/Shorts (vídeo), carrossel e Story, com horários variando alguns minutos entre si e o selo de conteúdo de IA ligado quando houver imagem realista de pessoa.
