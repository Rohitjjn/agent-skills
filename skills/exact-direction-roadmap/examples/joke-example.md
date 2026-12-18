# Example walkthroughs: Light vs Deep

These examples demonstrate proportionality. A tiny, low-stakes request should not become a long
interview; a project with meaningful uncertainty deserves a full roadmap.

## Example A — Light: a joke with a specific purpose

**User:** "Mera mood kharab hai. Samay Raina jaisa humour pasand hai. Koi aisa joke sunao jo mood better kar de."

### Intake

- **Restatement:** Find and tell a joke suited to the user's mood and humour preference.
- **Depth:** Light — low cost, easy to redo.
- **Known context:** User likes Samay Raina's style and wants mood-lifting humour.

### Questions

1. "Dark/roast humour chalega, ya clean observational humour?"
2. "Hindi/Hinglish mein chahiye?"
3. "Short punchline ya thoda setup wala joke?"

Do not ask for a biography, a detailed mood analysis, or a formal success-criteria workshop.

### Mini-roadmap

1. Use the stated humour preference and boundaries to select a suitable direction.
2. If external examples are requested, search reliable public sources; do not invent attribution.
3. Choose one short joke and check that it respects the user's boundaries.
4. Tell it; if it misses, adapt based on feedback.

**Main risk:** Misreading the user's taste. **Fallback:** Ask what felt off and change the humour style.

**Gate:** "Ye direction theek hai? Go, ya koi correction?"

The point is not that every joke needs a roadmap. This example is appropriate only because the user asked
for a researched, taste-dependent selection; a plain "tell me a joke" should normally be answered directly.

## Example B — Deep: build a web application

**User:** "Mujhe ek web app banani hai jo students ko typing practice karaye."

### Intake

- **Restatement:** Define and plan a student typing-practice web app.
- **Depth:** Deep — multiple platforms, product choices, content, persistence, testing, and likely
  multi-session implementation.

### WHAT questions

1. "Perfect app mein student kya-kya kar paayega — practice, timed tests, lessons, progress tracking?"
2. "Target users kaun hain, aur Hindi/English ya kisi specific keyboard layout ki zarurat hai?"
3. "Tumhare paas existing repo, content, hosting, database, ya design references hain?"
4. "Mobile, desktop, ya dono? Kaun-se tools aur budget available hain?"
5. "Kya explicitly nahi banana, aur done hone par kaun-sa test prove karega ki app ready hai?"

After answers, write a WHAT Summary and ask for confirmation.

### WHY questions

1. "Ye app kyun chahiye — personal practice, coaching centre, paid product, ya exam preparation?"
2. "Agar app successful ho, student ya business ke liye kya badlega?"
3. "Pehle koi version banaya? Kya generic, confusing, slow, ya unreliable laga?"
4. "Aisa kya ho jo tum result dekhkar turant reject kar do?"

Then produce a WHY Summary, measurable SC criteria (for example: a learner can complete a timed test,
see correct speed/accuracy, and recover progress after refresh), and explicit failure conditions.
Ask the user to confirm.

### HOW research and resource fit

Research keyboard/input handling, browser compatibility, persistence options, accessibility, and relevant
exam formats. Inspect the actual repository and hosting constraints before selecting architecture.
Compare options against the user's devices, budget, skill level, and existing tools. Mark unresolved
questions (such as offline behavior or multi-device sync) as experiments with pass/fail rules.

### Roadmap shape

A possible sequence after confirmation might be:
1. Audit the existing repository and record the baseline.
2. Validate typing input behavior with a small prototype.
3. Confirm the data model and persistence strategy.
4. Implement the core timed-test flow.
5. Add progress, recovery, and account behavior.
6. Test keyboard layouts, browsers, screen sizes, and failure cases.
7. Deploy only after the user approves the release.

Each step must be expanded with exact files, commands, expected outputs, verification, and fallbacks.
The list above is illustrative, not a substitute for repository inspection or research.

### Review gate

Summarize the proposed stages, open risks, and exact roadmap path. Ask the user to approve or correct it.
Do not begin implementation until approval. After approval, report checkpoint evidence and test every
success criterion; distinguish passed from unverified.
