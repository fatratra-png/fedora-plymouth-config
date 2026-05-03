#!/usr/bin/env python3
"""
generate_frames.py — Black Hole Plymouth Theme Frame Generator
==============================================================
Generates PNG frame sequences for the black hole accretion disk
animation using Pillow. These frames can supplement or replace
the procedural Plymouth script rendering.

Requirements:
    pip install Pillow numpy

Usage:
    python3 generate_frames.py [--width W] [--height H] [--fps FPS]
                               [--duration SEC] [--output DIR]
                               [--component {disk,stars,jets,all}]
"""

import argparse
import math
import os
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
except ImportError:
    print("[ERROR] Missing dependencies. Install with:")
    print("        pip install Pillow numpy")
    sys.exit(1)


# ─────────────────────────────────────────────────────────────────────
#  DEFAULT CONFIGURATION
# ─────────────────────────────────────────────────────────────────────
DEFAULTS = {
    "width":     1920,
    "height":    1080,
    "fps":       30,
    "duration":  6,      # seconds of animation to render
    "output":    "frames",
    "component": "all",
}

# Palette (matches Plymouth script)
PALETTE = {
    "bg_top":         (0,   0,   8),
    "bg_bottom":      (5,   0,  30),
    "ring_blue":      (25,  76, 255, 140),
    "ring_violet":    (76,  25, 229, 127),
    "ring_purple":    (153, 51, 255, 115),
    "ring_gold":      (255, 178,   0, 153),
    "ring_gold_bright":(255, 229, 76, 127),
    "ring_core":      (204, 242, 255, 191),
    "jet_outer":      (255, 216,  25, 200),
    "jet_inner":      (255, 153,   0, 180),
    "flare":          (255, 247, 178, 230),
    "void":           (0,   0,   0, 255),
    "glow_rim":       (76,  25, 255, 200),
    "star_color":     (200, 210, 255, 200),
}


# ─────────────────────────────────────────────────────────────────────
#  STAR FIELD GENERATOR
# ─────────────────────────────────────────────────────────────────────
def generate_star_field(width: int, height: int, count: int = 250, seed: int = 42) -> Image.Image:
    """Render a static star field background."""
    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    xs = rng.integers(0, width,  count)
    ys = rng.integers(0, height, count)
    sizes = rng.integers(1, 4, count)
    brightness = rng.uniform(0.3, 1.0, count)

    for x, y, sz, br in zip(xs, ys, sizes, brightness):
        alpha = int(br * 220)
        r = int(200 + rng.integers(0, 55))
        g = int(200 + rng.integers(0, 55))
        b = 255
        color = (r, g, b, alpha)
        if sz == 1:
            draw.point((int(x), int(y)), fill=color)
        else:
            half = sz // 2
            draw.ellipse([int(x) - half, int(y) - half,
                          int(x) + half, int(y) + half], fill=color)

    return img


# ─────────────────────────────────────────────────────────────────────
#  BACKGROUND GRADIENT
# ─────────────────────────────────────────────────────────────────────
def generate_background(width: int, height: int) -> Image.Image:
    """Deep space gradient: near-black top → deep violet-blue bottom."""
    arr = np.zeros((height, width, 4), dtype=np.uint8)
    for y in range(height):
        t = y / height
        r = int(0  + t *  5)
        g = int(0  + t *  0)
        b = int(8  + t * 22)
        arr[y, :] = [r, g, b, 255]
    return Image.fromarray(arr, "RGBA")


# ─────────────────────────────────────────────────────────────────────
#  ACCRETION DISK RENDERER
# ─────────────────────────────────────────────────────────────────────
def draw_accretion_disk(
    width: int, height: int,
    cx: float, cy: float,
    disk_rx: float, disk_ry: float,
    rotation_offset: float = 0.0,
) -> Image.Image:
    """
    Render a 3D-perspective accretion disk using concentric elliptic rings.
    rotation_offset: used to animate the disk (in radians).
    """
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")

    rings = [
        # (rx_scale, ry_scale, color_rgba, line_width)
        (1.00, 1.00, (25,  76, 255, 120), 3),
        (0.92, 0.92, (76,  25, 229, 110), 3),
        (0.82, 0.82, (153, 51, 255,  90), 2),
        (0.70, 0.70, (255, 178,   0, 140), 4),
        (0.60, 0.60, (255, 229,  76, 120), 3),
        (0.50, 0.50, (200, 240, 255, 160), 2),
    ]

    for rx_s, ry_s, color, lw in rings:
        rx = disk_rx * rx_s
        ry = disk_ry * ry_s

        # Draw ellipse ring
        x0 = cx - rx
        y0 = cy - ry
        x1 = cx + rx
        y1 = cy + ry

        # Glow: draw multiple slightly larger semi-transparent ellipses
        for glow in range(4, 0, -1):
            glow_color = (*color[:3], color[3] // (glow + 1))
            draw.ellipse(
                [x0 - glow, y0 - glow, x1 + glow, y1 + glow],
                outline=glow_color, width=lw + glow
            )

        draw.ellipse([x0, y0, x1, y1], outline=color, width=lw)

    return img


# ─────────────────────────────────────────────────────────────────────
#  BLACK HOLE CORE
# ─────────────────────────────────────────────────────────────────────
def draw_black_hole_core(
    width: int, height: int,
    cx: float, cy: float,
    radius: float,
) -> Image.Image:
    """Render the central void with glowing rim."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    arr = np.zeros((height, width, 4), dtype=np.uint8)

    glow_width = 24

    for y in range(height):
        for x in range(width):
            dx = x - cx
            dy = y - cy
            d  = math.sqrt(dx * dx + dy * dy)

            if d <= radius:
                arr[y, x] = [0, 0, 0, 255]  # void
            elif d <= radius + glow_width:
                t = (d - radius) / glow_width
                # Blue-violet rim glow
                r = int((1 - t) * 76)
                g = int((1 - t) * 25)
                b = int((1 - t) * 255)
                a = int((1 - t) ** 2 * 220)
                arr[y, x] = [r, g, b, a]

    img = Image.fromarray(arr, "RGBA")
    return img


# ─────────────────────────────────────────────────────────────────────
#  GOLDEN JETS
# ─────────────────────────────────────────────────────────────────────
def draw_golden_jets(
    width: int, height: int,
    origin_x: float, origin_y: float,
    pulse: float = 1.0,
) -> Image.Image:
    """Render perspective light jets emanating from lower right."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")

    jets = [
        # (angle_deg, length_ratio, thickness, color)
        (-28, 0.55, 14, (255, 216,  25)),
        (-22, 0.48, 10, (255, 178,   0)),
        (-15, 0.40,  7, (255, 153,   0)),
        (-35, 0.32,  5, (255, 242, 102)),
    ]

    for angle_deg, length_r, thickness, color in jets:
        angle = math.radians(angle_deg)
        length = width * length_r

        # Draw beam with fade from origin to tip
        steps = int(length)
        for step in range(steps):
            t     = step / steps
            fade  = (1.0 - t) ** 1.8 * pulse
            alpha = int(fade * 200)
            if alpha < 5:
                continue

            bx = origin_x + math.cos(angle) * step
            by = origin_y + math.sin(angle) * step
            w_beam = max(1, int(thickness * (1.0 - t * 0.6)))

            r, g, b = color
            draw.ellipse(
                [bx - w_beam, by - w_beam, bx + w_beam, by + w_beam],
                fill=(r, g, b, alpha)
            )

    return img


# ─────────────────────────────────────────────────────────────────────
#  SPARKLE / LENS FLARE
# ─────────────────────────────────────────────────────────────────────
def draw_sparkle(draw: ImageDraw.ImageDraw, cx: float, cy: float,
                 size: int, alpha: int) -> None:
    """4-point star sparkle."""
    color = (255, 247, 200, alpha)
    # Cross arms
    draw.line([cx - size, cy, cx + size, cy], fill=color, width=2)
    draw.line([cx, cy - size, cx, cy + size], fill=color, width=2)
    # Diagonal arms (shorter)
    d = size // 2
    draw.line([cx - d, cy - d, cx + d, cy + d], fill=color, width=1)
    draw.line([cx + d, cy - d, cx - d, cy + d], fill=color, width=1)


# ─────────────────────────────────────────────────────────────────────
#  SINGLE FRAME COMPOSITOR
# ─────────────────────────────────────────────────────────────────────
def render_frame(
    frame_idx: int,
    total_frames: int,
    width: int,
    height: int,
    star_layer: Image.Image,  # pre-rendered, reused
) -> Image.Image:
    """Composite a single animation frame."""
    t           = frame_idx / max(1, total_frames - 1)   # 0.0 → 1.0
    time_s      = t * (total_frames / 30)                 # approximate seconds
    fade_in     = min(1.0, time_s / 2.5) ** 2            # ease-in

    cx = width  * 0.48
    cy = height * 0.50
    disk_rx = width  * 0.30
    disk_ry = height * 0.09
    bh_radius = height * 0.13

    # 1. Background gradient
    frame = generate_background(width, height)

    # 2. Stars (apply with twinkle)
    twinkle = 0.75 + 0.25 * math.sin(time_s * 1.2)
    star_copy = star_layer.copy()
    star_arr  = np.array(star_copy, dtype=np.float32)
    star_arr[..., 3] *= twinkle * fade_in
    star_arr  = np.clip(star_arr, 0, 255).astype(np.uint8)
    frame.paste(Image.fromarray(star_arr, "RGBA"), (0, 0), Image.fromarray(star_arr, "RGBA"))

    # 3. Golden jets (before disk so disk is on top)
    jet_origin_x = cx + width  * 0.10
    jet_origin_y = cy + height * 0.20
    jet_pulse = 0.7 + 0.3 * math.sin(time_s * 1.5)
    jets = draw_golden_jets(width, height, jet_origin_x, jet_origin_y, jet_pulse * fade_in)
    frame.paste(jets, (0, 0), jets)

    # 4. Accretion disk
    disk_rotation = time_s * 0.15  # slow rotation
    disk = draw_accretion_disk(width, height, cx, cy, disk_rx, disk_ry, disk_rotation)
    # Apply fade-in opacity
    disk_arr = np.array(disk, dtype=np.float32)
    disk_arr[..., 3] *= fade_in
    disk_arr = np.clip(disk_arr, 0, 255).astype(np.uint8)
    disk_img = Image.fromarray(disk_arr, "RGBA")
    frame.paste(disk_img, (0, 0), disk_img)

    # 5. Black hole core (on top of disk lower half)
    bh = draw_black_hole_core(width, height, cx, cy, bh_radius)
    bh_arr = np.array(bh, dtype=np.float32)
    bh_arr[..., 3] *= fade_in
    bh_arr = np.clip(bh_arr, 0, 255).astype(np.uint8)
    bh_img = Image.fromarray(bh_arr, "RGBA")
    frame.paste(bh_img, (0, 0), bh_img)

    # 6. Sparkles on disk
    sparkle_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sparkle_layer, "RGBA")
    sparkle_positions = [
        (cx + disk_rx * 0.95, cy + disk_ry * 0.10,  14),
        (cx - disk_rx * 0.85, cy - disk_ry * 0.30,  10),
        (cx + disk_rx * 0.60, cy - disk_ry * 0.60,   8),
        (cx - disk_rx * 0.40, cy + disk_ry * 0.80,   7),
        (cx + disk_rx * 0.20, cy + disk_ry * 0.95,   9),
    ]
    for sx, sy, ssz in sparkle_positions:
        idx   = sparkle_positions.index((sx, sy, ssz))
        glow  = abs(math.sin(time_s * 0.9 + idx * 1.1))
        alpha = int(glow * 220 * fade_in)
        draw_sparkle(sd, sx, sy, ssz, alpha)
    frame.paste(sparkle_layer, (0, 0), sparkle_layer)

    # 7. Entrance overlay fade-in (black → transparent)
    if fade_in < 1.0:
        overlay = Image.new("RGBA", (width, height), (0, 0, 0, int((1.0 - fade_in) * 255)))
        frame.paste(overlay, (0, 0), overlay)

    # Convert to RGB for PNG output
    bg = Image.new("RGB", (width, height), (0, 0, 0))
    bg.paste(frame, (0, 0), frame)
    return bg


# ─────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────
def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate PNG frame sequence for the Black Hole Plymouth theme."
    )
    parser.add_argument("--width",     type=int,   default=DEFAULTS["width"],
                        help="Frame width in pixels (default: 1920)")
    parser.add_argument("--height",    type=int,   default=DEFAULTS["height"],
                        help="Frame height in pixels (default: 1080)")
    parser.add_argument("--fps",       type=int,   default=DEFAULTS["fps"],
                        help="Frames per second for animation (default: 30)")
    parser.add_argument("--duration",  type=float, default=DEFAULTS["duration"],
                        help="Duration in seconds to render (default: 6)")
    parser.add_argument("--output",    type=str,   default=DEFAULTS["output"],
                        help="Output directory for frames (default: frames/)")
    parser.add_argument("--component", type=str,   default=DEFAULTS["component"],
                        choices=["disk", "stars", "jets", "all"],
                        help="Which component to render (default: all)")
    parser.add_argument("--blur",      action="store_true",
                        help="Apply mild glow blur to output frames")
    args = parser.parse_args()

    total_frames = int(args.fps * args.duration)
    out_dir      = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[Black Hole Theme] Generating {total_frames} frames "
          f"({args.width}×{args.height} @ {args.fps} fps)")
    print(f"  Output directory : {out_dir.resolve()}")
    print(f"  Component        : {args.component}")

    # Pre-render static star field (reused across all frames)
    print("  [1/3] Rendering star field …")
    star_layer = generate_star_field(args.width, args.height, count=250)

    print(f"  [2/3] Rendering {total_frames} animation frames …")
    for i in range(total_frames):
        frame = render_frame(i, total_frames, args.width, args.height, star_layer)

        if args.blur:
            frame = frame.filter(ImageFilter.GaussianBlur(radius=0.6))

        filename = out_dir / f"frame_{i:04d}.png"
        frame.save(str(filename), "PNG", optimize=False)

        # Progress indicator
        if (i + 1) % 10 == 0 or i == total_frames - 1:
            pct = (i + 1) / total_frames * 100
            bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
            print(f"\r  [{bar}] {pct:5.1f}%  ({i+1}/{total_frames})", end="", flush=True)

    print(f"\n  [3/3] Done! Frames saved to: {out_dir.resolve()}")
    print()
    print("  To assemble into a GIF preview:")
    print(f"    ffmpeg -r {args.fps} -i {out_dir}/frame_%04d.png -vf scale=960:540 preview.gif")
    print()
    print("  To use with Plymouth, copy frames/ to your theme directory.")


if __name__ == "__main__":
    main()
