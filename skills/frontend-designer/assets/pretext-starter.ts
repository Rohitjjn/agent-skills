/**
 * pretext-starter.ts
 * Starter: body text that flows around a draggable circle.
 *
 * API CHECK: verified against the @chenglou/pretext 1.0.0 README and type definitions
 * (type-checked with tsc). If the installed version is newer, re-read the README first.
 *   - prepareWithSegments(text, font, options?)
 *   - layoutNextLine(prepared, maxWidth, start?) -> { text, width, start, end } | null
 *     NOTE the order: maxWidth comes BEFORE the cursor.
 *   - LayoutCursor = { segmentIndex: number; graphemeIndex: number }
 *
 * Install: npm install @chenglou/pretext
 *
 * HOW TO USE
 * 1. Put the real text in the DOM first (progressive enhancement):
 *
 *    <div class="wrap-root" id="story">
 *      <p data-wrap-source>Your real paragraph goes here...</p>
 *    </div>
 *
 * 2. CSS (the font shorthand MUST match fontFamily, fontSize, fontWeight, lineHeight below):
 *
 *    <html lang="en">   (set the real page language; use "hi" for Hindi)
 *
 *    .wrap-root { position: relative; font: 400 18px/30px "Your Font", serif; }
 *    .wrap-source--enhanced {            // real text stays for screen readers and search
 *      position: absolute; width: 1px; height: 1px; overflow: hidden;
 *      clip-path: inset(50%); white-space: nowrap;
 *    }
 *    .wrap-lines { position: absolute; inset: 0; }
 *    .wrap-line { position: absolute; left: 0; top: 0; white-space: pre; font: inherit; }
 *    .wrap-shape {
 *      position: absolute; left: 0; top: 0; border-radius: 50%;
 *      touch-action: none; cursor: grab; border: 0; padding: 0;
 *      background: var(--color-accent);   // replace with the subject's real artwork
 *    }
 *    .wrap-shape:focus-visible { outline: 3px solid var(--color-text); outline-offset: 4px; }
 *
 * 3. Mount it:
 *
 *    mountWrapAround(document.getElementById('story')!, {
 *      fontFamily: '"Your Font", serif', fontSize: 18, fontWeight: 400, lineHeight: 30,
 *      shape: { x: 420, y: 140, r: 70 },
 *      shapeLabel: 'Move the illustration. Use arrow keys.',
 *    });
 *
 * RULES BUILT IN (see references/pretext-creative-layout.md)
 * - Waits for the font before measuring; font string built from the same values as the CSS.
 * - Prepares text once; only runs layout on resize and drag. No DOM reads inside the drag loop.
 * - Real text stays in the DOM; visual lines are aria-hidden.
 * - Below minEffectWidth (default 560px) the effect turns off and plain CSS text shows.
 * - Keyboard alternative for dragging (arrow keys; Shift = larger step).
 * - No autonomous animation. If you add any, wrap it in a prefers-reduced-motion check.
 */

import { prepareWithSegments, layoutNextLine, type LayoutCursor } from '@chenglou/pretext';

export type WrapOptions = {
  fontFamily: string;          // CSS font-family list, quoted as in your CSS, e.g. '"Mukta", "Your Font", serif'
  fontSize: number;            // px
  fontWeight?: number;         // default 400
  lineHeight: number;          // px, must equal the CSS line-height
  shape: { x: number; y: number; r: number }; // circle center and radius, px
  shapeLabel?: string;         // accessible name for the draggable shape
  shapePadding?: number;       // breathing room between text and shape, px (default 16)
  minLineWidth?: number;       // skip lines narrower than this, px (default 120)
  minEffectWidth?: number;     // below this container width, use plain CSS (default 560)
};

type PlacedLine = { text: string; x: number; y: number };

export async function mountWrapAround(root: HTMLElement, opts: WrapOptions) {
  const found = root.querySelector<HTMLElement>('[data-wrap-source]');
  if (!found) throw new Error('Missing [data-wrap-source] element with the real text.');
  const source: HTMLElement = found;

  const text = (source.textContent ?? '').trim();
  if (!text) throw new Error('The source text is empty.');

  const weight = opts.fontWeight ?? 400;
  const pad = opts.shapePadding ?? 16;
  const minLine = opts.minLineWidth ?? 120;
  const minEffect = opts.minEffectWidth ?? 560;
  const lh = opts.lineHeight;
  const font = `${weight} ${opts.fontSize}px ${opts.fontFamily}`; // same values as the CSS

  // 1. Wait for the real font, passing the text: a font split by unicode-range loads only
  //    the parts the text needs, and fonts.ready does not wait for a font nothing has used yet.
  try {
    await document.fonts.load(font, text);
    await document.fonts.ready;
  } catch {
    // If the font fails, plain CSS text stays visible. Do not enhance.
    return { destroy() {} };
  }

  // 2. Prepare once. Re-prepare only if the text or font changes.
  const prepared = prepareWithSegments(text, font);

  // 3. Build the visual layers (the real text stays in the DOM, visually hidden).
  const layer = document.createElement('div');
  layer.className = 'wrap-lines';
  layer.setAttribute('aria-hidden', 'true');

  const shape = document.createElement('button');
  shape.type = 'button';
  shape.className = 'wrap-shape';
  shape.setAttribute('aria-label', opts.shapeLabel ?? 'Move the shape. Use arrow keys.');
  shape.style.width = shape.style.height = `${opts.shape.r * 2}px`;

  root.append(layer, shape);

  // State (plain numbers: no DOM reads in the loop)
  let width = root.clientWidth;          // one-time read; updated by ResizeObserver
  let cx = opts.shape.x;
  let cy = opts.shape.y;
  const r = opts.shape.r;
  let enhanced: boolean | undefined;      // undefined until the first render applies the mode
  let raf = 0;
  const pool: HTMLSpanElement[] = [];

  function blockedSpan(top: number, bottom: number): [number, number] | null {
    const R = r + pad;
    const dy = cy < top ? top - cy : cy > bottom ? cy - bottom : 0;
    if (dy >= R) return null;
    const half = Math.sqrt(R * R - dy * dy);
    return [cx - half, cx + half];
  }

  function computeLines(w: number): { lines: PlacedLine[]; height: number } {
    const lines: PlacedLine[] = [];
    let cursor: LayoutCursor = { segmentIndex: 0, graphemeIndex: 0 };
    let y = 0;

    for (let guard = 0; guard < 5000; guard++) {
      const blocked = blockedSpan(y, y + lh);
      let x = 0;
      let avail = w;

      if (blocked) {
        const leftW = Math.max(0, Math.min(blocked[0], w));
        const rightStart = Math.min(Math.max(blocked[1], 0), w);
        const rightW = Math.max(0, w - rightStart);
        if (leftW >= rightW) { x = 0; avail = leftW; }
        else { x = rightStart; avail = rightW; }
      }

      if (avail < minLine) { y += lh; continue; } // gap too narrow: leave this row empty

      const line = layoutNextLine(prepared, avail, cursor); // maxWidth first, then the cursor
      if (!line) break;                            // all text placed

      lines.push({ text: line.text, x, y });
      cursor = line.end;
      y += lh;
    }
    return { lines, height: y };
  }

  function render() {
    raf = 0;

    // Narrow screens: turn the effect off and let plain CSS text show.
    const shouldEnhance = width >= minEffect;
    if (shouldEnhance !== enhanced) {
      enhanced = shouldEnhance;
      source.classList.toggle('wrap-source--enhanced', enhanced);
      layer.hidden = shape.hidden = !enhanced;
      if (!enhanced) root.style.height = '';
    }
    if (!enhanced) return;

    // Keep the shape inside the container horizontally.
    cx = Math.min(Math.max(cx, r), Math.max(r, width - r));
    cy = Math.max(cy, r);

    const { lines, height } = computeLines(width);

    // Reuse span elements instead of recreating them each frame.
    while (pool.length < lines.length) {
      const s = document.createElement('span');
      s.className = 'wrap-line';
      layer.appendChild(s);
      pool.push(s);
    }
    pool.forEach((s, i) => {
      const l = lines[i];
      if (!l) { s.hidden = true; return; }
      s.hidden = false;
      s.textContent = l.text;
      s.style.transform = `translate(${l.x}px, ${l.y}px)`;
    });

    shape.style.transform = `translate(${cx - r}px, ${cy - r}px)`;
    root.style.height = `${Math.max(height, cy + r)}px`;
  }

  function schedule() {
    if (!raf) raf = requestAnimationFrame(render);
  }

  // Resize: layout only (never re-prepare).
  const ro = new ResizeObserver((entries) => {
    width = entries[0].contentRect.width;
    schedule();
  });
  ro.observe(root);

  // Drag with pointer events (mouse, touch, pen).
  let dragging = false;
  let originLeft = 0;
  let originTop = 0;

  shape.addEventListener('pointerdown', (e) => {
    dragging = true;
    const rect = root.getBoundingClientRect(); // read once per drag, not per move
    originLeft = rect.left;
    originTop = rect.top;
    shape.setPointerCapture(e.pointerId);
    shape.style.cursor = 'grabbing';
  });
  shape.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    cx = e.clientX - originLeft;
    cy = e.clientY - originTop;
    schedule();
  });
  const endDrag = (e: PointerEvent) => {
    dragging = false;
    shape.style.cursor = '';
    if (shape.hasPointerCapture(e.pointerId)) shape.releasePointerCapture(e.pointerId);
  };
  shape.addEventListener('pointerup', endDrag);
  shape.addEventListener('pointercancel', endDrag);

  // Keyboard alternative (required: not everyone can drag).
  shape.addEventListener('keydown', (e) => {
    const step = e.shiftKey ? 48 : 16;
    const moves: Record<string, [number, number]> = {
      ArrowLeft: [-step, 0], ArrowRight: [step, 0],
      ArrowUp: [0, -step], ArrowDown: [0, step],
    };
    const m = moves[e.key];
    if (!m) return;
    e.preventDefault();
    cx += m[0];
    cy += m[1];
    schedule();
  });

  schedule();

  return {
    destroy() {
      ro.disconnect();
      cancelAnimationFrame(raf);
      layer.remove();
      shape.remove();
      source.classList.remove('wrap-source--enhanced');
      root.style.height = '';
    },
  };
}
