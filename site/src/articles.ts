import { getCollection, type CollectionEntry } from 'astro:content';

export type Article = CollectionEntry<'articles'>;

// Order on the blog index (pillar first); articles not listed go last.
const ORDER = ['asaar-tashteeb-alshoqaq', 'takloft-tashteeb-shaqa-120-metr', 'tashteeb-super-lux',
  'asaar-taasees-alsabaka', 'marahel-tashteeb-alshaqa', 'nos-tashteeb'];

export async function allArticles(): Promise<Article[]> {
  const list = await getCollection('articles');
  const rank = (a: Article) => (ORDER.includes(a.id) ? ORDER.indexOf(a.id) : 99);
  return list.sort((a, b) => rank(a) - rank(b));
}

const plain = (md: string) => md.replace(/<!--[\s\S]*?-->/g, '').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/[*_>#|`]/g, ' ');

export function readingMinutes(body = ''): number {
  return Math.max(1, Math.round(plain(body).split(/\s+/).filter(Boolean).length / 180));
}

/** Questions under "## أسئلة شائعة" (### question, then the answer) for FAQPage schema. */
export function faqPairs(body = ''): { q: string; a: string }[] {
  const part = body.replace(/<!--[\s\S]*?-->/g, '').split('## أسئلة شائعة')[1];
  if (!part) return [];
  const block = part.split('\n---')[0].split(/\n## /)[0];
  return [...block.matchAll(/^### (.+?)\n+([\s\S]+?)(?=\n### |$(?![\s\S]))/gm)].map((m) => ({
    q: m[1].trim(),
    a: m[2].replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/\*\*/g, '').trim(),
  }));
}
