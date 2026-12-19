import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { mapRagAnswer, parseAnswer, parseInline, safeHttpsUrl, displayLang } from "../src/api/ragAnswer.js";

// ---- fixtures -------------------------------------------------------------
const BN = {
  answer: "এনআইডি সংশোধনের ধাপ:\n১. পোর্টালে **লগইন** করুন।\n২) ফর্ম পূরণ করুন।\n\n**Source:** [E1]",
  language: "bn",
  service: "nid-correction",
  sources: [
    { marker: "E1", source_title: "এনআইডি সংশোধন নির্দেশিকা", source_url: "https://services.nidw.gov.bd/guide", published_date: "2025-03-04", authority_level: "official" },
    { marker: "E2", source_title: "ইসি সচিবালয়", source_url: "https://www.ecs.gov.bd/", published_date: null, authority_level: "official" },
  ],
  confidence: 0.91,
  grounded: true,
  abstained: false,
};

const EN = {
  answer: "You need:\n• Your **birth certificate**\n• A recent photo\n\n**Source:** [E1]",
  language: "en",
  service: "passport",
  sources: [{ marker: "E1", source_title: "Passport checklist", source_url: null, published_date: "2024-11-20", authority_level: "official" }],
  confidence: 0.8,
  grounded: true,
  abstained: false,
};

const ABSTAINED = {
  answer: "I could not find this in the official sources I have.",
  language: "en",
  service: null,
  sources: [],
  confidence: 0.1,
  grounded: false,
  abstained: true,
};

// ---- the three fixtures ---------------------------------------------------
test("Bangla reply: numbered list, bold, two sources", () => {
  const m = mapRagAnswer(BN);
  assert.equal(m.lang, "bn");
  assert.deepEqual(m.blocks.map((b) => b.type), ["p", "ol", "p"]);
  const ol = m.blocks[1];
  assert.equal(ol.items.length, 2);
  assert.deepEqual(ol.items[0], [{ t: "পোর্টালে " }, { t: "লগইন", b: true }, { t: " করুন।" }]);
  assert.equal(ol.start, undefined);
  assert.deepEqual(m.blocks[2].inline, [{ t: "Source:", b: true }, { t: " [E1]" }]);
  assert.equal(m.refs.length, 2);
  assert.deepEqual(m.refs[0], { marker: "E1", title: "এনআইডি সংশোধন নির্দেশিকা", date: "2025-03-04", url: "https://services.nidw.gov.bd/guide" });
  assert.deepEqual(m.refs[1], { marker: "E2", title: "ইসি সচিবালয়", date: "", url: "https://www.ecs.gov.bd/" });
  assert.equal(m.sources, undefined, "RAG sources are not local route sources");
  assert.deepEqual(m.memo, {});
});

test("English reply: bullets, and a null source_url gives a plain chip", () => {
  const m = mapRagAnswer(EN);
  assert.equal(m.lang, "en");
  assert.deepEqual(m.blocks.map((b) => b.type), ["p", "ul", "p"]);
  assert.equal(m.blocks[1].items.length, 2);
  assert.deepEqual(m.blocks[1].items[0], [{ t: "Your " }, { t: "birth certificate", b: true }]);
  assert.equal(m.refs[0].url, null);
  assert.equal(m.refs[0].title, "Passport checklist");
  assert.equal(m.services, undefined);
});

test("abstained reply: text shown normally, with the service chips", () => {
  const m = mapRagAnswer(ABSTAINED);
  assert.equal(m.text, ABSTAINED.answer);
  assert.deepEqual(m.blocks, [{ type: "p", inline: [{ t: ABSTAINED.answer }] }]);
  assert.equal(m.services, true);
  assert.equal(m.refs, undefined);
});

// ---- links ----------------------------------------------------------------
test("only https source URLs become links", () => {
  const ref = (u) => mapRagAnswer({ answer: "x", sources: [{ marker: "E1", source_title: "T", source_url: u }] }).refs[0];
  assert.equal(ref("http://example.com/a").url, null);
  assert.equal(ref("javascript:alert(1)").url, null);
  assert.equal(ref("  JavaScript:alert(1)").url, null);
  assert.equal(ref("java\tscript:alert(1)").url, null);
  assert.equal(ref("data:text/html,<b>x</b>").url, null);
  assert.equal(ref("//evil.example/a").url, null);
  assert.equal(ref("/s/nid").url, null);
  assert.equal(ref("https://user:pw@example.com/").url, null);
  assert.equal(ref("not a url").url, null);
  assert.equal(ref(42).url, null);
  assert.equal(ref(undefined).url, null);
  assert.equal(ref("https://example.com/a?b=1").url, "https://example.com/a?b=1");
  assert.equal(safeHttpsUrl("HTTPS://Example.com"), "https://example.com/");
});

test("a missing title becomes Unknown source; markers are normalised", () => {
  const m = mapRagAnswer({ answer: "x", sources: [{ marker: "[E3]", source_title: "  " }, { source_title: null }, null, "str"] });
  assert.equal(m.refs.length, 2);
  assert.equal(m.refs[0].title, "Unknown source");
  assert.equal(m.refs[0].marker, "E3");
  assert.equal(m.refs[1].marker, "");
});

// ---- empty and hostile input ----------------------------------------------
test("empty, null or whitespace-only answers map to null", () => {
  for (const answer of ["", "   \n\t ", null, undefined, 5, {}, "\u202e\u0007\u200f"]) {
    assert.equal(mapRagAnswer({ answer, language: "en", sources: [] }), null, JSON.stringify(answer));
  }
  assert.equal(mapRagAnswer(null), null);
  assert.equal(mapRagAnswer("text"), null);
});

test("control and bidi characters are removed; HTML stays plain text", () => {
  const m = mapRagAnswer({
    answer: "a\u202eb\u0007c\u200fd\u2066e\u061cf <img src=x onerror=alert(1)> **<b>x</b>**",
    sources: [{ marker: "E\u202e1", source_title: "T\u0000i\u202atle", published_date: "20\u200f25" }],
  });
  assert.equal(m.text.startsWith("abcdef <img"), true);
  assert.doesNotMatch(JSON.stringify(m), /[\u0000-\u0008\u200e\u200f\u202a-\u202e\u2066-\u2069\u061c]/);
  // the tag is just characters inside a text run, and inside bold
  assert.deepEqual(m.blocks[0].inline[1], { t: "<b>x</b>", b: true });
  assert.deepEqual(m.refs[0], { marker: "E1", title: "Title", date: "2025", url: null });
});

test("only the listed markup is recognised; the rest is plain text", () => {
  const b = parseAnswer("# Heading\n- dash\n* star\n[link](https://x.test)\n1.no space\n`code` _it_\n__b__");
  assert.deepEqual(b.map((x) => x.type), ["p", "p", "p", "p", "p", "p", "p"]);
  assert.deepEqual(b[3].inline, [{ t: "[link](https://x.test)" }]);
  assert.deepEqual(parseInline("a ** b ** c **d"), [{ t: "a ** b ** c **d" }]);
});

test("lists: groups, start number, mixed types, Bangla digits", () => {
  const b = parseAnswer("1. one\n2. two\n• a\n• b\n\n3. three\n১০. ten");
  assert.deepEqual(b.map((x) => x.type), ["ol", "ul", "ol"]);
  assert.equal(b[2].start, 3);
  assert.equal(b[2].items.length, 2);
  assert.equal(parseAnswer("১০) দশ")[0].start, 10);
});

test("language mapping", () => {
  assert.equal(displayLang("banglish", "ami jabo"), "bn");
  assert.equal(displayLang("mixed", "hello আমি"), "bn");
  assert.equal(displayLang("mixed", "hello"), "en");
  assert.equal(displayLang("fr", "hello"), "en");
  assert.equal(mapRagAnswer({ answer: "ami jabo", language: "banglish" }).lang, "bn");
});

// ---- the local-engine shape still works ------------------------------------
test("local-engine messages pass through unchanged", () => {
  const local = {
    lang: "en",
    text: "Documents you usually need",
    list: ["Photo", "NID"],
    ordered: true,
    after: "See the guide.",
    sources: [{ label: "Guide · Documents", route: "/s/nid/g/docs" }, { label: "bad", route: "//evil" }, { label: "bad2", route: "javascript:x" }],
    suggestions: ["Fees?"],
    services: true,
    memo: { sid: "nid" },
  };
  const m = mapRagAnswer(local);
  assert.equal(m.blocks, undefined);
  assert.equal(m.refs, undefined);
  assert.deepEqual(m, {
    lang: "en",
    text: "Documents you usually need",
    list: ["Photo", "NID"],
    ordered: true,
    after: "See the guide.",
    sources: [{ label: "Guide · Documents", route: "/s/nid/g/docs" }],
    suggestions: ["Fees?"],
    services: true,
    memo: { sid: "nid" },
  });
});

// ---- the renderer ---------------------------------------------------------
test("BotMessage never injects HTML and opens links safely", () => {
  const src = readFileSync(new URL("../src/components/BotMessage.jsx", import.meta.url), "utf8");
  assert.doesNotMatch(src, /dangerouslySetInnerHTML|innerHTML/);
  assert.match(src, /target="_blank" rel="noopener noreferrer"/);
});
