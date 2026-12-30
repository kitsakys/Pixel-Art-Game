import {
  loadSettings,
  saveSettings,
  loadAllProgress,
  loadCustomArts,
  saveCustomArt,
  deleteArtProgress,
  deleteCustomArt,
  clearCompletedProgress,
  getDailyStreak,
  recordDailyActivity,
  formatDateKey,
  loadBoosters,
  grantDailyCompletionReward,
  loadUnlockedAchievements,
  saveUnlockedAchievements,
  loadSeenNewArts,
  markArtSeen,
} from './storage.js?v=52';
import { generateDailyArtwork, getMonthThemeLabel } from './generators.js?v=57';
import {
  getLibraryArtworks,
  LIBRARY_CATEGORIES,
  decodeRLE,
  ensureArtworkLoaded,
  loadVpsLibraryExtras,
  loadVpsDailyArtworks,
  isVpsDailyLoaded,
  getVpsDailyArtworks,
  getVpsDailyByDate,
  getVpsDailyById,
} from './library.js?v=60';
import { imageToPixelArt } from './quantizer.js?v=29';
import { PixelColoringGame } from './canvas-game.js?v=57';

const MONTHS_RU = [
  'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
  'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь',
];

const MONTHS_GEN_RU = [
  'января', 'февраля', 'марта', 'апреля', 'мая', 'июня',
  'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря',
];

let settings = loadSettings();
let currentCategory = 'Все';
let currentView = 'library';
let uploadedImage = null;
let selectedPreset = 'detailed';
let timelapseTimer = null;

const libraryArtworks = getLibraryArtworks();

// DOM Elements
const hubHeader = document.getElementById('hub-header');
const hubMain = document.getElementById('hub-main');
const bottomNav = document.getElementById('bottom-nav');
const coloringScreen = document.getElementById('coloring-screen');
const streakCountEl = document.getElementById('streak-count');
const dailyStreakPill = document.getElementById('daily-streak-pill');

function updateStreakUI() {
  const streak = getDailyStreak();
  if (streakCountEl) streakCountEl.textContent = String(streak);
  if (dailyStreakPill) dailyStreakPill.classList.toggle('active', streak > 0);
}

const categoryBar = document.getElementById('category-bar');
const libraryGrid = document.getElementById('library-grid');
const dailyHero = document.getElementById('daily-hero');
const dailyMonthTitle = document.getElementById('daily-month-title');
const dailyCalendarGrid = document.getElementById('daily-calendar-grid');
const achievementsShelf = document.getElementById('achievements-shelf');
const toggleAchievementsBtn = document.getElementById('toggle-achievements-btn');
const myUploadedGrid = document.getElementById('my-uploaded-grid');
const myCollectionGrid = document.getElementById('my-collection-grid');
const clearCompletedBtn = document.getElementById('clear-completed-btn');
const snowCanvas = document.getElementById('snow-canvas');

// Coloring screen DOM
const gameCanvas = document.getElementById('game-canvas');
const coloringTitle = document.getElementById('coloring-title');
const coloringPercent = document.getElementById('coloring-percent');
const coloringProgressBar = document.getElementById('coloring-progress-bar');
const paletteStrip = document.getElementById('palette-strip');
const toolHintBtn = document.getElementById('tool-hint-btn');
const toolWandBtn = document.getElementById('tool-wand-btn');
const toolBombBtn = document.getElementById('tool-bomb-btn');
const activeToolBanner = document.getElementById('active-tool-banner');
const activeToolText = document.getElementById('active-tool-text');
const cancelToolBtn = document.getElementById('cancel-tool-btn');

// Modals
const completionModal = document.getElementById('completion-modal');
const completionCanvas = document.getElementById('completion-canvas');
const settingsModal = document.getElementById('settings-modal');
const toastEl = document.getElementById('toast');

// Create View DOM
const uploadDropzone = document.getElementById('upload-dropzone');
const imageUploadInput = document.getElementById('image-upload-input');
const dropzonePlaceholder = document.getElementById('dropzone-placeholder');
const uploadPreviewCanvas = document.getElementById('upload-preview-canvas');
const stylePresetGroup = document.getElementById('style-preset-group');
const gridSizeRange = document.getElementById('grid-size-range');
const colorCountRange = document.getElementById('color-count-range');
const gridSizeVal = document.getElementById('grid-size-val');
const colorCountVal = document.getElementById('color-count-val');
const adjBrightness = document.getElementById('adj-brightness');
const adjContrast = document.getElementById('adj-contrast');
const adjSaturation = document.getElementById('adj-saturation');
const valBrightness = document.getElementById('val-brightness');
const valContrast = document.getElementById('val-contrast');
const valSaturation = document.getElementById('val-saturation');
const optKeepAspect = document.getElementById('opt-keep-aspect');
const optRemoveBg = document.getElementById('opt-remove-bg');
const optPreviewGrid = document.getElementById('opt-preview-grid');
const optDither = document.getElementById('opt-dither');
const resetStudioBtn = document.getElementById('reset-studio-btn');
const previewDimsBadge = document.getElementById('preview-dims-badge');
const customTitleInput = document.getElementById('custom-title-input');
const createFromPhotoBtn = document.getElementById('create-from-photo-btn');

const game = new PixelColoringGame(gameCanvas, {
  onProgress: (percent, justCompleted) => {
    coloringPercent.textContent = `${percent}%`;
    coloringProgressBar.style.width = `${percent}%`;
    if (justCompleted) {
      recordDailyActivity();
      updateStreakUI();
      openCompletionModal();
    }
  },
  onPaletteSync: () => renderPalette(),
  onToolChange: (tool) => syncToolBanner(tool),
  onBoostersSync: () => syncBoostersUI(),
  onBoosterEmpty: () => {
    showToast('Бустеры закончились! Завершите ежедневную картинку, чтобы получить новые.');
  },
});
game.setSettings(settings);

function syncBoostersUI() {
  const b = loadBoosters();
  const pairs = [
    ['hint', toolHintBtn, document.getElementById('count-hint')],
    ['wand', toolWandBtn, document.getElementById('count-wand')],
    ['bomb', toolBombBtn, document.getElementById('count-bomb')],
  ];
  for (const [key, btn, countEl] of pairs) {
    const val = b[key] ?? 0;
    countEl.textContent = String(val);
    btn.classList.toggle('empty', val <= 0);
  }
}

function showToast(msg) {
  toastEl.textContent = msg;
  toastEl.classList.remove('hidden');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => toastEl.classList.add('hidden'), 2400);
}

function getHueLabel(h) {
  if (h < 0) return 'Клубника';
  if (h < 18) return 'Алый';
  if (h < 40) return 'Персик';
  if (h < 68) return 'Мёд';
  if (h < 100) return 'Лимон';
  if (h < 140) return 'Яблоко';
  if (h < 175) return 'Матча';
  if (h < 200) return 'Мята';
  if (h < 232) return 'Небо';
  if (h < 262) return 'Черника';
  if (h < 292) return 'Лаванда';
  if (h < 322) return 'Сирень';
  if (h < 344) return 'Ягода';
  return 'Клубника';
}

function applyTheme() {
  const isDark = Boolean(settings.darkMode);
  document.body.classList.toggle('dark', isDark);
  const root = document.documentElement;
  const h = typeof settings.accentHue === 'number' ? settings.accentHue : -1;

  if (h < 0) {
    const props = ['--bg','--bg-dot','--surface','--surface-2','--text','--text-muted','--border','--border-soft','--primary','--primary-hover','--primary-ink','--accent','--pill-bg','--pill-ink'];
    props.forEach((p) => root.style.removeProperty(p));
  } else {
    const accL = (h >= 42 && h <= 165) ? 45 : 58;
    if (!isDark) {
      const accInk = (h >= 42 && h <= 85) ? '#1F2937' : '#FFFFFF';
      root.style.setProperty('--bg', '#FFFFFF');
      root.style.setProperty('--bg-dot', 'transparent');
      root.style.setProperty('--surface', '#FFFFFF');
      root.style.setProperty('--surface-2', `hsl(${h}, 28%, 96.5%)`);
      root.style.setProperty('--text', '#1F2937');
      root.style.setProperty('--text-muted', '#6B7280');
      root.style.setProperty('--border', '#EAEFF5');
      root.style.setProperty('--border-soft', '#E2E8F0');
      root.style.setProperty('--primary', `hsl(${h}, 80%, ${accL}%)`);
      root.style.setProperty('--primary-hover', `hsl(${h}, 78%, ${Math.max(36, accL - 8)}%)`);
      root.style.setProperty('--primary-ink', accInk);
      root.style.setProperty('--accent', `hsl(${h}, 80%, ${accL}%)`);
      root.style.setProperty('--pill-bg', `hsl(${h}, 72%, 94%)`);
      root.style.setProperty('--pill-ink', `hsl(${h}, 80%, ${accL}%)`);
    } else {
      root.style.setProperty('--bg', `hsl(${h}, 16%, 8.5%)`);
      root.style.setProperty('--bg-dot', 'transparent');
      root.style.setProperty('--surface', `hsl(${h}, 16%, 13.5%)`);
      root.style.setProperty('--surface-2', `hsl(${h}, 18%, 18.5%)`);
      root.style.setProperty('--text', '#F3F4F6');
      root.style.setProperty('--text-muted', '#9CA3AF');
      root.style.setProperty('--border', '#2A2F42');
      root.style.setProperty('--border-soft', '#32384F');
      root.style.setProperty('--primary', `hsl(${h}, 80%, ${accL}%)`);
      root.style.setProperty('--primary-hover', `hsl(${h}, 80%, ${Math.min(74, accL + 8)}%)`);
      root.style.setProperty('--primary-ink', '#FFFFFF');
      root.style.setProperty('--accent', `hsl(${h}, 80%, ${accL}%)`);
      root.style.setProperty('--pill-bg', `hsl(${h}, 42%, 22%)`);
      root.style.setProperty('--pill-ink', `hsl(${h}, 85%, 78%)`);
    }
  }
  const colorLabel = document.getElementById('setting-color-label');
  if (colorLabel) colorLabel.textContent = getHueLabel(h);
}

function getArtDims(art) {
  return {
    cols: art.cols || art.size,
    rows: art.rows || art.size,
  };
}

const thumbnailCache = new Map();
const progressPctCache = new Map();
let libraryRenderRaf = null;

function getProgressHash(progress) {
  if (!progress) return '0';
  return `${progress.completed ? 1 : 0}:${progress.updatedAt || 0}:${progress.history?.length || 0}`;
}

function renderArtworkThumbnail(canvas, art, progress) {
  const hasFullGrid = Array.isArray(art.grid) && art.grid.length > 0;
  let { cols, rows } = getArtDims(art);
  if (!hasFullGrid && art.thumbCols && art.thumbRows) {
    cols = art.thumbCols;
    rows = art.thumbRows;
  }

  const hash = `${getProgressHash(progress)}:${hasFullGrid ? 'f' : 't'}`;
  const cached = thumbnailCache.get(art.id);
  if (cached && cached.hash === hash && cached.canvas.width === cols && cached.canvas.height === rows) {
    canvas.width = cols;
    canvas.height = rows;
    canvas.getContext('2d').drawImage(cached.canvas, 0, 0);
    return;
  }

  let sourceGrid = art.grid;
  if (!hasFullGrid) {
    if (!art._thumbGrid && art.thumbRle) {
      art._thumbGrid = decodeRLE(art.thumbRle);
    }
    if (art._thumbGrid && art._thumbGrid.length > 0) {
      sourceGrid = art._thumbGrid;
      cols = art.thumbCols || sourceGrid[0].length;
      rows = art.thumbRows || sourceGrid.length;
    } else {
      return;
    }
  }

  const offscreen = document.createElement('canvas');
  offscreen.width = cols;
  offscreen.height = rows;
  const octx = offscreen.getContext('2d');
  const filled = hasFullGrid ? progress?.filled : null;
  const isDone = progress?.completed;
  const pct = getProgressPercent(art, progress);
  const showPartial = isDone || pct >= 5;

  if (!hasFullGrid && showPartial && art.dataFile && !art._thumbFullRequested) {
    art._thumbFullRequested = true;
    ensureArtworkLoaded(art).then(() => renderArtworkThumbnail(canvas, art, progress)).catch(() => {});
  }

  const palRgb = art.palette.map((hex) => {
    const rgb = hexToRgb(hex);
    const lum = Math.round(rgb.r * 0.299 + rgb.g * 0.587 + rgb.b * 0.114);
    // Darker, clearer grayscale (122..208) for Library & Daily thumbnails (coloring canvas stays pale)
    const soft = Math.max(122, Math.min(208, Math.round(122 + (lum / 255) * 86)));
    return { r: rgb.r, g: rgb.g, b: rgb.b, gray: soft };
  });

  const imgData = octx.createImageData(cols, rows);
  const data = imgData.data;
  let ptr = 0;

  for (let r = 0; r < rows; r++) {
    const gridRow = sourceGrid[r];
    const filledRow = filled?.[r];
    for (let c = 0; c < cols; c++) {
      const idx = gridRow[c];
      if (idx === -1) {
        data[ptr++] = 0;
        data[ptr++] = 0;
        data[ptr++] = 0;
        data[ptr++] = 0;
      } else {
        const entry = palRgb[idx] || { r: 200, g: 200, b: 200, gray: 180 };
        if (isDone || (showPartial && filledRow?.[c])) {
          data[ptr++] = entry.r;
          data[ptr++] = entry.g;
          data[ptr++] = entry.b;
        } else {
          data[ptr++] = entry.gray;
          data[ptr++] = entry.gray;
          data[ptr++] = entry.gray;
        }
        data[ptr++] = 255;
      }
    }
  }
  octx.putImageData(imgData, 0, 0);
  thumbnailCache.set(art.id, { hash, canvas: offscreen });

  canvas.width = cols;
  canvas.height = rows;
  canvas.getContext('2d').drawImage(offscreen, 0, 0);
}

function hexToRgb(hex) {
  const clean = hex.replace('#', '');
  const num = parseInt(clean, 16);
  return {
    r: (num >> 16) & 255,
    g: (num >> 8) & 255,
    b: num & 255,
  };
}

function getProgressPercent(art, progress) {
  if (!progress || !progress.filled) return 0;
  if (progress.completed) return 100;
  const hash = getProgressHash(progress);
  const cached = progressPctCache.get(art.id);
  if (cached && cached.hash === hash) return cached.pct;

  if (!Array.isArray(art.grid) || art.grid.length === 0) {
    let filledCount = 0;
    let totalApprox = 0;
    for (let r = 0; r < progress.filled.length; r++) {
      const row = progress.filled[r];
      if (!row) continue;
      totalApprox += row.length;
      for (let c = 0; c < row.length; c++) {
        if (row[c]) filledCount++;
      }
    }
    if (filledCount === 0) return 0;
    return Math.min(99, Math.max(1, Math.round((filledCount / Math.max(1, totalApprox * 0.6)) * 100)));
  }

  const { cols, rows } = getArtDims(art);
  let total = 0;
  let done = 0;
  for (let r = 0; r < rows; r++) {
    const gridRow = art.grid[r];
    const filledRow = progress.filled[r];
    for (let c = 0; c < cols; c++) {
      if (gridRow[c] === -1) continue;
      total++;
      if (filledRow?.[c]) done++;
    }
  }
  const pct = total > 0 ? Math.round((done / total) * 100) : 0;
  progressPctCache.set(art.id, { hash, pct });
  return pct;
}

function createArtCard(art, progress, seenMap = null, customOpen = null) {
  const card = document.createElement('div');
  card.className = 'art-card';
  card.tabIndex = 0;

  const thumbWrap = document.createElement('div');
  thumbWrap.className = 'art-thumb-wrap';
  const canvas = document.createElement('canvas');
  renderArtworkThumbnail(canvas, art, progress);
  thumbWrap.appendChild(canvas);

  const isSeen = (seenMap || loadSeenNewArts())[art.id];
  if (art.isNew && !isSeen) {
    const badge = document.createElement('span');
    badge.className = 'card-badge';
    badge.textContent = 'NEW';
    thumbWrap.appendChild(badge);
  }

  const pct = getProgressPercent(art, progress);
  if (progress?.completed) {
    const doneBadge = document.createElement('span');
    doneBadge.className = 'card-badge done';
    doneBadge.textContent = '✓';
    thumbWrap.appendChild(doneBadge);
  } else if (pct > 0) {
    const progBadge = document.createElement('span');
    progBadge.className = 'card-badge progress';
    progBadge.textContent = `${pct}%`;
    thumbWrap.appendChild(progBadge);
  }

  const { cols, rows } = getArtDims(art);
  const info = document.createElement('div');
  info.className = 'art-card-info';
  info.innerHTML = `
    <div class="art-card-title">${escapeHtml(art.title)}</div>
    <div class="art-card-meta">
      <span>${escapeHtml(art.category || 'Арт')}</span>
      <span>${cols}×${rows}</span>
    </div>
  `;

  card.appendChild(thumbWrap);
  card.appendChild(info);
  card.tabIndex = 0;
  card.setAttribute('role', 'button');
  const handleOpen = () => (customOpen ? customOpen(art) : openArtwork(art));
  card.addEventListener('click', handleOpen);
  card.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      handleOpen();
    }
  });
  return card;
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

// --- LIBRARY VIEW ---
function renderLibrary() {
  categoryBar.innerHTML = '';
  for (const cat of LIBRARY_CATEGORIES) {
    const btn = document.createElement('button');
    btn.className = `cat-pill ${cat === currentCategory ? 'active' : ''}`;
    btn.textContent = cat;
    btn.addEventListener('click', () => {
      currentCategory = cat;
      renderLibrary();
    });
    categoryBar.appendChild(btn);
  }

  const allProgress = loadAllProgress();
  const seenMap = loadSeenNewArts();
  const filtered = libraryArtworks.filter((art) =>
    currentCategory === 'Все'
      ? true
      : currentCategory === 'Новые'
        ? art.isNew && !seenMap[art.id]
        : art.category === currentCategory
  );

  if (libraryRenderRaf !== null) {
    cancelAnimationFrame(libraryRenderRaf);
    libraryRenderRaf = null;
  }

  libraryGrid.innerHTML = '';
  if (filtered.length === 0) {
    libraryGrid.innerHTML = '<div class="empty-state"><p>В этой категории пока нет картинок.</p></div>';
    return;
  }

  let idx = 0;
  const BATCH_SIZE = 10;
  const appendBatch = () => {
    const frag = document.createDocumentFragment();
    const end = Math.min(idx + BATCH_SIZE, filtered.length);
    for (; idx < end; idx++) {
      const art = filtered[idx];
      frag.appendChild(createArtCard(art, allProgress[art.id], seenMap));
    }
    libraryGrid.appendChild(frag);
    if (idx < filtered.length) {
      libraryRenderRaf = requestAnimationFrame(appendBatch);
    } else {
      libraryRenderRaf = null;
    }
  };
  appendBatch();
}

// --- DAILY VIEW (synced with VPS vps-daily.json, identical to Android app) ---
function renderDaily() {
  if (!isVpsDailyLoaded()) {
    dailyHero.innerHTML = `<div class="daily-hero-info"><span class="daily-tag">Картинка дня</span><h2>Загрузка...</h2><p>Загружаем ежедневные картинки с сервера...</p></div>`;
    dailyCalendarGrid.innerHTML = '';
    loadVpsDailyArtworks().then(() => {
      if (currentView === 'daily') renderDaily();
    });
    return;
  }

  const now = new Date();
  const todayKey = formatDateKey(now);
  const allProgress = loadAllProgress();
  const vpsDaily = getVpsDailyArtworks().filter((a) => !a.dateKey || a.dateKey <= todayKey);

  // Pick today's art from VPS vps-daily.json (same as Android app); only fall back if offline
  const todayArt =
    getVpsDailyByDate(todayKey) ||
    vpsDaily[0] ||
    generateDailyArtwork(todayKey);
  const todayProg = allProgress[todayArt.id];

  const dayNum = now.getDate();
  const monthGen = MONTHS_GEN_RU[now.getMonth()];
  const monthTheme = getMonthThemeLabel(now.getMonth());
  const ctaLabel = todayProg?.completed
    ? 'Готово ✓ Посмотреть'
    : getProgressPercent(todayArt, todayProg) > 0
      ? 'Продолжить'
      : 'Раскрасить';

  dailyHero.innerHTML = `
    <div class="daily-hero-info">
      <span class="daily-tag">Картинка дня • ${dayNum} ${monthGen}</span>
      <h2>${escapeHtml(todayArt.title)}</h2>
      <p>Раскрасьте картинку сегодняшнего дня, чтобы получить +1 ко всем спеллам!</p>
      <button class="hero-cta-btn" id="daily-hero-cta">${ctaLabel}</button>
    </div>
    <div class="daily-hero-thumb">
      <canvas id="daily-hero-canvas"></canvas>
    </div>
  `;

  const heroCanvas = document.getElementById('daily-hero-canvas');
  renderArtworkThumbnail(heroCanvas, todayArt, todayProg);
  document.getElementById('daily-hero-cta').addEventListener('click', () => openArtwork(todayArt));

  dailyMonthTitle.textContent = `${MONTHS_RU[now.getMonth()]} ${now.getFullYear()}`;
  dailyCalendarGrid.innerHTML = '';

  const calendarItems =
    vpsDaily.length > 0
      ? vpsDaily
      : Array.from({ length: dayNum }, (_, i) => {
          const d = dayNum - i;
          const key = formatDateKey(new Date(now.getFullYear(), now.getMonth(), d));
          return generateDailyArtwork(key);
        });

  for (const art of calendarItems) {
    const prog = allProgress[art.id];
    const dk = art.dateKey || '';
    const parts = dk.split('-');
    const itemDay = parts.length === 3 ? Number(parts[2]) : dayNum;
    const itemMonthIdx = parts.length === 3 ? Math.max(0, Math.min(11, Number(parts[1]) - 1)) : now.getMonth();
    const itemMonthShort = MONTHS_GEN_RU[itemMonthIdx].slice(0, 3);
    const isToday = dk === todayKey;

    const item = document.createElement('div');
    item.className = `daily-day-card ${isToday ? 'today' : ''}`;

    const stage = document.createElement('div');
    stage.className = 'daily-day-stage';
    const c = document.createElement('canvas');
    renderArtworkThumbnail(c, art, prog);
    stage.appendChild(c);
    item.appendChild(stage);

    const label = document.createElement('span');
    label.className = 'daily-day-num';
    label.textContent = isToday ? `Сегодня (${itemDay})` : `${itemDay} ${itemMonthShort}`;
    item.appendChild(label);

    if (prog?.completed) {
      const badge = document.createElement('span');
      badge.className = 'card-badge done';
      badge.textContent = '✓';
      item.appendChild(badge);
    }

    item.addEventListener('click', () => openArtwork(art));
    dailyCalendarGrid.appendChild(item);
  }
}

// --- ACHIEVEMENTS & MY WORKS VIEW ---
function renderAchievements(allProgress, customArts) {
  const completedCount = Object.values(allProgress).filter((p) => p?.completed).length;
  const dailyDoneCount = Object.keys(allProgress).filter((k) => k.startsWith('daily-') && allProgress[k]?.completed).length;
  const streak = getDailyStreak();

  const unlockedMap = loadUnlockedAchievements();
  const list = [
    { id: 'first', icon: '🎨', title: 'Первые шаги', desc: 'Завершите 1 картину', ok: completedCount >= 1 },
    { id: 'daily1', icon: '📅', title: 'Мастер дня', desc: 'Завершите 1 картинку дня', ok: dailyDoneCount >= 1 },
    { id: 'streak3', icon: '🔥', title: 'Серия 3 дня', desc: '+1 💣 Бомба за 3 дня подряд', ok: streak >= 3 },
    { id: 'streak7', icon: '❄️', title: 'Серия 7 дней', desc: '+2 🪄 +2 🔍 за 7 дней подряд', ok: streak >= 7 },
    { id: 'five', icon: '🏆', title: 'Коллекционер', desc: 'Завершите 5 картин', ok: completedCount >= 5 },
    { id: 'creator', icon: '✨', title: 'Художник', desc: 'Создайте свою картинку', ok: customArts.length >= 1 },
  ];

  let changed = false;
  for (const a of list) {
    if (a.ok && !unlockedMap[a.id]) {
      unlockedMap[a.id] = true;
      changed = true;
    }
    a.ok = Boolean(a.ok || unlockedMap[a.id]);
  }
  if (changed) {
    saveUnlockedAchievements(unlockedMap);
  }

  achievementsShelf.innerHTML = '';
  for (const a of list) {
    const el = document.createElement('div');
    el.className = `ach-card ${a.ok ? 'unlocked' : ''}`;
    el.innerHTML = `
      <div class="ach-icon">${a.icon}</div>
      <div class="ach-info">
        <strong>${a.title} ${a.ok ? '✓' : ''}</strong>
        <span>${a.desc}</span>
      </div>
    `;
    achievementsShelf.appendChild(el);
  }
}

function createDeletableArtCard(art, progress, onDelete) {
  const customOpen = progress?.completed ? () => openCompletedMiniMenu(art, progress) : null;
  const card = createArtCard(art, progress, null, customOpen);
  const delBtn = document.createElement('button');
  delBtn.className = 'card-delete-btn';
  delBtn.title = 'Удалить работу';
  delBtn.setAttribute('aria-label', 'Удалить работу');
  delBtn.textContent = '🗑';
  delBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    onDelete();
  });
  const thumbWrap = card.querySelector('.art-thumb-wrap') || card;
  thumbWrap.appendChild(delBtn);
  return card;
}

// --- MY WORKS VIEW ---
function renderMyWorks() {
  const allProgress = loadAllProgress();
  const customArts = loadCustomArts();
  renderAchievements(allProgress, customArts);

  // 1. Загруженные мной (custom uploaded)
  const uploadedSorted = [...customArts].sort((a, b) => {
    const ta = allProgress[a.id]?.updatedAt || 0;
    const tb = allProgress[b.id]?.updatedAt || 0;
    return tb - ta;
  });

  myUploadedGrid.innerHTML = '';
  if (uploadedSorted.length === 0) {
    myUploadedGrid.innerHTML = `
      <div class="empty-state">
        <img src="assets/empty_my_works.png" alt="" class="empty-illustration" width="128" height="128" aria-hidden="true" />
        <p>Здесь появятся картинки, которые вы загрузили через «Создать».</p>
      </div>
    `;
  } else {
    for (const art of uploadedSorted) {
      myUploadedGrid.appendChild(
        createDeletableArtCard(art, allProgress[art.id], () => {
          deleteCustomArt(art.id);
          renderMyWorks();
          showToast('Загруженная работа удалена');
        })
      );
    }
  }

  // 2. Коллекция с сайта (library & daily started/completed with >= 1 painted pixel)
  const hasStartedWork = (p) =>
    Boolean(p && (p.completed || (Array.isArray(p.history) && p.history.length > 0)));
  const siteMap = new Map();
  for (const art of libraryArtworks) {
    if (hasStartedWork(allProgress[art.id])) siteMap.set(art.id, art);
  }
  for (const art of getVpsDailyArtworks()) {
    if (!siteMap.has(art.id) && hasStartedWork(allProgress[art.id])) siteMap.set(art.id, art);
  }
  for (const key of Object.keys(allProgress)) {
    if (key.startsWith('daily-') && !siteMap.has(key) && hasStartedWork(allProgress[key])) {
      const dk = key.replace('daily-', '');
      siteMap.set(key, getVpsDailyById(key) || getVpsDailyByDate(dk) || generateDailyArtwork(dk));
    }
  }
  const siteList = Array.from(siteMap.values()).sort((a, b) => {
    const ta = allProgress[a.id]?.updatedAt || 0;
    const tb = allProgress[b.id]?.updatedAt || 0;
    return tb - ta;
  });

  myCollectionGrid.innerHTML = '';
  if (siteList.length === 0) {
    myCollectionGrid.innerHTML = `
      <div class="empty-state">
        <p>Начатые и завершённые работы из библиотеки и ежедневных появятся здесь.</p>
      </div>
    `;
  } else {
    for (const art of siteList) {
      myCollectionGrid.appendChild(
        createDeletableArtCard(art, allProgress[art.id], () => {
          deleteArtProgress(art.id);
          renderMyWorks();
          showToast('Работа удалена из коллекции');
        })
      );
    }
  }
}

clearCompletedBtn.addEventListener('click', () => {
  const count = clearCompletedProgress();
  renderMyWorks();
  showToast(count > 0 ? `Очищено завершённых работ: ${count}` : 'Завершённых работ нет');
});

const ACH_COLLAPSED_KEY = 'pop_pixel_ach_collapsed_v1';
function applyAchievementsCollapsed(collapsed) {
  achievementsShelf.classList.toggle('collapsed', collapsed);
  if (toggleAchievementsBtn) {
    toggleAchievementsBtn.textContent = collapsed ? 'Развернуть ▾' : 'Свернуть ▴';
    toggleAchievementsBtn.setAttribute('aria-expanded', String(!collapsed));
  }
}

if (toggleAchievementsBtn) {
  applyAchievementsCollapsed(localStorage.getItem(ACH_COLLAPSED_KEY) === '1');
  toggleAchievementsBtn.addEventListener('click', () => {
    const next = !achievementsShelf.classList.contains('collapsed');
    applyAchievementsCollapsed(next);
    try {
      localStorage.setItem(ACH_COLLAPSED_KEY, next ? '1' : '0');
    } catch {
      // Ignore storage quota errors
    }
  });
}

// --- CREATE VIEW (UPLOAD STUDIO) ---
function getStudioOptions() {
  return {
    size: Number(gridSizeRange.value),
    colorCount: Number(colorCountRange.value),
    preset: selectedPreset,
    brightness: Number(adjBrightness.value),
    contrast: Number(adjContrast.value),
    saturation: Number(adjSaturation.value),
    keepAspect: optKeepAspect.checked,
    removeWhiteBg: optRemoveBg.checked,
    dither: optDither.checked,
  };
}

function updateUploadPreview() {
  gridSizeVal.textContent = gridSizeRange.value;
  colorCountVal.textContent = colorCountRange.value;
  valBrightness.textContent = adjBrightness.value;
  valContrast.textContent = adjContrast.value;
  valSaturation.textContent = adjSaturation.value;

  if (!uploadedImage) return;
  const opts = getStudioOptions();
  const { cols, rows, palette, grid } = imageToPixelArt(uploadedImage, opts);

  const cellPx = optPreviewGrid.checked ? Math.max(4, Math.floor(380 / Math.max(cols, rows))) : 1;
  uploadPreviewCanvas.width = cols * cellPx;
  uploadPreviewCanvas.height = rows * cellPx;
  const ctx = uploadPreviewCanvas.getContext('2d');
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const idx = grid[r][c];
      ctx.fillStyle = idx === -1 ? '#ffffff' : palette[idx];
      ctx.fillRect(c * cellPx, r * cellPx, cellPx, cellPx);
      if (optPreviewGrid.checked && idx !== -1) {
        ctx.strokeStyle = 'rgba(0,0,0,0.12)';
        ctx.lineWidth = 0.5;
        ctx.strokeRect(c * cellPx, r * cellPx, cellPx, cellPx);
      }
    }
  }
  dropzonePlaceholder.classList.add('hidden');
  uploadPreviewCanvas.classList.remove('hidden');
  previewDimsBadge.textContent = `${cols}×${rows} • ${palette.length} цв.`;
  previewDimsBadge.classList.remove('hidden');
  createFromPhotoBtn.disabled = false;
}

let previewDebounceTimer = null;
function scheduleUploadPreviewUpdate() {
  gridSizeVal.textContent = gridSizeRange.value;
  colorCountVal.textContent = colorCountRange.value;
  valBrightness.textContent = adjBrightness.value;
  valContrast.textContent = adjContrast.value;
  valSaturation.textContent = adjSaturation.value;

  if (previewDebounceTimer) clearTimeout(previewDebounceTimer);
  previewDebounceTimer = setTimeout(() => {
    previewDebounceTimer = null;
    updateUploadPreview();
  }, 80);
}

function handleImageFile(file) {
  if (!file || !file.type.startsWith('image/')) {
    showToast('Пожалуйста, выберите файл изображения');
    return;
  }
  const reader = new FileReader();
  reader.onerror = () => {
    showToast('Не удалось прочитать файл изображения');
  };
  reader.onload = () => {
    const img = new Image();
    img.onerror = () => {
      showToast('Файл повреждён или формат не поддерживается');
    };
    img.onload = () => {
      uploadedImage = img;
      if (!customTitleInput.value.trim()) {
        customTitleInput.value = file.name.replace(/\.[^.]+$/, '').slice(0, 32);
      }
      updateUploadPreview();
    };
    img.src = reader.result;
  };
  reader.readAsDataURL(file);
}

imageUploadInput.addEventListener('change', (e) => {
  if (e.target.files?.[0]) {
    handleImageFile(e.target.files[0]);
    e.target.value = '';
  }
});

uploadDropzone.addEventListener('dragover', (e) => {
  e.preventDefault();
  uploadDropzone.classList.add('dragover');
});
uploadDropzone.addEventListener('dragleave', () => {
  uploadDropzone.classList.remove('dragover');
});
uploadDropzone.addEventListener('drop', (e) => {
  e.preventDefault();
  uploadDropzone.classList.remove('dragover');
  if (e.dataTransfer.files?.[0]) handleImageFile(e.dataTransfer.files[0]);
});

stylePresetGroup.addEventListener('click', (e) => {
  const btn = e.target.closest('.seg-btn');
  if (!btn) return;
  stylePresetGroup.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
  btn.classList.add('active');
  selectedPreset = btn.dataset.preset;
  updateUploadPreview();
});

[gridSizeRange, colorCountRange, adjBrightness, adjContrast, adjSaturation].forEach((el) => {
  el.addEventListener('input', scheduleUploadPreviewUpdate);
});
[optKeepAspect, optRemoveBg, optPreviewGrid, optDither].forEach((el) => {
  el.addEventListener('change', updateUploadPreview);
});

resetStudioBtn.addEventListener('click', () => {
  gridSizeRange.value = '48';
  colorCountRange.value = '16';
  adjBrightness.value = '0';
  adjContrast.value = '0';
  adjSaturation.value = '0';
  optKeepAspect.checked = true;
  optRemoveBg.checked = true;
  optPreviewGrid.checked = false;
  optDither.checked = false;
  updateUploadPreview();
});

createFromPhotoBtn.addEventListener('click', () => {
  if (!uploadedImage) return;
  const parsed = imageToPixelArt(uploadedImage, getStudioOptions());

  const art = {
    id: `photo-${Date.now()}`,
    title: customTitleInput.value.trim() || 'Моё фото',
    category: 'Мои',
    isCustom: true,
    cols: parsed.cols,
    rows: parsed.rows,
    size: parsed.size,
    palette: parsed.palette,
    grid: parsed.grid,
  };
  saveCustomArt(art);
  openArtwork(art);
});

// --- COLORING SCREEN & PALETTE ---
let activeOpenToken = 0;

async function openArtwork(art) {
  const token = ++activeOpenToken;
  if (art.isNew) {
    markArtSeen(art.id);
  }
  game.clearCanvas();
  paletteStrip.innerHTML = '';
  delete paletteStrip.dataset.artId;
  coloringPercent.textContent = '0%';
  coloringProgressBar.style.width = '0%';
  coloringTitle.textContent = art.title;
  try {
    await ensureArtworkLoaded(art);
  } catch {
    if (token === activeOpenToken) {
      showToast('Не удалось загрузить картинку. Попробуйте ещё раз.');
    }
    return;
  }
  if (token !== activeOpenToken) return;
  coloringScreen.classList.remove('hidden');
  hubHeader.classList.add('hidden');
  hubMain.classList.add('hidden');
  bottomNav.classList.add('hidden');
  syncSnow();
  game.loadArtwork(art);
  paletteStrip.scrollLeft = 0;
}

function closeArtwork() {
  activeOpenToken++;
  game.flushPersist();
  game.clearCanvas();
  clearInterval(timelapseTimer);
  completionModal.classList.add('hidden');
  coloringScreen.classList.add('hidden');
  hubHeader.classList.remove('hidden');
  hubMain.classList.remove('hidden');
  bottomNav.classList.remove('hidden');
  syncSnow();
  refreshCurrentView();
  updateStreakUI();
}

function renderPalette() {
  if (!game.art) return;
  const artId = String(game.art.id || '');
  if (paletteStrip.dataset.artId === artId && paletteStrip.children.length === game.art.palette.length) {
    const btns = paletteStrip.children;
    for (let idx = 0; idx < game.art.palette.length; idx++) {
      const btn = btns[idx];
      const hex = game.art.palette[idx];
      const done = game.isColorCompleted(idx);
      btn.classList.toggle('active', idx === game.selectedColor);
      btn.classList.toggle('completed', done);
      const circle = btn.firstElementChild;
      if (circle) {
        if (done) {
          if (circle.textContent !== '✓') {
            circle.textContent = '✓';
            circle.style.color = isLightColor(hex) ? '#111827' : '#ffffff';
          }
        } else if (circle.textContent !== '') {
          circle.textContent = '';
        }
      }
    }
    return;
  }

  paletteStrip.innerHTML = '';
  paletteStrip.dataset.artId = artId;

  game.art.palette.forEach((hex, idx) => {
    const done = game.isColorCompleted(idx);
    const btn = document.createElement('button');
    btn.className = `swatch-btn ${idx === game.selectedColor ? 'active' : ''} ${done ? 'completed' : ''}`;
    btn.setAttribute('aria-label', `Цвет ${idx + 1}`);

    const circle = document.createElement('span');
    circle.className = 'swatch-circle';
    circle.style.background = hex;
    if (done) {
      circle.textContent = '✓';
      circle.style.color = isLightColor(hex) ? '#111827' : '#ffffff';
    }

    const num = document.createElement('span');
    num.className = 'swatch-num';
    num.textContent = String(idx + 1);

    btn.appendChild(circle);
    btn.appendChild(num);
    btn.addEventListener('click', () => {
      game.selectColor(idx);
      renderPalette();
    });
    paletteStrip.appendChild(btn);
  });
}

function isLightColor(hex) {
  const { r, g, b } = hexToRgb(hex);
  return r * 0.299 + g * 0.587 + b * 0.114 > 155;
}

function syncToolBanner(tool) {
  toolWandBtn.classList.toggle('active', tool === 'wand');
  toolBombBtn.classList.toggle('active', tool === 'bomb');

  if (!tool) {
    activeToolBanner.classList.add('hidden');
    return;
  }
  activeToolText.textContent =
    tool === 'wand'
      ? 'Волшебная палочка: нажмите на область одного номера'
      : 'Бомба: нажмите в любое место для заливки 9×9';
  activeToolBanner.classList.remove('hidden');
}

document.getElementById('back-to-hub-btn').addEventListener('click', closeArtwork);
document.getElementById('zoom-in-btn').addEventListener('click', () => game.zoomBy(1.25));
document.getElementById('zoom-out-btn').addEventListener('click', () => game.zoomBy(0.8));
document.getElementById('zoom-reset-btn').addEventListener('click', () => game.resetCamera());

toolHintBtn.addEventListener('click', () => game.useHint());
toolWandBtn.addEventListener('click', () => game.setTool('wand'));
toolBombBtn.addEventListener('click', () => game.setTool('bomb'));
cancelToolBtn.addEventListener('click', () => game.setTool(null));

// --- COMPLETION & TIMELAPSE ---
function drawCompletedPreview() {
  if (!game.art) return;
  const art = game.art;
  const { cols, rows } = getArtDims(art);
  completionCanvas.width = cols;
  completionCanvas.height = rows;
  const ctx = completionCanvas.getContext('2d');
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const idx = art.grid[r][c];
      ctx.fillStyle = idx === -1 ? '#ffffff' : art.palette[idx];
      ctx.fillRect(c, r, 1, 1);
    }
  }
}

function launchCompletionConfetti() {
  const layer = document.getElementById('completion-confetti');
  if (!layer) return;
  layer.innerHTML = '';
  const colors = ['#6366f1', '#10b981', '#f59e0b', '#ec4899', '#38bdf8', '#a855f7'];
  const count = 28;
  for (let i = 0; i < count; i++) {
    const piece = document.createElement('span');
    piece.className = 'confetti-piece';
    const angle = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.35;
    const dist = 110 + Math.random() * 145;
    const tx = Math.round(Math.cos(angle) * dist);
    const ty = Math.round(Math.sin(angle) * dist + 40);
    const rot = Math.round((Math.random() - 0.5) * 540);
    piece.style.background = colors[i % colors.length];
    piece.style.setProperty('--tx', `${tx}px`);
    piece.style.setProperty('--ty', `${ty}px`);
    piece.style.setProperty('--rot', `${rot}deg`);
    piece.style.animationDelay = `${(Math.random() * 0.14).toFixed(2)}s`;
    layer.appendChild(piece);
  }
}

function openCompletionModal() {
  drawCompletedPreview();
  launchCompletionConfetti();
  const rewardBanner = document.getElementById('daily-reward-banner');
  if (game.art?.isDaily) {
    const rewardKey = game.art.dateKey ? `daily-${game.art.dateKey}` : game.art.id;
    const reward = grantDailyCompletionReward(rewardKey);
    if (reward) {
      rewardBanner.innerHTML = `
        <img src="assets/icon_gift.png" alt="" class="pixel-icon icon-inline" width="18" height="18" aria-hidden="true" />
        <span>Награда за картинку дня:</span>
        <span>+${Number(reward.hint)}</span>
        <img src="assets/icon_booster_hint.png?v=56" alt="" class="pixel-icon icon-inline" width="18" height="18" aria-hidden="true" />
        <span>Поиск,</span>
        <span>+${Number(reward.wand)}</span>
        <img src="assets/icon_booster_wand.png?v=55" alt="" class="pixel-icon icon-inline" width="18" height="18" aria-hidden="true" />
        <span>Заливка,</span>
        <span>+${Number(reward.bomb)}</span>
        <img src="assets/icon_booster_bomb.png?v=54" alt="" class="pixel-icon icon-inline" width="18" height="18" aria-hidden="true" />
        <span>Бомба</span>
        ${reward.milestone ? `<span style="margin-left:6px;font-weight:800;">• ${reward.milestone}</span>` : ''}
      `;
      rewardBanner.classList.remove('hidden');
      syncBoostersUI();
    } else {
      rewardBanner.classList.add('hidden');
    }
  } else {
    rewardBanner.classList.add('hidden');
  }
  completionModal.classList.remove('hidden');
}

document.getElementById('close-completion-btn').addEventListener('click', () => {
  clearInterval(timelapseTimer);
  completionModal.classList.add('hidden');
});

document.getElementById('replay-timelapse-btn').addEventListener('click', () => {
  if (!game.art) return;
  clearInterval(timelapseTimer);
  const art = game.art;
  const { cols, rows } = getArtDims(art);
  completionCanvas.width = cols;
  completionCanvas.height = rows;
  const ctx = completionCanvas.getContext('2d');
  ctx.fillStyle = '#f1f5f9';
  ctx.fillRect(0, 0, cols, rows);

  const steps = game.history.length > 0 ? game.history : [];
  if (steps.length === 0) {
    drawCompletedPreview();
    return;
  }

  let idx = 0;
  const batch = Math.max(1, Math.ceil(steps.length / 80));
  timelapseTimer = setInterval(() => {
    for (let i = 0; i < batch && idx < steps.length; i++, idx++) {
      const [r, c] = steps[idx];
      const colorIdx = art.grid[r]?.[c];
      if (colorIdx === undefined || colorIdx === -1) continue;
      ctx.fillStyle = art.palette[colorIdx];
      ctx.fillRect(c, r, 1, 1);
    }
    if (idx >= steps.length) {
      clearInterval(timelapseTimer);
      drawCompletedPreview();
    }
  }, 24);
});

function downloadArtworkPng(art) {
  if (!art) return;
  const { cols, rows } = getArtDims(art);
  const scale = Math.max(8, Math.floor(512 / Math.max(cols, rows)));
  const off = document.createElement('canvas');
  off.width = cols * scale;
  off.height = rows * scale;
  const ctx = off.getContext('2d');
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const idx = art.grid[r][c];
      ctx.fillStyle = idx === -1 ? '#ffffff' : art.palette[idx];
      ctx.fillRect(c * scale, r * scale, scale, scale);
    }
  }
  const link = document.createElement('a');
  const safeName = (art.title || 'pixel_art').replace(/[^\p{L}\p{N}_-]+/gu, '_').replace(/^_+|_+$/g, '') || 'pixel_art';
  link.download = `${safeName}_pixel_art.png`;
  link.href = off.toDataURL('image/png');
  link.click();
  showToast('Изображение сохранено!');
}

document.getElementById('save-png-btn').addEventListener('click', () => {
  downloadArtworkPng(game.art);
});

const completedMenuModal = document.getElementById('completed-menu-modal');
const miniMenuCanvas = document.getElementById('mini-menu-canvas');
const miniMenuTitle = document.getElementById('mini-menu-title');
let activeMiniMenuArt = null;

function openCompletedMiniMenu(art, progress) {
  activeMiniMenuArt = art;
  miniMenuTitle.textContent = art.title;
  renderArtworkThumbnail(miniMenuCanvas, art, progress);
  completedMenuModal.classList.remove('hidden');
}

document.getElementById('close-mini-menu-btn').addEventListener('click', () => {
  completedMenuModal.classList.add('hidden');
});

completedMenuModal.addEventListener('click', (e) => {
  if (e.target === completedMenuModal) completedMenuModal.classList.add('hidden');
});

document.getElementById('mini-save-btn').addEventListener('click', async () => {
  if (!activeMiniMenuArt) return;
  const art = activeMiniMenuArt;
  completedMenuModal.classList.add('hidden');
  try {
    await ensureArtworkLoaded(art);
    downloadArtworkPng(art);
  } catch {
    showToast('Не удалось загрузить картинку для сохранения');
  }
});

document.getElementById('mini-repeat-btn').addEventListener('click', () => {
  if (!activeMiniMenuArt) return;
  const art = activeMiniMenuArt;
  completedMenuModal.classList.add('hidden');
  deleteArtProgress(art.id);
  openArtwork(art);
});

document.getElementById('restart-art-btn').addEventListener('click', () => {
  clearInterval(timelapseTimer);
  completionModal.classList.add('hidden');
  game.resetProgress();
});

document.getElementById('more-pictures-btn').addEventListener('click', () => {
  closeArtwork();
});

// --- BACKGROUND MUSIC (3 CALM TRACKS) ---
let bgMusicAudio = null;
let bgMusicTrackLoaded = 0;

function syncBgMusic() {
  const enabled = Boolean(settings.musicEnabled);
  const track = Math.min(3, Math.max(1, Number(settings.musicTrack) || 1));
  if (!enabled) {
    if (bgMusicAudio) {
      bgMusicAudio.pause();
    }
    return;
  }
  if (!bgMusicAudio || bgMusicTrackLoaded !== track) {
    if (bgMusicAudio) bgMusicAudio.pause();
    bgMusicAudio = new Audio(`assets/music/bg_music_${track}.ogg`);
    bgMusicAudio.loop = true;
    bgMusicAudio.volume = 0.28;
    bgMusicTrackLoaded = track;
  }
  bgMusicAudio.play().catch(() => {});
}

document.addEventListener('visibilitychange', () => {
  if (!bgMusicAudio) return;
  if (document.hidden) bgMusicAudio.pause();
  else if (settings.musicEnabled) bgMusicAudio.play().catch(() => {});
});

// --- SETTINGS MODAL ---
function syncSettingsUI() {
  document.getElementById('setting-sound').checked = settings.sound;
  const musicCb = document.getElementById('setting-music');
  if (musicCb) musicCb.checked = Boolean(settings.musicEnabled);
  document.querySelectorAll('.music-track-btn').forEach((btn) => {
    const tid = Number(btn.dataset.track);
    btn.classList.toggle('active', Boolean(settings.musicEnabled) && (Number(settings.musicTrack) || 1) === tid);
  });
  document.getElementById('setting-haptics').checked = settings.haptics;
  document.getElementById('setting-drag-paint').checked = settings.dragPaint;
  document.getElementById('setting-highlight').checked = settings.highlightActive;
  document.getElementById('setting-auto-next').checked = settings.autoNext;
  document.getElementById('setting-dark-mode').checked = settings.darkMode;
  document.getElementById('setting-snow').checked = settings.winterSnow;
  const colorLabel = document.getElementById('setting-color-label');
  if (colorLabel) colorLabel.textContent = getHueLabel(settings.accentHue ?? -1);
}

function bindSettingCheckbox(id, key) {
  const el = document.getElementById(id);
  if (!el) return;
  el.addEventListener('change', (e) => {
    settings[key] = e.target.checked;
    saveSettings(settings);
    applyTheme();
    syncSnow();
    if (key === 'musicEnabled') {
      syncSettingsUI();
      syncBgMusic();
    }
    game.setSettings(settings);
  });
}

bindSettingCheckbox('setting-sound', 'sound');
bindSettingCheckbox('setting-music', 'musicEnabled');
bindSettingCheckbox('setting-haptics', 'haptics');
bindSettingCheckbox('setting-drag-paint', 'dragPaint');
bindSettingCheckbox('setting-highlight', 'highlightActive');
bindSettingCheckbox('setting-auto-next', 'autoNext');
bindSettingCheckbox('setting-dark-mode', 'darkMode');
bindSettingCheckbox('setting-snow', 'winterSnow');

document.querySelectorAll('.music-track-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    settings.musicEnabled = true;
    settings.musicTrack = Number(btn.dataset.track) || 1;
    saveSettings(settings);
    syncSettingsUI();
    syncBgMusic();
  });
});

// --- MINI COLOR PALETTE PICKER ---
const colorPickerModal = document.getElementById('color-picker-modal');
const accentHueSlider = document.getElementById('accent-hue-slider');
const hueSliderLabel = document.getElementById('hue-slider-label');

function syncColorPickerUI() {
  const h = typeof settings.accentHue === 'number' ? settings.accentHue : -1;
  const sliderVal = h < 0 ? 347 : h;
  if (accentHueSlider) accentHueSlider.value = String(sliderVal);
  if (hueSliderLabel) hueSliderLabel.textContent = `${getHueLabel(h)} (${sliderVal}°)`;
  document.querySelectorAll('.color-preset-dot').forEach((btn) => {
    const pHue = Number(btn.dataset.hue);
    const sel = h === pHue;
    btn.classList.toggle('selected', sel);
    btn.textContent = sel ? '✓' : '';
  });
  const cs = getComputedStyle(document.documentElement);
  const setDot = (id, varName) => {
    const d = document.getElementById(id);
    if (d) d.style.background = cs.getPropertyValue(varName).trim();
  };
  setDot('hd-bg', '--bg');
  setDot('hd-card', '--surface');
  setDot('hd-acc', '--primary');
  setDot('hd-pill', '--pill-bg');
}

document.getElementById('open-color-picker-btn')?.addEventListener('click', () => {
  syncColorPickerUI();
  colorPickerModal?.classList.remove('hidden');
});
document.getElementById('close-color-picker-btn')?.addEventListener('click', () => {
  colorPickerModal?.classList.add('hidden');
});
colorPickerModal?.addEventListener('click', (e) => {
  if (e.target === colorPickerModal) colorPickerModal.classList.add('hidden');
});
document.getElementById('reset-accent-hue-btn')?.addEventListener('click', () => {
  settings.accentHue = -1;
  saveSettings(settings);
  applyTheme();
  syncColorPickerUI();
});
document.querySelectorAll('.color-preset-dot').forEach((btn) => {
  btn.addEventListener('click', () => {
    settings.accentHue = Number(btn.dataset.hue);
    saveSettings(settings);
    applyTheme();
    syncColorPickerUI();
  });
});
accentHueSlider?.addEventListener('input', (e) => {
  const newH = Number(e.target.value);
  settings.accentHue = newH;
  applyTheme();
  syncColorPickerUI();
});
accentHueSlider?.addEventListener('change', () => {
  saveSettings(settings);
});

// --- SEASONAL WINTER SNOW OVERLAY (WITH FLUFFY SNOWDRIFT ON BOTTOM NAV) ---
let snowRaf = null;
let lastSnowTs = 0;
const snowBinCount = 48;
const snowEdgeCaps = Float32Array.from({ length: snowBinCount }, (_, i) => {
  const t = i / (snowBinCount - 1);
  return Math.pow(Math.max(0, Math.sin(Math.PI * t)), 0.35) * 12;
});
const snowPile = Float32Array.from({ length: snowBinCount }, (_, i) => {
  const t = i / (snowBinCount - 1);
  const wave = 0.72 + 0.28 * Math.sin(t * 17) * Math.cos(t * 9 + 0.6);
  return (snowEdgeCaps[i] / 12) * 6.5 * wave;
});
const snowflakes = Array.from({ length: 36 }, () => ({
  x: Math.random(),
  y: Math.random(),
  r: 1.5 + Math.random() * 2.1,
  vy: 0.0014 + Math.random() * 0.0022,
  vx: (Math.random() - 0.5) * 0.0005,
  phase: Math.random() * 6.28,
  alpha: 0.48 + Math.random() * 0.45,
}));

function syncSnow() {
  const isColoringOpen = !coloringScreen.classList.contains('hidden');
  const active = Boolean(settings.winterSnow) && !isColoringOpen;
  snowCanvas.classList.toggle('hidden', !active);
  if (!active && snowRaf !== null) {
    cancelAnimationFrame(snowRaf);
    snowRaf = null;
    return;
  }
  if (active && !snowRaf) {
    const tick = (ts) => {
      if (!settings.winterSnow || !coloringScreen.classList.contains('hidden')) {
        snowRaf = null;
        return;
      }
      if (ts - lastSnowTs < 30) {
        snowRaf = requestAnimationFrame(tick);
        return;
      }
      lastSnowTs = ts;
      const w = window.innerWidth;
      const h = window.innerHeight;
      if (snowCanvas.width !== w || snowCanvas.height !== h) {
        snowCanvas.width = w;
        snowCanvas.height = h;
      }
      const ctx = snowCanvas.getContext('2d');
      ctx.clearRect(0, 0, w, h);

      // Measure bottom nav for fluffy snowdrift
      const navEl = document.querySelector('.bottom-nav');
      const rect = navEl ? navEl.getBoundingClientRect() : null;
      const dockTop = rect && rect.height > 0 ? rect.top + 1 : h - 68;
      const dockLeft = rect ? rect.left + 8 : 8;
      const dockRight = rect ? rect.right - 8 : w - 8;
      const span = Math.max(40, dockRight - dockLeft);

      for (let i = 1; i < snowBinCount - 1; i++) {
        snowPile[i] = Math.min(snowEdgeCaps[i], Math.max(0, snowPile[i] * 0.96 + (snowPile[i - 1] + snowPile[i + 1]) * 0.02));
      }
      snowPile[0] = 0;
      snowPile[snowBinCount - 1] = 0;

      // Draw wavy snowdrift sitting flush on top of bottom nav
      ctx.beginPath();
      ctx.moveTo(dockLeft, dockTop);
      for (let i = 0; i < snowBinCount; i++) {
        const x = dockLeft + (i / (snowBinCount - 1)) * span;
        const y = dockTop - snowPile[i];
        if (i === 0) ctx.lineTo(x, y);
        else {
          const px = dockLeft + ((i - 1) / (snowBinCount - 1)) * span;
          const py = dockTop - snowPile[i - 1];
          ctx.quadraticCurveTo(px, py, (px + x) * 0.5, (py + y) * 0.5);
        }
      }
      ctx.lineTo(dockRight, dockTop);
      ctx.closePath();
      const grad = ctx.createLinearGradient(0, dockTop - 13, 0, dockTop + 2);
      grad.addColorStop(0, '#FFFFFF');
      grad.addColorStop(0.65, '#EAF2FF');
      grad.addColorStop(1, '#CFE0FA');
      ctx.fillStyle = grad;
      ctx.fill();
      if (!settings.darkMode) {
        ctx.strokeStyle = 'rgba(148, 178, 218, 0.55)';
        ctx.lineWidth = 1;
        ctx.stroke();
      }

      // Draw falling snowflakes
      const rgb = settings.darkMode ? '255,252,255' : '125,185,252';
      for (const f of snowflakes) {
        f.phase += 0.045;
        f.x = (f.x + f.vx + Math.sin(f.phase) * 0.0005 + 1) % 1;
        f.y += f.vy;
        const fx = f.x * w;
        const fy = f.y * h;
        if (fx >= dockLeft && fx <= dockRight) {
          const bin = Math.min(snowBinCount - 2, Math.max(1, Math.floor(((fx - dockLeft) / span) * snowBinCount)));
          const surfY = dockTop - snowPile[bin];
          if (fy >= surfY - 2 && fy <= dockTop + 4) {
            snowPile[bin] = Math.min(12, snowPile[bin] + 0.7);
            if (bin > 1) snowPile[bin - 1] = Math.min(12, snowPile[bin - 1] + 0.35);
            if (bin < snowBinCount - 2) snowPile[bin + 1] = Math.min(12, snowPile[bin + 1] + 0.35);
            f.y = -0.02;
            f.x = Math.random();
            continue;
          }
        }
        if (f.y > 1.02) f.y = -0.02;
        ctx.fillStyle = `rgba(${rgb}, ${f.alpha})`;
        ctx.beginPath();
        ctx.arc(fx, fy, f.r, 0, Math.PI * 2);
        ctx.fill();
      }
      snowRaf = requestAnimationFrame(tick);
    };
    snowRaf = requestAnimationFrame(tick);
  }
}

document.getElementById('open-settings-hub').addEventListener('click', () => {
  syncSettingsUI();
  settingsModal.classList.remove('hidden');
});
document.getElementById('open-settings-game').addEventListener('click', () => {
  syncSettingsUI();
  settingsModal.classList.remove('hidden');
});
document.getElementById('close-settings-btn').addEventListener('click', () => {
  settingsModal.classList.add('hidden');
});

settingsModal.addEventListener('click', (e) => {
  if (e.target === settingsModal) settingsModal.classList.add('hidden');
});

completionModal.addEventListener('click', (e) => {
  if (e.target === completionModal) {
    clearInterval(timelapseTimer);
    completionModal.classList.add('hidden');
  }
});

document.addEventListener('keydown', (e) => {
  if (e.key !== 'Escape') return;
  if (!settingsModal.classList.contains('hidden')) {
    settingsModal.classList.add('hidden');
  } else if (!completedMenuModal.classList.contains('hidden')) {
    completedMenuModal.classList.add('hidden');
  } else if (!completionModal.classList.contains('hidden')) {
    clearInterval(timelapseTimer);
    completionModal.classList.add('hidden');
  }
});

// --- NAVIGATION ---
function switchView(viewName) {
  currentView = viewName;
  document.querySelectorAll('.view').forEach((v) => v.classList.remove('active'));
  document.getElementById(`view-${viewName}`).classList.add('active');
  document.querySelectorAll('.nav-item').forEach((b) => {
    b.classList.toggle('active', b.dataset.view === viewName);
  });
  refreshCurrentView();
}

function refreshCurrentView() {
  if (currentView === 'library') renderLibrary();
  else if (currentView === 'daily') renderDaily();
  else if (currentView === 'my') renderMyWorks();
}

bottomNav.addEventListener('click', (e) => {
  const btn = e.target.closest('.nav-item');
  if (btn) switchView(btn.dataset.view);
});

// Init
applyTheme();
syncSettingsUI();
syncSnow();
updateStreakUI();
renderLibrary();
loadVpsLibraryExtras().then((added) => {
  if (added && currentView === 'library') renderLibrary();
});
loadVpsDailyArtworks().then(() => {
  if (currentView === 'daily') renderDaily();
  else if (currentView === 'my') renderMyWorks();
});

window.addEventListener('pagehide', () => game.flushPersist());
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') game.flushPersist();
});
