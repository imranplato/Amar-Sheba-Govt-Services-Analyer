// Reads the pixel size of an image from its first bytes (no dependencies).
// Supports WebP (VP8, VP8L and VP8X, which is what the guides ship) and PNG (the dev fixtures).
// Returns { type, width, height }, or null when the bytes are not a readable image of those types.

export function imageSize(buf) {
  if (!Buffer.isBuffer(buf)) return null;

  // PNG: signature, then the IHDR chunk holds width and height as big-endian 32-bit numbers.
  if (buf.length >= 24 && buf.readUInt32BE(0) === 0x89504e47 && buf.readUInt32BE(4) === 0x0d0a1a0a && buf.toString("ascii", 12, 16) === "IHDR") {
    return { type: "png", width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
  }

  // WebP: "RIFF" size "WEBP", then the first chunk: fourcc (12), size (16), payload (20).
  if (buf.length >= 30 && buf.toString("ascii", 0, 4) === "RIFF" && buf.toString("ascii", 8, 12) === "WEBP") {
    const chunk = buf.toString("ascii", 12, 16);
    if (chunk === "VP8X") {
      // flags (1) + reserved (3), then canvas width - 1 and height - 1 as 24-bit little-endian numbers
      return { type: "webp", width: 1 + buf.readUIntLE(24, 3), height: 1 + buf.readUIntLE(27, 3) };
    }
    if (chunk === "VP8L") {
      // signature 0x2f, then 14 bits of width - 1 and 14 bits of height - 1
      if (buf[20] !== 0x2f) return null;
      const bits = buf.readUInt32LE(21);
      return { type: "webp", width: (bits & 0x3fff) + 1, height: ((bits >>> 14) & 0x3fff) + 1 };
    }
    if (chunk === "VP8 ") {
      // 3-byte frame tag, start code 9d 01 2a, then 14-bit width and height (the top 2 bits are a scale)
      if (buf[23] !== 0x9d || buf[24] !== 0x01 || buf[25] !== 0x2a) return null;
      return { type: "webp", width: buf.readUInt16LE(26) & 0x3fff, height: buf.readUInt16LE(28) & 0x3fff };
    }
  }
  return null;
}
