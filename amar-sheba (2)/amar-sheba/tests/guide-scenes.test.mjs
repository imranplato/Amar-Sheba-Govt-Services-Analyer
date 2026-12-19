import test, { after } from "node:test";
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { checkGuides, stepFilePath, stepSrc } from "../scripts/lib/guide-checks.mjs";
import {
  CHIP_CHROME_PX,
  CHIP_EM_PER_CHAR,
  CHIP_WEIGHT,
  MAX_ROWS,
  MIN_ROW_PX,
  SCENE_RATIO,
  canon,
  chipLines,
  sceneLayout,
  sceneProblems,
  sceneRows,
  sceneWarnings,
  stepScene,
  stepWords,
  textCovers,
} from "../src/utils/sceneGeometry.js";
import { SERVICES } from "../src/data/services.js";

const NOW = new Date(2026, 9, 7, 12);

const tmpRoots = [];
function project(files = {}) {
  const root = mkdtempSync(join(tmpdir(), "scenes-check-"));
  tmpRoots.push(root);
  for (const [rel, buf] of Object.entries(files)) {
    mkdirSync(dirname(join(root, rel)), { recursive: true });
    writeFileSync(join(root, rel), buf);
  }
  return root;
}
after(() => tmpRoots.forEach((r) => rmSync(r, { recursive: true, force: true })));

// the step text every example below is written against
const TITLE = ["পোর্টালে যান", "Open the portal"];
const BODY = ["'নতুন নিবন্ধন' বেছে নিন এবং জন্ম নিবন্ধন নম্বর লিখুন।", "Choose 'New registration' and enter your birth registration number."];
const stepsOf = (extra) => [{ id: "t", guides: [{ id: "g", steps: [[TITLE, BODY, ...(extra === undefined ? [] : [extra])]] }] }];
const run = (extra, root = project()) => checkGuides({ services: stepsOf(extra), root, now: NOW });
const hasError = (r, re) => assert.ok(r.errors.some((e) => re.test(e)), `expected /${re}/ in:\n${r.errors.join("\n")}`);

const button = (over = {}) => ({ type: "button", label: ["নতুন নিবন্ধন", "New registration"], focus: true, ...over });
const field = (over = {}) => ({ type: "field", label: ["জন্ম নিবন্ধন নম্বর", "birth registration number"], ...over });
const scene = (over = {}) => ({ kind: "click", elements: [{ type: "bar", w: 60 }, button()], ...over });
const ok = (sc) => run({ scene: sc });

// a tiny WebP header, only for "a scene may sit beside a valid shot"
function webp(w, h) {
  const b = Buffer.alloc(30);
  b.write("RIFF", 0);
  b.writeUInt32LE(b.length - 8, 4);
  b.write("WEBP", 8);
  b.write("VP8X", 12);
  b.writeUInt32LE(10, 16);
  b.writeUIntLE(w - 1, 24, 3);
  b.writeUIntLE(h - 1, 27, 3);
  return b;
}

test("a correct illustration passes, in a step with no screenshot", () => {
  const r = ok(scene());
  assert.deepEqual(r.errors, []);
  assert.deepEqual(r.warnings, []);
  assert.equal(r.stats.scenes, 1);
  assert.equal(r.stats.shots, 0);
});

test("all seven kinds and all ten element types are accepted", () => {
  assert.deepEqual(ok({ kind: "type", elements: [field({ focus: true })] }).errors, []);
  assert.deepEqual(ok({ kind: "select", elements: [{ type: "select", label: ["নতুন নিবন্ধন", "New registration"], focus: true }] }).errors, []);
  assert.deepEqual(ok({ kind: "upload", elements: [{ type: "upload", label: ["জন্ম নিবন্ধন নম্বর", "birth registration number"], focus: true }] }).errors, []);
  assert.deepEqual(ok({ kind: "read", elements: [{ type: "bar" }, { type: "text" }, { type: "text" }] }).errors, []);
  assert.deepEqual(ok({ kind: "wait", elements: [{ type: "bar" }, { type: "wait" }] }).errors, []);
  assert.deepEqual(ok({ kind: "office", elements: [{ type: "office" }, { type: "notice", label: ["নতুন নিবন্ধন", "New registration"] }] }).errors, []);
  assert.deepEqual(ok({ kind: "click", elements: [{ type: "checkbox", label: ["নতুন নিবন্ধন", "New registration"], focus: true }] }).errors, []);
});

test("a read scene without any label and without a focus element is valid (the generic scene)", () => {
  assert.deepEqual(ok({ kind: "read", elements: [{ type: "bar", w: 60 }, { type: "text" }, { type: "text" }] }).errors, []);
});

test("a scene may exist beside a valid screenshot, as its fallback", () => {
  const shot = { src: stepSrc("t", "g", 1), width: 1440, height: 900, alt: ["পোর্টালের পাতা", "The portal page"], capturedAt: "2026-10-05" };
  const root = project({ [stepFilePath("t", "g", 1)]: webp(1440, 900) });
  const r = run({ shot, marks: [], scene: scene() }, root);
  assert.deepEqual(r.errors, []);
  assert.equal(r.stats.shots, 1);
  assert.equal(r.stats.scenes, 1);
});

test("a scene needs a valid kind and valid element types", () => {
  hasError(ok(scene({ kind: "tap" })), /scene: kind must be one of/);
  hasError(ok(scene({ elements: [{ type: "menu" }, button()] })), /element 1: type must be one of/);
  hasError(ok({ kind: "read" }), /elements must be a list/);
  hasError(ok({ kind: "read", elements: [] }), /elements must be a list/);
  hasError(ok("click"), /scene must be an object/);
});

test("at most four elements", () => {
  const four = ok({ kind: "read", elements: [{ type: "bar" }, { type: "text" }, { type: "text" }, { type: "bar" }] });
  assert.deepEqual(four.errors, []);
  hasError(ok({ kind: "read", elements: [{ type: "bar" }, { type: "text" }, { type: "text" }, { type: "bar" }, { type: "text" }] }), /at most 4 elements \(got 5\)/);
});

test("click, type, select and upload need exactly one focus element", () => {
  hasError(ok({ kind: "click", elements: [button({ focus: undefined })] }), /needs exactly one focus element \(got 0\)/);
  hasError(ok({ kind: "type", elements: [field(), { type: "bar" }] }), /needs exactly one focus element \(got 0\)/);
  hasError(ok({ kind: "click", elements: [button(), button()] }), /at most 1 focus element \(got 2\)/);
  // read, wait and office may have none
  assert.deepEqual(ok({ kind: "wait", elements: [{ type: "wait" }] }).errors, []);
});

test("the focus element must be one that carries a label, with both languages", () => {
  hasError(ok({ kind: "click", elements: [{ type: "bar", focus: true }, button({ focus: undefined })] }), /focus element must be one of/);
  // a generic highlighted button with no words is valid: ring and spotlight, no chip
  assert.deepEqual(ok({ kind: "click", elements: [{ type: "button", focus: true }, { type: "notice", label: ["নতুন নিবন্ধন", "New registration"] }] }).errors, []);
  // ... but a half-written label is not
  hasError(ok({ kind: "click", elements: [{ type: "button", label: ["নতুন নিবন্ধন"], focus: true }] }), /label must be \[bangla, english\]/);
});

test("a label needs both languages", () => {
  hasError(ok(scene({ elements: [button({ label: ["নতুন নিবন্ধন"] })] })), /label must be \[bangla, english\]/);
  hasError(ok(scene({ elements: [button({ label: ["নতুন নিবন্ধন", ""] })] })), /label must be \[bangla, english\]/);
  hasError(ok(scene({ elements: [button({ label: "New registration" })] })), /label must be \[bangla, english\]/);
});

test("every label's words must be in the step's own text, in that language", () => {
  // English label not in the English text
  hasError(ok(scene({ elements: [button({ label: ["নতুন নিবন্ধন", "Register now"] })] })), /the en label "Register now" is not in this step's own English text/);
  // Bangla label not in the Bangla text
  hasError(ok(scene({ elements: [button({ label: ["অন্য একটি লেখা", "New registration"] })] })), /the bn label "অন্য একটি লেখা" is not in this step's own Bangla text/);
  // a label may be a substring, in any case, of the title or the sentence
  assert.deepEqual(ok(scene({ elements: [button({ label: ["নতুন নিবন্ধন", "new REGISTRATION"] })] })).errors, []);
  assert.deepEqual(ok(scene({ elements: [button({ label: ["পোর্টালে যান", "Open the portal"] })] })).errors, []);
});

test("an unlabelled element type cannot carry a label, and w is only for a bar", () => {
  hasError(ok(scene({ elements: [{ type: "bar", label: ["নতুন নিবন্ধন", "New registration"] }, button()] })), /a bar carries no label/);
  hasError(ok(scene({ elements: [{ type: "text", label: ["নতুন নিবন্ধন", "New registration"] }, button()] })), /a text carries no label/);
  hasError(ok(scene({ elements: [{ type: "bar", w: 3 }, button()] })), /w is only for a bar/);
  hasError(ok(scene({ elements: [button({ w: 50 })] })), /w is only for a bar/);
});

test("unknown fields are reported, not ignored", () => {
  hasError(ok(scene({ title: "x" })), /unknown scene field "title"/);
  hasError(ok(scene({ elements: [button({ colour: "red" })] })), /unknown field "colour"/);
  hasError(run({ shot: undefined, scenes: [] }), /unknown field "scenes"/);
});

test("a label over 40 characters is an error", () => {
  const long = "New registration number and date of birth.";
  const root = project();
  const r = checkGuides({
    services: [{ id: "t", guides: [{ id: "g", steps: [[TITLE, [BODY[0], BODY[1] + " " + long], { scene: { kind: "click", elements: [{ type: "button", label: ["নতুন নিবন্ধন", long], focus: true }] } }]] }] }],
    root,
    now: NOW,
  });
  hasError(r, /the en label is over 40 characters/);
});

test("too many rows for a phone is an error: an office plus three labelled elements", () => {
  const sc = { kind: "click", elements: [{ type: "office" }, button(), button({ focus: undefined }), button({ focus: undefined })] };
  hasError(ok(sc), /too tall for a phone/);
  assert.ok(sceneRows(sc.elements) > MAX_ROWS);
  // the same without a focus (no chip row) is exactly at the limit, which is allowed
  assert.equal(sceneRows([{ type: "office" }, { type: "button" }, { type: "button" }, { type: "button" }]), MAX_ROWS);
  // a short focus label keeps its chip to one row; a long one needs the taller two-line row
  assert.equal(sceneRows([{ type: "button", focus: true, label: ["ক", "OK"] }], { kind: "click", width: 240 }), 2);
  assert.equal(sceneRows([{ type: "button", focus: true, label: ["নতুন নিবন্ধন", "New registration"] }], { kind: "click", width: 240 }), 1 + 1.75);
  assert.equal(sceneRows([{ type: "button", focus: true, label: ["ক", "OK"] }, { type: "field" }, { type: "field" }, { type: "field" }]), 5);
  // a focus element with no words has no chip, so it takes no chip row
  assert.equal(sceneRows([{ type: "button", focus: true }, { type: "field" }, { type: "field" }, { type: "field" }]), 4);
});

test("a focus element that does not match the kind is a warning, not an error", () => {
  const sc = { kind: "type", elements: [button()] };
  assert.deepEqual(ok(sc).errors, []);
  assert.match(ok(sc).warnings[0], /kind "type" usually acts on field/);
  assert.deepEqual(sceneWarnings(scene()), []);
});

// ---- the helpers ----

test("canon makes quotes, case and spacing comparable", () => {
  assert.equal(canon("  ‘New  Registration’ "), "'new registration'");
  assert.ok(textCovers("new registration", "Go to x and choose 'New registration'."));
  assert.ok(!textCovers("register", "Go to x and choose 'New registration'."));
  assert.ok(!textCovers("", "anything"));
  assert.deepEqual(stepWords([["অ", "A"], ["ব", "B"]], 1), ["A", "B"]);
});

test("stepScene makes a scene safe to draw and ignores what cannot be drawn", () => {
  assert.equal(stepScene([TITLE, BODY]), null);
  assert.equal(stepScene([TITLE, BODY, {}]), null);
  assert.equal(stepScene([TITLE, BODY, { scene: { kind: "click", elements: [] } }]), null);
  const sc = stepScene([
    TITLE,
    BODY,
    { scene: { kind: "weird", elements: [{ type: "menu" }, { type: "bar", w: 70 }, { type: "button", label: ["ক", "A"], focus: true }, { type: "button", focus: true }, { type: "text" }, { type: "text" }, { type: "text" }] } },
  ]);
  assert.equal(sc.kind, "read", "an unknown kind falls back to read");
  assert.equal(sc.elements.length, 4, "unknown types are dropped and the list is cut at four");
  assert.deepEqual(sc.elements[0], { type: "bar", w: 70 });
  assert.equal(sc.elements[1].focus, true);
  assert.equal(sc.elements[2].focus, true, "a focus element without a label is a highlight with no chip");
  assert.equal(sc.elements[2].label, undefined);
});

test("layout: every labelled row is tall enough for one 14px line at the smallest phone size, and rows never overlap", () => {
  // 320px wide viewport (A- text size) -> a 240px wide illustration -> 150px tall
  const worst = [
    [{ type: "field", label: ["ক", "A"], focus: true }, { type: "field", label: ["খ", "B"] }, { type: "field", label: ["গ", "C"] }, { type: "button", label: ["ঘ", "D"] }],
    [{ type: "bar" }, { type: "text" }, { type: "field", label: ["ক", "A"] }, { type: "button", label: ["খ", "B"], focus: true }],
    [{ type: "office" }, { type: "notice", label: ["ক", "A"], focus: true }, { type: "button", label: ["খ", "B"] }],
    [{ type: "button", label: ["ক", "A"], focus: true }, { type: "button", label: ["খ", "B"] }, { type: "checkbox", label: ["গ", "C"] }, { type: "upload", label: ["ঘ", "D"] }],
  ];
  for (const els of worst) {
    assert.ok(sceneRows(els) <= MAX_ROWS, "the example is itself within budget");
    // [address bar band %, box height px]: the walkthrough frame has no band (150px at a 320px
    // viewport with the A- text size); the enlarged view draws its own band and is at least 320px
    // wide (200px tall)
    for (const [top, h] of [[0, 150], [13, 200]]) {
      const L = sceneLayout(els, { height: h, top });
      const rows = [...L.items.map((it) => ({ y: it.y, h: it.h, label: !!it.label })), ...L.chips.map((c) => ({ y: c.y, h: c.h, label: true }))].sort((a, b) => a.y - b.y);
      for (const r of rows) if (r.label) assert.ok((r.h / 100) * h >= MIN_ROW_PX - 0.01, `row ${JSON.stringify(r)} is ${(r.h / 100) * h}px tall (mode ${L.mode}, top ${top})`);
      for (let i = 1; i < rows.length; i++) assert.ok(rows[i].y >= rows[i - 1].y + rows[i - 1].h - 0.001, `rows overlap in ${L.mode} mode: ${JSON.stringify(rows)}`);
      const last = rows[rows.length - 1];
      assert.ok(last.y + last.h <= 100.001, "nothing leaves the box");
      assert.ok(rows[0].y >= top, "nothing is drawn over the address bar");
      assert.equal(L.chips.length, els.filter((e) => e.focus).length);
      for (const c of L.chips) assert.ok(c.y >= L.items[c.i].y + L.items[c.i].h - 0.001, "the chip sits under its element");
    }
  }
});

test("layout: a tall box uses the roomy layout (label above the field); a crowded phone box the compact one", () => {
  const els = [{ type: "field", label: ["ক", "A"], focus: true }, { type: "field", label: ["খ", "B"] }, { type: "field", label: ["গ", "C"] }, { type: "button", label: ["ঘ", "D"] }];
  assert.equal(sceneLayout(els, { height: 150 }).mode, "compact");
  assert.equal(sceneLayout(els, { height: 400 }).mode, "roomy");
  // two elements fit the roomy layout even at 150px: it is chosen by what fits, not by the width
  assert.equal(sceneLayout(els.slice(0, 2), { height: 150 }).mode, "roomy");
  assert.equal(SCENE_RATIO, 1.6);
  assert.equal(CHIP_WEIGHT, 1);
});

test("layout: the chip keeps the alignment rule of the screenshot highlights", () => {
  const L = sceneLayout([{ type: "button", label: ["ক", "A"], focus: true }], { height: 300 });
  assert.equal(L.chips[0].align, "start");
  assert.ok(L.chips[0].maxPct <= 100);
});

test("the real guide data: every step still reads as [title, text] and no illustration is invalid", () => {
  const r = checkGuides({ services: SERVICES, root: project(), now: NOW });
  // (no screenshot files exist in the empty root, so only scene errors are of interest here)
  assert.deepEqual(r.errors.filter((e) => /scene/.test(e)), []);
  for (const s of SERVICES) for (const g of s.guides) for (const st of g.steps) assert.ok(Array.isArray(st[0]) && Array.isArray(st[1]));
});

test("a long focus label is a warning (its chip needs two lines on a small phone), not an error", () => {
  const sc = { kind: "type", elements: [field({ focus: true })] }; // "birth registration number" is 25 characters
  const r = ok(sc);
  assert.deepEqual(r.errors, []);
  assert.ok(r.warnings.some((w) => /focus label is over 20 characters/.test(w)), r.warnings.join("\n"));
  assert.deepEqual(ok({ kind: "click", elements: [{ type: "button", label: ["নতুন নিবন্ধন", "New registration"], focus: true }] }).warnings, []);
});

// ---- chip wrapping (decision: a chip never ends in an ellipsis; at narrow widths it wraps to two lines) ----

test("a chip that does not fit one line at 320px wraps to two lines; at 390px the same chip is one line", () => {
  // widths measured in the browser: 240px = a 320px viewport at the A- text size, 305px = 390px
  const label = ["নতুন নিবন্ধন", "New registration"]; // "Click: New registration" = 23 characters
  assert.equal(chipLines({ kind: "click", label, width: 240 }), 2);
  assert.equal(chipLines({ kind: "click", label, width: 305 }), 1);
  // a short label is one line at both
  assert.equal(chipLines({ kind: "type", label: ["মোবাইল নম্বর", "mobile number"], width: 240 }), 1);
  assert.equal(chipLines({ kind: "type", label: ["মোবাইল নম্বর", "mobile number"], width: 305 }), 1);
  // the longest focus label the validator allows (28 characters) always fits two lines
  const longest = ["ক".repeat(28), "x".repeat(28)];
  assert.equal(chipLines({ kind: "select", label: longest, width: 240 }), 2);
  const need = [...("Select: " + "x".repeat(28))].length * CHIP_EM_PER_CHAR * 14 + CHIP_CHROME_PX;
  assert.ok(need <= 2 * ((240 * 88) / 100) - 2 * CHIP_CHROME_PX + CHIP_CHROME_PX, "two lines of the 211px slot hold the longest allowed chip");
});

test("layout at 320px and 390px: a two-line chip gets a taller row, nothing overlaps and no text row is under 22px", () => {
  const els = [
    { type: "field", label: ["জন্ম তারিখ", "date of birth"], focus: true },
    { type: "field", label: ["মোবাইল নম্বর", "mobile number"] },
    { type: "button", label: ["নতুন নিবন্ধন", "New registration"], focus: false },
  ];
  const longFocus = [{ ...els[0], label: ["নিবন্ধন নম্বর যাচাই", "registration number"] }, els[1], els[2]];
  for (const [width, height] of [[240, 150], [305, 191]]) {
    for (const set of [els, longFocus]) {
      const L = sceneLayout(set, { width, height, kind: "type" });
      const c = L.chips[0];
      assert.equal(c.lines, chipLines({ kind: "type", label: set[0].label, width }));
      if (c.lines === 2) assert.ok((c.h / 100) * height >= 38 - 0.01, `a two-line chip row is ${(c.h / 100) * height}px tall at ${width}px`);
      else assert.ok((c.h / 100) * height >= MIN_ROW_PX - 0.01);
      const rows = [...L.items.map((it) => ({ y: it.y, h: it.h })), ...L.chips.map((x) => ({ y: x.y, h: x.h }))].sort((a, b) => a.y - b.y);
      for (let i = 1; i < rows.length; i++) assert.ok(rows[i].y >= rows[i - 1].y + rows[i - 1].h - 0.001, `overlap at ${width}px: ${JSON.stringify(rows)}`);
      for (const it of L.items) if (it.label) assert.ok((it.h / 100) * height >= MIN_ROW_PX - 0.01, `${it.type} row ${(it.h / 100) * height}px at ${width}px`);
    }
  }
  // "registration number" needs two lines at 240px and one at 305px
  assert.equal(sceneLayout(longFocus, { width: 240, height: 150, kind: "type" }).chips[0].lines, 2);
  assert.equal(sceneLayout(longFocus, { width: 305, height: 191, kind: "type" }).chips[0].lines, 1);
});

test("a chip measured to wrap in the browser is forced to two lines (the layout takes the measurement)", () => {
  const els = [{ type: "button", label: ["ক", "OK"], focus: true }, { type: "bar" }];
  const a = sceneLayout(els, { width: 305, height: 191, kind: "click" });
  const b = sceneLayout(els, { width: 305, height: 191, kind: "click", forced: new Set([0]) });
  assert.equal(a.chips[0].lines, 1);
  assert.equal(b.chips[0].lines, 2);
  assert.ok(b.chips[0].h > a.chips[0].h);
});

// ---- the real guides (Part B): every step has an illustration, with a review note ----

import { stepShot } from "../src/utils/shotGeometry.js";
import { SCENE_NOTES } from "../scripts/lib/scene-notes.mjs";

test("every step of every guide has a valid illustration and a review note", () => {
  const keys = [];
  for (const s of SERVICES) {
    for (const g of s.guides) {
      g.steps.forEach((st, i) => {
        const key = `${s.id}/${g.id}/${i + 1}`;
        // a step shown by an owner-supplied screenshot alone (no illustration, no site highlights) needs neither
        if (!stepScene(st) && stepShot(st)) return;
        keys.push(key);
        assert.ok(stepScene(st), `${key} has no illustration`);
        assert.ok(["stated", "inferred", "guess"].includes(SCENE_NOTES[key] && SCENE_NOTES[key].basis), `${key} has no review note`);
        assert.ok(SCENE_NOTES[key].note.length > 10, `${key} note is empty`);
        const sc = st[2].scene;
        assert.deepEqual(sceneProblems(sc, { bn: stepWords(st, 0), en: stepWords(st, 1) }), [], key);
      });
    }
  }
  assert.deepEqual(Object.keys(SCENE_NOTES).sort(), keys.sort(), "notes exist for exactly the steps that exist");
});

test("every real illustration lays out cleanly at 320px (A-), 390px, 768px and 1280px", () => {
  // illustration widths measured in the browser at those viewports; height is 16:10
  const widths = [240, 305, 625, 568];
  for (const s of SERVICES) {
    for (const g of s.guides) {
      g.steps.forEach((st, i) => {
        const sc = stepScene(st);
        if (!sc) return; // screenshot-only step
        for (const width of widths) {
          const height = width / SCENE_RATIO;
          const L = sceneLayout(sc.elements, { width, height, kind: sc.kind });
          const rows = [...L.items.map((it) => ({ y: it.y, h: it.h, label: !!it.label, what: it.type })), ...L.chips.map((c) => ({ y: c.y, h: c.h, label: true, what: "chip" }))].sort((a, b) => a.y - b.y);
          const at = `${s.id}/${g.id}/${i + 1} at ${width}px (${L.mode})`;
          for (let k = 1; k < rows.length; k++) assert.ok(rows[k].y >= rows[k - 1].y + rows[k - 1].h - 0.001, `${at}: rows overlap`);
          const last = rows[rows.length - 1];
          assert.ok(last.y + last.h <= 100.001, `${at}: leaves the box`);
          for (const r of rows) if (r.label) assert.ok((r.h / 100) * height >= MIN_ROW_PX - 0.01, `${at}: ${r.what} row is ${((r.h / 100) * height).toFixed(1)}px`);
          if (width === 240) assert.ok(sceneRows(sc.elements, { kind: sc.kind, width }) <= MAX_ROWS, `${at}: over the row budget`);
        }
      });
    }
  }
});

test("an unlabelled focus element is highlighted but has no chip and takes no chip row", () => {
  const els = [{ type: "button", focus: true }, { type: "notice", label: ["ক", "A"] }, { type: "notice", label: ["খ", "B"] }];
  const sc = stepScene(["t", "t", { scene: { kind: "click", elements: els } }]);
  assert.equal(sc.elements[0].focus, true);
  const L = sceneLayout(sc.elements, { width: 240, height: 150, kind: "click" });
  assert.equal(L.chips.length, 0);
  assert.ok(L.items[0].focus);
  assert.equal(sceneRows(els, { kind: "click" }), 3);
});
