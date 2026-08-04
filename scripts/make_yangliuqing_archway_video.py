"""Create a comfortable 60-second equirectangular Quest preview."""

from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "media" / "preview"
FFMPEG = Path("D:/MyProject/tools/ffmpeg-full/full/ffmpeg-8.1.2-essentials_build/bin/ffmpeg.exe")
BEFORE = OUT_DIR / "yangliuqing_archway_before.png"
AFTER = OUT_DIR / "yangliuqing_archway_after.png"
PREVIEW = OUT_DIR / "yangliuqing_archway_60s_preview.mp4"
SPHERICAL = OUT_DIR / "yangliuqing_archway_60s_360.mp4"


def main():
    for path in (FFMPEG, BEFORE, AFTER):
        if not path.exists():
            raise FileNotFoundError(path)

    font = "C\\:/Windows/Fonts/simhei.ttf"
    before = (
        f"[0:v]scale=1024:512,setsar=1,trim=duration=22,setpts=PTS-STARTPTS,"
        f"fade=t=in:st=0:d=1,"
        f"drawtext=fontfile='{font}':text='杨柳青古镇 · 御河故里':fontcolor=white:fontsize=34:x=48:y=34:"
        f"box=1:boxcolor=black@0.42:boxborderw=12:enable='between(t,0,8)',"
        f"drawtext=fontfile='{font}':text='现状参考':fontcolor=white:fontsize=27:x=48:y=96:"
        f"box=1:boxcolor=black@0.36:boxborderw=10:enable='between(t,8,22)'[b]"
    )
    after = (
        f"[1:v]scale=1024:512,setsar=1,trim=duration=40,setpts=PTS-STARTPTS,"
        f"drawtext=fontfile='{font}':text='数字修复演示':fontcolor=white:fontsize=32:x=48:y=34:"
        f"box=1:boxcolor=black@0.42:boxborderw=12:enable='between(t,0,18)',"
        f"drawtext=fontfile='{font}':text='基于公开实景照片的数字复原演示':fontcolor=white:fontsize=24:x=48:y=94:"
        f"box=1:boxcolor=black@0.36:boxborderw=10:enable='between(t,18,40)'[a]"
    )
    graph = f"{before};{after};[b][a]xfade=transition=fade:duration=2:offset=20,fade=t=out:st=58:d=2[v]"
    command = [
        str(FFMPEG),
        "-y",
        "-loop", "1", "-i", str(BEFORE),
        "-loop", "1", "-i", str(AFTER),
        "-filter_complex", graph,
        "-map", "[v]",
        "-t", "60",
        "-r", "24",
        "-c:v", "libx264",
        "-profile:v", "high",
        "-pix_fmt", "yuv420p",
        "-crf", "20",
        "-preset", "medium",
        "-movflags", "+faststart",
        "-metadata:s:v:0", "stereo_mode=mono",
        "-metadata:s:v:0", "projection=equirectangular",
        str(PREVIEW),
    ]
    subprocess.run(command, check=True)
    shutil.copyfile(PREVIEW, SPHERICAL)
    print(PREVIEW)
    print(SPHERICAL)


if __name__ == "__main__":
    main()
