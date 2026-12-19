# Guide screenshots: the data model

Each step of a guide can show a **real screenshot of the official portal page** for that step, with the exact place to act **highlighted** ("click here", "type here"). The screenshot is a static image file. The highlights are **not** part of the image: the site draws them on top from the data below, so they stay editable, correctly scaled at every screen size, translatable and accessible.

Steps without a portal screen (for example "visit the office") simply have no screenshot. They show an honest "Screenshot not added yet" panel with the step text.

## Where a step's screenshot goes

A step in `src/data/services.js` is a list: `[title, text]`. A step that has a screenshot gets **a third element**, an object with two optional-looking but linked fields:

```js
[
  ["পোর্টালে যান", "Open the portal"],                       // [0] title  [bangla, english]   (unchanged)
  ["…বাংলা…", "Go to services.nidw.gov.bd and choose …"],    // [1] text   [bangla, english]   (unchanged)
  {                                                          // [2] NEW, optional
    shot: {
      src: "/guides/nid/nid-apply/step-01.webp",             // see "The file" below
      width: 1440, height: 900,                              // the file's real pixel size (prevents layout shift)
      alt: ["বাংলা বর্ণনা", "English description of the portal screen"],
      capturedAt: "2026-10-05",                              // YYYY-MM-DD, shown to the user, checked by the validator
      url: "services.nidw.gov.bd",                           // optional: the address shown in the frame for this step
    },
    marks: [                                                 // in the order the user should act
      { shape: "rect", x: 62.5, y: 41, w: 18, h: 6.5,        // percent of the image
        kind: "click",                                       // click | type | select | upload | read | wait
        label: ["এখানে ক্লিক করুন", "Click here"] },
    ],
  },
]
```

> The brief for this feature described `shot` and `marks` as fields on the step. Steps in this project are lists, not objects, and other code (the chat assistant, the steps timeline) reads `step[0]` and `step[1]`, so the new data is appended as a third element. Nothing existing changes.

`shot` is required if the third element exists. `marks` may be empty or left out (a screenshot with nothing highlighted). `marks` without a `shot` is an error.

## `shot`

| Field | Required | Meaning |
| --- | --- | --- |
| `src` | yes | Exactly `/guides/<service-id>/<guide-id>/step-NN.webp`, where `NN` is the step number with two digits (`step-01`, `step-12`). The file lives in `public/guides/<service-id>/<guide-id>/`. |
| `width`, `height` | yes | The file's real pixel size, whole numbers. The viewer reserves this aspect ratio before the file loads, so nothing shifts. The validator reads the file and fails if they differ. |
| `alt` | yes | `[bangla, english]`, both non-empty. What the page shows, for people who cannot see the image. |
| `capturedAt` | yes | The day you captured it, `YYYY-MM-DD`, a real date, not in the future. Shown as "Screenshot from the official portal, captured 5 October 2026. The portal may have changed; confirm on the official site." The validator **warns** when it is 6 months old or more. |
| `url` | no | The address shown in the frame's address bar for this step, without scheme or spaces (`services.nidw.gov.bd`). Defaults to the guide's `portal`. |

### The file

- WebP, **at most 300 KB**, **at most 1600 px wide** (the annotator in Stage 2 exports to this).
- Captured by hand by the owner. Never scraped, never generated, never an imitation.
- **No personal data**: a shipped file is the *redacted* export, never the original. Names, NID numbers, phone numbers, emails, QR codes and captcha are covered with solid black boxes baked into the pixels. Never keep unredacted originals inside the project.

## `marks`

Each mark is one place to act. Coordinates are **percent of the image** (0 to 100 on both axes), so the highlight stays on the right pixels at every size, including when a tall phone screenshot is letterboxed.

| Field | Required | Meaning |
| --- | --- | --- |
| `shape` | no | Only `"rect"` exists (the default). |
| `x`, `y` | yes | Top-left corner, percent of the image's width and height. `0` or more. |
| `w`, `h` | yes | Size, percent. Above `0`; `x + w` and `y + h` must not exceed `100`. |
| `kind` | yes | `click`, `type`, `select`, `upload`, `read` or `wait`. Chooses the small icon in the label. |
| `label` | yes | `[bangla, english]`, both non-empty: what to do, in a few words. |

How a mark is drawn: a brass outline (over a dark halo, so it reads on light and dark pages) with rounded corners, the rest of the screenshot dimmed by about 35 % (never hidden), a numbered badge when there are several marks, and a label chip with a solid background that names the action. Everything drawn is `aria-hidden`; the same actions are listed as text for screen readers in the caption.

## Checking your work

```
npm run check:guides     # the validator (it passes with no screenshots at all)
npm run checklist        # regenerates docs/SCREENSHOT_CHECKLIST.md (one row per step, with status)
npm test                 # includes the same validator as a test
```

The validator checks, for every step that has a `shot`: the file exists at the exact path; it is a WebP of at most 300 KB whose real pixel size equals `width` and `height`; `alt` has both languages; `capturedAt` is a valid past date (warning after 6 months); every mark is inside 0 to 100 percent, has a valid `kind` and both label languages. It also warns about files in `public/guides/` that no step uses.

## Related files

- `src/utils/shotGeometry.js`: the pure helpers (percent conversion, mark validation, label placement, frame ratio).
- `src/components/shot/MarkOverlay.jsx`, `src/components/shot/ShotImage.jsx`: the drawing, shared by the walkthrough, its enlarged view and (Stage 2) the annotator.
- `src/components/GuideSlideshow.jsx`: the walkthrough (autoplay rules are in `src/utils/guideAutoplay.js`).
- `scripts/check-guides.mjs`, `scripts/lib/`: the validator. `scripts/make-checklist.mjs`: the checklist.
- `dev-fixtures/`: abstract SAMPLE images for tests only. Outside `public/` on purpose, so they are never served or built.

## Points (a capture that already has numbered circles)

When the owner supplies a capture that carries its own numbered circles, the site can show it as it is and repeat the numbers as translatable text under the picture. Add `points` beside `shot` (and leave `marks` out, so nothing is drawn twice):

```js
points: [
  { tone: "red",   text: ["বাংলা লেখা", "English text"] },   // tone = the colour of the circle in the picture
  { tone: "green", text: ["পরবর্তী", "Click the Next button"] },
  { tone: "gray",  text: ["ঐচ্ছিক", "Optional"] },
]
```

`tone` is `red`, `green` or `gray`; `text` must have both languages; the numbers follow the order of the list. `npm run check:guides` checks all of it. Personal data in such a capture must be blacked out in the file itself.
