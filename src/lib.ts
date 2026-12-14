export const SOCIAL = {
  instagram: 'https://www.instagram.com/percepcaoia',
  tiktok: 'https://www.tiktok.com/@percepcaoia',
  youtube: 'https://www.youtube.com/@percepcaoia',
};
export const edUrl = (slug: string) => `/${slug}/`;
export const paras = (t: string) => t.split(/\n\s*\n/).map((s) => s.trim()).filter(Boolean);
