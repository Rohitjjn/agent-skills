# Question bank

> **Read when:** you have decided to ask and need questions that fit this product and this request type. **Produces:** a tailored batch of 3 to 6 questions (fewer when more is known). **Skip when:** you can decide instead; the test is in `discovery-protocol.md`. Treat everything here as patterns to adapt, never as a form to paste.

## Contents
- [How to use the bank](#how-to-use-the-bank)
- [Dimensions and the unknown behind each](#dimensions-and-the-unknown-behind-each)
- [Patterns by request type](#patterns-by-request-type)
- [Jargon in plain words](#jargon-in-plain-words)
- [The creative-autonomy question](#the-creative-autonomy-question)
- [Dialogue 1: expense app (English)](#dialogue-1-expense-app-english)
- [Dialogue 2: developer tool (English, three questions)](#dialogue-2-developer-tool-english-three-questions)
- [Dialogue 3: children's reading app (Hinglish)](#dialogue-3-childrens-reading-app-hinglish)
- [Dialogue 4: existing project after inspection](#dialogue-4-existing-project-after-inspection)
- [Dialogue 5: nothing to ask](#dialogue-5-nothing-to-ask)

## How to use the bank

1. Write down what you already know, from the message, attachments and the project.
2. Find the two to five unknowns that would most change the product. Use the dimension table.
3. For each, write a question whose options come from this product's real choices. Add a recommended option with a reason that mentions this product.
4. Cut any question whose answer would not change what you build.

Different products must get visibly different questions. If your batch for a meditation app could be pasted onto a trading dashboard, you wrote a form, not a conversation.

## Dimensions and the unknown behind each

Pick only the dimensions that change the result.

| Dimension | The decisive unknown | Often better to infer or decide |
|---|---|---|
| A. Purpose | What should a person achieve, and what is the one core action? | The product's category |
| B. Audience | Who, how experienced, in what situation, in which languages, with which access needs? | Typical devices for that audience |
| C. Platform and scope | Web, installed app, mobile, desktop; design only, prototype, working app, full-stack? | Responsive behaviour, framework |
| D. Function | Which two or three features make version 1 worth using; real integrations or manual data; accounts; saving; offline? | Secondary features, state coverage |
| E. Brand | Is there a name, identity, assets or references to respect? How original should this be? Things to avoid? | Palette, typography, layout |
| F. Emotion and creative range | Calm or energetic, restrained or expressive, character-led or not, premium or friendly? | Motion details, illustration technique |
| G. Constraints | Existing stack and repo, deadline, devices, performance, privacy, accessibility obligations, budget for paid services | Conventions already visible in the code |
| H. Autonomy | Preserve, improve, recommend, explore, or take full creative responsibility? | Nothing: ask when the request does not say |

## Patterns by request type

**New product from an idea.** Ask: the main outcome (A), who it is for (B) when the idea does not say, the feeling (F), the first-version scope (D), what to deliver (C). Typical: "What should people mainly achieve?", "What should it feel like?", "How real should the first version be?"

**Redesign of an existing product.** Inspect first. Ask: how far to go (keep layout and refresh the visual layer, rework key flows, or rethink), what must not change (E, G), which screens matter most, and what is wrong today in the user's words. Never ask what the product does.

**Extension of an existing project.** Usually zero questions: read the DNA, tokens and code. Ask only about the new feature's intent or a choice the existing system cannot answer.

**UI-only implementation.** Ask: where the data comes from now (fixtures, an API that exists, to be defined), the target devices, whether an existing design or style must be matched. Do not ask about backend.

**Brand or identity creation.** Ask: what the product or organisation does for whom, three words for how people should describe it, three things it must not feel like, where the identity will appear (app, print, social), any name or mark that already exists.

**Creative artwork.** Ask: where it will be seen and at what size, the feeling, whether it must hold text, hard constraints (colours, formats, print), whether it is a one-off or a series.

**UI and UX audit.** Ask at most: what bothers you or your users most, what is off-limits, who the main user is. Then audit; do not edit unless asked.

**Full-stack application.** Ask: accounts and who can see what, where data must live, real integrations versus mocks, hosting expectations, anything legal or regulated. State what you will mock if keys or approvals are missing.

**Website.** Marketing site: the single action a visitor should take, proof you really have, tone. Editorial or portfolio: the work or content to feature, how personal the voice is, how experimental it may be. Do not invent testimonials or logos.

**Mobile application.** Ask: native or installable web, one-handed or seated use, offline needs, notifications (user-scheduled, event-driven or none), store requirements.

**Non-technical user.** Offer outcomes, not mechanisms: "Should it remember things between visits, even on another phone?" rather than "Do you need a database?" Recommend an option in every question.

**Expert user.** Use their vocabulary, ask fewer questions, and put constraints first: stack, conventions, performance budgets, testing expectations.

**User who delegates.** Ask nothing, or one question that guards a blocking risk (payments, accounts, sensitive data). Say what you decided.

## Jargon in plain words

| Instead of | Offer |
|---|---|
| Dense versus airy layout | "See lots at once" or "One calm thing at a time" |
| Minimal versus maximal | "Quiet and simple" or "Rich and full of personality" |
| Skeuomorphic, neumorphic, brutalist | Describe the feel: "like paper and objects", "raw and bold" |
| Onboarding flow | "How should a new person get started: a quick tour, straight in, or a first task?" |
| Gamification | "Should progress feel like a game, a journey you can see, or stay out of the way?" |
| Authentication | "Should people have accounts, or just use it?" |
| Persistence and sync | "Should it remember things, and on more than one device?" |
| Dark mode | "Should it also have a night look?" |
| PWA versus native | "Installed from the app store, or opened from a link and added to the home screen?" |
| Design tokens | Never ask: it is your job |

## The creative-autonomy question

When the request does not say how much freedom you have, ask once:

1. Keep my direction exactly as I described it.
2. Improve my direction but respect it.
3. Recommend the best direction for my product.
4. Show me a few directions before building.
5. Take full creative responsibility and surprise me.

Skip it for an extension or when the user has already said "you decide" or "keep my design".

## Dialogue 1: expense app (English)

**User:** I want to build an expense-tracking app for college students. Make it beautiful and not boring.

**Studio:** I'll shape this into a money tool students actually enjoy opening, not a generic finance dashboard. A few quick choices will get it right. Reply with letters, write your own answer, or say "recommend everything".

1. What should students mainly achieve?
   A. Track everyday spending. B. Stay inside a monthly budget. C. Split costs with friends. D. Understand and improve spending habits. E. Recommend the best mix (my pick: B plus a light version of C, since shared rent and meals are the real friction). F. Something else.
2. Where should it work?
   A. Phone-first web app they can add to the home screen. B. Native phone app. C. Phone and laptop. D. Recommend (my pick: A, fastest to put in students' hands).
3. What should it feel like?
   A. Friendly and encouraging. B. Clean and premium. C. Playful and expressive. D. Calm and reassuring. E. Recommend for this audience (my pick: D with a little of A; money anxiety is common). F. Surprise me.
4. How real should the first version be?
   A. Typed-in expenses. B. Import a statement file. C. Real bank connections. D. Recommend the safest start (my pick: A, then B; bank connections need provider agreements and security review).
5. What should I deliver?
   A. Product and visual design only. B. Interactive prototype. C. Working app that saves data. D. Full-stack with accounts. E. Recommend (my pick: C).

**User:** `1B, 2 Recommended, 3 D, 4 you decide, 5 C`

**Studio:** Got it. I'm building a phone-first budgeting app with a calm, reassuring feel, starting with typed-in expenses and saving data on the device. Assumptions: no accounts, no bank connection, currency set in settings. Tell me anything to change; I'm starting on the direction and a first screen.

## Dialogue 2: developer tool (English, three questions)

**User:** Build me a small web tool where I can paste JSON and explore it. Make it feel good to use.

**Studio:** A keyboard-first explorer that stays out of your way. Three questions, since the rest is craft:

1. Where does the data come from?
   A. Pasted by hand. B. Dropped as files, sometimes large. C. Fetched from URLs. D. Recommend (my pick: A and B, and keep it all local so nothing is uploaded).
2. What matters most when you use it?
   A. Speed and keyboard control. B. Seeing structure at a glance. C. Searching and filtering. D. Recommend (my pick: A with B).
3. Who else will use it?
   A. Just me. B. My team, so it should be shareable by link. C. Public. D. Recommend (my pick: A, with copy-link left for later).

No mood, palette or mascot questions: for this product they are the studio's decisions, and restraint is the likely direction.

## Dialogue 3: children's reading app (Hinglish)

**User:** Mujhe bachchon ke liye Hindi aur English kahaniyon ka app banana hai. Bahut sundar ho, aur bachchon ko pasand aaye.

**Studio:** Idea achha hai: ek aisa reading app jo bachche aur mummy-papa saath mein use karein. Kuch chhote sawal, taaki main sahi product bana sakoon. Aap letters se jawab de sakte hain (jaise 1B), apne shabdon mein likh sakte hain, ya bol sakte hain "sab recommended".

1. Bachche ki umar kya hogi?
   A. 4 se 6 saal (abhi padhna seekh rahe). B. 6 se 9 saal (chhoti kahaniyan padh lete hain). C. 9 se 12 saal. D. Recommend karo (mera pick: B, kyunki yahin reading ki aadat banti hai).
2. Kahani kaun padhega?
   A. Bachcha akela. B. Bachcha aur mummy-papa saath mein. C. Dono tarah. D. Recommend karo.
3. App ka mood kaisa ho?
   A. Shaant aur pyaara. B. Masti bhara aur rangeen. C. Seedha aur simple. D. Recommend karo (mera pick: A, taaki padhai pressure jaisi na lage). E. Surprise me.
4. Bachche ko progress kaise dikhe?
   A. Points aur badges. B. Kuch jo dikhe ki kitna padha, jaise ek ghonsla bharta jaye. C. Kuch nahi, bas kahaniyan. D. Recommend karo (mera pick: B, bina score ya dabav ke).
5. Pehle version mein kya chahiye?
   A. Sirf design. B. Chalta hua prototype. C. Poora app, data phone mein save ho. D. Recommend karo.

**User:** `1B, 2B, 3 recommended, 4 B, 5 tum decide karo`

**Studio:** Samajh gaya. Main 6 se 9 saal ke bachchon aur unke mummy-papa ke liye ek shaant, pyaara reading app bana raha hoon, jisme progress ek ghonsle ki tarah dikhega, bina points ya streak ke. Maine maana hai: phone par chalega, sound shuruat mein band rahega, aur bachchon ke liye koi account nahi hoga. Kuch badalna ho to bataiye; main direction par kaam shuru kar raha hoon.

Note how the questions changed: age, who reads, and pressure-free progress mattered here, and none of them appeared for the expense app.

## Dialogue 4: existing project after inspection

You have read the repository: a server-rendered app, a stylesheet built on a common component framework, fourteen pages, no tokens, one dashboard that most routes lead to.

**Studio:** I've been through the project. It's a server-rendered app with about fourteen pages, and the dashboard is where most of it connects. Two things I can't tell from the code:

1. How far should the redesign go?
   A. Keep layout and navigation, refresh the visual layer. B. Also rework the two or three busiest flows. C. Recommend (my pick: A, then B for the dashboard, since it carries most of the traffic).
2. Is there anything that must not change?
   A. Existing colours and logo. B. URLs and page structure. C. Both. D. Nothing. E. Something else.

Nothing about what the product does, which stack it uses, or which pages exist: all of that was read, not asked.

## Dialogue 5: nothing to ask

**User:** Build a single-page invoice generator for freelancers in React with Tailwind. Fields: client, line items, tax rate, notes. Export to PDF. Calm, professional, no illustrations.

**Studio:** The brief is complete, so I'm building rather than asking. Assumptions: amounts in one currency chosen in settings, data saved in the browser, PDF made on the device, no accounts. I'll tell you if the PDF export needs a library that changes your dependencies.
