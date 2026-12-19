> **How to use**
> 1. Finish the chip-stacking fix from Stage 1 first (so the viewer is stable). Back up the project and keep 10 GB of disk free.
> 2. Save this file as `amar-sheba\docs\GUIDE_ILLUSTRATIONS_ADDON.md`.
> 3. In Claude Code (inside `amar-sheba`) send:
>    **"Read @docs/GUIDE_ILLUSTRATIONS_ADDON.md and execute Part A only. Then stop and wait for my approval."**
> 4. After you check the report: **"Part A approved. Execute Part B only, then stop."**
>
> Everything below this line is the prompt.

---

# Task (add-on): generated step illustrations for steps that have no real screenshot

## Context

The guide walkthrough already has a viewer (`GuideSlideshow.jsx`, `ShotImage.jsx`, `MarkOverlay.jsx`, `shotGeometry.js`, `guideAutoplay.js`, `ds-shot.css`) that shows a real screenshot with highlight marks when a step has `shot` and `marks`, and an honest "Screenshot not added yet" panel otherwise. Steps are lists in `data/services.js`: `[title, text, { shot, marks }]`; the chat assistant and timeline read `step[0]` and `step[1]`, so they must keep working.

**New goal:** every step without a real screenshot should show a **generated illustration** of what the user does in that step, with the action highlighted, instead of the empty panel. Real screenshots keep priority wherever they exist.

Do **not** rebuild the viewer. Add to it.

## Honesty rules (hard constraints)

1. **Every illustration is visibly labelled as an illustration**, permanently, in both languages: "Illustration of this step. The official page may look different." The label is part of the component and cannot be hidden by data.
2. **Do not imitate any government portal.** No government names, logos, emblems, flags, official colour schemes or recreated page layouts. Use the site's own design tokens and generic neutral wireframe shapes. The portal address from the data may appear as plain text in the address bar, nothing else about the portal.
3. **Do not invent facts.** An illustration may only show elements and words that the step's own text already states. If the step says "Click Register", draw a button with the word taken from the step. Do not draw menus, fields, page names, button positions or form layouts the text does not mention. If the text is vague, use the generic "read" scene with no labels.
4. **No personal data**, even as sample values. Fields show grey placeholder bars, not text.
5. **Never generate, mock or scrape a portal screenshot.** Real screenshots are added only by the owner.

## Rules that stay in force

Autoplay behaviour and its pure state machine and tests (autoplay on load, pause on hover/focus/enlarged view, permanent stop after one arrow/dot click, never autoplay under reduced motion); steps as a numbered timeline; tabs, routes, checklist persistence, save-to-documents, print; serif only at 24 px and above; Bangla never below 14 px (including A-) **including text inside the SVG**; focus rings; motion respects `prefers-reduced-motion`; one short highlight fade-in under 200 ms at most. No new dependencies. Do not edit `vite.config.js`, `package.json` dependencies, `api/`, `context/`, `hooks/` or existing tests. `data/services.js` may be edited additively only. New strings go to the end of `strings.js` as `[bangla, english]` pairs. Back up first to `..\amar-sheba-backup-illustrations` (`src`, `index.html`, `package.json`, `vite.config.js`). The test harness must delete its temporary browser profile after every run (a previous session ran out of disk). Save scripts and screenshots outside the project.

## Data model (additive; document it in `docs/GUIDE_ILLUSTRATIONS_SCHEMA.md`)

The third element of a step may also carry `scene`:

```js
[ title, text, {
  shot, marks,                 // existing, optional, take priority
  scene: {
    kind: "click",             // click | type | select | upload | read | wait | office
    elements: [                // at most 4, top to bottom
      { type: "bar", w: 60 },                                          // neutral heading bar, no text
      { type: "field", label: ["NID নম্বর", "NID number"] },           // label MUST come from the step text
      { type: "button", label: ["নিবন্ধন করুন", "Register"], focus: true },   // focus = the element to use
    ],
  },
}]
```

Element types: `bar`, `text` (grey lines), `field`, `select`, `button`, `upload`, `checkbox`, `notice`, `wait` (static progress indicator), `office` (simple building outline). Only `field`, `select`, `button`, `upload`, `checkbox`, `notice` carry labels. Steps with no third element get one added.

## Part A: the component, the validator and the authoring rules

1. **Read first, then report in one paragraph:** the existing viewer files above, `data/services.js` (the step shape and how many steps exist per guide), `Dialog.jsx`. Name every file you will change.
2. **`StepScene` component** (SVG, no image files, design tokens only):
   - A calm browser window: three neutral dots, an address bar showing the step's portal address as plain text (omit if absent), a content area.
   - Elements drawn as simple wireframe shapes. The `focus` element gets a brass outline with rounded corners, a soft spotlight that dims the others (about 35 %, never hiding them), and a **label chip with a solid background** (so contrast never depends on what is behind it) with a small icon for the `kind`. Reuse the stacking logic of `chipPlacement` so labels never overlap, and number the chip like the badges in `MarkOverlay`.
   - Fixed aspect ratio (16:10) so nothing shifts; scales from 320 px up. Choose viewBox and font sizes so rendered text never falls under 14 px (check at 320, 390, 768, 1280).
   - `aria-hidden` for the drawing; the step text stays the accessible content in the caption.
   - The illustration label (rule 1) sits under it and is not removable.
3. **Viewer integration:** show `shot` + `marks` if present (and the image loads), otherwise `StepScene` if `scene` exists, otherwise the existing "Screenshot not added yet" panel. A failed image load falls back to the scene. The enlarge-in-Dialog control works for illustrations too. Autoplay, arrows, dots and keyboard behave as before.
4. **Strings:** append the illustration label, kind names and any new captions.
5. **Validator** (extend `scripts/check-guides.mjs` and the matching test): every `scene.kind` and element `type` is valid; at most 4 elements; exactly one `focus` element for kinds click, type, select, upload; both languages on every label; **every label's text must appear in (or be a substring of) the step's own text in that language** (this enforces rule 3); no scene on a step that already has a valid `shot` is required (it may exist as a fallback). Add unit tests with valid and invalid examples, including a label that is not in the step text (must fail).
6. **Verify:** `npm test`, `npm run check:guides`, `npm run build` (dist has no fixtures); regression comparison of all non-guide pages (tolerance 0, then 1); a sample scene temporarily wired into one step for the visual checks, then removed or replaced by the real scenes in Part B; at 1280, 1024, 768 and 390 in dark and light, Bangla and English; no overflow; text in the SVG at least 14 px; autoplay behaviour; keyboard scan; contrast of the chips; layout shift on the production build under Fast 3G with real numbers.
7. **Report** (format below). Stop and wait.

## Part B: author the scenes for every step in every guide

1. For every step of every guide of all 7 services, add a `scene`:
   - Choose `kind` from the verb the step text actually uses (click, enter/type, choose/select, upload/attach, read/check, wait/receive, visit/go to the office).
   - Build `elements` only from nouns in the step text. Take labels from the step's own words in both languages. Steps that already have a valid `shot` also get a scene as a fallback.
   - If the text is too vague to say what the user sees, use `{ kind: "read", elements: [bar, text, text] }` without labels.
2. Write `docs/ILLUSTRATIONS_REVIEW.md`: a table of every step (service, guide, step number, step text in English, chosen kind, elements, labels) so the owner can review all illustrations against the step text in one place. Mark every step where you had to guess.
3. Update `docs/SCREENSHOT_CHECKLIST.md` generation so it also shows, per step, whether the step has a real screenshot, an illustration only, or neither.
4. Verify: validator 0 errors, tests, build, every guide of every service at 390 and 1280 in both languages with screenshots of at least one step per guide, no overflow, Bangla at least 14 px, contrast. Report the page-weight added.
5. **Report** and stop.

## Out of scope

Generating, mocking, scraping or imitating portal screenshots or branding; redesign beyond the walkthrough area; backend changes; video or animated steps.

## Report format (every part)

1. Backup path.
2. Files changed and created, and why.
3. Test results (counts and commands) and the validator result.
4. Regression table (image counts and differing pixels at tolerance 0 and 1) and screenshot paths with a manifest.
5. Accessibility (keyboard, contrast, reduced motion), overflow, Bangla at A-.
6. Layout shift and weight numbers.
7. For Part B: the list of steps where the illustration was a guess, plus deviations, failures, anything unverified and decisions I need to make.

Then stop and wait for "continue".
