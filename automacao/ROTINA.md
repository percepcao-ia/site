# Rotina diária (9h, America/Sao_Paulo) — 1 edição por dia

1. **Temas (Google Trends, últimas 4 horas):** ler https://trends.google.com/trending/rss?geo=BR (equivale a trends.google.com.br/trending?geo=BR&hours=4) e considerar **só os itens com `pubDate` (início da alta) nas 4 horas anteriores à execução**. Ordenar por `ht:approx_traffic` e escolher **5 assuntos, um de cada**: Política, Economia, Entretenimento, Games, Tecnologia (classificar pelo termo + `ht:news_item_title`).
   - Se uma categoria não tiver tema nas últimas 4h, ampliar a janela para 24h no Trends; só em último caso usar o assunto mais buscado dela nos portais confiáveis, e avisar o Lipe na prévia.
   - Evitar crimes contra vulneráveis e boatos.
2. **Pesquisa:** ler as matérias do feed e pelo menos mais uma fonte confiável por assunto.
3. **Texto** (PROMPT_LIPE.md): resumo autoral e humanizado ≤1400 caracteres, iniciando com CTA sem clichês, título chamativo, hashtags.
   - **Regras obrigatórias em LINGUAGEM.md:** só fatos reais e conferidos, e nada de palavras que as redes punem. Rodar `python3 automacao/checar_texto.py` em tudo (edição, roteiros, legendas) e corrigir antes da prévia.
   - **Voz (estilo):** sem "bom dia" nem bordões; emocional e um pouco acelerada. Abrir direto com o fato mais forte (número, nome). Modelo eleven_v4 com tags de emoção ([excited], [curious], [warmly], [surprised]) e números em algarismos; depois acelerar 8% (`atempo=1.08`).
   - **Notícia triste ou delicada (pedido do Lipe, 15/12):** falecimento, tragédia, acidente, doença, violência, desastre, crise humanitária ou vítimas. Aqui o tom deve ser empático, sério e mais calmo, para não soar desumano:
     - Voz: usar só [serious], [calm], [softly] e [warmly]. Nada de [excited], [surprised] ou exclamações. Velocidade normal, sem o `atempo=1.08`, e pausas um pouco maiores.
     - Texto: abrir com o fato e com respeito às vítimas e famílias, não com um "gancho" chocante. Sem piada, ironia, trocadilho, "reviravolta" ou suspense. Final com uma reflexão ou com informação útil (como ajudar, onde buscar apoio), e não "comenta aqui".
     - Vídeo e legenda: título sóbrio, sem emoji festivo e sem "marca quem vai com você". Se o vídeo inteiro for desse tipo, avisar na prévia.
     - Em uma edição mista, cada trecho tem o seu tom. No áudio do site, a notícia delicada vem com [serious] ou [calm], mesmo que as outras sejam animadas.
4. **Imagem de referência (blog, 3:2):** uma por matéria, sempre com crédito.
   - Preferir fontes com licença de reuso: Agência Brasil (CC BY, crédito "Foto: Nome/Agência Brasil"), Wikimedia Commons (licença livre, crédito do autor + licença), kits de imprensa oficiais (games/tecnologia), Agência Senado/Câmara/gov.br.
   - Não usar fotos de agências pagas (Reuters, AP, AFP, Getty, Folhapress) só com crédito: crédito não dá direito de uso.
   - `python3 automacao/imagem_blog.py ref.jpg public/midia/AAAA-MM-DD/<n>.jpg "Foto: …"` e preencher `credit` na matéria.
5. **Áudio do site:** ElevenLabs, voz TAKuKj9mZMza3cA9jgXT, eleven_v4 (estilo acima), roteiro único e curto da edição (~350 caracteres, ~20 s) → `public/midia/AAAA-MM-DD/audio.mp3`.
6. **Redes (plano econômico, guia visual do site: fundo #272727, destaque amarelo #FFC72C, texto #F9F9F9, Inter, logo oficial redonda; sem azul):**
   - **2 vídeos/dia** (Reels + Shorts + TikTok), das 2 matérias mais fortes, ~50 s cada (roteiro ~850 caracteres; gancho nos 2 primeiros segundos, pergunta no final). Todo vídeo leva a faixa com **dólar e euro do dia** (PTAX do Banco Central, automático via automacao/cotacao.py; pedido do Lipe) e legenda um pouco menor. `python3 automacao/video_materia.py spec.json redes/videos/<n>-<categoria>.mp4`.
   - **Carrossel do Instagram:** capa com as 5 manchetes, 1 slide por matéria, slide final "link na bio". `python3 automacao/carrossel_edicao.py …`; converter os PNG para JPEG (o Instagram só aceita JPEG em carrossel).
   - **Legendas:** gancho + resumo em 1-2 frases + pergunta + "Siga a @percepcao.ia…" + 6-9 hashtags do tema. YouTube: SEMPRE começar a descrição com "🔔 Inscreva-se: https://youtube.com/@PercepcaoI.A?sub_confirmation=1" (o script já faz). "Link na bio" só quando a edição já estiver no site.
   - `render.py` e `video.sh` (navy/amarelo) estão fora do guia: não usar.
7. **Edição:** `src/content/edicoes/AAAA-MM-DD.md` (title dd/mm/aaaa, slug dd-mm-aaaa, cover, audio, stories[categoria, título, imagem, crédito, texto, fontes]). Áudio do site curto (~20 s, ~350 caracteres) para economizar créditos.
8. **Aprovação (sempre):** branch `edicao-AAAA-MM-DD` a partir da main + PR "Edição dd/mm/aaaa" + prévia ao Lipe no projeto (prints do site, vídeos, carrossel, legendas, resultado do checar_texto). Nada é publicado sem o ok dele.
9. **Depois do ok:** merge do PR na main (publica percepcaoia.com em ~1 min), copiar vídeos e JPEGs do carrossel para `public/redes/AAAA-MM-DD/` (o Instagram precisa de URL pública) e postar:
   - Instagram (pedido do Lipe, 15/12): Reels só na aba Reels (`share_to_feed=false`, o script já faz) e o carrossel na grade do perfil.
   - Instagram: `python3 automacao/publicar_instagram.py carrossel …` e `reel …` com `--base https://percepcaoia.com/redes/AAAA-MM-DD --legenda … --publicar`.
   - YouTube: `python3 automacao/publicar_youtube.py video.mp4 --titulo … --descricao … --publicar` (sobe privado até a auditoria; Lipe muda para público).
   - TikTok: em análise (enviado 14/12). Até aprovar, Lipe posta pelo celular com os vídeos e legendas da prévia.
   - Responder na thread com os links de tudo.
