# Vídeo das 17h (dias úteis, começa às 16h10): games, entretenimento ou mistério
Ler antes o `ROTINA.md`.

1. **Tema:** os candidatos das 17h em `python3 automacao/temas.py --ver`. Variar a área de um dia para o outro. Mistério sempre com base real (caso, descoberta ou fenômeno com fonte).
2. **Roteiro** de ~700 a 850 caracteres (~45 s): gancho no 1º segundo e pergunta ou "manda pra quem..." no final. Sem cotação (`"cotacao": false`).
3. **Games = pixel art 2D:** `python3 automacao/games2d.py spec.json saida.mp4` (cenas no cabeçalho; trilha 8-bit e efeitos entram sozinhos).
   - Fórmula que mais rendeu: "Joga X?" + data + prêmio dentro do jogo, com jogo de massa no Brasil.
   - Abrir com `abertura`, trocar de cena a cada 3 a 6 s, pelo menos 2 fotos reais com crédito (cena `foto`), 1 cena de ação (`chefao`, `trancado` ou `corrida`) e fechar com `versus` ou `pergunta`. Preencher `tempos`, já divididos pelo atempo.
   - Não preencher `personagem`, `objeto`, `chefe`, `itens` nem o `icone` da cena `frase`: o script sorteia quem está há mais tempo sem aparecer. Nunca desenhar personagem ou logo de jogo real.
   - Notícia triste de games: usar o `motion_noticia.py`.
4. **Entretenimento e mistério:** `python3 automacao/motion_noticia.py spec.json saida.mp4`. Entretenimento com a trilha A; mistério com `/mnt/project-files/edicoes/2026-12-19/musica/misterio-a.mp3`. Novela ou ator da Globo: ler `rotina-fontes-novelas.md` na memória.
5. Arquivos em `/mnt/project-files/edicoes/AAAA-MM-DD/17h/`. Prévia, ok e publicação: seção 5 do `ROTINA.md`.
