#!/usr/bin/env node
import fs from "node:fs/promises";
import path from "node:path";
import process from "node:process";

const root = path.resolve("skills/frontend-designer");
const skillPath = path.join(root, "SKILL.md");
const errors = [];
const exists = async (file) => {
  try { await fs.access(file); return true; }
  catch { return false; }
};

if (!(await exists(skillPath))) {
  console.error("Missing skills/frontend-designer/SKILL.md (run from repository root)");
  process.exit(1);
}

const skill = await fs.readFile(skillPath, "utf8");
if (!skill.startsWith("---\n")) errors.push("SKILL.md must start with YAML frontmatter");
const end = skill.indexOf("\n---", 4);
if (end < 0) errors.push("SKILL.md frontmatter is not closed");
const frontmatter = end >= 0 ? skill.slice(4, end) : "";
for (const key of ["name:", "description:", "license:"]) {
  if (!frontmatter.includes(key)) errors.push("Missing frontmatter field: " + key);
}
if (!/^name:\s*frontend-designer\s*$/m.test(frontmatter)) {
  errors.push("Skill name must be frontend-designer");
}

const references = [...skill.matchAll(/references\/([a-z0-9-]+\.md)/g)].map((match) => match[1]);
for (const name of new Set(references)) {
  if (!(await exists(path.join(root, "references", name)))) {
    errors.push("SKILL.md references missing file: references/" + name);
  }
}
for (const required of [
  "NOTICE.md",
  "LICENSE.txt",
  "references/anti-generic.md",
  "references/creativity.md",
  "references/design-direction.md",
  "references/product-interfaces.md",
  "references/interaction-systems.md",
  "references/frontend-engineering.md",
  "references/quality-review.md",
  "references/review-council.md",
  "scripts/screenshot.mjs",
  "tests/prompts.md",
  "tests/evaluation.md",
]) {
  if (!(await exists(path.join(root, required)))) errors.push("Missing required file: " + required);
}

const screenshot = await fs.readFile(path.join(root, "scripts/screenshot.mjs"), "utf8");
if (!screenshot.includes("390") || !screenshot.includes("768") || !screenshot.includes("1440")) {
  errors.push("Screenshot script must cover mobile, tablet, and desktop viewports");
}
if (!screenshot.includes("horizontalOverflow") || !screenshot.includes("pageErrors")) {
  errors.push("Screenshot script is missing expected runtime/layout diagnostics");
}

const prompts = await fs.readFile(path.join(root, "tests/prompts.md"), "utf8");
for (const testName of ["Test A", "Test B", "Test C", "Test D"]) {
  if (!prompts.includes(testName)) errors.push("Missing evaluation prompt: " + testName);
}
if (!prompts.includes("100 points") || !prompts.includes("three independent trials")) {
  errors.push("Evaluation rubric must include scoring and repeated-trial guidance");
}

const notice = await fs.readFile(path.join(root, "NOTICE.md"), "utf8");
if (!notice.includes("Anthropic") || !notice.includes("Apache-2.0")) {
  errors.push("NOTICE.md must preserve upstream attribution and licence provenance");
}
const license = await fs.readFile(path.join(root, "LICENSE.txt"), "utf8");
if (!license.includes("Apache License") || !license.includes("END OF TERMS AND CONDITIONS")) {
  errors.push("Upstream Apache-2.0 licence text is incomplete");
}

if (errors.length) {
  console.error("Frontend Designer validation failed:");
  for (const error of errors) console.error(" - " + error);
  process.exit(1);
}
console.log("Frontend Designer package validation passed.");
console.log("Checked frontmatter, " + new Set(references).size + " referenced docs, required files, viewport diagnostics, evaluation prompts, and attribution.");
