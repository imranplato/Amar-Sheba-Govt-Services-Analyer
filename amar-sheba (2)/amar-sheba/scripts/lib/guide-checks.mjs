// The guide screenshot checks, as a function, so the command line (scripts/check-guides.mjs)
// and the tests run exactly the same code. Pure apart from reading the screenshot files.
//
// A step is [title, text] and may have a third element { shot, marks, scene }; the full models are
// in docs/GUIDE_SCREENSHOTS_SCHEMA.md and docs/GUIDE_ILLUSTRATIONS_SCHEMA.md. With no screenshots
// and no illustrations anywhere this reports no errors.
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { imageSize } from "./image-size.mjs";
import { MAX_SHOT_BYTES, STALE_MONTHS, isIsoDate, isLabelPair, markProblems, monthsSince, pointProblems } from "../../src/utils/shotGeometry.js";
import { sceneProblems, sceneWarnings, stepWords } from "../../src/utils/sceneGeometry.js";

export const stepFileName = (n) => `step-${String(n).padStart(2, "0")}.webp`;
export const stepSrc = (sid, gid, n) => `/guides/${sid}/${gid}/${stepFileName(n)}`;
export const stepFilePath = (sid, gid, n) => `public/guides/${sid}/${gid}/${stepFileName(n)}`;

const isDim = (v) => Number.isInteger(v) && v > 0;
const EXTRA_KEYS = ["shot", "marks", "points", "scene"];
const SHOT_KEYS = ["src", "width", "height", "alt", "capturedAt", "url"];

// services: the SERVICES array. root: the project folder (the one with public/ in it).
export function checkGuides({ services, root, now = new Date() }) {
  const errors = [];
  const warnings = [];
  const referenced = new Set();
  let guides = 0;
  let steps = 0;
  let shots = 0;
  let scenes = 0;

  for (const s of services) {
    for (const g of s.guides) {
      guides++;
      g.steps.forEach((st, i) => {
        steps++;
        const n = i + 1;
        const where = `${s.id}/${g.id} step ${n}`;
        const extra = st[2];
        if (extra === undefined) return;
        if (!extra || typeof extra !== "object" || Array.isArray(extra)) {
          errors.push(`${where}: the third element of a step must be an object { shot, marks, points, scene }`);
          return;
        }
        for (const k of Object.keys(extra)) if (!EXTRA_KEYS.includes(k)) errors.push(`${where}: unknown field "${k}" (allowed: ${EXTRA_KEYS.join(", ")})`);

        // --- the generated illustration (a scene may sit beside a shot, as its fallback) ---
        if (extra.scene !== undefined) {
          scenes++;
          const words = { bn: stepWords(st, 0), en: stepWords(st, 1) };
          for (const p of sceneProblems(extra.scene, words)) errors.push(`${where}, scene: ${p}`);
          for (const w of sceneWarnings(extra.scene)) warnings.push(`${where}, scene: ${w}`);
        }

        if (!extra.shot) {
          if (extra.marks && extra.marks.length) errors.push(`${where}: marks without a shot`);
          if (extra.points && extra.points.length) errors.push(`${where}: points without a shot`);
          return;
        }
        shots++;
        const shot = extra.shot;
        for (const k of Object.keys(shot)) if (!SHOT_KEYS.includes(k)) warnings.push(`${where}: unknown shot field "${k}"`);

        // --- the file ---
        const expected = stepSrc(s.id, g.id, n);
        if (shot.src !== expected) {
          errors.push(`${where}: src must be "${expected}" (got ${JSON.stringify(shot.src)})`);
        }
        referenced.add(stepFilePath(s.id, g.id, n));
        const file = join(root, stepFilePath(s.id, g.id, n));
        if (!isDim(shot.width) || !isDim(shot.height)) {
          errors.push(`${where}: width and height must be positive whole numbers`);
        }
        if (!existsSync(file)) {
          errors.push(`${where}: file not found: ${stepFilePath(s.id, g.id, n)}`);
        } else {
          const bytes = statSync(file).size;
          if (bytes > MAX_SHOT_BYTES) errors.push(`${where}: ${Math.round(bytes / 1024)} KB is over the ${MAX_SHOT_BYTES / 1024} KB limit`);
          const size = imageSize(readFileSync(file));
          if (!size) errors.push(`${where}: ${stepFilePath(s.id, g.id, n)} is not a readable WebP image`);
          else if (size.type !== "webp") errors.push(`${where}: shipped screenshots must be WebP (this file is ${size.type})`);
          else if (isDim(shot.width) && isDim(shot.height) && (size.width !== shot.width || size.height !== shot.height)) {
            errors.push(`${where}: the file is ${size.width}x${size.height} but width/height say ${shot.width}x${shot.height}`);
          }
        }

        // --- the words and the date ---
        if (!isLabelPair(shot.alt)) errors.push(`${where}: alt must be [bangla, english], both non-empty`);
        if (!isIsoDate(shot.capturedAt)) {
          errors.push(`${where}: capturedAt must be a real date written YYYY-MM-DD`);
        } else {
          const months = monthsSince(shot.capturedAt, now);
          if (months < 0) errors.push(`${where}: capturedAt ${shot.capturedAt} is in the future`);
          else if (months >= STALE_MONTHS) warnings.push(`${where}: captured ${shot.capturedAt}, ${months} months ago. Re-capture it if the portal changed.`);
        }
        if (shot.url !== undefined && (typeof shot.url !== "string" || !shot.url.trim() || /\s|^[a-z]+:\/\//i.test(shot.url))) {
          errors.push(`${where}: url, when given, is an address without spaces or a scheme, like "services.nidw.gov.bd"`);
        }

        // --- the numbered points (text for a screenshot that carries its own numbered circles) ---
        if (extra.points !== undefined && !Array.isArray(extra.points)) {
          errors.push(`${where}: points must be a list`);
        } else {
          (extra.points || []).forEach((p, j) => {
            for (const m of pointProblems(p)) errors.push(`${where}, point ${j + 1}: ${m}`);
          });
        }

        // --- the highlights ---
        if (extra.marks !== undefined && !Array.isArray(extra.marks)) {
          errors.push(`${where}: marks must be a list`);
        } else {
          (extra.marks || []).forEach((m, j) => {
            for (const p of markProblems(m)) errors.push(`${where}, mark ${j + 1}: ${p}`);
          });
        }
      });
    }
  }

  // A file nobody refers to is probably a step that was renumbered or removed.
  const dir = join(root, "public", "guides");
  if (existsSync(dir)) {
    for (const sid of readdirSync(dir)) {
      const sdir = join(dir, sid);
      if (!statSync(sdir).isDirectory()) continue;
      for (const gid of readdirSync(sdir)) {
        const gdir = join(sdir, gid);
        if (!statSync(gdir).isDirectory()) continue;
        for (const f of readdirSync(gdir)) {
          const rel = `public/guides/${sid}/${gid}/${f}`;
          if (!referenced.has(rel)) warnings.push(`${rel} is not used by any step in services.js`);
        }
      }
    }
  }

  return { errors, warnings, stats: { guides, steps, shots, scenes } };
}
