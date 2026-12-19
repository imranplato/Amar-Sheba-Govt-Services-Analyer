import test from "node:test";
import assert from "node:assert/strict";
import { initAppHistory, noteNavigation, canGoBack, goBack } from "../src/utils/appHistory.js";

// A tiny stand-in for window: a history entry list with state, a location.hash and back().
function fakeWindow(startHash = "#/", startState = null) {
  const entries = [{ hash: startHash, state: startState }];
  let at = 0;
  const win = {
    entries,
    get at() { return at; },
    history: {
      get state() { return entries[at].state; },
      replaceState(state, _title, url) { entries[at].state = state; if (typeof url === "string") entries[at].hash = url; },
      back() { if (at > 0) at--; win.location.hash = entries[at].hash; win.backCalls = (win.backCalls || 0) + 1; },
    },
    HashChangeEvent: class { constructor(type) { this.type = type; } },
    dispatchEvent(ev) { (win.events = win.events || []).push(ev.type); return true; },
    location: {
      get hash() { return entries[at].hash; },
      // an in-app navigation: a NEW entry (with no state), dropping any forward entries
      set hash(h) { if (h === entries[at].hash) return; entries.splice(at + 1); entries.push({ hash: h, state: null }); at++; },
    },
  };
  // history.back() must not create an entry: patch the setter use inside back()
  win.history.back = () => { if (at > 0) at--; win.backCalls = (win.backCalls || 0) + 1; };
  return win;
}

test("opened directly: there is no in-app Back, so Back goes to the fallback page (and stays in the app)", () => {
  const win = fakeWindow("#/s/nid/nid-apply");
  initAppHistory(win);
  assert.equal(canGoBack(win), false);
  const to = goBack("#/s/nid", win);
  assert.equal(to, "#/s/nid");
  assert.equal(win.location.hash, "#/s/nid");
  assert.equal(win.backCalls || 0, 0); // history.back() was not used: it could have left the site
  assert.equal(win.entries.length, 1, "the parent REPLACED the child: no extra history entry");
  assert.deepEqual(win.events, ["hashchange"], "the router is told");
  // from the parent there is still nothing in-app behind it: Back goes up again, not down to the child
  noteNavigation(win);
  assert.equal(canGoBack(win), false);
  assert.equal(goBack("#/", win), "#/");
  assert.equal(win.entries.length, 1);
});

test("after an in-app navigation Back returns to the previous in-app page", () => {
  const win = fakeWindow("#/");
  initAppHistory(win);
  win.location.hash = "#/s/nid"; // a link click
  noteNavigation(win);
  win.location.hash = "#/s/nid/nid-apply";
  noteNavigation(win);
  assert.equal(canGoBack(win), true);
  assert.equal(win.history.state.amarIdx, 2);
  assert.equal(goBack("#/s/nid", win), "back");
  assert.equal(win.backCalls, 1);
  noteNavigation(win); // the hashchange that the back produced
  assert.equal(win.location.hash, "#/s/nid");
  assert.equal(canGoBack(win), true);
  assert.equal(goBack("#/", win), "back");
  noteNavigation(win);
  assert.equal(win.location.hash, "#/");
  // back at the first in-app page: nothing earlier inside the app
  assert.equal(canGoBack(win), false);
});

test("a reload keeps its place: the stamp survives, so Back still works on a deep page", () => {
  const win = fakeWindow("#/");
  initAppHistory(win);
  win.location.hash = "#/announcements";
  noteNavigation(win);
  // reload: the module state is lost, the entry's state is not
  const stamped = win.history.state;
  initAppHistory(win);
  assert.deepEqual(win.history.state, stamped);
  assert.equal(canGoBack(win), true);
});

test("going forward again after a back builds on the entry you are on", () => {
  const win = fakeWindow("#/");
  initAppHistory(win);
  win.location.hash = "#/a";
  noteNavigation(win);
  goBack("#/", win);
  noteNavigation(win);
  assert.equal(canGoBack(win), false);
  win.location.hash = "#/b";
  noteNavigation(win);
  assert.equal(win.history.state.amarIdx, 1);
  assert.equal(canGoBack(win), true);
});

test("the fallback must be an in-app hash: anything else goes to the home page", () => {
  for (const bad of ["https://example.com", "javascript:alert(1)", "//evil.test", "#//evil", "", null, undefined, "#\\x"]) {
    const win = fakeWindow("#/x");
    initAppHistory(win);
    assert.equal(goBack(bad, win), "#/", `fallback ${String(bad)} is replaced by home`);
    assert.equal(win.location.hash, "#/");
  }
  const ok = fakeWindow("#/x");
  initAppHistory(ok);
  assert.equal(goBack("#/s/passport", ok), "#/s/passport");
});
