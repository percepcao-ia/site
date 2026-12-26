import json,pathlib
D=pathlib.Path(__file__).resolve().parent; A="automacao/edicoes/2026-12-26/"; R=A+"ref/"; TR="/mnt/project-files/edicoes/2026-12-19/musica/"
SP="São Paulo · Foto: Paulo Pinto/Agência Brasil"; RJ="Rio de Janeiro, 24/12 · Foto: Fernando Frazão/Agência Brasil"
P="Imagem: Dou et al., Ecology and Evolution, 2026 (CC BY 4.0)"
f=lambda k,a=None:{"arquivo":R+k+".jpg","credito":P,**({"ano":a} if a else {})}
S1={"rotulo":"CURIOSIDADES","script":A+"roteiro-1-calor.txt","audio":A+"redes/videos/voz-1.mp3","trilha":TR+"misterio-a.mp3","cotacao":False,"cenas":[
{"tipo":"termo","abre":1,"sobe":2.4,"chapeu":"Sensação térmica","titulo":"Marca 32. Por que parece 40?","destaque":["32.","40?"]},
{"tipo":"foto","de":"você não está","fotos":[{"arquivo":R+"rio.jpg","credito":RJ}],"chapeu":"Tem nome","titulo":"Sensação térmica","destaque":["térmica"]},
{"tipo":"suor","de":"e a resposta","chapeu":"A resposta","titulo":"O que refresca é o suor evaporar","destaque":["evaporar"]},
{"tipo":"suor","umido":1,"de":"só que quando","chapeu":"Ar úmido","titulo":"O suor quase não evapora","destaque":["não","evapora"]},
{"tipo":"duplo","de":"olha a diferença","t1":3.9,"t2":5.1,"t3":8.3,"chapeu":"Mesma temperatura","titulo":"A umidade muda tudo","destaque":["umidade"]},
{"tipo":"foto","de":"e essa conta","fotos":[{"arquivo":R+"sp.jpg","credito":SP}],"chapeu":"Detalhe","titulo":"A conta é feita na sombra","destaque":["sombra"]},
{"tipo":"numero","de":"sob sol forte","valor":"8","prefixo":"até +","sufixo":"°","legenda":"sob sol forte","fundo":R+"sp.jpg","credito":"Dado: Serviço de Meteorologia dos EUA · "+SP},
{"tipo":"numero","de":"detalhe não existe","valor":"100","prefixo":"+ de ","legenda":"fórmulas já contadas. Cada app pode mostrar um número"},
{"tipo":"lista","de":"então beba água","titulo":"No calor","itens":["Beba água","Procure a sombra","Olhe também a umidade"],"fundo":R+"rio.jpg","credito":RJ},
{"tipo":"pergunta","de":"quanto está marcando","texto":"QUANTO ESTÁ MARCANDO AÍ?","destaque":["MARCANDO"],"cta":"MANDA PRA QUEM VIVE RECLAMANDO DO CALOR"}]}
S2={"rotulo":"CURIOSIDADES","script":A+"roteiro-2-panda.txt","audio":A+"redes/videos/voz-2.mp3","trilha":TR+"misterio-b.mp3","cotacao":False,"cenas":[
{"tipo":"video","abre":1,"arquivo":R+"panda-2026.mp4","vel":.8,"ini":1.0,"credito":P,"chapeu":"Imagem real","titulo":"Cadê as manchas pretas deste panda?","destaque":["manchas","pretas"]},
{"tipo":"foto","de":"ele é um","fotos":[f("p2022"),f("p2021")],"chapeu":"China","titulo":"Um panda-gigante todo branco","destaque":["branco"]},
{"tipo":"foto","de":"uma câmera na","fotos":[f("p2019","2019")],"chapeu":"Primeiro flagra","titulo":"Será que ele ia crescer?","destaque":["crescer?"]},
{"tipo":"mata","de":"é que as","t2":3.2,"chapeu":"Na floresta","titulo":"As manchas ajudam a se esconder","destaque":["esconder"],"titulo2":"Sem elas, fica mais visível","destaque2":["visível"]},
{"tipo":"numero","de":"então os cientistas","valor":"135","legenda":"câmeras espalhadas pela mata","fundo":R+"p2023.jpg","credito":P},
{"tipo":"foto","de":"7 anos depois","fotos":[f("p2019","2019"),f("p2020","2020"),f("p2022","2022"),f("p2024","2024"),f("p2026","2026")],"chapeu":"7 anos depois","titulo":"Ele cresceu!","destaque":["cresceu!"]},
{"tipo":"foto","de":"os olhos são","fotos":[f("p2025","2025")],"chapeu":"Pista de albinismo","titulo":"Olhos rosados. Falta o teste genético","destaque":["rosados."]},
{"tipo":"video","de":"e tem mais","arquivo":R+"panda-mae.mp4","credito":P,"chapeu":"2024","titulo":"A mãe tem as manchas normais","destaque":["mãe"]},
{"tipo":"video","de":"apareceu um filhote","arquivo":R+"panda-filhote.mp4","vel":.57,"credito":P,"chapeu":"O filhote","titulo":"Também branquinho, visto uma única vez","destaque":["branquinho,","única"]},
{"tipo":"pergunta","de":"será que os","texto":"SERÁ QUE SÃO PARENTES?","destaque":["PARENTES?"],"cta":"MANDA PRA QUEM AMA PANDAS","fundo":R+"p2025.jpg","credito":P}]}
for i,s in((1,S1),(2,S2)):json.dump(s,open(D/f"redes/videos/spec-{i}.json","w"),ensure_ascii=False,indent=1)
