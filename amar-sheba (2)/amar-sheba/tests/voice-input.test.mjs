import test from "node:test";
import assert from "node:assert/strict";
import { createVoiceInput, isVoiceSupported, mergeTranscript, recognitionLang, stateForError, VOICE_STATES } from "../src/utils/voiceInput.js";

// A stand-in for the browser's SpeechRecognition that tests drive by hand.
function mockEngine() {
  const instances = [];
  class MockRecognition {
    constructor() {
      this.started = 0;
      this.stopped = 0;
      this.aborted = 0;
      instances.push(this);
    }
    start() {
      this.started++;
      if (this.throwOnStart) throw new Error("InvalidStateError");
      if (this.onstart) this.onstart();
    }
    stop() {
      this.stopped++;
    }
    abort() {
      this.aborted++;
    }
    // helpers for tests
    say(parts) {
      // parts: [[transcript, isFinal], ...] -- the whole results list so far
      const results = parts.map(([t, f]) => Object.assign([{ transcript: t }], { isFinal: f }));
      this.onresult({ results });
    }
    fail(code) {
      this.onerror({ error: code });
    }
    finish() {
      this.onend();
    }
  }
  return { Ctor: MockRecognition, instances, last: () => instances[instances.length - 1] };
}

function setup(opts = {}) {
  const m = mockEngine();
  const states = [];
  const texts = [];
  const win = { SpeechRecognition: m.Ctor };
  const v = createVoiceInput({ lang: "en", win, onState: (s) => states.push(s), onTranscript: (t) => texts.push(t), ...opts });
  return { m, v, states, texts, win };
}

test("support detection: standard name, webkit prefix, and neither", () => {
  assert.equal(isVoiceSupported({ SpeechRecognition: function () {} }), true);
  assert.equal(isVoiceSupported({ webkitSpeechRecognition: function () {} }), true);
  assert.equal(isVoiceSupported({}), false);
  assert.equal(isVoiceSupported(undefined), false);
  assert.equal(isVoiceSupported({ SpeechRecognition: "nope" }), false);
});

test("the webkit-prefixed constructor is used when it is the only one", () => {
  const m = mockEngine();
  const v = createVoiceInput({ win: { webkitSpeechRecognition: m.Ctor } });
  v.start();
  assert.equal(m.instances.length, 1);
});

test("unsupported: start() reports an error and never throws", () => {
  const states = [];
  const v = createVoiceInput({ win: {}, onState: (s) => states.push(s) });
  v.start();
  assert.deepEqual(states, [VOICE_STATES.error]);
});

test("language mapping and switching", () => {
  assert.equal(recognitionLang("bn"), "bn-BD");
  assert.equal(recognitionLang("en"), "en-US");
  assert.equal(recognitionLang("anything"), "en-US");

  const { m, v } = setup({ lang: "bn" });
  v.start();
  assert.equal(m.last().lang, "bn-BD");
  v.stop();
  m.last().finish();

  v.setLang("en");
  v.start();
  assert.equal(m.instances.length, 2);
  assert.equal(m.last().lang, "en-US");
  v.stop();
  m.last().finish();

  v.setLang("bn");
  v.start();
  assert.equal(m.last().lang, "bn-BD");
});

test("a session asks for interim results and does not auto-send anything", () => {
  const { m, v } = setup();
  v.start();
  assert.equal(m.last().interimResults, true);
  assert.equal(m.last().continuous, false);
  assert.equal(m.last().started, 1);
});

test("interim then final results: text is the whole transcript so far", () => {
  const { m, v, texts } = setup();
  v.start();
  m.last().say([["pass", false]]);
  m.last().say([["passport fee", false]]);
  m.last().say([["passport fee", true]]);
  assert.deepEqual(texts, [
    { text: "pass", final: false },
    { text: "passport fee", final: false },
    { text: "passport fee", final: true },
  ]);
});

test("several results in one session are joined and only final when all are", () => {
  const { m, v, texts } = setup();
  v.start();
  m.last().say([["hello ", true], ["wor", false]]);
  m.last().say([["hello ", true], ["world", true]]);
  assert.deepEqual(texts, [
    { text: "hello wor", final: false },
    { text: "hello world", final: true },
  ]);
});

test("states: listening, then stopped after a manual stop", () => {
  const { m, v, states } = setup();
  v.start();
  assert.deepEqual(states, [VOICE_STATES.listening]);
  v.stop();
  assert.equal(m.last().stopped, 1);
  m.last().say([["hi", true]]); // a last result may still arrive after stop()
  m.last().finish();
  assert.deepEqual(states, [VOICE_STATES.listening, VOICE_STATES.stopped]);
});

test("ending on its own after speech is 'stopped'; after silence it is 'no speech'", () => {
  const a = setup();
  a.v.start();
  a.m.last().say([["hi", true]]);
  a.m.last().finish();
  assert.equal(a.states.at(-1), VOICE_STATES.stopped);

  const b = setup();
  b.v.start();
  b.m.last().finish();
  assert.equal(b.states.at(-1), VOICE_STATES.noSpeech);
});

test("stopping straight away without speech is 'stopped', not 'no speech'", () => {
  const { m, v, states } = setup();
  v.start();
  v.stop();
  m.last().finish();
  assert.equal(states.at(-1), VOICE_STATES.stopped);
});

test("error codes map to states", () => {
  assert.equal(stateForError("not-allowed"), VOICE_STATES.denied);
  assert.equal(stateForError("service-not-allowed"), VOICE_STATES.denied);
  assert.equal(stateForError("no-speech"), VOICE_STATES.noSpeech);
  assert.equal(stateForError("aborted"), null);
  for (const c of ["audio-capture", "network", "language-not-supported", "bad-grammar", "something-new", undefined]) {
    assert.equal(stateForError(c), VOICE_STATES.error, String(c));
  }
});

test("an error event wins over the 'ended' that follows it", () => {
  for (const [code, want] of [
    ["not-allowed", VOICE_STATES.denied],
    ["no-speech", VOICE_STATES.noSpeech],
    ["network", VOICE_STATES.error],
    ["audio-capture", VOICE_STATES.error],
  ]) {
    const { m, v, states } = setup();
    v.start();
    m.last().fail(code);
    m.last().finish();
    assert.equal(states.at(-1), want, code);
  }
});

test("'aborted' is not shown as a failure", () => {
  const { m, v, states } = setup();
  v.start();
  m.last().fail("aborted");
  assert.deepEqual(states, [VOICE_STATES.listening]);
});

test("after an error the person can start again", () => {
  const { m, v, states } = setup();
  v.start();
  m.last().fail("not-allowed");
  m.last().finish();
  v.start();
  assert.equal(m.instances.length, 2);
  assert.equal(states.at(-1), VOICE_STATES.listening);
});

test("start() that throws becomes an error state and leaves nothing dangling", () => {
  const m = mockEngine();
  const states = [];
  const v = createVoiceInput({ win: { SpeechRecognition: m.Ctor }, onState: (s) => states.push(s) });
  const proto = m.Ctor.prototype;
  const orig = proto.start;
  proto.start = function () {
    this.throwOnStart = true;
    return orig.call(this);
  };
  v.start();
  assert.equal(states.at(-1), VOICE_STATES.error);
  proto.start = orig;
  v.start(); // not stuck: a new session can begin
  assert.equal(states.at(-1), VOICE_STATES.listening);
});

test("start() while already listening does not open a second session", () => {
  const { m, v } = setup();
  v.start();
  v.start();
  assert.equal(m.instances.length, 1);
});

test("cancel aborts, detaches handlers, and drops late results", () => {
  const { m, v, states, texts } = setup();
  v.start();
  const r = m.last();
  v.cancel();
  assert.equal(r.aborted, 1);
  assert.equal(r.onresult, null);
  assert.equal(r.onerror, null);
  assert.equal(r.onend, null);
  assert.equal(states.at(-1), VOICE_STATES.stopped);
  assert.deepEqual(texts, []);
  v.cancel(); // harmless when idle
  assert.equal(r.aborted, 1);
});

test("destroy cancels and silences every callback", () => {
  const { m, v, states, texts } = setup();
  v.start();
  const r = m.last();
  const before = states.length;
  v.destroy();
  assert.equal(r.aborted, 1);
  assert.equal(r.onresult, null);
  assert.equal(states.length, before); // no state change is announced while tearing down
  v.start(); // dead: does nothing
  assert.equal(m.instances.length, 1);
  assert.deepEqual(texts, []);
});

test("it keeps no audio or transcript: nothing is written to storage or the console", () => {
  const writes = [];
  const store = { setItem: (...a) => writes.push(a), getItem: () => null };
  const logs = [];
  const orig = { log: console.log, info: console.info, warn: console.warn, error: console.error, debug: console.debug };
  for (const k of Object.keys(orig)) console[k] = (...a) => logs.push(a);
  try {
    const m = mockEngine();
    const v = createVoiceInput({ win: { SpeechRecognition: m.Ctor, localStorage: store, sessionStorage: store }, onTranscript() {}, onState() {} });
    v.start();
    m.last().say([["my secret nid number", true]]);
    m.last().fail("network");
    m.last().finish();
    v.destroy();
  } finally {
    Object.assign(console, orig);
  }
  assert.deepEqual(writes, []);
  assert.deepEqual(logs, []);
});

test("mergeTranscript puts speech after what was typed, with one space", () => {
  assert.equal(mergeTranscript("", "passport fee"), "passport fee");
  assert.equal(mergeTranscript("What is the", "passport fee"), "What is the passport fee");
  assert.equal(mergeTranscript("What is the ", " passport fee "), "What is the passport fee");
  assert.equal(mergeTranscript("typed", ""), "typed");
  assert.equal(mergeTranscript(undefined, "হ্যালো"), "হ্যালো");
});

test("voice privacy line has a Bangla and an English string, and they differ", async () => {
  const { UI } = await import("../src/i18n/strings.js");
  const { pick } = await import("../src/utils/lang.js");
  const [bn, en] = UI.voicePrivacy;
  assert.ok(bn && en, "both languages present");
  assert.notEqual(bn, en);
  assert.equal(pick(UI.voicePrivacy, "bn"), "মাইক্রোফোন ব্যবহার করলে আপনার কথা ব্রাউজারের স্পিচ সার্ভিসে পাঠানো হয়।");
  assert.equal(pick(UI.voicePrivacy, "en"), "If you use the microphone, your speech is sent to your browser vendor's speech service.");
});
