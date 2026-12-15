import { SITE_URL } from './site-url.mjs';

export const SITE = SITE_URL;

/**
 * Keep search engines out while the numbers on the site are still being confirmed.
 * Turn on once the client signs off and the domain is connected.
 */
export const INDEXING = false;

export const BRAND = 'Perla Interior Finishing';
export const PHONE = '+201029046766';

export const homeLd = [
  {
    '@context': 'https://schema.org',
    '@type': 'HomeAndConstructionBusiness',
    '@id': `${SITE}/#business`,
    name: BRAND,
    alternateName: 'بيرلا للتشطيبات',
    slogan: 'سيب التفاصيل علينا',
    description: 'تصميم وتشطيب وفرش الشقق والفيلات والدوبلكس والعيادات والمحلات.',
    url: `${SITE}/`,
    telephone: PHONE,
    logo: `${SITE}/brand/perla-logo-navy.png`,
    image: `${SITE}/images/work/living-01.webp`,
    priceRange: '$$',
    areaServed: ['القاهرة الجديدة', 'التجمع الخامس', 'الرحاب', 'مدينتي', '6 أكتوبر', 'الشيخ زايد', 'المعادي', 'مصر الجديدة']
      .map((name) => ({ '@type': 'Place', name })),
    knowsAbout: ['تشطيب شقق', 'تشطيب فيلات', 'تصميم داخلي', 'تشطيب عيادات', 'تشطيب محلات'],
  },
  { '@context': 'https://schema.org', '@type': 'WebSite', name: BRAND, url: `${SITE}/`, inLanguage: 'ar-EG' },
];
