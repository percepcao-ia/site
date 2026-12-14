# percepcaoia.com

Site estático (Astro) do Percepção IA. Cada matéria é um arquivo em `src/content/posts/`; mídia em `public/midia/`.

- `npm install && npm run dev` para ver localmente; `npm run build` gera `dist/`.
- Hospedagem: Cloudflare Pages (build `npm run build`, saída `dist`). `public/_redirects` mantém os links antigos do WordPress.
- `scripts/migrar_wordpress.py`: importa as edições antigas do WordPress.
- `automacao/`: gera arte 9:16, carrossel e vídeo; rotina diária em `automacao/ROTINA.md`.
