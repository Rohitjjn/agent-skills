---
name: internal-comms
description: Write internal communications in a company's own formats - 3P updates (Progress, Plans, Problems), company newsletters, FAQ roundups, status reports, leadership updates, project updates and incident reports. Use whenever the user asks for an internal update, announcement, newsletter, FAQ or post-incident write-up, even if they don't name the format. Includes format guides, a plain-writing guide, and a lint for the stock phrases that make internal writing read as machine-written.
license: Complete terms in LICENSE.txt
---

# Internal Communications

Internal messages are read by busy people who share some context and want three things: what changed, what it means for them, and what they need to do. The test of a good one is that a reader can act on it after a minute.

## Process

1. **Identify the type and load its guide** from `examples/`:
   - `3p-updates.md`: Progress, Plans, Problems team updates
   - `company-newsletter.md`: company-wide newsletters
   - `faq-answers.md`: the questions people keep asking, answered
   - `status-update.md`: status reports, project updates, leadership updates
   - `incident-report.md`: post-incident write-ups
   - `general-comms.md`: anything else (it starts by asking about audience, purpose and tone)

   The guides are defaults. If the user supplies a template or past examples, follow those instead.
2. **Gather the facts.** Use the tools you have (chat, email, docs, calendar), otherwise ask. Use real names, dates, numbers and links. Never invent a metric, a quote or a date: if a number is missing, say what is missing.
3. **Draft in the guide's format.**
4. **Edit for plain writing** with `references/plain-writing.md`. For anything longer than a few lines, run `python scripts/prose_lint.py draft.md` and fix what it flags, or keep the flagged item on purpose. (`--max-emoji 1` for the 3P format.)
5. **Hand it over** with a line on anything you couldn't verify or had to assume.

If the type doesn't match any guide, ask about the audience, the purpose and the tone before writing.
