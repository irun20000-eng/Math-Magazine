"""Generate crisp PWA icons and vector favicon for PRISM Math Magazine."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ICONS_DIR = ROOT / "icons"
ICONS_DIR.mkdir(parents=True, exist_ok=True)


def render_prism_emblem(size: int, scale_factor: float = 0.72) -> Image.Image:
    """Render a 4x supersampled hexagonal crystal lattice + quantum wave emblem."""
    ss = size * 4
    img = Image.new("RGBA", (ss, ss), (15, 23, 34, 255))
    draw = ImageDraw.Draw(img, "RGBA")

    cx = ss / 2.0
    cy = ss / 2.0
    rad = ss * scale_factor * 0.5

    # Subtle radial glow behind emblem
    for step in range(22, 0, -1):
        r_glow = rad * (0.28 + 0.042 * step)
        alpha = max(2, int(6 * (23 - step) / 22))
        draw.ellipse(
            (cx - r_glow, cy - r_glow, cx + r_glow, cy + r_glow),
            fill=(28, 128, 148, alpha),
        )

    # Subtle cyan quantum wave interference arcs across the center
    for idx, amp in enumerate((-0.24, -0.08, 0.08, 0.24)):
        pts = []
        steps = 64
        span = rad * 1.15
        for i in range(steps + 1):
            t = -1.0 + 2.0 * i / steps
            x = cx + t * span
            y = cy + math.sin(t * math.pi * 1.6 + idx * 0.55) * (rad * 0.17) + amp * rad * 0.45
            pts.append((x, y))
        draw.line(pts, fill=(111, 210, 220, 145 if idx in (1, 2) else 85), width=max(3, int(ss * 0.008)))

    # Hexagonal crystal lattice vertices (outer hexagon + inner hexagon + center)
    outer_pts = []
    inner_pts = []
    for k in range(6):
        ang = math.radians(-90 + k * 60)
        outer_pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        inner_pts.append((cx + rad * 0.50 * math.cos(ang), cy + rad * 0.50 * math.sin(ang)))

    edge_col = (232, 168, 74, 235)
    sub_edge_col = (232, 168, 74, 150)
    ew_main = max(4, int(ss * 0.011))
    ew_sub = max(3, int(ss * 0.007))

    # Outer hexagon & spokes
    for k in range(6):
        p1 = outer_pts[k]
        p2 = outer_pts[(k + 1) % 6]
        draw.line([p1, p2], fill=edge_col, width=ew_main)
        draw.line([outer_pts[k], (cx, cy)], fill=sub_edge_col, width=ew_sub)
        draw.line([inner_pts[k], inner_pts[(k + 1) % 6]], fill=edge_col, width=ew_sub)
        draw.line([outer_pts[k], inner_pts[(k + 1) % 6]], fill=sub_edge_col, width=ew_sub)
        draw.line([outer_pts[k], inner_pts[(k + 5) % 6]], fill=sub_edge_col, width=ew_sub)

    # Nodes (vermilion-orange with soft warm core)
    node_r_outer = max(6, int(ss * 0.032))
    node_r_inner = max(5, int(ss * 0.024))
    node_r_center = max(8, int(ss * 0.040))

    for px, py in outer_pts:
        draw.ellipse((px - node_r_outer, py - node_r_outer, px + node_r_outer, py + node_r_outer), fill=(217, 78, 40, 255))
        r_hi = node_r_outer * 0.42
        draw.ellipse((px - r_hi, py - r_hi, px + r_hi, py + r_hi), fill=(255, 178, 128, 255))

    for px, py in inner_pts:
        draw.ellipse((px - node_r_inner, py - node_r_inner, px + node_r_inner, py + node_r_inner), fill=(232, 118, 62, 255))

    draw.ellipse((cx - node_r_center, cy - node_r_center, cx + node_r_center, cy + node_r_center), fill=(242, 102, 54, 255))
    r_c_hi = node_r_center * 0.45
    draw.ellipse((cx - r_c_hi, cy - r_c_hi, cx + r_c_hi, cy + r_c_hi), fill=(255, 224, 185, 255))

    # Downsample to crisp final resolution (opaque RGB for universal PWA/iOS support)
    return img.convert("RGB").resize((size, size), Image.Resampling.LANCZOS)


def build_favicon_svg() -> str:
    cx, cy, r = 64, 64, 44
    outer = []
    inner = []
    for k in range(6):
        ang = math.radians(-90 + k * 60)
        outer.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        inner.append((cx + r * 0.5 * math.cos(ang), cy + r * 0.5 * math.sin(ang)))

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">',
        '  <rect width="128" height="128" rx="26" fill="#0F1722"/>',
        '  <path d="M 14 64 Q 39 48 64 64 T 114 64" fill="none" stroke="#6FD2DC" stroke-width="3" opacity="0.72"/>',
        '  <path d="M 14 70 Q 39 86 64 70 T 114 70" fill="none" stroke="#6FD2DC" stroke-width="2" opacity="0.5"/>',
    ]
    for k in range(6):
        x1, y1 = outer[k]
        x2, y2 = outer[(k + 1) % 6]
        ix1, iy1 = inner[k]
        ix2, iy2 = inner[(k + 1) % 6]
        lines.append(f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#E8A84A" stroke-width="2.4"/>')
        lines.append(f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{cx}" y2="{cy}" stroke="#E8A84A" stroke-width="1.5" opacity="0.65"/>')
        lines.append(f'  <line x1="{ix1:.1f}" y1="{iy1:.1f}" x2="{ix2:.1f}" y2="{iy2:.1f}" stroke="#E8A84A" stroke-width="1.6"/>')
    for x, y in outer:
        lines.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="4.6" fill="#D94E28"/>')
    for x, y in inner:
        lines.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="#E8763E"/>')
    lines.append(f'  <circle cx="{cx}" cy="{cy}" r="5.5" fill="#F26636"/>')
    lines.append("</svg>")
    return "\n".join(lines)


def main() -> None:
    targets = [
        ("icon-512.png", 512, 0.74),
        ("icon-192.png", 192, 0.74),
        ("icon-maskable-512.png", 512, 0.56),
        ("apple-touch-icon.png", 180, 0.74),
    ]
    for fname, sz, scale in targets:
        out = ICONS_DIR / fname
        im = render_prism_emblem(sz, scale_factor=scale)
        im.save(out, "PNG")
        print(f"Generated {out.name}: {im.size[0]}x{im.size[1]} ({out.stat().st_size} bytes)")

    svg_path = ICONS_DIR / "favicon.svg"
    svg_path.write_text(build_favicon_svg(), encoding="utf-8")
    print(f"Generated {svg_path.name}: {svg_path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
