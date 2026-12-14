export const CATS = ['Brasil', 'Economia', 'Esportes', 'Entretenimento', 'Tecnologia', 'Games', 'Mundo'];
export const slugify = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
export const fmt = (d: Date, opts: Intl.DateTimeFormatOptions = { day: '2-digit', month: 'short' }) =>
  d.toLocaleDateString('pt-BR', { timeZone: 'America/Sao_Paulo', ...opts }).replace('.', '');
export const postUrl = (id: string) => `/posts/${id}/`;
export const SOCIAL = {
  instagram: 'https://www.instagram.com/percepcaoia',
  tiktok: 'https://www.tiktok.com/@percepcaoia',
  youtube: 'https://www.youtube.com/@percepcaoia',
};
