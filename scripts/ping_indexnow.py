#!/usr/bin/env python3
"""Optional IndexNow ping for DailyLootCodes.com after automated builds."""

from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_HOST = "dailylootcodes.com"
DATA_FILE = ROOT / "data" / "codes-db.json"


def ping_websub(feed_url: str) -> None:
    """Notify Google PubSubHubbub WebSub hub when RSS/MRSS feeds update."""
    body = urllib.parse.urlencode({"hub.mode": "publish", "hub.url": feed_url}).encode("utf-8")
    req = urllib.request.Request(
        "https://pubsubhubbub.appspot.com/",
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            print(f"WebSub ({feed_url}): {resp.status}")
    except Exception as exc:
        print(f"WebSub warning ({feed_url}):", exc)


def main() -> None:
    """Ping WebSub hubs and IndexNow if INDEXNOW_KEY env var is configured."""
    ping_websub(f"https://{SITE_HOST}/feed.xml")
    ping_websub(f"https://{SITE_HOST}/pinterest-feed.xml")

    key = os.environ.get("INDEXNOW_KEY", "").strip()
    if not key:
        print("INDEXNOW_KEY not set; skipping IndexNow ping.")
        return

    urls = [
        f"https://{SITE_HOST}/",
        f"https://{SITE_HOST}/new-codes/",
        f"https://{SITE_HOST}/roblox-codes/",
        f"https://{SITE_HOST}/gacha-codes/",
        f"https://{SITE_HOST}/mobile-codes/",
        f"https://{SITE_HOST}/gaming-codes-statistics-2026/",
    ]
    if DATA_FILE.exists():
        db = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        for slug in db.get("games", {}):
            urls.append(f"https://{SITE_HOST}/games/{slug}/")

    payload = json.dumps({
        "host": SITE_HOST,
        "key": key,
        "keyLocation": f"https://{SITE_HOST}/{key}.txt",
        "urlList": urls[:50],
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=payload,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            print("IndexNow status:", resp.status)
    except Exception as exc:
        print("IndexNow ping warning:", exc)


if __name__ == "__main__":
    main()
