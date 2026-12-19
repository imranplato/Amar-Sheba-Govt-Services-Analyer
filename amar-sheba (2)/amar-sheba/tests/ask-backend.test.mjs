import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createAskAssistant, ASK_TIMEOUT_MS } from "../src/api/askBackend.js";
import { SLOW_NOTE_MS } from "../src/utils/chatWait.js";
import { UI } from "../src/i18n/strings.js";

test("the ask timeout is 70 seconds and the slow note comes after 8", () => {
  assert.equal(ASK_TIMEOUT_MS, 70000);
  assert.equal(SLOW_NOTE_MS, 8000);
  assert.ok(SLOW_NOTE_MS < ASK_TIMEOUT_MS);
});

test("POST /api/ask is sent with the 70 s timeout", async () => {
  const calls = [];
  const ask = createAskAssistant({
    source: "backend",
    request: async (path, opts) => (calls.push({ path, opts }), { answer: "Hello", language: "en", sources: [] }),
    askLocal: async () => assert.fail("local engine should not run"),
    serviceIds: ["nid"],
  });
  const reply = await ask("hi", { sid: "nid" }, {});
  assert.equal(reply.text, "Hello");
  assert.equal(calls.length, 1);
  assert.equal(calls[0].path, "/api/ask");
  assert.equal(calls[0].opts.timeoutMs, 70000);
  assert.deepEqual(calls[0].opts.body, { question: "hi", service_hint: "nid" });
});

test("a timeout falls back to the local engine", async () => {
  const errors = [];
  const ask = createAskAssistant({
    source: "backend",
    request: async () => {
      throw Object.assign(new Error("The request timed out"), { code: "TIMEOUT" });
    },
    askLocal: async () => ({ lang: "en", text: "local", memo: {} }),
    onFallback: (e) => errors.push(e.code),
  });
  assert.equal((await ask("hi", {}, {})).text, "local");
  assert.deepEqual(errors, ["TIMEOUT"]);
});

test("the slow-wait line exists in Bangla and English", () => {
  assert.deepEqual(UI.chatSlow, ["এতে এক মিনিট পর্যন্ত লাগতে পারে", "This can take up to a minute"]);
});

test("the chat waits one question at a time and shows the slow note", () => {
  const src = readFileSync(new URL("../src/components/ChatBot.jsx", import.meta.url), "utf8");
  // send button disabled for the whole wait (any chat), and send() itself refuses a second call
  assert.match(src, /className="chat-send" disabled=\{!input\.trim\(\) \|\| waiting\}/);
  assert.match(src, /askingRef\.current\) return/);
  assert.match(src, /finally \{\s*askingRef\.current = false/);
  // the note is timed with SLOW_NOTE_MS and read through T, in the current language
  assert.match(src, /setTimeout\(\(\) => setSlow\(true\), SLOW_NOTE_MS\)/);
  assert.match(src, /\{slow && <p className="ds-chat-slow">\{T\("chatSlow"\)\}<\/p>\}/);
});
