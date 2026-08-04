# 我的房间 Quest 3S WebXR 验证

## 当前交付

- Blender 源场景：`assets/scene/my_room_vr_scene.blend`
- Quest 运行模型：`assets/scene/my_room_quest.glb`
- WebXR 页面：`quest-webxr/index.html`
- 中心观察点配置：`quest-webxr/scene.json`
- 本地静态服务：`scripts/serve_quest_webxr.ps1`
- Quest 连接脚本：`scripts/connect_quest_webxr.ps1`
- 照片派生脚本：`scripts/prepare_my_room_assets.py`

## 照片边界

原始 21 张照片保留在 `我的房间/`，只在本机参与处理。WebXR 仅加载 GLB 内嵌的 5 张低分辨率派生纹理，不上传原图，也不在运行时请求原图目录。

## 已完成验证

- 资产清单包含 21 张源照片和 21 张派生图。
- GLB 文件头为 `glTF`，大小约 1.35 MB，包含 103 个网格、24 个材质和 5 张图片纹理。
- Python 离线资源测试：5 项通过。
- 桌面浏览器加载场景成功，控制台 0 错误、0 警告。
- 桌面截图：`media/preview/my_room_webxr_desktop.png`
- 侧向视角截图：`media/preview/my_room_webxr_desktop_side.png`
- 移动尺寸截图：`media/preview/my_room_webxr_mobile.png`
- 桌面截图像素有明显场景变化，非空白画布。

## Quest 真机步骤

1. 启动服务：`powershell -ExecutionPolicy Bypass -File scripts/serve_quest_webxr.ps1`
2. 连接并授权头显 USB debugging。
3. 运行：`powershell -ExecutionPolicy Bypass -File scripts/connect_quest_webxr.ps1`
4. 在 Quest Browser 中选择进入 VR，观察中心房间并轻微探身检查视差。

当前记录：截至 2026-07-26，ADB 未检测到授权 Quest 设备，因此尚未声称通过真机验收。连接设备后应补充设备型号、沉浸式会话结果和 10 分钟稳定性记录。
