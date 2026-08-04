# 杨柳青 Quest 3S VR 展示 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在一周内制作石家大院局部数字复原的 45--60 秒 360 度视频和 Quest 3S 极简交互展示。

**Architecture:** 线上授权参考图进入 Blender 的局部程序化建筑场景，场景维护“修复前”和“数字修复后”两种状态。Blender 负责视觉预演和全景视频，Quest 端使用 Unity/OpenXR；若明天仍没有可用 Unity Android 工具链，则用同一套素材生成离线 WebXR 展示作为交互兜底，视频仍是主成果。

**Tech Stack:** Blender 4.5.11 LTS, FFmpeg 1011, Unity/OpenXR 或 WebXR, Meta Quest 3S。

---

### Task 1: 固化参考素材与来源

**Files:**
- Existing: `assets/references/sources.csv`
- Existing: `assets/references/wikimedia/shijia-yard-exterior.jpg`
- Existing: `assets/references/wikimedia/shijia-yard-exterior-1.jpg`

- [x] 确认两张外观参考图可读取，记录作者、许可证和原始链接。
- [ ] 继续以相同来源规则补充一张墙面或室内细节图；下载失败时保留 API 来源记录，不把缺失素材冒充实拍。

### Task 2: 生成石家大院局部 Blender 场景

**Files:**
- Create: `scripts/build_shijia_gate.py`
- Create: `assets/scene/shijia_gate_base.blend`

- [x] 编写 Blender 后台脚本，创建灰砖墙、门洞、红色木门、屋檐、石雕门楣、灯笼和两只石狮的简化几何。
- [x] 为同一几何创建 `BEFORE` 和 `RESTORED` 两个材质集合：前者使用灰尘、裂缝和褪色彩绘，后者使用干净砖面、完整彩绘和暖色灯光。
- [x] 设置固定观察点和 360 度全景相机，并用独立状态渲染保证后台稳定。
- [x] 运行：`D:\MyProject\tools\blender\blender-4.5.11-full\blender-4.5.11-windows-x64\blender.exe --background --python scripts/build_shijia_gate.py`。
- [x] 验证：命令退出码为 0，输出 `.blend` 存在，且包含 `BeforeState`、`RestoredState`、门楼、石狮和全景相机对象。

### Task 3: 生成视频预演与媒体文件

**Files:**
- Create: `media/preview/shijia_gate_preview.mp4`
- Create: `media/preview/shijia_gate_preview_equirectangular.png`
- Create: `docs/storyboard/shijia_gate_storyboard.md`

- [x] 渲染 1024x512 的低分辨率全景预演，确认门楼位于观看方向中心。
- [x] 生成 24fps、60 秒的前后状态展示视频，加入标题、破损标签、修复状态和免责声明。
- [x] 使用完整 FFmpeg 转码为 Quest 3S 可读取的 H.264 MP4，并用 `ffmpeg -i` 验证时长、分辨率和视频流。
- [x] storyboard 记录每个时间段的画面、字幕和声音，不添加快速移动镜头。

### Task 4: Quest 3S 交互展示

**Files:**
- Create: `quest-app/` Unity/OpenXR project, or `quest-webxr/` if Android 工具链不可用
- Create: `media/final/yangliuqing_shijia_gate.mp4`

- [ ] 明天 USB 接入后先确认 `adb devices` 和开发者模式；记录设备型号、Android 版本和可用刷新率。
- [ ] Unity 路线：导入优化后的局部模型，加入启动场景、前后状态切换按钮、2--3 个信息点和视频备用入口。
- [ ] WebXR 路线：复用同一模型和状态切换，提供离线静态资源和 Quest 浏览器入口；视频文件保持可直接播放。
- [ ] 在真机上验证启动、状态切换、视频入口、离线运行和连续 10 分钟稳定性。

### Task 5: 交付检查

**Files:**
- Create: `deliverables/README.md`
- Create: `deliverables/sources.csv`
- Create: `deliverables/screenshots/`
- Create: `deliverables/recording/`

- [ ] 复制最终 MP4、APK 或 WebXR 静态包、截图、录屏和来源清单。
- [ ] 写一页现场操作说明：启动、进入视频、切换修复状态、返回和故障兜底。
- [ ] 用清单逐项确认视频 45--60 秒、应用离线可运行、来源完整、数字复原免责声明存在。
