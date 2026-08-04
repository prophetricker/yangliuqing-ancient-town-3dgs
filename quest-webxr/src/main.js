import * as THREE from "three";
import { VRButton } from "../vendor/VRButton.js";
import { parseBinaryPly } from "./ply.js";

const CONFIG_URL = "./scene.json";
const statusElement = document.querySelector("#status");

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x101418);

const camera = new THREE.PerspectiveCamera(68, window.innerWidth / window.innerHeight, 0.05, 100);
camera.position.set(0, 1.6, -0.7);
camera.rotation.order = "YXZ";

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: "high-performance" });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.xr.enabled = true;
renderer.xr.setReferenceSpaceType("local-floor");
document.querySelector("#app").appendChild(renderer.domElement);
document.querySelector("#app").appendChild(VRButton.createButton(renderer));

const diagnostics = {
  scene,
  camera,
  renderer,
  loaded: false,
  model: null,
  pointCount: 0,
  scale: null,
};
window.__ROOM_VR__ = diagnostics;

scene.add(new THREE.HemisphereLight(0xffead6, 0x29313c, 1.7));
scene.add(new THREE.AmbientLight(0xffffff, 0.35));

function setStatus(message, state = "loading") {
  statusElement.textContent = message;
  statusElement.dataset.state = state;
}

let yaw = 0;
let pitch = 0;
let dragging = false;
let pointerX = 0;
let pointerY = 0;

function updateDesktopView() {
  camera.rotation.set(pitch, yaw, 0);
}

renderer.domElement.addEventListener("pointerdown", (event) => {
  dragging = true;
  pointerX = event.clientX;
  pointerY = event.clientY;
  renderer.domElement.setPointerCapture(event.pointerId);
});

renderer.domElement.addEventListener("pointermove", (event) => {
  if (!dragging || renderer.xr.isPresenting) return;
  yaw -= (event.clientX - pointerX) * 0.004;
  pitch -= (event.clientY - pointerY) * 0.004;
  pitch = THREE.MathUtils.clamp(pitch, -Math.PI * 0.47, Math.PI * 0.47);
  pointerX = event.clientX;
  pointerY = event.clientY;
  updateDesktopView();
});

renderer.domElement.addEventListener("pointerup", (event) => {
  dragging = false;
  renderer.domElement.releasePointerCapture(event.pointerId);
});

function buildPointCloud(parsed, config) {
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.BufferAttribute(parsed.positions, 3));
  geometry.setAttribute("color", new THREE.BufferAttribute(parsed.colors, 3));
  geometry.computeBoundingBox();

  const bounds = geometry.boundingBox;
  const center = bounds.getCenter(new THREE.Vector3());
  const size = bounds.getSize(new THREE.Vector3());
  const maxSpan = Math.max(size.x, size.y, size.z);
  if (!Number.isFinite(maxSpan) || maxSpan <= 0) {
    throw new Error("点云范围无效");
  }

  const scale = config.maxSpanMeters / maxSpan;
  const centerAt = new THREE.Vector3().fromArray(config.centerAt);
  const cloud = new THREE.Points(
    geometry,
    new THREE.PointsMaterial({
      size: config.pointSize,
      sizeAttenuation: true,
      vertexColors: true,
    }),
  );
  cloud.scale.setScalar(scale);
  cloud.position.copy(centerAt).addScaledVector(center, -scale);
  cloud.rotation.fromArray(config.rotation);
  cloud.frustumCulled = false;

  return { cloud, scale };
}

async function loadScene() {
  const configResponse = await fetch(CONFIG_URL);
  if (!configResponse.ok) throw new Error(`scene.json HTTP ${configResponse.status}`);
  const config = await configResponse.json();
  const point = config.points?.[config.defaultPoint];
  if (!point) throw new Error("scene.json does not define the default observation point");

  const assetResponse = await fetch(config.pointCloud.url);
  if (!assetResponse.ok) throw new Error(`PLY HTTP ${assetResponse.status}`);
  const parsed = parseBinaryPly(await assetResponse.arrayBuffer());
  const { cloud, scale } = buildPointCloud(parsed, config.pointCloud);

  camera.position.fromArray(point.position);
  const target = new THREE.Vector3().fromArray(point.target);
  const direction = target.sub(camera.position).normalize();
  yaw = Math.atan2(-direction.x, -direction.z);
  pitch = Math.asin(direction.y);
  updateDesktopView();
  scene.add(cloud);
  diagnostics.loaded = true;
  diagnostics.model = cloud;
  diagnostics.pointCount = parsed.vertexCount;
  diagnostics.scale = scale;
}

window.addEventListener("resize", () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

renderer.setAnimationLoop(() => renderer.render(scene, camera));

loadScene()
  .then(() => {
    setStatus(`点云已加载：${diagnostics.pointCount} 点`, "ready");
  })
  .catch((error) => {
    console.error(error);
    setStatus(`场景加载失败：${error.message}`, "error");
  });
