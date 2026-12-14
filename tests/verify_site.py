#!/usr/bin/env python3
"""Verify generated HTML, XML feeds, canonicals, and active code database."""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def assert_file(rel: str, min_len: int = 100) -> str:
    p = ROOT / rel
    assert p.exists(), f"Missing generated file: {rel}"
    text = p.read_text(encoding="utf-8")
    assert len(text.strip()) >= min_len, f"File unexpectedly small: {rel}"
    return text


def main() -> None:
    db_path = ROOT / "data" / "codes-db.json"
    assert db_path.exists(), "Missing data/codes-db.json"
    db = json.loads(db_path.read_text(encoding="utf-8"))
    games = db.get("games", {})
    assert len(games) >= 10, f"Expected >= 10 games, got {len(games)}"

    total_active = sum(len(g.get("active", [])) for g in games.values())
    assert total_active > 0, "Expected > 0 total active codes across games"

    home_html = assert_file("index.html")
    assert '<link rel="canonical" href="https://dailylootcodes.com/">' in home_html
    assert len(re.findall(r"<h1\b", home_html)) == 2, "Expected 1 page H1 + 1 dialog H1 on index.html"

    for slug in games:
        page_html = assert_file(f"games/{slug}/index.html")
        assert f'href="https://dailylootcodes.com/games/{slug}/"' in page_html, f"Bad canonical on {slug}"
        assert 'application/ld+json' in page_html, f"Missing JSON-LD on {slug}"
        assert 'id="claim-dialog"' in page_html, f"Missing claim dialog on {slug}"
        assert (ROOT / "pins" / f"{slug}.png").exists(), f"Missing pin image for {slug}"

    assert (ROOT / "assets" / "og-banner.png").exists(), "Missing assets/og-banner.png"

    for hub_slug in ["new-codes", "roblox-codes", "gacha-codes", "mobile-codes", "gaming-codes-statistics-2026"]:
        hub_html = assert_file(f"{hub_slug}/index.html")
        assert f'href="https://dailylootcodes.com/{hub_slug}/"' in hub_html, f"Bad canonical on {hub_slug}"
        assert 'application/ld+json' in hub_html, f"Missing JSON-LD on {hub_slug}"

    for static_rel in ["about/index.html", "privacy-policy/index.html", "terms/index.html", "contact/index.html", "404.html", "README.md"]:
        assert_file(static_rel)

    sitemap = assert_file("sitemap.xml")
    ET.fromstring(sitemap)
    feed = assert_file("feed.xml")
    ET.fromstring(feed)
    pin_feed = assert_file("pinterest-feed.xml")
    ET.fromstring(pin_feed)
    assert_file("robots.txt", min_len=30)
    assert_file("llms.txt", min_len=50)
    assert_file("manifest.json", min_len=50)

    print(f"PASS: {len(games)} game pages, {total_active} active codes, valid XML/HTML/canonicals.")


if __name__ == "__main__":
    main()
