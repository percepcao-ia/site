# Rotina da Percepção I.A (horários de Brasília)

Horários definidos pelo Lipe em 26/12/2026. O vídeo das 12h saiu (pouco retorno) e o de IA passou das 15h para as 20h.

| Post | Começa | O que sai | Ler também |
|---|---|---|---|
| **9h**, todo dia | 8h10 | edição do site + carrossel + **2 vídeos** + Story | `ROTINA_EDICAO.md` |
| **17h**, dias úteis | 16h10 | **1 vídeo** de games, entretenimento ou mistério + Story | `ROTINA_17H.md` |
| **20h**, dias úteis | 19h05 | **1 vídeo** de IA com o robô apresentador + Story | `ROTINA_20H.md` |

Cada rotina lê este arquivo e o arquivo do seu horário. Não precisa ler os dos outros. Sem vídeos extras por conta própria: só quando o Lipe pedir.

## 1. Tema: uma pesquisa por dia
Regra do Lipe (25/12): todo tema sai da comparação entre Google Trends, redes, CNN Brasil e G1/Globo (capas e subseções).
1. **Rotina da manhã:** `python3 automacao/temas.py` faz a comparação inteira em segundos e grava `/mnt/project-files/temas/AAAA-MM-DD.md`. Completar com `--yt "tema a" "tema b"` (views de 36 h) para os 5 ou 6 melhores candidatos do dia inteiro, e com o top 100 do TikTok se o computador do Lipe estiver conectado (`tiktok-em-alta.md` na memória). `--link 12` mostra o endereço da manchete 12.
2. No fim desse arquivo, a rotina da manhã escreve `## ESCOLHAS DO DIA`: os temas das 9h e, em dia útil, **2 candidatos para as 17h e 2 para as 20h**. Cada um leva: onde apareceu, as views, 1 ou 2 links e uma linha dizendo por que serve.
3. **17h e 20h:** `python3 automacao/temas.py --ver` e usar as escolhas prontas. Não refazer a pesquisa. Abrir só os links do candidato, para confirmar que o fato continua valendo. Trocar de tema só se os dois candidatos caíram ou se surgiu um fato muito maior; nesse caso, rodar `temas.py` de novo (as escolhas são mantidas) e explicar na prévia. Se o arquivo não existir, fazer o passo 1.
4. Preferir tema que aparece em pelo menos 2 das fontes. Não repetir tema dos últimos 3 dias (`temas-usados.md` na memória). Sem boato, sem crime contra vulnerável.
5. **A prévia mostra a comparação em uma linha por fonte** (Trends, redes, CNN, G1/Globo) e diz qual fonte não abriu.

## 2. Texto e voz
- Só fatos reais, conferidos em pelo menos 2 fontes confiáveis **antes** de gerar a voz. Regras em `LINGUAGEM.md`. Rodar `python3 automacao/checar_texto.py` em roteiro, títulos e legendas.
- Voz ElevenLabs TAKuKj9mZMza3cA9jgXT, **sempre eleven_v4**, com `atempo=1.08`. Sem "bom dia", sem bordão, **nunca sussurrada** (sem [whispers]). Tom mediano esperado: 120 a 180 Hz; abaixo de 110 Hz, refazer.
- **Notícias e IA:** animada, mas sem gritar. Nunca abrir com [excited], [surprised], "!" ou MAIÚSCULAS; abrir com [curious], [warmly] ou [serious]. Depois do `atempo`, rodar `python3 automacao/suavizar_inicio.py voz.mp3 voz-suave.mp3`.
- **Games e entretenimento:** animada ([excited], [playful]). **Mistério e curiosidades:** [mysterious], [curious], [playful].
- **Tema triste ou delicado, em qualquer vídeo:** sério, calmo e respeitoso ([serious], [calm], [softly], [warmly]), sem exclamação, sem gancho chocante, sem "comenta aqui".
- Erro na geração: não gerar de novo (cobra outra vez). Achar a flow com `creative_list_flows` e rodar o mesmo nó.

## 3. Imagens e vídeos
- Sempre com crédito e licença de reuso: Agência Brasil (CC BY), Wikimedia, NASA, Câmara/Senado/STF, kits de imprensa oficiais. Nada de Reuters, AP, AFP, Getty, Folhapress ou Freepik. Nunca baixar vídeo do YouTube, da TV ou de rede social. O que abre e o que bloqueia: `imagens-e-fontes.md` na memória.
- Foto com rosto: nome da pessoa no crédito. Foto que não é do fato: escrever "Imagem ilustrativa".
- Todo vídeo tem movimento: cena nova a cada 3 a 7 s, no mínimo 3 imagens reais diferentes, e cenas animadas que combinem com a fala. Usar os tempos reais das palavras (`tempos`), não a estimativa.
- Visual das redes: fundo #272727, destaque amarelo #FFC72C, texto #F9F9F9, Inter, logo oficial, sem azul.
- **Conferir a qualidade antes da prévia:** quadros de todas as cenas com `ONLY=...` (texto cortado, rosto cortado, crédito, legenda no tempo certo). Renderizar uma vez só, depois de corrigir.

## 4. Legendas
Gancho + resumo em 1 ou 2 frases + pergunta + "Siga a @percepcao.ia" + **no máximo 5 hashtags**: #percepcaoia, a da área (#noticias, #curiosidades, #games, #entretenimento ou #misterio) e 3 do tema. Nada de #fy, #pravoce, #hoje, #semana, #dia. No YouTube, a descrição começa com "🔔 Inscreva-se: https://youtube.com/@PercepcaoI.A?sub_confirmation=1" (o script já põe) e não usa ">".

## 5. Prévia e publicação
1. **Prévia ao Lipe no projeto:** vídeo, Story, legendas das 3 redes, fontes e a comparação da seção 1. **Nada sai sem o ok explícito dele.** Mandar com folga: até 8h45, 16h45 e 19h45.
2. **Depois do ok:** agendar para o horário do post (9h, 17h ou 20h). Se o ok chegar depois, publicar na hora.
   - **Instagram (Reel), TikTok e Story:** pelo Buffer, passo a passo em `publicacao.md` na memória. Reel também no feed. Na edição das 9h, o carrossel e os Reels vão direto pela API (ver `ROTINA_EDICAO.md`).
   - **YouTube:** `python3 automacao/publicar_youtube.py video.mp4 --titulo "..." --descricao texto.txt --publicar`. Sobe **privado**, com aviso de IA; mandar ao Lipe o link do Studio, porque é ele que muda para público. Não usar `--publico` nem o Buffer no YouTube.
3. Conferir se saiu antes de repetir qualquer envio. Rede que falhar: dizer o motivo e entregar vídeo, título e legenda para ele postar pelo celular.
4. Responder com os links e anotar o tema em `temas-usados.md` (1 linha).

## 6. Stories do Instagram
- **Manhã:** `python3 automacao/stories.py manha src/content/edicoes/AAAA-MM-DD.md <saida> titulos.json` (títulos de até ~55 letras, no formato `{"1": "..."}`). Postar depois que a edição estiver no ar.
- **Vídeos:** `python3 automacao/stories.py video <video.mp4> <saida.mp4> --chapeu GAMES --titulo "..." --corte <segundos>`. Cortar em ~13 a 25 s, no fim de uma frase que deixa curiosidade, sem a tela entregar a resposta. Postar ~10 min depois do Reel.
- No Buffer: `type: story`, `schedulingType: automatic`, `shouldShareToFeed: false`, **sem** `text`, `link` ou figurinha (com eles vira só um lembrete no celular).

## 7. Economia (pedido do Lipe, 26/12: gastar menos sem perder qualidade no vídeo)
- Ler só os arquivos citados na sua rotina. Notas marcadas como HISTÓRICO na memória não precisam ser lidas.
- Reaproveitar cenas prontas (`cenas-prontas.md` na memória) antes de desenhar outra.
- Na memória, anotar só o que muda a próxima rotina, em 1 linha, no arquivo do assunto. Não criar um arquivo novo por vídeo.
- Nunca economizar em: checagem dos fatos, conferência dos quadros, imagens reais e voz.
