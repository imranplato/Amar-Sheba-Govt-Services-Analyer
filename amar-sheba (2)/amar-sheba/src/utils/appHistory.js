// In-app navigation depth for the hash router, so a Back button can tell "there is a previous
// Amar Sheba page" from "this page was opened directly" without ever leaving the site.
//
// How: every history entry this app creates carries a small state object { amarIdx: n }.
//   - the entry the app was first opened on gets amarIdx 0 (its state is set with replaceState,
//     which keeps the entry and its URL, and survives a reload);
//   - an in-app navigation (a link, or `location.hash = ...`) creates a NEW entry whose state is
//     empty; noteNavigation() then stamps it with the previous index + 1;
//   - going back or forward lands on an entry that is already stamped, so its index is simply read.
// canGoBack() is therefore true only when the current entry is NOT the first one this app saw, which
// means history.back() is guaranteed to stay inside the app. Opening a deep link or a bookmark gives
// index 0 (no in-app Back): the caller routes to a sensible parent page instead.
//
// When there is no in-app page to return to, Back goes UP to a parent page by REPLACING the current
// entry (not adding one): you moved up the site, so the child page does not stay in the history, and
// a second Back does not bounce you back down to it.
//
// `win` is injectable so the logic can be tested without a browser.

let last = 0; // index of the entry we last saw

const read = (win) => {
  const st = win.history && win.history.state;
  return st && typeof st === "object" && Number.isInteger(st.amarIdx) ? st.amarIdx : null;
};

const stamp = (win, idx) => {
  const st = win.history.state && typeof win.history.state === "object" ? win.history.state : {};
  try {
    win.history.replaceState({ ...st, amarIdx: idx }, "");
  } catch {
    /* a sandbox that forbids replaceState: Back falls back to the parent page */
  }
};

// Call once when the app starts.
export function initAppHistory(win = window) {
  const idx = read(win);
  if (idx === null) {
    stamp(win, 0);
    last = 0;
  } else {
    last = idx; // a reload keeps its stamp
  }
  return last;
}

// Call on every hashchange (before anything else reads the history).
export function noteNavigation(win = window) {
  const idx = read(win);
  if (idx === null) {
    last += 1; // a new entry: one deeper than the page we came from
    stamp(win, last);
  } else {
    last = idx; // back / forward onto an entry we already stamped, or a replaced entry
  }
  return last;
}

export function canGoBack(win = window) {
  const idx = read(win);
  return (idx === null ? last : idx) > 0;
}

// An in-app hash such as "#/s/nid": anything else (a URL, a script, "//host") is not accepted.
export const safeFallback = (h) => (typeof h === "string" && /^#\/[^\\]*$/.test(h) && !h.startsWith("#//") ? h : "#/");

// Back inside the app when there is somewhere to go; otherwise up to `fallbackHash` (e.g. "#/s/nid").
export function goBack(fallbackHash, win = window) {
  if (canGoBack(win)) {
    win.history.back();
    return "back";
  }
  const safe = safeFallback(fallbackHash);
  const Ev = win.HashChangeEvent || (typeof HashChangeEvent !== "undefined" ? HashChangeEvent : null);
  try {
    // replace this entry with the parent page, keeping its stamp (index 0), then let the router know
    win.history.replaceState(win.history.state, "", safe);
    if (Ev && win.dispatchEvent) win.dispatchEvent(new Ev("hashchange"));
    else win.location.hash = safe;
  } catch {
    win.location.hash = safe;
  }
  return safe;
}
