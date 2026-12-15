import type { APIRoute } from 'astro';
import { allArticles } from '../articles';
import { SITE, BRAND, PHONE } from '../site';

// llms.txt (llmstxt.org): a Markdown summary of the site for AI assistants.
export const GET: APIRoute = async () => {
  const articles = await allArticles();
  const body = `# ${BRAND}

> ${BRAND} (بيرلا) شركة تصميم وتشطيب وفرش للشقق والفيلات والدوبلكس والعيادات والمحلات في القاهرة الجديدة (التجمع، الرحاب، مدينتي) و6 أكتوبر والشيخ زايد والمعادي ومصر الجديدة. شعارها: "سيب التفاصيل علينا".

- المعاينة مجانية، والتواصل بواتساب أو مكالمة على ${PHONE}.
- تصميم 2D هدية عند التعاقد على التنفيذ، وتصميم 3D متاح.
- على الموقع حاسبة بتدّي رينج تقريبي لسعر التشطيب حسب المساحة والمستوى وحالة الوحدة.

## الصفحات

- [الصفحة الرئيسية](${SITE}/): الخدمات، مراحل التنفيذ، معرض التصميمات، حاسبة سعر التشطيب، والتواصل.
- [حاسبة سعر التشطيب](${SITE}/#calculator): رينج تقريبي لتكلفة تشطيب الشقة.
- [المقالات](${SITE}/blog/): دليل أسعار ونصايح التشطيب.

## المقالات

${articles.map((a) => `- [${a.data.h1}](${SITE}/blog/${a.id}/): ${a.data.description}`).join('\n')}
`;
  return new Response(body, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
