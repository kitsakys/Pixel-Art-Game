import { CARDS_ARTWORKS } from './cards-art.js?v=42';

export const LIBRARY_CATEGORIES = [
  'Все',
  'Новые',
  'Животные',
  'Природа',
  'Еда',
  'Космос',
  'Ретро',
  'Эмодзи',
  'Узоры',
];

export function getLibraryArtworks() {
  return CARDS_ARTWORKS;
}
