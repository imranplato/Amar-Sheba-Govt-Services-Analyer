# Guide illustrations: the data model and the authoring rules

A guide step that has no real screenshot can show a **generated illustration** of what the user does in that step, with the action highlighted. It is a calm wireframe drawn by the site from the data below. It is **never** a copy of a portal page, and it is always labelled as an illustration.

Real screenshots keep priority (see `GUIDE_SCREENSHOTS_SCHEMA.md`). The order the walkthrough uses for each step is:

1. the real screenshot with its highlights, if the step has a `shot` and the image loads;
2. otherwise the illustration, if the step has a `scene` (this includes a screenshot that failed to load);
3. otherwise the honest "Screenshot not added yet" panel with the step text.

## Honesty rules (these are enforced by the validator where a machine can check them)

1. **Always labelled.** Every illustration is shown with: "Illustration of this step. The official page may look different." (Bangla and English). The label is part of the component. Data cannot hide it.
2. **No imitation of any government portal.** No names, logos, emblems, flags, official colours or recreated page layouts. The drawing uses the site's own colours and neutral wireframe shapes. The portal address from the guide data may appear as plain text in the address bar, nothing else about the portal.
3. **No invented facts.** An illustration may only show elements and words the step's own text already states. If the step says "choose 'New registration'", draw a button with those words. Do not draw menus, fields, page names, button positions or form layouts the text does not mention. If the text is vague, use the generic `read` scene with no labels.
4. **No personal data**, not even as sample values. A field shows an empty box and a grey bar, never text.
5. **Never generate, mock or scrape a portal screenshot.** Real screenshots are added only by the owner.

## Where a scene goes

A step in `src/data/services.js` is a list: `[title, text]`, and may have a third element, an object. `scene` is a new optional field of that object, next to `shot` and `marks`:

```js
[
  ["জন্ম নিবন্ধন নম্বর দিন", "Enter birth registration number"],
  ["জন্ম নিবন্ধন নম্বর, জন্ম তারিখ ও মোবাইল নম্বর দিয়ে OTP যাচাই করুন।",
   "Enter your birth registration number, date of birth and mobile number, then verify the OTP."],
  {
    scene: {
      kind: "type",                 // click | type | select | upload | read | wait | office
      elements: [                   // 1 to 4, top to bottom
        { type: "field",  label: ["জন্ম নিবন্ধন নম্বর", "birth registration number"], focus: true },
        { type: "field",  label: ["জন্ম তারিখ", "date of birth"] },
        { type: "field",  label: ["মোবাইল নম্বর", "mobile number"] },
        { type: "button", label: ["OTP যাচাই", "verify the OTP"] },
      ],
    },
  },
]
```

The chat assistant and the steps timeline read `step[0]` and `step[1]` only, so nothing existing changes. A step that has no third element gets one added. A step that already has `{ shot, marks }` may also get a `scene`; it is then used as the fallback when the image does not load.

## `kind`

Choose it from the verb the step text actually uses.

| `kind` | Use when the step says | Needs a `focus` element |
| --- | --- | --- |
| `click` | click, choose, open, press, tap, download, submit | yes |
| `type` | enter, type, fill in, write | yes |
| `select` | choose from a list, pick, select | yes |
| `upload` | upload, attach, add a scan | yes |
| `read` | read, check, see, review, keep, track | no |
| `wait` | wait, receive, approval | no |
| `office` | visit, go to the office, bring documents to | no |

## `elements`

At most **4**, top to bottom. Their vertical positions come from their order; there is no x/y in the data.

| `type` | What is drawn | Carries a `label` |
| --- | --- | --- |
| `bar` | a neutral heading bar; optional `w` (10 to 100, percent, default 60) | no |
| `text` | three grey lines of text | no |
| `field` | an empty input box | yes |
| `select` | an empty drop-down box | yes |
| `button` | a button | yes |
| `upload` | a dashed upload area with an arrow | yes |
| `checkbox` | a tick box with its words | yes |
| `notice` | a notice box | yes |
| `wait` | a static progress bar | no |
| `office` | a simple building outline | no |

An element may have only these fields: `type`, `label`, `focus`, and (for `bar`) `w`.

### `label`

`[bangla, english]`, both non-empty, **at most 40 characters each**, and:

- **every label's text must appear in the step's own text in that language.** The validator checks that the label is a substring of the step's title or sentence (ignoring case, spacing and the kind of quote mark). A label that is not in the step text is an error. This enforces honesty rule 3.
- take the words from the step; do not translate or "improve" them. If a Bangla ending makes the exact phrase awkward ("জমা দেওয়ার"), pick a nearby exact phrase from the same text, or leave the element without a label. The matching rule is never loosened.
- use the **shortest exact words** that still name the thing. For the focus element this matters most (see below).

### `focus`

`focus: true` marks the element to use. It gets a brass outline, a label chip ("Click: New registration") with a small icon for the `kind`, and the other elements are dimmed by about 35 % (never hidden).

- `click`, `type`, `select` and `upload` need **exactly one** focus element; no kind may have more than one.
- The focus element must carry a label (so it must be a `field`, `select`, `button`, `upload`, `checkbox` or `notice`).
- Keep the focus label near **18 characters** (a warning past 20, an error past 28). Its chip reads "Click: <label>". A chip **never ends in "…"**: when it does not fit one line (a 320 px phone gives it about 210 px) it wraps to two lines and its row gets taller, which counts against the row budget below.
- Where the text lists several equal items ("savings certificates, DPS, insurance"), the first listed is the focus. Exactly one focus is the rule even when a step names three inputs; the others are drawn dimmed and the caption lists everything.
- A focus element that does not match the kind (for example `click` on a `field`) is a **warning**.

## The budget: how much fits on a phone

On a 320 px phone at the smallest text size ("A-") the illustration is about 240 × 150 px (16:10 and it must stay 16:10), and text never goes under 14 px. About **5 rows** fit. The validator counts rows:

| Element | rows |
| --- | --- |
| `bar` | 0.4 |
| `text` | 0.8 |
| `field`, `select`, `button`, `upload`, `checkbox`, `notice`, `wait` | 1 |
| `office` | 2 |
| the label chip of the focus element, one line | +1 |
| the label chip of the focus element, two lines (at the narrowest width) | +1.75 |

More than **5** rows is an error ("too tall for a phone"). Example: an `office` with three labelled elements and a focus (2 + 3 + 1 = 6) is too tall; drop an element. On wider screens the same scene is drawn more roomily (the label of a field sits above its box); on a phone the label sits inside the box.

## What the validator checks (`npm run check:guides`, and `npm test`)

For every step that has a `scene`:

- the third element has no unknown field; the scene has no unknown field;
- `kind` is one of the seven kinds; every element `type` is one of the ten types;
- 1 to 4 elements; at most one focus; exactly one for `click`, `type`, `select`, `upload`;
- `label` only on labelled types, both languages non-empty, at most 40 characters (28 for the focus element's label; a warning past 20);
- **every label's text is in the step's own text, in that language**;
- the row budget above (5);
- warnings: a focus element that does not match the kind.

A `scene` next to a valid `shot` is allowed (it is the fallback) and never required.

## How it is drawn (for maintainers)

- `src/components/shot/StepScene.jsx`: an SVG for the shapes (viewBox 160 × 100, strokes that do not scale) plus HTML words positioned in percent of the same box, with a font size of at least 14 px. The drawing is `aria-hidden`; the step's title and sentence in the caption are the accessible content. Highlight and chip reuse `.ds-mk-*` from `ds-shot.css`; the chip's alignment reuses `chipPlacement` from `shotGeometry.js`.
- `src/utils/sceneGeometry.js`: the pure helpers (validation, the row layout, `stepScene`). Shared by the component, the validator and the tests.
- `src/components/GuideSlideshow.jsx`: chooses screenshot, illustration or the "not added yet" panel, and shows the label strip.
- `tests/guide-scenes.test.mjs`: valid and invalid examples, including a label that is not in the step text.

A button is drawn as wide as its label needs (never under 40 % of the width), so a label is never cut inside it.

## Review

- `docs/ILLUSTRATIONS_REVIEW.md` has one row per step (service, guide, step, the step text in English, kind, elements, labels in both languages) so every illustration can be compared with its step text in one place. It is generated: `node scripts/make-illustrations-review.mjs`.
- `scripts/lib/scene-notes.mjs` holds a short note per step and how sure the choice is: **stated** (kind, elements and words are in the text), **inferred** (the words are in the text, the element type is the usual one for the verb) or **guess** (the text is vague, or the choice between equal items is a guess). The generator fails when a step with an illustration has no note, and a test checks that notes exist for exactly the steps that exist.
- `docs/SCREENSHOT_CHECKLIST.md` (`npm run checklist`) shows, per step, whether the walkthrough shows a real screenshot, an illustration only, or neither.
