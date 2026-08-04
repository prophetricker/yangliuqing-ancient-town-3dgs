# 杨柳青古镇三维重建

Yangliuqing Ancient Town 3D Gaussian Splatting

This repository records a feasibility project for reconstructing selected
Yangliuqing Ancient Town scenes from handheld video and viewing the result on
the desktop and, later, Quest 3S/WebXR.

## What is verified

- `石雕1DSC_1084.MOV` was sampled at 4 fps into 108 frames.
- COLMAP registered all 108 frames and produced 109,794 sparse points.
- Brush 3DGS training produced a usable 2000-step model:
  - 379,822 Gaussians
  - PSNR 25.774
  - SSIM 0.814
- The selected model is available as
  `assets/stone1_gaussian/exports/stone1_2000.ply` (Git LFS).

The model is a view-synthesis result, not a watertight mesh. It is strongest
near the captured camera path. The source video will normally look sharper
than a novel view rendered from the splat.

## Quick preview

1. Open the [Brush web viewer](https://arthurbrussee.github.io/brush-demo) in
   Chrome or Edge.
2. Load `assets/stone1_gaussian/exports/stone1_2000.ply`.
3. Move only a small distance away from the training views and inspect the
   silhouette, holes, and background for stability.

The repository also contains a small Three.js/WebXR point-cloud page under
`quest-webxr/`. That page is a separate feasibility prototype for ordinary
colored points; it does **not** yet render Brush Gaussian splats correctly.
The private room point-cloud asset is intentionally omitted from Git. To run
that page locally, place a compatible binary PLY at
`quest-webxr/assets/room_points.ply`.

## Re-running the pipeline

The main reusable pieces are:

- `scripts/reconstruct_video_sfm.py`: video-frame COLMAP/pycolmap sparse
  reconstruction.
- `docs/site-capture-guide.md`: capture coverage and redundancy guidance.
- `quest-webxr/`: local desktop/WebXR point-cloud test page.
- `docs/reconstruction/stone1.md`: the first 3DGS experiment record.

The Brush executable and CUDA/runtime dependencies are intentionally not
vendored. Keep raw videos, extracted frames, COLMAP databases, and training
checkpoints outside Git; see `.gitignore`.

## Local WebXR point-cloud page

```powershell
powershell -ExecutionPolicy Bypass -File scripts/serve_quest_webxr.ps1
```

Then open `http://127.0.0.1:4173/quest-webxr/` on the computer. Quest access
also requires USB debugging authorization and `scripts/connect_quest_webxr.ps1`.

## Repository layout

```text
docs/          capture rules, design notes, and experiment records
scripts/       reconstruction and local serving helpers
quest-webxr/   Three.js/WebXR feasibility page
deliverables/  lightweight storyboards and public-facing notes
media/preview/ selected lightweight reference images
assets/        only explicitly selected demo assets
```

## Data and licensing

Raw field captures and personal-room images stay local and are ignored by
Git. Public reference-image attribution is retained where applicable in
`deliverables/sources.csv`. Add permissions and provenance before publishing
new site captures or identifiable people/signage.

## Roadmap

- Process courtyard captures as separate scene datasets.
- Add a real Gaussian Splat renderer to the WebXR page and benchmark it on
  Quest 3S.
- Record camera coverage, failure regions, and model quality per scene.
