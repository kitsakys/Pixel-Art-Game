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
import { getLibraryArtworks, LIBRARY_CATEGORIES, decodeRLE, ensureArtworkLoaded, loadVpsLibraryExtras } from './library.js?v=57';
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

function applyTheme() {
  document.body.classList.toggle('dark', Boolean(settings.darkMode));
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
    const soft = Math.round(70 + (lum / 255) * 165);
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
        data[ptr++] = 255;
        data[ptr++] = 255;
        data[ptr++] = 255;
        data[ptr++] = 255;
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

// --- DAILY VIEW ---
function renderDaily() {
  const now = new Date();
  const todayKey = formatDateKey(now);
  const todayArt = generateDailyArtwork(todayKey);
  const allProgress = loadAllProgress();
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
      <span class="daily-tag">Картинка дня • ${dayNum} ${monthGen} • ${escapeHtml(monthTheme)}</span>
      <h2>${escapeHtml(todayArt.title)}</h2>
      <p>Тема месяца: ${escapeHtml(monthTheme)}. Завершайте ежедневные картинки, чтобы получать новые бустеры!</p>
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

  for (let d = dayNum; d >= 1; d--) {
    const dateObj = new Date(now.getFullYear(), now.getMonth(), d);
    const key = formatDateKey(dateObj);
    const art = generateDailyArtwork(key);
    const prog = allProgress[art.id];

    const item = document.createElement('div');
    item.className = `daily-day-card ${d === dayNum ? 'today' : ''}`;

    const c = document.createElement('canvas');
    renderArtworkThumbnail(c, art, prog);
    item.appendChild(c);

    const label = document.createElement('span');
    label.className = 'daily-day-num';
    label.textContent = d === dayNum ? `Сегодня (${d})` : `${d} ${monthGen.slice(0, 3)}`;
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
  for (const key of Object.keys(allProgress)) {
    if (key.startsWith('daily-') && !siteMap.has(key) && hasStartedWork(allProgress[key])) {
      siteMap.set(key, generateDailyArtwork(key.replace('daily-', '')));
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
    const reward = grantDailyCompletionReward(game.art.id);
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

// --- SETTINGS MODAL ---
function syncSettingsUI() {
  document.getElementById('setting-sound').checked = settings.sound;
  document.getElementById('setting-haptics').checked = settings.haptics;
  document.getElementById('setting-drag-paint').checked = settings.dragPaint;
  document.getElementById('setting-highlight').checked = settings.highlightActive;
  document.getElementById('setting-auto-next').checked = settings.autoNext;
  document.getElementById('setting-dark-mode').checked = settings.darkMode;
  document.getElementById('setting-snow').checked = settings.winterSnow;
}

function bindSettingCheckbox(id, key) {
  document.getElementById(id).addEventListener('change', (e) => {
    settings[key] = e.target.checked;
    saveSettings(settings);
    applyTheme();
    syncSnow();
    game.setSettings(settings);
  });
}

bindSettingCheckbox('setting-sound', 'sound');
bindSettingCheckbox('setting-haptics', 'haptics');
bindSettingCheckbox('setting-drag-paint', 'dragPaint');
bindSettingCheckbox('setting-highlight', 'highlightActive');
bindSettingCheckbox('setting-auto-next', 'autoNext');
bindSettingCheckbox('setting-dark-mode', 'darkMode');
bindSettingCheckbox('setting-snow', 'winterSnow');

// --- SEASONAL WINTER SNOW OVERLAY ---
let snowRaf = null;
const snowflakes = Array.from({ length: 42 }, () => ({
  x: Math.random(),
  y: Math.random(),
  size: Math.random() > 0.65 ? 4 : 3,
  speed: 0.0007 + Math.random() * 0.0012,
  drift: (Math.random() - 0.5) * 0.0004,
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
    const tick = () => {
      if (!settings.winterSnow || !coloringScreen.classList.contains('hidden')) {
        snowRaf = null;
        return;
      }
      const w = window.innerWidth;
      const h = window.innerHeight;
      if (snowCanvas.width !== w || snowCanvas.height !== h) {
        snowCanvas.width = w;
        snowCanvas.height = h;
      }
      const ctx = snowCanvas.getContext('2d');
      ctx.clearRect(0, 0, w, h);
      ctx.fillStyle = settings.darkMode ? 'rgba(224, 242, 254, 0.45)' : 'rgba(148, 163, 184, 0.35)';
      for (const f of snowflakes) {
        f.y = (f.y + f.speed) % 1;
        f.x = (f.x + f.drift + 1) % 1;
        ctx.fillRect(Math.round(f.x * w), Math.round(f.y * h), f.size, f.size);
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

window.addEventListener('pagehide', () => game.flushPersist());
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') game.flushPersist();
});
