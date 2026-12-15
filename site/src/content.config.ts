import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

// Articles live in ../content/articles (one Markdown file each); the `slug` field is the URL.
const articles = defineCollection({
  loader: glob({ pattern: '*.md', base: '../content/articles' }),
  schema: z.object({
    title: z.string().max(70),
    h1: z.string(),
    description: z.string(),
    slug: z.string(),
    category: z.string(),
    cover: z.string(),
    coverAlt: z.string(),
    primaryKeyword: z.string(),
    secondaryKeywords: z.array(z.string()).default([]),
    datePublished: z.string(),
    dateModified: z.string(),
    order: z.number().optional(),
  }),
});

export const collections = { articles };
