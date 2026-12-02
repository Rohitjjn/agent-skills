#!/usr/bin/env node
import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "playwright";

const HELP = "Usage:\n" +
  "  node screenshot.mjs <url-or-html-path> [--out <directory>] [--label <name>] [--strict]\n\n" +
  "Captures fold and full-page screenshots at 390px, 768px, and 1440px.\n" +
  "Writes a JSON heuristic report. --strict exits non-zero for JS errors or horizontal overflow.\n" +
  "This is not a WCAG conformance or visual-quality certification tool.";

function parseArgs(argv) {
  const result = { target: null, out: "screenshots", label: "", strict: false };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--help" || arg === "-h") return { ...result, help: true };
    if (arg === "--strict") result.strict = true;
    else if (arg === "--out" || arg === "--label") {
      const value = argv[i + 1];
      if (!value || value.startsWith("--")) throw new Error(arg + " requires a value");
      i += 1;
      result[arg === "--out" ? "out" : "label"] = value;
    } else if (arg.startsWith("--")) throw new Error("Unknown option: " + arg);
    else if (result.target) throw new Error("Unexpected extra argument: " + arg);
    else result.target = arg;
  }
  return result;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) {
    console.log(HELP);
    return;
  }
  if (!args.target) {
    console.error(HELP);
    process.exitCode = 2;
    return;
  }

  const targetUrl = /^https?:\/\//i.test(args.target)
    ? args.target
    : pathToFileURL(path.resolve(args.target)).href;
  const outDir = path.resolve(args.out);
  await fs.mkdir(outDir, { recursive: true });
  const prefix = args.label ? args.label + "-" : "";
  const viewports = [
    { name: "mobile", width: 390, height: 844 },
    { name: "tablet", width: 768, height: 1024 },
    { name: "desktop", width: 1440, height: 900 },
  ];

  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  const consoleErrors = [];
  const pageErrors = [];
  const failedRequests = [];
  page.on("console", (message) => {
    if (message.type() === "error") consoleErrors.push(message.text());
  });
  page.on("pageerror", (error) => pageErrors.push(error.message));
  page.on("requestfailed", (request) => {
    failedRequests.push({
      url: request.url(),
      error: request.failure()?.errorText ?? "unknown",
    });
  });

  const report = {
    target: args.target,
    renderedUrl: targetUrl,
    generatedAt: new Date().toISOString(),
    viewportResults: [],
    consoleErrors,
    pageErrors,
    failedRequests,
    notes: [
      "Automated heuristics do not judge visual quality.",
      "This report does not calculate colour contrast or certify WCAG conformance.",
      "Open and inspect every screenshot; manually test primary workflows.",
    ],
  };

  try {
    for (const viewport of viewports) {
      await page.setViewportSize({ width: viewport.width, height: viewport.height });
      await page.goto(targetUrl, { waitUntil: "load", timeout: 45000 });
      await page.evaluate(() => document.fonts?.ready);
      const metrics = await page.evaluate(() => {
        const doc = document.documentElement;
        const images = [...document.images];
        const controls = [...document.querySelectorAll("button, a, input, select, textarea")];
        const unnamedControls = controls.filter((el) => {
          const label = el.getAttribute("aria-label") || el.getAttribute("title");
          const labelledBy = el.getAttribute("aria-labelledby");
          const text = (el.innerText || el.value || "").trim();
          return !label && !labelledBy && !text;
        }).map((el) => el.tagName.toLowerCase() + (el.id ? "#" + el.id : ""));
        return {
          viewportWidth: window.innerWidth,
          documentWidth: doc.scrollWidth,
          horizontalOverflow: doc.scrollWidth > doc.clientWidth,
          documentHeight: doc.scrollHeight,
          imagesWithoutAlt: images.filter((img) => !img.hasAttribute("alt")).map((img) => img.currentSrc || img.src),
          brokenImages: images.filter((img) => img.complete && img.naturalWidth === 0).map((img) => img.currentSrc || img.src),
          unnamedControls,
          documentTitle: document.title,
          lang: doc.lang || null,
        };
      });

      const stem = prefix + viewport.name;
      const foldPath = path.join(outDir, stem + "-fold.png");
      const fullPath = path.join(outDir, stem + "-full.png");
      await page.screenshot({ path: foldPath, animations: "disabled" });
      await page.screenshot({ path: fullPath, fullPage: true, animations: "disabled" });
      report.viewportResults.push({
        ...viewport,
        ...metrics,
        screenshots: [foldPath, fullPath],
      });
    }
  } finally {
    await browser.close();
  }

  const reportPath = path.join(outDir, prefix + "report.json");
  await fs.writeFile(reportPath, JSON.stringify(report, null, 2));
  console.log(JSON.stringify({ ...report, reportPath }, null, 2));

  const hasOverflow = report.viewportResults.some((result) => result.horizontalOverflow);
  if (args.strict && (hasOverflow || pageErrors.length > 0 || consoleErrors.length > 0)) process.exitCode = 1;
}

main().catch((error) => {
  console.error("screenshot.mjs failed: " + error.message);
  process.exitCode = 2;
});
