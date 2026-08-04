import assert from "node:assert/strict";
import test from "node:test";

import { parseBinaryPly } from "../src/ply.js";

function makePly(vertices, format = "binary_little_endian 1.0") {
  const header = [
    "ply",
    `format ${format}`,
    `element vertex ${vertices.length}`,
    "property float x",
    "property float y",
    "property float z",
    "property uchar red",
    "property uchar green",
    "property uchar blue",
    "end_header",
    "",
  ].join("\n");
  const headerBytes = new TextEncoder().encode(header);
  const output = new Uint8Array(headerBytes.length + vertices.length * 15);
  output.set(headerBytes);
  const view = new DataView(output.buffer);
  let offset = headerBytes.length;

  for (const vertex of vertices) {
    view.setFloat32(offset, vertex.x, true);
    view.setFloat32(offset + 4, vertex.y, true);
    view.setFloat32(offset + 8, vertex.z, true);
    view.setUint8(offset + 12, vertex.red);
    view.setUint8(offset + 13, vertex.green);
    view.setUint8(offset + 14, vertex.blue);
    offset += 15;
  }

  return output.buffer;
}

test("parses positions and normalized colors", () => {
  const parsed = parseBinaryPly(makePly([
    { x: 1, y: -2, z: 3.5, red: 255, green: 128, blue: 0 },
    { x: -4, y: 5, z: 6, red: 0, green: 64, blue: 255 },
  ]));

  assert.equal(parsed.vertexCount, 2);
  assert.deepEqual(Array.from(parsed.positions), [1, -2, 3.5, -4, 5, 6]);
  assert.deepEqual(
    Array.from(parsed.colors).map((value) => Math.round(value * 255)),
    [255, 128, 0, 0, 64, 255],
  );
});

test("rejects unsupported ASCII PLY", () => {
  assert.throws(() => parseBinaryPly(makePly([], "ascii 1.0")), /binary_little_endian/);
});

test("rejects a missing required vertex property", () => {
  const bytes = new TextEncoder().encode([
    "ply",
    "format binary_little_endian 1.0",
    "element vertex 0",
    "property float x",
    "property float y",
    "property float z",
    "property uchar red",
    "property uchar green",
    "end_header",
    "",
  ].join("\n"));
  assert.throws(() => parseBinaryPly(bytes.buffer), /missing: blue/);
});

test("rejects truncated vertex data", () => {
  const complete = new Uint8Array(makePly([
    { x: 1, y: 2, z: 3, red: 4, green: 5, blue: 6 },
  ]));
  assert.throws(() => parseBinaryPly(complete.slice(0, -1).buffer), /truncated/);
});
