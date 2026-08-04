const TYPE_READERS = {
  char: { size: 1, read: (view, offset) => view.getInt8(offset) },
  int8: { size: 1, read: (view, offset) => view.getInt8(offset) },
  uchar: { size: 1, read: (view, offset) => view.getUint8(offset) },
  uint8: { size: 1, read: (view, offset) => view.getUint8(offset) },
  short: { size: 2, read: (view, offset) => view.getInt16(offset, true) },
  int16: { size: 2, read: (view, offset) => view.getInt16(offset, true) },
  ushort: { size: 2, read: (view, offset) => view.getUint16(offset, true) },
  uint16: { size: 2, read: (view, offset) => view.getUint16(offset, true) },
  int: { size: 4, read: (view, offset) => view.getInt32(offset, true) },
  int32: { size: 4, read: (view, offset) => view.getInt32(offset, true) },
  uint: { size: 4, read: (view, offset) => view.getUint32(offset, true) },
  uint32: { size: 4, read: (view, offset) => view.getUint32(offset, true) },
  float: { size: 4, read: (view, offset) => view.getFloat32(offset, true) },
  float32: { size: 4, read: (view, offset) => view.getFloat32(offset, true) },
  double: { size: 8, read: (view, offset) => view.getFloat64(offset, true) },
  float64: { size: 8, read: (view, offset) => view.getFloat64(offset, true) },
};

function parseHeader(buffer) {
  const bytes = new Uint8Array(buffer);
  const headerProbe = new TextDecoder("ascii").decode(
    bytes.subarray(0, Math.min(bytes.length, 65536)),
  );
  const marker = headerProbe.indexOf("end_header");
  if (marker < 0) throw new Error("PLY header is missing end_header");

  const newline = headerProbe.indexOf("\n", marker);
  if (newline < 0) throw new Error("PLY header is not newline terminated");

  const lines = headerProbe
    .slice(0, marker)
    .split(/\r?\n/)
    .map((line) => line.trim());
  if (!lines.includes("format binary_little_endian 1.0")) {
    throw new Error("PLY must use binary_little_endian 1.0");
  }

  let vertexCount = null;
  let readingVertices = false;
  const properties = [];

  for (const line of lines) {
    const element = line.match(/^element\s+(\S+)\s+(\d+)$/);
    if (element) {
      readingVertices = element[1] === "vertex";
      if (readingVertices) vertexCount = Number(element[2]);
      continue;
    }
    if (!readingVertices || !line.startsWith("property ")) continue;

    const property = line.match(/^property\s+(\S+)\s+(\S+)$/);
    if (!property || property[1] === "list") {
      throw new Error("PLY vertex list properties are unsupported");
    }
    const reader = TYPE_READERS[property[1]];
    if (!reader) throw new Error(`Unsupported PLY property type: ${property[1]}`);
    properties.push({ name: property[2], ...reader });
  }

  if (!Number.isInteger(vertexCount)) throw new Error("PLY vertex element is missing");
  for (const name of ["x", "y", "z", "red", "green", "blue"]) {
    if (!properties.some((property) => property.name === name)) {
      throw new Error(`PLY vertex property is missing: ${name}`);
    }
  }

  return { dataOffset: newline + 1, vertexCount, properties };
}

export function parseBinaryPly(buffer) {
  const { dataOffset, vertexCount, properties } = parseHeader(buffer);
  const stride = properties.reduce((total, property) => total + property.size, 0);
  if (buffer.byteLength < dataOffset + vertexCount * stride) {
    throw new Error("PLY vertex data is truncated");
  }

  const view = new DataView(buffer);
  const positions = new Float32Array(vertexCount * 3);
  const colors = new Float32Array(vertexCount * 3);

  for (let index = 0; index < vertexCount; index += 1) {
    let offset = dataOffset + index * stride;
    const values = {};

    for (const property of properties) {
      values[property.name] = property.read(view, offset);
      offset += property.size;
    }

    positions.set([values.x, values.y, values.z], index * 3);
    colors.set([values.red / 255, values.green / 255, values.blue / 255], index * 3);
  }

  return { vertexCount, positions, colors };
}
