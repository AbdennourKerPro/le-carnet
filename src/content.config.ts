import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const chapitres = defineCollection({
  loader: glob({ pattern: '*.mdx', base: './src/content/chapitres' }),
  schema: z.object({
    numero: z.number(),
    objectifs: z.array(z.string()),
    duree: z.string(),
    sources: z.array(z.object({ titre: z.string(), detail: z.string(), url: z.string().optional() })),
  }),
});

export const collections = { chapitres };
