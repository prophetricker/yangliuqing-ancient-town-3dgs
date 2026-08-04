# 杨柳青古镇 VR 预演

## 当前文件

- `yangliuqing_archway_before.png`: 御河故里牌坊数字修复前全景状态，1024x512。
- `yangliuqing_archway_after.png`: 御河故里牌坊数字修复后全景状态，1024x512。
- `yangliuqing_archway_60s_preview.mp4`: 御河故里牌坊 60 秒 Quest 3S 预演视频，2:1、24fps、H.264。
- `yangliuqing_archway_60s_360.mp4`: 同一视频的球形视频元数据版本，优先在 Quest 3S 中测试。
- `yangliuqing_archway_backdrop.png`: 由已记录来源的杨柳青夜景照片合成的环境参考底图，不代表现场 360 实拍。

- `shijia_gate_before.png`: 修复前全景状态，1024x512。
- `shijia_gate_after.png`: 数字复原后全景状态，1024x512。
- `yangliuqing_shijia_gate_60s_preview.mp4`: 60 秒、2:1、24fps、H.264 全景预演，可作为 Quest 3S 的低分辨率测试文件。
- `yangliuqing_shijia_gate_60s_360.mp4`: 同一视频的球形视频元数据版本，优先在 Quest 3S 中测试。
- `transition_frame.png`, `yangliuqing_title_frame.png`, `yangliuqing_restored_frame.png`: 从视频抽出的检查帧。

## 生成方式

新主版本场景文件为 `../../assets/scene/yangliuqing_archway_base.blend`，由 `../../scripts/build_yangliuqing_archway.py` 生成；视频由 `../../scripts/make_yangliuqing_archway_video.py` 合成。环境底图来自已记录来源的公开照片拼接，属于数字复原演示。

场景文件位于 `../../assets/scene/shijia_gate_base.blend`，脚本位于 `../../scripts/`。最终版本需要在 Quest 3S 上测试后再决定是否提高到 3840x1920；当前预演主要用于验证构图、字幕和播放链路。带 `360` 后缀的文件包含 `SV3D/EQUI` 球形视频元数据，但四周环境仍是程序化预演，真实场景需要现场全景素材。

## 说明

场景是基于线上参考资料制作的局部数字复原演示，不代表实际文物修缮结论。来源和许可证记录在 `../../assets/references/sources.csv`。
