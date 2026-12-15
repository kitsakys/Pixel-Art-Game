import { CARDS_ARTWORKS } from './cards-art.js?v=49';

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

export function decodeRLE(rle) {
  if (!rle) return [];
  return rle.split(';').map((rowStr) => {
    if (!rowStr) return [];
    const row = [];
    const tokens = rowStr.split(',');
    for (let i = 0; i < tokens.length; i++) {
      const tok = tokens[i];
      const colon = tok.indexOf(':');
      if (colon === -1) {
        row.push(Number(tok));
      } else {
        const val = Number(tok.slice(0, colon));
        const cnt = Number(tok.slice(colon + 1));
        for (let k = 0; k < cnt; k++) row.push(val);
      }
    }
    return row;
  });
}

const pendingArtLoads = new Map();

export async function ensureArtworkLoaded(art) {
  if (!art) return art;
  if (Array.isArray(art.grid) && art.grid.length > 0) return art;
  if (art.rle) {
    art.grid = decodeRLE(art.rle);
    return art;
  }
  if (!art.dataFile) return art;
  if (pendingArtLoads.has(art.dataFile)) {
    await pendingArtLoads.get(art.dataFile);
    return art;
  }
  const promise = fetch(`${art.dataFile}?v=49`)
    .then((res) => {
      if (!res.ok) throw new Error(`Failed to load ${art.dataFile}: HTTP ${res.status}`);
      return res.json();
    })
    .then((data) => {
      if (Array.isArray(data.grid)) {
        art.grid = data.grid;
      } else if (data.rle) {
        art.grid = decodeRLE(data.rle);
      }
      if (!art.palette && data.palette) {
        art.palette = data.palette;
      }
      return art;
    })
    .finally(() => {
      pendingArtLoads.delete(art.dataFile);
    });
  pendingArtLoads.set(art.dataFile, promise);
  await promise;
  return art;
}

export function getLibraryArtworks() {
  return CARDS_ARTWORKS;
}
