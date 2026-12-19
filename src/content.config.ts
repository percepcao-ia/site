import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

// Uma edição = um post do dia com várias matérias (como no blog antigo).
const edicoes = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/edicoes' }),
  schema: z.object({
    title: z.string(),          // "17/04/2025"
    date: z.coerce.date(),
    slug: z.string(),           // "17-04-2025" → URL /17-04-2025/
    cover: z.string().optional(),
    audio: z.string().optional(),
    video: z.string().optional(),
    quote: z.string().optional(),
    ticker: z.string().optional(),
    tipo: z.enum(["noticias", "curiosidades"]).optional(), // fins de semana e feriados: "curiosidades"
    stories: z.array(z.object({
      category: z.string(),
      title: z.string(),
      image: z.string().optional(),
      credit: z.string().optional(),      // ex.: "Foto: Marcelo Camargo/Agência Brasil"
      text: z.string(),
      sources: z.array(z.object({ name: z.string(), url: z.string() })).default([]),
    })),
  }),
});
export const collections = { edicoes };
