// Generated step illustrations: pure helpers (no React, no DOM, no Node APIs).
//
// Shared by the StepScene component, the guide validator (scripts/lib/guide-checks.mjs) and the
// tests. The data model is documented in docs/GUIDE_ILLUSTRATIONS_SCHEMA.md.
//
// A step in src/data/services.js is [title, text] and may have a third element { shot, marks,
// scene }. A scene is a calm wireframe of what the user does in the step: a `kind` and up to
// four `elements`, top to bottom, one of them marked `focus`. A scene only ever shows words the
// step's own text already contains (the validator enforces it), never a portal's name, logo or
// page layout, and never personal data.
import { chipPlacement, clamp, isLabelPair } from "./shotGeometry.js";
import { UI } from "../i18n/strings.js";

export const SCENE_KINDS = ["click", "type", "select", "upload", "read", "wait", "office"];
export const ELEMENT_TYPES = ["bar", "text", "field", "select", "button", "upload", "checkbox", "notice", "wait", "office"];
// Only these carry a label (words taken from the step text).
export const LABELLED_TYPES = ["field", "select", "button", "upload", "checkbox", "notice"];
// Kinds whose scene needs one element to act on.
export const FOCUS_REQUIRED_KINDS = ["click", "type", "select", "upload"];
// The element types that make sense for the action named by the kind (a warning, not an error).
export const FOCUS_TYPES_FOR_KIND = {
  click: ["button", "checkbox", "notice"],
  type: ["field"],
  select: ["select", "checkbox"],
  upload: ["upload"],
};
export const MAX_SCENE_ELEMENTS = 4;
export const MAX_FOCUS = 1;
export const MAX_LABEL_CHARS = 40;
// The label chip never ends in an ellipsis: when "Click: " plus the label does not fit one line
// (a 320px phone gives it ~210px) it wraps to two, and the layout gives that chip a taller row.
// Keep focus labels short anyway, so the chip stays one line: the validator warns past
// CHIP_LABEL_WARN_CHARS and fails past MAX_FOCUS_LABEL_CHARS (two lines always hold it).
export const CHIP_LABEL_WARN_CHARS = 20;
export const MAX_FOCUS_LABEL_CHARS = 28;
export const SCENE_KEYS = ["kind", "elements"];
export const ELEMENT_KEYS = ["type", "label", "focus", "w"];

// 16:10, always: nothing around the illustration moves when the walkthrough advances.
export const SCENE_RATIO = 1.6;
// The address bar band, percent of the illustration's height, when it draws its own window.
export const CHROME_PCT = 13;

// ---- reading a step ----

const isObj = (v) => v && typeof v === "object" && !Array.isArray(v);

// The optional `scene` of a step, made safe to draw: unknown kinds fall back to "read", unknown
// element types and anything past the fourth element are dropped. null when there is nothing to
// draw. (The validator reports what is wrong; the viewer never crashes on it.)
export function stepScene(step) {
  const x = Array.isArray(step) ? step[2] : null;
  const sc = isObj(x) ? x.scene : null;
  if (!isObj(sc) || !Array.isArray(sc.elements)) return null;
  const elements = [];
  for (const e of sc.elements) {
    if (!isObj(e) || !ELEMENT_TYPES.includes(e.type)) continue;
    const out = { type: e.type };
    if (LABELLED_TYPES.includes(e.type) && isLabelPair(e.label)) out.label = e.label;
    if (e.focus === true && LABELLED_TYPES.includes(e.type)) out.focus = true; // a label is optional: without one it is a highlight with no chip
    if (e.type === "bar" && typeof e.w === "number" && e.w >= 10 && e.w <= 100) out.w = e.w;
    elements.push(out);
    if (elements.length === MAX_SCENE_ELEMENTS) break;
  }
  if (!elements.length) return null;
  return { kind: SCENE_KINDS.includes(sc.kind) ? sc.kind : "read", elements };
}

// ---- the words ----

// Both sides are compared in one canonical form: composed, no zero-width marks, one space
// between words, apostrophes and quotes made plain, and (for English) lower case.
export function canon(s) {
  return String(s)
    .normalize("NFC")
    .replace(/[​-‍﻿]/g, "")
    .replace(/[‘’‛′´`]/g, "'")
    .replace(/[“”„«»]/g, '"')
    .replace(/\s+/g, " ")
    .trim()
    .toLowerCase();
}

// Is the label's text in the step's own text (its title or its sentence) in that language?
export function textCovers(label, ...texts) {
  const l = canon(label);
  if (!l) return false;
  return texts.some((t) => canon(t).includes(l));
}

// The step's own words in one language: its title and its sentence.
export const stepWords = (step, langIndex) => [step && step[0] ? step[0][langIndex] : "", step && step[1] ? step[1][langIndex] : ""];

// ---- layout ----
//
// Rows are stacked top to bottom. Every element takes a share ("weight") of the height; the
// element that is the `focus` gets one extra row right under it for its label chip. Two modes:
//   roomy   - a field or select shows its label on a line of its own above the empty box;
//   compact - label and box share one line (phones, where 16:10 is only ~160px tall).
// The mode is chosen from the real pixel height so a single line of 14px text always fits.

export const WEIGHTS = {
  roomy: { bar: 0.45, text: 0.9, field: 1.75, select: 1.75, button: 1.1, upload: 1.75, checkbox: 1, notice: 1.35, wait: 1.3, office: 2.6 },
  compact: { bar: 0.4, text: 0.8, field: 1, select: 1, button: 1, upload: 1, checkbox: 1, notice: 1, wait: 1, office: 2 },
};
export const CHIP_WEIGHT = 1;
export const CHIP_WEIGHT_TWO = 1.75; // a chip of two lines
// The narrowest illustration the layout promises to fit: a 320px viewport at the A- text size.
export const MIN_SCENE_WIDTH = 240;
// Width of a chip's text, estimated (the layout is pure; the browser check compares this estimate
// with the real widths). The estimate is deliberately on the large side: a chip that is given two
// lines and needs one is only a little tall; one that wraps in a one-line row would overlap its
// neighbour (the component also measures and corrects that, see StepScene).
export const CHIP_EM_PER_CHAR = 0.59;
export const CHIP_CHROME_PX = 36; // icon 16 + gap 6 + padding 14
export const KIND_VERB_KEY = { click: "markClick", type: "markType", select: "markSelect", upload: "markUpload", read: "markRead", wait: "markWait", office: "markOffice" };
// What fits at the smallest supported size: a 320px viewport at the A- text size gives an
// illustration ~240px wide, so 150px tall, with text that never goes under 14px.
export const MAX_ROWS = 5;
export const PAD_X_PCT = 6;
export const MIN_ROW_PX = 22; // one line of 14px text (16.8px) with 2.5px of air above and below
export const MIN_STACK_PX = 40; // a label line above an empty box
export const MIN_CHIP2_PX = 38; // two lines of 14px text in a chip
const TYPE_WIDTH = { button: 50, bar: 88, checkbox: 88, office: 88 };

// The chip's font size in px: 14 on a phone, growing with the illustration up to 19 (see --sc-fs).
export const chipFontPx = (width) => clamp(0.022 * width, 14, 19);

// 1 or 2: how many lines the chip "Click: <label>" needs in an illustration `width` px wide.
export function chipLines({ kind, label, width }) {
  if (!isLabelPair(label)) return 1;
  const verbs = UI[KIND_VERB_KEY[kind] || "markClick"];
  const slot = (width * (100 - 2 * PAD_X_PCT)) / 100;
  const fs = chipFontPx(width);
  const need = [0, 1].map((i) => [...`${verbs[i]}: ${label[i]}`].length * CHIP_EM_PER_CHAR * fs + CHIP_CHROME_PX);
  return Math.max(...need) <= slot ? 1 : 2;
}

// chip rows per element index: 0 when it is not the focus, else 1 or 2 (or 2 when `forced`)
function chipRowsOf(elements, { kind, width, forced }) {
  // a focus element without a label (a "generic" button) is highlighted but has no chip, so no row
  return elements.map((e, i) => (e.focus && isLabelPair(e.label) ? (forced && forced.has(i) ? 2 : chipLines({ kind, label: e.label, width })) : 0));
}
const chipWeight = (rows) => (rows >= 2 ? CHIP_WEIGHT_TWO : rows === 1 ? CHIP_WEIGHT : 0);

// How many rows an illustration needs at the narrowest width (compact weights plus the chip row,
// or the taller two-line chip row, of each focus element).
export function sceneRows(elements, { kind = "click", width = MIN_SCENE_WIDTH } = {}) {
  const rows = chipRowsOf(elements, { kind, width });
  let n = 0;
  elements.forEach((e, i) => {
    n += WEIGHTS.compact[e.type] || 1;
    n += chipWeight(rows[i]);
  });
  return Math.round(n * 100) / 100;
}

const r2 = (n) => Math.round(n * 100) / 100;

// A button is as wide as its label needs (never under 40 % of the content width, so it still looks
// like a button, never over the whole of it). The estimate is the chip's, with the button's padding.
function buttonWidth(label, width) {
  const content = 100 - 2 * PAD_X_PCT;
  if (!isLabelPair(label) || !width) return TYPE_WIDTH.button;
  const fs = chipFontPx(width);
  const need = Math.max(...label.map((t) => [...t].length)) * CHIP_EM_PER_CHAR * fs + 28;
  return r2(clamp((need / width) * 100, 40, content));
}

function stack(elements, mode, hPx, topPct, chipRows, widthPx) {
  const W = WEIGHTS[mode];
  const regionPx = hPx * (1 - topPct / 100);
  const padY = Math.max(6, regionPx * 0.035);
  const gap = Math.min(12, Math.max(4, regionPx * 0.03));
  const total = elements.reduce((s, e, i) => s + (W[e.type] || 1) + chipWeight(chipRows[i]), 0) || 1;
  const u = Math.min((regionPx - 2 * padY) / total, regionPx * 0.2);
  const pct = (px) => (px / hPx) * 100;
  let y = padY;
  const items = [];
  const chips = [];
  elements.forEach((e, i) => {
    const pitch = u * (W[e.type] || 1);
    const h = Math.max(2, pitch - gap);
    const w = e.type === "bar" ? r2(((100 - 2 * PAD_X_PCT) * (e.w || 60)) / 100) : e.type === "button" ? buttonWidth(e.label, widthPx) : TYPE_WIDTH[e.type] || 100 - 2 * PAD_X_PCT;
    items.push({ i, type: e.type, x: PAD_X_PCT, y: r2(topPct + pct(y)), w, h: r2(pct(h)), hPx: h, focus: !!e.focus, label: e.label || null });
    y += pitch;
    if (chipRows[i] > 0) {
      const wgt = chipWeight(chipRows[i]);
      const ch = Math.max(2, u * wgt - gap);
      chips.push({ i, x: PAD_X_PCT, y: r2(topPct + pct(y)), h: r2(pct(ch)), hPx: ch, lines: chipRows[i] });
      y += u * wgt;
    }
  });
  return { items, chips };
}

// Everything the component draws, in percent of the illustration box (the whole 16:10 box,
// including the address bar band when `top` is not 0).
//   width/height: the illustration box in px; kind: the scene's kind (names the chip's verb);
//   forced: indexes of elements whose chip was measured to wrap (see StepScene)
export function sceneLayout(elements, { height, width = height * SCENE_RATIO, top = 0, kind = "click", forced }) {
  const chipRows = chipRowsOf(elements, { kind, width, forced });
  const roomy = stack(elements, "roomy", height, top, chipRows, width);
  const stackedOk = roomy.items.every((it) => {
    if (!it.label && it.type !== "field" && it.type !== "select" && it.type !== "upload") return true;
    const need = it.type === "field" || it.type === "select" || it.type === "upload" ? MIN_STACK_PX : MIN_ROW_PX;
    return it.hPx >= need;
  });
  const chipOk = (c) => c.hPx >= (c.lines >= 2 ? MIN_CHIP2_PX : MIN_ROW_PX);
  const picked = stackedOk && roomy.chips.every(chipOk) ? { mode: "roomy", ...roomy } : { mode: "compact", ...stack(elements, "compact", height, top, chipRows, width) };
  // chip placement: reuse the screenshot marks' alignment rule on the element it labels
  const chips = picked.chips.map((c) => {
    const it = picked.items[c.i];
    const p = chipPlacement({ x: it.x, y: it.y, w: it.w, h: it.h });
    return { ...c, align: p.align, maxPct: 100 - 2 * PAD_X_PCT };
  });
  return { mode: picked.mode, items: picked.items, chips };
}

// ---- validation (used by the validator and the tests) ----

// Returns a list of human-readable problems; an empty list means the scene is valid.
// `words` is the step's own text in each language: { bn: [title, sentence], en: [title, sentence] }.
export function sceneProblems(scene, words) {
  const out = [];
  if (!isObj(scene)) return ["scene must be an object { kind, elements }"];
  for (const k of Object.keys(scene)) if (!SCENE_KEYS.includes(k)) out.push(`unknown scene field "${k}" (allowed: ${SCENE_KEYS.join(", ")})`);
  if (!SCENE_KINDS.includes(scene.kind)) out.push(`kind must be one of ${SCENE_KINDS.join(", ")}`);
  if (!Array.isArray(scene.elements) || !scene.elements.length) {
    out.push("elements must be a list with at least one element");
    return out;
  }
  if (scene.elements.length > MAX_SCENE_ELEMENTS) out.push(`at most ${MAX_SCENE_ELEMENTS} elements (got ${scene.elements.length})`);
  let focus = 0;
  scene.elements.forEach((e, j) => {
    const at = `element ${j + 1}`;
    if (!isObj(e)) {
      out.push(`${at} must be an object`);
      return;
    }
    for (const k of Object.keys(e)) if (!ELEMENT_KEYS.includes(k)) out.push(`${at}: unknown field "${k}" (allowed: ${ELEMENT_KEYS.join(", ")})`);
    if (!ELEMENT_TYPES.includes(e.type)) {
      out.push(`${at}: type must be one of ${ELEMENT_TYPES.join(", ")}`);
      return;
    }
    if (e.focus !== undefined && typeof e.focus !== "boolean") out.push(`${at}: focus must be true or false`);
    if (e.w !== undefined && (e.type !== "bar" || typeof e.w !== "number" || e.w < 10 || e.w > 100)) out.push(`${at}: w is only for a bar, a number from 10 to 100`);
    if (e.label !== undefined) {
      if (!LABELLED_TYPES.includes(e.type)) out.push(`${at}: a ${e.type} carries no label (only ${LABELLED_TYPES.join(", ")} do)`);
      else if (!isLabelPair(e.label)) out.push(`${at}: label must be [bangla, english], both non-empty`);
      else {
        e.label.forEach((s, li) => {
          const lang = li === 0 ? "bn" : "en";
          if ([...s.trim()].length > MAX_LABEL_CHARS) out.push(`${at}: the ${lang} label is over ${MAX_LABEL_CHARS} characters`);
          if (words && !textCovers(s, ...(words[lang] || []))) out.push(`${at}: the ${lang} label "${s}" is not in this step's own ${lang === "bn" ? "Bangla" : "English"} text`);
        });
      }
    }
    if (e.focus === true) {
      focus++;
      if (!LABELLED_TYPES.includes(e.type)) out.push(`${at}: the focus element must be one of ${LABELLED_TYPES.join(", ")}`);
      else if (isLabelPair(e.label) && e.label.some((t) => [...t.trim()].length > MAX_FOCUS_LABEL_CHARS)) out.push(`${at}: a focus label is over ${MAX_FOCUS_LABEL_CHARS} characters (use the shortest exact words of the step; its chip wraps to at most two lines)`);
    }
  });
  if (focus > MAX_FOCUS) out.push(`at most ${MAX_FOCUS} focus element (got ${focus})`);
  if (FOCUS_REQUIRED_KINDS.includes(scene.kind) && focus !== 1) out.push(`kind "${scene.kind}" needs exactly one focus element (got ${focus})`);
  if (Array.isArray(scene.elements) && scene.elements.length <= MAX_SCENE_ELEMENTS && scene.elements.every((e) => isObj(e) && ELEMENT_TYPES.includes(e.type))) {
    const rows = sceneRows(
      scene.elements.map((e) => ({ type: e.type, focus: e.focus === true, label: e.label })),
      { kind: SCENE_KINDS.includes(scene.kind) ? scene.kind : "click" }
    );
    if (rows > MAX_ROWS + 1e-9) out.push(`too tall for a phone: ${rows} rows, at most ${MAX_ROWS} fit with text of 14px (an office takes 2; a focus label that needs two lines on a 320px phone takes ${CHIP_WEIGHT_TWO} for its chip; drop a bar or text line, or use shorter exact words)`);
  }
  return out;
}

// Warnings (not errors): a focus element that does not match the action named by the kind, and a
// focus label long enough that its chip may be cut with an ellipsis on a small phone.
export function sceneWarnings(scene) {
  const out = [];
  if (!isObj(scene) || !Array.isArray(scene.elements)) return out;
  const want = FOCUS_TYPES_FOR_KIND[scene.kind];
  scene.elements.forEach((e, j) => {
    if (!isObj(e) || e.focus !== true || !ELEMENT_TYPES.includes(e.type)) return;
    if (want && !want.includes(e.type)) out.push(`element ${j + 1}: kind "${scene.kind}" usually acts on ${want.join(" or ")}, not a ${e.type}`);
    if (isLabelPair(e.label) && e.label.some((s) => [...s.trim()].length > CHIP_LABEL_WARN_CHARS)) {
      out.push(`element ${j + 1}: the focus label is over ${CHIP_LABEL_WARN_CHARS} characters; its chip will need two lines on a small phone`);
    }
  });
  return out;
}
