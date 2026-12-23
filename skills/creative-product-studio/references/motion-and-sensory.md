# Motion and sensory design

> **Read when:** deciding what moves and how, designing a signature interaction, or considering sound, haptics, ambient motion or scroll choreography. **Produces:** a motion spec (personality, timings, signature interaction, reduced-motion plan) and sensory settings. **Skip when:** the task is static, or an existing motion system governs the change.

## Contents
- [Purpose test](#purpose-test)
- [Motion personality](#motion-personality)
- [Timing and easing](#timing-and-easing)
- [Microinteractions](#microinteractions)
- [Transitions and layout motion](#transitions-and-layout-motion)
- [Scroll choreography](#scroll-choreography)
- [Ambient motion and character motion](#ambient-motion-and-character-motion)
- [Designing a signature interaction](#designing-a-signature-interaction)
- [Reduced motion and safety](#reduced-motion-and-safety)
- [Performance](#performance)
- [Sound](#sound)
- [Haptics](#haptics)
- [User-controlled sensory settings](#user-controlled-sensory-settings)

## Purpose test

Motion earns its place by doing one of five jobs: **orient** (show where something came from or went), **inform** (a state changed), **confirm** (your action registered), **guide** attention, or **express** personality at a moment that is rare enough to bear it. If it does none, remove it. Then ask whether it survives the hundredth view and whether a reduced-motion equivalent exists.

## Motion personality

Define it in three choices that follow the thesis:
- **Energy:** calm and slow, neutral, or lively.
- **Character of easing:** soft and settling, precise and quick, or springy.
- **Spatial model:** things slide, fade, scale, fold, or morph between states.

Write it as a sentence ("unhurried and tactile; things settle like paper, nothing bounces") and use it for every motion in the product, including the character's.

## Timing and easing

Starting points to test on a real device, not rules:

| Kind | Duration |
|---|---|
| Press and hover feedback | 100 to 200 ms |
| Small state change (toggle, tooltip) | 150 to 250 ms |
| Medium (menu, card expand) | 250 to 400 ms |
| Large (page, full-screen, sheet) | 300 to 500 ms |
| Exits | About 60 to 80 percent of the matching entrance |
| Signature moment | Up to about 1.2 s, skippable |

Easing: decelerate (ease-out) for things entering, accelerate (ease-in) for things leaving, ease-in-out for movement within the screen, linear only for continuous loops and progress. A custom curve such as `cubic-bezier(0.2, 0.8, 0.2, 1)` gives a settling feel. Springs suit gesture-driven and playful motion; keep damping high enough for one or two visible oscillations at most. Stagger list items by about 30 to 60 ms and cap the total at about 300 to 400 ms by limiting how many items animate.

## Microinteractions

A microinteraction has a trigger, rules, feedback, and loops or modes. Design all four: what starts it (a tap, a state change), what it does, how the person knows (visual, with sound or haptic only as extras), and how it behaves on repetition (does it shorten, does it stop). Typical set: button press, toggle, field focus and validation, add and remove from a list, pull to refresh, copy confirmation, progress. Keep feedback within about 100 to 200 ms so it feels connected to the action. Animated icons should show the change they stand for (a heart filling, a menu becoming a close mark), read clearly at rest and never loop for attention.

## Transitions and layout motion

Keep spatial continuity: when an element moves between views, move it, do not dissolve one and conjure the other. For layout changes use the FLIP technique (record first and last positions, invert, play) or the platform's view transitions where available, with feature detection and a plain fallback. Animate between meaningful states only, and let the interface be usable during the transition (do not block input for the sake of a flourish).

**Sequencing.** Move the thing the person acted on first, then its consequences; change one focal thing at a time; overlap steps by about half rather than waiting for each to finish.

**Gesture design.** Follow the finger one to one, let the person interrupt and reverse, use velocity to decide whether a swipe completes, add resistance at the limits, and give every gesture a visible button equivalent.

## Scroll choreography

Scroll-linked effects belong to editorial and experiential work, not to tools or forms. Keep native scrolling: do not hijack it, add inertia or move the page against the person's input. Use progress indicators, sticky elements and reveals that respond to position, with an immediate state for people who prefer reduced motion. Newer CSS scroll-driven animation is progressive enhancement; check support and keep a static layout underneath.

## Ambient motion and character motion

Ambient motion (drifting light, a gently moving background, an idle breath) should be low amplitude, slow, off when the page is out of view or the tab is hidden, and off under reduced motion. It must never compete with reading or entry. Character motion follows the character bible: anticipation and follow-through at small scale, random blink intervals, reactions smaller than the event.

## Designing a signature interaction

A signature interaction is the one memorable, product-specific behaviour. Specify:
1. **Meaning.** What part of the thesis does it express?
2. **Trigger and rules.** When it fires, and what must be true (a real completion, not a tap).
3. **Feedback.** What moves, for how long, with what easing.
4. **State change.** What is different afterwards, so it is more than a flourish.
5. **Repeat behaviour.** Full length the first times, shorter after, skippable always.
6. **Reduced-motion form.** The same information with a fade or an instant change.
7. **Optional sound or haptic**, off by default.
8. **Budget.** Frames and file size on a low-end device.
9. **The hundredth-time test.** Imagine seeing it five times a day for a month; does it still feel right?

## Reduced motion and safety

`prefers-reduced-motion: reduce` means reduce, not necessarily remove. Replace large movement, parallax, zoom, spinning and long travel with fades or instant changes, and keep small essential feedback (a focus ring, a colour change). Offer an in-app control too, because some people cannot set the operating-system preference. Beware vestibular triggers: parallax, large-area motion, zooming, spinning. Content that moves automatically for more than five seconds needs a pause, stop or hide control (WCAG 2.2.2). Never flash more than three times in any second (WCAG 2.3.1).

## Performance

Animate `transform` and `opacity`, which the browser can handle without recomputing layout; avoid animating width, height, top and left at scale. Use `will-change` sparingly and remove it when done. Stay inside the frame budget (about 16.7 ms per frame at 60 Hz). Pause animations that are off-screen (an `IntersectionObserver` is enough). Test with the CPU throttled (4 times or more) and on a mid-range phone. Watch the weight of animation files and libraries; CSS and the Web Animations API cover most needs, and a heavy library should be a deliberate choice. For canvas and WebGL, provide a static fallback and cap the frame rate and resolution on small devices.

## Sound

Treat sound as an enhancement the person controls. Do not autoplay (browsers block it and people dislike it), do not let sound be the only carrier of information, and persist a mute choice. For UI sounds: short (about 300 ms or less), few (two or three sonic motifs that share a character), soft, never on frequent actions, and silent by default in workplace tools and on shared children's devices. Audio identity should come from the thesis (a paper rustle, a soft chime). Provide captions or transcripts for speech. Use original or properly licensed audio and record it in the manifest.

## Haptics

Haptics confirm discrete events (a toggle, a completion, an error buzz) on devices that support them. Web vibration support is limited and inconsistent across browsers, so treat it as optional enhancement; native apps use the platform's haptic APIs. Keep patterns short, make them optional, and never require them to understand a state.

## User-controlled sensory settings

Offer, where relevant, one place with: Motion (follow system, reduced, off), Sound (off, on), Haptics (off, on), Character (shown, reduced, hidden), and a "quiet mode" that sets them together. Default from the operating system, remember choices on the device, and never reset them on update.
