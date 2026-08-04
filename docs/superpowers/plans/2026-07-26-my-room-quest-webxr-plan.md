# 我的房间 Quest 3S WebXR Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将同一观察点拍摄的 21 张房间照片转化为一个可在 Quest 3S 中以双眼立体方式查看的中心固定简化 3D 场景。

**Architecture:** 本地脚本整理照片并生成轻量纹理，Blender 复用现有房间几何并导出 GLB，静态 WebXR 页面用 Three.js 加载 GLB、设置中心相机并进入 Quest Browser 的沉浸式 VR。首版不提供虚拟移动，只保留头显的位置和视角跟踪。

**Tech Stack:** Blender 4.5.11 Python API, Three.js 0.180.0, GLTFLoader, VRButton, Python `http.server`, Android platform-tools `adb`.

---

## 文件边界

- Create: `scripts/prepare_my_room_assets.py` - 从原始照片生成 ASCII 文件名的低分辨率派生图和 manifest，不修改原图。
- Modify: `scripts/build_my_room_scene.py` - 保留现有房间几何，接入派生纹理/照片配色，设置移动端材质，并导出 GLB。
- Create: `assets/room_photos/manifest.json` - 记录 21 张原图、派生图和照片在房间各方向的用途。
- Create: `assets/room_photos/derived/` - 仅保存用于 Blender 的压缩纹理副本。
- Create: `assets/scene/my_room_quest.glb` - Blender 导出的运行时模型。
- Create: `quest-webxr/index.html` - 静态 WebXR 页面入口和本地 import map。
- Create: `quest-webxr/src/main.js` - Three.js 场景、GLB 加载、中心相机、VR 会话和状态处理。
- Create: `quest-webxr/src/styles.css` - 桌面调试页面的最小布局和状态样式。
- Create: `quest-webxr/scene.json` - 初始中心观察点配置，为后续离散观察点保留数据格式。
- Create: `quest-webxr/vendor/three.module.js` - 固定版本的 Three.js 本地副本。
- Create: `quest-webxr/vendor/three.core.js` - Three.js 0.180.0 的核心模块依赖。
- Create: `quest-webxr/vendor/GLTFLoader.js` - 固定版本的 GLTFLoader 本地副本。
- Create: `quest-webxr/vendor/VRButton.js` - 固定版本的 VRButton 本地副本。
- Create: `quest-webxr/utils/BufferGeometryUtils.js` - GLTFLoader 使用的本地辅助模块。
- Create: `scripts/fetch_webxr_vendor.ps1` - 下载并验证上述固定版本依赖。
- Create: `scripts/serve_quest_webxr.ps1` - 启动本地静态服务并输出访问地址。
- Create: `scripts/connect_quest_webxr.ps1` - 检查 ADB、建立端口转发并打开 Quest Browser 地址。
- Create: `tests/test_room_webxr_assets.py` - 检查 manifest、GLB、WebXR 页面和观察点配置的离线资源测试。

### Task 1: 写照片资产整理的失败测试

**Files:**
- Create: `tests/test_room_webxr_assets.py`

- [ ] **Step 1: 创建测试骨架，先断言目标 manifest 和派生目录存在**

```python
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RoomWebXRAssetsTest(unittest.TestCase):
    def test_room_manifest_has_all_source_photos(self):
        manifest_path = ROOT / "assets" / "room_photos" / "manifest.json"
        self.assertTrue(manifest_path.exists())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_count"], 21)
        self.assertEqual(len(manifest["photos"]), 21)
        self.assertTrue(all(item["source"] for item in manifest["photos"]))

    def test_scene_and_webxr_files_are_present(self):
        self.assertTrue((ROOT / "assets" / "scene" / "my_room_quest.glb").exists())
        self.assertTrue((ROOT / "quest-webxr" / "index.html").exists())
        self.assertTrue((ROOT / "quest-webxr" / "src" / "main.js").exists())


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试确认它因尚未生成资源而失败**

Run: `python -m unittest tests.test_room_webxr_assets -v`

Expected: FAIL with a missing `manifest.json` or GLB assertion.

### Task 2: 生成本地照片派生资源

**Files:**
- Create: `scripts/prepare_my_room_assets.py`
- Create: `assets/room_photos/manifest.json`
- Create: `assets/room_photos/derived/room_*.jpg`

- [ ] **Step 1: 编写资产脚本，固定排序并复制/缩放照片**

脚本必须从 `ROOT / "我的房间"` 读取 21 张 JPEG，按文件名排序，使用 `room_01.jpg` 到 `room_21.jpg` 的 ASCII 名称保存派生图。每张派生图最长边限制为 1536 像素，JPEG 质量设为 82；原图不覆盖。脚本同时将方向用途写入 manifest：前 8 张用于家具/墙面参考，后续图片用于天花板、空墙和补充观察。

`manifest.json` 至少包含以下结构：

```json
{
  "source_count": 21,
  "derived_max_edge": 1536,
  "photos": [
    {
      "id": "room_01",
      "source": "我的房间/微信图片_20260722021926_491_27.jpg",
      "derived": "assets/room_photos/derived/room_01.jpg",
      "role": "door_wardrobe"
    }
  ]
}
```

- [ ] **Step 2: 运行资产脚本并检查清单**

Run: `python scripts/prepare_my_room_assets.py`

Expected: 输出 21 个派生 JPEG；`manifest.json` 的 `source_count` 为 `21`，没有重复 `id`，没有派生文件超过 1536 像素长边。

### Task 3: 写 Blender GLB 导出的失败测试和最小导出逻辑

**Files:**
- Modify: `scripts/build_my_room_scene.py`
- Create: `assets/scene/my_room_quest.glb`

- [ ] **Step 1: 扩展测试，检查 GLB 文件头和观察点配置**

将 `tests/test_room_webxr_assets.py` 增加：

```python
    def test_glb_is_a_nonempty_binary_gltf(self):
        glb = ROOT / "assets" / "scene" / "my_room_quest.glb"
        self.assertGreater(glb.stat().st_size, 10000)
        self.assertEqual(glb.read_bytes()[:4], b"glTF")
```

- [ ] **Step 2: 运行新增测试确认 GLB 检查失败**

Run: `python -m unittest tests.test_room_webxr_assets.RoomWebXRAssetsTest.test_glb_is_a_nonempty_binary_gltf -v`

Expected: FAIL because `my_room_quest.glb` has not been exported.

- [ ] **Step 3: 在 Blender 脚本中接入派生纹理和移动端材质**

修改 `setup_scene()`：

1. 在创建材质前读取 `assets/room_photos/manifest.json`，只加载 `derived` 资源。
2. 对床头背景、木地板、窗帘和书桌分别建立带 `ShaderNodeTexImage` 的低分辨率材质；没有可靠投影位置的表面继续使用现有纯色材质。
3. 对所有 Principled 材质关闭不必要的金属/高光效果，保证 GLB 在 WebGL 中使用基础色和纹理即可显示。
4. 将中心相机保留在现有房间中心附近，记录为 WebXR 的默认观察点，但导出运行时不依赖 Blender 相机或灯光。

- [ ] **Step 4: 添加 GLB 导出调用**

在 `bpy.ops.wm.save_as_mainfile(...)` 和预览渲染后增加：

```python
bpy.ops.export_scene.gltf(
    filepath=str(SCENE_DIR / "my_room_quest.glb"),
    export_format="GLB",
    export_apply=True,
    export_cameras=False,
    export_lights=False,
)
```

- [ ] **Step 5: 运行 Blender 构建并验证输出**

Run:

```powershell
$blender = "D:\MyProject\tools\blender\blender-4.5.11-full\blender-4.5.11-windows-x64\blender.exe"
& $blender --background --python scripts/build_my_room_scene.py
```

Expected: exit code `0`；生成 `assets/scene/my_room_quest.glb` 和更新后的 `media/preview/my_room_vr_panorama.png`；GLB 文件头为 `glTF`。

### Task 4: 获取本地 Three.js WebXR 运行依赖

**Files:**
- Create: `scripts/fetch_webxr_vendor.ps1`
- Create: `quest-webxr/vendor/three.module.js`
- Create: `quest-webxr/vendor/GLTFLoader.js`
- Create: `quest-webxr/vendor/VRButton.js`

- [ ] **Step 1: 写固定版本下载脚本**

脚本固定版本 `0.180.0`，从 unpkg 下载以下 URL，并在保存后检查文件长度大于 1000 字节：

```powershell
$base = "https://unpkg.com/three@0.180.0"
Invoke-WebRequest "$base/build/three.module.js" -OutFile "quest-webxr/vendor/three.module.js"
Invoke-WebRequest "$base/examples/jsm/loaders/GLTFLoader.js" -OutFile "quest-webxr/vendor/GLTFLoader.js"
Invoke-WebRequest "$base/examples/jsm/webxr/VRButton.js" -OutFile "quest-webxr/vendor/VRButton.js"
```

GLTFLoader 和 VRButton 使用 `three` bare import，页面 import map 必须将 `three` 指向 `./vendor/three.module.js`。

- [ ] **Step 2: 运行下载脚本**

Run: `powershell -ExecutionPolicy Bypass -File scripts/fetch_webxr_vendor.ps1`

Expected: 三个本地模块存在；后续运行不再请求 CDN。

### Task 5: 写 WebXR 页面与中心观察点

**Files:**
- Create: `quest-webxr/index.html`
- Create: `quest-webxr/src/main.js`
- Create: `quest-webxr/src/styles.css`
- Create: `quest-webxr/scene.json`

- [ ] **Step 1: 写页面入口和本地资源路径**

`index.html` 必须包含 import map、`#app` 容器、`<script type="module" src="./src/main.js"></script>` 和用于显示加载/错误状态的元素；GLB 使用 `../assets/scene/my_room_quest.glb`，不引用原始照片目录。

- [ ] **Step 2: 写观察点配置**

`scene.json` 使用明确的可扩展格式。Blender 的 Z-up 坐标导出为 glTF 的 Y-up 坐标后，中心观察点位于床头板前方的自由区域：

```json
{
  "defaultPoint": "center",
  "points": {
    "center": { "position": [0, 1.6, -0.7], "target": [0, 1.6, -2] }
  }
}
```

- [ ] **Step 3: 实现 Three.js 场景加载**

`main.js` 必须：

1. 创建 `THREE.Scene`、`PerspectiveCamera` 和 `WebGLRenderer({ antialias: true })`。
2. 设置 `renderer.xr.enabled = true`、`renderer.outputColorSpace = THREE.SRGBColorSpace`，添加 `VRButton.createButton(renderer)`。
3. 加载 `scene.json` 后读取中心观察点，设置相机位置；不注册 teleport、控制器移动或键盘位移。
4. 使用 `GLTFLoader` 加载 GLB，遍历网格启用 `frustumCulled`，将模型加入场景。
5. 添加低成本 HemisphereLight 和 AmbientLight，不依赖 GLB 内的 Blender 灯光。
6. 在加载完成、加载失败和 WebXR 不可用时分别更新状态文本；渲染循环只调用 `renderer.setAnimationLoop(render)`。

- [ ] **Step 4: 运行本地服务并手工检查桌面页面**

Run: `powershell -ExecutionPolicy Bypass -File scripts/serve_quest_webxr.ps1`

Expected: 页面在 `http://127.0.0.1:4173` 可打开，模型加载完成，鼠标环视可看到房间，不出现控制台资源 404。

### Task 6: 添加本地服务和 Quest 连接脚本

**Files:**
- Create: `scripts/serve_quest_webxr.ps1`
- Create: `scripts/connect_quest_webxr.ps1`

- [ ] **Step 1: 实现静态服务脚本**

`serve_quest_webxr.ps1` 使用 Python 标准库启动 `http.server`，工作目录为项目根目录，监听 `4173`，输出：

```text
Quest WebXR: http://127.0.0.1:4173/quest-webxr/
```

- [ ] **Step 2: 实现 Quest 连接脚本**

脚本使用 `D:\MyProject\tools\android-platform-tools\current\platform-tools\adb.exe`，先运行 `adb devices`，只接受状态为 `device` 的连接，再执行：

```powershell
& $adb reverse tcp:4173 tcp:4173
& $adb shell am start -a android.intent.action.VIEW -d "http://localhost:4173/quest-webxr/"
```

未检测到授权设备时退出码为 `2`，并提示在头显中接受 USB debugging；不删除或修改设备文件。

- [ ] **Step 3: 运行连接脚本做无设备回归**

Run: `powershell -ExecutionPolicy Bypass -File scripts/connect_quest_webxr.ps1`

Expected on the current machine: clearly reports no authorized Quest and exits `2`; when a Quest is connected later, establishes reverse port and opens the URL.

### Task 7: 完成离线资源测试和浏览器验证

**Files:**
- Modify: `tests/test_room_webxr_assets.py`

- [ ] **Step 1: 增加页面和配置断言**

测试必须检查：`index.html` 包含 `importmap`、`VRButton.js` 和 `my_room_quest.glb`；`scene.json` 的 `defaultPoint` 为 `center`；原始照片目录没有被复制到 `quest-webxr`。

- [ ] **Step 2: 运行完整单元测试**

Run: `python -m unittest discover -s tests -v`

Expected: all asset and scene contract tests PASS.

- [ ] **Step 3: 用 Playwright 做桌面截图和画布非空检查**

在本地服务运行时打开 `http://127.0.0.1:4173/quest-webxr/`，等待 GLB 加载状态，再截图桌面视口；检查 WebGL canvas 的宽高大于 0、页面无 404、场景对象可见。保存截图到 `media/preview/my_room_webxr_desktop.png`。

- [ ] **Step 4: 用 Blender 预览和浏览器截图共同确认空间关系**

确认门/衣柜、床头、窗/书桌和挂衣架与照片方向一致；若纹理拉伸严重，按设计回退到采样纯色材质，不扩大模型范围。

### Task 8: Quest 3S 真机验收与交付说明

**Files:**
- Create: `deliverables/my_room_quest_webxr.md`
- Create: `media/preview/my_room_webxr_quest.png` (when a device is available)

- [ ] **Step 1: 在 Quest 中进入 VR**

连接并授权设备后运行 `scripts/connect_quest_webxr.ps1`，在 Quest Browser 中进入 VR，确认双眼画面、中心观察点和轻微探身视差。

- [ ] **Step 2: 记录设备与验收结果**

将设备型号、是否成功进入沉浸式会话、近远物体视差、运行 10 分钟稳定性写入 `deliverables/my_room_quest_webxr.md`；若设备未连接，明确记录“桌面验证完成，真机待连接”，不宣称已通过真机验收。

- [ ] **Step 3: 运行最终回归**

Run: `python -m unittest discover -s tests -v`

Expected: all tests PASS；GLB、WebXR 页面和本地脚本均可从工作区重建。

## 自审清单

- [x] 21 张照片的本地处理和 413 规避有明确任务。
- [x] 简化 3D 几何、GLB 导出和 WebXR 立体渲染均有任务。
- [x] 首版固定中心观察点，没有把虚拟移动偷偷加入范围。
- [x] 未来离散观察点由 `scene.json` 的 points 格式预留。
- [x] 桌面检查、真机检查、无设备回退和性能回退均有验收步骤。
- [x] 所有步骤均已具体化，没有未定义的后续步骤。
