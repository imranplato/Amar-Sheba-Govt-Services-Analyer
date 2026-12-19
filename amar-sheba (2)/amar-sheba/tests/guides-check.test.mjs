import test, { after } from "node:test";
import assert from "node:assert/strict";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { SERVICES } from "../src/data/services.js";
import { checkGuides, stepFileName, stepFilePath, stepSrc } from "../scripts/lib/guide-checks.mjs";
import { imageSize } from "../scripts/lib/image-size.mjs";
import { suggestCapture } from "../scripts/lib/suggest.mjs";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const NOW = new Date(2026, 10, 11, 12); // noon, 11 Nov 2026 (local, so the tests do not depend on the time zone)

// ---- tiny valid-enough WebP headers (RIFF container, first chunk only) ----
function webp(kind, w, h, extraBytes = 0) {
  const b = Buffer.alloc(30 + extraBytes);
  b.write("RIFF", 0);
  b.writeUInt32LE(b.length - 8, 4);
  b.write("WEBP", 8);
  if (kind === "VP8X") {
    b.write("VP8X", 12);
    b.writeUInt32LE(10, 16);
    b.writeUIntLE(w - 1, 24, 3);
    b.writeUIntLE(h - 1, 27, 3);
  } else if (kind === "VP8L") {
    b.write("VP8L", 12);
    b.writeUInt32LE(5, 16);
    b[20] = 0x2f;
    b.writeUInt32LE((((h - 1) << 14) | (w - 1)) >>> 0, 21);
  } else {
    b.write("VP8 ", 12);
    b.writeUInt32LE(10, 16);
    b[23] = 0x9d;
    b[24] = 0x01;
    b[25] = 0x2a;
    b.writeUInt16LE(w, 26);
    b.writeUInt16LE(h, 28);
  }
  return b;
}

const tmpRoots = [];
function project(files = {}) {
  const root = mkdtempSync(join(tmpdir(), "guides-check-"));
  tmpRoots.push(root);
  for (const [rel, buf] of Object.entries(files)) {
    mkdirSync(dirname(join(root, rel)), { recursive: true });
    writeFileSync(join(root, rel), buf);
  }
  return root;
}
after(() => tmpRoots.forEach((r) => rmSync(r, { recursive: true, force: true })));

const mark = { shape: "rect", x: 62.5, y: 41, w: 18, h: 6.5, kind: "click", label: ["এখানে ক্লিক করুন", "Click here"] };
const shot = (over = {}) => ({ src: stepSrc("t", "g", 1), width: 1440, height: 900, alt: ["পোর্টালের পাতা", "The portal page"], capturedAt: "2026-10-05", ...over });
const data = (extra) => [{ id: "t", guides: [{ id: "g", steps: [[["Open", "Open"], ["Go", "Go"], ...(extra === undefined ? [] : [extra])]] }] }];
const FILE = stepFilePath("t", "g", 1);
const good = () => project({ [FILE]: webp("VP8X", 1440, 900) });
const run = (services, root) => checkGuides({ services, root, now: NOW });
const hasError = (r, re) => assert.ok(r.errors.some((e) => re.test(e)), `expected /${re}/ in:\n${r.errors.join("\n")}`);

// Every screenshot file in public/guides/ (the real ones the owner has added; none is needed to pass).
function shotFiles(dir = join(ROOT, "public", "guides")) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? shotFiles(join(dir, e.name)) : [join(dir, e.name)]));
}

test("the real guide data passes: with no screenshots it is trivially valid, with them every one is checked", () => {
  const r = checkGuides({ services: SERVICES, root: ROOT, now: NOW });
  assert.deepEqual(r.errors, []);
  assert.deepEqual(r.warnings, []);
  assert.equal(r.stats.shots, shotFiles().length, "every file in public/guides/ belongs to a step, and every shot has its file");
  assert.ok(r.stats.steps >= 48 && r.stats.guides >= 8);
});

test("no screenshot file in the project is served from public/", () => {
  const guides = join(ROOT, "public", "guides");
  assert.ok(!existsSync(join(ROOT, "public", "dev-fixtures")));
  if (existsSync(guides)) assert.deepEqual(readdirSync(guides).filter((n) => /sample|fixture/i.test(n)), []);
  assert.ok(existsSync(join(ROOT, "dev-fixtures", "sample-wide.png")), "the fixtures live in dev-fixtures/, outside public/");
});

test("a correct screenshot with highlights passes", () => {
  const r = run(data({ shot: shot(), marks: [mark] }), good());
  assert.deepEqual(r.errors, []);
  assert.deepEqual(r.warnings, []);
  assert.equal(r.stats.shots, 1);
});

test("steps without a screenshot are fine, and so is a shot without marks", () => {
  assert.deepEqual(run(data(), good()).errors, []);
  assert.deepEqual(run(data({ shot: shot() }), good()).errors, []);
});

test("the file must exist, be a WebP, and match the declared pixel size", () => {
  hasError(run(data({ shot: shot(), marks: [] }), project()), /file not found/);
  hasError(run(data({ shot: shot(), marks: [] }), project({ [FILE]: webp("VP8X", 1440, 899) })), /1440x899 but width\/height say 1440x900/);
  hasError(run(data({ shot: shot({ width: 1280 }), marks: [] }), good()), /1440x900 but width\/height say 1280x900/);
  hasError(run(data({ shot: shot(), marks: [] }), project({ [FILE]: Buffer.from("not an image at all, just text bytes padding..") })), /not a readable WebP/);
  const png = readFileSync(join(ROOT, "dev-fixtures", "sample-wide.png"));
  hasError(run(data({ shot: shot(), marks: [] }), project({ [FILE]: png })), /must be WebP/);
  hasError(run(data({ shot: shot({ width: 14.5 }), marks: [] }), good()), /positive whole numbers/);
});

test("all three WebP encodings are read", () => {
  for (const kind of ["VP8X", "VP8L", "VP8 "]) {
    assert.deepEqual(imageSize(webp(kind, 1440, 900)), { type: "webp", width: 1440, height: 900 }, kind);
    assert.deepEqual(imageSize(webp(kind, 1, 1)), { type: "webp", width: 1, height: 1 }, kind);
    assert.deepEqual(imageSize(webp(kind, 390, 844)), { type: "webp", width: 390, height: 844 }, kind);
  }
  assert.deepEqual(imageSize(webp("VP8L", 16384, 16384)), { type: "webp", width: 16384, height: 16384 });
  assert.equal(imageSize(Buffer.alloc(40)), null);
  assert.equal(imageSize("text"), null);
});

test("the real PNG fixtures have the sizes the viewer tests rely on", () => {
  assert.deepEqual(imageSize(readFileSync(join(ROOT, "dev-fixtures", "sample-wide.png"))), { type: "png", width: 1440, height: 900 });
  assert.deepEqual(imageSize(readFileSync(join(ROOT, "dev-fixtures", "sample-tall.png"))), { type: "png", width: 390, height: 844 });
});

test("a screenshot over 300 KB is an error; 300 KB exactly is fine", () => {
  hasError(run(data({ shot: shot(), marks: [] }), project({ [FILE]: webp("VP8X", 1440, 900, 300 * 1024 - 30 + 1) })), /over the 300 KB limit/);
  assert.deepEqual(run(data({ shot: shot(), marks: [] }), project({ [FILE]: webp("VP8X", 1440, 900, 300 * 1024 - 30) })).errors, []);
});

test("alt text is needed in both languages", () => {
  hasError(run(data({ shot: shot({ alt: undefined }), marks: [] }), good()), /alt must be/);
  hasError(run(data({ shot: shot({ alt: ["শুধু বাংলা", ""] }), marks: [] }), good()), /alt must be/);
  hasError(run(data({ shot: shot({ alt: "English only" }), marks: [] }), good()), /alt must be/);
});

test("every mark must be inside the image, have a valid kind and a label in both languages", () => {
  const bad = (m, re) => hasError(run(data({ shot: shot(), marks: [m] }), good()), re);
  bad({ ...mark, x: 90, w: 18 }, /mark 1: x \+ w/);
  bad({ ...mark, y: -1 }, /mark 1: x and y/);
  bad({ ...mark, kind: "tap" }, /mark 1: kind/);
  bad({ ...mark, label: ["শুধু বাংলা"] }, /mark 1: label/);
  bad({ ...mark, w: 0 }, /mark 1: w and h/);
  hasError(run(data({ shot: shot(), marks: [mark, { ...mark, kind: "nope" }] }), good()), /mark 2: kind/);
});

test("capturedAt must be a real, past date; it warns (does not fail) after 6 months", () => {
  hasError(run(data({ shot: shot({ capturedAt: "2026-02-30" }), marks: [] }), good()), /real date/);
  hasError(run(data({ shot: shot({ capturedAt: "5 Oct 2026" }), marks: [] }), good()), /YYYY-MM-DD/);
  hasError(run(data({ shot: shot({ capturedAt: "2026-12-01" }), marks: [] }), good()), /in the future/);
  const old = run(data({ shot: shot({ capturedAt: "2026-05-11" }), marks: [] }), good());
  assert.deepEqual(old.errors, []);
  assert.equal(old.warnings.length, 1);
  assert.match(old.warnings[0], /6 months ago/);
  assert.deepEqual(run(data({ shot: shot({ capturedAt: "2026-05-12" }), marks: [] }), good()).warnings, [], "5 months is not stale yet");
});

test("src must be the exact file name the checklist asks for", () => {
  hasError(run(data({ shot: shot({ src: "/guides/t/g/step-1.webp" }), marks: [] }), good()), /src must be "\/guides\/t\/g\/step-01.webp"/);
  hasError(run(data({ shot: shot({ src: "/guides/t/other/step-01.webp" }), marks: [] }), good()), /src must be/);
  hasError(run(data({ shot: shot({ src: "https://example.org/x.webp" }), marks: [] }), good()), /src must be/);
  assert.equal(stepFileName(7), "step-07.webp");
  assert.equal(stepFileName(12), "step-12.webp");
  assert.equal(stepFilePath("nid", "nid-apply", 3), "public/guides/nid/nid-apply/step-03.webp");
  assert.equal(stepSrc("nid", "nid-apply", 3), "/guides/nid/nid-apply/step-03.webp");
});

test("the optional frame address is an address, not a URL", () => {
  assert.deepEqual(run(data({ shot: shot({ url: "services.nidw.gov.bd" }), marks: [] }), good()).errors, []);
  hasError(run(data({ shot: shot({ url: "https://services.nidw.gov.bd" }), marks: [] }), good()), /url, when given/);
  hasError(run(data({ shot: shot({ url: "two words" }), marks: [] }), good()), /url, when given/);
});

test("a malformed third element is reported, not ignored", () => {
  hasError(run(data("a string"), good()), /must be an object/);
  hasError(run(data({ marks: [mark] }), good()), /marks without a shot/);
  hasError(run(data({ shot: shot(), notes: [] }), good()), /unknown field "notes"/);
  hasError(run(data({ shot: shot(), marks: "x" }), good()), /marks must be a list/);
});

test("a file nobody refers to is a warning", () => {
  const root = project({ [FILE]: webp("VP8X", 1440, 900), "public/guides/t/g/step-09.webp": webp("VP8X", 10, 10) });
  const r = run(data({ shot: shot(), marks: [] }), root);
  assert.deepEqual(r.errors, []);
  assert.ok(r.warnings.some((w) => /step-09.webp is not used/.test(w)));
});

test("the checklist suggests, from the step text only, what to capture", () => {
  assert.match(suggestCapture("Give biometrics", "On the given date, visit the office."), /no portal screen/);
  assert.match(suggestCapture("Open the portal", "Go to x.gov.bd and choose 'New registration'."), /start page.*'New registration'/);
  assert.match(suggestCapture("Upload documents", "Attach scans."), /upload/);
  assert.match(suggestCapture("Pay the fee", "Pay with bKash."), /stop before paying/);
  assert.match(suggestCapture("Something odd", "Nothing recognisable."), /highlight where the step text says to act/);
});

// ---- points: the numbered instructions for a capture that carries its own numbered circles ----

const pt = { tone: "red", text: ["এখানে ক্লিক করুন", "Click here"] };

test("a screenshot with valid points passes, and so do points without marks", () => {
  const r = run(data({ shot: shot(), points: [pt, { tone: "green", text: ["পরবর্তী", "Next"] }, { tone: "gray", text: ["ঐচ্ছিক", "Optional"] }] }), good());
  assert.deepEqual(r.errors, []);
});

test("a point needs a known tone and a Bangla and an English text", () => {
  hasError(run(data({ shot: shot(), points: [{ ...pt, tone: "blue" }] }), good()), /point 1: tone/);
  hasError(run(data({ shot: shot(), points: [{ tone: "red", text: ["", "Click here"] }] }), good()), /point 1: text/);
  hasError(run(data({ shot: shot(), points: [{ tone: "red", text: "Click here" }] }), good()), /point 1: text/);
  hasError(run(data({ shot: shot(), points: [pt, null] }), good()), /point 2/);
  hasError(run(data({ shot: shot(), points: "no" }), good()), /points must be a list/);
});

test("points without a screenshot are an error", () => {
  hasError(run(data({ points: [pt] }), good()), /points without a shot/);
});
