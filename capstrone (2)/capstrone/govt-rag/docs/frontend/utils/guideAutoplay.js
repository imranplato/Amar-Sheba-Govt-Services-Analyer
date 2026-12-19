// The guide walkthrough's autoplay rules as pure functions, so they can be tested without a
// browser. GuideSlideshow.jsx owns the timer and the events; this file owns the decisions.
//
// Approved rules:
//   - it autoplays on load;
//   - it pauses while the pointer is over the walkthrough, focus is inside it, or the
//     enlarged screenshot is open;
//   - it stops PERMANENTLY after the first click on an arrow or a dot (`stopped`);
//   - it never autoplays while prefers-reduced-motion: reduce is active (checked live);
//   - a guide with a single step has nothing to advance to.

// Time one step stays on screen. It was 4200 ms for a plain numeral; a step with an annotated
// screenshot and a caption needs time to be read, so it is 7500 ms.
export const AUTOPLAY_MS = 7500;

export function autoplayState({ reduced = false, stopped = false, hold = false, total = 0 }) {
  if (reduced) return "reduced-motion";
  if (stopped) return "stopped";
  if (hold) return "paused";
  return total > 1 ? "running" : "single";
}

export const isRunning = (state) => state === "running";

// Wrap-around step arithmetic (the arrows and the dots both use it).
export const wrapIndex = (n, total) => (total > 0 ? ((n % total) + total) % total : 0);
export const nextIndex = (i, total) => wrapIndex(i + 1, total);
export const prevIndex = (i, total) => wrapIndex(i - 1, total);
