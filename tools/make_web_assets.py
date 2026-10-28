#!/usr/bin/env python3
"""Build web-optimized copies of the drill assets.

The single-file web app embeds every picture and sound as a data URI,
so the download size is the whole game. The desktop originals stay
untouched in assets/images and assets/sounds; this writes smaller
copies the web builder prefers when present:

- assets/images-web/: same 512px pictures, quantized to a 256-color
  palette (flat cartoon art survives this well), typically ~60% smaller.
- assets/sounds-web/: the WAV blips re-encoded as MP3 via ffmpeg.

Regenerate after any asset change, then rerun web/build_web.py.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG_SRC = os.path.join(ROOT, "assets", "images")
SND_SRC = os.path.join(ROOT, "assets", "sounds")
IMG_DST = os.path.join(ROOT, "assets", "images-web")
SND_DST = os.path.join(ROOT, "assets", "sounds-web")


def main():
    from PIL import Image

    src_dir = sys.argv[1] if len(sys.argv) > 1 else IMG_SRC
    dst_dir = sys.argv[2] if len(sys.argv) > 2 else IMG_DST
    os.makedirs(dst_dir, exist_ok=True)
    os.makedirs(SND_DST, exist_ok=True)
    total_before = total_after = 0
    for name in sorted(os.listdir(src_dir)):
        if not name.endswith(".png"):
            continue
        src = os.path.join(src_dir, name)
        dst = os.path.join(dst_dir, name[:-4] + ".webp")
        Image.open(src).convert("RGB").save(dst, "WEBP", quality=85, method=6)
        total_before += os.path.getsize(src)
        total_after += os.path.getsize(dst)
    print("images: %d -> %d bytes" % (total_before, total_after))
    total_before = total_after = 0
    for name in sorted(os.listdir(SND_SRC)):
        if not name.endswith(".wav"):
            continue
        src = os.path.join(SND_SRC, name)
        dst = os.path.join(SND_DST, name[:-4] + ".mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src,
                        "-codec:a", "libmp3lame", "-q:a", "4", dst],
                       check=True)
        total_before += os.path.getsize(src)
        total_after += os.path.getsize(dst)
    print("sounds: %d -> %d bytes" % (total_before, total_after))


if __name__ == "__main__":
    sys.exit(main())
