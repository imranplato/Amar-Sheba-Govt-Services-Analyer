// Pure helpers for the optional RAG backend (dev-only, see api/chat.js).
// Turns the RAG's POST /ask JSON into the reply shape BotMessage.jsx renders.
// Nothing here produces HTML: the answer's markdown is parsed into plain
// data ({ bold, text } runs) that BotMessage turns into React elements.

const LANGS = { bangla: "bn", banglish: "bn", english: "en" };

// "**bold** and plain" -> [{ bold: true, text: "bold" }, { bold: false, text: " and plain" }]
export function parseInline(line) {
  const runs = [];
  const re = /\*\*(.+?)\*\*/g;
  let last = 0;
  let m;
  while ((m = re.exec(line))) {
    if (m.index > last) runs.push({ bold: false, text: line.slice(last, m.index) });
    runs.push({ bold: true, text: m[1] });
    last = re.lastIndex;
  }
  if (last < line.length) runs.push({ bold: false, text: line.slice(last) });
  return runs;
}

// Minimal markdown: blank-line-separated paragraphs, "- " / "* " / "• " /
// "1. " bullet lines, **bold**. Anything else (including HTML) stays literal text.
export function parseMarkdown(src) {
  const blocks = [];
  let para = null;
  let list = null;
  for (const raw of String(src).replace(/\r\n?/g, "\n").split("\n")) {
    const line = raw.trim();
    const item = line.match(/^(?:[-*•]|\d+[.)])\s+(.*)$/);
    if (!line) {
      para = list = null;
    } else if (item) {
      para = null;
      if (!list) blocks.push((list = { type: "list", items: [] }));
      list.items.push(parseInline(item[1]));
    } else {
      list = null;
      if (!para) blocks.push((para = { type: "p", lines: [] }));
      para.lines.push(parseInline(line.replace(/^#{1,6}\s+/, "")));
    }
  }
  return blocks;
}

export const isHttpsUrl = (u) => typeof u === "string" && u.startsWith("https://");

// RAG response -> BotMessage reply. Returns null when the payload isn't usable,
// so the caller can fall back to the local engine. `memo` is passed through
// untouched so the local engine's conversation state survives a RAG turn.
export function mapRagResponse(data, memo) {
  if (!data || typeof data.answer !== "string" || !data.answer.trim()) return null;
  const sources = (Array.isArray(data.sources) ? data.sources : [])
    .filter((s) => s && (s.source_title || s.source_url))
    .map((s) => ({
      label: [s.marker, s.source_title || s.source_url].filter(Boolean).join(" "),
      url: isHttpsUrl(s.source_url) ? s.source_url : null,
    }));
  return {
    lang: LANGS[data.language] || "en",
    md: parseMarkdown(data.answer),
    sources: sources.length ? sources : undefined,
    memo,
  };
}
