import test from "node:test";
import assert from "node:assert/strict";
import { SERVICES, findService, findGuide } from "../src/data/services.js";
import { parseHashString } from "../src/utils/route.js";
import { SHOWCASE_MS, createShowcaseTimer, isShowcaseRunning, showcaseFacts, showcaseHref, showcaseItems, showcaseState, wrap } from "../src/utils/heroShowcase.js";

test("the slides are every guide of every service, in data order, each once", () => {
  const items = showcaseItems(SERVICES);
  const expected = SERVICES.flatMap((s) => s.guides.map((g) => `${s.id}/${g.id}`));
  assert.deepEqual(items.map((i) => `${i.s.id}/${i.g.id}`), expected);
  assert.equal(new Set(expected).size, expected.length);
  // every service is represented
  for (const s of SERVICES) assert.ok(items.some((i) => i.s.id === s.id), `service ${s.id} has a slide`);
});

test("the slides follow the data: a guide added to a service appears, an unlinkable one is skipped", () => {
  const svc = [
    { id: "a", guides: [{ id: "a1", title: ["ক", "A1"] }, { id: "", title: ["x", "x"] }, { id: "a3" }] },
    { id: "b", guides: [{ id: "b1", title: ["খ", "B1"] }] },
    { id: "c" }, // no guides array
    null,
  ];
  assert.deepEqual(showcaseItems(svc).map((i) => i.g.id), ["a1", "b1"]);
  assert.deepEqual(showcaseItems(null), []);
});

test("every slide opens a route the app has: the guide page of that very guide", () => {
  for (const it of showcaseItems(SERVICES)) {
    const href = showcaseHref(it);
    const route = parseHashString(href);
    assert.equal(route.page, "guide");
    assert.equal(route.sid, it.s.id);
    assert.equal(route.gid, it.g.id);
    const s = findService(route.sid);
    assert.ok(s, "service resolves");
    assert.ok(findGuide(s, route.gid), "guide resolves");
  }
});

test("a slide without a guide id links to its service page; one without a service has no link", () => {
  assert.equal(showcaseHref({ s: { id: "nid" }, g: {} }), "#/s/nid");
  assert.equal(parseHashString(showcaseHref({ s: { id: "nid" }, g: null })).page, "service");
  assert.equal(showcaseHref({ s: {}, g: { id: "x" } }), null);
  assert.equal(showcaseHref(null), null);
  // ids are encoded, so a odd id can never break out of the route
  assert.equal(showcaseHref({ s: { id: "a/b" }, g: { id: "c d" } }), "#/s/a%2Fb/c%20d");
});

test("facts are only what the data has; nothing is invented", () => {
  assert.deepEqual(showcaseFacts({}), []);
  assert.deepEqual(showcaseFacts({ time: ["", ""], feeShort: [" ", ""], steps: [] }), []);
  assert.deepEqual(showcaseFacts({ time: ["১ দিন", "1 day"] }).map((f) => f.key), ["time"]);
  const full = showcaseFacts({ time: ["a", "b"], feeShort: ["c", "d"], steps: [1, 2, 3] });
  assert.deepEqual(full.map((f) => f.key), ["time", "fee", "steps"]);
  assert.equal(full[2].count, 3);
  // and for every real guide the facts match the data
  for (const it of showcaseItems(SERVICES)) {
    const keys = showcaseFacts(it.g).map((f) => f.key);
    assert.equal(keys.includes("steps"), it.g.steps.length > 0);
  }
});

test("rotation state: running only when nothing holds it", () => {
  const base = { total: 8, reduced: false, userPaused: false, hold: false };
  assert.equal(showcaseState(base), "running");
  assert.equal(isShowcaseRunning(showcaseState(base)), true);
  assert.equal(showcaseState({ ...base, hold: true }), "held"); // hover, focus or a search preview
  assert.equal(showcaseState({ ...base, userPaused: true }), "paused-by-user");
  assert.equal(showcaseState({ ...base, userPaused: true, hold: true }), "paused-by-user"); // the visitor's pause wins
  assert.equal(showcaseState({ ...base, reduced: true }), "reduced-motion"); // never auto-rotates
  assert.equal(showcaseState({ ...base, total: 1 }), "single");
  assert.equal(showcaseState({ ...base, total: 0 }), "empty");
  for (const st of ["held", "paused-by-user", "reduced-motion", "single", "empty"]) assert.equal(isShowcaseRunning(st), false);
});

test("wrap-around arithmetic loops continuously in both directions", () => {
  assert.equal(wrap(8, 8), 0);
  assert.equal(wrap(-1, 8), 7);
  assert.equal(wrap(9, 8), 1);
  assert.equal(wrap(3, 0), 0);
  let i = 0;
  const seen = [];
  for (let k = 0; k < 8; k++) { seen.push(i); i = wrap(i + 1, 8); }
  assert.deepEqual(seen, [0, 1, 2, 3, 4, 5, 6, 7]);
  assert.equal(i, 0);
});

// A fake clock: schedule() queues a callback, fire() runs the oldest pending one.
function fakeClock() {
  let next = 1;
  const pending = new Map();
  return {
    pending,
    setTimer: (fn, ms) => { const id = next++; pending.set(id, { fn, ms }); return id; },
    clearTimer: (id) => { pending.delete(id); },
    fire() { const [id, t] = [...pending][0] || []; if (id) { pending.delete(id); t.fn(); } return !!id; },
  };
}

test("the timer ticks once per start, with the showcase interval", () => {
  const clock = fakeClock();
  let ticks = 0;
  const t = createShowcaseTimer({ onTick: () => ticks++, setTimer: clock.setTimer, clearTimer: clock.clearTimer });
  assert.ok(SHOWCASE_MS >= 5000 && SHOWCASE_MS <= 7000, "about 5-7 seconds");
  t.start();
  assert.equal([...clock.pending.values()][0].ms, SHOWCASE_MS);
  assert.equal(t.pending(), true);
  clock.fire();
  assert.equal(ticks, 1);
  assert.equal(t.pending(), false); // one-shot: the component starts the next one for the next slide
});

test("stop() (the effect cleanup) cancels the pending tick: nothing fires after unmount, pause or a slide change", () => {
  const clock = fakeClock();
  let ticks = 0;
  const t = createShowcaseTimer({ onTick: () => ticks++, setTimer: clock.setTimer, clearTimer: clock.clearTimer });
  t.start();
  t.stop();
  assert.equal(clock.pending.size, 0);
  assert.equal(t.pending(), false);
  assert.equal(clock.fire(), false);
  assert.equal(ticks, 0);
  t.stop(); // stopping twice is harmless
});

test("start() replaces a pending tick instead of stacking timers", () => {
  const clock = fakeClock();
  let ticks = 0;
  const t = createShowcaseTimer({ onTick: () => ticks++, setTimer: clock.setTimer, clearTimer: clock.clearTimer });
  t.start();
  t.start();
  t.start();
  assert.equal(clock.pending.size, 1);
  clock.fire();
  assert.equal(ticks, 1);
});
