"""CPU-friendly video rendering. All paths are generated inside a temp folder."""
from pathlib import Path
import shutil
import subprocess
import tempfile
from PIL import Image, ImageOps

FORMATS = {"Landscape (16:9)": (1280, 720), "Portrait (9:16)": (720, 1280)}


def ffmpeg_path():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        binary = shutil.which("ffmpeg")
        if binary:
            return binary
        raise RuntimeError("Install imageio-ffmpeg or FFmpeg.")


def run_ffmpeg(args, cwd=None):
    result = subprocess.run(
        [ffmpeg_path(), "-hide_banner", "-loglevel", "error", "-y", *args],
        cwd=cwd, capture_output=True, text=True, timeout=600,
    )
    if result.returncode:
        raise RuntimeError("FFmpeg: " + result.stderr.strip())


def render_video(images, seconds=5, size=(1280, 720), zoom=True, progress=None):
    if not images:
        raise ValueError("Add at least one image.")
    if not 1 <= seconds <= 60:
        raise ValueError("Scene duration must be between 1 and 60 seconds.")
    if size not in FORMATS.values():
        raise ValueError("Unsupported output dimensions.")
    if len(images) > 30:
        raise ValueError("Use at most 30 images per video.")
    width, height = size
    fps = 24
    frames = int(seconds * fps)
    with tempfile.TemporaryDirectory(prefix="cineforge-") as temp:
        root = Path(temp)
        names = []
        for index, image in enumerate(images):
            source = f"image_{index}.png"
            target = f"scene_{index}.mp4"
            # Oversample for smoother digital zoom; crop without distortion.
            ImageOps.fit(ImageOps.exif_transpose(image).convert("RGB"),
                         (width * 2, height * 2),
                         method=Image.Resampling.LANCZOS).save(root / source)
            zoom_expr = "min(1+on*0.12/" + str(max(frames - 1, 1)) + ",1.12)" if zoom else "1"
            vf = (f"zoompan=z='{zoom_expr}':x='iw/2-iw/zoom/2':"
                  f"y='ih/2-ih/zoom/2':d={frames}:s={width}x{height}:fps={fps}")
            run_ffmpeg(["-i", source, "-vf", vf, "-frames:v", str(frames),
                        "-an", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "22", "-pix_fmt", "yuv420p", "-movflags",
                        "+faststart", target], cwd=root)
            names.append(target)
            if progress:
                progress((index + 1) / len(images))
        (root / "scenes.txt").write_text(
            "\n".join(f"file '{name}'" for name in names), encoding="utf-8")
        run_ffmpeg(["-f", "concat", "-safe", "1", "-i", "scenes.txt",
                    "-c", "copy", "-movflags", "+faststart", "output.mp4"], cwd=root)
        return (root / "output.mp4").read_bytes()
