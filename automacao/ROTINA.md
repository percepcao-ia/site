# Rotina diária (America/Sao_Paulo) — 1 edição por dia + vídeos

**Dias úteis (pedido do Lipe, 19/12): 4 vídeos por dia, todos no estilo motion (`automacao/motion_noticia.py`).**
| Horário | O que sai | Tema |
|---|---|---|
| 9h (rotina das 8h45) | edição do site + carrossel + **2 vídeos** | notícias das 2 matérias mais fortes (Google Trends) |
| depois das 12h (rotina das 11h40) | **1 vídeo** | o tema com mais hype entre games, entretenimento e mistério |
| 15h (rotina das 14h40, depende do ok do Lipe para ligar) | **1 vídeo de IA** | a notícia de inteligência artificial de maior impacto do dia, apresentada pelo robô 3D |
| depois das 17h (rotina das 16h40) | **1 vídeo** | outro tema com hype (não repetir o tema nem a área do vídeo das 12h) |

Fins de semana e feriados: continua a edição de curiosidades (seção no fim), também em motion.


1. **Temas (Google Trends, últimas 4 horas):** ler https://trends.google.com/trending/rss?geo=BR (equivale a trends.google.com.br/trending?geo=BR&hours=4) e considerar **só os itens com `pubDate` (início da alta) nas 4 horas anteriores à execução**. Ordenar por `ht:approx_traffic` e escolher **5 assuntos, um de cada**: Política, Economia, Entretenimento, Games, Tecnologia (classificar pelo termo + `ht:news_item_title`).
   - Se uma categoria não tiver tema nas últimas 4h, ampliar a janela para 24h no Trends; só em último caso usar o assunto mais buscado dela nos portais confiáveis, e avisar o Lipe na prévia.
   - Evitar crimes contra vulneráveis e boatos.
2. **Pesquisa:** ler as matérias do feed e pelo menos mais uma fonte confiável por assunto.
3. **Texto** (PROMPT_LIPE.md): resumo autoral e humanizado ≤1400 caracteres, iniciando com CTA sem clichês, título chamativo, hashtags.
   - **Regras obrigatórias em LINGUAGEM.md:** só fatos reais e conferidos, e nada de palavras que as redes punem. Rodar `python3 automacao/checar_texto.py` em tudo (edição, roteiros, legendas) e corrigir antes da prévia.
   - **Voz (estilo):** sem "bom dia" nem bordões; emocional e um pouco acelerada. Abrir direto com o fato mais forte (número, nome). Modelo eleven_v4 com tags de emoção ([excited], [curious], [warmly], [surprised]) e números em algarismos; depois acelerar 8% (`atempo=1.08`).
   - **Abertura das notícias (pedido do Lipe, 22/12):** animada, mas sem gritar. Vale para os 2 vídeos das 9h e o áudio do site nos dias úteis:
     - Nunca abrir com [excited], [surprised] ou outra tag de euforia, nem usar "!" ou palavras em MAIÚSCULAS na primeira frase. Abrir com [curious] ou [warmly] (ou [serious], se o fato pedir) e deixar a animação crescer depois. No meio da fala, [excited] pode, com moderação.
     - Depois do `atempo`, rodar `python3 automacao/suavizar_inicio.py voz.mp3 voz-suave.mp3`, usar o arquivo suave no vídeo/site e ouvir ou medir a abertura antes da prévia.
     - Games, entretenimento, mistério e curiosidades continuam com os estilos já combinados (e nunca sussurro, sem [whispers]).
   - **Empatia com o tema (Lipe, 15/12 e 22/12), em qualquer vídeo ou áudio:** em falecimento, tragédia, acidente, doença, violência, desastre ou vítimas, narrar com respeito, sério e mais calmo: só [serious], [calm], [softly] e [warmly], sem exclamação, sem gancho chocante, sem piada e sem "comenta aqui". Em edição mista, cada trecho tem o seu tom.
4. **Imagem de referência (blog, 3:2):** uma por matéria, sempre com crédito.
   - Preferir fontes com licença de reuso: Agência Brasil (CC BY, crédito "Foto: Nome/Agência Brasil"), Wikimedia Commons (licença livre, crédito do autor + licença), kits de imprensa oficiais (games/tecnologia), Agência Senado/Câmara/gov.br.
   - Não usar fotos de agências pagas (Reuters, AP, AFP, Getty, Folhapress) só com crédito: crédito não dá direito de uso.
   - `python3 automacao/imagem_blog.py ref.jpg public/midia/AAAA-MM-DD/<n>.jpg "Foto: …"` e preencher `credit` na matéria.
5. **Áudio do site:** ElevenLabs, voz TAKuKj9mZMza3cA9jgXT, eleven_v4 (estilo acima), roteiro único e curto da edição (~350 caracteres, ~20 s) → `public/midia/AAAA-MM-DD/audio.mp3`.
6. **Redes (plano econômico, guia visual do site: fundo #272727, destaque amarelo #FFC72C, texto #F9F9F9, Inter, logo oficial redonda; sem azul):**
   - **2 vídeos às 9h** (Reels + Shorts + TikTok), das 2 matérias mais fortes, ~50 s cada (roteiro ~850 caracteres; gancho nos 2 primeiros segundos, pergunta no final). Todo vídeo de notícia leva a faixa com **dólar e euro do dia** (`"cotacao": true`, PTAX do Banco Central via automacao/cotacao.py; pedido do Lipe).
   - **Estilo motion em TODOS os vídeos (Lipe aprovou em 19/12):** `python3 automacao/motion_noticia.py spec.json redes/videos/<n>-<tema>.mp4` (ver o cabeçalho do script). Uma cena nova a cada 4-7 s, presa a um trecho da fala (`"de"`). Notícia = misturar **imagens reais** do fato (cenas `foto`/`video` com crédito, nome da pessoa no crédito) com cenas animadas (`numero`, `frase`, `lista`, `comparacao`) e fechar com `pergunta`. Mínimo de 3 imagens reais diferentes por notícia. Conferir quadros antes de renderizar (`ONLY=1,10,20 python3 …`). `video_materia.py` fica só como reserva.
   - Trilha: notícias = `automacao/trilha/trilha.mp3` (trilha A); mistério/curiosidades = trilha de mistério (`"trilha"` no spec).
   - **Carrossel do Instagram:** capa com as 5 manchetes, 1 slide por matéria, slide final "link na bio". `python3 automacao/carrossel_edicao.py …`; converter os PNG para JPEG (o Instagram só aceita JPEG em carrossel).
   - **Legendas:** gancho + resumo em 1-2 frases + pergunta + "Siga a @percepcao.ia…" + **no máximo 5 hashtags** (2 fixas: #noticias ou #curiosidades/#games/#entretenimento/#misterio + #percepcaoia; e 3 do tema). Nada de #fy, #pravoce, #hoje, #semana, #dia (decisão do Lipe, 19/12). YouTube: SEMPRE começar a descrição com "🔔 Inscreva-se: https://youtube.com/@PercepcaoI.A?sub_confirmation=1" (o script já faz). "Link na bio" só quando a edição já estiver no site.
   - `render.py` e `video.sh` (navy/amarelo) estão fora do guia: não usar.
7. **Edição:** `src/content/edicoes/AAAA-MM-DD.md` (title dd/mm/aaaa, slug dd-mm-aaaa, cover, audio, stories[categoria, título, imagem, crédito, texto, fontes]). Áudio do site curto (~20 s, ~350 caracteres) para economizar créditos.
8. **Aprovação (sempre):** branch `edicao-AAAA-MM-DD` a partir da main + PR "Edição dd/mm/aaaa" + prévia ao Lipe no projeto (prints do site, vídeos, carrossel, legendas, resultado do checar_texto). Nada é publicado sem o ok dele.
9. **Depois do ok:** merge do PR na main (publica percepcaoia.com em ~1 min), copiar vídeos e JPEGs do carrossel para `public/redes/AAAA-MM-DD/` (o Instagram precisa de URL pública) e postar:
   - **Teste de 3 dias (20, 21 e 22/12, decisão do Lipe em 19/12): Reels TAMBÉM no feed.** Usar o `publicar_instagram.py` da main sem `--so-reels` (share_to_feed=true). Do dia 23/12 em diante, voltar a `--so-reels` só se o Lipe decidir, olhando o alcance do teste. Não usar a cópia do script da branch rotina-tom-empatico (ela força só a aba Reels).
   - **YouTube:** se o Lipe confirmar (conversa de estratégia de 20/12) que os Shorts enviados pela API ficam sem alcance até a auditoria do Google, NÃO subir pela API: entregar vídeo + título + descrição para ele postar pelo celular. Até essa confirmação, seguir subindo pela API.
   - Instagram: `python3 automacao/publicar_instagram.py carrossel …` e `reel …` com `--base https://percepcaoia.com/redes/AAAA-MM-DD --legenda … --publicar`.
   - YouTube: `python3 automacao/publicar_youtube.py video.mp4 --titulo … --descricao … --publicar` (sobe privado até a auditoria; Lipe muda para público). O script manda **categoria 24 (Entretenimento)**, idioma e áudio pt-BR: os Shorts com categoria 25 (Notícias) ficaram com 0-8 views, e os enviados à mão com 24 tiveram 66 a 1.857 (comparação de 21/12).
   - TikTok: em análise (enviado 14/12). Até aprovar, Lipe posta pelo celular com os vídeos e legendas da prévia.
   - Responder na thread com os links de tudo.

## Vídeos das 12h e das 17h (dias úteis): games, entretenimento e mistério
1. **Radar:** `python3 automacao/hype.py --json hype.json` (Google Trends BR + YouTube em alta BR + buscas de mistério das últimas 48 h, com nota de hype 0-100 por área).
2. **Escolha do tema (perguntar às IAs):** pegar os 3-5 melhores candidatos do radar e perguntar qual tem mais chance de "hypar" no Brasil hoje:
   - **IA do Google:** pesquisar o tema (modo IA / resumo do Google) e ver se é assunto do momento.
   - **IA do Instagram (Meta AI) e do TikTok:** se o computador do Lipe estiver conectado, usar o navegador do app (TikTok Creative Center: hashtags e músicas em alta no Brasil; busca do TikTok/Instagram pelo tema). Na nuvem esses sites não abrem: aí decidir só pelo radar + pesquisa na web e **avisar na prévia** que as IAs do Instagram/TikTok não foram consultadas.
   - Critérios: alta nas últimas 24-48 h, interesse do público BR, dá pra contar em 45 s com imagem real ou cena animada, fonte confiável. Evitar tema já usado nos últimos 3 dias.
   - 12h e 17h não repetem a mesma área no dia (ex.: 12h games, 17h mistério). Mistério sempre com base real (caso, descoberta, fenômeno com fonte); nada de boato apresentado como fato.
3. **Roteiro** ~700-850 caracteres, gancho no 1º segundo, pergunta/"manda pra quem…" no final, `checar_texto.py`. Voz: games/entretenimento animada ([excited], [playful]); mistério com [mysterious], [curious], em voz normal: **nunca sussurrada, sem a tag [whispers]** (Lipe, 21/12). Sem cotação (`"cotacao": false`).
   - **GAMES = estilo 2D pixel art (pedido do Lipe, 22/12):** usar `python3 automacao/games2d.py spec.json saida.mp4` no lugar do `motion_noticia.py` (cenas no cabeçalho do script; aceita o mesmo spec). Abrir com `abertura`, trocar de cena a cada 3-6 s, usar pelo menos 2 fotos reais com crédito (cena `foto`), 1 cena de ação (`chefao`, `trancado` ou `corrida`) e fechar com `versus` ou `pergunta`. Preencher `tempos` com os tempos reais das palavras, já divididos pelo atempo. Trilha 8-bit própria e efeitos sonoros entram sozinhos. Nunca desenhar personagem ou logo de jogo real. **Personagens e posições variam a cada vídeo e a cada cena (Lipe, 23/12):** não preencher `personagem`, `objeto`, `chefe`, `itens` nem o `icone` da cena `frase`, porque o script sorteia quem está há mais tempo sem aparecer e anota em `/mnt/project-files/automacao/games2d-usados.json`; só fixar quando a notícia pedir. Conferir com `python3 automacao/games2d.py elenco folha.png`. Notícia triste de games: continuar no `motion_noticia.py`.
4. **Imagens:** kits de imprensa oficiais (publishers de games, estúdios, streamings), Wikimedia, NASA. Nunca baixar trailer do YouTube.
5. **Prévia** ao Lipe no projeto (vídeo + legendas de IG/YT/TikTok + por que esse tema foi escolhido, com os números do radar). Só publicar depois do ok: arquivos em `public/redes/AAAA-MM-DD/<hora>-<tema>.mp4` (PR pequeno + merge para ter URL pública), Reel no Instagram (só na aba Reels), Short no YouTube, TikTok pelo Lipe.
6. Legenda: no máximo 5 hashtags: #percepcaoia + #games/#entretenimento/#misterio + 3 do tema. Publicação segue as regras do passo 9 acima (teste de Reels no feed, YouTube pela API ou pelo celular).

## Vídeo de IA das 15h, com o robô apresentador (pedido do Lipe, 23/12)
1. **Tema:** a notícia de IA de maior impacto do dia. Procurar no Google News RSS ("inteligência artificial when:1d", "OpenAI when:2d", "robô IA when:1d", uma busca por vez) e na web. Critérios: repercussão no Brasil nas últimas 24-48 h, efeito na vida das pessoas e uma história que dá para encenar. Não repetir tema dos últimos 3 dias nem o de tecnologia da edição do dia. Conferir em pelo menos 2 fontes confiáveis.
2. **Roteiro:** ~850 a 900 caracteres (~50 s), no tom das notícias (abertura sem gritar, [curious]/[warmly]/[serious]). Explicar termos técnicos com palavras simples. Não tratar a IA como pessoa: se a história parecer "humana", dizer que isso não prova sentimentos. Pergunta no final. Rodar `checar_texto.py`.
3. **Voz:** a do Lipe, `atempo=1.08` e `suavizar_inicio.py`.
4. **Vídeo:** `python3 automacao/robo_ia.py spec.json saida.mp4` (cenas no cabeçalho do script; exemplo em `automacao/exemplos/robo-ia-23-12.json`). Formato pedido pelo Lipe em 23/12:
   - **Robô pequeno, no canto**, comentando em todas as cenas (o script já faz). Não usar o robô grande no centro.
   - **Misturar vídeos reais com elementos animados** que exemplificam a fala: metade ou mais das cenas com vídeo real (`"video"`), vários com gráfico por cima (`"grafico"`: rede, chat, notas, papeis, coracoes, pausa, alerta, numero), e de 3 a 6 encenações com o elenco de robozinhos (`"elenco"`, que também pode ficar em cima de um vídeo real). Trocar de cena a cada 1,5-4 s.
   - **De onde vêm os vídeos reais:** primeiro, imagens de imprensa da empresa da notícia, se os termos permitirem, com o crédito pedido; depois Coverr (uso comercial grátis; não usar os premium nem os gerados por IA) e Wikimedia Commons (CC BY/BY-SA/domínio público, com crédito). Nunca baixar trecho de TV, de YouTube ou de rede social sem licença.
   - Todo vídeo real leva `"credito"`. Se não mostrar o fato em si, escrever "Imagem ilustrativa" ou o que aparece ("Fábrica de chips · Vídeo: Bosch"). Clip escuro: usar `"brilho"`.
   - Se o elenco pronto não servir, criar uma encenação nova em `robo_ia/palco.js`. Encenação nunca mostra marca nem robô famoso, e o vídeo já escreve "Ilustração: Percepção I.A" nela. Notícia triste: sem elenco, robô sério.
5. Conferir quadros de TODAS as cenas (`ONLY=...`) antes de renderizar. Faixa de dólar e euro ligada (`"cotacao": true`) nos dias úteis.
6. **Prévia, ok do Lipe e publicação:** iguais às dos vídeos das 12h e das 17h. Hashtags: #noticias #percepcaoia + 3 do tema.

## Stories do Instagram (modelo aprovado pelo Lipe em 23/12)
**Só começar depois que o teste do Buffer passar** (ver `stories-instagram.md` na memória do projeto). Cada Story entra na mesma prévia da edição ou do vídeo e só sai com o ok do Lipe.
1. **Manhã, junto com a edição:** `python3 automacao/stories.py manha src/content/edicoes/AAAA-MM-DD.md <saida> titulos.json`. O `titulos.json` traz títulos de até ~55 letras, no formato `{"1": "...", ...}`; passar no `checar_texto.py`. Postar o `story-manha.mp4` depois que a edição estiver no ar.
2. **Depois do Reel das 12h e do das 17h:** `python3 automacao/stories.py video <video.mp4> <saida.mp4> --chapeu GAMES --titulo "..." --corte <segundos>`. O corte fica entre 15 e 25 s, no fim de uma frase que deixa curiosidade (usar os tempos da voz). Postar só depois que o Reel estiver publicado.
3. Conferir quadros do começo, do meio e do fim antes da prévia.
4. **Buffer:** `create_post` no canal do Instagram, `type: story`, `schedulingType: automatic`, `shouldShareToFeed: false`. Não preencher `text`, `link` nem figurinhas: com qualquer um deles o Buffer só manda um lembrete para o celular.

## Fins de semana e feriados: edição de curiosidades (decisão do Lipe, 17/12)
- Mesma estrutura (site + áudio + 2 vídeos + carrossel), mas com **5 curiosidades** em vez de notícias, guiadas pelo que está em alta (YouTube mostPopular BR, Trends, TikTok) e sempre com fonte confiável (NASA, FAPESP, universidades, fabricantes).
- Front matter com `tipo: curiosidades` e **sem cotação** (`ticker` vazio; vídeos com `"cotacao": false`).
- Vídeo 1: espaço/ciência; vídeo 2: bicho estranho ou corpo humano. Voz com tom divertido e de mistério ([mysterious], [curious], [playful]), envolvente e em voz normal: **nunca sussurrada, sem a tag [whispers]** (Lipe, 21/12); trilha de mistério própria (ElevenLabs efeitos sonoros v3) em vez da trilha A.
- Hashtags: #curiosidades #percepcaoia + 3 do tema. Final: "Manda pra quem...".
