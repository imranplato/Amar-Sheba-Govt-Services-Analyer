> **How to use**
> 1. Back up `amar-sheba` (copy the folder, or commit if Git is installed). Free at least 10 GB of disk first.
> 2. Save this file as `amar-sheba\docs\GUIDE_SCREENSHOTS.md`, start Claude Code **in `amar-sheba`**, and send:
>    **"Read @docs/GUIDE_SCREENSHOTS.md and execute Stage 1 only. Then stop and wait for my approval."**
> 3. After you approve, send: **"Stage 1 approved. Execute Stage 2 only, then stop."** and the same for Stage 3.
> 4. The screenshots themselves must come from **you**: Claude Code builds the viewer and the tools, and you capture the official portal pages. `docs/SCREENSHOTS_HOWTO.md` (written in Stage 3) explains how.
>
> Everything below this line is the prompt.

---

# Task: real, annotated portal screenshots in the guide walkthrough (all services)

## What the user should see

Today the walkthrough on every guide page shows a browser-style frame (with the portal address in the address bar) containing a placeholder glyph. Replace the placeholder with a **real screenshot of the official portal page for that step**, with the exact place to act **highlighted** (for example "click this button", "type here", "choose this option"), so a citizen can follow the guide click by click: step 1, then step 2, and so on, always seeing where to click next.

The screenshots are static image files captured by the owner. The highlights are **not** baked into the image: they are drawn by the website on top of it from data (position, shape, kind, bilingual label). This keeps them editable, correctly scaled at every screen size, translatable, and accessible.

## Rules that stay in force (approved earlier, do not change)

- Time, fee, portal and status stay **inside the same frame** as the walkthrough; the side rail keeps only "Ask about this guide" and the sample-data note.
- The walkthrough **autoplays on load, pauses on hover and focus, and stops permanently after the first click on an arrow or dot**; it never autoplays under `prefers-reduced-motion` (checked live). Keep the existing pure state machine and its tests. Make the step interval a named constant and raise it to a value that allows reading an annotated screenshot (propose one in the report, for example 7 to 8 seconds).
- Steps stay a numbered timeline using the existing step data; tabs, routes, checklist persistence, "Save to my documents" and print behaviour are unchanged.
- Serif only at 24 px and above; Bangla never below 14 px (including at the A- size setting); focus rings follow the established tokens; all motion respects `prefers-reduced-motion`; no looping animation.
- Do not add anything the data does not contain (no invented steps, fees, dates or portal addresses).

## Hard constraints

- **Never create or invent a screenshot, or a mock-up that imitates a government portal or its branding.** Until the owner supplies real images, steps without a screenshot show an honest "Screenshot not added yet" state with the step text (not the old glyph). Test fixtures must be abstract and clearly marked SAMPLE, with no government names, logos or layouts, and must live outside `public/` so they are never served.
- **Do not scrape or automate captures from any portal.** The owner captures by hand.
- **No personal data in any shipped image.** The annotator (Stage 2) must provide solid redaction. A shipped screenshot is never the unredacted original.
- Add no dependencies (React and CSS only). Do not edit `vite.config.js`, `package.json` dependencies, `api/`, `context/`, `hooks/` or existing tests. `data/services.js` may be edited **additively only**: existing fields keep their names and values.
- Preserve every id, class and ARIA attribute in the identifier contract and every other page's behaviour. New strings are appended to `strings.js` only.
- Back up first (`..\amar-sheba-backup-screenshots`: `src`, `index.html`, `package.json`, `vite.config.js`). Make the test harness delete its temporary browser profile after every run (a previous session ran out of disk because it did not). Save scripts and screenshots outside the project.

## The data model (additive; document it in `docs/GUIDE_SCREENSHOTS_SCHEMA.md`)

Each step in `data/services.js` may gain two optional fields:

```js
{
  // ...existing step fields unchanged...
  shot: {
    src: "/guides/nid/nid-apply/step-03.webp",   // file under public/guides/<service>/<guide>/
    width: 1440, height: 900,                    // the file's real pixel size (prevents layout shift)
    alt: ["বাংলা বর্ণনা", "English description of the portal screen"],
    capturedAt: "2026-10-05",                    // shown to the user, checked by the validator
    url: "services.nidw.gov.bd",                 // optional: address shown in the frame for this step
  },
  marks: [                                       // in the order the user should act
    { shape: "rect", x: 62.5, y: 41, w: 18, h: 6.5,            // percent of the image
      kind: "click",                                            // click | type | select | upload | read | wait
      label: ["এখানে ক্লিক করুন", "Click here"] },
  ],
}
```

Steps with no portal screen (for example "visit the office") simply have no `shot`.

## Stage 1: the viewer, the data model, the validator and the checklist

1. **Read first, then report in one paragraph:** `GuideSlideshow.jsx`, its pure autoplay helper and tests, `ds-guide.css`, the step data in `data/services.js`, `GuidePage.jsx`, `Dialog.jsx`. Name every file you will change.
2. **Viewer.** Replace the placeholder canvas with the screenshot, inside the existing frame:
   - The image wrapper uses the declared `width` and `height` for its aspect ratio so nothing shifts when the image loads. **Overlays must stay aligned when the image is letterboxed** (for example when `max-height` shrinks a tall phone screenshot): size the wrapper from the image's aspect ratio, not the container, and test this at 1280, 768 and 390 px with both a wide and a tall image.
   - **Highlights:** draw each mark over the image using the percentage coordinates (an SVG overlay with a constant-width outline, or equivalent). Use a clear brass outline, rounded corners, an optional light spotlight that dims the rest of the screenshot (about 35 %, never hiding it), a **numbered badge** when there are several marks, and a **label chip** with a solid background (so text contrast does not depend on the screenshot) that says what to do. Different `kind` values get a small icon (click, type, select, upload, read, wait). Keep labels inside the image bounds. No looping animation; a single short fade-in (under 200 ms) is allowed and is off under reduced motion.
   - **Caption area under the image:** the large step number, the step's instruction text (already in the data), and the capture date ("Screenshot from the official portal, captured 5 Oct 2026. The portal may have changed; confirm on the official site."). The highlights are decorative to assistive technology (`aria-hidden`); the same action is always available as text in the caption, and the image has its `alt` text.
   - **Fallback:** no `shot` means a calm panel with the step text; a failed image load shows the same panel plus the action text.
   - **Enlarge:** clicking or pressing Enter on the image opens it larger in the existing `Dialog` (focus trap, Esc closes), with the highlights still drawn. On phones this is how users read small portal text.
   - **Loading:** the first image loads eagerly; the next one is preloaded; others are lazy; `decoding="async"`. No layout shift.
   - Previous and next arrows, dots, keyboard operation and the autoplay rules behave exactly as before.
3. **Strings:** append new strings to `strings.js` as `[bangla, english]` pairs (caption, capture date text, fallback text, enlarge control, mark kinds).
4. **Validator** (`scripts/check-guides.mjs`, run by `npm run check:guides`, and the same checks as a `node --test` test in `tests/`): for every step with a `shot`, check that the file exists, that its real pixel size equals `width` and `height`, that `alt` has both languages, that every mark is within 0 to 100 percent and has both label languages and a valid `kind`, that `capturedAt` is a valid date and warn when it is older than 6 months, and that no image is larger than 300 KB. Also check pure geometry helpers with unit tests. It must pass with **no** screenshots present.
5. **Test fixture:** create one abstract sample image under `dev-fixtures/` (not `public/`), generated by a small script, clearly marked SAMPLE and containing only generic shapes and text. Use it only in tests and the demo of the annotator.
6. **Checklist generator** (`scripts/make-checklist.mjs`, writing `docs/SCREENSHOT_CHECKLIST.md`): a table with one row per step of every guide in every service: service, guide, step number, the step text in English, the official portal address from the data, the **suggested** thing to capture and highlight (derived from the step text and marked as a suggestion), the exact file name to use (`public/guides/<service>/<guide>/step-NN.webp`), and a status column (missing or ready, computed from the files). Regenerating it updates the status.
7. **Verify:** `npm test`, `npm run build`, `dist/` contains no fixture or annotator code; regression comparison for all non-guide pages with the existing harness (tolerance 0, then 1); guide pages checked at 1280, 1024, 768 and 390 in dark and light, Bangla and English, with the fixture temporarily wired to one step in a local test only (remove it afterwards); autoplay behaviour (autoplays, pauses on hover and focus, stops after one click, never starts under reduced motion); keyboard scan; contrast of the label chips and badges; no overflow; layout shift on the production build under Fast 3G with real numbers.
8. **Report** (format below). Stop and wait.

## Stage 2: the annotator (a local, dev-only tool)

A standalone page, `annotator.html` with its own entry file, **not linked from the site and not included in the production build** (same approach as the style guide; confirm `dist/` has none of its code). It runs entirely in the browser, uploads nothing, and stores nothing.

- **Load** a screenshot file from disk and show it.
- **Redact:** draw solid, opaque black rectangles over personal data (names, NID numbers, phone numbers, emails, QR codes, captcha). Show a prominent warning to redact before anything else. **Export the redacted image** (WebP, maximum width 1600 px, quality chosen to stay under 300 KB, with a size readout). The export bakes the redaction into the pixels. The original is never offered for use.
- **Annotate:** drag to draw a highlight rectangle; select, move, resize and nudge with the keyboard; delete; reorder; set the `kind`; enter the bilingual label. Show a live preview using **the same overlay component the site uses**, at phone and desktop widths.
- **Export:** a "Copy step data" button that produces the `shot` and `marks` snippet for `services.js` (real width and height read from the image, `capturedAt` defaulting to today, `alt` and `url` fields to fill), and a "Download redacted image" button that proposes the correct file name from the service, guide and step the user picks.
- Keyboard-operable and labelled, both languages for the tool's own interface not required (English is fine for a developer tool), no dependencies.
- Tests for the geometry (pixel to percent conversion and back, clamping to the image) and for the exported snippet shape against the validator.
- **Verify** as in Stage 1 (tests, build, `dist/` clean, existing flows unchanged), plus a manual walk-through using the fixture. **Report and stop.**

## Stage 3: documentation and the all-services rollout

1. Write **`docs/SCREENSHOTS_HOWTO.md`** for the owner, step by step:
   - **Capture:** use a clean browser window at 100 % zoom, about 1440 by 900 (and a phone-size capture for mobile-only portal screens), no bookmarks bar, no personal data on screen, a test account or the public pages wherever possible, never submit real applications. Press `Win+Shift+S` or use the browser's "capture screenshot" in developer tools.
   - **Name and place:** exactly the file names from the checklist.
   - **Workflow per step:** open the annotator, load the capture, redact, draw the highlight, write both labels, download the redacted image into `public/guides/...`, paste the snippet into the step in `services.js`, run `npm run check:guides`, regenerate the checklist.
   - **Do's and don'ts:** never keep unredacted originals inside the project; never include one-time codes, passwords, captcha answers or other people's data; re-capture when a portal changes; the validator warns after 6 months.
   - **A legal note:** screenshots of government portals appear in guidance sites, but the rules vary, so the owner should confirm with the supervisor, and the site keeps the "not an official government website" notice and the capture date and the portal credit visible.
2. **Rollout:** for every service and guide, make sure the data is ready to receive screenshots (no content changes) and that the checklist lists every step. Do **not** add any `shot` entries without real files. Add a short section to `README.md`.
3. **Final verification:** `npm test`, `npm run check:guides`, `npm run build`, `dist/` clean, regression for non-guide pages, one last check of every guide page in both languages at 390 and 1280 to confirm the honest "Screenshot not added yet" state looks calm and finished, and a report of the page weight added by the viewer.
4. **Report and stop.**

## Out of scope

Capturing, scraping or generating portal screenshots; any redesign beyond the walkthrough area; backend changes; video or animated GIF steps; automatic text recognition of screenshots.

## Report format (every stage)

1. Backup path.
2. Files changed and created, and why.
3. Test results (counts and commands), and the validator result.
4. Regression table (image counts and differing pixels at tolerance 0 and 1) and the screenshot paths with a manifest.
5. Accessibility results (keyboard, accessible names, contrast of the new overlays, reduced motion), overflow, and Bangla at the A- size.
6. Layout shift and weight numbers.
7. Deviations, failures, harness issues, anything unverified, and decisions I need to make.

Then stop and wait for "continue".
