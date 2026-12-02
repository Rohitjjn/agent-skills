# Frontend engineering discipline

> Original extension in this skill. See NOTICE.md for the skill's source and licence provenance.

Engineering quality is part of interface quality. Keep the implementation understandable, testable, and compatible with the project.

## 1. Respect the codebase

Before editing, inspect framework, build tool, routing, package scripts, browser targets, components, design tokens, CSS strategy, data fetching, state ownership, persistence, tests, lint rules, assets, fonts, and icon libraries.

Prefer extending a working architecture over replacing it. Avoid broad refactors during focused design work.

## 2. Design tokens and component boundaries

Create or extend tokens for concepts that genuinely recur: semantic colour roles, typography, spacing, radii, borders, elevation, motion timing, layering, and focus treatment.

Use semantic tokens rather than spreading raw hex values and unrelated magic numbers across components. Avoid building a large design system for a single disposable page.

Component boundaries should reflect meaningful reusable behaviour or structure. Do not split every wrapper into a component, and do not duplicate complex patterns across screens.

## 3. CSS and layout reliability

- Prefer simple, low-specificity selectors and a clear ownership model.
- Avoid global element rules that unintentionally alter component spacing or controls.
- Avoid !important as a styling strategy.
- Use grid for two-dimensional structure, flex for one-dimensional alignment, and normal flow for content.
- Set sensible min-width and min-height constraints in nested grid/flex layouts.
- Prevent overflow at the source; do not hide broken layouts with overflow-x hidden.
- Use responsive units and content-driven breakpoints where appropriate.
- Reserve image and media dimensions to reduce layout shift.
- Test long titles, long labels, missing images, empty datasets, and large numbers.

## 4. State and data

Keep a clear source of truth for shared state. Make loading, error, empty, and success states explicit. Avoid hard-coded values that contradict one another across widgets. Label mock or generated data as demonstration data.

Do not imply a real API, authentication, payment, upload, or persistence layer exists when it does not. Use local storage only for appropriate non-sensitive local preferences or demo persistence; never store credentials or sensitive user data in it. For forms and destructive actions, preserve data and provide recovery where practical.

## 5. Dependencies and assets

Before adding a package or external asset, establish what capability it enables, whether the project already has an equivalent, API/version compatibility, maintenance and bundle cost, licence and attribution requirements, and fallback behaviour.

Prefer native browser APIs and existing dependencies when they meet the need. Avoid loading full UI frameworks or chart libraries for one small feature.

## 6. Performance and resilience

Avoid unnecessary client-side JavaScript and heavy animation. Load large or below-the-fold assets appropriately. Use responsive image sources and modern formats where supported. Avoid layout shifts caused by fonts, images, or inserted content. Keep interactions responsive; do not block the main thread with avoidable work. Handle failed images, missing data, and network errors gracefully.

For field Core Web Vitals, use current good thresholds as goals: LCP at or below 2.5 seconds, INP at or below 200 milliseconds, and CLS at or below 0.1 at the 75th percentile. Lab checks are useful diagnostics but are not the same as field measurements. See https://web.dev/articles/defining-core-web-vitals-thresholds.

## 7. Tests that reflect user behaviour

Prefer testing user-visible outcomes over implementation details. Use role- and label-based locators where the test framework supports them. Keep tests isolated and deterministic, and control mock data and external dependencies. See https://playwright.dev/docs/best-practices.

For a visual task, test the interaction that matters—not only whether a component renders. Submit a form and verify the confirmation, change a filter and verify results, or open a detail view and verify its content and return path.
