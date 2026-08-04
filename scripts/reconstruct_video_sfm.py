"""Run a small local COLMAP-style SfM reconstruction with pycolmap.

The script intentionally targets a sparse feasibility preview. It uses
sequential matching for video frames, exports a colored PLY, and writes a
compact JSON summary so the result can be judged without opening the database.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--overlap", type=int, default=8)
    parser.add_argument("--camera-model", default="SIMPLE_RADIAL")
    parser.add_argument("--focal-px", type=float)
    parser.add_argument("--max-features", type=int, default=10000)
    parser.add_argument("--peak-threshold", type=float, default=0.003)
    return parser.parse_args()


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


def main() -> int:
    args = parse_args()
    frames = args.frames.resolve()
    work = args.work.resolve()
    image_names = sorted(p.name for p in frames.glob("*.jpg"))
    if len(image_names) < 8:
        raise RuntimeError(f"Need at least 8 frames, found {len(image_names)} in {frames}")

    work.mkdir(parents=True, exist_ok=True)
    database = work / "database.db"
    sparse = work / "sparse"
    sparse.mkdir(parents=True, exist_ok=True)
    output_ply = work / "points3D.ply"
    summary_path = work / "summary.json"
    log_path = work / "pipeline.log"

    # A stale database is not useful because pycolmap appends to it.
    if database.exists():
        database.unlink()
    if sparse.exists():
        for child in sparse.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    if output_ply.exists():
        output_ply.unlink()

    import pycolmap

    started = time.time()
    log_lines: list[str] = []

    def log(message: str) -> None:
        elapsed = time.time() - started
        line = f"[{elapsed:8.1f}s] {message}"
        print(line, flush=True)
        log_lines.append(line)
        log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    log(f"frames={len(image_names)} overlap={args.overlap} camera_model={args.camera_model}")
    log("extracting SIFT features")
    extraction = pycolmap.SiftExtractionOptions()
    extraction.max_num_features = args.max_features
    extraction.max_image_size = 1600
    extraction.peak_threshold = args.peak_threshold
    extraction.darkness_adaptivity = True
    reader = pycolmap.ImageReaderOptions()
    if args.focal_px is not None:
        reader.camera_params = f"{args.focal_px},360,640,0"
    pycolmap.extract_features(
        str(database),
        str(frames),
        image_names,
        camera_mode=pycolmap.CameraMode.SINGLE,
        camera_model=args.camera_model,
        reader_options=reader,
        sift_options=extraction,
        device=pycolmap.Device.cpu,
    )

    log("matching sequential frame neighborhoods")
    matching = pycolmap.SiftMatchingOptions()
    matching.num_threads = 0
    matching.guided_matching = True
    sequential = pycolmap.SequentialMatchingOptions()
    sequential.overlap = args.overlap
    sequential.quadratic_overlap = True
    pycolmap.match_sequential(
        str(database),
        matching,
        sequential,
        device=pycolmap.Device.cpu,
    )

    log("running incremental mapper")
    options = pycolmap.IncrementalPipelineOptions()
    options.min_num_matches = 8
    options.min_model_size = 5
    options.multiple_models = True
    options.mapper.init_min_num_inliers = 50
    options.mapper.init_min_tri_angle = 8.0
    options.mapper.abs_pose_min_num_inliers = 15
    options.mapper.abs_pose_min_inlier_ratio = 0.15
    options.mapper.filter_max_reproj_error = 6.0
    options.triangulation.ignore_two_view_tracks = False
    options.mapper.num_threads = 0
    reconstructions = pycolmap.incremental_mapping(
        str(database),
        str(frames),
        str(sparse),
        options=options,
    )
    if not reconstructions:
        raise RuntimeError("incremental mapping produced no reconstruction")

    reconstruction_id, reconstruction = max(
        reconstructions.items(), key=lambda item: item[1].num_reg_images()
    )
    reconstruction.extract_colors_for_all_images(str(frames))
    reconstruction.export_PLY(str(output_ply))
    summary = {
        "frames": len(image_names),
        "registered_images": reconstruction.num_reg_images(),
        "points3D": reconstruction.num_points3D(),
        "cameras": reconstruction.num_cameras(),
        "mean_reprojection_error_px": reconstruction.compute_mean_reprojection_error(),
        "mean_track_length": reconstruction.compute_mean_track_length(),
        "reconstruction_id": reconstruction_id,
        "ply": str(output_ply),
        "elapsed_seconds": round(time.time() - started, 1),
    }
    write_json(summary_path, summary)
    log(f"exported {summary['points3D']} points to {output_ply}")
    log(f"registered {summary['registered_images']}/{summary['frames']} images")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
