class SoundEngine {
  constructor() {
    this.ctx = null;
    this.masterOut = null;
    this._lastPopMs = 0;
    this._lastErrorMs = 0;
    this._lastColorDoneMs = 0;
  }

  _ensureCtx() {
    if (!this.ctx) {
      try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (AudioCtx) {
          this.ctx = new AudioCtx();
          const comp = this.ctx.createDynamicsCompressor();
          comp.threshold.setValueAtTime(-16, this.ctx.currentTime);
          comp.knee.setValueAtTime(12, this.ctx.currentTime);
          comp.ratio.setValueAtTime(8, this.ctx.currentTime);
          const master = this.ctx.createGain();
          master.gain.setValueAtTime(0.7, this.ctx.currentTime);
          comp.connect(master);
          master.connect(this.ctx.destination);
          this.masterOut = comp;
        }
      } catch {
        this.ctx = null;
        return null;
      }
    }
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume().catch(() => {});
    }
    return this.ctx;
  }

  playPop(enabled = true, pitchOffset = 0) {
    if (!enabled) return;
    const nowMs = performance.now();
    if (nowMs - this._lastPopMs < 55) return;
    this._lastPopMs = nowMs;

    const ctx = this._ensureCtx();
    if (!ctx || !this.masterOut) return;

    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();

    osc.type = 'sine';
    const baseFreq = 420 + (pitchOffset % 8) * 35;
    osc.frequency.setValueAtTime(baseFreq, now);
    osc.frequency.exponentialRampToValueAtTime(baseFreq * 1.45, now + 0.06);

    gain.gain.setValueAtTime(0.065, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.075);

    osc.connect(gain);
    gain.connect(this.masterOut);
    osc.start(now);
    osc.stop(now + 0.08);
  }

  playError(enabled = true) {
    if (!enabled) return;
    const nowMs = performance.now();
    if (nowMs - this._lastErrorMs < 140) return;
    this._lastErrorMs = nowMs;

    const ctx = this._ensureCtx();
    if (!ctx || !this.masterOut) return;

    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(170, now);
    osc.frequency.linearRampToValueAtTime(125, now + 0.09);

    gain.gain.setValueAtTime(0.06, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.1);

    osc.connect(gain);
    gain.connect(this.masterOut);
    osc.start(now);
    osc.stop(now + 0.11);
  }

  playColorDone(enabled = true) {
    if (!enabled) return;
    const nowMs = performance.now();
    if (nowMs - this._lastColorDoneMs < 180) return;
    this._lastColorDoneMs = nowMs;

    const ctx = this._ensureCtx();
    if (!ctx || !this.masterOut) return;

    const notes = [523.25, 659.25, 783.99];
    notes.forEach((freq, idx) => {
      const now = ctx.currentTime + idx * 0.055;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now);
      gain.gain.setValueAtTime(0.065, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
      osc.connect(gain);
      gain.connect(this.masterOut);
      osc.start(now);
      osc.stop(now + 0.17);
    });
  }

  playComplete(enabled = true) {
    if (!enabled) return;
    const ctx = this._ensureCtx();
    if (!ctx || !this.masterOut) return;

    const notes = [523.25, 659.25, 783.99, 1046.5];
    notes.forEach((freq, idx) => {
      const now = ctx.currentTime + idx * 0.09;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now);
      gain.gain.setValueAtTime(0.09, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.32);
      osc.connect(gain);
      gain.connect(this.masterOut);
      osc.start(now);
      osc.stop(now + 0.34);
    });
  }
}

export const soundEngine = new SoundEngine();

export function triggerHaptic(enabled, ms = 10) {
  if (enabled && typeof navigator !== 'undefined' && navigator.vibrate) {
    try {
      navigator.vibrate(ms);
    } catch {
      // Ignore unsupported environments
    }
  }
}
