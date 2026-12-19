#!/usr/bin/env python3
"""Generate the Breeze OS boot animation (1280x720, 30fps, typographic wordmark).

Requires Python 3 and ImageMagick 7 (`convert`/`magick`) with DejaVu Sans fonts.
part0 fades the Breeze wordmark in once; part1 loops a slow breathing glow and
traveling progress dot until Android finishes booting.
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

W, H, FPS = 1280, 720, 30
PART0_FRAMES = 8
PART1_FRAMES = 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def rgba(hex_color: str, alpha: float) -> str:
    value = hex_color.lstrip("#")
    r, g, b = int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)
    return f"rgba({r},{g},{b},{alpha:.3f})"


def frame_svg_args(glow: float, glow2: float, warm: float, opacity: float,
                   gx: float, gy: float, gr: float, wx: float, wy: float, wr: float,
                   line_half: float, dot_x: float, dot_alpha: float, caption: float):
    args = [
        "-size", f"{W}x{H}",
        "gradient:#15263b-#030509",
        "(",
        "-size", f"{W}x{H}", "xc:none",
        "-fill", rgba("#63b3ff", glow),
        "-draw", f"circle {gx:.1f},{gy:.1f} {gx:.1f},{gy + gr:.1f}",
        "-blur", "0x70",
        ")", "-compose", "over", "-composite",
        "(",
        "-size", f"{W}x{H}", "xc:none",
        "-fill", rgba("#8a6cff", warm),
        "-draw", f"circle {wx:.1f},{wy:.1f} {wx:.1f},{wy + wr:.1f}",
        "-blur", "0x75",
        ")", "-compose", "over", "-composite",
        "-fill", rgba("#f5f7fb", opacity),
        "-font", FONT, "-pointsize", "100", "-kerning", "18",
        "-gravity", "center", "-annotate", "+0-18", "BREEZE",
        "-fill", rgba("#7fc4ff", opacity),
        "-font", FONT, "-pointsize", "28", "-kerning", "16",
        "-annotate", "+0+62", "OS",
        "-fill", rgba("#7fc4ff", 0.55 * opacity),
        "-draw", f"roundrectangle {640 - line_half:.1f},440 {640 + line_half:.1f},442 2,2",
        "-fill", rgba("#bfe2ff", dot_alpha * opacity),
        "-draw", f"circle {dot_x:.1f},441 {dot_x + 3:.1f},441",
        "-fill", rgba("#72849b", 0.75 * caption),
        "-font", FONT_REGULAR, "-pointsize", "15", "-kerning", "7",
        "-annotate", "+0+236", "STARTING BREEZE OS",
        "-depth", "8", "-strip",
    ]
    return args


def render(args, out_png: str) -> None:
    tool = "magick" if shutil.which("magick") else "convert"
    subprocess.run([tool] + args + [out_png], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> int:
    repo = os.getcwd()
    work = tempfile.mkdtemp(prefix="breeze-bootanim-")
    try:
        p0 = os.path.join(work, "part0")
        p1 = os.path.join(work, "part1")
        os.makedirs(p0)
        os.makedirs(p1)

        for i in range(PART0_FRAMES):
            t = (i + 1) / PART0_FRAMES
            eased = 1 - (1 - t) ** 3
            args = frame_svg_args(
                glow=0.12 + 0.16 * eased,
                glow2=0.06 + 0.06 * eased,
                warm=0.06 * eased,
                opacity=eased,
                gx=640,
                gy=332,
                gr=330,
                wx=840,
                wy=520,
                wr=220,
                line_half=88,
                dot_x=640,
                dot_alpha=0.3 + 0.5 * eased,
                caption=0.35 * eased,
            )
            render(args, os.path.join(p0, f"{i:05d}.png"))

        for i in range(PART1_FRAMES):
            phase = 2.0 * math.pi * i / PART1_FRAMES
            pulse = (math.sin(phase) + 1.0) / 2.0
            glow = 0.22 + 0.08 * pulse
            glow2 = 0.10 + 0.04 * pulse
            warm = 0.05 + 0.04 * (1.0 - pulse)
            gx = 640 + 46 * math.sin(phase)
            gy = 332 + 22 * math.cos(phase)
            wx = 840 - 55 * math.sin(phase * 0.5)
            wy = 520 + 32 * math.cos(phase * 0.5)
            line_half = 88 + 16 * pulse
            dot_x = 640 + (line_half - 7) * math.sin(phase)
            args = frame_svg_args(
                glow=glow,
                glow2=glow2,
                warm=warm,
                opacity=1.0,
                gx=gx,
                gy=gy,
                gr=330 + 12 * pulse,
                wx=wx,
                wy=wy,
                wr=220,
                line_half=line_half,
                dot_x=dot_x,
                dot_alpha=0.6 + 0.35 * pulse,
                caption=0.35,
            )
            render(args, os.path.join(p1, f"{i:05d}.png"))

        desc = f"{W} {H} {FPS}\nc 1 0 part0\nc 0 0 part1\n"
        with open(os.path.join(work, "desc.txt"), "w", encoding="utf-8") as handle:
            handle.write(desc)

        out_zip = os.path.join(repo, "bootanimation.zip")
        with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.write(os.path.join(work, "desc.txt"), "desc.txt")
            for part in ("part0", "part1"):
                for name in sorted(os.listdir(os.path.join(work, part))):
                    archive.write(os.path.join(work, part, name), f"{part}/{name}")
        print(f"Wrote {out_zip} ({os.path.getsize(out_zip)} bytes)")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
