// Guide screenshots: pure helpers (no React, no DOM, no Node APIs).
//
// Shared by the walkthrough viewer, the guide validator (scripts/check-guides.mjs) and the
// annotator. The data model is documented in docs/GUIDE_SCREENSHOTS_SCHEMA.md.
//
// A step in src/data/services.js is a list: [title, text] and, when it has a portal screen,
// a third element { shot, marks }. Marks are positioned in PERCENT of the image (0 to 100 on
// both axes), so they stay aligned at every rendered size.

export const MARK_KINDS = ["click", "type", "select", "upload", "read", "wait"];
export const MARK_SHAPES = ["rect"];
export const MAX_SHOT_BYTES = 300 * 1024;
export const STALE_MONTHS = 6;

// Share of the image height kept free for a label chip next to a mark.
export const CHIP_ROOM_PCT = 14;
// The stage ratio (width / height) is kept inside this range so a very wide or very tall
// capture can never make the frame absurd.
export const STAGE_RATIO_MIN = 1.25;
export const STAGE_RATIO_MAX = 2.35;
export const STAGE_RATIO_DEFAULT = 1.6;

const EPS = 1e-9;

export const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));
export const round2 = (n) => Math.round(n * 100) / 100;

// ---- pixels <-> percent of the image ----
export const pxToPct = (px, size) => (size > 0 ? (px / size) * 100 : 0);
export const pctToPx = (pct, size) => (pct / 100) * size;

// A mark moved or resized by hand may leave the image: pull it back inside.
export function clampMark(m) {
  const x = clamp(m.x, 0, 100);
  const y = clamp(m.y, 0, 100);
  const w = clamp(m.w, 0, 100 - x);
  const h = clamp(m.h, 0, 100 - y);
  return { ...m, x, y, w, h };
}

// ---- reading a step ----

// The optional third element of a step: { shot, marks }. Returns null for a step with no
// portal screen (the usual case today).
export function stepExtra(step) {
  const x = Array.isArray(step) ? step[2] : null;
  if (!x || typeof x !== "object" || !x.shot || typeof x.shot.src !== "string") return null;
  return { shot: x.shot, marks: Array.isArray(x.marks) ? x.marks : [], points: Array.isArray(x.points) ? x.points : [] };
}

// "Points": the numbered instructions for a screenshot that already carries numbered circles
// (an owner-supplied capture with its own annotations). Each point is { tone, text: [bangla, english] };
// the tone is the colour of the circle in the picture. They are shown under the picture, as text.
export const POINT_TONES = ["red", "green", "gray"];
export function pointProblems(p) {
  if (!p || typeof p !== "object") return ["point is not an object"];
  const out = [];
  if (!POINT_TONES.includes(p.tone)) out.push(`tone must be one of ${POINT_TONES.join(", ")}`);
  if (!isPair(p.text)) out.push("text must be [bangla, english], both non-empty");
  return out;
}

export const stepShot = (step) => {
  const x = stepExtra(step);
  return x ? x.shot : null;
};
export const stepMarks = (step) => {
  const x = stepExtra(step);
  return x ? x.marks : [];
};

// ---- validation (used by the validator, the annotator and tests) ----

function isPair(v) {
  return Array.isArray(v) && v.length === 2 && v.every((s) => typeof s === "string" && s.trim() !== "");
}
export const isLabelPair = isPair;
const isNum = (v) => typeof v === "number" && Number.isFinite(v);

// Returns a list of human-readable problems; an empty list means the mark is valid.
export function markProblems(m) {
  const out = [];
  if (!m || typeof m !== "object") return ["mark is not an object"];
  if (m.shape !== undefined && !MARK_SHAPES.includes(m.shape)) out.push(`shape must be one of ${MARK_SHAPES.join(", ")}`);
  if (!MARK_KINDS.includes(m.kind)) out.push(`kind must be one of ${MARK_KINDS.join(", ")}`);
  for (const k of ["x", "y", "w", "h"]) if (!isNum(m[k])) out.push(`${k} must be a number`);
  if (["x", "y", "w", "h"].every((k) => isNum(m[k]))) {
    if (m.x < 0 || m.y < 0) out.push("x and y must be 0 or more");
    if (m.w <= 0 || m.h <= 0) out.push("w and h must be above 0");
    if (m.x + m.w > 100 + EPS) out.push("x + w must not exceed 100");
    if (m.y + m.h > 100 + EPS) out.push("y + h must not exceed 100");
  }
  if (!isPair(m.label)) out.push("label must be [bangla, english], both non-empty");
  return out;
}

// "2026-10-05" only, and it must be a real calendar day.
export function isIsoDate(s) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(typeof s === "string" ? s : "");
  if (!m) return false;
  const d = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
  return d.getUTCFullYear() === +m[1] && d.getUTCMonth() === +m[2] - 1 && d.getUTCDate() === +m[3];
}

// Whole calendar months from an ISO date to `now` (a Date), by the LOCAL calendar: a screenshot
// captured today, wherever the owner is, is never "in the future". Negative if the date is ahead.
export function monthsSince(iso, now = new Date()) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
  if (!m) return NaN;
  let months = (now.getFullYear() - +m[1]) * 12 + (now.getMonth() - (+m[2] - 1));
  if (now.getDate() < +m[3]) months -= 1;
  return months;
}

// ---- layout ----

// Where a mark's label chip goes, so it stays inside the image: below the mark when there is
// room, else above, else inside its top edge; anchored to the mark's left edge when the mark
// is in the left half and to its right edge when it is in the right half. `maxPct` is the
// widest the chip may grow (percent of the image width) before it wraps.
export function chipPlacement(m) {
  const below = 100 - (m.y + m.h);
  const side = below >= CHIP_ROOM_PCT ? "below" : m.y >= CHIP_ROOM_PCT ? "above" : "inside";
  const align = m.x + m.w / 2 > 50 ? "end" : "start";
  const maxPct = round2(align === "start" ? 100 - m.x : m.x + m.w);
  return { side, align, maxPct };
}

// ---- several highlights on one screenshot: keeping their label chips apart ----
//
// Each mark has a chip placed next to it (chipPlacement). With two or more marks close
// together the chips can land on top of each other, or on another mark's outline or number badge.
// separateChips() works on measured chip sizes (px) and, when that happens, stacks the chips in
// one column clear of every highlight: above them when there is room, else below, in the order of
// the marks, with a number on each chip that matches the number badge on its mark. The same idea
// as the rows of a generated illustration: a chip gets its own row and never overlaps a neighbour.

export const rectsOverlap = (a, b) => a.x < b.x + b.w - 0.5 && b.x < a.x + a.w - 0.5 && a.y < b.y + b.h - 0.5 && b.y < a.y + a.h - 0.5;

// Where the stylesheet puts a mark's chip, in px of the image box. `size` is the chip's measured
// {w, h}; `bounds` is the image box {w, h}; `gap` is the stylesheet's 8px.
export function chipRect(m, size, bounds, gap = 8) {
  const p = chipPlacement(m);
  const mx = (m.x / 100) * bounds.w;
  const my = (m.y / 100) * bounds.h;
  const mw = (m.w / 100) * bounds.w;
  const mh = (m.h / 100) * bounds.h;
  const inside = p.side === "inside";
  const x = p.align === "start" ? mx + (inside ? gap : 0) : mx + mw - size.w - (inside ? gap : 0);
  const y = p.side === "below" ? my + mh + gap : p.side === "above" ? my - gap - size.h : my + gap;
  return { x, y, w: size.w, h: size.h };
}

// marks: the data marks (percent). sizes: the measured chips [{w, h}] in the same order.
// Returns { stacked, positions: [{x, y}] } in px of the image box.
export function separateChips(marks, sizes, bounds, { gap = 6, edge = 4, badge = 26, ring = 4 } = {}) {
  const n = marks.length;
  const nat = marks.map((m, i) => chipRect(m, sizes[i], bounds));
  const mk = marks.map((m) => ({ x: (m.x / 100) * bounds.w, y: (m.y / 100) * bounds.h, w: (m.w / 100) * bounds.w, h: (m.h / 100) * bounds.h }));
  const rings = mk.map((r) => ({ x: r.x - ring, y: r.y - ring, w: r.w + 2 * ring, h: r.h + 2 * ring }));
  const badges = mk.map((r) => ({ x: r.x - 6, y: r.y - 6, w: badge, h: badge }));
  let clash = false;
  for (let i = 0; i < n && !clash; i++) {
    for (let j = i + 1; j < n && !clash; j++) if (rectsOverlap(nat[i], nat[j])) clash = true;
    for (let j = 0; j < n && !clash; j++) {
      if (j !== i && rectsOverlap(nat[i], rings[j])) clash = true;
      if (rectsOverlap(nat[i], badges[j])) clash = true;
    }
  }
  if (n < 2 || !clash) return { stacked: false, positions: nat.map((r) => ({ x: r.x, y: r.y })) };

  const total = sizes.reduce((s, z) => s + z.h, 0) + gap * (n - 1);
  const topOfMarks = Math.min(...badges.map((b) => b.y), ...rings.map((r) => r.y));
  const bottomOfMarks = Math.max(...rings.map((r) => r.y + r.h));
  const left = Math.max(edge, Math.min(...nat.map((r) => r.x), ...mk.map((r) => r.x)));
  let y0 = topOfMarks - 8 - total;
  if (y0 < edge) {
    const below = bottomOfMarks + 8;
    y0 = below + total <= bounds.h - edge ? below : Math.max(edge, y0);
  }
  let y = y0;
  const positions = sizes.map((z) => {
    const p = { x: Math.max(edge, Math.min(left, bounds.w - edge - z.w)), y };
    y += z.h + gap;
    return p;
  });
  return { stacked: true, positions };
}

// The frame around the walkthrough keeps ONE height for the whole guide, so the page does not
// move when the walkthrough advances. With screenshots it is the most common landscape
// ratio among them (ties go to the earlier step); with none it is null and the stylesheet's
// default is used.
export function stageRatio(shots) {
  const counts = new Map();
  const order = [];
  for (const s of shots) {
    if (!s || !isNum(s.width) || !isNum(s.height) || s.width <= 0 || s.height <= 0) continue;
    const r = s.width / s.height;
    if (r < 1) continue;
    const key = r.toFixed(3);
    if (!counts.has(key)) order.push([key, r]);
    counts.set(key, (counts.get(key) || 0) + 1);
  }
  if (!order.length) return shots.some((s) => s && isNum(s.width) && s.width > 0) ? STAGE_RATIO_DEFAULT : null;
  let best = order[0];
  for (const o of order) if (counts.get(o[0]) > counts.get(best[0])) best = o;
  return round2(clamp(best[1], STAGE_RATIO_MIN, STAGE_RATIO_MAX));
}

// The step's capture date as the caption shows it: "5 October 2026" / "৫ অক্টোবর ২০২৬" comes from
// formatDate in utils/lang.js; this only fills the {date} slot of the caption string.
export const fillDate = (text, date) => String(text).replace("{date}", date);
