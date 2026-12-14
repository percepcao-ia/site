export const SOCIAL = {
  instagram: 'https://www.instagram.com/percepcao.ia/',
  tiktok: 'https://www.tiktok.com/@percepopercepoia',
  youtube: 'https://www.youtube.com/@PercepcaoI.A',
  inscreva: 'https://youtube.com/@PercepcaoI.A?sub_confirmation=1',
};
export const edUrl = (slug: string) => `/${slug}/`;
export const paras = (t: string) => t.split(/\n\s*\n/).map((s) => s.trim()).filter(Boolean);
