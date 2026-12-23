# Visual pilot and refinement

> **Read when:** about to scale a new design across screens, reviewing rendered output, or iterating after a review. **Produces:** a validated pilot screen, a defect log with severity and evidence, and a stop decision. **Skip when:** QUICK work, or nothing visual is rendered.

## Contents
- [The visual pilot](#the-visual-pilot)
- [Render and capture](#render-and-capture)
- [What to inspect](#what-to-inspect)
- [Machine checks](#machine-checks)
- [The refinement loop](#the-refinement-loop)
- [Protect what already works](#protect-what-already-works)
- [Reviewers](#reviewers)

## The visual pilot

Required at PREMIUM depth and above for interfaces with three or more screens; useful whenever a new visual language is being set.

1. Settle the product and direction, then define just enough tokens for one screen.
2. Pick the screen that stresses the most important decisions of the real product: navigation, primary content, main task, type hierarchy, key controls, primary action, real artwork, component relationships, a meaningful interaction, responsive behaviour and at least one alternate state. For an analytics product that is the dashboard, not the marketing page.
3. Build it (or draw it at the requested level) with real content and real or final-quality art, not grey boxes.
4. Render it, inspect it at the key viewports, list defects, fix them.
5. When the language holds, record it in tokens, components and the DNA, then scale to the other screens.

Do not ask for approval of the pilot unless the user wants approval-based collaboration or a material decision remains open. Show it and continue.

## Render and capture

Start the application locally and confirm it actually renders before judging anything. Capture at the viewports that matter for this product, for example 360×800, 390×844, 430×932, 768×1024, 1366×768, 1440×900 and 1920×1080, plus a width or two between breakpoints, 200 percent zoom, larger system text, landscape on phones, long content and, where relevant, both colour schemes and reduced motion.

If `webapp-testing` is available, its `screenshot_matrix.py` does the matrix. Otherwise, if Playwright is installed:

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    for width, height in [(360, 800), (768, 1024), (1440, 900)]:
        page = browser.new_page(viewport={"width": width, "height": height})
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto("http://localhost:3000")  # the running app, or a file:// URL
        page.wait_for_load_state("networkidle")
        page.screenshot(path=f"shot-{width}.png", full_page=True)
        print(width, "console errors:", errors)
        page.close()
    browser.close()
```

Then open the images and look. Capturing is not inspecting. If you cannot view images in this runtime, say so, rely on machine checks as supplementary evidence only, and mark visual quality unverified. Without any browser tool, review the code against the inspection list, state that nothing was rendered, and tell the user what to check.

## What to inspect

Unexpected horizontal overflow; cropped artwork or clipped type; weak hierarchy or no focal point; poor contrast, including text over art; inconsistent alignment and spacing; clutter or unbalanced empty space; broken or missing components; truncated copy; excess ornament; controls that look interactive and are not; a weak first screen; density that fights the task; phone layouts that are shrunk desktops; missing focus states; animation glitches; and inconsistency between screens (type, radius, colour, voice, artwork).

Interact as a person would: click every control in the core flow, submit empty and invalid forms, use the keyboard, go back, reload, resize, turn on reduced motion, and visit the empty, loading, error and long-content states.

## Machine checks

Supplements to looking, never substitutes: console errors; failed requests; broken local references (`check_assets.py scan`); contrast (`contrast_check.py`); token drift (`token_drift.py`); horizontal overflow, which this page snippet lists:

```js
[...document.querySelectorAll("body *")]
  .filter(el => { const r = el.getBoundingClientRect(); return r.right > innerWidth + 1 || r.left < -1; })
  .slice(0, 20)
  .map(el => el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + (el.classList.length ? "." + [...el.classList].join(".") : ""));
```

## The refinement loop

Implement, render, inspect, list defects, prioritise, correct, verify, and stop when the acceptance criteria are met.

Log each defect with: where, what you observed, severity (blocker: breaks a gate; major: hurts the task or the identity; minor: craft detail), the fix, and the re-check. Fix blockers, then majors, then minors worth the effort. After each fix, re-check the screens it could affect.

| Depth | Passes |
|---|---|
| QUICK | One verification of the change |
| STANDARD | One refinement pass, plus a second if a gate failed |
| PREMIUM | Up to two |
| SIGNATURE and STUDIO | Up to three: function and gates, craft and identity, polish |

Stop when no blocker or major defect remains and the criteria are met, even if passes remain. Another round needs evidence of a meaningful defect. Do not keep reworking a strong design to look thorough, and do not run open-ended self-improvement loops. When passes run out with defects open, report them.

## Protect what already works

Before changing an existing product, record the baseline: tests passing and failing, the core behaviours, screenshots of screens you expect to stay the same. After the change, run the same checks, compare unchanged screens, and report anything that moved. A redesign that loses a feature is a failure, however handsome.

## Reviewers

Look through separate lenses, one at a time: creative direction and originality, visual craft, experience and accessibility, engineering and function. The briefs are `agents/creative-director.md`, `agents/visual-craft-reviewer.md`, `agents/ux-accessibility-reviewer.md` and `agents/engineering-reviewer.md`. When the runtime supports subagents and the depth justifies the cost, run them as independent reviewers with the artefacts and criteria, not your reasoning. Otherwise run the passes yourself, one lens at a time, and label them as self-review; a second pass by the same agent is not independent evaluation. A reviewer reports observable problems with a concrete correction and says "no significant issue" when that is true.
