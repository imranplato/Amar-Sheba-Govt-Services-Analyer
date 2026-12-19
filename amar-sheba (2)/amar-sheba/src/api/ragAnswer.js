// Maps a POST /api/ask reply to the message shape the chat renders (the same
// shape utils/chatEngine.js's answer() returns):
//   { lang: "bn"|"en", text, list?, ordered?, table?, after?, sources?, suggestions?, services?, memo }
// plus, for a real RAG reply ({ answer, language, service, sources: [{ marker,
// source_title, source_url, published_date, authority_level }], confidence,
// grounded, abstained }):
//   blocks?  the answer parsed into [{ type: "p"|"ol"|"ul", ... }] (data only)
//   refs?    [{ marker, title, date, url }] -- one chip each; url is https or null
//
// The reply's language can be "bn", "en", "banglish" (Bangla in Latin letters)
// or "mixed". The chat only has two display languages, so:
//   bn -> bn, en -> en, banglish -> bn (what the local engine does for it),
//   mixed or unknown -> bn if the text contains Bangla script, else en.
//
// Nothing here is trusted: strings only, no HTML (the renderer never uses
// dangerouslySetInnerHTML), control and bidi characters removed. A local-engine
// source link is kept only when it is a same-site hash route ("/s/nid"); a RAG
// source link only when it is https. A reply with no usable text maps to null
// so the caller can fall back to the local engine.

const BENGALI = /[\u0980-\u09ff]/;
// C0/C1 controls (keeping tab and newline) and the bidi marks/embeddings/isolates.
const CONTROL = /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f-\u009f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]/g;

const clean = (s) => (typeof s === "string" ? s.replace(/\r\n?|\u2028|\u2029/g, "\n").replace(CONTROL, "") : "");
const oneLine = (s, max) => clean(s).replace(/\s+/g, " ").trim().slice(0, max);
const strings = (a) => (Array.isArray(a) ? a.map(clean).filter(Boolean) : []);

export function displayLang(language, text) {
  const l = String(language || "").toLowerCase();
  if (l === "bn" || l === "banglish") return "bn";
  if (l === "en") return "en";
  return BENGALI.test(text || "") ? "bn" : "en";
}

// ---- the answer text -------------------------------------------------------
// Only these are recognised; everything else stays plain text:
//   **bold**, "1." / "1)" / "১." numbered lines, "• " bullet lines, blank lines.
const NUMBERED = /^\s*([0-9\u09e6-\u09ef]+)[.)]\s+(\S.*)$/;
const BULLET = /^\s*\u2022\s+(\S.*)$/;
const BOLD = /\*\*(\S(?:[^*]*\S)?)\*\*/g;

// "text with **bold**" -> [{ t, b? }]. Unmatched ** stays as literal text.
export function parseInline(s) {
  const out = [];
  let last = 0;
  for (const m of s.matchAll(BOLD)) {
    if (m.index > last) out.push({ t: s.slice(last, m.index) });
    out.push({ t: m[1], b: true });
    last = m.index + m[0].length;
  }
  if (last < s.length) out.push({ t: s.slice(last) });
  return out;
}

const asciiDigits = (s) => s.replace(/[\u09e6-\u09ef]/g, (d) => String(d.charCodeAt(0) - 0x09e6));

export function parseAnswer(text) {
  const blocks = [];
  let cur = null; // the open list, if any
  const flush = () => {
    if (cur) blocks.push(cur);
    cur = null;
  };
  for (const raw of clean(text).split("\n")) {
    const line = raw.trim();
    if (!line) {
      flush();
      continue;
    }
    const num = NUMBERED.exec(line);
    const bul = num ? null : BULLET.exec(line);
    if (num) {
      if (!cur || cur.type !== "ol") {
        flush();
        cur = { type: "ol", items: [] };
        const start = parseInt(asciiDigits(num[1]), 10);
        if (start > 1 && start < 1000) cur.start = start;
      }
      cur.items.push(parseInline(num[2].trim()));
    } else if (bul) {
      if (!cur || cur.type !== "ul") {
        flush();
        cur = { type: "ul", items: [] };
      }
      cur.items.push(parseInline(bul[1].trim()));
    } else {
      flush();
      blocks.push({ type: "p", inline: parseInline(line) });
    }
  }
  flush();
  return blocks;
}

// ---- sources ---------------------------------------------------------------
// https only, with a host and no embedded credentials; anything else -> null.
export function safeHttpsUrl(u) {
  const s = clean(u).trim();
  if (!s) return null;
  try {
    const url = new URL(s);
    if (url.protocol !== "https:" || !url.hostname || url.username || url.password) return null;
    return url.href;
  } catch {
    return null;
  }
}

// A local-engine source: { label, route } with a same-site hash route.
function mapSources(list) {
  if (!Array.isArray(list)) return undefined;
  const out = list
    .map((s) => ({ label: clean(s && s.label), route: s && typeof s.route === "string" ? s.route : "" }))
    .filter((s) => s.label && s.route.startsWith("/") && !s.route.startsWith("//") && !/[\s\\\u0000-\u001f]/.test(s.route));
  return out.length ? out : undefined;
}

// A RAG source: { marker, source_title, source_url|null, published_date|null, ... }.
function mapRefs(list) {
  if (!Array.isArray(list)) return undefined;
  const out = list
    .filter((s) => s && typeof s === "object" && !Array.isArray(s) && typeof s.route !== "string")
    .map((s) => ({
      marker: oneLine(s.marker, 16).replace(/^\[+|\]+$/g, ""),
      title: oneLine(s.source_title, 300) || "Unknown source",
      date: oneLine(s.published_date, 40),
      url: safeHttpsUrl(s.source_url),
    }));
  return out.length ? out : undefined;
}

// A table cell is a string or a [bn, en] pair of strings.
const cell = (c) => (Array.isArray(c) ? (c.length === 2 && c.every((x) => typeof x === "string") ? [clean(c[0]), clean(c[1])] : null) : typeof c === "string" ? clean(c) : null);

function mapTable(t) {
  if (!t || !Array.isArray(t.head) || !Array.isArray(t.rows)) return undefined;
  const head = t.head.map(cell);
  const rows = t.rows.map((r) => (Array.isArray(r) ? r.map(cell) : null));
  if (!head.length || head.includes(null) || !rows.length || rows.some((r) => !r || r.includes(null))) return undefined;
  return { head, rows };
}

export function mapRagAnswer(raw) {
  if (!raw || typeof raw !== "object") return null;
  const isRag = typeof raw.text !== "string"; // { answer, ... } rather than the local shape
  const text = clean(raw.text ?? raw.answer);
  if (!text.trim()) return null;
  const list = strings(raw.list);
  const suggestions = strings(raw.suggestions);
  const table = mapTable(raw.table);
  const sources = mapSources(raw.sources);
  const refs = mapRefs(raw.sources);
  const after = clean(raw.after);
  const msg = { lang: displayLang(raw.lang ?? raw.language, text), text };
  if (isRag) msg.blocks = parseAnswer(text);
  if (list.length) {
    msg.list = list;
    if (raw.ordered === true) msg.ordered = true;
  }
  if (table) msg.table = table;
  if (after) msg.after = after;
  if (sources) msg.sources = sources;
  if (refs) msg.refs = refs;
  if (suggestions.length) msg.suggestions = suggestions;
  // An abstained reply is shown like any other, with the same service chips the
  // local engine offers when it can't answer.
  if (raw.services === true || raw.abstained === true) msg.services = true;
  msg.memo = raw.memo && typeof raw.memo === "object" && !Array.isArray(raw.memo) ? raw.memo : {};
  return msg;
}
