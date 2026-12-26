# Vídeo de IA das 20h, com o robô apresentador (dias úteis, começa às 19h05)
Ler antes o `ROTINA.md`.

1. **Tema:** os candidatos das 20h em `python3 automacao/temas.py --ver`: a notícia de inteligência artificial de maior impacto, com efeito na vida das pessoas e que dê para encenar. Não repetir a matéria de tecnologia da edição do dia.
2. **Roteiro** de ~800 caracteres (~50 s; 940 já passaram de 1 minuto), no tom das notícias. Explicar termo técnico com palavra simples. Não tratar a IA como pessoa: se a história parecer "humana", dizer que isso não prova sentimentos. Pergunta no final.
3. **Vídeo:** `python3 automacao/robo_ia.py spec.json saida.mp4` (cenas no cabeçalho do script; exemplo em `automacao/exemplos/robo-ia-25-12.json`). Formato pedido pelo Lipe em 23/12:
   - **Robô pequeno, no canto**, comentando em todas as cenas (o script já faz). Não usar o robô grande no centro.
   - **Misturar vídeos reais com elementos animados** que exemplificam a fala: metade ou mais das cenas com vídeo real (`"video"`), vários com gráfico por cima (`"grafico"`: rede, chat, notas, papeis, coracoes, pausa, alerta, numero), e de 3 a 6 encenações com o elenco de robozinhos (`"elenco"`, que também pode ficar em cima de um vídeo real). Trocar de cena a cada 1,5-4 s.
   - **De onde vêm os vídeos reais:** primeiro, imagens de imprensa da empresa da notícia, se os termos permitirem, com o crédito pedido; depois Coverr (uso comercial grátis; não usar os premium nem os gerados por IA) e Wikimedia Commons (CC BY/BY-SA/domínio público, com crédito). Nunca baixar trecho de TV, de YouTube ou de rede social sem licença.
   - Todo vídeo real leva `"credito"`. Se não mostrar o fato em si, escrever "Imagem ilustrativa" ou o que aparece ("Fábrica de chips · Vídeo: Bosch"). Clip escuro: usar `"brilho"`.
   - Se o elenco pronto não servir, criar uma encenação nova em `robo_ia/palco.js`. Encenação nunca mostra marca nem robô famoso, e o vídeo já escreve "Ilustração: Percepção I.A" nela. Notícia triste: sem elenco, robô sério.
4. Conferir quadros de TODAS as cenas (`ONLY=...`) antes de renderizar; renderizar em segundo plano, um de cada vez. Faixa de dólar e euro ligada (`"cotacao": true`); em feriado, `false`.
5. Hashtags: #noticias #percepcaoia + 3 do tema. Arquivos em `/mnt/project-files/edicoes/AAAA-MM-DD/20h-ia/`. Prévia, ok e publicação: seção 5 do `ROTINA.md`.
