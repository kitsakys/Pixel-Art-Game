import { soundEngine, triggerHaptic } from './audio.js?v=29';
import { getArtProgress, saveArtProgress, loadBoosters, consumeBooster } from './storage.js?v=29';

export class PixelColoringGame {
  constructor(canvas, callbacks) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.callbacks = callbacks;

    this.art = null;
    this.cols = 0;
    this.rows = 0;
    this.filled = [];
    this.history = [];
    this.selectedColor = 0;
    this.activeTool = null; // null | 'wand' | 'bomb'
    this.settings = {};

    // Camera state
    this.scale = 1;
    this.offsetX = 0;
    this.offsetY = 0;
    this.baseCellSize = 28;

    // Interaction state
    this.isPainting = false;
    this.isPanning = false;
    this.lastPointer = { x: 0, y: 0 };
    this.pointers = new Map();
    this.lastPinchDist = null;
    this.lastPaintedCell = null;
    this.touchPending = null;
    this.holdTimer = null;
    this.pulseCell = null;
    this.pulseUntil = 0;
    this.rafId = null;
    this.persistTimer = null;
    this.pendingAutoNext = false;
    this._overviewCanvas = document.createElement('canvas');
    this._overviewDirty = true;
    this._glyphCache = new Map();
    this._glyphDpr = 0;

    this._bindEvents();
  }

  setSettings(settings) {
    this.settings = settings;
    this._overviewDirty = true;
    this.requestRender();
  }

  loadArtwork(art) {
    this.art = art;
    this.cols = art.cols || art.size;
    this.rows = art.rows || art.size;

    const saved = getArtProgress(art.id);
    if (
      saved &&
      Array.isArray(saved.filled) &&
      saved.filled.length === this.rows &&
      saved.filled[0]?.length === this.cols
    ) {
      this.filled = saved.filled.map((row) => [...row]);
      this.history = Array.isArray(saved.history) ? [...saved.history] : [];
    } else {
      this.filled = Array.from({ length: this.rows }, (_, r) =>
        Array.from({ length: this.cols }, (__, c) => this.art.grid[r][c] === -1)
      );
      this.history = [];
    }

    this.activeTool = null;
    this.selectedColor = this._findFirstUncompletedColor() ?? 0;
    this._overviewDirty = true;
    this.resetCamera();
    this.callbacks.onPaletteSync?.();
    this.callbacks.onBoostersSync?.();
    this.callbacks.onToolChange?.(null);
    this._emitProgress(false);
    this.requestRender();
  }

  resetProgress() {
    if (!this.art) return;
    this.filled = Array.from({ length: this.rows }, (_, r) =>
      Array.from({ length: this.cols }, (__, c) => this.art.grid[r][c] === -1)
    );
    this.history = [];
    this.activeTool = null;
    this.selectedColor = 0;
    this._overviewDirty = true;
    this._persist();
    this.callbacks.onPaletteSync?.();
    this.callbacks.onToolChange?.(null);
    this._emitProgress(false);
    this.requestRender();
  }

  resetCamera() {
    if (!this.art) return;
    const rect = this.canvas.getBoundingClientRect();
    const w = rect.width || 600;
    const h = rect.height || 500;
    const gridW = this.cols * this.baseCellSize;
    const gridH = this.rows * this.baseCellSize;
    const fitScale = Math.min((w * 0.86) / gridW, (h * 0.86) / gridH);
    this.scale = Math.max(0.035, Math.min(2.4, fitScale));
    this.offsetX = (w - gridW * this.scale) / 2;
    this.offsetY = (h - gridH * this.scale) / 2;
    this.requestRender();
  }

  zoomBy(factor, cx = null, cy = null) {
    const rect = this.canvas.getBoundingClientRect();
    const pivotX = cx ?? rect.width / 2;
    const pivotY = cy ?? rect.height / 2;

    const newScale = Math.max(0.035, Math.min(8, this.scale * factor));
    const ratio = newScale / this.scale;
    this.offsetX = pivotX - (pivotX - this.offsetX) * ratio;
    this.offsetY = pivotY - (pivotY - this.offsetY) * ratio;
    this.scale = newScale;
    this.requestRender();
  }

  selectColor(idx) {
    this.selectedColor = idx;
    this._overviewDirty = true;
    this.requestRender();
  }

  setTool(tool) {
    if (tool) {
      const boosters = loadBoosters();
      if ((boosters[tool] ?? 0) <= 0) {
        this.callbacks.onBoosterEmpty?.(tool);
        return;
      }
    }
    this.activeTool = this.activeTool === tool ? null : tool;
    this.callbacks.onToolChange?.(this.activeTool);
  }

  useHint() {
    if (!this.art) return;
    const boosters = loadBoosters();
    if ((boosters.hint ?? 0) <= 0) {
      this.callbacks.onBoosterEmpty?.('hint');
      return;
    }

    let targetColor = this.selectedColor;
    if (this.isColorCompleted(targetColor)) {
      const next = this._findFirstUncompletedColor();
      if (next === null) return;
      targetColor = next;
      this.selectedColor = next;
      this.callbacks.onPaletteSync?.();
    }

    for (let r = 0; r < this.rows; r++) {
      for (let c = 0; c < this.cols; c++) {
        if (!this.filled[r][c] && this.art.grid[r][c] === targetColor) {
          if (!consumeBooster('hint')) return;
          this.callbacks.onBoostersSync?.();
          this._focusCell(r, c);
          this.pulseCell = { r, c };
          this.pulseUntil = performance.now() + 1800;
          this.requestRender();
          soundEngine.playPop(this.settings.sound, 4);
          return;
        }
      }
    }
  }

  _focusCell(r, c) {
    const rect = this.canvas.getBoundingClientRect();
    const minZoom = 1.6;
    if (this.scale < minZoom) {
      this.scale = minZoom;
    }
    const cellPx = this.baseCellSize * this.scale;
    this.offsetX = rect.width / 2 - (c + 0.5) * cellPx;
    this.offsetY = rect.height / 2 - (r + 0.5) * cellPx;
  }

  isColorCompleted(colorIdx) {
    if (!this.art) return false;
    for (let r = 0; r < this.rows; r++) {
      for (let c = 0; c < this.cols; c++) {
        if (this.art.grid[r][c] === colorIdx && !this.filled[r][c]) {
          return false;
        }
      }
    }
    return true;
  }

  _findFirstUncompletedColor() {
    if (!this.art) return null;
    for (let i = 0; i < this.art.palette.length; i++) {
      if (!this.isColorCompleted(i)) return i;
    }
    return null;
  }

  _screenToCell(clientX, clientY) {
    if (!this.art) return null;
    const rect = this.canvas.getBoundingClientRect();
    const x = clientX - rect.left;
    const y = clientY - rect.top;
    const cellPx = this.baseCellSize * this.scale;
    const c = Math.floor((x - this.offsetX) / cellPx);
    const r = Math.floor((y - this.offsetY) / cellPx);
    if (r < 0 || c < 0 || r >= this.rows || c >= this.cols) return null;
    return { r, c };
  }

  _fillSingleCell(r, c, isTap = false) {
    if (!this.art) return false;
    const targetColor = this.art.grid[r][c];

    if (!this.filled[r][c] && targetColor !== this.selectedColor) {
      if (isTap) {
        soundEngine.playError(this.settings.sound);
      }
      return false;
    }

    if (this.filled[r][c] && targetColor !== this.selectedColor && targetColor !== -1) {
      return false;
    }

    // Smart 2x2 matching brush: fills matching selectedColor cells in 2x2 around cursor
    let filledCount = 0;
    for (let dr = 0; dr <= 1; dr++) {
      for (let dc = 0; dc <= 1; dc++) {
        const nr = r + dr;
        const nc = c + dc;
        if (
          nr >= 0 &&
          nr < this.rows &&
          nc >= 0 &&
          nc < this.cols &&
          !this.filled[nr][nc] &&
          this.art.grid[nr][nc] === this.selectedColor
        ) {
          this.filled[nr][nc] = true;
          this.history.push([nr, nc]);
          filledCount++;
        }
      }
    }

    if (filledCount > 0) {
      soundEngine.playPop(this.settings.sound, this.history.length);
      triggerHaptic(this.settings.haptics, 8);
      this._afterCellsFilled();
      return true;
    }
    return false;
  }

  _applyWand(startR, startC) {
    if (!this.art) return;
    const targetColor = this.art.grid[startR][startC];
    if (targetColor === -1 || this.filled[startR][startC]) {
      this.activeTool = null;
      this.callbacks.onToolChange?.(null);
      return;
    }
    if (!consumeBooster('wand')) {
      this.activeTool = null;
      this.callbacks.onToolChange?.(null);
      this.callbacks.onBoosterEmpty?.('wand');
      return;
    }

    // 8-directional flood-fill across all uncolored cells of the same color region
    const queue = [[startR, startC]];
    const visited = new Set([`${startR},${startC}`]);
    let count = 0;
    let head = 0;

    while (head < queue.length && count < 50000) {
      const [r, c] = queue[head++];
      if (this.art.grid[r][c] !== targetColor || this.filled[r][c]) continue;
      this.filled[r][c] = true;
      this.history.push([r, c]);
      count++;

      for (let dr = -1; dr <= 1; dr++) {
        for (let dc = -1; dc <= 1; dc++) {
          if (dr === 0 && dc === 0) continue;
          const nr = r + dr;
          const nc = c + dc;
          if (nr >= 0 && nr < this.rows && nc >= 0 && nc < this.cols) {
            const key = `${nr},${nc}`;
            if (
              !visited.has(key) &&
              !this.filled[nr][nc] &&
              this.art.grid[nr][nc] === targetColor
            ) {
              visited.add(key);
              queue.push([nr, nc]);
            }
          }
        }
      }
    }

    this.callbacks.onBoostersSync?.();
    if (count > 0) {
      soundEngine.playColorDone(this.settings.sound);
      triggerHaptic(this.settings.haptics, 20);
      this._afterCellsFilled(true);
    }
    this.activeTool = null;
    this.callbacks.onToolChange?.(null);
  }

  _applyBomb(centerR, centerC) {
    if (!this.art) return;

    // Collect target cells in 9x9 circular radius (radius 4.5) before consuming booster
    const targets = [];
    const radius = 4;
    for (let r = Math.max(0, centerR - radius); r <= Math.min(this.rows - 1, centerR + radius); r++) {
      for (let c = Math.max(0, centerC - radius); c <= Math.min(this.cols - 1, centerC + radius); c++) {
        if ((r - centerR) * (r - centerR) + (c - centerC) * (c - centerC) <= 20.5) {
          if (!this.filled[r][c] && this.art.grid[r][c] !== -1) {
            targets.push([r, c]);
          }
        }
      }
    }

    if (targets.length === 0) {
      this.activeTool = null;
      this.callbacks.onToolChange?.(null);
      return;
    }

    if (!consumeBooster('bomb')) {
      this.activeTool = null;
      this.callbacks.onToolChange?.(null);
      this.callbacks.onBoosterEmpty?.('bomb');
      return;
    }

    for (const [r, c] of targets) {
      this.filled[r][c] = true;
      this.history.push([r, c]);
    }

    this.callbacks.onBoostersSync?.();
    soundEngine.playColorDone(this.settings.sound);
    triggerHaptic(this.settings.haptics, 25);
    this._afterCellsFilled(true);
    this.activeTool = null;
    this.callbacks.onToolChange?.(null);
  }

  _fillLine(r0, c0, r1, c1) {
    let dr = Math.abs(r1 - r0);
    let dc = Math.abs(c1 - c0);
    const sr = r0 < r1 ? 1 : -1;
    const sc = c0 < c1 ? 1 : -1;
    let err = dr - dc;
    let r = r0;
    let c = c0;
    let steps = 0;
    while (steps++ < 256) {
      this._fillSingleCell(r, c, false);
      if (r === r1 && c === c1) break;
      const e2 = 2 * err;
      if (e2 > -dc) {
        err -= dc;
        r += sr;
      }
      if (e2 < dr) {
        err += dr;
        c += sc;
      }
    }
  }

  _afterCellsFilled(skipColorDoneSound = false) {
    if (this.isColorCompleted(this.selectedColor)) {
      if (!skipColorDoneSound) {
        soundEngine.playColorDone(this.settings.sound);
      }
      if (this.settings.autoNext) {
        if (this.isPainting) {
          this.pendingAutoNext = true;
        } else {
          const next = this._findFirstUncompletedColor();
          if (next !== null) {
            this.selectedColor = next;
          }
        }
      }
    }

    const { total, done } = this._getCounts();
    if (total > 0 && done === total) {
      this.flushPersist();
    } else if (!this.isPainting) {
      this._schedulePersist();
    }
    this.callbacks.onPaletteSync?.();
    this._overviewDirty = true;
    this._emitProgress(true);
    this.requestRender();
  }

  _schedulePersist() {
    if (this.persistTimer) return;
    this.persistTimer = setTimeout(() => {
      this.persistTimer = null;
      if (!this.isPainting) {
        this._persist();
      }
    }, 900);
  }

  flushPersist() {
    if (this.persistTimer) {
      clearTimeout(this.persistTimer);
      this.persistTimer = null;
    }
    this._persist();
  }

  _persist() {
    if (!this.art) return;
    const { total, done } = this._getCounts();
    saveArtProgress(this.art.id, {
      filled: this.filled,
      history: this.history,
      completed: done === total && total > 0,
    });
  }

  _getCounts() {
    if (!this.art) return { total: 0, done: 0 };
    let total = 0;
    let done = 0;
    for (let r = 0; r < this.rows; r++) {
      for (let c = 0; c < this.cols; c++) {
        if (this.art.grid[r][c] === -1) continue;
        total++;
        if (this.filled[r][c]) done++;
      }
    }
    return { total, done };
  }

  _emitProgress(canComplete) {
    const { total, done } = this._getCounts();
    const percent = total > 0 ? Math.round((done / total) * 100) : 0;
    const completed = total > 0 && done === total;
    this.callbacks.onProgress?.(percent, completed && canComplete);
    if (completed && canComplete) {
      soundEngine.playComplete(this.settings.sound);
      triggerHaptic(this.settings.haptics, 40);
    }
  }

  _bindEvents() {
    this.canvas.addEventListener('contextmenu', (e) => e.preventDefault());

    this.canvas.addEventListener('wheel', (e) => {
      e.preventDefault();
      const rect = this.canvas.getBoundingClientRect();
      const factor = e.deltaY < 0 ? 1.14 : 0.88;
      this.zoomBy(factor, e.clientX - rect.left, e.clientY - rect.top);
    }, { passive: false });

    const clearHoldTimer = () => {
      if (this.holdTimer) {
        clearTimeout(this.holdTimer);
        this.holdTimer = null;
      }
    };

    this.canvas.addEventListener('pointerdown', (e) => {
      try {
        this.canvas.setPointerCapture(e.pointerId);
      } catch {
        // Ignore if pointer capture is unsupported or pointer already ended
      }
      this.pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });

      if (this.pointers.size === 2) {
        clearHoldTimer();
        this.touchPending = null;
        this.isPainting = false;
        this.lastPaintedCell = null;
        this.isPanning = true;
        this.lastPinchDist = this._getPinchDist();
        const pts = Array.from(this.pointers.values());
        this.lastPinchMid = { x: (pts[0].x + pts[1].x) / 2, y: (pts[0].y + pts[1].y) / 2 };
        return;
      }

      if (e.button === 1 || e.button === 2 || e.shiftKey) {
        this.isPanning = true;
        this.lastPointer = { x: e.clientX, y: e.clientY };
        return;
      }

      const cell = this._screenToCell(e.clientX, e.clientY);
      if (this.activeTool === 'wand' && cell) {
        this._applyWand(cell.r, cell.c);
        return;
      }
      if (this.activeTool === 'bomb' && cell) {
        this._applyBomb(cell.r, cell.c);
        return;
      }

      // Touch state machine:
      // - Swipe (>18px before 180ms) => 1-finger Pan
      // - Short tap (<=18px, <180ms) => Paint tapped cell
      // - Hold 180ms (within 18px thumb-landing tolerance) => Lock into continuous Paint mode
      if (e.pointerType === 'touch' || e.pointerType === 'pen') {
        if (e.isPrimary && this.pointers.size > 1) {
          // Recover cleanly if a previous touch lost its pointerup/cancel
          this.pointers.clear();
          this.pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
        }
        if (!cell) {
          this.isPanning = true;
          this.lastPointer = { x: e.clientX, y: e.clientY };
          return;
        }
        this.touchPending = { pointerId: e.pointerId, x: e.clientX, y: e.clientY, cell };
        this.lastPointer = { x: e.clientX, y: e.clientY };
        clearHoldTimer();
        this.holdTimer = setTimeout(() => {
          this.holdTimer = null;
          if (!this.touchPending || this.pointers.size !== 1) return;
          const pending = this.touchPending;
          this.touchPending = null;
          this.isPanning = false;
          this.isPainting = true;
          this.lastPaintedCell = pending.cell;
          triggerHaptic(this.settings.haptics, 20);
          this.pulseCell = pending.cell;
          this.pulseUntil = performance.now() + 340;
          this._fillSingleCell(pending.cell.r, pending.cell.c, true);
          this.requestRender();
        }, 180);
        return;
      }

      if (cell) {
        this.isPainting = true;
        this.lastPaintedCell = cell;
        this._fillSingleCell(cell.r, cell.c, true);
      } else {
        this.isPanning = true;
        this.lastPointer = { x: e.clientX, y: e.clientY };
      }
    });

    this.canvas.addEventListener('pointermove', (e) => {
      if (this.pointers.has(e.pointerId)) {
        this.pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      }

      if (this.pointers.size === 2) {
        const dist = this._getPinchDist();
        const pts = Array.from(this.pointers.values());
        const midX = (pts[0].x + pts[1].x) / 2;
        const midY = (pts[0].y + pts[1].y) / 2;
        if (this.lastPinchMid) {
          this.offsetX += midX - this.lastPinchMid.x;
          this.offsetY += midY - this.lastPinchMid.y;
        }
        this.lastPinchMid = { x: midX, y: midY };
        if (this.lastPinchDist && dist) {
          const factor = dist / this.lastPinchDist;
          const rect = this.canvas.getBoundingClientRect();
          this.zoomBy(factor, midX - rect.left, midY - rect.top);
        } else {
          this.requestRender();
        }
        this.lastPinchDist = dist;
        return;
      }

      if (this.touchPending && e.pointerId === this.touchPending.pointerId) {
        const dx = e.clientX - this.touchPending.x;
        const dy = e.clientY - this.touchPending.y;
        // 18 CSS px slop so natural thumb landing/jitter while holding does not cancel hold-to-paint
        if (dx * dx + dy * dy > 324) {
          clearHoldTimer();
          this.lastPointer = { x: this.touchPending.x, y: this.touchPending.y };
          this.touchPending = null;
          this.isPanning = true;
        } else {
          return;
        }
      }

      if (this.isPanning) {
        const dx = e.clientX - this.lastPointer.x;
        const dy = e.clientY - this.lastPointer.y;
        this.offsetX += dx;
        this.offsetY += dy;
        this.lastPointer = { x: e.clientX, y: e.clientY };
        this.requestRender();
        return;
      }

      if (this.isPainting && this.settings.dragPaint) {
        const cell = this._screenToCell(e.clientX, e.clientY);
        if (cell) {
          if (this.lastPaintedCell && (this.lastPaintedCell.r !== cell.r || this.lastPaintedCell.c !== cell.c)) {
            this._fillLine(this.lastPaintedCell.r, this.lastPaintedCell.c, cell.r, cell.c);
          } else {
            this._fillSingleCell(cell.r, cell.c, false);
          }
          this.lastPaintedCell = cell;
        }
      }
    });

    const endPointer = (e) => {
      try {
        this.canvas.releasePointerCapture?.(e.pointerId);
      } catch {
        // Ignore if already released
      }
      if (this.touchPending && e.pointerId === this.touchPending.pointerId) {
        clearHoldTimer();
        const pending = this.touchPending;
        this.touchPending = null;
        if (e.type === 'pointerup' && pending.cell) {
          this._fillSingleCell(pending.cell.r, pending.cell.c, true);
        }
      }
      this.pointers.delete(e.pointerId);
      if (this.pointers.size < 2) {
        this.lastPinchDist = null;
        this.lastPinchMid = null;
      }
      if (this.pointers.size === 1 && this.isPanning) {
        const remaining = Array.from(this.pointers.values())[0];
        this.lastPointer = { x: remaining.x, y: remaining.y };
      }
      if (this.pointers.size === 0) {
        clearHoldTimer();
        this.touchPending = null;
        this.isPainting = false;
        this.isPanning = false;
        this.lastPaintedCell = null;
        if (this.pendingAutoNext) {
          this.pendingAutoNext = false;
          const next = this._findFirstUncompletedColor();
          if (next !== null) {
            this.selectedColor = next;
            this.callbacks.onPaletteSync?.();
            this.requestRender();
          }
        }
        this.flushPersist();
      }
    };

    this.canvas.addEventListener('pointerup', endPointer);
    this.canvas.addEventListener('pointercancel', endPointer);
    this.canvas.addEventListener('lostpointercapture', endPointer);
    window.addEventListener('resize', () => this.requestRender());
  }

  _getPinchDist() {
    const pts = Array.from(this.pointers.values());
    if (pts.length < 2) return null;
    return Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
  }

  requestRender() {
    if (this.rafId) return;
    this.rafId = requestAnimationFrame(() => {
      this.rafId = null;
      this.render();
    });
  }

  _getNumberGlyph(num, isTarget, fontSize, dpr) {
    if (this._glyphDpr !== dpr) {
      this._glyphCache.clear();
      this._glyphDpr = dpr;
    }
    const key = `${num}|${isTarget ? 1 : 0}|${fontSize}`;
    let entry = this._glyphCache.get(key);
    if (entry) return entry;

    const w = Math.ceil(fontSize * 1.7);
    const h = Math.ceil(fontSize * 1.35);
    const c = document.createElement('canvas');
    c.width = Math.ceil(w * dpr);
    c.height = Math.ceil(h * dpr);
    const gctx = c.getContext('2d');
    gctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    gctx.font = `700 ${fontSize}px system-ui, sans-serif`;
    gctx.textAlign = 'center';
    gctx.textBaseline = 'middle';
    gctx.fillStyle = isTarget ? '#111827' : '#64748b';
    gctx.fillText(String(num), w * 0.5, h * 0.5 + 0.5);

    entry = { canvas: c, w, h };
    this._glyphCache.set(key, entry);
    return entry;
  }

  render() {
    if (!this.art) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = this.canvas.getBoundingClientRect();
    const w = rect.width;
    const h = rect.height;

    const targetW = Math.floor(w * dpr);
    const targetH = Math.floor(h * dpr);
    if (this.canvas.width !== targetW || this.canvas.height !== targetH) {
      this.canvas.width = targetW;
      this.canvas.height = targetH;
    }

    const ctx = this.ctx;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const cellPx = this.baseCellSize * this.scale;
    const boardW = this.cols * cellPx;
    const boardH = this.rows * cellPx;

    ctx.fillStyle = '#ffffff';
    ctx.fillRect(this.offsetX, this.offsetY, boardW, boardH);
    ctx.strokeStyle = '#e2e8f0';
    ctx.lineWidth = 1;
    ctx.strokeRect(this.offsetX, this.offsetY, boardW, boardH);

    const showNumbers = cellPx >= 11.7;
    const showGrid = this.settings.showGrid && cellPx >= 8;
    const highlightActive = this.settings.highlightActive;

    if (cellPx < 6) {
      if (this._overviewDirty || this._overviewCanvas.width !== this.cols || this._overviewCanvas.height !== this.rows) {
        this._overviewCanvas.width = this.cols;
        this._overviewCanvas.height = this.rows;
        const octx = this._overviewCanvas.getContext('2d');
        const imgData = octx.createImageData(this.cols, this.rows);
        const data = imgData.data;
        const palRgb = this.art.palette.map((hx) => {
          const clean = hx.replace('#', '');
          const n = parseInt(clean, 16);
          return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
        });
        let p = 0;
        for (let r = 0; r < this.rows; r++) {
          const gRow = this.art.grid[r];
          const fRow = this.filled[r];
          for (let c = 0; c < this.cols; c++) {
            const colorIdx = gRow[c];
            if (colorIdx === -1) {
              data[p++] = 255; data[p++] = 255; data[p++] = 255; data[p++] = 255;
            } else if (fRow[c]) {
              const rgb = palRgb[colorIdx];
              data[p++] = rgb[0]; data[p++] = rgb[1]; data[p++] = rgb[2]; data[p++] = 255;
            } else if (highlightActive && colorIdx === this.selectedColor) {
              data[p++] = 154; data[p++] = 163; data[p++] = 178; data[p++] = 255;
            } else {
              data[p++] = 248; data[p++] = 250; data[p++] = 252; data[p++] = 255;
            }
          }
        }
        octx.putImageData(imgData, 0, 0);
        this._overviewDirty = false;
      }
      ctx.save();
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(this._overviewCanvas, this.offsetX, this.offsetY, boardW, boardH);
      ctx.restore();
    } else {
      const rStart = Math.max(0, Math.floor(-this.offsetY / cellPx));
      const rEnd = Math.min(this.rows - 1, Math.ceil((h - this.offsetY) / cellPx));
      const cStart = Math.max(0, Math.floor(-this.offsetX / cellPx));
      const cEnd = Math.min(this.cols - 1, Math.ceil((w - this.offsetX) / cellPx));
      const cellDrawSize = cellPx + 0.5;
      const palette = this.art.palette;
      const grid = this.art.grid;
      const filled = this.filled;
      const selectedColor = this.selectedColor;

      // Pass 1: Cell fills (skip -1 background cells, minimize fillStyle changes)
      let lastFillStyle = null;
      for (let r = rStart; r <= rEnd; r++) {
        const y = this.offsetY + r * cellPx;
        const gRow = grid[r];
        const fRow = filled[r];
        for (let c = cStart; c <= cEnd; c++) {
          const colorIdx = gRow[c];
          if (colorIdx === -1) continue;

          const fillColor = fRow[c]
            ? palette[colorIdx]
            : (highlightActive && colorIdx === selectedColor ? '#9aa3b2' : '#f8fafc');

          if (fillColor !== lastFillStyle) {
            ctx.fillStyle = fillColor;
            lastFillStyle = fillColor;
          }
          ctx.fillRect(this.offsetX + c * cellPx, y, cellDrawSize, cellDrawSize);
        }
      }

      // Pass 2: Batched grid lines in a single beginPath() + stroke()
      if (showGrid && rStart <= rEnd && cStart <= cEnd) {
        const xLeft = this.offsetX + cStart * cellPx;
        const xRight = this.offsetX + (cEnd + 1) * cellPx;
        const yTop = this.offsetY + rStart * cellPx;
        const yBot = this.offsetY + (rEnd + 1) * cellPx;

        ctx.strokeStyle = 'rgba(148,163,184,0.32)';
        ctx.lineWidth = 0.75;
        ctx.beginPath();
        for (let c = cStart; c <= cEnd + 1; c++) {
          const x = this.offsetX + c * cellPx;
          ctx.moveTo(x, yTop);
          ctx.lineTo(x, yBot);
        }
        for (let r = rStart; r <= rEnd + 1; r++) {
          const y = this.offsetY + r * cellPx;
          ctx.moveTo(xLeft, y);
          ctx.lineTo(xRight, y);
        }
        ctx.stroke();
      }

      // Pass 3: Cached number glyphs via drawImage
      if (showNumbers) {
        const fontSize = Math.max(8, Math.min(18, Math.floor(cellPx * 0.48)));
        for (let r = rStart; r <= rEnd; r++) {
          const y = this.offsetY + r * cellPx;
          const gRow = grid[r];
          const fRow = filled[r];
          for (let c = cStart; c <= cEnd; c++) {
            const colorIdx = gRow[c];
            if (colorIdx === -1 || fRow[c]) continue;
            const isTarget = highlightActive && colorIdx === selectedColor;
            const glyph = this._getNumberGlyph(colorIdx + 1, isTarget, fontSize, dpr);
            ctx.drawImage(
              glyph.canvas,
              this.offsetX + c * cellPx + (cellPx - glyph.w) * 0.5,
              y + (cellPx - glyph.h) * 0.5,
              glyph.w,
              glyph.h
            );
          }
        }
      }
    }

    if (this.pulseCell && performance.now() < this.pulseUntil) {
      const { r, c } = this.pulseCell;
      const px = this.offsetX + (c + 0.5) * cellPx;
      const py = this.offsetY + (r + 0.5) * cellPx;
      const t = (performance.now() % 600) / 600;
      ctx.save();
      ctx.strokeStyle = '#ef4444';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(px, py, cellPx * (0.6 + t * 0.45), 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
      this.requestRender();
    }
  }
}
