#!/usr/bin/env python3
"""
Generate a neofetch-style terminal info card SVG (info-card.svg) that fades and
slides in line by line. Proportions (735x600) match yash-ascii.svg (555x600)
at widths 490 + 370 = 860 inside README.md (exact 1.5x scale on both).
"""
import html
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "info-card.svg")

W = 735
H = 600
PAD = 26
TITLEBAR_H = 30
STATUS_H = 34

BG = "#0d1117"
BG2 = "#111722"
FRAME = "#30363d"
MUTED = "#7d8590"
TEXT = "#e6edf3"
SUB = "#c9d1d9"
ACCENT = "#22d3ee"
GREEN = "#39d353"
GOLD = "#f2cc60"
PURPLE = "#bc8cff"
BORDER_SUB = "#21262d"

STATIC = bool(os.environ.get("STATIC"))


def row_anim(delay):
    if STATIC:
        return ""
    return f' class="line" style="animation-delay:{delay:.2f}s"'


def render():
    css = """
@keyframes fadeSlide {
  0%   { opacity: 0; transform: translateX(-8px); }
  100% { opacity: 1; transform: translateX(0); }
}
.line { opacity: 0; animation: fadeSlide 0.38s cubic-bezier(.2,.8,.2,1) forwards; }
""".strip()

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">',
        "" if STATIC else f"<style>{css}</style>",
        "<defs>"
        f'<linearGradient id="card-bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/>'
        "</linearGradient>"
        "</defs>",
        f'<rect width="{W}" height="{H}" rx="12" fill="url(#card-bg)"/>',
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="{FRAME}" stroke-width="1"/>',
        f'<line x1="0" y1="{TITLEBAR_H}" x2="{W}" y2="{TITLEBAR_H}" stroke="{FRAME}"/>',
    ]

    for i, dotcol in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        parts.append(f'<circle cx="{PAD - 7 + i*16}" cy="{TITLEBAR_H/2}" r="5" fill="{dotcol}"/>')
    parts.append(
        f'<text x="{W/2}" y="{TITLEBAR_H/2 + 4}" fill="{MUTED}" font-size="12" '
        f'text-anchor="middle">yash@github: ~$ neofetch --profile</text>'
    )

    y = TITLEBAR_H + 38
    delay = 0.15

    # Header identity
    parts.append(
        f'<g{row_anim(delay)}>'
        f'<text x="{PAD}" y="{y}" font-size="17" font-weight="700">'
        f'<tspan fill="{ACCENT}">yashpstanwar</tspan>'
        f'<tspan fill="{MUTED}">@</tspan>'
        f'<tspan fill="{GREEN}">github</tspan>'
        f"</text>"
        f'<text x="{W - PAD}" y="{y}" font-size="13" fill="{MUTED}" text-anchor="end">IST (UTC+5:30)</text>'
        f"</g>"
    )
    y += 16
    delay += 0.08
    parts.append(
        f'<g{row_anim(delay)}>'
        f'<line x1="{PAD}" y1="{y}" x2="{W - PAD}" y2="{y}" stroke="{BORDER_SUB}" stroke-width="1"/>'
        f"</g>"
    )

    # Core fields (no background/Prev)
    core_rows = [
        ("Role", "AI Web Engineer", ACCENT),
        ("Focus", "Agentic backends &amp; 3D web experiences", TEXT),
        ("Location", "Jaipur, India", SUB),
    ]
    y += 30
    for label, val, val_col in core_rows:
        delay += 0.10
        parts.append(
            f'<g{row_anim(delay)}>'
            f'<text x="{PAD}" y="{y}" font-size="14.5">'
            f'<tspan fill="{GREEN}" font-weight="700">{label:<10}</tspan>'
            f'<tspan fill="{MUTED}">: </tspan>'
            f'<tspan fill="{val_col}" font-weight="600">{val}</tspan>'
            f"</text></g>"
        )
        y += 28

    # Stack section
    y += 10
    delay += 0.10
    parts.append(
        f'<g{row_anim(delay)}>'
        f'<text x="{PAD}" y="{y}" font-size="13" fill="{GOLD}" font-weight="700">TECH STACK</text>'
        f'<line x1="{PAD + 92}" y1="{y - 4}" x2="{W - PAD}" y2="{y - 4}" stroke="{BORDER_SUB}" stroke-width="1"/>'
        f"</g>"
    )
    y += 28

    stack_rows = [
        ("AI/Agents", "LangGraph · ChromaDB · FastMCP · RAG · GenAI"),
        ("Web/UI", "Next.js 16 · React 19 · TypeScript · Tailwind v4"),
        ("3D/Motion", "Three.js · GSAP · Lenis · Framer Motion · Vite"),
        ("Backend", "Python · FastAPI · Prisma · PostgreSQL · Redis"),
        ("Infra", "Docker · Vercel · Cloudflare · GitHub Actions"),
    ]
    for k, v in stack_rows:
        delay += 0.09
        parts.append(
            f'<g{row_anim(delay)}>'
            f'<text x="{PAD}" y="{y}" font-size="13.5">'
            f'<tspan fill="{PURPLE}" font-weight="600">{k:<10}</tspan>'
            f'<tspan fill="{MUTED}">: </tspan>'
            f'<tspan fill="{SUB}">{html.escape(v)}</tspan>'
            f"</text></g>"
        )
        y += 26

    # Highlights section
    y += 12
    delay += 0.10
    parts.append(
        f'<g{row_anim(delay)}>'
        f'<text x="{PAD}" y="{y}" font-size="13" fill="{GOLD}" font-weight="700">HIGHLIGHTS</text>'
        f'<line x1="{PAD + 92}" y1="{y - 4}" x2="{W - PAD}" y2="{y - 4}" stroke="{BORDER_SUB}" stroke-width="1"/>'
        f"</g>"
    )
    y += 28

    highlights = [
        ("ApexResolve", "LangGraph settlement engine (26 tests, 64/64 evals)"),
        ("Practo Agent", "RAG + FastMCP + SQLite checkpointing &amp; guardrails"),
        ("Healthcare CRM", "Multi-tenant Next.js 16, Prisma 7, BullMQ &amp; FHIR"),
        ("3D Web Craft", "Procedural Three.js + GSAP ScrollTrigger &amp; Lenis"),
    ]
    for title, desc in highlights:
        delay += 0.10
        parts.append(
            f'<g{row_anim(delay)}>'
            f'<text x="{PAD}" y="{y}" font-size="13">'
            f'<tspan fill="{GREEN}">&#9656; </tspan>'
            f'<tspan fill="{TEXT}" font-weight="600">{title}: </tspan>'
            f'<tspan fill="{MUTED}">{desc}</tspan>'
            f"</text></g>"
        )
        y += 26

    # Palette swatches + prompt footer
    footer_line_y = H - STATUS_H
    status_y = footer_line_y + 21
    parts.append(f'<line x1="0" y1="{footer_line_y}" x2="{W}" y2="{footer_line_y}" stroke="{FRAME}"/>')

    swatches = ["#161b22", "#39d353", "#22d3ee", "#1f6feb", "#bc8cff", "#f2cc60"]
    sx = W - PAD - len(swatches) * 18
    for i, col in enumerate(swatches):
        parts.append(f'<rect x="{sx + i*18}" y="{status_y - 11}" width="13" height="13" rx="2.5" fill="{col}"/>')

    parts.append(
        f'<text x="{PAD}" y="{status_y}" font-size="12.5" fill="{MUTED}">'
        f'yash@github:~$ <tspan fill="{TEXT}">echo "shipping AI &amp; 3D web"</tspan></text>'
    )
    if not STATIC:
        cursor_x = PAD + len('yash@github:~$ echo "shipping AI & 3D web" ') * 12.5 * 0.605
        parts.append(
            f'<rect x="{cursor_x:.1f}" y="{status_y - 11}" width="7.5" height="13.5" fill="{ACCENT}">'
            f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.51;1" '
            f'dur="1s" repeatCount="indefinite"/></rect>'
        )

    parts.append("</svg>")
    svg = "".join(parts)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {OUT_PATH} ({len(svg)} bytes; {W}x{H})")


if __name__ == "__main__":
    render()
