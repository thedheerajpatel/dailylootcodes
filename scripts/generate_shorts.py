#!/usr/bin/env python3
"""Generate 1080x1920 vertical Shorts/Reels/Idea-Pin MP4s from live game codes using Pillow + ffmpeg."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from generate_pins import (
    CATEGORY_PALETTES,
    FONT_BOLD_CANDIDATES,
    FONT_REG_CANDIDATES,
    draw_gradient_bg,
    load_font,
    wrap_text,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "codes-db.json"
OUT_DIR = ROOT / "shorts"


def render_short_frame(game: dict, out_png: Path) -> None:
    """Render a 1080x1920 vertical video frame highlighting today's codes & CTA."""
    w, h = 1080, 1920
    base_rgb, accent1, accent2 = CATEGORY_PALETTES.get(game.get("category", "roblox"), CATEGORY_PALETTES["roblox"])
    img = draw_gradient_bg(w, h, base_rgb, accent1)
    draw = ImageDraw.Draw(img)

    f_badge = load_font(FONT_BOLD_CANDIDATES, 36)
    f_title = load_font(FONT_BOLD_CANDIDATES, 88)
    f_sub = load_font(FONT_BOLD_CANDIDATES, 42)
    f_code = load_font(FONT_BOLD_CANDIDATES, 44)
    f_reward = load_font(FONT_REG_CANDIDATES, 32)
    f_cta = load_font(FONT_BOLD_CANDIDATES, 40)

    draw.rounded_rectangle([40, 80, w - 40, h - 100], radius=48, outline=accent1, width=5)
    draw.rounded_rectangle([110, 145, w - 110, 235], radius=45, fill=(14, 30, 44), outline=accent1, width=3)
    draw.text((w // 2, 190), f"NEW {game['name'].upper()} DROP", fill=accent1, font=f_badge, anchor="mm")

    lines = wrap_text(draw, f"{game['name'].upper()} CODES TODAY", f_title, w - 160)[:2]
    y = 310
    for line in lines:
        draw.text((w // 2, y), line, fill=(248, 250, 252), font=f_title, anchor="mt")
        y += 105

    active = game.get("active", [])
    draw.text((w // 2, y + 25), f"{len(active)} ACTIVE REWARDS VERIFIED", fill=accent2, font=f_sub, anchor="mt")

    list_top = y + 140
    for i, item in enumerate(active[:4]):
        by = list_top + i * 195
        draw.rounded_rectangle([95, by, w - 95, by + 165], radius=28, fill=(13, 21, 38), outline=accent2, width=2)
        code = item.get("code", "")
        teaser = code[:4] + "..." if len(code) > 5 else code
        reward = str(item.get("reward", "Free rewards"))
        if len(reward) > 40:
            reward = reward[:37].rstrip() + "..."
        draw.text((135, by + 55), f"CODE {i + 1}: {teaser}", fill=accent1, font=f_code, anchor="lm")
        draw.text((135, by + 118), reward, fill=(226, 232, 240), font=f_reward, anchor="lm")

    draw.rounded_rectangle([95, h - 320, w - 95, h - 170], radius=40, fill=accent1)
    draw.text((w // 2, h - 245), "FULL CODES: DAILYLOOTCODES.COM >>", fill=(4, 19, 17), font=f_cta, anchor="mm")

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, format="PNG")


def encode_mp4(frame_png: Path, out_mp4: Path, seconds: int = 8) -> None:
    """Encode a crisp 1080x1920 vertical loop MP4 with silent AAC audio & faststart for YT/IG/FB."""
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(frame_png),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-t", str(seconds),
        "-shortest",
        "-vf", "scale=1080:1920,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
        "-preset", "veryfast", "-crf", "22",
        "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate vertical MP4 Shorts for top games.")
    parser.add_argument("--limit", type=int, default=3, help="Number of game Shorts to render.")
    args = parser.parse_args()

    db = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    games = [g for g in db.get("games", {}).values() if g.get("active")]
    for g in games[: args.limit]:
        slug = g["slug"]
        png = OUT_DIR / f"{slug}-short.png"
        mp4 = OUT_DIR / f"{slug}-short.mp4"
        render_short_frame(g, png)
        encode_mp4(png, mp4)
        print(f"Generated {mp4}")


if __name__ == "__main__":
    main()
