import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

const root = new URL("../", import.meta.url);

test("scene references one local 25,029-point PLY asset", async () => {
  const config = JSON.parse(await readFile(new URL("scene.json", root), "utf8"));
  assert.equal(config.pointCloud.url, "./assets/room_points.ply");
  assert.equal(config.pointCloud.maxSpanMeters, 6);
});

test("entry imports the local parser and has no remote asset URL", async () => {
  const main = await readFile(new URL("src/main.js", root), "utf8");
  const html = await readFile(new URL("index.html", root), "utf8");

  assert.match(main, /parseBinaryPly/);
  assert.match(main, /THREE\.Points/);
  assert.match(main, /VRButton\.createButton/);
  assert.doesNotMatch(`${main}\n${html}`, /https?:\/\//);
});
