// The homepage quick-start card as a slideshow of every service guide. This file holds the decisions
// as pure functions (so they can be tested without a browser); components/home/GuideShowcase.jsx
// owns the React state, the timer and the events.
//
// Rules:
//   - the slides ARE the guides in the service data (service order, then guide order): nothing is
//     listed twice or hard-coded, and a guide added to the data appears automatically;
//   - it rotates every SHOWCASE_MS while nothing holds it;
//   - it is held while the pointer is over the card, keyboard focus is inside it, or a search /
//     suggestion preview is taking over the card;
//   - the visitor can pause it for good (until they resume it) with the pause control;
//   - it never rotates while prefers-reduced-motion: reduce is active (the previous/next controls
//     still work), and a single slide has nothing to rotate to.

export const SHOWCASE_MS = 6000; // "approximately 5-7 seconds"

// [{ s, g }] for every guide that can be linked to (it has an id and a title).
export function showcaseItems(services) {
  const out = [];
  for (const s of services || []) {
    if (!s || !s.id || !Array.isArray(s.guides)) continue;
    for (const g of s.guides) {
      if (!g || !g.id || !g.title) continue;
      out.push({ s, g });
    }
  }
  return out;
}

// The route a slide opens. Always a route the app has: the guide page, or the service page when
// the item has no guide id. An item with neither has no link at all (null).
export function showcaseHref(item) {
  if (!item || !item.s || !item.s.id) return null;
  const sid = encodeURIComponent(item.s.id);
  return item.g && item.g.id ? `#/s/${sid}/${encodeURIComponent(item.g.id)}` : `#/s/${sid}`;
}

// Only the facts the data actually has; nothing is invented. `steps` is a count, `time` / `fee` are
// [bangla, english] pairs.
export function showcaseFacts(g) {
  const facts = [];
  const has = (v) => (Array.isArray(v) ? v.some((x) => String(x || "").trim()) : !!String(v || "").trim());
  if (g && has(g.time)) facts.push({ key: "time", value: g.time });
  if (g && has(g.feeShort)) facts.push({ key: "fee", value: g.feeShort });
  if (g && Array.isArray(g.steps) && g.steps.length > 0) facts.push({ key: "steps", count: g.steps.length });
  return facts;
}

export const wrap = (n, total) => (total > 0 ? ((n % total) + total) % total : 0);

// What the rotation is doing right now.
//   "reduced-motion" | "paused-by-user" | "held" | "single" | "running" | "empty"
export function showcaseState({ total = 0, reduced = false, userPaused = false, hold = false }) {
  if (total <= 0) return "empty";
  if (total === 1) return "single";
  if (reduced) return "reduced-motion";
  if (userPaused) return "paused-by-user";
  if (hold) return "held";
  return "running";
}
export const isShowcaseRunning = (state) => state === "running";

// A one-shot timer with injectable scheduling. start() replaces any pending tick, stop() cancels it,
// and nothing fires after stop(). The component builds one per effect run and calls stop() in the
// effect's cleanup, which is what guarantees no timer outlives an unmount, a pause or a slide change.
export function createShowcaseTimer({ onTick, delay = SHOWCASE_MS, setTimer = setTimeout, clearTimer = clearTimeout }) {
  let id = null;
  const stop = () => {
    if (id !== null) {
      clearTimer(id);
      id = null;
    }
  };
  const start = () => {
    stop();
    id = setTimer(() => {
      id = null;
      onTick();
    }, delay);
  };
  return { start, stop, pending: () => id !== null };
}
