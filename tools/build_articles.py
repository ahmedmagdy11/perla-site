"""Build preview HTML pages for the articles in content/articles/*.md.

Usage: python3 tools/build_articles.py
Output: mockups/blog/<slug>.html (header/footer copied from mockups/index.html).
Preview only: the real site will render these Markdown files with Astro.
"""
import html
import json
import os
import re

import markdown
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOCK = os.path.join(ROOT, 'mockups')
SRC = os.path.join(ROOT, 'content', 'articles')
OUT = os.path.join(MOCK, 'blog')
SITE = 'https://perlaeg.com'

# Image shown at the top of each article (same as its card on the front page).
COVER = {
    'takloft-tashteeb-shaqa-120-metr': ('office-03', 'تصميم شقة مودرن من تصميمات Perla'),
    'asaar-tashteeb-alshoqaq': ('kitchen-01', 'تصميم مطبخ مودرن من تصميمات Perla'),
}
CATEGORY = {
    'takloft-tashteeb-shaqa-120-metr': 'تكاليف وميزانية',
    'asaar-tashteeb-alshoqaq': 'أسعار',
}

PROSE_CSS = '''
    .prose-ar { font-size: 17px; line-height: 1.95; color: #2A2826; }
    .prose-ar > * + * { margin-top: 1.1em; }
    .prose-ar h2 { font-family: 'Noto Kufi Arabic', sans-serif; font-weight: 700; font-size: 26px; line-height: 1.5; color: #141414; margin-top: 2.2em; padding-top: .9em; border-top: 1px solid #D9D5CC; }
    .prose-ar h3 { font-family: 'Noto Kufi Arabic', sans-serif; font-weight: 700; font-size: 19px; line-height: 1.6; color: #141414; margin-top: 1.8em; }
    .prose-ar a { color: #0B3A82; font-weight: 600; text-decoration: underline; text-underline-offset: 4px; text-decoration-thickness: 1px; }
    .prose-ar a:hover { text-decoration-thickness: 2px; }
    .prose-ar strong { color: #141414; font-weight: 700; }
    .prose-ar ul, .prose-ar ol { padding-right: 1.3em; }
    .prose-ar ul { list-style: disc; } .prose-ar ol { list-style: decimal; }
    .prose-ar li + li { margin-top: .35em; }
    .prose-ar li::marker { color: #0B3A82; }
    .prose-ar blockquote { border-right: 3px solid #0B3A82; background: #ECEAE4; padding: 14px 18px; font-weight: 500; }
    .prose-ar table { width: 100%; border-collapse: collapse; font-size: 15px; }
    .prose-ar .tbl { overflow-x: auto; border: 1px solid #D9D5CC; background: #fff; }
    .prose-ar th { background: #0B3A82; color: #fff; font-weight: 600; text-align: right; padding: 10px 14px; white-space: nowrap; }
    .prose-ar td { padding: 10px 14px; border-top: 1px solid #E6E2DA; vertical-align: top; }
    .prose-ar .nw { white-space: nowrap; }
    @media (max-width: 640px) { .prose-ar table { font-size: 14px; } .prose-ar th, .prose-ar td { padding: 8px 10px; } }
    .prose-ar em { color: #6B6760; font-size: 14px; font-style: normal; display: inline-block; }
    .prose-ar hr { border: 0; border-top: 1px solid #D9D5CC; margin: 2.4em 0 1.4em; }
    .prose-ar > p:first-child { font-size: 19px; line-height: 1.9; background: #fff; border: 1px solid #D9D5CC; padding: 18px 22px; }
'''


def read_index():
    s = open(os.path.join(MOCK, 'index.html'), encoding='utf-8').read()
    head = s[:s.index('</head>')]
    header = s[s.index('    <!-- 1. HEADER -->'):s.index('    <main')]
    footer = s[s.index('    <!-- 9. FOOTER -->'):s.index('</footer>') + len('</footer>')]

    def fix(part):
        part = re.sub(r'href="#([^"]*)"', lambda m: f'href="../index.html#{m.group(1)}"' if m.group(1) else 'href="../index.html"', part)
        return part.replace('src="brand/', 'src="../brand/').replace('src="images/', 'src="../images/')
    head = re.sub(r'<title>.*?</title>\n?', '', head, flags=re.S)
    return head, fix(header), fix(footer)


def split_front(text):
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', text, re.S)
    return yaml.safe_load(m.group(1)), m.group(2)


def faq_pairs(body_md):
    part = body_md.split('## أسئلة شائعة', 1)
    if len(part) < 2:
        return []
    block = part[1].split('\n---', 1)[0]
    pairs = []
    for q, a in re.findall(r'^### (.+?)\n+(.+?)(?=\n### |\Z)', block, re.S | re.M):
        pairs.append((q.strip(), re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', a.strip())))
    return pairs


def build(path, existing, head, header, footer):
    fm, body = split_front(open(path, encoding='utf-8').read())
    slug = fm['slug']
    body = re.sub(r'<!--.*?-->', '', body, flags=re.S).strip()
    faqs = faq_pairs(body)

    content = markdown.markdown(body, extensions=['tables'])
    content = content.replace('<table>', '<div class="tbl"><table>').replace('</table>', '</table></div>')
    # keep prices like "4,800 – 6,200 جنيه" on one line inside table cells
    content = re.sub(r'(<td>[^<]*?)(\d[\d,]*(?: – \d[\d,]*)?\+?(?: جنيه)?)', lambda m: m.group(1) + f'<span class="nw">{m.group(2)}</span>', content)

    def link(m):
        href, text = m.group(1), m.group(2)
        if href.startswith('/#'):
            return f'<a href="../index.html{href[1:]}">{text}</a>'
        if href.startswith('/blog/'):
            target = href[len('/blog/'):]
            return f'<a href="{target}.html">{text}</a>' if target in existing else text  # not written yet: plain text
        if href.startswith('http'):
            return f'<a href="{href}" target="_blank" rel="noopener">{text}</a>'
        return m.group(0)
    content = re.sub(r'<a href="([^"]+)">(.*?)</a>', link, content)

    img, alt = COVER[slug]
    m = json.load(open(os.path.join(MOCK, 'images', 'work', 'manifest.json')))
    meta = {x['name']: x for x in m}[img]
    url = f'{SITE}/blog/{slug}'
    ld = [
        {'@context': 'https://schema.org', '@type': 'Article', 'headline': fm['h1'], 'description': fm['description'],
         'datePublished': str(fm['datePublished']), 'dateModified': str(fm['dateModified']), 'inLanguage': 'ar-EG',
         'author': {'@type': 'Organization', 'name': 'Perla Interior Finishing'},
         'publisher': {'@type': 'Organization', 'name': 'Perla Interior Finishing', 'logo': {'@type': 'ImageObject', 'url': f'{SITE}/brand/perla-logo-navy.png'}},
         'image': f'{SITE}/images/work/{img}.webp', 'mainEntityOfPage': url},
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'المقالات', 'item': SITE + '/blog'},
            {'@type': 'ListItem', 'position': 3, 'name': fm['h1'], 'item': url}]},
    ]
    if faqs:
        ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]})
    ld_html = '\n'.join(f'  <script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)

    words = len(re.sub(r'<[^>]+>', ' ', content).split())
    minutes = max(1, round(words / 180))
    e = html.escape
    page = f'''{head}  <title>{e(fm['title'])}</title>
  <meta name="description" content="{e(fm['description'])}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{e(fm['title'])}">
  <meta property="og:description" content="{e(fm['description'])}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/images/work/{img}.webp">
  <meta property="og:locale" content="ar_EG">
{ld_html}
  <style>{PROSE_CSS}  </style>
</head>
<body class="bg-stone-background text-on-stone-background font-body antialiased selection:bg-cobalt-accent selection:text-on-cobalt-accent">
  <div class="min-h-screen flex flex-col">

{header}
    <main class="flex-1">
      <div class="bg-[#FFF4D6] border-b border-[#E8D9A8] text-[13px] text-[#6B5A1E] text-center px-4 py-2">نسخة معاينة: الأرقام في المقال لسه بتتراجع قبل النشر</div>
      <article class="max-w-[760px] mx-auto px-gutter-lg py-gutter-xl lg:py-section flex flex-col gap-gutter-lg">
        <nav aria-label="مسار الصفحة" class="text-[13px] text-text-muted flex flex-wrap gap-2">
          <a href="../index.html" class="hover:text-cobalt-accent">الرئيسية</a><span aria-hidden="true">‹</span>
          <a href="../index.html#articles" class="hover:text-cobalt-accent">المقالات</a><span aria-hidden="true">‹</span>
          <span class="text-on-stone-background">{e(CATEGORY[slug])}</span>
        </nav>
        <header class="flex flex-col gap-gutter-sm">
          <span class="font-label text-label-sm text-text-muted">{e(CATEGORY[slug])} · {minutes} دقائق قراءة · آخر تحديث: <time datetime="{fm['dateModified']}">{fm['dateModified']}</time></span>
          <h1 class="font-headline text-headline-lg-mobile md:text-headline-lg leading-[1.45] text-balance">{e(fm['h1'])}</h1>
        </header>
        <figure class="border border-hairline-muted overflow-hidden bg-stone-surface">
          <img src="../images/work/{img}.webp" srcset="../images/work/{img}-sm.webp {meta['sw']}w, ../images/work/{img}.webp {meta['w']}w" sizes="(min-width:800px) 760px, 100vw" width="{meta['w']}" height="{meta['h']}" alt="{e(alt)}" fetchpriority="high" class="w-full h-[240px] md:h-[380px] object-cover block">
        </figure>
        <div class="prose-ar">
{content}
        </div>
        <a href="../index.html#calculator" class="mt-gutter-md flex items-center justify-between gap-gutter-md bg-cobalt-accent text-white px-gutter-lg py-gutter-md hover:bg-cobalt-hover transition-colors">
          <span class="flex flex-col"><span class="font-headline text-[20px]">احسب سعر تشطيب شقتك</span><span class="text-[14px] text-perla-light">رينج تقريبي في 30 ثانية، مجانًا</span></span>
          <span class="material-symbols-outlined text-title-lg" aria-hidden="true">arrow_back</span>
        </a>
      </article>
    </main>

{footer}
  </div>
</body></html>
'''
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f'{slug}.html'), 'w', encoding='utf-8').write(page)
    return slug, len(faqs), minutes


def main():
    head, header, footer = read_index()
    files = sorted(f for f in os.listdir(SRC) if f.endswith('.md'))
    existing = {split_front(open(os.path.join(SRC, f), encoding='utf-8').read())[0]['slug'] for f in files}
    for f in files:
        print(build(os.path.join(SRC, f), existing, head, header, footer))


if __name__ == '__main__':
    main()
