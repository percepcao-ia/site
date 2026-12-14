# Rotina diária (9h, America/Sao_Paulo) — 1 edição por dia

1. **Temas (Google Trends, últimas 4 horas):** ler https://trends.google.com/trending/rss?geo=BR (equivale a trends.google.com.br/trending?geo=BR&hours=4) e considerar **só os itens com `pubDate` (início da alta) nas 4 horas anteriores à execução**. Ordenar por `ht:approx_traffic` e escolher **5 assuntos, um de cada**: Política, Economia, Entretenimento, Games, Tecnologia (classificar pelo termo + `ht:news_item_title`).
   - Se uma categoria não tiver tema nas últimas 4h, ampliar a janela para 24h no Trends; só em último caso usar o assunto mais buscado dela nos portais confiáveis, e avisar o Lipe na prévia.
   - Evitar crimes contra vulneráveis e boatos.
2. **Pesquisa:** ler as matérias do feed e pelo menos mais uma fonte confiável por assunto.
3. **Texto** (PROMPT_LIPE.md): resumo autoral e humanizado ≤1400 caracteres, iniciando com CTA sem clichês, título chamativo, hashtags; roteiro de voz (~900 caracteres, números por extenso, sem fontes).
4. **Imagem de referência (blog, 3:2):** uma por matéria, sempre com crédito.
   - Preferir fontes com licença de reuso: Agência Brasil (CC BY, crédito "Foto: Nome/Agência Brasil"), Wikimedia Commons (licença livre, crédito do autor + licença), kits de imprensa oficiais (games/tecnologia), Agência Senado/Câmara/gov.br.
   - Não usar fotos de agências pagas (Reuters, AP, AFP, Getty, Folhapress) só com crédito: crédito não dá direito de uso.
   - `python3 automacao/imagem_blog.py ref.jpg public/midia/AAAA-MM-DD/<n>.jpg "Foto: …"` e preencher `credit` na matéria.
5. **Áudio:** ElevenLabs, voz TAKuKj9mZMza3cA9jgXT, eleven_multilingual_v2 → `public/midia/AAAA-MM-DD/audio.mp3` (≤60s; `video.sh` acelera se passar).
6. **Redes:** arte 9:16 (render.py → story.png, carrossel) + vídeo (video.sh) por matéria.
7. **Edição:** `src/content/edicoes/AAAA-MM-DD.md` (title dd/mm/aaaa, slug dd-mm-aaaa, cover, audio, stories[categoria, título, imagem, crédito, texto, fontes]).
8. **Aprovação:** PR "Edição dd/mm/aaaa" + aviso ao Lipe com prévia. Merge = publica.
9. **Metricool:** agendar Reels/TikTok/Shorts, carrossel e Story, horários variando alguns minutos, selo de IA ligado em imagem realista de pessoa.
