# Product interfaces, information architecture, and data-rich screens

> Original extension in this skill. See NOTICE.md for the skill's source and licence provenance.

Use this reference for dashboards, admin panels, CRUD tools, operational workspaces, data explorers, internal tools, and multi-screen web applications.

## 1. Model the product before drawing the shell

Identify actors, jobs, objects, relationships, decisions, and risks:
- who uses the product, with what permissions and expertise?
- what are the high-frequency tasks and important occasional tasks?
- what real entities does the product manage or expose?
- how are those objects connected?
- what does a user need to know before taking action?
- what can go wrong, what is reversible, and what requires confirmation?

Build the interface around user jobs and object relationships, not around a list of features supplied by the developer.

## 2. Create the information architecture

For every important screen, define its user and purpose, primary action, information needed for that action, secondary actions, entry and exit paths, and relevant empty/loading/error/permission/populated states.

Choose navigation according to product scope:
- a small product may need a compact top bar or a few tabs;
- a multi-workflow product may need persistent side navigation;
- a focused task may need a stepper or contextual navigation;
- an exploratory product may need search, filters, map/list switching, or linked objects.

Do not add navigation items merely to make a mock application feel complete. Every item should lead somewhere meaningful.

## 3. Choose patterns by job

### Operational dashboard
Users monitor current conditions and decide what needs attention. Put critical exceptions and current workload before decorative trend summaries. Distinguish current values, targets, historical values, and forecasts. Make status and next action explicit. Provide context explaining why an item needs attention.

### Workbench / admin console
Users repeatedly inspect, create, update, and resolve records. Prioritise search, filtering, sorting, selection, bulk action, and detail inspection. Keep the list-to-detail path predictable. Preserve filter and selection context when opening or closing detail views. Confirm destructive or irreversible operations.

### Analytical / scientific explorer
Users explore relationships, filter data, inspect evidence, and compare observations. Make units, time ranges, provenance, and missing values explicit. Filters must change visible data. Offer a clear path from overview to detail and back. Distinguish observed, simulated, estimated, and imported data.

### Customer / relationship manager
Users track people, organisations, conversations, and next steps. Make identity and relationship context easy to scan. Surface latest meaningful activity and next action. Avoid excessive metadata and repeated status pills.

### Storefront / commerce
Users discover, evaluate, compare, and purchase. Make product identity, price, options, availability, delivery, and return information legible. Keep selection and purchase state visible. Never invent scarcity, reviews, ratings, discounts, or social proof.

### Editorial / knowledge product
Users read, search, compare, and retain information. Prioritise reading rhythm, typographic hierarchy, contents navigation, and source context. Keep interactions secondary to content unless discovery is the primary job.

## 4. Design information density deliberately

Density is a product decision, not a style preference.
- **Low density:** broad scanning, onboarding, simple tasks, or high emotional impact.
- **Medium density:** mixed overview and management workflows.
- **High density:** expert workspaces where users compare many records or values.

Match row height, type size, whitespace, and supporting metadata to user expertise and task frequency. Do not make an expert workbench artificially sparse, or a first-time user experience a cramped spreadsheet.

Use hierarchy to guide scanning: primary identifier, key value/status, context, then available action. Align comparable values. Keep units and formats consistent.

## 5. Tables and lists

A good data table answers what a record is, why it matters, and what can be done with it.
- Give columns meaningful names and stable alignment.
- Use consistent date, number, currency, and unit formats.
- Keep row actions discoverable without requiring hover alone.
- Provide understandable sorting and filtering states.
- Support horizontal overflow deliberately on narrow screens, or transform to stacked records when content permits.
- Preserve accessible names for icon-only actions.
- Distinguish selected, focused, hovered, and disabled rows.
- Include useful empty and no-results states with a clear next action.

Avoid excessive columns that force users to decode every row. Put secondary information in detail views or progressive disclosure.

## 6. Charts and metrics

Use a chart only when it answers a real comparison, trend, distribution, or relationship question. Choose encodings that match the data: line for continuous time trends, bars for category comparison, scatter for relationships, and so on.

Label axes, units, legends, and time windows. Do not distort axes or use decorative 3D effects. Do not represent synthetic numbers as live or factual data. Provide a textual summary or accessible data alternative where a chart conveys important information. Keep colour meaning consistent and never encode status by colour alone.

A chart with no decision or question behind it is decoration.

## 7. Screen composition

Build an app shell only when the product needs one: navigation reflecting actual workflows, a page header identifying current location and purpose, a primary action, content regions organised by task and priority, and contextual controls near the content they change.

Do not automatically place a sidebar, four KPI cards, a chart, and a table on every dashboard. Derive each region from the workflow.

## 8. Responsive product behaviour

Do not simply shrink desktop UI. Identify the core mobile task and preserve it. Reorder or collapse secondary information based on task priority. Convert complex tables to a deliberate mobile pattern. Keep primary actions reachable and menus operable by touch and keyboard. Allow maps, timelines, and charts to adapt without hiding essential controls. Test real content lengths, not only short placeholder strings.

At every breakpoint ask: what must remain visible, what can move, what can collapse, and what becomes a separate step?
