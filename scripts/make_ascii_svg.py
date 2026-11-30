#!/usr/bin/env python3
"""
Convert a prepped portrait image into a clean, monochrome ASCII-art SVG
that types itself row-by-row with a terminal block cursor, then freezes.
"""
import html
import os
import sys

from PIL import Image, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "source-prepped.png")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "yash-ascii.svg")

# 555x600 canvas (1.5x of 370x400) so titlebar/fonts match info-card.svg (735x600 at width=490)
CANVAS_W = 555.0
PAD = 15.0
ART_W = CANVAS_W - PAD * 2  # 525.0
COLS = int(os.environ.get("COLS", 124))
CELL_W = ART_W / COLS
CELL_H = CELL_W * 15 / 8
ROWS = round(COLS * 8 / 15)
RAMP = " .`:-=+*cs#%@"  # bright (sparse) -> dark (dense)

CONTRAST = 1.10
BRIGHTNESS = 1.0
GAMMA = 1.15
SHARPEN = False
WHITE_FLOOR = 0.88

TITLEBAR_H = 30.0
STATUS_H = 34.0
ART_H = ROWS * CELL_H
CANVAS_H = 600.0
ART_TOP = TITLEBAR_H + ((CANVAS_H - TITLEBAR_H - STATUS_H - ART_H) / 2.0)

BG = "#0d1117"
BG2 = "#111722"
FRAME = "#30363d"
TITLE_TEXT = "#7d8590"
INK = "#c9d1d9"
ACCENT = "#22d3ee"
CURSOR = "#22d3ee"

ROW_DUR = 5.0 / ROWS
STAGGER = ROW_DUR


def build_svg(src_path, out_path):
    im = Image.open(src_path).convert("L")
    if SHARPEN:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=140, threshold=2))
    im = ImageEnhance.Brightness(im).enhance(BRIGHTNESS)
    im = ImageEnhance.Contrast(im).enhance(CONTRAST)
    im = im.resize((COLS, ROWS), Image.Resampling.LANCZOS)
    px = im.load()

    static = bool(os.environ.get("STATIC"))

    rows_txt = []
    for y in range(ROWS):
        chars = []
        for x in range(COLS):
            lum = pow(px[x, y] / 255.0, GAMMA)
            if lum >= WHITE_FLOOR:
                chars.append(" ")
                continue
            idx = int((1.0 - lum) * (len(RAMP) - 1) + 0.5)
            idx = max(0, min(len(RAMP) - 1, idx))
            chars.append(RAMP[idx])
        rows_txt.append("".join(chars))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS_W:.0f}" height="{CANVAS_H:.0f}" '
        f'viewBox="0 0 {CANVAS_W:.0f} {CANVAS_H:.0f}" font-family="ui-monospace, SFMono-Regular, '
        f'Menlo, Consolas, monospace">',
        "<defs>"
        f'<linearGradient id="ascii-bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/>'
        "</linearGradient></defs>",
        f'<rect width="{CANVAS_W:.0f}" height="{CANVAS_H:.0f}" rx="12" fill="url(#ascii-bg)"/>',
        f'<rect x="0.5" y="0.5" width="{CANVAS_W-1:.0f}" height="{CANVAS_H-1:.0f}" rx="12" '
        f'fill="none" stroke="{FRAME}" stroke-width="1"/>',
        f'<line x1="0" y1="{TITLEBAR_H:.0f}" x2="{CANVAS_W:.0f}" y2="{TITLEBAR_H:.0f}" stroke="{FRAME}"/>',
    ]

    for i, dotcol in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        parts.append(f'<circle cx="{PAD + 4 + i*16:.1f}" cy="{TITLEBAR_H/2:.1f}" r="5" fill="{dotcol}"/>')
    parts.append(
        f'<text x="{CANVAS_W/2:.1f}" y="{TITLEBAR_H/2 + 4:.1f}" fill="{TITLE_TEXT}" font-size="12" '
        f'text-anchor="middle">yash@github: ~$ ./portrait.sh</text>'
    )

    font_size = CELL_H * 0.86
    for ry, line in enumerate(rows_txt):
        y = ART_TOP + ry * CELL_H + CELL_H * 0.74
        row_y = ART_TOP + ry * CELL_H
        delay = ry * STAGGER
        safe = html.escape(line)
        text = (
            f'<text xml:space="preserve" x="{PAD:.1f}" y="{y:.1f}" fill="{INK}" '
            f'font-size="{font_size:.1f}" textLength="{ART_W:.1f}" lengthAdjust="spacing">{safe}</text>'
        )

        if static:
            parts.append(text)
            continue

        parts.append(
            f'<clipPath id="ascii-r{ry}"><rect x="{PAD:.1f}" y="{row_y:.1f}" height="{CELL_H:.2f}" width="0">'
            f'<animate attributeName="width" from="0" to="{ART_W:.1f}" begin="{delay:.3f}s" '
            f'dur="{ROW_DUR:.3f}s" fill="freeze"/></rect></clipPath>'
        )
        parts.append(f'<g clip-path="url(#ascii-r{ry})">{text}</g>')
        parts.append(
            f'<rect y="{row_y+1:.1f}" width="{CELL_W:.2f}" height="{max(1.0, CELL_H-2):.2f}" fill="{CURSOR}" opacity="0">'
            f'<animate attributeName="x" from="{PAD:.1f}" to="{PAD+ART_W:.1f}" begin="{delay:.3f}s" '
            f'dur="{ROW_DUR:.3f}s" fill="freeze"/>'
            f'<set attributeName="opacity" to="0.85" begin="{delay:.3f}s"/>'
            f'<set attributeName="opacity" to="0" begin="{delay+ROW_DUR:.3f}s"/></rect>'
        )

    status_line_y = CANVAS_H - STATUS_H
    status_y = status_line_y + 21
    parts.append(f'<line x1="0" y1="{status_line_y:.1f}" x2="{CANVAS_W:.0f}" y2="{status_line_y:.1f}" stroke="{FRAME}"/>')
    parts.append(
        f'<text x="{PAD:.1f}" y="{status_y:.1f}" fill="{TITLE_TEXT}" font-size="12.5">'
        f'yash@github:~$ whoami <tspan fill="{ACCENT}">Yash Pratap Singh Tanwar</tspan></text>'
    )
    if not static:
        status_chars = len("yash@github:~$ whoami Yash Pratap Singh Tanwar ")
        parts.append(
            f'<rect x="{PAD + status_chars * 12.5 * 0.605:.1f}" y="{status_y-11:.1f}" width="7.5" height="13.5" fill="{ACCENT}">'
            f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.51;1" '
            f'dur="1s" repeatCount="indefinite"/></rect>'
        )

    parts.append("</svg>")
    svg = "".join(parts)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {out_path} ({len(svg)} bytes; {CANVAS_W:.0f}x{CANVAS_H:.0f})")


if __name__ == "__main__":
    build_svg(SRC, OUT)
