import test from "node:test";
import assert from "node:assert/strict";
import { chipRect, rectsOverlap, separateChips } from "../src/utils/shotGeometry.js";

// The two highlights the NID start page used to have (a fixed fixture: the live NID guide now shows annotated captures with no site highlights).
const marks = [
  { shape: "rect", x: 13.9, y: 73.2, w: 19.4, h: 15.1, kind: "click", label: ["রেজিস্টার করুন-এ ক্লিক করুন", "Click Register (you have an NID card)"] },
  { shape: "rect", x: 40.8, y: 72.5, w: 19.3, h: 15.8, kind: "click", label: ["আবেদন করুন-এ ক্লিক করুন", "Click Apply (no NID card yet)"] },
];

// measured chip sizes (px) from the browser at 1280, 390 and 320 (A-), English and Bangla
const CASES = [
  { name: "1280 walkthrough, Bangla", bounds: { w: 567, h: 328 }, sizes: [{ w: 239, h: 30 }, { w: 234, h: 30 }] },
  { name: "1280 walkthrough, English", bounds: { w: 567, h: 328 }, sizes: [{ w: 319, h: 30 }, { w: 263, h: 30 }] },
  { name: "390 walkthrough, Bangla", bounds: { w: 329, h: 191 }, sizes: [{ w: 239, h: 30 }, { w: 234, h: 30 }] },
  { name: "390 walkthrough, English", bounds: { w: 329, h: 191 }, sizes: [{ w: 319, h: 30 }, { w: 263, h: 30 }] },
  { name: "320 A- walkthrough, Bangla", bounds: { w: 260, h: 150 }, sizes: [{ w: 228, h: 30 }, { w: 224, h: 30 }] },
  { name: "320 A- walkthrough, English", bounds: { w: 260, h: 150 }, sizes: [{ w: 252, h: 44 }, { w: 252, h: 44 }] },
  { name: "enlarged 720, English", bounds: { w: 720, h: 417 }, sizes: [{ w: 319, h: 30 }, { w: 263, h: 30 }] },
];

test("the two NID chips never overlap each other, a highlight, or a number badge, at any size", () => {
  for (const c of CASES) {
    const r = separateChips(marks, c.sizes, c.bounds);
    const rects = r.positions.map((p, i) => ({ x: p.x, y: p.y, w: c.sizes[i].w, h: c.sizes[i].h }));
    assert.equal(rects.length, 2, c.name);
    assert.ok(!rectsOverlap(rects[0], rects[1]), `${c.name}: chips overlap ${JSON.stringify(rects)}`);
    marks.forEach((m, j) => {
      const px = { x: (m.x / 100) * c.bounds.w, y: (m.y / 100) * c.bounds.h, w: (m.w / 100) * c.bounds.w, h: (m.h / 100) * c.bounds.h };
      const ring = { x: px.x - 4, y: px.y - 4, w: px.w + 8, h: px.h + 8 };
      const badge = { x: px.x - 6, y: px.y - 6, w: 26, h: 26 };
      rects.forEach((rc, i) => {
        assert.ok(!rectsOverlap(rc, ring), `${c.name}: chip ${i + 1} covers highlight ${j + 1}`);
        assert.ok(!rectsOverlap(rc, badge), `${c.name}: chip ${i + 1} covers badge ${j + 1}`);
      });
    });
    rects.forEach((rc, i) => {
      assert.ok(rc.x >= 0 && rc.y >= 0 && rc.x + rc.w <= c.bounds.w + 0.01 && rc.y + rc.h <= c.bounds.h + 0.01, `${c.name}: chip ${i + 1} leaves the image ${JSON.stringify(rc)}`);
    });
    // the order of the marks is the order of the chips, top to bottom
    assert.ok(rects[0].y < rects[1].y, `${c.name}: chip 1 is above chip 2`);
  }
});

test("chips that do not collide stay next to their own marks", () => {
  const far = [
    { x: 5, y: 20, w: 15, h: 10, kind: "click", label: ["ক", "A"] },
    { x: 70, y: 60, w: 15, h: 10, kind: "click", label: ["খ", "B"] },
  ];
  const sizes = [{ w: 90, h: 28 }, { w: 90, h: 28 }];
  const r = separateChips(far, sizes, { w: 800, h: 500 });
  assert.equal(r.stacked, false);
  far.forEach((m, i) => {
    const nat = chipRect(m, sizes[i], { w: 800, h: 500 });
    assert.deepEqual(r.positions[i], { x: nat.x, y: nat.y });
  });
});

test("a single highlight is never stacked", () => {
  const r = separateChips([marks[0]], [{ w: 239, h: 30 }], { w: 329, h: 191 });
  assert.equal(r.stacked, false);
});

test("when there is no room above the highlights the chips go below them", () => {
  const top = [
    { x: 10, y: 3, w: 30, h: 12, kind: "click", label: ["ক", "A"] },
    { x: 20, y: 5, w: 30, h: 12, kind: "click", label: ["খ", "B"] },
  ];
  const sizes = [{ w: 200, h: 30 }, { w: 200, h: 30 }];
  const b = { w: 800, h: 500 };
  const r = separateChips(top, sizes, b);
  assert.equal(r.stacked, true);
  const markBottom = Math.max(...top.map((m) => ((m.y + m.h) / 100) * b.h));
  assert.ok(r.positions[0].y >= markBottom, "below the marks");
  assert.ok(r.positions[1].y > r.positions[0].y);
});
