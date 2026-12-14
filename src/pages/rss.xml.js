import rss from '@astrojs/rss';
import { getCollection } from 'astro:content';
export async function GET(context) {
  const eds = (await getCollection('edicoes')).sort((a, b) => +b.data.date - +a.data.date).slice(0, 50);
  return rss({ title: 'Percepção I.A', description: 'Panorama de notícias', site: context.site,
    items: eds.map((e) => ({ title: `${e.data.title}: ${e.data.stories[0].title}`, description: e.data.stories.map((s) => s.title).join(' · '), pubDate: e.data.date, link: `/${e.data.slug}/` })) });
}
