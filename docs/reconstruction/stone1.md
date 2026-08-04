# Stone 1 Gaussian Splatting Record

## Input

- Capture: `石雕1DSC_1084.MOV` (kept outside Git)
- Sampling: 4 fps
- Frames: 108
- COLMAP registration: 108/108 images
- Sparse points: 109,794
- Mean reprojection error: 1.293 px

## Brush results

| Iteration | PSNR | SSIM | Export size | Decision |
| ---: | ---: | ---: | ---: | --- |
| 1000 | 25.431 | 0.804 | 55.2 MB | usable |
| 1500 | 25.630 | 0.809 | not retained | usable |
| 2000 | 25.774 | 0.814 | 89.6 MB | selected |
| 2500 | 25.610 | 0.815 | not retained | close |
| 3000 | 25.350 | 0.806 | 109.7 MB | slight over-training |

The selected model contains 379,822 Gaussians and uses Brush's binary
little-endian PLY format with SH degree 3.

## Interpretation

The model is stable enough for a desktop free-view feasibility check near the
captured trajectory. It is not a watertight mesh and has no reliable unseen
back side. Because the subject is a shallow stone relief, the available
parallax is limited. The source video remains the sharper representation when
the camera follows the original path.

## Reproduction outline

1. Extract a regular frame sequence from the source video.
2. Run `scripts/reconstruct_video_sfm.py` to obtain COLMAP poses and a sparse
   colored PLY.
3. Train with Brush using the COLMAP dataset.
4. Export the checkpoint and inspect it in the Brush web viewer.

Keep the complete frame sequence, COLMAP database, and Brush checkpoints in a
local or separately managed artifact store rather than the source repository.
