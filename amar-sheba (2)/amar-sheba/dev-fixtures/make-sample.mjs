// Generates the abstract SAMPLE images used ONLY to test the guide screenshot viewer.
//
//   node dev-fixtures/make-sample.mjs
//
// They are generic grey boxes and the words SAMPLE FIXTURE: no government name, logo, colour
// scheme or layout, and nothing that imitates a real portal. They live outside public/ on
// purpose, so the production build never contains them (the dev server can serve them for
// local checks, and the tests read them from disk). No dependencies: the PNG is written by hand.
//
// The boxes sit at known positions (percent of the image), so a highlight drawn at the same
// numbers must land exactly on the box. That is how alignment is checked.
import { deflateSync, crc32 } from "node:zlib";
import { writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const HERE = dirname(fileURLToPath(import.meta.url));

// 5 x 7 pixel letters, only the ones the two captions need.
const FONT = {
  A: ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
  E: ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
  F: ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
  I: ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
  L: ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
  M: ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
  N: ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
  O: ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
  P: ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
  R: ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
  S: ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
  T: ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
  U: ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
  X: ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
  " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
};

function canvas(w, h, bg) {
  const px = Buffer.alloc(w * h * 3);
  for (let i = 0; i < w * h; i++) px.set(bg, i * 3);
  const rect = (x, y, rw, rh, c) => {
    const x0 = Math.max(0, Math.round(x)), y0 = Math.max(0, Math.round(y));
    const x1 = Math.min(w, Math.round(x + rw)), y1 = Math.min(h, Math.round(y + rh));
    for (let yy = y0; yy < y1; yy++) for (let xx = x0; xx < x1; xx++) px.set(c, (yy * w + xx) * 3);
  };
  const frame = (x, y, rw, rh, c, t = 2) => {
    rect(x, y, rw, t, c); rect(x, y + rh - t, rw, t, c); rect(x, y, t, rh, c); rect(x + rw - t, y, t, rh, c);
  };
  const text = (str, x, y, scale, c) => {
    let cx = x;
    for (const ch of str) {
      const g = FONT[ch] || FONT[" "];
      g.forEach((row, r) => [...row].forEach((bit, k) => bit === "1" && rect(cx + k * scale, y + r * scale, scale, scale, c)));
      cx += 6 * scale;
    }
  };
  const pct = (px_, size) => (px_ / 100) * size;
  return { w, h, px, rect, frame, text, pctRect: (x, y, rw, rh, c) => rect(pct(x, w), pct(y, h), pct(rw, w), pct(rh, h), c), pctFrame: (x, y, rw, rh, c, t) => frame(pct(x, w), pct(y, h), pct(rw, w), pct(rh, h), c, t) };
}

function png(w, h, px) {
  const raw = Buffer.alloc((w * 3 + 1) * h);
  for (let y = 0; y < h; y++) { raw[y * (w * 3 + 1)] = 0; px.copy(raw, y * (w * 3 + 1) + 1, y * w * 3, (y + 1) * w * 3); }
  const chunk = (type, data) => {
    const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
    const td = Buffer.concat([Buffer.from(type), data]);
    const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(td) >>> 0);
    return Buffer.concat([len, td, crc]);
  };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", ihdr), chunk("IDAT", deflateSync(raw, { level: 9 })), chunk("IEND", Buffer.alloc(0))]);
}

const PAGE = [236, 238, 240], BAR = [200, 206, 212], CARD = [250, 250, 251], LINE = [150, 158, 166], FIELD = [255, 255, 255], BTN = [96, 112, 128], INK = [60, 66, 72], WATER = [214, 218, 222];

// ---- wide: a 1440 x 900 laptop-sized page ----
{
  const c = canvas(1440, 900, PAGE);
  c.rect(0, 0, 1440, 64, BAR);                                   // top bar
  c.pctRect(5, 14, 90, 78, CARD); c.pctFrame(5, 14, 90, 78, LINE, 2);
  c.text("SAMPLE", 330, 330, 28, WATER);                          // watermark
  c.pctRect(10, 22, 44, 7, FIELD); c.pctFrame(10, 22, 44, 7, LINE, 2);   // text field   (10, 22, 44 x 7)
  c.pctRect(10, 34, 44, 7, FIELD); c.pctFrame(10, 34, 44, 7, LINE, 2);   // select box   (10, 34, 44 x 7)
  c.pctRect(62.5, 41, 18, 6.5, BTN);                              // button       (62.5, 41, 18 x 6.5)
  c.pctRect(10, 60, 80, 3, BAR); c.pctRect(10, 66, 60, 3, BAR); c.pctRect(10, 72, 70, 3, BAR);
  c.rect(0, 852, 1440, 48, INK); c.text("SAMPLE FIXTURE   NOT A REAL PORTAL", 24, 866, 3, [245, 245, 245]);
  writeFileSync(join(HERE, "sample-wide.png"), png(c.w, c.h, c.px));
}

// ---- tall: a 390 x 844 phone-sized page ----
{
  const c = canvas(390, 844, PAGE);
  c.rect(0, 0, 390, 56, BAR);
  c.pctRect(5, 10, 90, 84, CARD); c.pctFrame(5, 10, 90, 84, LINE, 2);
  c.text("SAMPLE", 40, 300, 9, WATER);
  c.pctRect(10, 18, 80, 6, FIELD); c.pctFrame(10, 18, 80, 6, LINE, 2);   // text field   (10, 18, 80 x 6)
  c.pctRect(10, 30, 80, 6, FIELD); c.pctFrame(10, 30, 80, 6, LINE, 2);   // select box   (10, 30, 80 x 6)
  c.pctRect(10, 82, 80, 6, BTN);                                          // button       (10, 82, 80 x 6)
  c.pctRect(10, 46, 80, 2.5, BAR); c.pctRect(10, 52, 60, 2.5, BAR); c.pctRect(10, 58, 70, 2.5, BAR);
  c.rect(0, 800, 390, 44, INK); c.text("SAMPLE FIXTURE", 20, 814, 3, [245, 245, 245]);
  writeFileSync(join(HERE, "sample-tall.png"), png(c.w, c.h, c.px));
}
console.log("wrote dev-fixtures/sample-wide.png (1440x900) and dev-fixtures/sample-tall.png (390x844)");
