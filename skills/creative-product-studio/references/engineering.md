# Engineering

> **Read when:** turning the design into working software: inspecting an existing codebase, choosing a stack or dependencies, building flows and state, handling data, integrations and secrets, setting performance and test expectations, or naming what you delivered. **Produces:** an implementation plan (`assets/templates/implementation-plan.md`), working code, and an honest statement of the completion level reached. **Skip when:** the task is design-only (DESIGN, CONCEPT, BRAND) with no implementation.

## Contents
- [Completion levels](#completion-levels)
- [Inspect before changing](#inspect-before-changing)
- [Choosing the approach](#choosing-the-approach)
- [Dependencies](#dependencies)
- [Creative technology, when justified](#creative-technology-when-justified)
- [Frontend practice](#frontend-practice)
- [Data and persistence](#data-and-persistence)
- [Backend, authentication and security](#backend-authentication-and-security)
- [Integrations and mocks](#integrations-and-mocks)
- [Performance](#performance)
- [Assets in the build](#assets-in-the-build)
- [Testing and evidence](#testing-and-evidence)
- [Deployment](#deployment)
- [Hand-off](#hand-off)

## Completion levels

Name the level you reached, and have the evidence. Do not describe one level as a higher one.

| Level | What it is | Evidence required |
|---|---|---|
| Design spec | Written or drawn decisions | The documents |
| Static mockup | Rendered screens that do not respond | Screenshots or files |
| Interactive prototype | Clickable flows on fixtures | The flow was exercised and works |
| Frontend implementation | Real components and flows, local or fixture data | Build passes, flows exercised, states covered |
| Local working app | Persistence and logic implemented and running locally | Data survives reload or restart, tests or runs recorded |
| Full-stack app | Interface, server, data and authentication running locally | End-to-end flow run, auth and permissions exercised |
| Deployed | Running at a reachable address | A URL that was opened (only when the user asked and authorised it) |
| Production-ready | Deployed plus security review, monitoring, backups, accessibility audit, legal and privacy review | Reports for each; most of these cannot be produced by you alone |

Hardcoding data in a screen is not a backend. Mock authentication is not authentication. A mocked payment is not a payment integration. Say which parts are real and which are stand-ins.

## Inspect before changing

Read the project before you write to it:

- Manifests and lockfiles (language, framework, versions, scripts), configuration for the build, linter, formatter, type checker and test runner.
- Folder structure, naming, component patterns, state management, data fetching, styling method (CSS modules, utility classes, CSS-in-JS, plain CSS), token and theme files, asset folders.
- Routes and entry points, environment variables (names only), the README and contributing notes.
- Version-control state (`git status`, recent history) so you know what is already in flight.
- The existing tests: run them first and record the baseline, including failures that already exist.

Follow what you find. Use the existing styling method, component patterns and naming. Keep the diff minimal and focused: do not reformat unrelated files, rename things you were not asked to, or upgrade dependencies on the side. Ask before adding a dependency to an existing project unless it is trivial and clearly in scope.

## Choosing the approach

Match the technology to the requirement, not to fashion.

| Situation | Reasonable choice |
|---|---|
| A single page or small interactive piece | HTML, CSS and a little JavaScript; one file if it will be shared |
| A claude.ai artifact or similar single-file deliverable | A single self-contained file, or the artifact tooling if the user asks for a complex one |
| Multi-screen app with routing and shared state | A framework that matches the project or the user's stack |
| An existing codebase | Whatever it uses |
| Content site with little interactivity | Static generation or plain HTML |
| Creative coding or generative art | Canvas or WebGL, with a static fallback |
| Rich animation | CSS and the Web Animations API first; a library when sequences get complex |
| 3D | Three.js (or a wrapper) only if depth carries meaning |
| Stateful animated characters | Layered SVG with CSS, or Rive if its authoring tool is available |

If the user names a stack ("Vue and Tailwind", "Django templates"), use it. Do not impose React, a CSS framework or a build tool.

## Dependencies

Every dependency is a cost: size, maintenance, licence, supply-chain risk. Add one only when it solves something expensive to hand-write (dates and time zones, PDF generation, accessible drag and drop, rich text, large charts), no native or CSS option exists, the licence fits, and it is maintained and replaceable. Record why in the implementation plan. Prefer one capable tool to three overlapping ones. If the project already declares dependencies that are not installed, install them with its package manager and lockfile in a local environment; never use `sudo` or system-wide changes, and do not add packages just to make verification easier. Avoid version-specific claims unless you checked the documentation for that version.

## Creative technology, when justified

| Tool | Justified when | Not when |
|---|---|---|
| SVG and CSS | Most illustration, icons, simple motion | You need thousands of moving objects |
| Canvas | Generative or particle art, custom drawing | A static image would do |
| WebGL, Three.js, React Three Fiber | Real depth or an immersive scene | Decoration; a tool users open daily |
| Lottie | Playing a designed animation from After Effects | Interactive, stateful behaviour |
| Rive | Interactive characters with state machines, if you can author the files | You cannot produce `.riv` files |
| Motion or GSAP | Complex sequencing or gesture-driven physics | A few transitions |
| Web Audio | Real sound design | A single optional chime (an audio element will do) |

Check current documentation before relying on a library's API. Provide a static fallback for anything heavy.

## Frontend practice

- Semantic HTML first; components with clear props; state kept as close to where it is used as practical; derived state computed, not stored.
- Real flows: forms that validate and submit, navigation that routes, lists that load, filter and paginate.
- Loading, empty, error and success states for every data-bearing view (see `experience-design.md`).
- Styling from tokens through custom properties; container queries for components; logical properties for direction; `prefers-reduced-motion`, `prefers-color-scheme` and `prefers-contrast` honoured.
- Images with dimensions and lazy loading, fonts subset with fallbacks, code split by route when the app is large enough to benefit.
- Internationalisation infrastructure from the start if more than one language is possible (strings outside layout code, `Intl` formatting).
- Error boundaries or the framework's equivalent, so a failed component does not blank the app.
- Keep the code readable. Comments explain why, not what; names reflect the domain.

## Data and persistence

Model first: the entities, who owns them, what is sensitive, how long they live, how they leave (export, delete). Then choose storage to match:

| Need | Option |
|---|---|
| Preferences that do not matter if lost | Local storage on the device |
| Offline-first or larger local data | IndexedDB, with a clear sync and conflict policy |
| Data across devices or people | A server database behind an API |
| Static content | Files in the repository |

Check that the environment you deliver into supports browser storage; some sandboxes and embedded views do not. Do not store secrets or personal data in client storage. If data is lost on reload, say so. Provide export and import for local-first products so people can leave or move.

## Backend, authentication and security

Add a backend only for a user-visible requirement a client cannot meet (see the decision procedure). When you do: validate input at the boundary, use parameterised queries, return consistent error shapes, log without sensitive data, use migrations for schema changes, keep secrets in environment variables and provide a `.env.example` with names only, and apply least privilege to every credential.

Use established authentication libraries or services. Never write your own cryptography. If you must store passwords, use a modern password hash (argon2id, bcrypt or scrypt). Use secure session handling (HttpOnly, Secure, SameSite cookies or well-reviewed tokens), CSRF protection where cookies are used, rate limiting on sensitive endpoints, and authorisation checks on the server for every protected action. Treat all client input as untrusted and encode output. Secrets never go in frontend code, which is public.

For payments, use the provider's hosted fields or checkout so card data never touches your servers, verify webhook signatures, and work in test mode until the user supplies and authorises live credentials.

## Integrations and mocks

When a real integration needs keys, accounts, contracts or approvals you do not have, build an adapter behind a clear interface and a mock behind it, so swapping in the real one is one change. Label mocks in the code (`Mock` in the name), in the README ("What is real and what is mocked"), and, for anything a person could mistake for real, in the interface (a visible demo badge). Never present a mock as a finished integration. Real bank connections, payment processing, identity checks and messaging usually need provider agreements and review; say so and do not simulate compliance.

Do not use paid services or make external calls the user has not authorised.

## Performance

Set budgets at the start and measure at the end, on a throttled mid-range configuration, not your fast machine.

- Web vitals thresholds commonly treated as "good" (at the 75th percentile): Largest Contentful Paint at most 2.5 s, Interaction to Next Paint at most 200 ms, Cumulative Layout Shift at most 0.1. Verify the current thresholds before quoting them.
- Keep the initial JavaScript small; a few hundred kilobytes compressed is already heavy for low-end phones. Defer what is not needed for the first screen.
- Fonts: one or two families, subset, `font-display` set, metric-compatible fallback. Images: right size, modern format, lazy below the fold.
- Animation: transform and opacity, pause off-screen, test with CPU throttling (`motion-and-sensory.md`).
- Report numbers you measured and the conditions. Do not report numbers you did not measure.

## Assets in the build

Place assets where the project's tooling expects them, name them by the manifest, optimise before commit, and reference them through components or imports so broken paths fail the build. After adding assets run `python scripts/check_assets.py scan .` and `python scripts/check_assets.py manifest FILE --root .`.

## Testing and evidence

- Run the project's existing checks before you start and after you finish; record both.
- Test logic with unit tests, components with the project's component test setup, and the core flow end to end (a browser test for the main journey is worth more than many shallow tests).
- Add automated accessibility checks (such as an axe-based test) as a supplement; they catch only a portion of problems, so do the keyboard and screen-reader-basics pass by hand.
- If no test runner exists, add the smallest useful one or write a documented manual verification script, and say which you did.
- A syntax check or a command that failed to start is not a test. If a check cannot run, say which one and why.

## Deployment

Do not deploy, publish, push or purchase hosting unless the user asked and authorised it. If asked, confirm the target and the cost, use their credentials through their own mechanism, never print or commit secrets, and open the deployed URL to verify before you claim it works. Otherwise provide clear instructions to run and deploy.

## Hand-off

Leave a README with how to install, run, test and build, the environment variables by name, what is real and what is mocked, known limitations, and where the design decisions live (the DNA). Keep file structure predictable. Report the completion level, what ran, what did not, and what remains.
