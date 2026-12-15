import type { APIRoute } from 'astro';
import { INDEXING, SITE } from '../site';

export const GET: APIRoute = () => new Response(
  INDEXING
    ? `User-agent: *\nAllow: /\n\nSitemap: ${SITE}/sitemap-index.xml\n`
    : 'User-agent: *\nDisallow: /\n',
  { headers: { 'Content-Type': 'text/plain; charset=utf-8' } },
);
