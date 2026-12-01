#!/usr/bin/env node
/**
 * screenshot.mjs
 * Renders a page in Chromium, captures screenshots, and runs automated checks.
 * Used at step 9 of the workflow (references/final-critique.md).
 *
 * USAGE
 *   node scripts/screenshot.mjs <url-or-html-path> [options]
 *
 *   node scripts/screenshot.mjs ./index.html
 *   node scripts/screenshot.mjs http://localhost:5173
 *   node scripts/screenshot.mjs ./index.html --label baseline     (Redesign mode: capture BEFORE changing anything)
 *
 * OPTIONS
 *   --out <dir>      Output folder (default: screenshots)
 *   --label <name>   Prefix for all output files, e.g. "baseline" -> baseline-mobile-375.png
 *   --tablet         Also capture 768px
 *   --wait <ms>      Wait after load so the page-load sequence can settle (default: 800)
 *   --scale <n>      Device scale factor (default: 1)
 *   --root <dir>     Folder to serve for local files (default: the HTML file's folder)
 *   --no-server      Open local files with file:// instead of a temporary local server
 *   --strict         Exit with code 1 if any check FAILS
 *   --help           Show this help
 *
 * SETUP (once)
 *   npm install -D playwright
 *   npx playwright install chromium
 *
 * OUTPUT (in the output folder; <label-> is empty unless --label is used)
 *   <label->mobile-375-fold.png        first screen at 375px (5-second test, Rule 1)
 *   <label->mobile-375.png             full page at 375px
 *   <label->mobile-375-reduced.png     full page at 375px with prefers-reduced-motion: reduce
 *   <label->tablet-768-fold.png        first screen at 768px      (with --tablet only)
 *   <label->tablet-768.png             full page at 768px         (with --tablet only)
 *   <label->desktop-1280-fold.png      first screen at 1280px (5-second test, Rule 1)
 *   <label->desktop-1280.png           full page at 1280px
 *   <label->desktop-1280-focus.png     desktop view after pressing Tab (keyboard focus)
 *   <label->desktop-1280-reduced.png   full page at 1280px with prefers-reduced-motion: reduce
 *   <label->report.json                all checks, machine-readable
 *
 * CHECKS (FAIL = bug to fix, WARN = review, INFO = context)
 *   - Horizontal overflow (and overflow masked by overflow-x: hidden)
 *   - Console errors, failed requests, 4xx/5xx responses
 *   - Tap targets under 44x44px (375px and 768px only)
 *   - Fonts: failed to load, fallback showing, habit fonts, more than 2 families
 *   - Images: missing alt, broken, missing width/height
 *   - Semantics: lang, viewport meta, title, favicon link, h1, main landmark, heading order, field labels, unnamed controls
 *   - Reduced motion (375px and 1280px): animations still running, text shorter, text left invisible (opacity 0)
 *   - Looping animations
 *   - Keyboard focus: Tab reaches elements, visible focus style heuristic
 *
 * LIMITS (be honest in the delivery note)
 *   - This does not compute color contrast. Compute it with the helper in design-input-and-palettes.md.
 *   - Checks are heuristics. Always LOOK at the screenshots.
 *   - Only Chromium is used. Other browsers are not tested.
 *   - If Playwright is not available, use the fallback order in references/final-critique.md.
 */

import http from 'node:http';
import fs from 'node:fs/promises';
import { createReadStream } from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

/* ------------------------------------------------------------------ */
/* Arguments                                                           */
/* ------------------------------------------------------------------ */

function parseArgs(argv) {
  const flags = {
    out: 'screenshots', label: '', tablet: false, wait: 800, scale: 1,
    root: null, noServer: false, strict: false, help: false,
  };
  const positional = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    switch (a) {
      case '--out': flags.out = argv[++i]; break;
      case '--label': flags.label = argv[++i] ?? ''; break;
      case '--tablet': flags.tablet = true; break;
      case '--wait': flags.wait = Number(argv[++i]); break;
      case '--scale': flags.scale = Number(argv[++i]); break;
      case '--root': flags.root = argv[++i]; break;
      case '--no-server': flags.noServer = true; break;
      case '--strict': flags.strict = true; break;
      case '--help': case '-h': flags.help = true; break;
      default:
        if (a.startsWith('--')) { console.error(`Unknown option: ${a}`); process.exit(2); }
        positional.push(a);
    }
  }
  if (!Number.isFinite(flags.wait) || flags.wait < 0) flags.wait = 800;
  if (!Number.isFinite(flags.scale) || flags.scale <= 0) flags.scale = 1;
  return { flags, positional };
}

function printHelp() {
  console.log(`Usage: node scripts/screenshot.mjs <url-or-html-path> [options]

Options:
  --out <dir>      Output folder (default: screenshots)
  --label <name>   Prefix for output files (e.g. baseline)
  --tablet         Also capture 768px
  --wait <ms>      Wait after load (default: 800)
  --scale <n>      Device scale factor (default: 1)
  --root <dir>     Folder to serve for local files
  --no-server      Use file:// for local files
  --strict         Exit 1 if any check fails
  --help           Show this help

Setup once:
  npm install -D playwright
  npx playwright install chromium`);
}

/* ------------------------------------------------------------------ */
/* Playwright loading                                                  */
/* ------------------------------------------------------------------ */

async function loadPlaywright() {
  // Resolve from the current project first, then from this script's location.
  const bases = [pathToFileURL(path.join(process.cwd(), 'noop.js')).href, import.meta.url];
  for (const base of bases) {
    const req = createRequire(base);
    for (const name of ['playwright', 'playwright-core']) {
      try {
        const resolved = req.resolve(name);
        return await import(pathToFileURL(resolved).href);
      } catch { /* try next */ }
    }
  }
  return null;
}

async function launchBrowser(chromium) {
  const args = typeof process.getuid === 'function' && process.getuid() === 0 ? ['--no-sandbox'] : [];
  try {
    return await chromium.launch({ args });
  } catch (firstError) {
    for (const channel of ['chrome', 'msedge']) {
      try { return await chromium.launch({ channel, args }); } catch { /* try next */ }
    }
    throw firstError;
  }
}

/* ------------------------------------------------------------------ */
/* Target and local server                                             */
/* ------------------------------------------------------------------ */

const MIME = {
  '.html': 'text/html; charset=utf-8', '.htm': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.webp': 'image/webp', '.avif': 'image/avif', '.gif': 'image/gif', '.ico': 'image/x-icon',
  '.woff': 'font/woff', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.otf': 'font/otf',
  '.txt': 'text/plain; charset=utf-8', '.mp4': 'video/mp4', '.webm': 'video/webm',
  '.map': 'application/json',
};

async function resolveTarget(input, flags) {
  if (/^https?:\/\//i.test(input) || input.startsWith('file://')) {
    return { kind: 'url', url: input };
  }
  let abs = path.resolve(input);
  const st = await fs.stat(abs).catch(() => null);
  if (!st) throw new Error(`Not found: ${abs}`);
  if (st.isDirectory()) {
    abs = path.join(abs, 'index.html');
    if (!(await fs.stat(abs).catch(() => null))) throw new Error(`No index.html in ${path.dirname(abs)}`);
  }
  const root = flags.root ? path.resolve(flags.root) : path.dirname(abs);
  const rel = path.relative(root, abs);
  if (rel.startsWith('..') || path.isAbsolute(rel)) {
    throw new Error(`The file is outside the served root (${root}). Use --root.`);
  }
  return {
    kind: 'file', abs, root,
    rel: rel.split(path.sep).map(encodeURIComponent).join('/'),
  };
}

function startServer(root) {
  return new Promise((resolve, reject) => {
    const server = http.createServer(async (req, res) => {
      try {
        const { pathname } = new URL(req.url, 'http://localhost');
        let file = path.normalize(path.join(root, decodeURIComponent(pathname)));
        if (file !== root && !file.startsWith(root + path.sep)) {
          res.writeHead(403).end('Forbidden');
          return;
        }
        let st = await fs.stat(file).catch(() => null);
        if (st?.isDirectory()) {
          file = path.join(file, 'index.html');
          st = await fs.stat(file).catch(() => null);
        }
        if (!st) {
          res.writeHead(404, { 'content-type': 'text/plain' }).end('Not found');
          return;
        }
        res.writeHead(200, { 'content-type': MIME[path.extname(file).toLowerCase()] ?? 'application/octet-stream' });
        createReadStream(file).pipe(res);
      } catch {
        res.writeHead(500).end('Server error');
      }
    });
    server.on('error', reject);
    server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port }));
  });
}

/* ------------------------------------------------------------------ */
/* In-page collection (runs inside the browser; must be self-contained)*/
/* ------------------------------------------------------------------ */

function collectInPage() {
  const describe = (el) => {
    let s = el.tagName.toLowerCase();
    if (el.id) s += `#${el.id}`;
    const cls = (typeof el.className === 'string' ? el.className : '')
      .trim().split(/\s+/).filter(Boolean).slice(0, 2);
    if (cls.length) s += '.' + cls.join('.');
    const t = (el.innerText || el.getAttribute('aria-label') || el.getAttribute('alt')
      || el.getAttribute('placeholder') || '').trim().replace(/\s+/g, ' ').slice(0, 30);
    return t ? `${s} "${t}"` : s;
  };

  const isVisible = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) return false;
    const cs = getComputedStyle(el);
    return cs.visibility !== 'hidden' && cs.display !== 'none';
  };

  const clippedByAncestor = (el) => {
    for (let p = el.parentElement; p && p !== document.body && p !== document.documentElement; p = p.parentElement) {
      if (['hidden', 'clip', 'auto', 'scroll'].includes(getComputedStyle(p).overflowX)) return true;
    }
    return false;
  };

  const root = document.documentElement;
  const vw = root.clientWidth;

  // Overflow
  const offenders = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (offenders.length >= 8) break;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0 || r.right <= 0) continue;
    if (r.right > vw + 1 || r.left < -1) {
      const cs = getComputedStyle(el);
      if (cs.position === 'fixed' || cs.visibility === 'hidden' || cs.display === 'none') continue;
      if (clippedByAncestor(el)) continue;
      offenders.push(`${describe(el)} (left ${Math.round(r.left)}px, right ${Math.round(r.right)}px)`);
    }
  }
  const hides = (el) => ['hidden', 'clip'].includes(getComputedStyle(el).overflowX);
  const overflow = {
    scrollWidth: Math.max(root.scrollWidth, document.body.scrollWidth),
    clientWidth: vw,
    hiddenByBody: hides(document.body) || hides(root),
    offenders,
  };

  // Tap targets
  const tapSel = 'a[href],button,input:not([type=hidden]),select,textarea,summary,'
    + '[role=button],[role=link],[role=tab],[role=checkbox],[role=switch],[tabindex]:not([tabindex="-1"])';
  const small = [];
  let smallTotal = 0;
  for (const el of document.querySelectorAll(tapSel)) {
    if (!isVisible(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width <= 2 || r.height <= 2 || r.right <= 0 || r.bottom <= 0) continue;
    const cs = getComputedStyle(el);
    const inlineInText = el.tagName === 'A' && cs.display === 'inline'
      && el.closest('p,li,dd,blockquote,figcaption');
    if (inlineInText) continue;
    if (r.width < 44 || r.height < 44) {
      smallTotal++;
      if (small.length < 12) small.push(`${describe(el)} (${Math.round(r.width)}x${Math.round(r.height)}px)`);
    }
  }

  // Fonts and text
  const faces = [...document.fonts].map((f) => ({
    family: f.family.replace(/["']/g, '').trim(),
    weight: f.weight, style: f.style, status: f.status,
  }));
  const firstFamily = (stack) => stack.split(',')[0].trim().replace(/^["']|["']$/g, '');
  const usedMap = new Map();
  const devaMap = new Map();
  let hasDevanagari = false;
  let textLength = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let node;
  let visited = 0;
  let invisibleText = 0;
  const opacityCache = new Map();
  const effectiveOpacity = (el) => {
    let op = 1;
    for (let p = el; p && p !== document.documentElement; p = p.parentElement) {
      if (!opacityCache.has(p)) opacityCache.set(p, parseFloat(getComputedStyle(p).opacity));
      op *= opacityCache.get(p);
      if (op < 0.05) break;
    }
    return op;
  };
  while ((node = walker.nextNode()) && visited++ < 5000) {
    const txt = node.textContent;
    if (!txt || !txt.trim()) continue;
    const el = node.parentElement;
    if (!el || ['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE'].includes(el.tagName)) continue;
    if (!isVisible(el)) continue;
    if (effectiveOpacity(el) < 0.05) invisibleText++;
    const fam = firstFamily(getComputedStyle(el).fontFamily);
    usedMap.set(fam, (usedMap.get(fam) || 0) + 1);
    if (/[\u0900-\u097F]/.test(txt)) {
      hasDevanagari = true;
      devaMap.set(fam, (devaMap.get(fam) || 0) + 1);
    }
  }
  const usedFamilies = [...usedMap.entries()].map(([family, count]) => ({
    family, count,
    declared: faces.some((f) => f.family.toLowerCase() === family.toLowerCase()),
    loaded: faces.some((f) => f.family.toLowerCase() === family.toLowerCase() && f.status === 'loaded'),
  })).sort((a, b) => b.count - a.count);
  try { textLength = document.body.innerText.length; } catch { textLength = 0; }

  // Images
  const imgs = [...document.images].filter((i) => i.currentSrc || i.src);
  const imgName = (i) => (i.currentSrc || i.src).split('/').slice(-1)[0].slice(0, 50) || 'image';
  const images = {
    total: imgs.length,
    missingAlt: imgs.filter((i) => !i.hasAttribute('alt')).map(imgName).slice(0, 10),
    broken: imgs.filter((i) => i.complete && i.naturalWidth === 0 && !/\.svg(\?|$)/i.test(i.currentSrc || i.src))
      .map(imgName).slice(0, 10),
    noDimensions: imgs.filter((i) => isVisible(i)
      && !(i.getAttribute('width') && i.getAttribute('height'))
      && getComputedStyle(i).aspectRatio === 'auto').map(imgName).slice(0, 10),
  };

  // Semantics
  const headings = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')]
    .filter(isVisible).map((h) => Number(h.tagName[1]));
  const headingSkips = [];
  for (let i = 1; i < headings.length; i++) {
    if (headings[i] > headings[i - 1] + 1) headingSkips.push(`h${headings[i - 1]} then h${headings[i]}`);
  }
  const unlabeledFields = [...document.querySelectorAll(
    'input:not([type=hidden]):not([type=submit]):not([type=button]):not([type=reset]):not([type=image]),select,textarea',
  )].filter(isVisible).filter((el) => !(el.labels && el.labels.length)
    && !el.getAttribute('aria-label') && !el.getAttribute('aria-labelledby') && !el.getAttribute('title'))
    .map(describe).slice(0, 10);
  const hasName = (el) => {
    if (el.getAttribute('aria-label')?.trim() || el.getAttribute('aria-labelledby') || el.getAttribute('title')?.trim()) return true;
    if ((el.textContent || '').trim()) return true;
    if (el.querySelector('img[alt]:not([alt=""]),[aria-label],svg title')) return true;
    return false;
  };
  const unnamedControls = [...document.querySelectorAll('a[href],button,[role=button]')]
    .filter(isVisible).filter((el) => !hasName(el)).map(describe).slice(0, 10);

  const semantics = {
    lang: root.getAttribute('lang') || '',
    hasViewportMeta: !!document.querySelector('meta[name=viewport]'),
    title: (document.title || '').trim(),
    hasFavicon: !!document.querySelector('link[rel~="icon"]'),
    h1Count: headings.filter((n) => n === 1).length,
    hasMain: !!document.querySelector('main,[role=main]'),
    headingSkips, unlabeledFields, unnamedControls,
  };

  // Motion
  const animations = document.getAnimations()
    .filter((a) => a.playState === 'running')
    .map((a) => {
      let infinite = false;
      try { infinite = a.effect.getComputedTiming().iterations === Infinity; } catch { /* ignore */ }
      return { name: a.animationName ?? a.transitionProperty ?? 'script animation', infinite };
    });

  return {
    overflow,
    tapTargets: { total: smallTotal, list: small },
    fonts: { faces, usedFamilies, hasDevanagari, devanagariFamilies: [...devaMap.keys()] },
    images, semantics, animations,
    textLength, invisibleText,
    documentHeight: Math.max(root.scrollHeight, document.body.scrollHeight),
  };
}

/* ------------------------------------------------------------------ */
/* Page passes                                                         */
/* ------------------------------------------------------------------ */

async function autoScroll(page) {
  // Scroll down once so lazy-loaded images and scroll-triggered content load.
  await page.evaluate(async () => {
    await new Promise((resolve) => {
      let y = 0;
      let steps = 0;
      const step = Math.max(300, Math.floor(window.innerHeight * 0.8));
      const timer = setInterval(() => {
        window.scrollBy({ top: step, behavior: 'instant' });
        y += step;
        steps++;
        const max = document.documentElement.scrollHeight - window.innerHeight;
        if (y >= max || steps >= 40) { clearInterval(timer); resolve(); }
      }, 120);
    });
  });
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
  await page.waitForTimeout(300);
}

async function focusProbe(page, shotPath) {
  const noIndicator = [];
  let reached = 0;
  let shot = null;
  for (let i = 0; i < 6; i++) {
    await page.keyboard.press('Tab');
    const info = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body || el === document.documentElement) return null;
      const cs = getComputedStyle(el);
      const t = (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 30);
      return {
        desc: el.tagName.toLowerCase() + (t ? ` "${t}"` : ''),
        outlineStyle: cs.outlineStyle, outlineWidth: cs.outlineWidth, boxShadow: cs.boxShadow,
      };
    });
    if (!info) continue;
    reached++;
    const none = (info.outlineStyle === 'none' || parseFloat(info.outlineWidth) === 0) && info.boxShadow === 'none';
    if (none) noIndicator.push(info.desc);
    if (reached === 2) {
      await page.screenshot({ path: shotPath, fullPage: false });
      shot = shotPath;
    }
  }
  if (!shot && reached >= 1) {
    await page.screenshot({ path: shotPath, fullPage: false });
    shot = shotPath;
  }
  return { reached, noIndicator, screenshot: shot };
}

async function runPass(browser, url, vp, reduced, ctx) {
  const context = await browser.newContext({
    viewport: { width: vp.width, height: vp.height },
    deviceScaleFactor: ctx.flags.scale,
    isMobile: vp.mobile,
    hasTouch: vp.mobile,
    reducedMotion: reduced ? 'reduce' : 'no-preference',
  });
  const page = await context.newPage();
  const consoleErrors = [];
  const failedRequests = [];
  const badResponses = [];

  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text()); });
  page.on('pageerror', (e) => consoleErrors.push(`Uncaught: ${e.message}`));
  page.on('requestfailed', (r) => {
    if (r.url().startsWith('data:')) return;
    failedRequests.push({ url: r.url(), reason: r.failure()?.errorText ?? 'failed' });
  });
  page.on('response', (r) => { if (r.status() >= 400) badResponses.push({ status: r.status(), url: r.url() }); });

  try {
    await page.goto(url, { waitUntil: 'load', timeout: 30000 });
    await page.waitForLoadState('networkidle', { timeout: 5000 }).catch(() => {});
    await page.evaluate(() => document.fonts.ready.then(() => true));
    await page.waitForTimeout(ctx.flags.wait);
    await autoScroll(page);

    const base = `${ctx.prefix}${vp.name}-${vp.width}`;
    const screenshots = [];
    const full = path.join(ctx.outDir, `${base}${reduced ? '-reduced' : ''}.png`);
    if (!reduced) {
      const fold = path.join(ctx.outDir, `${base}-fold.png`);
      await page.screenshot({ path: fold, fullPage: false });
      screenshots.push(fold);
    }
    await page.screenshot({ path: full, fullPage: true });
    screenshots.push(full);

    const data = await page.evaluate(collectInPage);

    let focus = null;
    if (!reduced && vp.name === 'desktop') {
      await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
      focus = await focusProbe(page, path.join(ctx.outDir, `${base}-focus.png`));
      if (focus.screenshot) screenshots.push(focus.screenshot);
    }

    return { ok: true, data, focus, screenshots, consoleErrors, failedRequests, badResponses };
  } catch (error) {
    return { ok: false, error: error.message, screenshots: [] };
  } finally {
    await context.close();
  }
}

/* ------------------------------------------------------------------ */
/* Turning raw data into checks                                        */
/* ------------------------------------------------------------------ */

const GENERIC_FAMILIES = new Set([
  'serif', 'sans-serif', 'monospace', 'cursive', 'fantasy', 'system-ui', 'ui-sans-serif',
  'ui-serif', 'ui-monospace', 'ui-rounded', '-apple-system', 'blinkmacsystemfont',
]);
const HABIT_FONTS = new Set([
  'inter', 'roboto', 'arial', 'helvetica', 'helvetica neue', 'open sans', 'lato', 'poppins',
]);

function makeAdder(checks) {
  return (id, level, message, details) => checks.push({
    id, level, message, ...(details && details.length ? { details } : {}),
  });
}

function viewportChecks(vp, run, origin) {
  const checks = [];
  const add = makeAdder(checks);

  if (!run.ok) {
    add('page-load', 'FAIL', `The page failed to load or render: ${run.error}`);
    return checks;
  }
  const { data } = run;
  const narrow = vp.width <= 768;

  // Overflow
  const o = data.overflow;
  if (o.scrollWidth > o.clientWidth + 1) {
    add('overflow', narrow ? 'FAIL' : 'WARN',
      `Horizontal overflow at ${vp.width}px: page is ${o.scrollWidth}px wide in a ${o.clientWidth}px viewport.`, o.offenders);
  } else if (o.hiddenByBody && o.offenders.length) {
    add('overflow', 'WARN',
      'Content extends past the viewport and overflow-x: hidden on html/body is masking it. Fix the cause instead of hiding it.', o.offenders);
  } else {
    add('overflow', 'PASS', 'No horizontal overflow.');
  }

  // Console
  const consoleErrors = run.consoleErrors.filter((m) => !/^Failed to load resource/i.test(m));
  if (consoleErrors.length) {
    const details = consoleErrors.slice(0, 8);
    if (consoleErrors.some((m) => /CORS|file:\/\//i.test(m))) {
      details.push('Hint: module scripts need http. Run without --no-server so a local server is used.');
    }
    add('console-errors', 'FAIL', `${consoleErrors.length} console error(s).`, details);
  } else {
    add('console-errors', 'PASS', 'No console errors.');
  }

  // Network
  const sameOrigin = (u) => { try { return new URL(u).origin === origin; } catch { return false; } };
  const isFavicon = (u) => /favicon/i.test(u);
  const badUrls = new Set(run.badResponses.map((r) => r.url));
  const failedReq = run.failedRequests.filter((r) => !badUrls.has(r.url)); // a 404 also shows as "aborted": list it once
  const badLocal = run.badResponses.filter((r) => sameOrigin(r.url) && !isFavicon(r.url));
  const badExternal = run.badResponses.filter((r) => !sameOrigin(r.url));
  const failedLocal = failedReq.filter((r) => sameOrigin(r.url) && !isFavicon(r.url));
  const failedExternal = failedReq.filter((r) => !sameOrigin(r.url));
  if (badLocal.length || failedLocal.length) {
    add('network', 'FAIL', 'Some files of this page failed to load (broken path?).',
      [...badLocal.map((r) => `${r.status} ${r.url}`), ...failedLocal.map((r) => `${r.reason} ${r.url}`)].slice(0, 8));
  }
  if (badExternal.length || failedExternal.length) {
    add('network', 'WARN',
      'External requests failed. If this environment has no internet, external fonts or CDN files fail here; confirm they load for real users.',
      [...badExternal.map((r) => `${r.status} ${r.url}`), ...failedExternal.map((r) => `${r.reason} ${r.url}`)].slice(0, 8));
  }
  if (!badLocal.length && !failedLocal.length && !badExternal.length && !failedExternal.length) {
    add('network', 'PASS', 'All requests succeeded.');
  }

  // Tap targets
  if (vp.mobile) {
    if (data.tapTargets.total > 0) {
      add('tap-targets', 'FAIL',
        `${data.tapTargets.total} interactive element(s) smaller than 44x44px. Increase the size or padding of the target.`,
        data.tapTargets.list);
    } else {
      add('tap-targets', 'PASS', 'All tap targets are at least 44x44px (inline text links excluded).');
    }
  }

  // Images
  const img = data.images;
  const imgIssues = [];
  if (img.missingAlt.length) imgIssues.push(['FAIL', 'Images without an alt attribute (use alt="" for decorative images).', img.missingAlt]);
  if (img.broken.length) imgIssues.push(['FAIL', 'Broken images.', img.broken]);
  if (img.noDimensions.length) imgIssues.push(['WARN', 'Images without width and height (causes layout shift).', img.noDimensions]);
  if (imgIssues.length) imgIssues.forEach(([lvl, msg, list]) => add('images', lvl, msg, list));
  else add('images', 'PASS', img.total ? `${img.total} image(s) look fine.` : 'No <img> elements.');

  return checks;
}

function globalChecks(desktop) {
  const checks = [];
  const add = makeAdder(checks);
  if (!desktop || !desktop.ok) {
    add('global', 'WARN', 'Desktop pass did not complete, so fonts, semantics, and focus were not checked.');
    return checks;
  }
  const { data, focus } = desktop;

  // Fonts
  const fontIssues = [];
  for (const f of data.fonts.faces.filter((x) => x.status === 'error')) {
    fontIssues.push(['FAIL', `Font file failed to load: ${f.family} (${f.weight} ${f.style}).`]);
  }
  const used = data.fonts.usedFamilies;
  const named = used.filter((u) => !GENERIC_FAMILIES.has(u.family.toLowerCase()));
  for (const u of named) {
    if (u.declared && !u.loaded) {
      fontIssues.push(['FAIL', `"${u.family}" is declared but not loaded, so a fallback font is showing. Check the font path and the family name.`]);
    } else if (!u.declared) {
      fontIssues.push(['WARN', `"${u.family}" has no @font-face on this page. It only works if installed on the visitor's device. Load it explicitly.`]);
    }
    if (HABIT_FONTS.has(u.family.toLowerCase())) {
      fontIssues.push(['WARN', `"${u.family}" is on the habit-font list (ai-slop-checklist.md). Keep it only if it is a deliberate choice for this subject.`]);
    }
  }
  if (used.length && GENERIC_FAMILIES.has(used[0].family.toLowerCase())) {
    fontIssues.push(['WARN', `The most-used text face is the generic "${used[0].family}". Choose a typeface for this product.`]);
  }
  if (named.length > 2) {
    fontIssues.push(['WARN', `${named.length} font families in use (${named.map((n) => n.family).join(', ')}). The limit is 2.`]);
  }
  if (fontIssues.length) fontIssues.forEach(([lvl, msg]) => add('fonts', lvl, msg));
  else add('fonts', 'PASS', `Fonts in use: ${used.slice(0, 4).map((u) => u.family).join(', ') || 'none'}.`);
  if (data.fonts.hasDevanagari) {
    add('devanagari', 'INFO',
      `Devanagari text found (font: ${data.fonts.devanagariFamilies.join(', ')}). Look at the screenshots for empty boxes, broken conjuncts, or clipped matras, and confirm the line-height is about 1.6-1.8.`);
  }

  // Semantics
  const s = data.semantics;
  const sem = [];
  if (!s.lang) sem.push(['FAIL', 'The <html> element has no lang attribute (use "hi" for Hindi).']);
  if (!s.hasViewportMeta) sem.push(['FAIL', 'Missing <meta name="viewport">.']);
  if (!s.title) sem.push(['WARN', 'The page has no <title>.']);
  if (!s.hasFavicon) sem.push(['WARN', 'No favicon declared (<link rel="icon">). See Hidden Details in craft-principles.md.']);
  if (s.h1Count === 0) sem.push(['FAIL', 'No visible <h1>.']);
  if (s.h1Count > 1) sem.push(['WARN', `${s.h1Count} visible <h1> elements. Use one.`]);
  if (!s.hasMain) sem.push(['WARN', 'No <main> landmark.']);
  if (s.headingSkips.length) sem.push(['WARN', `Heading levels skip: ${s.headingSkips.join('; ')}.`]);
  if (s.unlabeledFields.length) sem.push(['FAIL', `Form fields without a label: ${s.unlabeledFields.join('; ')}.`]);
  if (s.unnamedControls.length) sem.push(['FAIL', `Links or buttons without an accessible name: ${s.unnamedControls.join('; ')}.`]);
  if (sem.length) sem.forEach(([lvl, msg]) => add('semantics', lvl, msg));
  else add('semantics', 'PASS', 'lang, viewport, title, favicon, h1, main, headings, labels, and control names look fine.');

  // Looping animations
  const looping = data.animations.filter((a) => a.infinite);
  if (looping.length) {
    add('looping-animations', 'WARN',
      `${looping.length} animation(s) loop forever. Keep them only if purposeful (ai-slop-checklist.md, section 5).`,
      [...new Set(looping.map((a) => a.name))].slice(0, 8));
  } else {
    add('looping-animations', 'PASS', 'No endless looping animations.');
  }

  // Focus
  if (focus) {
    if (focus.reached === 0) {
      add('keyboard-focus', 'WARN', 'Pressing Tab did not reach any element. Check that interactive elements are focusable.');
    } else if (focus.noIndicator.length) {
      add('keyboard-focus', 'WARN',
        'These elements show no outline or box-shadow on focus. Look at the -focus screenshot and confirm a visible focus style exists.',
        focus.noIndicator);
    } else {
      add('keyboard-focus', 'PASS', `Tab reached ${focus.reached} element(s), each with a focus style. Confirm in the -focus screenshot.`);
    }
  }
  return checks;
}

function motionChecks(vp, normal, reduced) {
  const checks = [];
  const add = makeAdder(checks);
  if (!reduced || !reduced.ok || !normal || !normal.ok) {
    add('reduced-motion', 'WARN', 'The reduced-motion pass did not complete.');
    return checks;
  }
  const issues = [];
  const running = reduced.data.animations;
  if (running.length) {
    issues.push(['WARN',
      `${running.length} animation(s) still running with prefers-reduced-motion: reduce.`,
      [...new Set(running.map((a) => a.name))].slice(0, 8)]);
  }
  if (normal.data.textLength > 0 && reduced.data.textLength < normal.data.textLength * 0.9) {
    issues.push(['WARN',
      `Visible text is shorter in reduced-motion mode (${reduced.data.textLength} vs ${normal.data.textLength} characters). Content may be hidden until an animation plays.`]);
  }
  if (reduced.data.invisibleText > normal.data.invisibleText) {
    issues.push(['WARN',
      `${reduced.data.invisibleText - normal.data.invisibleText} text element(s) are invisible (opacity 0) only in reduced-motion mode. Content may be waiting for an animation that never runs: set its final state in the reduced-motion CSS.`]);
  }
  if (issues.length) issues.forEach(([lvl, msg, list]) => add('reduced-motion', lvl, msg, list));
  else add('reduced-motion', 'PASS', 'Content is present and nothing animates in reduced-motion mode. Still compare the -reduced screenshot with the normal one.');
  return checks;
}

/* ------------------------------------------------------------------ */
/* Main                                                                */
/* ------------------------------------------------------------------ */

async function main() {
  const { flags, positional } = parseArgs(process.argv.slice(2));
  if (flags.help || positional.length === 0) {
    printHelp();
    process.exit(flags.help ? 0 : 2);
  }

  const pw = await loadPlaywright();
  const chromium = pw?.chromium ?? pw?.default?.chromium;
  if (!chromium) {
    console.error(`Playwright is not installed.

Install it once:
  npm install -D playwright
  npx playwright install chromium

If you cannot install it, use the fallback order in references/final-critique.md
(Puppeteer, headless Chromium CLI, another browser tool, or a code-level audit).
Never claim a visual check that was not done.`);
    process.exit(2);
  }

  let target;
  try {
    target = await resolveTarget(positional[0], flags);
  } catch (e) {
    console.error(e.message);
    process.exit(2);
  }

  let server = null;
  let url;
  if (target.kind === 'url') {
    url = target.url;
  } else if (flags.noServer) {
    url = pathToFileURL(target.abs).href;
  } else {
    const s = await startServer(target.root);
    server = s.server;
    url = `http://127.0.0.1:${s.port}/${target.rel}`;
  }

  let browser;
  try {
    browser = await launchBrowser(chromium);
  } catch (e) {
    console.error(`Could not start Chromium: ${e.message.split('\n')[0]}

Try: npx playwright install chromium
Or use another option from the fallback order in references/final-critique.md.`);
    server?.close();
    process.exit(2);
  }

  const outDir = path.resolve(flags.out);
  await fs.mkdir(outDir, { recursive: true });
  const prefix = flags.label ? `${flags.label}-` : '';
  const ctx = { flags, outDir, prefix };
  const origin = (() => { try { return new URL(url).origin; } catch { return ''; } })();

  const viewports = [{ name: 'mobile', width: 375, height: 812, mobile: true }];
  if (flags.tablet) viewports.push({ name: 'tablet', width: 768, height: 1024, mobile: true });
  viewports.push({ name: 'desktop', width: 1280, height: 800, mobile: false });

  const report = {
    target: positional[0], renderedUrl: url, generatedAt: new Date().toISOString(),
    outputDir: outDir, viewports: [], global: [], summary: { FAIL: 0, WARN: 0, PASS: 0, INFO: 0 },
  };
  const runs = {};

  try {
    for (const vp of viewports) {
      const normal = await runPass(browser, url, vp, false, ctx);
      const reduced = vp.name === 'tablet' ? null : await runPass(browser, url, vp, true, ctx);
      runs[vp.name] = { normal, reduced };

      const checks = [
        ...viewportChecks(vp, normal, origin),
        ...(reduced ? motionChecks(vp, normal, reduced) : []),
      ];
      report.viewports.push({
        name: vp.name, width: vp.width,
        screenshots: [...(normal.screenshots ?? []), ...(reduced?.screenshots ?? [])],
        documentHeight: normal.ok ? normal.data.documentHeight : null,
        checks,
      });
    }
    report.global = globalChecks(runs.desktop?.normal);
  } finally {
    await browser.close();
    server?.close();
  }

  for (const c of [...report.viewports.flatMap((v) => v.checks), ...report.global]) {
    report.summary[c.level] = (report.summary[c.level] || 0) + 1;
  }
  const reportPath = path.join(outDir, `${prefix}report.json`);
  await fs.writeFile(reportPath, JSON.stringify(report, null, 2));

  // Console output
  const printChecks = (checks) => {
    for (const c of checks) {
      console.log(`  [${c.level}] ${c.id}: ${c.message}`);
      for (const d of (c.details ?? []).slice(0, 8)) console.log(`         - ${d}`);
    }
  };
  console.log('\nFrontend Designer: screenshot report');
  console.log(`Target:  ${report.target}`);
  console.log(`Output:  ${outDir}\n`);
  for (const v of report.viewports) {
    console.log(`== ${v.name} ${v.width}px ==`);
    printChecks(v.checks);
    console.log('');
  }
  console.log('== global (from the desktop pass) ==');
  printChecks(report.global);
  console.log(`\nSummary: ${report.summary.FAIL} FAIL, ${report.summary.WARN} WARN, ${report.summary.INFO} INFO, ${report.summary.PASS} PASS`);
  console.log('\nScreenshots:');
  for (const v of report.viewports) v.screenshots.forEach((s) => console.log(`  ${s}`));
  console.log(`\nReport:  ${reportPath}`);
  console.log('\nNext: open every screenshot and LOOK at it. Use the -fold images for the 5-second test.');
  console.log('These checks do not compute color contrast and do not replace your eyes.\n');

  if (flags.strict && report.summary.FAIL > 0) process.exit(1);
}

main().catch((e) => {
  console.error(`screenshot.mjs failed: ${e.message}`);
  process.exit(2);
});
