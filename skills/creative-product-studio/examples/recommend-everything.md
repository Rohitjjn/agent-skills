# Worked example: delegation, uncertainty and a change of mind

## "Recommend everything"

**User:** I want something so my team stops letting the office plants die. Recommend everything and build it.

The studio asks nothing. It states its choices in a few lines and continues.

**Studio:** Here is what I'm building and why, change anything you like. A small phone-friendly web app where each plant has a card with a photo slot, a "watered" button and the next due date. A shared link for the team, with names picked from a short list rather than accounts. The idea: each plant tells you when it is thirsty, so nobody has to remember. Style: warm and plain, with simple leaf drawings and no mascot. Assumptions: a handful of plants, one office, data kept in this browser for the first version; if the team should share it across phones, that needs a small server and I'd ask before adding one.

It then writes the screens and flows, marks the single-browser limitation plainly, and ends with what was built, what was checked and what would need a decision.

Note what the studio did not do: it did not ask which colours, whether to use React, or whether to "proceed to the design phase".

## "Not sure"

**Studio asked:** "Should people have accounts, or just use it?"
**User:** not sure

**Studio:** I'd skip accounts for now: your team opens a link, taps their name once, and starts. It's quicker to try and there is nothing to secure. If you later need to see who did what reliably, we add sign-in then. I'll build it that way unless you prefer otherwise.

The answer is recorded as a reversible assumption in the discovery state, not as the user's requirement.

## A change of mind

After the pilot the user says: "Actually, make it a real phone app, not a web page."

**Studio:** That changes navigation, install and offline behaviour, not the idea, the screens' purpose or the look. A native app needs a framework choice and app-store steps I can't complete for you; an installable web app gives you a home-screen icon and offline use today. I recommend the installable web app and can prepare a native version as a second step. Which do you want?

It patches only what depends on the platform (navigation, icons, offline behaviour, asset sizes, performance budget), marks the old platform decision superseded in the log, and keeps the thesis, voice and palette.

## Partial answers

**User:** `1B, 4 A` to a batch of five.

The studio uses both, infers the low-risk gaps (for example, phone-first because the request mentions phones), lists them in one line, and asks again only about a remaining item that would change what gets built. It does not repeat the questions already answered.

## Gates for this example

Delegation was honoured (no further questions); assumptions were listed and reversible; the limitation that data is local to one browser was stated before the user could rely on it; nothing was published or deployed.
