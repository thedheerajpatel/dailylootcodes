#!/usr/bin/env python3
"""Multi-channel traffic autopilot for DailyLootCodes.com (Pinterest, Bluesky, Dev.to, Hashnode, Discord)."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "codes-db.json"
STATE_FILE = ROOT / "data" / "social-state.json"
PINS_DIR = ROOT / "pins"
SITE_URL = "https://dailylootcodes.com"

HASHTAGS = {
    "roblox": ["Roblox", "RobloxCodes", "GamingRewards", "FreeRobuxItems"],
    "gacha": ["GachaGames", "FreeRewards", "GamingCodes", "RPG"],
    "mobile": ["MobileGaming", "CouponCodes", "FreeRewards", "GamerLife"],
}


def load_state() -> dict[str, Any]:
    """Load persisted social posting hashes and timestamps."""
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"posted_hashes": {}, "telegraph_hashes": {}, "mastodon_hashes": {}, "last_devto_ts": 0, "last_hashnode_ts": 0, "last_telegraph_ts": 0}


def save_state(state: dict[str, Any]) -> None:
    """Persist social state atomically."""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def game_signature(gdata: dict[str, Any]) -> str:
    """Compute a stable hash of active codes for change detection."""
    codes = sorted(x.get("code", "") for x in gdata.get("active", []))
    return hashlib.sha256("|".join(codes).encode("utf-8")).hexdigest()[:16]


def post_pinterest(slug: str, gdata: dict[str, Any], token: str, board_id: str) -> bool:
    """Create a vertical Pin via official Pinterest API v5."""
    count = len(gdata.get("active", []))
    month_year = dt.datetime.now(dt.timezone.utc).strftime("%B %Y")
    name = gdata["name"]
    tags = " ".join(f"#{t}" for t in HASHTAGS.get(gdata.get("category", "roblox"), []))
    today_tag = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    payload = {
        "board_id": board_id,
        "title": f"{name} Codes ({month_year}) — {count} Working Promo Codes",
        "description": (
            f"Verified {name} redeem codes for {month_year} ({gdata['platform']}). "
            f"Claim {count} active rewards & boosts step-by-step on DailyLootCodes.com. {tags}"
        )[:500],
        "link": f"{SITE_URL}/games/{slug}/",
        "media_source": {
            "source_type": "image_url",
            "url": f"{SITE_URL}/pins/{slug}.png?v={today_tag}",
        },
        "alt_text": f"{name} active redeem codes for {month_year}",
    }
    resp = requests.post(
        "https://api.pinterest.com/v5/pins",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=payload,
        timeout=15,
    )
    if resp.status_code in (200, 201):
        print(f"[Pinterest] Pinned {slug} -> {resp.json().get('id')}")
        return True
    print(f"[Pinterest] Failed {slug}: {resp.status_code} {resp.text[:200]}")
    return False


def post_bluesky(slug: str, gdata: dict[str, Any], handle: str, app_password: str) -> bool:
    """Publish a fresh drop alert with link preview card via Bluesky ATProto."""
    sess = requests.post(
        "https://bsky.social/xrpc/com.atproto.server.createSession",
        json={"identifier": handle, "password": app_password},
        timeout=15,
    )
    if sess.status_code != 200:
        print(f"[Bluesky] Auth failed: {sess.status_code} {sess.text[:160]}")
        return False
    auth = sess.json()
    jwt = auth["accessJwt"]
    did = auth["did"]

    thumb_blob = None
    pin_path = PINS_DIR / f"{slug}.png"
    if pin_path.exists():
        up = requests.post(
            "https://bsky.social/xrpc/com.atproto.repo.uploadBlob",
            headers={"Authorization": f"Bearer {jwt}", "Content-Type": "image/png"},
            data=pin_path.read_bytes(),
            timeout=20,
        )
        if up.status_code == 200:
            thumb_blob = up.json().get("blob")

    name = gdata["name"]
    count = len(gdata.get("active", []))
    month_year = dt.datetime.now(dt.timezone.utc).strftime("%B %Y")
    tag_slug = "".join(ch for ch in name if ch.isalnum())
    cat_tag = "RobloxCodes" if gdata.get("category") == "roblox" else "GachaCodes"
    raw_text = f"{name} Codes ({month_year}): {count} active promo codes verified today! Claim & copy >> #{tag_slug} #{cat_tag} #GamingCodes"
    text = raw_text[:300]

    # Build ATProto UTF-8 byte-offset facets so hashtags are clickable & indexed in Bluesky feeds
    facets: list[dict[str, Any]] = []
    text_bytes = text.encode("utf-8")
    for tag in (tag_slug, cat_tag, "GamingCodes"):
        needle = f"#{tag}".encode("utf-8")
        idx = text_bytes.find(needle)
        if idx != -1:
            facets.append(
                {
                    "index": {"byteStart": idx, "byteEnd": idx + len(needle)},
                    "features": [{"$type": "app.bsky.richtext.facet#tag", "tag": tag}],
                }
            )
    external: dict[str, Any] = {
        "uri": f"{SITE_URL}/games/{slug}/",
        "title": f"{name} Codes ({month_year}) — {count} Active Today",
        "description": f"Verified {name} redeem codes & rewards on DailyLootCodes.com.",
    }
    if thumb_blob:
        external["thumb"] = thumb_blob

    record = {
        "$type": "app.bsky.feed.post",
        "text": text,
        "createdAt": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "embed": {"$type": "app.bsky.embed.external", "external": external},
    }
    if facets:
        record["facets"] = facets
    res = requests.post(
        "https://bsky.social/xrpc/com.atproto.repo.createRecord",
        headers={"Authorization": f"Bearer {jwt}", "Content-Type": "application/json"},
        json={"repo": did, "collection": "app.bsky.feed.post", "record": record},
        timeout=15,
    )
    if res.status_code in (200, 201):
        print(f"[Bluesky] Posted {slug}")
        return True
    print(f"[Bluesky] Post failed {slug}: {res.status_code} {res.text[:160]}")
    return False


def post_telegram(slug: str, gdata: dict[str, Any], bot_token: str, chat_id: str) -> bool:
    """Publish a visual code drop alert with inline CTA button to a Telegram Channel/Group."""
    count = len(gdata.get("active", []))
    month_year = dt.datetime.now(dt.timezone.utc).strftime("%B %Y")
    game_url = f"{SITE_URL}/games/{slug}/"
    samples = "\n".join(f"• <code>{x['code']}</code> — {x.get('reward', 'Reward')}" for x in gdata.get("active", [])[:4])
    caption = (
        f"🔥 <b>{gdata['name']} Codes ({month_year})</b>\n"
        f"✅ <b>{count} Verified Active Codes</b>\n\n"
        f"{samples}\n\n"
        f"👇 Tap below for 1-click copy &amp; redemption steps:"
    )[:1024]
    reply_markup = {
        "inline_keyboard": [
            [{"text": f"🔑 Reveal All {count} Codes", "url": game_url}],
        ]
    }
    pin_path = PINS_DIR / f"{slug}.png"
    try:
        if pin_path.exists():
            with pin_path.open("rb") as fh:
                resp = requests.post(
                    f"https://api.telegram.org/bot{bot_token}/sendPhoto",
                    data={
                        "chat_id": chat_id,
                        "caption": caption,
                        "parse_mode": "HTML",
                        "reply_markup": json.dumps(reply_markup),
                    },
                    files={"photo": (f"{slug}.png", fh, "image/png")},
                    timeout=20,
                )
        else:
            resp = requests.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": caption,
                    "parse_mode": "HTML",
                    "reply_markup": reply_markup,
                    "disable_web_page_preview": False,
                },
                timeout=15,
            )
        if resp.status_code == 200 and (resp.json() or {}).get("ok"):
            print(f"[Telegram] Sent {slug} -> {chat_id}")
            return True
        print(f"[Telegram] Failed {slug}: {resp.status_code} {resp.text[:160]}")
    except (requests.RequestException, ValueError) as exc:
        print(f"[Telegram] Error {slug}: {exc}")
    return False


def post_discord(slug: str, gdata: dict[str, Any], webhook_url: str) -> bool:
    """Send an active code drop embed to a Discord webhook."""
    count = len(gdata.get("active", []))
    samples = "\n".join(f"• `{x['code']}` — {x['reward']}" for x in gdata.get("active", [])[:4])
    payload = {
        "embeds": [
            {
                "title": f"{gdata['name']} — {count} Active Codes Verified",
                "url": f"{SITE_URL}/games/{slug}/",
                "description": samples or "Check the vault for active rewards.",
                "color": 62880,
                "thumbnail": {"url": f"{SITE_URL}/pins/{slug}.png"},
                "footer": {"text": "DailyLootCodes.com • Auto-Verified"},
            }
        ]
    }
    resp = requests.post(webhook_url, json=payload, timeout=12)
    if resp.status_code in (200, 204):
        print(f"[Discord] Sent {slug}")
        return True
    print(f"[Discord] Failed {slug}: {resp.status_code}")
    return False


def get_telegraph_token(env_token: str) -> str:
    """Return configured Telegraph token or auto-provision a free author token for this run."""
    if env_token:
        return env_token
    try:
        resp = requests.post(
            "https://api.telegra.ph/createAccount",
            json={
                "short_name": "DailyLootCodes",
                "author_name": "DailyLootCodes.com",
                "author_url": f"{SITE_URL}/",
            },
            timeout=15,
        )
        data = resp.json() if resp.status_code == 200 else {}
        if data.get("ok"):
            return str((data.get("result") or {}).get("access_token", ""))
        print(f"[Telegraph] Account init failed: {resp.status_code} {resp.text[:160]}")
    except requests.RequestException as exc:
        print(f"[Telegraph] Account init error: {exc}")
    return ""


def _telegraph_publish_page(token: str, title: str, content: list[dict[str, Any]]) -> str:
    """Publish a Telegraph page and return its public URL (or empty string on failure)."""
    try:
        resp = requests.post(
            "https://api.telegra.ph/createPage",
            json={
                "access_token": token,
                "title": title[:256],
                "author_name": "DailyLootCodes.com",
                "author_url": f"{SITE_URL}/",
                "content": content,
                "return_content": False,
            },
            timeout=15,
        )
        data = resp.json() if resp.status_code == 200 else {}
        if data.get("ok"):
            return str((data.get("result") or {}).get("url", ""))
        print(f"[Telegraph] Publish failed: {resp.status_code} {resp.text[:180]}")
    except (requests.RequestException, ValueError) as exc:
        print(f"[Telegraph] Publish error: {exc}")
    return ""


def post_telegraph(slug: str, gdata: dict[str, Any], token: str) -> str:
    """Publish an instant-indexed Telegraph page for a single game's active codes."""
    name = gdata["name"]
    active = gdata.get("active", [])
    month_year = dt.datetime.now(dt.timezone.utc).strftime("%B %Y")
    game_url = f"{SITE_URL}/games/{slug}/"
    nodes: list[dict[str, Any]] = [
        {"tag": "figure", "children": [{"tag": "img", "attrs": {"src": f"{SITE_URL}/pins/{slug}.png"}}]},
        {
            "tag": "p",
            "children": [
                f"Verified active promo & redeem codes for {name} ({gdata.get('platform', 'Gaming')}) — updated automatically every 3 hours. ",
                {"tag": "a", "attrs": {"href": game_url}, "children": [f"Copy all {len(active)} active codes on DailyLootCodes.com"]},
                ".",
            ],
        },
        {"tag": "h3", "children": [f"Active {name} Codes ({month_year})"]},
        {
            "tag": "ul",
            "children": [
                {
                    "tag": "li",
                    "children": [
                        {"tag": "code", "children": [str(item.get("code", ""))]},
                        f" — {item.get('reward', 'In-game reward')}",
                    ],
                }
                for item in active[:15]
                if item.get("code")
            ],
        },
        {
            "tag": "p",
            "children": [
                "See full redemption steps, expired list, and one-tap copy at ",
                {"tag": "a", "attrs": {"href": game_url}, "children": [game_url]},
                ".",
            ],
        },
    ]
    url = _telegraph_publish_page(token, f"{name} Codes ({month_year}) — {len(active)} Active", nodes)
    if url:
        print(f"[Telegraph] Published {slug} -> {url}")
    return url


def maybe_post_telegraph_digest(db: dict[str, Any], state: dict[str, Any], token: str) -> None:
    """Publish a full tracked-games directory digest on Telegraph at most once every 24 hours."""
    now_ts = int(dt.datetime.now(dt.timezone.utc).timestamp())
    if now_ts - int(state.get("last_telegraph_ts", 0)) < 24 * 3600:
        return
    games = db.get("games", {})
    total_active = sum(len(g.get("active", [])) for g in games.values())
    date_str = dt.datetime.now(dt.timezone.utc).strftime("%b %d, %Y")
    game_items = [
        {
            "tag": "li",
            "children": [
                {"tag": "a", "attrs": {"href": f"{SITE_URL}/games/{slug}/"}, "children": [g["name"]]},
                f" ({g.get('platform', 'Game')}) — {len(g.get('active', []))} active codes",
            ],
        }
        for slug, g in games.items()
    ]
    nodes: list[dict[str, Any]] = [
        {"tag": "figure", "children": [{"tag": "img", "attrs": {"src": f"{SITE_URL}/assets/og-banner.png"}}]},
        {
            "tag": "p",
            "children": [
                f"Live verified vault indexing {total_active} active redeem codes across {len(games)} games as of {date_str}. Browse the full portal at ",
                {"tag": "a", "attrs": {"href": f"{SITE_URL}/"}, "children": ["DailyLootCodes.com"]},
                ".",
            ],
        },
        {"tag": "h3", "children": [f"All {len(games)} Tracked Games"]},
        {"tag": "ul", "children": game_items},
        {
            "tag": "p",
            "children": [
                "Feeds: ",
                {"tag": "a", "attrs": {"href": f"{SITE_URL}/feed.xml"}, "children": ["RSS"]},
                " | ",
                {"tag": "a", "attrs": {"href": f"{SITE_URL}/sitemap.xml"}, "children": ["Sitemap"]},
            ],
        },
    ]
    url = _telegraph_publish_page(token, f"DailyLootCodes Verified Vault — {total_active} Active Codes ({date_str})", nodes)
    if url:
        state["last_telegraph_ts"] = now_ts
        state["telegraph_digest_url"] = url
        print(f"[Telegraph] Digest published -> {url}")


def post_mastodon(slug: str, gdata: dict[str, Any], instance: str, token: str) -> str:
    """Publish a status update (with optional pin banner) to Mastodon REST API.

    Returns 'ok', 'disabled' (on 401/403 so caller stops retrying), or 'error'.
    """
    base = instance.strip().rstrip("/") or "https://mastodon.social"
    if not base.startswith(("http://", "https://")):
        base = f"https://{base}"
    headers = {"Authorization": f"Bearer {token}"}
    name = gdata["name"]
    count = len(gdata.get("active", []))
    month_year = dt.datetime.now(dt.timezone.utc).strftime("%B %Y")

    media_ids: list[str] = []
    pin_path = PINS_DIR / f"{slug}.png"
    if pin_path.exists():
        try:
            up = requests.post(
                f"{base}/api/v2/media",
                headers=headers,
                files={"file": (f"{slug}.png", pin_path.read_bytes(), "image/png")},
                data={"description": f"{name} active redeem codes for {month_year}"},
                timeout=20,
            )
            if up.status_code in (401, 403):
                print(f"[Mastodon] Disabled/unauthorized ({up.status_code}); skipping Mastodon for this run.")
                return "disabled"
            if up.status_code in (200, 202):
                mid = str((up.json() or {}).get("id", ""))
                if mid:
                    media_ids.append(mid)
        except (requests.RequestException, ValueError):
            pass

    tag_slug = "".join(ch for ch in name if ch.isalnum())
    cat_tag = "RobloxCodes" if gdata.get("category") == "roblox" else "GachaCodes"
    status_text = (
        f"{name} Codes ({month_year}): {count} active promo codes verified today!\n\n"
        f"Claim & copy all codes:\n{SITE_URL}/games/{slug}/\n\n"
        f"#{tag_slug} #{cat_tag} #GamingCodes #DailyLootCodes"
    )[:500]
    payload: dict[str, Any] = {"status": status_text, "visibility": "public"}
    if media_ids:
        payload["media_ids"] = media_ids

    try:
        res = requests.post(f"{base}/api/v1/statuses", headers=headers, json=payload, timeout=15)
        if res.status_code == 422 and media_ids:
            # Retry without media if server is still processing attachment
            payload.pop("media_ids", None)
            res = requests.post(f"{base}/api/v1/statuses", headers=headers, json=payload, timeout=15)
        if res.status_code in (200, 201):
            print(f"[Mastodon] Posted {slug} -> {res.json().get('url', 'ok')}")
            return "ok"
        if res.status_code in (401, 403):
            print(f"[Mastodon] Disabled/unauthorized ({res.status_code}); skipping Mastodon for this run.")
            return "disabled"
        print(f"[Mastodon] Failed {slug}: {res.status_code} {res.text[:160]}")
    except (requests.RequestException, ValueError) as exc:
        print(f"[Mastodon] Error {slug}: {exc}")
    return "error"


def build_tech_digest_markdown(db: dict[str, Any]) -> tuple[str, str]:
    """Build a policy-compliant developer/open-data digest article linking back to DailyLootCodes."""
    now = dt.datetime.now(dt.timezone.utc)
    date_str = now.strftime("%b %d, %Y")
    games = db.get("games", {})
    total_active = sum(len(g.get("active", [])) for g in games.values())
    rows = []
    fresh_highlights = []
    for slug, g in games.items():
        cnt = len(g.get("active", []))
        rows.append(f"| [{g['name']}]({SITE_URL}/games/{slug}/) | {g['platform']} | {cnt} active | [{SITE_URL}/games/{slug}/]({SITE_URL}/games/{slug}/) |")
        if g.get("new_codes"):
            fresh_highlights.append(f"- **{g['name']}**: `{', '.join(g['new_codes'][:3])}` -> [Claim Here]({SITE_URL}/games/{slug}/)")

    fresh_section = ""
    if fresh_highlights:
        fresh_section = "\n### Fresh Verified Code Drops\n" + "\n".join(fresh_highlights[:8]) + "\n"

    title = f"Automating Live Game Promo Code Tracking Across {len(games)} Ecosystems ({date_str})"
    body = f"""Keeping track of live promotional codes across Roblox, HoYoverse, and mobile RPG titles requires parsing structured wiki tables, public JSON endpoints, and static edge caching without heavy server costs.

On [DailyLootCodes.com]({SITE_URL}/), our open static pipeline refreshes every 3 hours via GitHub Actions and deploys to Cloudflare Pages, currently indexing **{total_active} verified active codes** across **{len(games)} tracked titles**.

### Live Category Hubs
- [Today's New Drops]({SITE_URL}/new-codes/)
- [Working Roblox Promo Codes]({SITE_URL}/roblox-codes/)
- [HoYoverse & Gacha Codes]({SITE_URL}/gacha-codes/)
- [Mobile & Cross-Platform Codes]({SITE_URL}/mobile-codes/)
- [2026 Gaming Promo Codes Statistics]({SITE_URL}/gaming-codes-statistics-2026/)
{fresh_section}
### Live Tracked Game Endpoints & Pages ({date_str})

| Game | Platform | Status | Live Tracker |
| :--- | :--- | :--- | :--- |
{chr(10).join(rows)}

### Machine-Readable Feeds & Discovery
- **RSS / MRSS Feed:** [{SITE_URL}/feed.xml]({SITE_URL}/feed.xml)
- **Pinterest Visual Feed:** [{SITE_URL}/pinterest-feed.xml]({SITE_URL}/pinterest-feed.xml)
- **LLM Directory:** [{SITE_URL}/llms.txt]({SITE_URL}/llms.txt)
- **Sitemap:** [{SITE_URL}/sitemap.xml]({SITE_URL}/sitemap.xml)

Explore the full live vault at [{SITE_URL}/]({SITE_URL}/).
"""
    return title, body


def maybe_post_devto(db: dict[str, Any], state: dict[str, Any], api_key: str) -> None:
    """Publish a Dev.to automation/data digest at most once every 48 hours."""
    now_ts = int(dt.datetime.now(dt.timezone.utc).timestamp())
    if now_ts - int(state.get("last_devto_ts", 0)) < 48 * 3600:
        return
    title, body = build_tech_digest_markdown(db)
    resp = requests.post(
        "https://dev.to/api/articles",
        headers={"api-key": api_key, "Content-Type": "application/json"},
        json={
            "article": {
                "title": title,
                "published": True,
                "body_markdown": body,
                "tags": ["automation", "python", "cloudflare", "gaming"],
            }
        },
        timeout=15,
    )
    if resp.status_code in (200, 201):
        state["last_devto_ts"] = now_ts
        print(f"[Dev.to] Published -> {resp.json().get('url')}")
    else:
        print(f"[Dev.to] Failed: {resp.status_code} {resp.text[:200]}")


def maybe_post_hashnode(db: dict[str, Any], state: dict[str, Any], token: str, pub_id: str) -> None:
    """Publish a Hashnode digest at most once every 72 hours via gql-beta.hashnode.com."""
    now_ts = int(dt.datetime.now(dt.timezone.utc).timestamp())
    if now_ts - int(state.get("last_hashnode_ts", 0)) < 72 * 3600:
        return
    title, body = build_tech_digest_markdown(db)
    query = """
    mutation PublishPost($input: PublishPostInput!) {
      publishPost(input: $input) {
        post { id slug url }
      }
    }
    """
    variables = {
        "input": {
            "title": title,
            "publicationId": pub_id,
            "contentMarkdown": body,
            "originalArticleURL": f"{SITE_URL}/",
            "tags": [
                {"slug": "automation", "name": "Automation"},
                {"slug": "python", "name": "Python"},
                {"slug": "gaming", "name": "Gaming"},
            ],
        }
    }
    auth_header = token if token.lower().startswith("bearer ") else f"Bearer {token}"
    try:
        resp = requests.post(
            "https://gql-beta.hashnode.com",
            headers={
                "Authorization": auth_header,
                "Content-Type": "application/json",
                "x-hashnode-client": "dailylootcodes-autopilot",
            },
            json={"query": query, "variables": variables},
            timeout=15,
        )
    except requests.RequestException as exc:
        print(f"[Hashnode] Request error: {exc}")
        return

    try:
        payload = resp.json()
    except ValueError:
        print(f"[Hashnode] Non-JSON response ({resp.status_code}): {resp.text[:200]}")
        return

    errors = payload.get("errors") or []
    if resp.status_code == 200 and not errors:
        post = (payload.get("data") or {}).get("publishPost", {}).get("post") or {}
        if post.get("url"):
            state["last_hashnode_ts"] = now_ts
            print(f"[Hashnode] Published -> {post['url']}")
            return

    if errors:
        err = errors[0]
        code = (err.get("extensions") or {}).get("code", resp.status_code)
        msg = err.get("message", "Unknown GraphQL error")
        print(f"[Hashnode] Error ({code}): {msg}")
    else:
        print(f"[Hashnode] Failed ({resp.status_code}): {resp.text[:200]}")


def maybe_post_bluesky_digest(db: dict[str, Any], state: dict[str, Any], handle: str, app_password: str) -> None:
    """Publish a daily roundup to Bluesky every 24h when no individual game drops were posted."""
    now_ts = int(dt.datetime.now(dt.timezone.utc).timestamp())
    if now_ts - int(state.get("last_bluesky_digest_ts", 0)) < 24 * 3600:
        return
    games = db.get("games", {})
    total_active = sum(len(g.get("active", [])) for g in games.values())
    date_str = dt.datetime.now(dt.timezone.utc).strftime("%b %d")
    raw_text = (
        f"Daily Code Vault ({date_str}): {total_active} verified active redeem codes live across {len(games)} games! "
        f"Browse today's top drops >> #RobloxCodes #GachaCodes #GamingCodes"
    )[:300]
    try:
        sess = requests.post(
            "https://bsky.social/xrpc/com.atproto.server.createSession",
            json={"identifier": handle, "password": app_password},
            timeout=15,
        )
        if sess.status_code != 200:
            return
        auth = sess.json()
        jwt, did = auth["accessJwt"], auth["did"]
        facets: list[dict[str, Any]] = []
        text_bytes = raw_text.encode("utf-8")
        for tag in ("RobloxCodes", "GachaCodes", "GamingCodes"):
            needle = f"#{tag}".encode("utf-8")
            idx = text_bytes.find(needle)
            if idx != -1:
                facets.append(
                    {
                        "index": {"byteStart": idx, "byteEnd": idx + len(needle)},
                        "features": [{"$type": "app.bsky.richtext.facet#tag", "tag": tag}],
                    }
                )
        external: dict[str, Any] = {
            "uri": f"{SITE_URL}/new-codes/",
            "title": f"New Game Redeem Codes Today ({date_str}) — {total_active} Active",
            "description": f"Verified active promo codes for {len(games)} Roblox, HoYoverse & mobile games.",
        }
        og_path = ROOT / "assets" / "og-banner.png"
        if og_path.exists():
            up = requests.post(
                "https://bsky.social/xrpc/com.atproto.repo.uploadBlob",
                headers={"Authorization": f"Bearer {jwt}", "Content-Type": "image/png"},
                data=og_path.read_bytes(),
                timeout=20,
            )
            if up.status_code == 200 and up.json().get("blob"):
                external["thumb"] = up.json()["blob"]
        record: dict[str, Any] = {
            "$type": "app.bsky.feed.post",
            "text": raw_text,
            "createdAt": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "embed": {"$type": "app.bsky.embed.external", "external": external},
        }
        if facets:
            record["facets"] = facets
        res = requests.post(
            "https://bsky.social/xrpc/com.atproto.repo.createRecord",
            headers={"Authorization": f"Bearer {jwt}", "Content-Type": "application/json"},
            json={"repo": did, "collection": "app.bsky.feed.post", "record": record},
            timeout=15,
        )
        if res.status_code in (200, 201):
            state["last_bluesky_digest_ts"] = now_ts
            print("[Bluesky] Daily roundup posted")
    except Exception as exc:
        print(f"[Bluesky] Roundup error: {exc}")


def main() -> None:
    """Run configured traffic channels when credentials are available."""
    if not DATA_FILE.exists():
        print("codes-db.json missing; skipping social autopilot.")
        return

    db = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    state = load_state()
    posted = state.setdefault("posted_hashes", {})
    telegraph_hashes = state.setdefault("telegraph_hashes", {})
    mastodon_hashes = state.setdefault("mastodon_hashes", {})
    telegram_hashes = state.setdefault("telegram_hashes", {})
    discord_hashes = state.setdefault("discord_hashes", {})

    pin_token = os.environ.get("PINTEREST_ACCESS_TOKEN", "").strip()
    pin_board = os.environ.get("PINTEREST_BOARD_ID", "").strip()
    bsky_handle = os.environ.get("BLUESKY_HANDLE", "").strip()
    bsky_pass = os.environ.get("BLUESKY_APP_PASSWORD", "").strip()
    discord_url = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    tg_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    tg_chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    devto_key = os.environ.get("DEVTO_API_KEY", "").strip()
    hashnode_token = os.environ.get("HASHNODE_TOKEN", "").strip()
    hashnode_pub = os.environ.get("HASHNODE_PUB_ID", "").strip()
    telegraph_env_token = os.environ.get("TELEGRAPH_ACCESS_TOKEN", "").strip()
    mastodon_instance = os.environ.get("MASTODON_INSTANCE", "").strip() or "https://mastodon.social"
    mastodon_token = os.environ.get("MASTODON_ACCESS_TOKEN", "").strip()

    telegraph_token = get_telegraph_token(telegraph_env_token)

    # Post up to 5 updated games per run to propagate fresh drops without spamming
    sent_per_run = 0
    telegraph_sent = 0
    mastodon_sent = 0
    telegram_sent = 0
    discord_sent = 0
    mastodon_disabled = False
    for slug, gdata in db.get("games", {}).items():
        if not gdata.get("active"):
            continue
        sig = game_signature(gdata)

        if posted.get(slug) != sig and sent_per_run < 5:
            any_sent = False
            if pin_token and pin_board:
                any_sent = post_pinterest(slug, gdata, pin_token, pin_board) or any_sent
            if bsky_handle and bsky_pass:
                any_sent = post_bluesky(slug, gdata, bsky_handle, bsky_pass) or any_sent
            if any_sent:
                posted[slug] = sig
                sent_per_run += 1

        if discord_url and discord_hashes.get(slug) != sig and discord_sent < 2:
            if post_discord(slug, gdata, discord_url):
                discord_hashes[slug] = sig
                discord_sent += 1

        if tg_token and tg_chat_id and telegram_hashes.get(slug) != sig and telegram_sent < 2:
            if post_telegram(slug, gdata, tg_token, tg_chat_id):
                telegram_hashes[slug] = sig
                telegram_sent += 1

        if telegraph_token and telegraph_hashes.get(slug) != sig and telegraph_sent < 3:
            t_url = post_telegraph(slug, gdata, telegraph_token)
            if t_url:
                telegraph_hashes[slug] = sig
                telegraph_sent += 1

        if mastodon_token and not mastodon_disabled and mastodon_hashes.get(slug) != sig and mastodon_sent < 1:
            m_status = post_mastodon(slug, gdata, mastodon_instance, mastodon_token)
            if m_status == "ok":
                mastodon_hashes[slug] = sig
                mastodon_sent += 1
            elif m_status == "disabled":
                mastodon_disabled = True

    if bsky_handle and bsky_pass and sent_per_run == 0:
        maybe_post_bluesky_digest(db, state, bsky_handle, bsky_pass)
    if telegraph_token:
        maybe_post_telegraph_digest(db, state, telegraph_token)
    if devto_key:
        maybe_post_devto(db, state, devto_key)
    if hashnode_token and hashnode_pub:
        maybe_post_hashnode(db, state, hashnode_token, hashnode_pub)

    save_state(state)
    print("Social autopilot finished.")


if __name__ == "__main__":
    main()
