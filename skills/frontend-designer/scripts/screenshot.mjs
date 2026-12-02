#!/usr/bin/env node
import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "playwright";

const args = process.argv.slice(2);
const target = args.find((arg) => !arg.startsWith("--"));
const labelIndex = args.indexOf("--label");
const label = labelIndex >= 0 ? args[labelIndex + 1] : "";
if (!target || (labelIndex >= 0 && !label)) {
  console.error("Usage: node screenshot.mjs <url-or-html-path> [--label name]");
  process.exit(2);
}
const url = /^https?:\/\//i.test(target)
  ? target
  : pathToFileURL(path.resolve(target)).href;
const outDir = path.resolve("screenshots");
await fs.mkdir(outDir, { recursive: true });
const prefix = label ? `${label}-` : "";
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ deviceScaleFactor: 1 });
const consoleErrors = [];
const imagesWithoutAlt = new Set();
const overflow = {};

page.on("console", (msg) => {
  if (msg.type() === "error") consoleErrors.push(msg.text());
});
page.on("pageerror", (error) => consoleErrors.push(error.message));

try {
  for (const width of [375, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto(url, { waitUntil: "load", timeout: 30000 });
    await page.evaluate(() => document.fonts.ready);
    const issues = await page.evaluate(() => ({
      overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
      images: [...document.images]
        .filter((image) => !image.hasAttribute("alt"))
        .map((image) => image.currentSrc || image.src || "(image without source)"),
    }));
    overflow[width] = issues.overflow ? "yes" : "no";
    issues.images.forEach((src) => imagesWithoutAlt.add(src));
    const stem = `${prefix}${width}`;
    await page.screenshot({ path: path.join(outDir, `${stem}-fold.png`) });
    await page.screenshot({
      path: path.join(outDir, `${stem}-full.png`),
      fullPage: true,
    });
  }
} finally {
  await browser.close();
}
console.log(JSON.stringify({
  consoleErrors,
  horizontalOverflow: Object.values(overflow).includes("yes") ? "yes" : "no",
  horizontalOverflowByViewport: overflow,
  imagesWithoutAlt: [...imagesWithoutAlt],
}, null, 2));
