# Art direction and assets

> **Read when:** the product needs custom artwork, illustration, icons, imagery or a real asset pipeline, or you are about to leave a placeholder where art matters. **Produces:** an art direction (`assets/templates/art-direction.md`) and an asset manifest (`assets/templates/asset-manifest.json`). **Skip when:** the product is type-led and needs only a few functional icons from an approved set.

## Contents
- [Art direction is a set of decisions](#art-direction-is-a-set-of-decisions)
- [Image-led or type-led](#image-led-or-type-led)
- [Illustration systems](#illustration-systems)
- [Icons](#icons)
- [Photography](#photography)
- [Hand-drawn, organic, 3D, paper and procedural art](#hand-drawn-organic-3d-paper-and-procedural-art)
- [The asset-first workflow](#the-asset-first-workflow)
- [Choosing a technique](#choosing-a-technique)
- [When no image tool exists](#when-no-image-tool-exists)
- [Authoring SVG well](#authoring-svg-well)
- [Raster images](#raster-images)
- [Alternative text](#alternative-text)
- [Licensing and provenance](#licensing-and-provenance)
- [Avoid](#avoid)

## Art direction is a set of decisions

Art direction answers, for anyone who will make the next piece: what is it made of (the medium), how is it drawn (line, shape, detail, abstraction), how does it sit with the interface palette, where does the light come from, what is the camera or perspective, what is the subject matter and what never appears, how is it cropped for narrow and wide screens, and how will the tenth piece match the first. Write these down in a page. Without it, art made on different days looks like it came from different products.

## Image-led or type-led

Decide early which carries the product. Image-led products (children's, wellness, travel, food, premium retail) invest in art and photography, and the interface leaves room for it. Type-led products (tools, finance, editorial, developer products) invest in typography, layout and data presentation, and use art sparingly and functionally. Do not make a type-led product pay for illustration it cannot use, and do not leave an image-led product with generic placeholders.

## Illustration systems

A system is a kit of parts plus rules, so that new pieces are assembled, not invented.

- **Construction.** Build from a small set of shared shapes (the same leaf, the same circle for a head, the same rounded rectangle for a house) so everything feels related.
- **Rules.** Stroke or no stroke and its weight, corner treatment, perspective, a palette subset, detail level, shadow logic, how people or characters are drawn.
- **Scale ladder.** Define sizes with purposes: icon (16 to 24 px), spot (120 to 200 px), scene (full width), hero. Check that the style survives the smallest size.
- **Kinds of piece.** Empty states and onboarding (warmth), explanatory illustrations (clarity), environmental scenes (atmosphere), conceptual art for editorial (ideas). Each has a different budget and tolerance for detail.
- **Responsive crops.** Draw scenes with a safe central area and extendable edges so they can be cropped for portrait and landscape without cutting the subject.
- **Text over art.** Keep text on a calm field or behind a scrim, and test it at every crop.

## Icons

Draw on one grid (24 px is common) with one stroke weight and a consistent corner and cap style. Judge optical weight by eye, not by bounding box. Use universally understood metaphors and label the rest; an unlabelled ambiguous icon is a hidden control. Pictograms and stickers are small illustrations rather than icons: larger, more detailed, used sparingly (categories, empty states, rewards) with the same construction rules, and marked decorative when they carry no information. Custom icons give identity; an approved open or licensed set gives speed. Either way record the licence, and do not mix sets with different construction.

## Photography

Decide subject, light, colour treatment, crop and authenticity (real people and places over staged stock). Art-direct crops per breakpoint with `<picture>` or `object-position`. Use only photographs the project owns or is licensed to use, record the source, and never use unrelated stock to fill space.

## Hand-drawn, organic, 3D, paper and procedural art

- **Hand-drawn and ink.** Line weight and irregularity are the identity: keep one pressure logic and line style across pieces, draw as vector paths so they scale, and never mix a ruler-straight set with a sketchy one by accident.
- **Botanical and organic.** Build leaves, stems and blooms from a few curve rules and let growth rules create the variety, so a garden is not one leaf pasted forty times.
- **3D and clay looks** are justified when depth carries meaning (a product view, a tactile brand). They cost authoring time, file size and performance, and need a static fallback. Faux depth in vector or CSS with a consistent light often gives 80 percent of the warmth for 5 percent of the cost.
- **Paper and cut-paper** looks suit warm, human products: overlapping shapes, soft offset shadows, faint grain. Keep the shadows consistent and cheap.
- **Procedural and generative art** is justified when it means something (unique per user, driven by their data, a living background). Seed it so results are reproducible, offer a static fallback, pause it when off-screen and under reduced motion, and keep control over art direction by limiting the parameters.

## The asset-first workflow

Design the interface around artwork that exists or will, not around placeholders.

1. **Inventory.** Walk every screen and moment; list each art slot with placement, purpose (functional or emotional), aspect ratio and required crops.
2. **Classify** as essential, important or decorative.
3. **Choose a technique** for each slot from what your tools can really produce (table below).
4. **Plan consistency**: the kit, the palette subset, the line rules, a reference sheet.
5. **Write the manifest** with status `needed` for everything (schema `assets/schemas/asset-manifest.schema.json`, filled example `assets/examples/asset-manifest.example.json`). Validate it: `python scripts/validate_artifacts.py asset-manifest FILE`.
6. **Produce essential pieces first**, and make the pilot screen with real art.
7. **Optimise and check**: sizes, load behaviour, alt text, contrast of text over art.
8. **Update the manifest and verify the files**: `python scripts/check_assets.py manifest FILE --root .` and `python scripts/check_assets.py scan .`.
9. **Report unresolved assets honestly.** A missing asset is listed as missing, never described as made.

## Choosing a technique

| Technique | Good for | Limits | Needs |
|---|---|---|---|
| Authored SVG | Icons, spot art, character rigs, patterns, flat and geometric scenes, diagrams | Painterly or photographic looks; effort grows with detail | A text editor |
| CSS and inline SVG shapes | Simple shapes, stitches, backgrounds, gradients | Little detail | Nothing |
| Canvas | Particle, generative and interactive art | Not accessible by default; resolution handling | JavaScript |
| Procedural, seeded | Patterns, textures, per-user art | Control over art direction | JavaScript or Python |
| Generated imagery | Concept exploration; painterly or photographic art | Cannot guarantee the same character twice; licence and provenance questions; text rendering errors | An image tool |
| Photography | People, products, places | Licensing, art direction, cost | Owned or licensed images |
| 3D (real-time or rendered) | Product views, immersive scenes | Performance, authoring cost, fallbacks | 3D tooling |
| Rive or Lottie | Animated characters and illustrations | Authored in external tools; Rive suits stateful interaction, Lottie suits playback | Authoring tools and a runtime |
| Licensed library | Icons, illustration packs, fonts | Licence terms; style mismatch | The licence |

## When no image tool exists

Do not pretend. Do not invent a generated image or describe a file you did not make. Instead:

- Pick an art style authored vector work can do well: flat cut-paper layers, geometric characters, pattern-driven scenes, typographic illustration, procedural botanicals or constellations.
- Invest in the parts kit, so many scenes come from a few shapes.
- Write scenes as SVG with named groups, then check them in a browser if you can.
- Record anything you cannot make as `needed` in the manifest with the technique that would produce it (for example "painterly hero, needs an illustrator or an image tool").
- Never fill the gap with emoji, unrelated stock or a grey box labelled "image".

## Authoring SVG well

- Set a `viewBox` and leave width and height to CSS, so it scales.
- Informative graphics: `role="img"` with a `<title>` (or an `aria-label`). Decorative: `aria-hidden="true"`.
- Use `currentColor` for single-colour icons, and CSS custom properties for palettes when inline.
- Name groups with ids for animation hooks (`#eye-left`, `#thread`), and keep ids unique.
- Avoid text inside SVG when you can use HTML text; if you need it, remember fonts may not be available.
- No scripts, no event handlers, no external references; keep files small (simplify paths, limit decimals).
- Animate with CSS or the Web Animations API, and provide the reduced-motion version.
- Run `python scripts/check_assets.py svg FILE` on each authored file.

## Raster images

Choose formats with fallbacks (modern formats such as WebP or AVIF where supported, JPEG or PNG otherwise), give images intrinsic `width` and `height` to prevent layout shift, serve sizes with `srcset` and `sizes`, lazy-load images below the first screen, prioritise the main image, compress, and never bake text into images (it cannot be translated, resized or read by assistive technology).

## Alternative text

| Kind | Rule |
|---|---|
| Informative | Describe the purpose and meaning, not the pixels: "Darzi holding a thread and a leaf" only if that matters; otherwise say what it tells the person. |
| Decorative | Empty alt (`alt=""`) or hide it from assistive technology, and say "decorative" in the manifest. |
| Functional (icon button, linked image) | Describe the action: "Search", "Open settings". |
| Complex (chart, diagram) | A short alt plus a longer description or a data table nearby. |

Do not begin with "image of". Keep it short. The same image can be informative in one place and decorative in another.

## Licensing and provenance

Record for every asset who made it, with what, and under which terms. Original and user-owned assets need the user's confirmation that they own them. Open licences need their notices honoured. Do not bundle proprietary fonts, illustrations or binaries you lack the right to redistribute, and do not scrape images. If an asset is generated, record the tool, check its terms for your use, avoid prompts that name living artists or protected characters, and do not claim it is hand-made. Do not copy another product's artwork or distinctive identity.

## Avoid

Emoji as a mascot, arbitrary background blobs, unrelated stock imagery, broken image links, illustration styles that change from screen to screen, unlicensed assets, text baked into images, and decoration that carries no meaning.
