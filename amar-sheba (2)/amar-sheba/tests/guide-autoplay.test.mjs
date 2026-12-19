import test from "node:test";
import assert from "node:assert/strict";
import { AUTOPLAY_MS, autoplayState, isRunning, nextIndex, prevIndex, wrapIndex } from "../src/utils/guideAutoplay.js";

test("the step interval is long enough to read an annotated screenshot (7 to 8 seconds)", () => {
  assert.ok(AUTOPLAY_MS >= 7000 && AUTOPLAY_MS <= 8000, String(AUTOPLAY_MS));
});

test("it autoplays on load: nothing held, not stopped, motion allowed, several steps", () => {
  assert.equal(autoplayState({ total: 6 }), "running");
  assert.ok(isRunning(autoplayState({ total: 6 })));
});

test("it pauses while the pointer is over, focus is inside, or the enlarged view is open", () => {
  assert.equal(autoplayState({ hold: true, total: 6 }), "paused");
  assert.ok(!isRunning(autoplayState({ hold: true, total: 6 })));
});

test("it stops for good after the first click on an arrow or a dot, even when nothing is held", () => {
  assert.equal(autoplayState({ stopped: true, total: 6 }), "stopped");
  assert.equal(autoplayState({ stopped: true, hold: true, total: 6 }), "stopped");
  assert.ok(!isRunning(autoplayState({ stopped: true, total: 6 })));
});

test("it never autoplays under prefers-reduced-motion, whatever else is true", () => {
  for (const stopped of [false, true]) for (const hold of [false, true]) for (const total of [1, 6]) {
    const st = autoplayState({ reduced: true, stopped, hold, total });
    assert.equal(st, "reduced-motion");
    assert.ok(!isRunning(st));
  }
});

test("a guide with one step, or none, has nothing to advance to", () => {
  assert.equal(autoplayState({ total: 1 }), "single");
  assert.equal(autoplayState({ total: 0 }), "single");
  assert.ok(!isRunning(autoplayState({ total: 1 })));
});

test("running is true in exactly one state", () => {
  const all = [];
  for (const reduced of [false, true]) for (const stopped of [false, true]) for (const hold of [false, true]) for (const total of [0, 1, 2, 6]) all.push(autoplayState({ reduced, stopped, hold, total }));
  assert.deepEqual([...new Set(all)].sort(), ["paused", "reduced-motion", "running", "single", "stopped"]);
  assert.equal(all.filter(isRunning).length, 1 * 1 * 1 * 2, "only (not reduced, not stopped, not held) with 2 or 6 steps");
});

test("the arrows and the dots wrap around", () => {
  assert.equal(nextIndex(0, 6), 1);
  assert.equal(nextIndex(5, 6), 0);
  assert.equal(prevIndex(0, 6), 5);
  assert.equal(prevIndex(3, 6), 2);
  assert.equal(wrapIndex(-7, 6), 5);
  assert.equal(wrapIndex(13, 6), 1);
  assert.equal(wrapIndex(4, 0), 0, "no steps: index 0, never NaN");
  assert.equal(nextIndex(0, 1), 0);
});
