import { CARDS_ARTWORKS } from './cards-art.js?v=57';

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
        const cnt = Math.min(2000, Math.max(0, Number(tok.slice(colon + 1)) || 0));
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
  const cols = art.cols || art.size || 0;
  const rows = art.rows || art.size || 0;
  if (art.thumbRle && art.thumbCols === cols && art.thumbRows === rows) {
    art.grid = art._thumbGrid || decodeRLE(art.thumbRle);
    return art;
  }
  if (!art.dataFile || !String(art.dataFile).startsWith('data/')) return art;
  if (pendingArtLoads.has(art.dataFile)) {
    await pendingArtLoads.get(art.dataFile);
    return art;
  }
  const promise = fetch(`${art.dataFile}?v=57`)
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

let _vpsLoaded = false;

export async function loadVpsLibraryExtras() {
  if (_vpsLoaded) return false;
  try {
    const res = await fetch(`data/vps-library.json?t=${Date.now()}`);
    if (!res.ok) return false;
    const items = await res.json();
    _vpsLoaded = true;
    if (!Array.isArray(items) || items.length === 0) return false;
    const existingIds = new Set(CARDS_ARTWORKS.map((a) => a.id));
    const toPrepend = [];
    for (const item of items) {
      if (item && item.id && !existingIds.has(item.id)) {
        toPrepend.push(item);
        existingIds.add(item.id);
      }
    }
    if (toPrepend.length > 0) {
      CARDS_ARTWORKS.unshift(...toPrepend);
    }
    return toPrepend.length > 0;
  } catch {
    return false;
  }
}

export function getLibraryArtworks() {
  return CARDS_ARTWORKS;
}

let _vpsDailyLoaded = false;
let _vpsDailyPromise = null;
let _vpsDailyList = [];
const _vpsDailyByDate = new Map();
const _vpsDailyById = new Map();

export function isVpsDailyLoaded() {
  return _vpsDailyLoaded;
}

export async function loadVpsDailyArtworks() {
  if (_vpsDailyLoaded) return _vpsDailyList;
  if (_vpsDailyPromise) return _vpsDailyPromise;
  _vpsDailyPromise = (async () => {
    try {
      const res = await fetch(`data/vps-daily.json?t=${Date.now()}`);
      if (!res.ok) return [];
      const items = await res.json();
      if (!Array.isArray(items)) return [];
      const seen = new Set();
      const normalized = [];
      for (const raw of items) {
        if (!raw || !raw.id || seen.has(raw.id)) continue;
        seen.add(raw.id);
        const cols = raw.cols || raw.size || 64;
        const rows = raw.rows || raw.size || 64;
        const art = {
          ...raw,
          isDaily: true,
          cols,
          rows,
          size: raw.size || Math.max(cols, rows),
          thumbCols: raw.thumbCols || cols,
          thumbRows: raw.thumbRows || rows,
        };
        normalized.push(art);
        if (art.dateKey) _vpsDailyByDate.set(art.dateKey, art);
        _vpsDailyById.set(art.id, art);
      }
      normalized.sort((a, b) => String(b.dateKey || '').localeCompare(String(a.dateKey || '')));
      _vpsDailyList = normalized;
      _vpsDailyLoaded = true;
      return _vpsDailyList;
    } catch {
      _vpsDailyLoaded = true;
      return _vpsDailyList;
    } finally {
      _vpsDailyPromise = null;
    }
  })();
  return _vpsDailyPromise;
}

export function getVpsDailyArtworks() {
  return _vpsDailyList;
}

export function getVpsDailyByDate(dateKey) {
  return _vpsDailyByDate.get(dateKey) || null;
}

export function getVpsDailyById(id) {
  return _vpsDailyById.get(id) || null;
}
