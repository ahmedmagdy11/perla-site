// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { readdirSync, readFileSync } from 'node:fs';
import { SITE_URL } from './src/site-url.mjs';

// Article slugs that exist, so links to articles not written yet render as plain text.
const ARTICLES_DIR = new URL('../content/articles/', import.meta.url);
const SLUGS = new Set(
  readdirSync(ARTICLES_DIR)
    .filter((f) => f.endsWith('.md'))
    .map((f) => readFileSync(new URL(f, ARTICLES_DIR), 'utf8').match(/^slug:\s*"?([\w-]+)"?/m)?.[1])
    .filter(Boolean),
);

/** Drop <!-- review notes --> from articles so they never reach the page source. */
function remarkStripComments() {
  return (tree) => {
    const walk = (node) => {
      if (!node.children) return;
      node.children = node.children.filter((c) => !(c.type === 'html' && /^\s*<!--[\s\S]*-->\s*$/.test(c.value)));
      node.children.forEach(walk);
    };
    walk(tree);
  };
}

/** Article HTML tweaks: scrollable tables, prices that don't wrap, links to missing or external pages. */
function rehypeArticle() {
  const PRICE = /\d[\d,]*(?: – \d[\d,]*)?\+?(?: جنيه)?/;
  return (tree) => {
    const walk = (node, parent) => {
      if (node.type === 'element') {
        if (node.tagName === 'table' && parent && !(parent.properties?.className || []).includes('tbl')) {
          const i = parent.children.indexOf(node);
          parent.children[i] = { type: 'element', tagName: 'div', properties: { className: ['tbl'] }, children: [node] };
        }
        if (node.tagName === 'td') {
          const t = node.children.find((c) => c.type === 'text' && PRICE.test(c.value));
          if (t) {
            const m = t.value.match(PRICE);
            const i = node.children.indexOf(t);
            node.children.splice(i, 1,
              { type: 'text', value: t.value.slice(0, m.index) },
              { type: 'element', tagName: 'span', properties: { className: ['nw'] }, children: [{ type: 'text', value: m[0] }] },
              { type: 'text', value: t.value.slice(m.index + m[0].length) });
          }
        }
        if (node.tagName === 'a' && parent) {
          const href = String(node.properties?.href || '');
          const blog = href.match(/^\/blog\/([\w-]+)\/?$/);
          if (blog && !SLUGS.has(blog[1])) {
            parent.children.splice(parent.children.indexOf(node), 1, ...node.children);
            return;
          }
          if (blog) node.properties.href = `/blog/${blog[1]}/`;
          if (/^https?:/.test(href)) Object.assign(node.properties, { target: '_blank', rel: 'noopener' });
        }
      }
      (node.children || []).slice().forEach((c) => walk(c, node));
    };
    walk(tree, null);
  };
}

export default defineConfig({
  site: SITE_URL,
  trailingSlash: 'always',
  integrations: [sitemap()],
  markdown: { remarkPlugins: [remarkStripComments], rehypePlugins: [rehypeArticle] },
  build: { inlineStylesheets: 'always' },
});
