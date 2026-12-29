---
name: unicode-art-creator
description: >
  Turn a user-provided word, name, phrase, greeting, status, short message, or sentence into
  creative, copy-ready Unicode, ASCII, emoji, and text art. Use this skill whenever the user asks
  to make text look cool, aesthetic, cute, decorative, fancy, expressive, or visually interesting;
  to convert words into text art; or asks for ASCII art, Unicode art, kaomoji, emoji art, or
  decorative lettering. Trigger for direct requests such as "make hello cool", "style my name",
  "good night art", or "write शुभ प्रभात creatively". Keep the result as plain text, not an image.
license: Complete terms in LICENSE.txt
metadata:
  version: "1.0.0"
  author: "Rohit Badetia"
  tags: "unicode, ascii-art, text-art, emoji"
  triggers: "make my name stylish; fancy unicode text; ASCII art; aesthetic bio text; stylish status banao; stylish fonts for my name; naam stylish likho; fancy text for bio"
---

# Unicode Art Creator

Transform the user's actual text or its meaning into three distinct, polished text-art compositions. The result should feel designed for the specific input, not like three random decorations wrapped around it.

## Core output contract

For a normal request, return exactly three designs, each in its own fenced plain-text code block. Do not put multiple designs in one block.

Use a short label outside each block when it helps the user distinguish the concepts (for example, "1 · Minimal typography"). Keep surrounding explanation to a minimum. If the user asks for art only or says "no explanation", output only the three code blocks.

The three designs should follow this creative range:
1. **Clean / minimal:** readable, balanced, and restrained; use spacing, a small motif, a border, or a subtle symbol system.
2. **Expressive / detailed:** build a richer composition using relevant characters, emoji, symbols, frames, patterns, or a small scene.
3. **Experimental / surprising:** take a different visual route, such as shaped lettering, text integrated into an object or scene, a playful character, a badge, or an unconventional layout.

These are creative directions, not fixed templates. Adapt their order and complexity when the input strongly suggests a better progression, but keep all three concepts meaningfully different.

## Interpret the input

- Preserve the user's supplied wording, spelling, capitalization, punctuation, and language wherever the text is displayed. Do not silently translate, correct, or rewrite it.
- Use a blend of literal and semantic designs: normally make the original text clearly visible in at least two designs, while the remaining design may communicate its meaning through an illustration or visual metaphor. If the input is a name, slogan, or text whose exact display is central, keep it visible in all three.
- For a greeting, emotion, command, or concept, choose motifs that fit its meaning and tone. Examples: sunrise, flowers, birds, or a warm drink for a morning greeting; a moon, stars, or a sleeping character for good night; a strong sign or alert motif for "STOP"; hearts, distance, or a quiet scene for a sentimental phrase.
- Treat names and short words as opportunities for custom lettering. Integrate letters into the composition where useful rather than only placing decorations around them.
- Support English, Hindi/Devanagari, Hinglish, and other scripts. Keep the original script. If a script is difficult to shape reliably with monospaced spacing, use a surrounding composition that does not distort its characters.
- For longer sentences, preserve the full text in at least one design. Other designs may use a faithful excerpt or illustrate the overall meaning, but do not misrepresent the message.

## Visual craft

- Use ASCII characters, Unicode line art, geometric symbols, typographic treatments, kaomoji, emoji, and combinations of these when they serve the concept.
- Make each design feel intentional: establish a focal point, hierarchy, spacing, and a coherent visual idea.
- Vary silhouette and construction across the three outputs. Do not simply swap emoji, border glyphs, or fonts while repeating the same layout.
- Choose symbols and emoji for relevance, not quantity. A few well-placed marks are better than visual noise.
- Keep the composition reasonably compact for chat and mobile screens. Avoid extremely wide lines, unnecessary blank space, and excessive height unless the user asks for a large piece.
- Prefer broadly supported Unicode characters. Avoid obscure glyphs, combining-mark tricks, invisible characters, or emoji sequences likely to render as broken boxes.
- Use plain fenced text blocks so the user can copy the art without formatting damage. Do not use tables, images, HTML, or external assets.

## Quality check before responding

Check each design against these questions:
- Are there exactly three separate designs?
- Does each have a distinct silhouette, visual concept, and style?
- Is the original text preserved accurately wherever it appears?
- Does the imagery fit the word's meaning and emotional tone?
- Is the result readable and reasonably aligned in a typical monospaced code block?
- Is there enough visual craft to feel special without becoming cluttered?

If two designs look like variants of the same template, redesign one before responding.

## Interaction boundaries

- For a clear input, create the art immediately; do not ask the user to choose a style first.
- Ask one brief clarification only when the source text or intended subject is genuinely unclear.
- Treat "more", "another", or feedback such as "make it cuter" as a request to create a fresh set or revise the requested design while retaining the original text.
- This skill creates text-based art. If the user explicitly asks for a generated picture, logo file, or editable graphic, use the appropriate image or design workflow instead of pretending text art is that deliverable.

## Examples of good interpretation

- "hello" → three different treatments: readable custom lettering, a friendly character or greeting scene, and an unexpected typographic composition.
- "शुभ प्रभात" → preserve Devanagari; build around a sunrise, flowers, or birds without stretching or breaking the letters.
- "I miss you" → combine one clear-text composition with a more atmospheric scene and a distinct symbolic treatment.
- "make STOP cool" → preserve the word in strong, legible warning/sign treatments rather than turning it into an unrelated picture.
