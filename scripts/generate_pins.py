#!/usr/bin/env python3
"""Generate vertical 1000x1500 Pinterest Pins and 1200x630 OG banners for DailyLootCodes.com."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "codes-db.json"
PINS_DIR = ROOT / "pins"
OG_FILE = ROOT / "assets" / "og-banner.png"

FONT_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/system/fonts/DroidSans-Bold.ttf",
    "/system/fonts/Roboto-Bold.ttf",
    "/system/fonts/Roboto-Regular.ttf",
]

FONT_REG_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/system/fonts/DroidSans.ttf",
    "/system/fonts/Roboto-Regular.ttf",
]

CATEGORY_PALETTES = {
    "roblox": ((7, 17, 26), (0, 245, 160), (0, 217, 245)),
    "gacha": ((14, 11, 28), (167, 139, 250), (56, 189, 248)),
    "mobile": ((20, 14, 10), (251, 191, 36), (0, 245, 160)),
}


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load the first available TrueType font at the requested size."""
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    """Wrap text into lines that fit within max_width pixels."""
    words = text.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        trial = f"{cur} {word}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_gradient_bg(width: int, height: int, base_rgb: tuple[int, int, int], accent1: tuple[int, int, int]) -> Image.Image:
    """Create a dark cyber gradient background with subtle grid lines."""
    img = Image.new("RGB", (width, height), base_rgb)
    draw = ImageDraw.Draw(img)
    for y in range(0, height, 6):
        blend = y / height
        r = int(base_rgb[0] * (1 - 0.35 * blend) + accent1[0] * 0.06 * (1 - blend))
        g = int(base_rgb[1] * (1 - 0.35 * blend) + accent1[1] * 0.06 * (1 - blend))
        b = int(base_rgb[2] * (1 - 0.25 * blend) + accent1[2] * 0.08 * (1 - blend))
        draw.line([(0, y), (width, y)], fill=(max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))), width=6)

    grid_color = (26, 38, 62)
    for x in range(0, width, 80):
        draw.line([(x, 0), (x, height)], fill=grid_color, width=1)
    for y in range(0, height, 80):
        draw.line([(0, y), (width, y)], fill=grid_color, width=1)
    return img


def generate_game_pin(game: dict[str, Any], out_path: Path, date_label: str, month_year: str) -> None:
    """Render a 1000x1500 vertical Pinterest Pin PNG for a game."""
    w, h = 1000, 1500
    base_rgb, accent1, accent2 = CATEGORY_PALETTES.get(game.get("category", "roblox"), CATEGORY_PALETTES["roblox"])
    img = draw_gradient_bg(w, h, base_rgb, accent1)
    draw = ImageDraw.Draw(img)

    f_badge = load_font(FONT_BOLD_CANDIDATES, 32)
    f_title = load_font(FONT_BOLD_CANDIDATES, 82)
    f_sub = load_font(FONT_BOLD_CANDIDATES, 40)
    f_big_num = load_font(FONT_BOLD_CANDIDATES, 96)
    f_label = load_font(FONT_BOLD_CANDIDATES, 34)
    f_code = load_font(FONT_BOLD_CANDIDATES, 38)
    f_reward = load_font(FONT_REG_CANDIDATES, 28)
    f_cta = load_font(FONT_BOLD_CANDIDATES, 36)

    # Outer accent frame
    draw.rounded_rectangle([36, 36, w - 36, h - 36], radius=42, outline=accent1, width=4)

    # Top verified pill
    badge_text = f"VERIFIED TODAY • {date_label.upper()}"
    draw.rounded_rectangle([78, 86, w - 78, 166], radius=40, fill=(14, 30, 44), outline=accent1, width=3)
    draw.text((w // 2, 126), badge_text, fill=accent1, font=f_badge, anchor="mm")

    # Game Title + "CODES"
    title_lines = wrap_text(draw, f"{game['name'].upper()} CODES", f_title, w - 160)[:2]
    y_cursor = 235
    for line in title_lines:
        draw.text((w // 2, y_cursor), line, fill=(244, 248, 255), font=f_title, anchor="mt")
        y_cursor += 96

    draw.text((w // 2, y_cursor + 12), f"{month_year.upper()} • {game['platform'].upper()}", fill=accent2, font=f_sub, anchor="mt")

    # Active count highlight card
    active = game.get("active", [])
    count = len(active)
    card_top = y_cursor + 92
    draw.rounded_rectangle([78, card_top, w - 78, card_top + 225], radius=32, fill=(17, 26, 46), outline=accent2, width=3)
    draw.text((w // 2, card_top + 82), str(count if count > 0 else "LIVE"), fill=accent1, font=f_big_num, anchor="mm")
    draw.text((w // 2, card_top + 172), "WORKING PROMO CODES AVAILABLE", fill=(226, 232, 240), font=f_label, anchor="mm")

    # Sample active rewards preview
    list_top = card_top + 265
    samples = active[:3]
    for idx, item in enumerate(samples):
        box_y = list_top + idx * 145
        draw.rounded_rectangle([78, box_y, w - 78, box_y + 122], radius=24, fill=(13, 21, 38), outline=(44, 62, 98), width=2)
        code = item.get("code", "")
        masked = code[:3] + "••••" + code[-2:] if len(code) > 5 else code
        reward = str(item.get("reward", "Free in-game rewards"))
        if len(reward) > 46:
            reward = reward[:43].rstrip() + "..."
        draw.text((112, box_y + 38), masked, fill=accent1, font=f_code, anchor="lm")
        draw.text((w - 112, box_y + 38), "ACTIVE", fill=accent2, font=f_reward, anchor="rm")
        draw.text((112, box_y + 88), reward, fill=(203, 213, 225), font=f_reward, anchor="lm")

    # Bottom CTA pill
    draw.rounded_rectangle([78, h - 220, w - 78, h - 102], radius=36, fill=accent1)
    draw.text((w // 2, h - 161), "CLAIM & COPY AT DAILYLOOTCODES.COM >>", fill=(4, 19, 17), font=f_cta, anchor="mm")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG", optimize=True)


def generate_og_banner(total_games: int, total_codes: int, date_label: str) -> None:
    """Render 1200x630 OpenGraph social share card for the homepage."""
    w, h = 1200, 630
    img = draw_gradient_bg(w, h, (7, 12, 22), (0, 245, 160))
    draw = ImageDraw.Draw(img)

    f_tag = load_font(FONT_BOLD_CANDIDATES, 28)
    f_h1 = load_font(FONT_BOLD_CANDIDATES, 68)
    f_sub = load_font(FONT_REG_CANDIDATES, 32)
    f_cta = load_font(FONT_BOLD_CANDIDATES, 32)

    draw.rounded_rectangle([28, 28, w - 28, h - 28], radius=32, outline=(0, 245, 160), width=4)
    draw.rounded_rectangle([72, 72, 620, 132], radius=30, fill=(14, 34, 46), outline=(0, 245, 160), width=2)
    draw.text((346, 102), f"AUTO-VERIFIED • {date_label.upper()}", fill=(0, 245, 160), font=f_tag, anchor="mm")

    draw.text((72, 185), "DAILYLOOTCODES.COM", fill=(248, 250, 252), font=f_h1, anchor="lt")
    draw.text((72, 275), f"{total_codes}+ Active Game Redeem Codes Across {total_games} Titles", fill=(56, 189, 248), font=f_sub, anchor="lt")
    draw.text((72, 330), "Blox Fruits • Genshin Impact • Fisch • Dress To Impress • WuWa & More", fill=(148, 163, 184), font=f_sub, anchor="lt")

    draw.rounded_rectangle([72, 435, 620, 520], radius=24, fill=(0, 245, 160))
    draw.text((346, 477), "REVEAL & CLAIM FREE REWARDS >>", fill=(4, 19, 17), font=f_cta, anchor="mm")

    OG_FILE.parent.mkdir(parents=True, exist_ok=True)
    img.save(OG_FILE, format="PNG", optimize=True)


def generate_favicons() -> None:
    """Generate root favicon.ico and 180x180 apple-touch-icon.png to eliminate browser 404s."""
    size = 180
    img = Image.new("RGBA", (size, size), (11, 17, 32, 255))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([8, 8, size - 8, size - 8], radius=38, fill=(11, 17, 32, 255), outline=(0, 245, 160, 255), width=6)
    diamond = [(62, 58), (118, 58), (136, 86), (90, 134), (44, 86)]
    draw.polygon(diamond, outline=(0, 217, 245, 255), fill=(14, 34, 46, 255), width=6)
    draw.line([(44, 86), (136, 86)], fill=(0, 245, 160, 255), width=5)
    draw.line([(74, 58), (90, 134)], fill=(0, 245, 160, 255), width=4)
    draw.line([(106, 58), (90, 134)], fill=(0, 245, 160, 255), width=4)

    img.save(ROOT / "apple-touch-icon.png", format="PNG", optimize=True)
    img.save(ROOT / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])


def main() -> None:
    """Generate Pinterest pins, OG banner, and favicons from data/codes-db.json."""
    if not DATA_FILE.exists():
        raise SystemExit(f"Missing {DATA_FILE}")
    db = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    games = db.get("games", {})
    now = dt.datetime.now(dt.timezone.utc)
    date_label = now.strftime("%b %d, %Y")
    month_year = now.strftime("%B %Y")

    total_codes = 0
    for slug, gdata in games.items():
        total_codes += len(gdata.get("active", []))
        generate_game_pin(gdata, PINS_DIR / f"{slug}.png", date_label, month_year)

    generate_og_banner(len(games), total_codes, date_label)
    generate_favicons()
    print(f"Generated {len(games)} Pinterest pins + favicons in {PINS_DIR} & {ROOT}")


if __name__ == "__main__":
    main()
