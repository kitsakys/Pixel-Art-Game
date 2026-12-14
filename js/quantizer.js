function rgbToHex(r, g, b) {
  return (
    '#' +
    [r, g, b]
      .map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0'))
      .join('')
  );
}

function colorDistSq(a, b) {
  const dr = a[0] - b[0];
  const dg = a[1] - b[1];
  const db = a[2] - b[2];
  return dr * dr * 0.299 + dg * dg * 0.587 + db * db * 0.114;
}

function quantizeKMeans(pixels, k, iterations = 10) {
  if (pixels.length === 0) return { paletteRgb: [[255, 255, 255]], labels: [] };

  const indexed = pixels.map((p, i) => ({
    p,
    i,
    lum: p[0] * 0.299 + p[1] * 0.587 + p[2] * 0.114,
  }));
  indexed.sort((a, b) => a.lum - b.lum);

  const actualK = Math.min(k, pixels.length);
  const centroids = [];
  for (let c = 0; c < actualK; c++) {
    const idx = Math.floor(((c + 0.5) / actualK) * indexed.length);
    centroids.push([...indexed[idx].p]);
  }

  const labels = new Array(pixels.length).fill(0);

  for (let iter = 0; iter < iterations; iter++) {
    const sums = Array.from({ length: actualK }, () => [0, 0, 0, 0]);

    for (let i = 0; i < pixels.length; i++) {
      const px = pixels[i];
      let best = 0;
      let bestDist = Infinity;
      for (let c = 0; c < actualK; c++) {
        const d = colorDistSq(px, centroids[c]);
        if (d < bestDist) {
          bestDist = d;
          best = c;
        }
      }
      labels[i] = best;
      sums[best][0] += px[0];
      sums[best][1] += px[1];
      sums[best][2] += px[2];
      sums[best][3] += 1;
    }

    for (let c = 0; c < actualK; c++) {
      if (sums[c][3] > 0) {
        centroids[c] = [
          sums[c][0] / sums[c][3],
          sums[c][1] / sums[c][3],
          sums[c][2] / sums[c][3],
        ];
      }
    }
  }

  return { paletteRgb: centroids, labels };
}

function adjustPixel(r, g, b, brightness, contrast, saturation) {
  // Brightness (-50..50)
  r += brightness * 2.55;
  g += brightness * 2.55;
  b += brightness * 2.55;

  // Contrast (-50..50)
  const cf = (259 * (contrast * 2.55 + 255)) / (255 * (259 - contrast * 2.55));
  r = cf * (r - 128) + 128;
  g = cf * (g - 128) + 128;
  b = cf * (b - 128) + 128;

  // Saturation (-50..50)
  const sf = 1 + saturation / 50;
  const lum = 0.299 * r + 0.587 * g + 0.114 * b;
  r = lum + (r - lum) * sf;
  g = lum + (g - lum) * sf;
  b = lum + (b - lum) * sf;

  return [
    Math.max(0, Math.min(255, r)),
    Math.max(0, Math.min(255, g)),
    Math.max(0, Math.min(255, b)),
  ];
}

export function imageToPixelArt(img, options = {}) {
  const maxSideTarget = options.size || 32;
  let colorCount = options.colorCount || 14;
  const preset = options.preset || 'detailed';
  const keepAspect = Boolean(options.keepAspect);
  const brightness = Number(options.brightness || 0);
  const contrast = Number(options.contrast || 0);
  const saturation = Number(options.saturation || 0);
  const dither = Boolean(options.dither);

  if (preset === 'simple') {
    colorCount = Math.max(5, Math.min(colorCount, 10));
  }

  const natW = img.naturalWidth || img.width || maxSideTarget;
  const natH = img.naturalHeight || img.height || maxSideTarget;

  let cols = maxSideTarget;
  let rows = maxSideTarget;
  if (keepAspect && natW !== natH) {
    if (natW > natH) {
      cols = maxSideTarget;
      rows = Math.max(12, Math.round((natH / natW) * maxSideTarget));
    } else {
      rows = maxSideTarget;
      cols = Math.max(12, Math.round((natW / natH) * maxSideTarget));
    }
  }

  const offscreen = document.createElement('canvas');
  offscreen.width = cols;
  offscreen.height = rows;
  const ctx = offscreen.getContext('2d', { willReadFrequently: true });
  ctx.imageSmoothingEnabled = preset !== 'simple';

  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, cols, rows);

  if (keepAspect) {
    ctx.drawImage(img, 0, 0, natW, natH, 0, 0, cols, rows);
  } else {
    const minSide = Math.min(natW, natH);
    const sx = (natW - minSide) / 2;
    const sy = (natH - minSide) / 2;
    ctx.drawImage(img, sx, sy, minSide, minSide, 0, 0, cols, rows);
  }

  const imgData = ctx.getImageData(0, 0, cols, rows).data;
  const pixels = [];
  const rawRgb = [];
  for (let i = 0; i < imgData.length; i += 4) {
    rawRgb.push([imgData[i], imgData[i + 1], imgData[i + 2]]);
    const extraC = preset === 'simple' ? contrast + 14 : contrast;
    pixels.push(adjustPixel(imgData[i], imgData[i + 1], imgData[i + 2], brightness, extraC, saturation));
  }

  // Optional outer white background removal (-1 via border flood-fill)
  const bgMask = new Uint8Array(cols * rows);
  if (options.removeWhiteBg) {
    const isNearWhite = (idx) => {
      const [r, g, b] = rawRgb[idx];
      return r > 236 && g > 236 && b > 236;
    };
    const stack = [];
    for (let r = 0; r < rows; r++) {
      for (const c of [0, cols - 1]) {
        const idx = r * cols + c;
        if (isNearWhite(idx)) stack.push(idx);
      }
    }
    for (let c = 0; c < cols; c++) {
      for (const r of [0, rows - 1]) {
        const idx = r * cols + c;
        if (isNearWhite(idx)) stack.push(idx);
      }
    }
    while (stack.length > 0) {
      const idx = stack.pop();
      if (bgMask[idx] || !isNearWhite(idx)) continue;
      bgMask[idx] = 1;
      const r = Math.floor(idx / cols);
      const c = idx % cols;
      if (r > 0) stack.push((r - 1) * cols + c);
      if (r < rows - 1) stack.push((r + 1) * cols + c);
      if (c > 0) stack.push(r * cols + (c - 1));
      if (c < cols - 1) stack.push(r * cols + (c + 1));
    }
  }

  const fgPixels = [];
  for (let i = 0; i < pixels.length; i++) {
    if (!bgMask[i]) fgPixels.push(pixels[i]);
  }
  const { paletteRgb } = quantizeKMeans(fgPixels.length ? fgPixels : pixels, colorCount, 12);

  // Map every foreground pixel to nearest palette centroid (+ optional Floyd-Steinberg dithering)
  let finalIndices = new Array(pixels.length).fill(-1);
  if (dither) {
    const buf = pixels.map((p) => [...p]);
    for (let y = 0; y < rows; y++) {
      for (let x = 0; x < cols; x++) {
        const idx = y * cols + x;
        if (bgMask[idx]) continue;
        const oldPx = buf[idx];
        let best = 0;
        let bestDist = Infinity;
        for (let c = 0; c < paletteRgb.length; c++) {
          const d = colorDistSq(oldPx, paletteRgb[c]);
          if (d < bestDist) {
            bestDist = d;
            best = c;
          }
        }
        finalIndices[idx] = best;
        const newPx = paletteRgb[best];
        const err = [oldPx[0] - newPx[0], oldPx[1] - newPx[1], oldPx[2] - newPx[2]];
        const spread = [
          [x + 1, y, 7 / 16],
          [x - 1, y + 1, 3 / 16],
          [x, y + 1, 5 / 16],
          [x + 1, y + 1, 1 / 16],
        ];
        for (const [nx, ny, w] of spread) {
          if (nx >= 0 && nx < cols && ny >= 0 && ny < rows) {
            const nIdx = ny * cols + nx;
            if (!bgMask[nIdx]) {
              buf[nIdx][0] += err[0] * w;
              buf[nIdx][1] += err[1] * w;
              buf[nIdx][2] += err[2] * w;
            }
          }
        }
      }
    }
  } else {
    for (let i = 0; i < pixels.length; i++) {
      if (bgMask[i]) continue;
      let best = 0;
      let bestDist = Infinity;
      for (let c = 0; c < paletteRgb.length; c++) {
        const d = colorDistSq(pixels[i], paletteRgb[c]);
        if (d < bestDist) {
          bestDist = d;
          best = c;
        }
      }
      finalIndices[i] = best;
    }
  }

  const usedMap = new Map();
  const palette = [];
  const grid = [];

  for (let y = 0; y < rows; y++) {
    const row = [];
    for (let x = 0; x < cols; x++) {
      const rawIdx = finalIndices[y * cols + x];
      if (rawIdx === -1) {
        row.push(-1);
        continue;
      }
      if (!usedMap.has(rawIdx)) {
        const [r, g, b] = paletteRgb[rawIdx];
        usedMap.set(rawIdx, palette.length);
        palette.push(rgbToHex(r, g, b));
      }
      row.push(usedMap.get(rawIdx));
    }
    grid.push(row);
  }

  return { cols, rows, size: Math.max(cols, rows), palette, grid };
}
