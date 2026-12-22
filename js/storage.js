const STORAGE_KEYS = {
  SETTINGS: 'pop_pixel_settings_v1',
  PROGRESS: 'pop_pixel_progress_v1',
  CUSTOM_ARTS: 'pop_pixel_custom_arts_v1',
  BOOSTERS: 'pop_pixel_boosters_v1',
  DAILY_REWARDS: 'pop_pixel_daily_rewards_v1',
  ACHIEVEMENTS: 'pop_pixel_achievements_v1',
  MILESTONES: 'pop_pixel_milestones_v1',
  SEEN_NEW: 'pop_pixel_seen_new_v1',
  STREAK_DAYS: 'pop_pixel_streak_days_v1',
};

let _progressCache = null;
let _seenNewCache = null;

if (typeof window !== 'undefined') {
  window.addEventListener('storage', (e) => {
    if (e.key === STORAGE_KEYS.PROGRESS) _progressCache = null;
    if (e.key === STORAGE_KEYS.SEEN_NEW) _seenNewCache = null;
  });
}

function safeSetItem(key, value) {
  try {
    localStorage.setItem(key, value);
    return true;
  } catch (err) {
    if (key === STORAGE_KEYS.PROGRESS) {
      _progressCache = null;
      try {
        const parsed = JSON.parse(value);
        for (const k of Object.keys(parsed)) {
          if (parsed[k]?.completed && Array.isArray(parsed[k].history) && parsed[k].history.length > 0) {
            parsed[k].history = [];
          }
        }
        localStorage.setItem(key, JSON.stringify(parsed));
        _progressCache = parsed;
        return true;
      } catch {
        // Still over quota; fail gracefully without crashing painting
      }
    }
    console.warn('localStorage write failed:', key, err?.name || err);
    return false;
  }
}

const DEFAULT_SETTINGS = {
  sound: true,
  musicEnabled: false,
  musicTrack: 1,
  haptics: true,
  dragPaint: true,
  highlightActive: true,
  showGrid: false,
  autoNext: true,
  darkMode: false,
  accentHue: -1,
  winterSnow: true,
};

const DEFAULT_BOOSTERS = {
  hint: 5,
  wand: 5,
  bomb: 5,
};

export function loadSettings() {
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.SETTINGS);
    return raw ? { ...DEFAULT_SETTINGS, ...JSON.parse(raw) } : { ...DEFAULT_SETTINGS };
  } catch {
    return { ...DEFAULT_SETTINGS };
  }
}

export function saveSettings(settings) {
  safeSetItem(STORAGE_KEYS.SETTINGS, JSON.stringify(settings));
}

export function loadBoosters() {
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.BOOSTERS);
    return raw ? { ...DEFAULT_BOOSTERS, ...JSON.parse(raw) } : { ...DEFAULT_BOOSTERS };
  } catch {
    return { ...DEFAULT_BOOSTERS };
  }
}

export function saveBoosters(boosters) {
  safeSetItem(STORAGE_KEYS.BOOSTERS, JSON.stringify(boosters));
}

export function consumeBooster(type) {
  const b = loadBoosters();
  if ((b[type] ?? 0) <= 0) return false;
  b[type] = b[type] - 1;
  saveBoosters(b);
  return true;
}

export function grantDailyCompletionReward(artId) {
  let claimed = {};
  try {
    claimed = JSON.parse(localStorage.getItem(STORAGE_KEYS.DAILY_REWARDS) || '{}');
  } catch {
    claimed = {};
  }
  if (claimed[artId]) {
    return null; // Already rewarded for this daily picture
  }
  claimed[artId] = Date.now();
  safeSetItem(STORAGE_KEYS.DAILY_REWARDS, JSON.stringify(claimed));

  let milestones = {};
  try {
    milestones = JSON.parse(localStorage.getItem(STORAGE_KEYS.MILESTONES) || '{}');
  } catch {
    milestones = {};
  }

  const reward = { hint: 2, wand: 1, bomb: 1, milestone: null };
  const streak = getDailyStreak();
  if (streak >= 14 && !milestones.s14) {
    milestones.s14 = true;
    reward.hint += 3;
    reward.wand += 3;
    reward.bomb += 3;
    reward.milestone = 'Серия 14 дней! (+3 ко всем бустерам)';
  } else if (streak >= 7 && !milestones.s7) {
    milestones.s7 = true;
    reward.hint += 2;
    reward.wand += 2;
    reward.milestone = 'Серия 7 дней! (+2 Поиск, +2 Заливка)';
  } else if (streak >= 3 && !milestones.s3) {
    milestones.s3 = true;
    reward.bomb += 1;
    reward.milestone = 'Серия 3 дня! (+1 Бомба)';
  }
  safeSetItem(STORAGE_KEYS.MILESTONES, JSON.stringify(milestones));

  const b = loadBoosters();
  b.hint = (b.hint ?? 0) + reward.hint;
  b.wand = (b.wand ?? 0) + reward.wand;
  b.bomb = (b.bomb ?? 0) + reward.bomb;
  saveBoosters(b);
  return reward;
}

export function loadAllProgress() {
  if (_progressCache !== null) return _progressCache;
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.PROGRESS);
    _progressCache = raw ? JSON.parse(raw) : {};
    return _progressCache;
  } catch {
    _progressCache = {};
    return _progressCache;
  }
}

export function getArtProgress(artId) {
  const all = loadAllProgress();
  return all[artId] || null;
}

export function saveArtProgress(artId, data) {
  const all = loadAllProgress();
  all[artId] = {
    ...data,
    updatedAt: Date.now(),
  };
  safeSetItem(STORAGE_KEYS.PROGRESS, JSON.stringify(all));
}

export function loadCustomArts() {
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.CUSTOM_ARTS);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

export function saveCustomArt(art) {
  const list = loadCustomArts();
  const filtered = list.filter((item) => item.id !== art.id);
  filtered.unshift(art);
  safeSetItem(STORAGE_KEYS.CUSTOM_ARTS, JSON.stringify(filtered.slice(0, 30)));
}

export function deleteArtProgress(artId) {
  const all = loadAllProgress();
  delete all[artId];
  safeSetItem(STORAGE_KEYS.PROGRESS, JSON.stringify(all));
}

export function deleteCustomArt(artId) {
  const list = loadCustomArts().filter((item) => item.id !== artId);
  safeSetItem(STORAGE_KEYS.CUSTOM_ARTS, JSON.stringify(list));
  deleteArtProgress(artId);
}

export function clearCompletedProgress() {
  const all = loadAllProgress();
  let removed = 0;
  for (const key of Object.keys(all)) {
    if (all[key]?.completed) {
      delete all[key];
      removed++;
    }
  }
  safeSetItem(STORAGE_KEYS.PROGRESS, JSON.stringify(all));
  return removed;
}

export function loadUnlockedAchievements() {
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.ACHIEVEMENTS);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

export function saveUnlockedAchievements(unlockedMap) {
  safeSetItem(STORAGE_KEYS.ACHIEVEMENTS, JSON.stringify(unlockedMap));
}

export function loadStreakDays() {
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.STREAK_DAYS);
    const arr = raw ? JSON.parse(raw) : [];
    return Array.isArray(arr) ? arr : [];
  } catch {
    return [];
  }
}

export function recordDailyActivity(date = new Date()) {
  const key = formatDateKey(date);
  const days = loadStreakDays();
  if (!days.includes(key)) {
    days.push(key);
    if (days.length > 400) {
      days.splice(0, days.length - 400);
    }
    safeSetItem(STORAGE_KEYS.STREAK_DAYS, JSON.stringify(days));
  }
}

export function getDailyStreak() {
  const all = loadAllProgress();
  const activeDays = new Set(loadStreakDays());
  for (const k of Object.keys(all)) {
    if (k.startsWith('daily-') && all[k]?.completed) {
      activeDays.add(k.slice(6));
    }
  }

  const today = new Date();
  let streak = 0;

  for (let i = 0; i < 365; i++) {
    const d = new Date(today);
    d.setDate(today.getDate() - i);
    const dateKey = formatDateKey(d);
    if (activeDays.has(dateKey)) {
      streak++;
    } else if (i === 0) {
      continue;
    } else {
      break;
    }
  }
  return streak;
}

export function formatDateKey(date) {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

export function loadSeenNewArts() {
  if (_seenNewCache) return _seenNewCache;
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.SEEN_NEW);
    _seenNewCache = raw ? JSON.parse(raw) : {};
  } catch {
    _seenNewCache = {};
  }
  return _seenNewCache;
}

export function markArtSeen(artId) {
  if (!artId) return;
  const seen = loadSeenNewArts();
  if (seen[artId]) return;
  seen[artId] = true;
  safeSetItem(STORAGE_KEYS.SEEN_NEW, JSON.stringify(seen));
}
