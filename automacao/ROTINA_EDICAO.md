# Edição das 9h (todo dia, começa às 8h10)
Ler antes o `ROTINA.md`.

1. **Pesquisa do dia** (seção 1 do `ROTINA.md`), que também serve aos vídeos das 17h e das 20h.
2. **Dia útil: 5 matérias, uma de cada:** Política, Economia, Entretenimento, Games e Tecnologia. No Trends, dar preferência ao que começou a subir nas últimas 4 horas. Sábado, domingo e feriado: ver a última seção.
3. **Texto** (`PROMPT_LIPE.md`): resumo autoral e humanizado de até 1400 caracteres, abrindo com CTA sem clichê, e título chamativo de até ~95 caracteres (acima disso o carrossel corta). Lista no texto: "• item", com duas linhas em branco entre os itens.
4. **Imagem 3:2 por matéria, com crédito:** `python3 automacao/imagem_blog.py ref.jpg public/midia/AAAA-MM-DD/<n>.jpg "Foto: ..."`. Foto em pé: fazer antes um fundo desfocado 1536x1024.
5. **Áudio do site:** ~350 caracteres (~20 s) em `public/midia/AAAA-MM-DD/audio.mp3`.
6. **Arquivo da edição:** `src/content/edicoes/AAAA-MM-DD.md` (title dd/mm/aaaa, slug dd-mm-aaaa, cover, audio, stories com categoria, título, imagem, crédito, texto e fontes). Copiar o formato da última edição.
7. **2 vídeos de ~50 s** (roteiro de ~800 a 850 caracteres) das 2 matérias mais fortes: `python3 automacao/motion_noticia.py spec.json <saida>.mp4` (cenas no cabeçalho do script, exemplo em `exemplos/`). Notícia mistura imagens reais do fato com cenas animadas, leva a faixa de dólar e euro (`"cotacao": true`) e a trilha A (`automacao/trilha/trilha.mp3`). Se o tema for games, usar `games2d.py` (`ROTINA_17H.md`).
8. **Carrossel:** `python3 automacao/carrossel_edicao.py ...`, com capa das 5 manchetes, 1 slide por matéria e final "link na bio". Converter para JPEG.
9. **PR e prévia:** branch da edição a partir da main, PR "Edição dd/mm/aaaa" já com os vídeos e os JPEGs em `public/redes/AAAA-MM-DD/` (um merge só). `npm ci` antes do build local. Prévia: prints do site (celular e computador), vídeos, carrossel, Story, legendas e resultado do `checar_texto.py`.
10. **Depois do ok:** merge na main; esperar 3 rodadas seguidas de resposta 200 em todas as mídias (~3 min).
    - Instagram, direto: `python3 automacao/publicar_instagram.py carrossel ...` e `reel ...` com `--base https://percepcaoia.com/redes/AAAA-MM-DD --legenda ... --publicar`. Erro 9004 ou 2207076: repetir 30 s depois, conferindo se não saiu.
    - TikTok e Story pelo Buffer; YouTube privado (seção 5 do `ROTINA.md`). O segundo vídeo sai ~10 min depois do primeiro.

## Sábado, domingo e feriado: edição de curiosidades
- Mesma estrutura, com **5 curiosidades** guiadas pelo que está em alta e pela data, sempre com fonte confiável (NASA, FAPESP, universidades, fabricantes).
- Front matter com `tipo: curiosidades`, `ticker` vazio e vídeos com `"cotacao": false`.
- Vídeo 1: espaço ou ciência. Vídeo 2: bicho estranho ou corpo humano (no texto, "organismo"). Trilha de mistério: `/mnt/project-files/edicoes/2026-12-19/musica/misterio-a.mp3` no campo `"trilha"`.
- Final: "Manda pra quem...". Não escolher temas para as 17h e as 20h, porque nesses dias só sai a edição.
