import test from "node:test";
import assert from "node:assert/strict";
import {
  CHIP_ROOM_PCT,
  STAGE_RATIO_DEFAULT,
  STAGE_RATIO_MAX,
  STAGE_RATIO_MIN,
  chipPlacement,
  clamp,
  clampMark,
  isIsoDate,
  markProblems,
  monthsSince,
  pctToPx,
  pxToPct,
  stageRatio,
  stepExtra,
  stepMarks,
  stepShot,
} from "../src/utils/shotGeometry.js";

const ok = { shape: "rect", x: 62.5, y: 41, w: 18, h: 6.5, kind: "click", label: ["এখানে ক্লিক করুন", "Click here"] };
const close = (a, b, eps = 1e-9) => assert.ok(Math.abs(a - b) < eps, `${a} vs ${b}`);

test("pixels and percent convert both ways", () => {
  close(pxToPct(720, 1440), 50);
  close(pctToPx(50, 1440), 720);
  close(pxToPct(0, 900), 0);
  for (const size of [390, 844, 1440, 1600]) for (const px of [0, 1, 37, size / 3, size]) close(pctToPx(pxToPct(px, size), size), px, 1e-9);
  assert.equal(pxToPct(10, 0), 0, "a zero-size image never divides by zero");
});

test("clamp and clampMark keep a mark inside the image", () => {
  assert.equal(clamp(5, 0, 3), 3);
  assert.equal(clamp(-2, 0, 3), 0);
  assert.deepEqual(clampMark({ x: -5, y: 90, w: 30, h: 30, kind: "click" }), { x: 0, y: 90, w: 30, h: 10, kind: "click" });
  assert.deepEqual(clampMark({ x: 95, y: -1, w: 20, h: 5 }), { x: 95, y: 0, w: 5, h: 5 });
  const inside = clampMark(ok);
  assert.deepEqual(inside, ok, "a mark already inside is unchanged");
});

test("a valid mark has no problems; every kind of fault is named", () => {
  assert.deepEqual(markProblems(ok), []);
  assert.deepEqual(markProblems({ ...ok, shape: undefined }), [], "shape is optional (rect is the default)");
  const has = (m, re) => assert.ok(markProblems(m).some((p) => re.test(p)), `${JSON.stringify(m)} -> ${markProblems(m).join(" | ")}`);
  has({ ...ok, shape: "circle" }, /shape/);
  has({ ...ok, kind: "tap" }, /kind/);
  has({ ...ok, kind: undefined }, /kind/);
  has({ ...ok, x: -0.1 }, /0 or more/);
  has({ ...ok, y: -3 }, /0 or more/);
  has({ ...ok, w: 0 }, /above 0/);
  has({ ...ok, h: -1 }, /above 0/);
  has({ ...ok, x: 90, w: 12 }, /x \+ w/);
  has({ ...ok, y: 99, h: 2 }, /y \+ h/);
  has({ ...ok, x: "10" }, /x must be a number/);
  has({ ...ok, w: NaN }, /w must be a number/);
  has({ ...ok, label: ["only one"] }, /label/);
  has({ ...ok, label: ["বাংলা", ""] }, /label/);
  has({ ...ok, label: "Click" }, /label/);
  has(null, /not an object/);
  assert.deepEqual(markProblems({ ...ok, x: 82, w: 18 }), [], "touching the right edge is allowed");
  assert.deepEqual(markProblems({ ...ok, x: 0, y: 0, w: 100, h: 100 }), [], "the whole image is allowed");
});

test("isIsoDate accepts real calendar days only", () => {
  assert.ok(isIsoDate("2026-10-05"));
  assert.ok(isIsoDate("2028-02-29"));
  assert.ok(!isIsoDate("2027-02-29"));
  assert.ok(!isIsoDate("2026-13-01"));
  assert.ok(!isIsoDate("2026-10-5"));
  assert.ok(!isIsoDate("5 Oct 2026"));
  assert.ok(!isIsoDate(20261005));
  assert.ok(!isIsoDate(undefined));
});

test("monthsSince counts whole calendar months", () => {
  const now = new Date(2026, 9, 7, 12); // noon, 7 Oct 2026 (local, so the tests do not depend on the time zone)
  assert.equal(monthsSince("2026-10-07", now), 0);
  assert.equal(monthsSince("2026-10-01", now), 0);
  assert.equal(monthsSince("2026-04-08", now), 5);
  assert.equal(monthsSince("2026-04-07", now), 6);
  assert.equal(monthsSince("2026-04-01", now), 6);
  assert.equal(monthsSince("2025-10-07", now), 12);
  assert.ok(monthsSince("2026-11-01", now) < 0, "a future date is negative");
  assert.ok(Number.isNaN(monthsSince("nope", now)));
});

test("chipPlacement keeps the label inside the image", () => {
  // room below: a mark near the top left
  assert.deepEqual(chipPlacement({ x: 10, y: 22, w: 44, h: 7 }), { side: "below", align: "start", maxPct: 90 });
  // the spec's example mark sits right of centre: anchored to its right edge
  assert.deepEqual(chipPlacement({ x: 62.5, y: 41, w: 18, h: 6.5 }), { side: "below", align: "end", maxPct: 80.5 });
  // no room below, room above
  assert.equal(chipPlacement({ x: 10, y: 82, w: 80, h: 12 }).side, "above");
  // no room either way (a tall mark): inside its top edge
  assert.equal(chipPlacement({ x: 10, y: 5, w: 80, h: 90 }).side, "inside");
  // exactly the reserved room still counts as room
  assert.equal(chipPlacement({ x: 0, y: 0, w: 10, h: 100 - CHIP_ROOM_PCT }).side, "below");
  assert.equal(chipPlacement({ x: 0, y: 0, w: 10, h: 100 - CHIP_ROOM_PCT + 0.5 }).side, "inside");
  // the chip never gets a maximum width that reaches past the image edge
  for (const m of [{ x: 0, y: 10, w: 20, h: 5 }, { x: 80, y: 10, w: 20, h: 5 }, { x: 49, y: 10, w: 2, h: 5 }, { x: 0, y: 10, w: 100, h: 5 }]) {
    const p = chipPlacement(m);
    assert.ok(p.maxPct > 0 && p.maxPct <= 100, JSON.stringify(p));
    if (p.align === "start") assert.ok(m.x + p.maxPct <= 100 + 1e-9);
    else assert.ok(m.x + m.w - p.maxPct >= -1e-9);
  }
});

test("stageRatio picks the most common landscape ratio, clamped; none means the stylesheet default", () => {
  const wide = { width: 1440, height: 900 }; // 1.6
  const sq = { width: 1200, height: 900 }; // 1.333
  const tall = { width: 390, height: 844 };
  assert.equal(stageRatio([]), null);
  assert.equal(stageRatio([null, undefined]), null);
  assert.equal(stageRatio([wide]), 1.6);
  assert.equal(stageRatio([wide, tall, wide, sq]), 1.6, "the most common wins");
  assert.equal(stageRatio([sq, wide]), 1.33, "a tie goes to the earlier step");
  assert.equal(stageRatio([tall]), STAGE_RATIO_DEFAULT, "only portrait shots: the default");
  assert.equal(stageRatio([{ width: 3000, height: 600 }]), STAGE_RATIO_MAX);
  assert.equal(stageRatio([{ width: 1000, height: 900 }]), STAGE_RATIO_MIN);
});

test("a step is [title, text] and may carry { shot, marks } as a third element", () => {
  const shot = { src: "/guides/x/y/step-01.webp", width: 10, height: 10 };
  const plain = [["a", "a"], ["b", "b"]];
  const withShot = [["a", "a"], ["b", "b"], { shot, marks: [ok] }];
  assert.equal(stepExtra(plain), null);
  assert.equal(stepShot(plain), null);
  assert.deepEqual(stepMarks(plain), []);
  assert.equal(stepShot(withShot), shot);
  assert.deepEqual(stepMarks(withShot), [ok]);
  assert.deepEqual(stepExtra([["a", "a"], ["b", "b"], { shot }]).marks, [], "marks default to none");
  assert.equal(stepExtra([["a", "a"], ["b", "b"], { marks: [ok] }]), null, "marks without a shot show nothing");
  assert.equal(stepExtra([["a", "a"], ["b", "b"], null]), null);
  assert.equal(stepExtra("not a step"), null);
});

test("a step's points are read with its screenshot and default to none", () => {
  const shot = { src: "/guides/x/y/step-01.webp", width: 10, height: 10 };
  const p = { tone: "red", text: ["ক", "A"] };
  assert.deepEqual(stepExtra([["a", "a"], ["b", "b"], { shot, points: [p] }]).points, [p]);
  assert.deepEqual(stepExtra([["a", "a"], ["b", "b"], { shot }]).points, []);
  assert.deepEqual(stepExtra([["a", "a"], ["b", "b"], { shot, points: "no" }]).points, []);
});
