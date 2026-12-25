import espaces from './src/lib/espaces.mjs';
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import { unified } from '@astrojs/markdown-remark';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

// Sur GitHub Pages le site vit sous /<nom-du-depot>/ : passer SITE et BASE au build.
export default defineConfig({
  site: process.env.SITE ?? 'http://localhost:4321',
  base: process.env.BASE ?? '/',
  // Styles dans chaque page : une page gardée en cache reste lisible après une nouvelle publication.
  build: { inlineStylesheets: 'always' },
  integrations: [mdx()],
  devToolbar: { enabled: false },
  markdown: {
    processor: unified({
      remarkPlugins: [espaces, remarkMath],
      rehypePlugins: [[rehypeKatex, { strict: 'error', throwOnError: true }]],
    }),
  },
});
