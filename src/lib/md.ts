import { unified } from 'unified';
import remarkParse from 'remark-parse';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import remarkRehype from 'remark-rehype';
import rehypeKatex from 'rehype-katex';
import rehypeStringify from 'rehype-stringify';
import espaces from './espaces.mjs';

const processeur = unified()
  .use(remarkParse).use(remarkGfm).use(remarkMath).use(espaces)
  .use(remarkRehype)
  .use(rehypeKatex, { strict: 'error', throwOnError: true } as any)
  .use(rehypeStringify);

/** Markdown + formules LaTeX vers HTML, au moment du build. */
export const md = (texte: string) =>
  // remark-math ne centre une formule que si les $$ sont seuls sur leur ligne.
  String(processeur.processSync(texte.replace(/^([ \t]*)\$\$(.+)\$\$[ \t]*$/gm, '\n$1$$$$\n$1$2\n$1$$$$\n')));
/** Même chose sans le paragraphe englobant, pour les libellés courts. */
export const mdLigne = (texte: string) => md(texte).trim().replace(/^<p>([\s\S]*)<\/p>$/, '$1');

export const lien = (chemin: string) =>
  `${import.meta.env.BASE_URL.replace(/\/$/, '')}/${chemin.replace(/^\//, '')}`;
