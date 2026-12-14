import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const posts = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/posts' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    date: z.coerce.date(),
    category: z.string(),
    tags: z.array(z.string()).default([]),
    image: z.string().optional(),   // /midia/... story 9:16 ou capa
    audio: z.string().optional(),   // /midia/... mp3 com a voz
    video: z.string().optional(),
    sources: z.array(z.object({ name: z.string(), url: z.string() })).default([]),
    legacy: z.boolean().default(false), // post migrado do WordPress
  }),
});
export const collections = { posts };
