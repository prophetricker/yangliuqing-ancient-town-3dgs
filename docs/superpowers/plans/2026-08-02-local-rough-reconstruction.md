# Local Rough Reconstruction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Convert the supplied room video into a locally generated, inspectable sparse `.ply` point cloud without uploading the source video.

**Architecture:** Use the shared FFmpeg tool to create a small, overlap-preserving frame set. Use an available local structure-from-motion path to estimate camera poses and triangulate a sparse cloud; if the full reconstruction dependency is unavailable, stop at the last verified artifact rather than fabricating geometry. Preview the resulting PLY on the computer before considering Quest packaging.

**Tech Stack:** PowerShell, FFmpeg 8.1, Python 3.11/OpenCV, COLMAP or an equivalent local SfM tool when available, PLY point-cloud output.

---

### Task 1: Prepare Local Inputs

**Files:**
- Input: `58bda32786140251c5d36e2354093e0a.mp4`
- Create: `assets/video_reconstruction/frames/`
- Create: `assets/video_reconstruction/manifest.json`

- [ ] Extract 2-5 frames per second at a bounded working resolution, preserving the original video and recording frame count, duration, and dimensions in a manifest.
- [ ] Confirm the frame set is readable and has enough consecutive overlap before invoking SfM.

### Task 2: Generate Sparse Geometry

**Files:**
- Create: `assets/video_reconstruction/sparse/`
- Create: `assets/video_reconstruction/sparse/points3D.ply`

- [ ] Run a local feature/pose pipeline against the extracted frames.
- [ ] Export only successfully triangulated points with RGB colors to PLY; report the registered-frame and point counts.
- [ ] Preserve the pipeline log so failures are diagnosable without re-uploading the video.

### Task 3: Preview and Validate

**Files:**
- Create: `assets/video_reconstruction/preview/`

- [ ] Open or convert the PLY with an available local viewer and verify that it contains room structure rather than an empty or degenerate cloud.
- [ ] Check the output size and point count against Quest constraints, while treating this first result as a visual feasibility test rather than a deployable asset.
- [ ] Summarize quality limits caused by the source video and list the next capture improvements.
