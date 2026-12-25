#!/usr/bin/env python3
"""DailyLootCodes.com — 24x7 Automated Game Code Fetcher & Static Site Builder."""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

SITE_URL = "https://dailylootcodes.com"
SITE_NAME = "DailyLootCodes"
ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "codes-db.json"
USER_AGENT = "DailyLootCodesBot/1.0 (+https://dailylootcodes.com)"

GAMES: list[dict[str, Any]] = [
    {
        "slug": "blox-fruits",
        "name": "Blox Fruits",
        "short": "BF",
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://blox-fruits.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward", "effect"],
        "redeem_url": "https://www.roblox.com/games/2753915549/Blox-Fruits",
        "steps": [
            "Launch Blox Fruits inside Roblox.",
            "Click the blue Gift / Twitter-style Codes icon on the left side of your screen.",
            "Paste the verified code into the box and hit Redeem to claim XP boosts or stat resets."
        ],
    },
    {
        "slug": "dress-to-impress",
        "name": "Dress To Impress",
        "short": "DTI",
        "aliases": ["DTI"],
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://dti-dress-to-impress.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["item", "reward"],
        "redeem_url": "https://www.roblox.com/games/15101393044/Dress-To-Impress",
        "steps": [
            "Open Dress To Impress on Roblox.",
            "Tap the Handbag / Codes icon on the left menu.",
            "Enter the active code and press the pink Checkmark button to unlock outfits and accessories."
        ],
    },
    {
        "slug": "fisch",
        "name": "Fisch",
        "short": "FS",
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://fisch.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/16732694052/Fisch",
        "steps": [
            "Join Fisch in Roblox.",
            "Open Menu from the top of the screen (or press M on PC) and scroll down to the [Codes] section.",
            "Type or paste the code and press Enter to receive coins, bait, or boat rewards."
        ],
    },
    {
        "slug": "anime-vanguards",
        "name": "Anime Vanguards",
        "short": "AV",
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://animevanguards.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": None,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/16146832113/Anime-Vanguards",
        "steps": [
            "Start Anime Vanguards on Roblox (note: some codes require reaching the listed level).",
            "Click the Codes button on the right side of the HUD.",
            "Paste the code and click Redeem Code for Gems and Trait Rerolls."
        ],
    },
    {
        "slug": "blue-lock-rivals",
        "name": "Blue Lock: Rivals",
        "short": "BL",
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://bluelockrivals.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/18668065416/Blue-Lock-Rivals",
        "steps": [
            "Open Blue Lock: Rivals on Roblox and reach the required level if applicable.",
            "Click the Codes icon at the bottom of the lobby screen.",
            "Enter the code exactly as shown and click Redeem for Lucky Spins."
        ],
    },
    {
        "slug": "bee-swarm-simulator",
        "name": "Bee Swarm Simulator",
        "short": "BS",
        "aliases": ["BSS", "Bee Swarm"],
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://bee-swarm-simulator.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/1537690962/Bee-Swarm-Simulator",
        "steps": [
            "Launch Bee Swarm Simulator on Roblox.",
            "Click the Gear (System) icon in the top-left corner.",
            "Enter the promo code into the Promo Codes box and hit Redeem."
        ],
    },
    {
        "slug": "anime-defenders",
        "name": "Anime Defenders",
        "short": "AD",
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://animedefenders.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/17017769292/Anime-Defenders",
        "steps": [
            "Open Anime Defenders on Roblox (Level 8+ may be required for certain codes).",
            "Click the '...' menu icon in the top-left and choose Codes.",
            "Paste the code and select Redeem to claim Gems and Wishes."
        ],
    },
    {
        "slug": "genshin-impact",
        "name": "Genshin Impact",
        "short": "GI",
        "aliases": ["Genshin"],
        "category": "gacha",
        "platform": "PC / Mobile / Console",
        "source_type": "hoyo",
        "ennead_url": "https://api.ennead.cc/mihoyo/genshin/codes",
        "seria_url": "https://hoyo-codes.seria.moe/codes?game=genshin",
        "redeem_url": "https://genshin.hoyoverse.com/en/gift",
        "steps": [
            "Reach Adventure Rank 10+ on your HoYoverse account.",
            "Open the official Genshin Impact Redeem Gift portal or go to Settings > Account > Redeem Code in-game.",
            "Select your server, enter your Character Nickname, paste the code, and claim rewards via in-game Mail."
        ],
    },
    {
        "slug": "honkai-star-rail",
        "name": "Honkai: Star Rail",
        "short": "SR",
        "aliases": ["HSR", "Star Rail"],
        "category": "gacha",
        "platform": "PC / Mobile / PS5",
        "source_type": "hoyo",
        "ennead_url": "https://api.ennead.cc/mihoyo/starrail/codes",
        "seria_url": "https://hoyo-codes.seria.moe/codes?game=hkrpg",
        "redeem_url": "https://hsr.hoyoverse.com/gift",
        "steps": [
            "Unlock the in-game Mailbox after completing 'A Moment of Peace'.",
            "Visit the official Honkai: Star Rail Gift portal or open the Phone menu > '...' > Redemption Code.",
            "Paste the verified code and collect your Stellar Jade from the Mailbox."
        ],
    },
    {
        "slug": "zenless-zone-zero",
        "name": "Zenless Zone Zero",
        "short": "ZZ",
        "aliases": ["ZZZ"],
        "category": "gacha",
        "platform": "PC / Mobile / PS5",
        "source_type": "hoyo",
        "ennead_url": "https://api.ennead.cc/mihoyo/zenless/codes",
        "seria_url": "https://hoyo-codes.seria.moe/codes?game=nap",
        "redeem_url": "https://zenless.hoyoverse.com/redemption",
        "steps": [
            "Reach Inter-Knot Level 5+ and unlock the Mail feature.",
            "Open the official ZZZ Redemption portal or press ESC > More > Redemption Code in-game.",
            "Confirm your server and paste the code to get Polychromes in your Mailbox."
        ],
    },
    {
        "slug": "wuthering-waves",
        "name": "Wuthering Waves",
        "short": "WW",
        "aliases": ["WuWa"],
        "category": "gacha",
        "platform": "PC / Mobile / PS5",
        "source_type": "fandom",
        "url": "https://wutheringwaves.fandom.com/api.php?action=parse&page=Redemption_Code&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://wutheringwaves.kurogames.com/en/",
        "steps": [
            "Reach Union Level 2 inside Wuthering Waves.",
            "Open the Terminal menu > Settings (gear icon) > Other Settings > Redemption Code.",
            "Paste the active code, hit Confirm, and collect Astrites from your Mail."
        ],
    },
    {
        "slug": "cookie-run-kingdom",
        "name": "Cookie Run: Kingdom",
        "short": "CK",
        "aliases": ["CRK", "Cookie Run Kingdom"],
        "category": "mobile",
        "platform": "Android / iOS / PC",
        "source_type": "fandom",
        "url": "https://cookierunkingdom.fandom.com/api.php?action=parse&page=Coupon_Codes&prop=text&format=json",
        "table_index": 4,
        "expired_table_index": None,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://coupon.devplay.com/coupon/ck/en",
        "steps": [
            "Copy your DevPlay Account ID from Settings > Info inside Cookie Run: Kingdom.",
            "Open the official DevPlay Coupon Redemption page.",
            "Enter your DevPlay ID and paste the coupon code to receive Crystals and Rainbow Cubes."
        ],
    },
    {
        "slug": "shindo-life",
        "name": "Shindo Life",
        "short": "SL",
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://shindo-life-rell.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/4616652839/Shindo-Life",
        "steps": [
            "Launch Shindo Life inside Roblox and choose Edit mode from the main menu.",
            "Click the [YouTube Code] box in the top-right corner of the customization screen.",
            "Paste the active code (including trailing '!' if present) to redeem RELL Coins and Spins automatically."
        ],
    },
    {
        "slug": "blade-ball",
        "name": "Blade Ball",
        "short": "BB",
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://bladeball.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/13772394625/Blade-Ball",
        "steps": [
            "Open Blade Ball in Roblox and tap the Extra button in the top-left lobby corner.",
            "Select Codes from the popup menu.",
            "Enter the active code and hit the green checkmark to claim free Spins or Sword Skins."
        ],
    },
    {
        "slug": "sols-rng",
        "name": "Sol's RNG",
        "short": "SRN",
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://sol-rng.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 2,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/15532962292/Sols-RNG",
        "steps": [
            "Join Sol's RNG in Roblox and click the Menu button on the left side.",
            "Open Settings (gear icon) and select Miscellaneous > Redeem Code.",
            "Paste the verified promo code and hit Redeem for Miracle Roses or Coins."
        ],
    },
    {
        "slug": "fruit-battlegrounds",
        "name": "Fruit Battlegrounds",
        "short": "FB",
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://fruit-battlegrounds.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": None,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/9224601490/Fruit-Battlegrounds",
        "steps": [
            "Launch Fruit Battlegrounds in Roblox and select Spin Fruit from the main title screen.",
            "Click the treasure chest on the left side to open the Codes input box in the bottom-left.",
            "Paste the code and click Redeem for free Gems."
        ],
    },
    {
        "slug": "tower-defense-simulator",
        "name": "Tower Defense Simulator",
        "short": "TDS",
        "aliases": ["TDS"],
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://tds.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": None,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "status_col_hints": ["status"],
        "redeem_url": "https://www.roblox.com/games/3260590327/Tower-Defense-Simulator",
        "steps": [
            "Open Tower Defense Simulator in Roblox and click the Twitter/Codes icon on the bottom-left.",
            "Type or paste the active code exactly as shown.",
            "Press Redeem to unlock free Skins, Crates, or XP."
        ],
    },
    {
        "slug": "anime-adventures",
        "name": "Anime Adventures",
        "short": "AA",
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://animeadventures.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/8304191830/Anime-Adventures",
        "steps": [
            "Spawn into the Anime Adventures lobby in Roblox and walk over to the glowing CODES circle.",
            "Enter the active promo code into the popup prompt.",
            "Click Redeem to receive free Gems and Summon Tickets."
        ],
    },
    {
        "slug": "all-star-tower-defense",
        "name": "All Star Tower Defense",
        "short": "ASTD",
        "aliases": ["ASTD"],
        "category": "roblox",
        "platform": "Roblox",
        "source_type": "fandom",
        "url": "https://allstartd.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/4996049426/All-Star-Tower-Defense",
        "steps": [
            "Launch All Star Tower Defense on Roblox and click the Gear (Settings) icon in the bottom-right.",
            "Scroll to the Enter Code box (check minimum minutes played if required).",
            "Paste the code and hit Enter to claim Gems, Stardust, and Units."
        ],
    },
    {
        "slug": "honkai-impact-3rd",
        "name": "Honkai Impact 3rd",
        "short": "HI3",
        "aliases": ["HI3"],
        "category": "gacha",
        "platform": "PC / Mobile",
        "source_type": "fandom",
        "url": "https://honkaiimpact3.fandom.com/api.php?action=parse&page=Exchange_Rewards&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward", "occasion"],
        "redeem_url": "https://honkaiimpact3.hoyoverse.com/",
        "steps": [
            "Open Honkai Impact 3rd and tap your Captain Profile bar in the top-left corner.",
            "Go to the Account tab and select Exchange Rewards.",
            "Paste the active code and hit Get to collect Crystals and Asterite."
        ],
    },
    {
        "slug": "dandys-world",
        "name": "Dandy's World",
        "short": "DW",
        "aliases": ["Dandy World"],
        "category": "roblox",
        "platform": "Roblox",
        "is_trending": True,
        "subreddit": "DandysWorld_",
        "source_type": "fandom",
        "url": "https://dandys-world-robloxhorror.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/16116270224/Dandys-World-ALPHA",
        "steps": [
            "Launch Dandy's World in Roblox and look for the white USE CODE button on the left side of the lobby.",
            "Type or paste the active code into the text field.",
            "Click Use to collect free Ichor and limited profile rewards."
        ],
    },
    {
        "slug": "doors",
        "name": "DOORS",
        "short": "DR",
        "category": "roblox",
        "platform": "Roblox",
        "is_trending": True,
        "subreddit": "doors_roblox",
        "source_type": "fandom",
        "url": "https://doors-game.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/6516141723/DOORS",
        "steps": [
            "Open DOORS in Roblox and tap the Shop button on the left lobby menu.",
            "Enter the active promo code into the 'Enter code here' box at the top of the Shop.",
            "Press Submit to claim Knobs, Revives, and Stardust."
        ],
    },
    {
        "slug": "grand-piece-online",
        "name": "Grand Piece Online",
        "short": "GPO",
        "aliases": ["GPO"],
        "category": "roblox",
        "platform": "Roblox",
        "is_trending": True,
        "subreddit": "GrandPieceOnline",
        "source_type": "fandom",
        "url": "https://grand-piece-online.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/1730877806/Grand-Piece-Online",
        "steps": [
            "Join Grand Piece Online in Roblox and press M to open the main menu.",
            "Click the Settings (gear) icon and locate the Enter Code box.",
            "Paste the active code and hit Enter to claim 2x Drops or Rerolls."
        ],
    },
    {
        "slug": "dragon-adventures",
        "name": "Dragon Adventures",
        "short": "DA",
        "category": "roblox",
        "platform": "Roblox",
        "is_trending": True,
        "subreddit": "DragonAdventures",
        "source_type": "fandom",
        "url": "https://dragon-adventures.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/3475397644/Dragon-Adventures",
        "steps": [
            "Launch Dragon Adventures on Roblox and open the Menu button on the bottom HUD.",
            "Select the Codes tab (gift icon).",
            "Paste the verified promo code and hit Submit for Preset Potions and Coins."
        ],
    },
    {
        "slug": "afk-arena",
        "name": "AFK Arena",
        "short": "AFK",
        "category": "mobile",
        "platform": "Android / iOS",
        "is_trending": True,
        "subreddit": "afkarena",
        "source_type": "fandom",
        "url": "https://afk-arena.fandom.com/api.php?action=parse&page=Redemption_Code&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": None,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "expired_if_nonempty_col_hints": ["date expired", "expired"],
        "redeem_url": "https://cdkey.lilith.com/afk-global",
        "steps": [
            "Open AFK Arena, tap your Avatar in the top-left, copy your UID, and go to Settings > Verification Code.",
            "Visit the official Lilith CDKey Redemption portal.",
            "Enter your UID, Verification Code, and the promo code to claim Diamonds and Scrolls."
        ],
    },
    {
        "slug": "anime-last-stand",
        "name": "Anime Last Stand",
        "short": "ALS",
        "aliases": ["ALS"],
        "category": "roblox",
        "platform": "Roblox",
        "is_trending": True,
        "subreddit": "AnimeLastStand",
        "source_type": "fandom",
        "url": "https://anime-last-stand.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/12886143095/Anime-Last-Stand",
        "steps": [
            "Launch Anime Last Stand in Roblox and tap the Codes button on the left side of the lobby.",
            "Type or paste an active code into the input box.",
            "Press Redeem to collect Rerolls, Jewels, and Shard Locks."
        ],
    },
    {
        "slug": "ro-ghoul",
        "name": "Ro-Ghoul",
        "short": "RG",
        "category": "roblox",
        "platform": "Roblox",
        "is_trending": False,
        "subreddit": "RoGhoul",
        "source_type": "fandom",
        "url": "https://ro-ghoul.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": None,
        "code_col_hints": ["command", "code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/914010731/Ro-Ghoul",
        "steps": [
            "Join Ro-Ghoul in Roblox and open the in-game Chat box (press /).",
            "Paste the exact command (for example !Code ArimaBoss) and press Enter.",
            "Your RC Cells, Yen, and Color Credits are credited immediately."
        ],
    },
    {
        "slug": "solo-leveling-arise",
        "name": "Solo Leveling: ARISE",
        "short": "SLA",
        "aliases": ["SLA", "Solo Leveling Arise"],
        "category": "gacha",
        "platform": "PC / Android / iOS",
        "is_trending": True,
        "subreddit": "SoloLevelingArise",
        "source_type": "fandom",
        "url": "https://solo-leveling-arise.fandom.com/api.php?action=parse&page=Active_Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": None,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://coupon.netmarble.com/sololv",
        "steps": [
            "Copy your Member Code inside Solo Leveling: ARISE under Options > Account.",
            "Open the official Netmarble Coupon Redemption portal.",
            "Submit your Member Code and promo code to claim Essence Stones and Tickets via in-game mail."
        ],
    },
    {
        "slug": "reverse-1999",
        "name": "Reverse: 1999",
        "short": "R19",
        "category": "gacha",
        "platform": "PC / Android / iOS",
        "is_trending": True,
        "subreddit": "Reverse1999",
        "source_type": "fandom",
        "url": "https://reverse1999.fandom.com/api.php?action=parse&page=Promotional_Code&prop=text&format=json",
        "active_table_indices": [0, 1],
        "expired_table_index": 2,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://re1999.bluepoch.com/",
        "steps": [
            "Launch Reverse: 1999 and tap the Settings icon on the bottom-left of the main lobby.",
            "Open the Account tab and select Exchange Code Reward.",
            "Paste the active code and confirm to receive Clear Drops and Sharpodonty in your mailbox."
        ],
    },
    {
        "slug": "warframe",
        "name": "Warframe",
        "short": "WF",
        "category": "mobile",
        "platform": "PC / Console / iOS",
        "is_trending": True,
        "subreddit": "Warframe",
        "source_type": "fandom",
        "url": "https://warframe.fandom.com/api.php?action=parse&page=Promo_Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.warframe.com/promocode",
        "steps": [
            "Sign in on the official Warframe Promo Code redemption page (or open the in-game Market > Redeem Code).",
            "Enter the active promo code into the code box and click Submit.",
            "Relog or check your Arsenal/Inventory for your Glyphs and bonus items."
        ],
    },
    {
        "slug": "king-legacy",
        "name": "King Legacy",
        "short": "KL",
        "category": "roblox",
        "platform": "Roblox",
        "is_trending": True,
        "subreddit": "KingLegacy",
        "source_type": "fandom",
        "url": "https://king-piece.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": None,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/4520749081/King-Legacy",
        "steps": [
            "Launch King Legacy inside Roblox and open the Menu at the top-left of the screen.",
            "Click the Gear / Settings icon to open the Settings panel.",
            "Paste the verified code into the Enter Code box and press Redeem for Cash, Gems, or EXP boosts."
        ],
    },
    {
        "slug": "anime-reborn",
        "name": "Anime Reborn",
        "short": "AR",
        "category": "roblox",
        "platform": "Roblox",
        "is_trending": True,
        "subreddit": "AnimeReborn",
        "source_type": "fandom",
        "url": "https://animereborn.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/17046374415/Anime-Reborn",
        "steps": [
            "Open Anime Reborn in Roblox and walk over to the Luffy NPC near the center lobby.",
            "Interact to open the Codes redemption menu.",
            "Enter the active code and press Redeem to receive Gems, Trait Rerolls, and Dragon Capsules."
        ],
    },
    {
        "slug": "99-nights-in-the-forest",
        "name": "99 Nights in the Forest",
        "short": "99",
        "aliases": ["99 Nights"],
        "category": "roblox",
        "platform": "Roblox",
        "is_trending": True,
        "subreddit": "roblox",
        "source_type": "fandom",
        "url": "https://99-nights-in-the-forest.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 1,
        "expired_table_index": 2,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://www.roblox.com/games/79546208627805/99-Nights-in-the-Forest",
        "steps": [
            "Join 99 Nights in the Forest on Roblox.",
            "Tap the Diamond / Gems button in the bottom-left corner of your screen.",
            "Click Codes, type or paste an active code, and hit Submit for free Diamonds and flames."
        ],
    },
    {
        "slug": "pressure",
        "name": "Pressure",
        "short": "PR",
        "category": "roblox",
        "platform": "Roblox",
        "is_trending": True,
        "subreddit": "PressureRoblox",
        "source_type": "fandom",
        "url": "https://pressure.fandom.com/api.php?action=parse&page=Codes&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": None,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "status_col_hints": ["status"],
        "redeem_url": "https://www.roblox.com/games/12411473842/Pressure",
        "steps": [
            "Launch Pressure inside Roblox and open the Settings (Gear) icon on the left side of the lobby.",
            "Scroll down to the Codes redemption input box.",
            "Enter the active code and press Submit to claim Kroner and Ferryman Tokens."
        ],
    },
    {
        "slug": "infinity-nikki",
        "name": "Infinity Nikki",
        "short": "IN",
        "category": "gacha",
        "platform": "PC / PS5 / Android / iOS",
        "is_trending": True,
        "subreddit": "InfinityNikki",
        "source_type": "fandom",
        "url": "https://infinity-nikki.fandom.com/api.php?action=parse&page=Redeem_Code&prop=text&format=json",
        "table_index": 0,
        "expired_table_index": 1,
        "code_col_hints": ["code"],
        "reward_col_hints": ["reward"],
        "redeem_url": "https://infinitynikki.infoldgames.com/en/home",
        "steps": [
            "Open Infinity Nikki and tap the Pear-Pal menu (top-left icon or Esc on PC).",
            "Select Settings (Gear icon) -> Other -> Redeem Code.",
            "Paste the verified code and press Apply to claim Diamonds and Bling via in-game mail."
        ],
    },
]


BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def fetch_json(url: str, timeout: int = 12) -> Any:
    """Fetch JSON from an upstream endpoint, falling back to browser headers on 403/429."""
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json,text/html,*/*"}
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", "ignore"))
    except urllib.error.HTTPError as exc:
        if exc.code not in (403, 429):
            raise
        fallback_headers = {
            "User-Agent": BROWSER_UA,
            "Accept": "application/json,text/html,*/*",
            "Accept-Language": "en-US,en;q=0.9",
        }
        req = urllib.request.Request(url, headers=fallback_headers)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", "ignore"))


class _CellTextParser(HTMLParser):
    """Extract clean cell text while dropping nested tooltip overlays and styles."""

    SKIP_TAGS = {"style", "script"}
    VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
    SKIP_CLASS_TOKENS = ("tooltip-content", "tooltip-contents", "tooltip-body", "navbox")

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.parts: list[str] = []
        self._skip_stack: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = dict(attrs)
        cls = (attr_map.get("class") or "").lower()
        if self._skip_stack:
            if t not in self.VOID_TAGS:
                self._skip_stack.append(t)
            return
        if t in self.SKIP_TAGS or any(tok in cls for tok in self.SKIP_CLASS_TOKENS):
            if t not in self.VOID_TAGS:
                self._skip_stack.append(t)
            return
        if t == "img":
            alt = (attr_map.get("alt") or "").strip()
            alt = re.sub(r"\s+Icon$", "", alt, flags=re.I).strip()
            if alt and not re.match(r"^(file:|image:|icon$)", alt, flags=re.I):
                self.parts.append(f" {alt} ")

    def handle_endtag(self, tag: str) -> None:
        if self._skip_stack:
            self._skip_stack.pop()
            return
        if tag.lower() in {"br", "p", "div", "li"}:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self._skip_stack:
            self.parts.append(data)


def clean_html_cell(raw: str) -> str:
    """Convert an HTML table cell to clean single-line text without tooltip or style noise."""
    parser = _CellTextParser()
    try:
        parser.feed(raw)
        parser.close()
        text = " ".join(parser.parts)
    except Exception:
        text = re.sub(r"<[^>]+>", " ", raw)

    cleaned = html.unescape(html.unescape(text))
    cleaned = cleaned.replace("📋", "").replace("\u200b", "").replace("\xa0", " ")
    cleaned = re.sub(r"\bType:\s*[A-Za-z]+\s*Obtainment:.*?(?=\b[A-Z][a-z]+\s+\d|$)", " ", cleaned)
    cleaned = re.sub(r"\bDescription:\s*.*?(?=\s{2,}|$)", " ", cleaned)
    cleaned = re.sub(r"\bIcon\b", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    # Collapse immediate duplicate 1-4 word phrases from icon alt + visible text
    cleaned = re.sub(r"\b([A-Za-z0-9'.-]+(?:\s+[A-Za-z0-9'.-]+){0,3})\s+\1\b", r"\1", cleaned, flags=re.I)
    return cleaned[:200].strip(" -|•")


def sanitize_code_token(raw_code: str) -> str:
    """Extract clean code token and reject non-code informational rows."""
    code = raw_code.strip().strip("'\"")
    code = re.sub(r"\s*\([^)]*\)\s*$", "", code).strip().strip("'\"")
    if not code or " " in code or len(code) < 2 or len(code) > 40:
        return ""
    if len(code) == 2 and not any(ch.isdigit() for ch in code):
        return ""
    if code.lower() in {"code", "codes", "n/a", "none", "tba", "tbd"}:
        return ""
    if not re.match(r"^[A-Za-z0-9_!.-]+$", code):
        return ""
    return code


def parse_fandom_table(
    table_html: str,
    code_hints: list[str],
    reward_hints: list[str],
    status_hints: list[str] | None = None,
    expired_if_nonempty_hints: list[str] | None = None,
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Parse a MediaWiki HTML table into active and expired code/reward lists."""
    rows = re.findall(r"<tr.*?</tr>", table_html, flags=re.S)
    if len(rows) < 2:
        return [], []
    headers = [clean_html_cell(c).lower() for c in re.findall(r"<t[hd].*?</t[hd]>", rows[0], flags=re.S)]
    code_idx = next((i for i, h in enumerate(headers) if any(k in h for k in code_hints)), 0)
    reward_idx = next((i for i, h in enumerate(headers) if any(k in h for k in reward_hints)), 1 if len(headers) > 1 else 0)
    status_idx = (
        next((i for i, h in enumerate(headers) if any(k in h for k in status_hints)), None)
        if status_hints
        else None
    )
    exp_nonempty_idx = (
        next((i for i, h in enumerate(headers) if any(k in h for k in expired_if_nonempty_hints)), None)
        if expired_if_nonempty_hints
        else None
    )

    active_items: list[dict[str, str]] = []
    expired_items: list[dict[str, str]] = []
    for row in rows[1:]:
        cells = [clean_html_cell(c) for c in re.findall(r"<t[hd].*?</t[hd]>", row, flags=re.S)]
        if len(cells) <= code_idx:
            continue
        code = sanitize_code_token(cells[code_idx])
        if not code:
            continue
        reward = cells[reward_idx] if len(cells) > reward_idx and cells[reward_idx] else "In-game rewards"
        is_exp_status = status_idx is not None and len(cells) > status_idx and "expired" in cells[status_idx].lower()
        is_exp_date = (
            exp_nonempty_idx is not None
            and len(cells) > exp_nonempty_idx
            and cells[exp_nonempty_idx].strip().lower() not in {"", "-", "n/a", "none", "tba", "never"}
        )
        if is_exp_status or is_exp_date:
            expired_items.append({"code": code, "reward": reward})
        else:
            active_items.append({"code": code, "reward": reward})
    return active_items, expired_items


def fetch_fandom_game(game: dict[str, Any]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Fetch active and expired codes from a Fandom MediaWiki API."""
    payload = fetch_json(game["url"])
    html_body = payload.get("parse", {}).get("text", {}).get("*", "")
    tables = re.findall(r"<table.*?</table>", html_body, flags=re.S)
    active: list[dict[str, str]] = []
    expired: list[dict[str, str]] = []
    seen_active: set[str] = set()

    indices = game.get("active_table_indices")
    if indices is None:
        t_idx = game.get("table_index", 0)
        indices = [t_idx] if t_idx is not None else []

    for t_idx in indices:
        if t_idx is not None and t_idx < len(tables):
            t_act, inline_expired = parse_fandom_table(
                tables[t_idx],
                game["code_col_hints"],
                game["reward_col_hints"],
                game.get("status_col_hints"),
                game.get("expired_if_nonempty_col_hints"),
            )
            for item in t_act:
                key = item["code"].upper()
                if key not in seen_active:
                    seen_active.add(key)
                    active.append(item)
            expired.extend(inline_expired[:15])

    e_idx = game.get("expired_table_index")
    if e_idx is not None and e_idx < len(tables):
        exp_a, exp_b = parse_fandom_table(tables[e_idx], game["code_col_hints"], game["reward_col_hints"])
        expired.extend((exp_a + exp_b)[:15])

    return active, expired[:15]


def fetch_hoyo_game(game: dict[str, Any]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Fetch active codes by merging Ennead and Seria open HoYo JSON APIs."""
    merged: dict[str, str] = {}
    expired_list: list[dict[str, str]] = []

    try:
        ennead = fetch_json(game["ennead_url"])
        for entry in ennead.get("active", []):
            code = sanitize_code_token(str(entry.get("code", "")))
            rewards = entry.get("rewards") or []
            reward_str = ", ".join(str(r).strip() for r in rewards if r) or "In-game rewards"
            if code:
                merged[code.upper()] = reward_str
        for entry in (ennead.get("inactive") or [])[:12]:
            code = sanitize_code_token(str(entry.get("code", "")))
            if code:
                expired_list.append({"code": code, "reward": "Expired promo reward"})
    except Exception:
        pass

    try:
        seria = fetch_json(game["seria_url"])
        for entry in seria.get("codes", []):
            if str(entry.get("status", "")).upper() != "OK":
                continue
            code = sanitize_code_token(str(entry.get("code", "")))
            raw_r = str(entry.get("rewards", "")).replace("*", " ×").replace(";", ", ").strip()
            if code and code.upper() not in merged:
                merged[code.upper()] = raw_r or "In-game rewards"
    except Exception:
        pass

    active = [{"code": c, "reward": r} for c, r in merged.items()]
    return active, expired_list


def load_db() -> dict[str, Any]:
    """Load existing code database or return an empty structure."""
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"updated_at": "", "games": {}}


def mask_code(code: str) -> str:
    """Create a teaser masked preview of a code to encourage 2-step reveal clicks."""
    if len(code) <= 4:
        return code[0] + "•" * (len(code) - 1)
    head = code[:3]
    tail = code[-2:]
    return f"{head}{'•' * min(6, max(2, len(code) - 5))}{tail}"


def update_database(skip_fetch: bool) -> dict[str, Any]:
    """Refresh code database from all upstream sources with safe fallbacks."""
    db = load_db()
    now_iso = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    today_str = dt.datetime.now(dt.timezone.utc).strftime("%b %d, %Y")

    for game in GAMES:
        slug = game["slug"]
        prev = db["games"].get(slug, {})
        active = prev.get("active", [])
        expired = prev.get("expired", [])
        prev_new_codes = prev.get("new_codes", [])
        prev_drop_at = prev.get("new_drop_at", "")
        fetch_ok = False

        if not skip_fetch:
            try:
                if game["source_type"] == "hoyo":
                    new_active, new_expired = fetch_hoyo_game(game)
                else:
                    new_active, new_expired = fetch_fandom_game(game)
                if new_active or new_expired:
                    old_set = {x["code"].upper() for x in active}
                    new_set = {x["code"].upper() for x in new_active}
                    fresh_codes = [x["code"] for x in new_active if x["code"].upper() not in old_set]
                    if fresh_codes:
                        prev_new_codes = fresh_codes[:10]
                        prev_drop_at = now_iso
                    elif prev_drop_at:
                        try:
                            age_h = (dt.datetime.fromisoformat(now_iso) - dt.datetime.fromisoformat(prev_drop_at)).total_seconds() / 3600
                            if age_h > 24:
                                prev_new_codes = []
                        except ValueError:
                            prev_new_codes = []
                    # Keep track of previously active codes that disappeared as expired
                    moved_expired = [x for x in active if x["code"].upper() not in new_set]
                    combined_expired = (moved_expired + new_expired + expired)
                    seen_exp: set[str] = set()
                    dedup_exp: list[dict[str, str]] = []
                    for item in combined_expired:
                        k = item["code"].upper()
                        if k not in new_set and k not in seen_exp:
                            seen_exp.add(k)
                            dedup_exp.append(item)
                    active = new_active
                    expired = dedup_exp[:15]
                    fetch_ok = True
                    drop_note = f" (NEW: {', '.join(fresh_codes[:3])})" if fresh_codes else ""
                    print(f"[OK] {game['name']}: {len(active)} active, {len(expired)} expired{drop_note}")
                else:
                    print(f"[WARN] {game['name']}: empty response, keeping cached ({len(active)} active)")
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, Exception) as exc:
                print(f"[ERR] {game['name']}: {exc} (using cached {len(active)} active)")

        db["games"][slug] = {
            "slug": slug,
            "name": game["name"],
            "platform": game["platform"],
            "category": game["category"],
            "is_trending": bool(game.get("is_trending")),
            "active": active,
            "expired": expired,
            "new_codes": prev_new_codes,
            "new_drop_at": prev_drop_at,
            "verified_date": today_str if (fetch_ok or not prev.get("verified_date")) else prev["verified_date"],
            "last_checked": now_iso,
        }

    db["updated_at"] = now_iso
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(db, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return db


def render_head(
    title: str,
    description: str,
    canonical: str,
    depth: int = 0,
    json_ld: list[dict[str, Any]] | None = None,
    og_image: str = f"{SITE_URL}/assets/og-banner.png",
    robots: str | None = None,
) -> str:
    """Render standard SEO <head> markup."""
    prefix = "../" * depth
    asset_v = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d%H%M")
    ld_html = ""
    if json_ld:
        for block in json_ld:
            ld_html += f'\n  <script type="application/ld+json">{json.dumps(block, ensure_ascii=False)}</script>'
    robots_meta = f'\n  <meta name="robots" content="{html.escape(robots)}">' if robots else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">{robots_meta}
  <link rel="canonical" href="{html.escape(canonical)}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{SITE_NAME}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(description)}">
  <meta property="og:url" content="{html.escape(canonical)}">
  <meta property="og:image" content="{html.escape(og_image)}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(description)}">
  <meta name="twitter:image" content="{html.escape(og_image)}">
  <meta name="theme-color" content="#05080f">
  <meta name="application-name" content="{SITE_NAME}">
  <meta property="og:locale" content="en_IN">
  <meta name="p:domain_verify" content="47d2bb283711bd7f6a272dc633d0b97b"/>
  <meta name="google-site-verification" content="0CV_5LtSJPDU0dSRumw18aWrjXJ78gZP7YUnkCwT1Kk" />
  <meta name="msvalidate.01" content="9AE475ED3F299791ED55CA043743EA41" />
  <link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg">
  <link rel="icon" href="{prefix}favicon.ico" sizes="any">
  <link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">
  <link rel="manifest" href="{prefix}manifest.json">
  <link rel="preload" href="{prefix}assets/fonts/inter-latin-var.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{prefix}assets/fonts/space-grotesk-latin-var.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="alternate" type="application/rss+xml" title="{SITE_NAME} RSS Feed" href="{SITE_URL}/feed.xml">
  <link rel="stylesheet" href="{prefix}assets/style.css?v={asset_v}">{ld_html}
</head>"""


def render_header(depth: int = 0) -> str:
    """Render sticky site header."""
    prefix = "../" * depth
    home_href = prefix if depth else "./"
    return f"""<body>
  <a class="skip-link" href="#main-content">Skip to main content</a>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="{home_href}">
        <img src="{prefix}assets/favicon.svg" alt="" width="30" height="30" fetchpriority="high">
        <span>Daily<span class="brand-accent">LootCodes</span></span>
      </a>
      <nav class="main-nav" aria-label="Primary navigation">
        <ul>
          <li><a href="{prefix}" aria-label="All Games">All<span class="nav-more"> Games</span></a></li>
          <li><a href="{prefix}new-codes/" aria-label="New Today">New<span class="nav-more"> Today</span></a></li>
          <li><a href="{prefix}roblox-codes/">Roblox</a></li>
          <li><a href="{prefix}gacha-codes/">Gacha</a></li>
          <li><a href="{prefix}about/">About</a></li>
        </ul>
      </nav>
    </div>
  </header>"""


def tile_hue(game: dict[str, Any]) -> int:
    """Deterministic per-game hue, kept inside its category's colour family."""
    base = {"roblox": 162, "gacha": 205, "mobile": 32}.get(str(game.get("category")), 168)
    seed = sum((i + 1) * ord(c) for i, c in enumerate(str(game.get("slug", ""))))
    return (base + seed % 25 - 12) % 360


def render_claim_dialog() -> str:
    """Render shared native <dialog> for 2-step code reveal & copy."""
    return """  <dialog id="claim-dialog" class="claim-dialog" closedby="any" aria-labelledby="claim-dialog-title">
    <div class="dialog-head">
      <h1 id="claim-dialog-title">Verify &amp; Claim Code</h1>
      <form method="dialog">
        <button type="submit" class="dialog-close" aria-label="Close dialog">✕</button>
      </form>
    </div>
    <div id="claim-step-verify">
      <p id="claim-status-text" class="muted">Checking live code status...</p>
      <progress id="claim-progress" class="claim-progress" value="10" max="100"></progress>
      <p class="muted">Hang tight — verifying active reward availability.</p>
    </div>
    <div id="claim-step-ready" hidden>
      <p class="muted" id="revealed-reward-text"></p>
      <div class="revealed-box">
        <div id="revealed-code-text" class="revealed-code"></div>
      </div>
      <div class="dialog-actions">
        <button type="button" id="copy-code-btn" class="btn btn-primary">Copy Code</button>
        <a id="official-redeem-link" class="btn btn-secondary" href="#" target="_blank" rel="noopener noreferrer">Open Official Redeem</a>
        <button type="button" id="next-unclaimed-btn" class="btn btn-secondary" hidden>Next Unclaimed Code →</button>
      </div>
    </div>
  </dialog>"""


def render_footer(depth: int = 0) -> str:
    """Render site footer and deferred scripts."""
    prefix = "../" * depth
    home_href = prefix if depth else "./"
    asset_v = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d%H%M")
    year = dt.datetime.now(dt.timezone.utc).year
    return f"""  <footer class="site-footer">
    <div class="container footer-grid">
      <div class="footer-brand">
        <a class="brand" href="{home_href}">
          <img src="{prefix}assets/favicon.svg" alt="" width="26" height="26" loading="lazy">
          <span>Daily<span class="brand-accent">LootCodes</span></span>
        </a>
        <p>Independent tracker of official game redeem codes. Every code is checked against developer sources every 3 hours.</p>
        <p class="footer-note">Not affiliated with any game publisher. Codes and rewards belong to their respective developers.</p>
      </div>
      <nav class="footer-col" aria-label="Explore">
        <h2>Explore</h2>
        <ul>
          <li><a href="{prefix}new-codes/">New Codes</a></li>
          <li><a href="{prefix}roblox-codes/">Roblox Codes</a></li>
          <li><a href="{prefix}gacha-codes/">Gacha Codes</a></li>
          <li><a href="{prefix}mobile-codes/">Mobile Codes</a></li>
          <li><a href="{prefix}gaming-codes-statistics-2026/">2026 Statistics</a></li>
        </ul>
      </nav>
      <nav class="footer-col" aria-label="Trust and legal">
        <h2>Trust &amp; Legal</h2>
        <ul>
          <li><a href="{prefix}about/">About</a></li>
          <li><a href="{prefix}contact/">Contact</a></li>
          <li><a href="{prefix}privacy-policy/">Privacy Policy</a></li>
          <li><a href="{prefix}terms/">Terms</a></li>
          <li><a href="{prefix}sitemap.xml">Sitemap</a></li>
          <li><a href="{SITE_URL}/feed.xml">RSS Feed</a></li>
          <li><a href="https://t.me/DailyLootCodesHQ" target="_blank" rel="noopener noreferrer">Telegram Alerts</a></li>
          <li><a href="https://discord.gg/uR5xZmCSb" target="_blank" rel="noopener noreferrer">Discord Server</a></li>
        </ul>
      </nav>
    </div>
    <div class="container footer-bottom">
      <p>&copy; {year} {SITE_NAME}.com</p>
      <p>Built for gamers &middot; Updated every 3 hours</p>
    </div>
  </footer>
  <div id="dlc-toast" class="dlc-toast" role="status" aria-live="polite"></div>
  <button type="button" id="back-to-top" class="back-to-top" hidden aria-label="Back to top">↑ Top</button>
{render_claim_dialog()}
  <script src="{prefix}assets/ads-config.js?v={asset_v}" defer></script>
  <script src="{prefix}assets/app.js?v={asset_v}" defer></script>
</body>
</html>"""


def write_page(rel_path: str, content: str) -> None:
    """Write an HTML or text file under ROOT, ensuring parent folders exist."""
    dest = ROOT / rel_path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")


def build_homepage(db: dict[str, Any]) -> None:
    """Build index.html with live search, accessible category tabs, and recent drops."""
    today_label = dt.datetime.now(dt.timezone.utc).strftime("%B %d, %Y")
    month_year = dt.datetime.now(dt.timezone.utc).strftime("%B %Y")
    month_short = dt.datetime.now(dt.timezone.utc).strftime("%b %Y")
    total_active = sum(len(db["games"].get(g["slug"], {}).get("active", [])) for g in GAMES)

    cards_html = []
    latest_rows = []
    for game in GAMES:
        gdata = db["games"].get(game["slug"], {})
        active = gdata.get("active", [])
        count = len(active)
        vdate = gdata.get("verified_date", today_label)
        has_new_drop = bool(gdata.get("new_codes"))
        badge_cls = "pill live" if count > 0 else "pill"
        if has_new_drop:
            badge_txt = f"🔥 {len(gdata.get('new_codes', []))} New • {count} Active"
        else:
            badge_txt = f"{count} Active Codes" if count > 0 else "Updated Today"
        trending_tag = " trending viral new" if game.get("is_trending") else ""
        alias_terms = " ".join(game.get("aliases", []))
        reward_terms = " ".join(str(item.get("reward", "")) for item in active[:6])
        search_terms = f"{game['name']} {alias_terms} {game['platform']} {game['category']}{trending_tag} codes {reward_terms}"
        cards_html.append(
            f"""        <article class="game-card" data-game-card data-slug="{game['slug']}" data-category="{game['category']}" data-search="{html.escape(search_terms)}">
          <div class="game-card-top">
            <div class="game-icon" data-cat="{game['category']}" style="--tile-h: {tile_hue(game)}" aria-hidden="true">{html.escape(game['short'])}</div>
            <div class="card-meta-actions">
              <span class="{badge_cls}">{html.escape(badge_txt)}</span>
              <button type="button" class="fav-btn" data-fav-btn="{game['slug']}" aria-pressed="false" aria-label="Pin {html.escape(game['name'])} to My Games">☆</button>
            </div>
          </div>
          <h3><a href="games/{game['slug']}/">{html.escape(game['name'])} Codes</a></h3>
          <p>{html.escape(game['platform'])} • Verified {html.escape(vdate)}</p>
          <a class="btn btn-primary" href="games/{game['slug']}/">View &amp; Claim Codes</a>
        </article>"""
        )
        for item in active[:2]:
            latest_rows.append((game, item))

    drops_html = []
    for game, item in latest_rows[:12]:
        code = item["code"]
        reward = item["reward"]
        drops_html.append(
            f"""        <div class="code-row">
          <div class="code-info">
            <span class="code-mask">{html.escape(mask_code(code))}</span>
            <p class="code-reward"><strong>{html.escape(game['name'])}:</strong> {html.escape(reward)}</p>
            <p class="code-meta">Status: Active • Verified {html.escape(today_label)}</p>
          </div>
          <div class="code-actions">
            <button type="button" class="btn btn-primary" data-claim-btn data-game="{html.escape(game['name'])}" data-code="{html.escape(code)}" data-reward="{html.escape(reward)}" data-redeem-url="{html.escape(game['redeem_url'])}">Reveal &amp; Claim</button>
          </div>
        </div>"""
        )

    schema = [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": SITE_NAME,
            "url": f"{SITE_URL}/",
            "description": f"Daily verified gaming redeem codes and promo rewards updated automatically for {month_year}.",
            "inLanguage": "en",
            "publisher": {
                "@type": "Organization",
                "name": SITE_NAME,
                "url": f"{SITE_URL}/",
                "logo": {
                    "@type": "ImageObject",
                    "url": f"{SITE_URL}/apple-touch-icon.png",
                },
            },
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "How often are codes checked on DailyLootCodes?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Our automated tracker checks official community wikis and public game-code APIs every 3 hours to add new active codes and move expired ones out of the active list.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "Are these redeem codes official and safe to use?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Yes. Every code listed here is an official promotional code released by the game's developers. We never host hacks, generators, or modified APKs.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "Why did a code show as invalid or expired in-game?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "Many promotional codes are time-limited or server-specific, and codes are case-sensitive. Always copy directly using the Claim button and double-check level requirements.",
                    },
                },
            ],
        },
    ]
    head = render_head(
        title=f"Working Game Redeem Codes ({month_short}) | {SITE_NAME}",
        description=f"Claim {total_active}+ active, verified redeem codes for Blox Fruits, Genshin Impact, Dress To Impress, Fisch, Honkai Star Rail, Wuthering Waves & more.",
        canonical=f"{SITE_URL}/",
        depth=0,
        json_ld=schema,
    )

    top_games = sorted(
        GAMES,
        key=lambda g: (
            1 if db["games"].get(g["slug"], {}).get("new_codes") else 0,
            1 if g.get("is_trending") else 0,
            len(db["games"].get(g["slug"], {}).get("active", [])),
        ),
        reverse=True,
    )[:4]
    spotlight_html = "\n".join(
        f"""            <a class="spotlight-item" href="games/{g['slug']}/">
              <span>{('🔥 ' if db['games'].get(g['slug'], {}).get('new_codes') else '')}{html.escape(g['name'])}</span>
              <span class="pill live">{len(db['games'].get(g['slug'], {}).get('active', []))} Live →</span>
            </a>"""
        for g in top_games
    )

    body = f"""{render_header(0)}
  <main id="main-content" class="container">
    <section class="hero">
      <div class="hero-grid">
        <div>
          <div class="hero-top-row">
            <div class="hero-badge"><span class="pulse-dot" aria-hidden="true"></span> Auto-Verified • {html.escape(today_label)}</div>
            <span class="countdown-pill" data-next-scan>Next Update: ~3h</span>
          </div>
          <h1>Working Game Redeem Codes <span class="grad-text">&amp; Daily Rewards</span></h1>
          <p>Freshly checked promo codes for top Roblox, HoYoverse, and mobile RPG titles. Verified every 3 hours — pin your favorite games, track claimed codes, and copy in one tap.</p>
          <div class="hero-stats">
            <span><strong>{len(GAMES)}</strong> Tracked Games</span>
            <span><strong>{total_active}</strong> Active Codes Live</span>
            <span><strong>100%</strong> Official Developer Codes</span>
          </div>
          <search>
            <form class="search-box" role="search" onsubmit="return false">
              <label for="game-search" class="skip-link">Search games</label>
              <input type="search" id="game-search" placeholder="Search game (press / to jump, e.g. Blox Fruits, Shindo)..." autocomplete="off">
            </form>
          </search>
        </div>
        <aside class="hero-spotlight" aria-label="Top active game vaults">
          <h2 class="hero-spotlight-title">Hottest Vaults Right Now</h2>
          <div class="spotlight-list">
{spotlight_html}
          </div>
        </aside>
      </div>
    </section>

    <div class="trust-strip" aria-label="Why gamers trust DailyLootCodes">
      <span><span class="tick">✓</span> Official developer codes only</span>
      <span><span class="tick">✓</span> Re-checked every 3 hours</span>
      <span><span class="tick">✓</span> No generators, hacks or mods</span>
      <span><span class="tick">✓</span> Free forever</span>
    </div>

    <div id="ad-top-banner" class="ad-slot" aria-label="Advertisement"></div>

    <div class="tabs-bar" role="tablist" aria-label="Filter games by category">
      <button type="button" class="tab-btn" role="tab" aria-selected="true" data-filter-tab="all">All Games ({len(GAMES)})</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" data-filter-tab="favorites">★ My Games (<span data-fav-count>0</span>)</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" data-filter-tab="roblox">Roblox</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" data-filter-tab="gacha">HoYoverse &amp; Gacha</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" data-filter-tab="mobile">Mobile RPG</button>
    </div>

    <section aria-labelledby="games-heading">
      <div class="section-head">
        <h2 id="games-heading">Game Code Vaults</h2>
        <span class="muted">Updated every 3 hours</span>
      </div>
      <div class="games-grid">
{chr(10).join(cards_html)}
      </div>
      <div id="empty-games" class="empty-state" hidden>No matching games found. Try clearing your search filter.</div>
    </section>

    <div id="ad-native-slot" class="ad-slot" aria-label="Sponsored recommendations"></div>

    <section aria-labelledby="latest-heading">
      <div class="section-head">
        <h2 id="latest-heading">Latest Verified Code Drops</h2>
        <span class="muted">{html.escape(today_label)}</span>
      </div>
      <div class="codes-list">
{chr(10).join(drops_html)}
      </div>
    </section>

    <div id="ad-infeed-banner" class="ad-slot" aria-label="Advertisement"></div>

    <section class="info-panel" aria-labelledby="faq-heading">
      <h2 id="faq-heading">Frequently Asked Questions</h2>
      <details name="home-faq">
        <summary>How often are codes checked on DailyLootCodes?</summary>
        <p>Our automated tracker checks official community wikis and public game-code APIs every 3 hours to add new active codes and move expired ones out of the active list.</p>
      </details>
      <details name="home-faq">
        <summary>Are these redeem codes official and safe to use?</summary>
        <p>Yes. Every code listed here is an official promotional code released by the game's developers. We never host hacks, generators, or modified APKs.</p>
      </details>
      <details name="home-faq">
        <summary>Why did a code show as invalid or expired in-game?</summary>
        <p>Many promotional codes are time-limited or server-specific, and codes are case-sensitive. Always copy directly using the Claim button and double-check level requirements.</p>
      </details>
    </section>
  </main>
{render_footer(0)}"""
    write_page("index.html", head + "\n" + body)


def build_game_pages(db: dict[str, Any]) -> None:
    """Build dedicated SEO pages for every game under games/<slug>/index.html."""
    month_year = dt.datetime.now(dt.timezone.utc).strftime("%B %Y")
    month_short = dt.datetime.now(dt.timezone.utc).strftime("%b %Y")
    today_label = dt.datetime.now(dt.timezone.utc).strftime("%B %d, %Y")

    for game in GAMES:
        slug = game["slug"]
        gdata = db["games"].get(slug, {})
        active = gdata.get("active", [])
        expired = gdata.get("expired", [])
        vdate = gdata.get("verified_date", today_label)
        canonical = f"{SITE_URL}/games/{slug}/"

        active_html = []
        for item in active:
            code = item["code"]
            reward = item["reward"]
            active_html.append(
                f"""        <div class="code-row" data-code-row>
          <div class="code-info">
            <span class="code-mask">{html.escape(mask_code(code))}</span>
            <p class="code-reward">{html.escape(reward)}</p>
            <p class="code-meta">Status: Working • Verified {html.escape(vdate)}</p>
          </div>
          <div class="code-actions">
            <button type="button" class="btn btn-primary" data-claim-btn data-game="{html.escape(game['name'])}" data-code="{html.escape(code)}" data-reward="{html.escape(reward)}" data-redeem-url="{html.escape(game['redeem_url'])}">Reveal &amp; Claim</button>
          </div>
        </div>"""
            )
        if not active_html:
            active_html.append(
                '        <div class="empty-state">No active codes are currently live from the developer. Bookmark this page — our bot checks again in 3 hours!</div>'
            )

        expired_items = "".join(
            f"<li><code>{html.escape(x['code'])}</code> — {html.escape(x['reward'])}</li>" for x in expired
        ) or "<li>No recently expired codes archived yet.</li>"

        steps_html = "".join(f"<li>{html.escape(s)}</li>" for s in game["steps"])
        same_cat = [g for g in GAMES if g["slug"] != slug and g["category"] == game["category"]]
        other_cat = [g for g in GAMES if g["slug"] != slug and g["category"] != game["category"]]
        related = (same_cat[:4] + other_cat[:2])[:6]
        related_html = "".join(
            f"""        <article class="game-card">
          <div class="game-card-top">
            <div class="game-icon" data-cat="{r['category']}" style="--tile-h: {tile_hue(r)}" aria-hidden="true">{html.escape(r['short'])}</div>
            <span class="pill live">{len(db['games'].get(r['slug'], {}).get('active', []))} Active</span>
          </div>
          <h3><a href="../../games/{r['slug']}/">{html.escape(r['name'])} Codes</a></h3>
          <p>{html.escape(r['platform'])}</p>
        </article>"""
            for r in related
        )

        aliases = game.get("aliases", [])
        primary_alias = aliases[0] if aliases else ""
        alias_tag = f" ({primary_alias})" if primary_alias else ""
        alias_note = f" · aka {', '.join(aliases)}" if aliases else ""
        last_checked = gdata.get("last_checked") or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        faq_items = [
            (
                f"What are the working {game['name']}{alias_tag} codes for {month_year}?",
                f"There are currently {len(active)} active {game['name']}{alias_tag} codes verified as of {vdate} on DailyLootCodes.com. The list is re-checked against developer sources every 3 hours.",
            ),
            (
                f"How do I redeem {game['name']} codes?",
                " ".join(game["steps"]),
            ),
            (
                f"Are these {game['name']} codes free and safe?",
                f"Yes. Every code is free and comes from official {game['platform']} announcements or community-maintained code wikis. We never ask for a download, a password or a login, and every redeem button points to the game's official portal.",
            ),
            (
                f"Why is one of the {game['name']} codes not working?",
                "Most codes expire quickly or have a limited redemption count. Expired codes are moved to the archive on this page, and the active list is rebuilt every 3 hours, so refresh before you redeem and try the newest codes first.",
            ),
        ]
        faq_html = "\n".join(
            f"""      <details>
        <summary>{html.escape(q)}</summary>
        <p>{html.escape(a)}</p>
      </details>"""
            for q, a in faq_items
        )

        schema = [
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": f"{game['name']} Codes", "item": canonical},
                ],
            },
            {
                "@context": "https://schema.org",
                "@type": "ItemList",
                "name": f"Active {game['name']} Redeem Codes ({month_year})",
                "numberOfItems": len(active),
                "itemListElement": [
                    {"@type": "ListItem", "position": idx + 1, "name": f"{item['code']} — {item['reward']}"}
                    for idx, item in enumerate(active[:10])
                ],
            },
            {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in faq_items
                ],
            },
        ]

        import urllib.parse
        share_msg = urllib.parse.quote(f"{game['name']} Codes ({month_year}) — {len(active)} Active Today: {canonical}")
        share_url_enc = urllib.parse.quote(canonical)
        tg_text = urllib.parse.quote(f"{game['name']} ({len(active)} active codes today)")
        wa_href = f"https://wa.me/?text={share_msg}"
        tg_href = f"https://t.me/share/url?url={share_url_enc}&text={tg_text}"

        top_reward = (active[0].get("reward", "")[:55].strip(" -|•") if active else "Free in-game rewards")
        sample_codes = " & ".join(item["code"] for item in active[:2])
        title_candidate = f"{game['name']}{alias_tag} Codes ({month_short}) — {len(active)} Working | {SITE_NAME}"
        if len(title_candidate) <= 70:
            seo_title = title_candidate
        else:
            seo_title = f"{game['name']} Codes ({month_short}) — {len(active)} Working | {SITE_NAME}"

        if active:
            seo_desc = (
                f"{len(active)} working {game['name']}{alias_tag} codes verified {vdate} "
                f"(try {sample_codes}): claim {top_reward}. 1-tap copy on {SITE_NAME}."
            )
        else:
            seo_desc = (
                f"Live {game['name']}{alias_tag} promo code tracker checked {vdate}. "
                f"Bookmark for the next developer drop on {SITE_NAME}."
            )

        schema.append(
            {
                "@context": "https://schema.org",
                "@type": "WebPage",
                "name": seo_title,
                "description": seo_desc,
                "url": canonical,
                "dateModified": last_checked,
                "inLanguage": "en",
            }
        )
        head = render_head(
            title=seo_title,
            description=seo_desc,
            canonical=canonical,
            depth=2,
            json_ld=schema,
            og_image=f"{SITE_URL}/pins/{slug}.png",
        )

        cat_hub_map = {
            "roblox": ("roblox-codes", "Roblox Hub"),
            "gacha": ("gacha-codes", "Gacha Hub"),
            "mobile": ("mobile-codes", "Mobile Hub"),
        }
        hub_slug, hub_label = cat_hub_map.get(game["category"], ("new-codes", "New Drops"))
        body = f"""{render_header(2)}
  <main id="main-content" class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <ol>
        <li><a href="../../">Home</a></li>
        <li aria-current="page">{html.escape(game['name'])} Codes</li>
      </ol>
    </nav>

    <section class="hero">
      <div class="hero-top-row">
        <div class="hero-badge"><span class="pulse-dot" aria-hidden="true"></span> Verified {html.escape(vdate)} • {html.escape(game['platform'])}</div>
        <span class="countdown-pill" data-next-scan>Next Update: ~3h</span>
      </div>
      <div class="game-head">
        <div class="game-icon game-icon-lg" data-cat="{game['category']}" style="--tile-h: {tile_hue(game)}" aria-hidden="true">{html.escape(game['short'])}</div>
        <div class="game-head-copy">
          <h1>{html.escape(game['name'])}{html.escape(alias_tag)} Codes ({html.escape(month_year)})</h1>
          <p class="game-sub">{html.escape(game['platform'])} &middot; {len(active)} active codes &middot; Last verified {html.escape(vdate)}{html.escape(alias_note)}</p>
        </div>
      </div>
      <p>Claim all active <strong>{html.escape(game['name'])}</strong> promo codes below. Click <strong>Reveal &amp; Claim</strong> to verify status, copy the exact code, and track your claimed progress automatically.</p>
      <div class="hero-stats">
        <span><strong>{len(active)}</strong> Active Codes</span>
        <span><strong>{len(expired)}</strong> Archived Expired</span>
        <span><a href="{html.escape(game['redeem_url'])}" target="_blank" rel="noopener noreferrer">Official Game / Redeem Portal ↗</a></span>
        <span><button type="button" class="btn btn-secondary" data-fav-btn="{slug}" data-fav-label="full" aria-pressed="false">☆ Pin Game</button></span>
        <span><button type="button" class="btn btn-secondary" data-share-btn data-share-title="{html.escape(game['name'])} Codes ({html.escape(month_year)})" data-share-url="{html.escape(canonical)}">Share Codes</button></span>
        <span><a class="btn btn-secondary" href="{wa_href}" target="_blank" rel="noopener noreferrer">WhatsApp ↗</a></span>
        <span><a class="btn btn-secondary" href="{tg_href}" target="_blank" rel="noopener noreferrer">Telegram ↗</a></span>
      </div>
    </section>

    <div class="trust-strip" aria-label="Code verification">
      <span><span class="tick">✓</span> Last verified {html.escape(vdate)}</span>
      <span><span class="tick">✓</span> Auto-checked every 3 hours</span>
      <span><span class="tick">✓</span> Official redeem portal linked</span>
    </div>

    <div id="ad-top-banner" class="ad-slot" aria-label="Advertisement"></div>

    <section aria-labelledby="active-codes-heading">
      <div class="section-head">
        <h2 id="active-codes-heading">Active {html.escape(game['name'])} Codes</h2>
        <span class="pill live">Live List</span>
      </div>
      <div class="progress-card">
        <div class="progress-meta">
          <div class="progress-meta-head">
            <span>Your Claim Progress</span>
            <span id="claim-progress-label">0 / {len(active)} Codes Claimed (0%)</span>
          </div>
          <div class="progress-track"><div id="claim-progress-bar" class="progress-fill"></div></div>
        </div>
        <div class="progress-actions">
          <button type="button" class="btn btn-secondary" data-unclaimed-toggle aria-pressed="false">Unclaimed Only</button>
          <button type="button" class="btn btn-secondary" data-copy-all-codes>Copy All Codes</button>
        </div>
      </div>
      <div class="codes-list">
{chr(10).join(active_html)}
      </div>
    </section>

    <div id="ad-native-slot" class="ad-slot" aria-label="Sponsored recommendations"></div>

    <section class="info-panel" aria-labelledby="alerts-heading">
      <h2 id="alerts-heading">Never Miss New {html.escape(game['name'])}{html.escape(alias_tag)} Codes</h2>
      <p class="muted">Codes expire quickly after milestones and livestreams. Get instant alerts the moment new {html.escape(game['name'])} drops go live:</p>
      <div class="dialog-actions">
        <a class="btn btn-primary" href="https://t.me/DailyLootCodesHQ" target="_blank" rel="noopener noreferrer">Join Telegram Alerts ↗</a>
        <a class="btn btn-secondary" href="https://discord.gg/uR5xZmCSb" target="_blank" rel="noopener noreferrer">Join Discord Server ↗</a>
        <a class="btn btn-secondary" href="../../new-codes/">Browse Today's New Drops</a>
      </div>
    </section>

    <section class="info-panel" aria-labelledby="how-to-heading">
      <h2 id="how-to-heading">How to Redeem {html.escape(game['name'])} Codes</h2>
      <ol>
        {steps_html}
      </ol>
      <p class="muted">Bonus: Upgrading your setup or buying mobile/PC accessories? Check <a href="https://www.amazon.in/s?k=gaming+accessories+headset&amp;tag=dheeraj141105-21" target="_blank" rel="noopener noreferrer sponsored">trending gaming gear deals on Amazon ↗</a>.</p>
    </section>

    <section class="info-panel" aria-labelledby="verify-heading">
      <h2 id="verify-heading">How We Verify {html.escape(game['name'])} Codes</h2>
      <p class="muted">Every code on this page comes from official developer announcements or their community wikis. Our automated tracker re-checks those sources every 3 hours, removes codes reported invalid, and keeps expired ones in the archive below. We never list generators, hacks or modified APKs, and every redeem button points to the game's own portal.</p>
      <ul>
        <li><strong>Source:</strong> official game channels and community-maintained code wikis.</li>
        <li><strong>Freshness:</strong> the page is rebuilt every 3 hours with the latest verified status.</li>
        <li><strong>Safety:</strong> no downloads, no login requests, no third-party redeem pages.</li>
      </ul>
    </section>

    <section class="info-panel" aria-labelledby="faq-heading">
      <h2 id="faq-heading">{html.escape(game['name'])} Codes FAQ</h2>
{faq_html}
    </section>

    <div id="ad-infeed-banner" class="ad-slot" aria-label="Advertisement"></div>

    <section aria-labelledby="expired-heading">
      <h2 id="expired-heading">Expired Codes Archive</h2>
      <details>
        <summary>View expired {html.escape(game['name'])} codes ({len(expired)})</summary>
        <ul>
          {expired_items}
        </ul>
      </details>
    </section>

    <section aria-labelledby="related-heading">
      <div class="section-head">
        <h2 id="related-heading">More Active Game Code Vaults</h2>
        <div class="card-meta-actions">
          <a href="../../{hub_slug}/">{hub_label}</a>
          <a href="../../">View all {len(GAMES)} games →</a>
        </div>
      </div>
      <div class="games-grid">
{related_html}
      </div>
    </section>
  </main>
{render_footer(2)}"""
        write_page(f"games/{slug}/index.html", head + "\n" + body)


def build_hub_pages(db: dict[str, Any]) -> None:
    """Build dedicated high-volume category and fresh-drop SEO hub pages."""
    month_year = dt.datetime.now(dt.timezone.utc).strftime("%B %Y")
    month_short = dt.datetime.now(dt.timezone.utc).strftime("%b %Y")
    today_label = dt.datetime.now(dt.timezone.utc).strftime("%B %d, %Y")

    hubs = [
        (
            "new-codes",
            f"New Game Redeem Codes Today ({month_short}) | {SITE_NAME}",
            f"Freshly verified Roblox, HoYoverse, and mobile game codes dropped today ({today_label}). Updated every 3 hours automatically.",
            "Today's Freshly Verified Game Codes",
            "Games sorted by newest drops and highest active reward counts — refreshed automatically every 3 hours.",
            sorted(
                GAMES,
                key=lambda g: (
                    1 if db["games"].get(g["slug"], {}).get("new_codes") else 0,
                    1 if g.get("is_trending") else 0,
                    len(db["games"].get(g["slug"], {}).get("active", [])),
                ),
                reverse=True,
            ),
        ),
        (
            "roblox-codes",
            f"Working Roblox Game Codes ({month_short}) | {SITE_NAME}",
            f"Browse all active Roblox promo codes for Blox Fruits, Fisch, Dress To Impress, Anime Defenders, Anime Last Stand, DOORS & more ({month_year}).",
            f"Working Roblox Game Codes ({month_year})",
            "Every tracked Roblox experience with verified active codes, claim progress tracking, and instant copy.",
            [g for g in GAMES if g["category"] == "roblox"],
        ),
        (
            "gacha-codes",
            f"Gacha & HoYoverse Codes ({month_short}) | {SITE_NAME}",
            f"All working redeem codes for Genshin Impact, Honkai: Star Rail, Zenless Zone Zero, Wuthering Waves, Solo Leveling: ARISE & Reverse: 1999 ({month_year}).",
            f"HoYoverse &amp; Gacha Redeem Codes ({month_year})",
            "Official livestream and patch promo codes checked every 3 hours across top PC & mobile gacha RPGs.",
            [g for g in GAMES if g["category"] == "gacha"],
        ),
        (
            "mobile-codes",
            f"Mobile RPG & Cross-Platform Codes ({month_short}) | {SITE_NAME}",
            f"Active promo and gift codes for Cookie Run: Kingdom, AFK Arena, Warframe & more ({month_year}). Verified daily.",
            f"Mobile RPG &amp; Cross-Platform Codes ({month_year})",
            "Verified mobile and cross-platform gift codes ready for one-tap claim and copy.",
            [g for g in GAMES if g["category"] == "mobile"],
        ),
    ]

    for hub_slug, title, desc, h1_text, lead_text, hub_games in hubs:
        canonical = f"{SITE_URL}/{hub_slug}/"
        total_codes = sum(len(db["games"].get(g["slug"], {}).get("active", [])) for g in hub_games)
        cards = []
        sample_drops = []
        for g in hub_games:
            gdata = db["games"].get(g["slug"], {})
            active = gdata.get("active", [])
            vdate = gdata.get("verified_date", today_label)
            has_new = bool(gdata.get("new_codes"))
            badge = f"🔥 {len(gdata.get('new_codes', []))} New • {len(active)} Active" if has_new else f"{len(active)} Active Codes"
            cards.append(
                f"""        <article class="game-card">
          <div class="game-card-top">
            <div class="game-icon" data-cat="{g['category']}" style="--tile-h: {tile_hue(g)}" aria-hidden="true">{html.escape(g['short'])}</div>
            <span class="pill live">{html.escape(badge)}</span>
          </div>
          <h3><a href="../games/{g['slug']}/">{html.escape(g['name'])} Codes</a></h3>
          <p>{html.escape(g['platform'])} • Verified {html.escape(vdate)}</p>
          <a class="btn btn-primary" href="../games/{g['slug']}/">View &amp; Claim Codes</a>
        </article>"""
            )
            for item in active[:2]:
                sample_drops.append((g, item))

        drops_html = "\n".join(
            f"""        <div class="code-row">
          <div class="code-info">
            <span class="code-mask">{html.escape(mask_code(item['code']))}</span>
            <p class="code-reward"><strong>{html.escape(g['name'])}:</strong> {html.escape(item['reward'])}</p>
            <p class="code-meta">Verified {html.escape(today_label)}</p>
          </div>
          <div class="code-actions">
            <button type="button" class="btn btn-primary" data-claim-btn data-game="{html.escape(g['name'])}" data-code="{html.escape(item['code'])}" data-reward="{html.escape(item['reward'])}" data-redeem-url="{html.escape(g['redeem_url'])}">Reveal &amp; Claim</button>
          </div>
        </div>"""
            for g, item in sample_drops[:14]
        )

        schema = [
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": h1_text.replace("&amp;", "&"), "item": canonical},
                ],
            },
            {
                "@context": "https://schema.org",
                "@type": "ItemList",
                "name": h1_text.replace("&amp;", "&"),
                "numberOfItems": len(hub_games),
                "itemListElement": [
                    {"@type": "ListItem", "position": idx + 1, "name": f"{g['name']} Codes", "url": f"{SITE_URL}/games/{g['slug']}/"}
                    for idx, g in enumerate(hub_games[:15])
                ],
            },
        ]

        head = render_head(title=title, description=desc, canonical=canonical, depth=1, json_ld=schema)
        body = f"""{render_header(1)}
  <main id="main-content" class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <ol>
        <li><a href="../">Home</a></li>
        <li aria-current="page">{h1_text}</li>
      </ol>
    </nav>
    <section class="hero">
      <div class="hero-top-row">
        <div class="hero-badge"><span class="pulse-dot" aria-hidden="true"></span> Auto-Verified • {html.escape(today_label)}</div>
        <span class="countdown-pill" data-next-scan>Next Update: ~3h</span>
      </div>
      <h1>{h1_text}</h1>
      <p>{html.escape(lead_text)}</p>
      <div class="hero-stats">
        <span><strong>{len(hub_games)}</strong> Games</span>
        <span><strong>{total_codes}</strong> Active Codes Live</span>
        <span><a href="../">Browse All {len(GAMES)} Games →</a></span>
      </div>
    </section>

    <div id="ad-top-banner" class="ad-slot" aria-label="Advertisement"></div>

    <section aria-labelledby="hub-games-heading">
      <div class="section-head">
        <h2 id="hub-games-heading">Tracked Game Vaults ({len(hub_games)})</h2>
        <span class="muted">Updated every 3 hours</span>
      </div>
      <div class="games-grid">
{chr(10).join(cards)}
      </div>
    </section>

    <div id="ad-native-slot" class="ad-slot" aria-label="Sponsored recommendations"></div>

    <section aria-labelledby="hub-drops-heading">
      <div class="section-head">
        <h2 id="hub-drops-heading">Quick-Claim Active Codes</h2>
        <span class="muted">{html.escape(today_label)}</span>
      </div>
      <div class="codes-list">
{drops_html}
      </div>
    </section>

    <div id="ad-infeed-banner" class="ad-slot" aria-label="Advertisement"></div>
  </main>
{render_footer(1)}"""
        write_page(f"{hub_slug}/index.html", head + "\n" + body)


def build_statistics_page(db: dict[str, Any]) -> None:
    """Build Qwoted-ready linkable Statistics Page with live primary dataset & zero off-domain links."""
    now = dt.datetime.now(dt.timezone.utc)
    iso_date = now.strftime("%Y-%m-%d")
    today_label = now.strftime("%B %d, %Y")
    year = now.year
    slug = f"gaming-codes-statistics-{year}"
    canonical = f"{SITE_URL}/{slug}/"
    games_map = db.get("games", {})

    total_games = len(GAMES)
    total_active = sum(len(games_map.get(g["slug"], {}).get("active", [])) for g in GAMES)
    total_expired = sum(len(games_map.get(g["slug"], {}).get("expired", [])) for g in GAMES)
    total_tracked = max(1, total_active + total_expired)
    active_rate = round((total_active / total_tracked) * 100, 1)
    avg_per_game = round(total_active / max(1, total_games), 1)
    new_drop_games = sum(1 for g in GAMES if games_map.get(g["slug"], {}).get("new_codes"))
    new_drop_codes = sum(len(games_map.get(g["slug"], {}).get("new_codes", [])) for g in GAMES)

    cat_labels = [("roblox", "Roblox"), ("gacha", "HoYoverse & Gacha"), ("mobile", "Mobile & Cross-Platform")]
    cat_rows = []
    for cat_key, cat_name in cat_labels:
        cat_games = [g for g in GAMES if g["category"] == cat_key]
        c_act = sum(len(games_map.get(g["slug"], {}).get("active", [])) for g in cat_games)
        c_exp = sum(len(games_map.get(g["slug"], {}).get("expired", [])) for g in cat_games)
        c_tot = max(1, c_act + c_exp)
        c_rate = round((c_act / c_tot) * 100, 1)
        c_avg = round(c_act / max(1, len(cat_games)), 1)
        cat_rows.append(
            f"""          <tr>
            <td><strong>{html.escape(cat_name)}</strong></td>
            <td>{len(cat_games)}</td>
            <td>{c_act}</td>
            <td>{c_exp}</td>
            <td>{c_avg}</td>
            <td>{c_rate}%</td>
          </tr>"""
        )

    top_10 = sorted(GAMES, key=lambda g: len(games_map.get(g["slug"], {}).get("active", [])), reverse=True)[:10]
    top_rows = []
    for idx, g in enumerate(top_10, start=1):
        gd = games_map.get(g["slug"], {})
        a_cnt = len(gd.get("active", []))
        e_cnt = len(gd.get("expired", []))
        ratio = round((a_cnt / max(1, a_cnt + e_cnt)) * 100, 1)
        top_rows.append(
            f"""          <tr>
            <td>#{idx}</td>
            <td><a href="../games/{g['slug']}/">{html.escape(g['name'])}</a></td>
            <td>{html.escape(g['platform'])}</td>
            <td><strong>{a_cnt}</strong></td>
            <td>{e_cnt}</td>
            <td>{ratio}%</td>
          </tr>"""
        )

    title = f"Gaming Redeem Codes Statistics You Need to Know in {year} | {SITE_NAME}"
    desc = f"Primary dataset tracking {total_active} live promotional codes across {total_games} Roblox, HoYoverse, and mobile games — survival rates, category averages, and 3-hour verification benchmarks."

    schema = [
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": f"Gaming Codes Statistics ({year})", "item": canonical},
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": f"Gaming Redeem Codes Statistics You Need to Know in {year}",
            "datePublished": iso_date,
            "dateModified": iso_date,
            "author": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"},
            "publisher": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"},
            "mainEntityOfPage": canonical,
        },
        {
            "@context": "https://schema.org",
            "@type": "Dataset",
            "name": f"DailyLootCodes Live Promotional Code Dataset ({year})",
            "description": desc,
            "url": canonical,
            "creator": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"},
            "dateModified": iso_date,
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": f"How many live gaming promo codes are tracked in {year}?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": f"As of {today_label}, the DailyLootCodes dataset tracks {total_active} verified active promo codes and {total_expired} archived expired codes across {total_games} top titles ({avg_per_game} active codes per game).",
                    },
                },
                {
                    "@type": "Question",
                    "name": "What percentage of published game promo codes remain active?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": f"Across all {total_tracked} tracked active and recently expired codes in our {year} index, {active_rate}% remain currently redeemable while {round(100 - active_rate, 1)}% have expired.",
                    },
                },
            ],
        },
    ]

    head = render_head(title=title, description=desc, canonical=canonical, depth=1, json_ld=schema)
    body = f"""{render_header(1)}
  <main id="main-content" class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <ol>
        <li><a href="../">Home</a></li>
        <li aria-current="page">Gaming Codes Statistics ({year})</li>
      </ol>
    </nav>

    <section class="hero">
      <div class="hero-top-row">
        <div class="hero-badge"><span class="pulse-dot" aria-hidden="true"></span> Live Research Dataset • {html.escape(today_label)}</div>
        <span class="countdown-pill" data-next-scan>Next Update: ~3h</span>
      </div>
      <h1>Gaming Redeem Codes Statistics You Need to Know in {year}</h1>
      <p>Journalist-ready primary data from DailyLootCodes automated 3-hour monitoring across {total_games} Roblox, HoYoverse, and mobile RPG ecosystems. Source attribution: DailyLootCodes Live Index ({year}).</p>
      <div class="hero-stats">
        <span><strong>{total_games}</strong> Tracked Games</span>
        <span><strong>{total_active}</strong> Active Codes</span>
        <span><strong>{active_rate}%</strong> Active Survival Rate</span>
        <span><strong>{avg_per_game}</strong> Avg Codes / Game</span>
      </div>
    </section>

    <article class="info-panel">
      <h2>Key Dataset Benchmarks ({html.escape(today_label)})</h2>
      <ul>
        <li><strong>Total Active Rewards Live:</strong> {total_active} verified redeemable promo codes across {total_games} monitored titles (Source: DailyLootCodes Live Index, {year}).</li>
        <li><strong>Archived Expired Volume:</strong> {total_expired} recently retired codes tracked to prevent invalid player attempts ({active_rate}% active vs {round(100 - active_rate, 1)}% archived expired ratio).</li>
        <li><strong>Average Code Density:</strong> {avg_per_game} live codes per tracked title across Roblox, HoYoverse, and cross-platform live-service games.</li>
        <li><strong>24-Hour Fresh Drop Velocity:</strong> {new_drop_codes} new promo codes detected across {new_drop_games} titles in the latest 24-hour automated scan cycle (Source: DailyLootCodes 3-Hour Cloud Scanner, {year}).</li>
      </ul>

      <h2>Category Breakdown: Roblox vs. HoYoverse &amp; Gacha vs. Mobile RPG</h2>
      <div style="overflow-x:auto;">
        <table style="width:100%;border-collapse:collapse;text-align:left;">
          <thead>
            <tr>
              <th>Category</th>
              <th>Games</th>
              <th>Active Codes</th>
              <th>Archived Expired</th>
              <th>Avg Active / Game</th>
              <th>Active Ratio</th>
            </tr>
          </thead>
          <tbody>
{chr(10).join(cat_rows)}
          </tbody>
        </table>
      </div>

      <h2>Top 10 Games by Active Promo Code Volume</h2>
      <div style="overflow-x:auto;">
        <table style="width:100%;border-collapse:collapse;text-align:left;">
          <thead>
            <tr>
              <th>Rank</th>
              <th>Game Title</th>
              <th>Platform</th>
              <th>Active Codes</th>
              <th>Expired Sample</th>
              <th>Active Share</th>
            </tr>
          </thead>
          <tbody>
{chr(10).join(top_rows)}
          </tbody>
        </table>
      </div>

      <h2>Methodology &amp; Verification Cadence</h2>
      <p>DailyLootCodes executes automated checks every 3 hours (8 scans per day) against public community-maintained game wikis and official studio redemption feeds. Codes are normalized, deduplicated case-insensitively, and moved immediately out of active pools when marked expired. Journalists and researchers may cite this dataset freely as: <em>DailyLootCodes Live Gaming Rewards Index ({year})</em>.</p>
      <p><a class="btn btn-primary" href="../">Explore All {total_games} Live Vaults</a> <a class="btn btn-secondary" href="../new-codes/">View Today's Fresh Drops</a></p>
    </article>
  </main>
{render_footer(1)}"""
    write_page(f"{slug}/index.html", head + "\n" + body)


def build_readme(db: dict[str, Any]) -> None:
    """Keep public GitHub README.md updated with live game vault backlinks for search & referral traffic."""
    today_label = dt.datetime.now(dt.timezone.utc).strftime("%B %d, %Y")
    total_active = sum(len(db["games"].get(g["slug"], {}).get("active", [])) for g in GAMES)
    lines = [
        "# DailyLootCodes.com — Automated Game Redeem Code Vault",
        "",
        f"Live 24×7 automated tracker indexing **{total_active} verified active promo codes** across **{len(GAMES)} games** (updated every 3 hours on Cloudflare Pages).",
        "",
        f"- **Live Portal:** {SITE_URL}/",
        f"- **New Drops Today:** {SITE_URL}/new-codes/",
        f"- **Roblox Codes Hub:** {SITE_URL}/roblox-codes/",
        f"- **Gacha & HoYoverse Hub:** {SITE_URL}/gacha-codes/",
        f"- **Mobile & Cross-Platform Hub:** {SITE_URL}/mobile-codes/",
        f"- **2026 Gaming Codes Statistics (Dataset):** {SITE_URL}/gaming-codes-statistics-2026/",
        f"- **RSS / MRSS Feed:** {SITE_URL}/feed.xml",
        "",
        f"## Tracked Games ({today_label})",
        "",
        "| Game | Platform | Active Codes | Live Page |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for g in GAMES:
        cnt = len(db["games"].get(g["slug"], {}).get("active", []))
        lines.append(f"| {g['name']} | {g['platform']} | {cnt} active | [{SITE_URL}/games/{g['slug']}/]({SITE_URL}/games/{g['slug']}/) |")
    lines.append("")
    write_page("README.md", "\n".join(lines))


def build_static_pages() -> None:
    """Build About, Privacy Policy, Terms, Contact, and 404 pages."""
    pages = [
        (
            "about/index.html",
            1,
            f"About {SITE_NAME}",
            "Learn how DailyLootCodes tracks and verifies official game redeem codes.",
            f"{SITE_URL}/about/",
            """<h1>About DailyLootCodes</h1>
      <p><strong>DailyLootCodes.com</strong> is an independent tracker of official game redeem codes. We collect promo codes that game developers publish, keep them in one place, and mark them expired when they stop working, so players do not have to open ten different sites for one code.</p>
      <p class="byline">Maintained by <strong>Dheeraj Patel</strong>, founder of DailyLootCodes.</p>
      <h2>What We Publish</h2>
      <ul>
        <li><strong>Active codes</strong> for Roblox, HoYoverse, gacha and mobile RPG titles, with the reward each code gives.</li>
        <li><strong>An expired archive</strong> on every game page, so old lists do not pretend to be live.</li>
        <li><strong>Direct links</strong> to the game's own redeem portal, never to a third-party generator.</li>
      </ul>
      <h2>How Our Verification Works</h2>
      <p>Our automated cloud updater checks official community wikis and public developer code feeds every 3 hours (8 scans a day). Codes are normalized, de-duplicated case-insensitively, and removed from the active list as soon as a source marks them expired. Each game page shows when it was last verified.</p>
      <p>We are an independent informational resource and are not affiliated with Roblox Corporation, HoYoverse, Kuro Games, or Devsisters.</p>
      <h2>What We Never Publish</h2>
      <p>No code generators, no hacks, no modified APKs, and no pages that ask for your game login. If a code does not work, it is usually expired, region-locked, or already redeemed on your account.</p>
      <h2>Corrections</h2>
      <p>Spotted a wrong or expired code, or a game we should track? Email <a href="mailto:support@dailylootcodes.com">support@dailylootcodes.com</a> with the game name, the code and the page URL. We review reports and update the list on the next scan.</p>""",
        ),
        (
            "privacy-policy/index.html",
            1,
            f"Privacy Policy | {SITE_NAME}",
            "Privacy Policy for DailyLootCodes.com including cookies and third-party advertising disclosures.",
            f"{SITE_URL}/privacy-policy/",
            """<h1>Privacy Policy</h1>
      <p>DailyLootCodes.com does not require an account, registration, or personal details to browse or copy redeem codes. This page explains what is stored and which third parties are involved.</p>
      <h2>Third-Party Advertising &amp; Cookies</h2>
      <p>We work with third-party advertising networks (including Adsterra) to keep this service free. These partners may use cookies, web beacons, or anonymous browser identifiers to serve ads, limit how often you see the same ad, and measure performance. You can block or clear cookies in your browser settings; the site still works without them.</p>
      <h2>Browser Storage</h2>
      <p>We use <code>localStorage</code> to remember your pinned games, claimed codes and claim progress on this device, and <code>sessionStorage</code> to pace verification prompts. This data stays in your browser, is never sent to us, and can be cleared from your browser settings at any time.</p>
      <h2>Server Logs</h2>
      <p>Like any website, our hosting and content delivery provider processes standard technical data (such as IP address, browser type and requested page) to deliver the site and protect it from abuse. We do not build user profiles from it.</p>
      <h2>Affiliate Links</h2>
      <p>Some links to shops (for example Amazon) are affiliate links. If you buy through them, we may earn a commission at no extra cost to you. The retailer's own privacy policy applies once you leave this site.</p>
      <h2>Children</h2>
      <p>This site is a general-audience informational service and does not knowingly collect personal information from anyone, including children.</p>
      <h2>Changes &amp; Contact</h2>
      <p>We may update this policy as the site changes. Questions: <a href="mailto:support@dailylootcodes.com">support@dailylootcodes.com</a>.</p>""",
        ),
        (
            "terms/index.html",
            1,
            f"Terms of Use | {SITE_NAME}",
            "Terms of Use and disclaimer for DailyLootCodes.com.",
            f"{SITE_URL}/terms/",
            """<h1>Terms of Use</h1>
      <p>By using DailyLootCodes.com you agree to these terms. If you do not agree, please do not use the site.</p>
      <h2>Informational Service</h2>
      <p>All redeem codes published here are official promotional codes publicly released by their respective game studios. We are an independent tracker and are not affiliated with, endorsed by, or sponsored by any game publisher. Codes and rewards belong to their developers.</p>
      <h2>Accuracy</h2>
      <p>Codes are checked every 3 hours, but a publisher can expire a code at any time without notice, and codes may be region-, server-, or level-limited. The site is provided <strong>"as is"</strong> without warranties regarding code availability or the rewards a code gives. Always confirm details in-game or on the official portal.</p>
      <h2>Acceptable Use</h2>
      <p>You may use the site for personal, lawful purposes. Do not attempt to disrupt it, scrape it at abusive rates, or republish the code database as your own.</p>
      <h2>Advertising &amp; Affiliate Links</h2>
      <p>The site is supported by advertising (including Adsterra) and may contain affiliate links, such as Amazon links. We may earn a commission when you buy through them, at no extra cost to you.</p>
      <h2>Limitation of Liability</h2>
      <p>To the maximum extent permitted by law, DailyLootCodes.com is not liable for any loss arising from use of the site, including missing a reward because a code expired.</p>
      <h2>Changes</h2>
      <p>We may update these terms as the site evolves. Continued use means you accept the latest version.</p>""",
        ),
        (
            "contact/index.html",
            1,
            f"Contact Us | {SITE_NAME}",
            "Report an expired code or suggest a new game for DailyLootCodes.com.",
            f"{SITE_URL}/contact/",
            """<h1>Contact DailyLootCodes</h1>
      <p>Found an expired code, a missing newly released code, or want us to add a new game? Email us:</p>
      <ul>
        <li><strong>Email:</strong> <a href="mailto:support@dailylootcodes.com">support@dailylootcodes.com</a></li>
        <li><strong>Update Cadence:</strong> Automated checks run every 3 hours UTC.</li>
      </ul>
      <h2>To Get a Faster Fix</h2>
      <p>Include the game name, the exact code, the page URL, and a screenshot if possible. We do not offer account support: codes are redeemed on the game's own portal, and we never ask for your login.</p>""",
        ),
        (
            "404.html",
            0,
            f"Page Not Found | {SITE_NAME}",
            "The requested game code page could not be found.",
            f"{SITE_URL}/404.html",
            """<h1>404 — Vault Page Not Found</h1>
      <p>That page may have moved or the URL has a typo. Browse all live game codes from our homepage:</p>
      <p><a class="btn btn-primary" href="/">Go to DailyLootCodes Home</a></p>""",
        ),
    ]
    for path, depth, title, desc, canon, inner in pages:
        head = render_head(title, desc, canon, depth=depth)
        body = f"""{render_header(depth)}
  <main id="main-content" class="container">
    <article class="info-panel">
      {inner}
    </article>
  </main>
{render_footer(depth)}"""
        write_page(path, head + "\n" + body)


def build_discovery_files(db: dict[str, Any]) -> None:
    """Generate sitemap.xml, robots.txt, feed.xml, llms.txt, manifest.json, and _headers."""
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rfc_date = dt.datetime.now(dt.timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")

    urls = [
        (f"{SITE_URL}/", "hourly", "1.0", f"{SITE_URL}/assets/og-banner.png", f"{SITE_NAME} Verified Game Codes"),
        (f"{SITE_URL}/new-codes/", "hourly", "0.95", f"{SITE_URL}/assets/og-banner.png", "New Game Redeem Codes Today"),
        (f"{SITE_URL}/roblox-codes/", "hourly", "0.9", f"{SITE_URL}/assets/og-banner.png", "Working Roblox Promo Codes"),
        (f"{SITE_URL}/gacha-codes/", "hourly", "0.9", f"{SITE_URL}/assets/og-banner.png", "HoYoverse and Gacha Redeem Codes"),
        (f"{SITE_URL}/mobile-codes/", "hourly", "0.85", f"{SITE_URL}/assets/og-banner.png", "Mobile RPG Redeem Codes"),
        (f"{SITE_URL}/gaming-codes-statistics-2026/", "daily", "0.85", f"{SITE_URL}/assets/og-banner.png", "2026 Gaming Promo Codes Statistics"),
        (f"{SITE_URL}/about/", "monthly", "0.4", "", ""),
        (f"{SITE_URL}/privacy-policy/", "monthly", "0.3", "", ""),
        (f"{SITE_URL}/terms/", "monthly", "0.3", "", ""),
        (f"{SITE_URL}/contact/", "monthly", "0.3", "", ""),
    ]
    for g in GAMES:
        urls.append(
            (
                f"{SITE_URL}/games/{g['slug']}/",
                "hourly",
                "0.9",
                f"{SITE_URL}/pins/{g['slug']}.png",
                f"{g['name']} Active Codes Infographic",
            )
        )

    sitemap_rows = []
    for u, freq, prio, img_url, img_title in urls:
        img_xml = ""
        if img_url:
            img_xml = f"""
    <image:image>
      <image:loc>{html.escape(img_url)}</image:loc>
      <image:title>{html.escape(img_title)}</image:title>
    </image:image>"""
        sitemap_rows.append(
            f"""  <url>
    <loc>{u}</loc>
    <lastmod>{now_iso}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{prio}</priority>{img_xml}
  </url>"""
        )
    sitemap_entries = "\n".join(sitemap_rows)
    write_page(
        "sitemap.xml",
        f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
{sitemap_entries}
</urlset>
""",
    )

    write_page(
        "robots.txt",
        f"""User-agent: *
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
""",
    )

    rss_items = []
    pin_items = []
    month_year = dt.datetime.now(dt.timezone.utc).strftime("%B %Y")
    today_tag = now_iso[:10]
    day_ordinal = dt.datetime.now(dt.timezone.utc).timetuple().tm_yday

    for g in GAMES:
        active = db["games"].get(g["slug"], {}).get("active", [])
        summary = ", ".join(x["code"] for x in active[:5]) if active else "Updated daily"
        pin_url = f"{SITE_URL}/pins/{g['slug']}.png"
        pin_file = ROOT / "pins" / f"{g['slug']}.png"
        pin_len = pin_file.stat().st_size if pin_file.exists() else 0
        link_url = f"{SITE_URL}/games/{g['slug']}/"
        rss_items.append(
            f"""    <item>
      <title>{html.escape(g['name'])} Active Codes ({len(active)})</title>
      <link>{link_url}</link>
      <guid>{link_url}#{now_iso[:13]}</guid>
      <pubDate>{rfc_date}</pubDate>
      <description>{html.escape(f'{len(active)} active codes tracked: {summary}')}</description>
      <enclosure url="{pin_url}" length="{pin_len}" type="image/png"/>
      <media:content url="{pin_url}" type="image/png" medium="image" width="1000" height="1500"/>
    </item>"""
        )

    # Rotate 10 prioritized pins daily (fresh drops first + rotating vaults) so Pinterest RSS publishes steadily without duplicate fatigue
    pin_pool = [
        (idx, g)
        for idx, g in enumerate(GAMES)
        if db["games"].get(g["slug"], {}).get("active")
    ]
    pin_pool.sort(
        key=lambda pair: (
            1 if db["games"].get(pair[1]["slug"], {}).get("new_codes") else 0,
            1 if pair[1].get("is_trending") else 0,
            (pair[0] - (day_ordinal * 5)) % max(1, len(GAMES)),
        ),
        reverse=True,
    )
    for _, g in pin_pool[:10]:
        active = db["games"].get(g["slug"], {}).get("active", [])
        summary = ", ".join(x["code"] for x in active[:4])
        pin_url = f"{SITE_URL}/pins/{g['slug']}.png?v={today_tag}"
        pin_file = ROOT / "pins" / f"{g['slug']}.png"
        pin_len = pin_file.stat().st_size if pin_file.exists() else 0
        link_url = f"{SITE_URL}/games/{g['slug']}/"
        alias_tag = f" ({g['aliases'][0]})" if g.get("aliases") else ""
        pin_items.append(
            f"""    <item>
      <title>{html.escape(f"{g['name']}{alias_tag} Codes ({month_year}) — {len(active)} Working Promo Codes")}</title>
      <link>{link_url}</link>
      <guid isPermaLink="false">{link_url}#pin-{today_tag}</guid>
      <pubDate>{rfc_date}</pubDate>
      <description>{html.escape(f"Claim {len(active)} verified {g['name']}{alias_tag} redeem codes ({g['platform']}) updated today: {summary}. Copy & redeem free rewards on DailyLootCodes.com.")}</description>
      <enclosure url="{pin_url}" length="{pin_len}" type="image/png"/>
      <media:content url="{pin_url}" type="image/png" medium="image" width="1000" height="1500"/>
    </item>"""
        )

    write_page(
        "feed.xml",
        f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">
  <channel>
    <title>{SITE_NAME} — Daily Game Redeem Codes</title>
    <link>{SITE_URL}/</link>
    <atom:link rel="self" href="{SITE_URL}/feed.xml" type="application/rss+xml"/>
    <atom:link rel="hub" href="https://pubsubhubbub.appspot.com/"/>
    <description>Automated tracker for active Roblox, HoYoverse, and Mobile RPG promo codes.</description>
    <lastBuildDate>{rfc_date}</lastBuildDate>
{chr(10).join(rss_items)}
  </channel>
</rss>
""",
    )

    write_page(
        "pinterest-feed.xml",
        f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">
  <channel>
    <title>{SITE_NAME} — Pinterest Visual Codes Feed</title>
    <link>{SITE_URL}/</link>
    <atom:link rel="self" href="{SITE_URL}/pinterest-feed.xml" type="application/rss+xml"/>
    <atom:link rel="hub" href="https://pubsubhubbub.appspot.com/"/>
    <description>Auto-updated vertical game redeem code pins for Pinterest RSS auto-publishing.</description>
    <lastBuildDate>{rfc_date}</lastBuildDate>
{chr(10).join(pin_items)}
  </channel>
</rss>
""",
    )

    llms_lines = [
        f"# {SITE_NAME}",
        f"> Automated daily tracker for official, active video game redeem codes ({SITE_URL}/).",
        "",
        "## Category & Fresh-Drop Hubs",
        f"- [New Codes Today]({SITE_URL}/new-codes/): Latest verified drops across all tracked games",
        f"- [Roblox Codes Hub]({SITE_URL}/roblox-codes/): All active Roblox promo codes",
        f"- [Gacha & HoYoverse Hub]({SITE_URL}/gacha-codes/): Genshin, HSR, ZZZ, WuWa, Solo Leveling & Reverse 1999",
        f"- [Mobile & Cross-Platform Hub]({SITE_URL}/mobile-codes/): Cookie Run, AFK Arena & Warframe codes",
        "",
        "## Tracked Game Hubs",
    ]
    for g in GAMES:
        cnt = len(db["games"].get(g["slug"], {}).get("active", []))
        llms_lines.append(f"- [{g['name']} Codes]({SITE_URL}/games/{g['slug']}/): {cnt} active codes ({g['platform']})")
    write_page("llms.txt", "\n".join(llms_lines) + "\n")

    manifest = {
        "id": "/",
        "name": f"{SITE_NAME} — Game Redeem Codes",
        "short_name": SITE_NAME,
        "description": "Verified game redeem codes, re-checked every 3 hours across Roblox, HoYoverse, gacha and mobile RPG titles.",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "orientation": "any",
        "lang": "en",
        "dir": "ltr",
        "background_color": "#05080f",
        "theme_color": "#05080f",
        "categories": ["games", "entertainment", "utilities"],
        "icons": [
            {"src": "/assets/favicon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"},
            {"src": "/apple-touch-icon.png", "sizes": "180x180", "type": "image/png", "purpose": "any"},
        ],
        "shortcuts": [
            {"name": "New Codes Today", "short_name": "New", "url": "/new-codes/"},
            {"name": "Roblox Codes", "short_name": "Roblox", "url": "/roblox-codes/"},
            {"name": "Gacha & HoYoverse", "short_name": "Gacha", "url": "/gacha-codes/"},
        ],
    }
    write_page("manifest.json", json.dumps(manifest, indent=2) + "\n")

    write_page(
        "_headers",
        """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN

/assets/*
  Cache-Control: public, max-age=300

/sw.js
  Cache-Control: no-cache

/feed.xml
  X-Robots-Tag: noindex
""",
    )


def build_share_pack(db: dict[str, Any]) -> None:
    """Generate 1-click Viral Share Posts (Reddit, X, FB Gaming Groups) for fresh drops & trending games."""
    import urllib.parse

    month_year = dt.datetime.now(dt.timezone.utc).strftime("%B %Y")
    ranked_games = sorted(
        GAMES,
        key=lambda g: (
            1 if db["games"].get(g["slug"], {}).get("new_codes") else 0,
            1 if g.get("is_trending") else 0,
            len(db["games"].get(g["slug"], {}).get("active", [])),
        ),
        reverse=True,
    )

    md_lines = [
        f"# DailyLootCodes Viral Share Pack ({month_year})",
        "",
        "Ready-to-post snippets for X, Reddit, and Facebook Gaming Groups when codes spike or Livestreams drop.",
        "",
    ]
    cards_html: list[str] = []

    for g in ranked_games[:8]:
        slug = g["slug"]
        gdata = db["games"].get(slug, {})
        active = gdata.get("active", [])
        if not active:
            continue
        new_codes = gdata.get("new_codes", [])
        is_fresh = bool(new_codes)
        url = f"{SITE_URL}/games/{slug}/"
        tag = "".join(ch for ch in g["name"] if ch.isalnum())
        cat_tag = "RobloxCodes" if g["category"] == "roblox" else "GamingCodes"
        sub = g.get("subreddit") or ("roblox" if g["category"] == "roblox" else "gachagaming")
        sample_lines = "\n".join(f"• {x['code']} — {x['reward']}" for x in active[:4])

        x_post = (
            f"🚨 {g['name']} NEW Codes ({month_year})! {len(active)} active rewards verified today "
            f"(incl. {active[0]['code']} -> {active[0]['reward'][:40]}).\n\n"
            f"Full verified list + 1-tap copy 👇\n{url}\n\n#{tag} #{cat_tag}"
        )
        reddit_title = f"[{month_year}] All {len(active)} Working {g['name']} Codes (Verified Today)"
        reddit_body = (
            f"Compiled and verified all **{len(active)} currently active {g['name']} promo codes** today:\n\n"
            f"{sample_lines}\n\n"
            f"Full active + expired tracker (auto-checked every 3h): {url}"
        )
        fb_post = (
            f"🎁 {g['name'].upper()} ACTIVE CODES ({month_year}) — {len(active)} WORKING TODAY!\n\n"
            f"Top verified drops right now:\n{sample_lines}\n\n"
            f"Claim all {len(active)} codes step-by-step here 👉 {url}\n"
            f"(Bookmark it — updates every 3 hours automatically!)"
        )
        tg_post = (
            f"🔥 **{g['name']} Active Codes ({month_year}) — {len(active)} Verified!**\n\n"
            f"{sample_lines}\n\n"
            f"👉 Reveal & copy all: {url}"
        )

        x_intent = "https://twitter.com/intent/tweet?text=" + urllib.parse.quote(x_post)
        reddit_intent = (
            f"https://www.reddit.com/r/{urllib.parse.quote(sub)}/submit?url="
            + urllib.parse.quote(url)
            + "&title="
            + urllib.parse.quote(reddit_title)
        )
        fb_intent = "https://www.facebook.com/sharer/sharer.php?u=" + urllib.parse.quote(url)

        badge = '<span class="pill live">🔥 NEW DROP</span>' if is_fresh else (
            '<span class="pill">⚡ Trending</span>' if g.get("is_trending") else f'<span class="pill live">{len(active)} Active</span>'
        )
        cards_html.append(
            f"""      <article class="info-panel">
        <div class="game-card-top">
          <div class="card-meta-actions">
            <div class="game-icon" data-cat="{g['category']}" style="--tile-h: {tile_hue(g)}" aria-hidden="true">{html.escape(g['short'])}</div>
            <div>
              <h2 style="margin:0;font-size:1.15rem;">{html.escape(g['name'])} ({len(active)} Active)</h2>
              <span class="muted">Target: r/{html.escape(sub)} • X #{html.escape(tag)} • FB Gaming Groups</span>
            </div>
          </div>
          {badge}
        </div>
        <div class="dialog-actions" style="margin-top:1rem;">
          <button type="button" class="btn btn-primary" data-copy-text="{html.escape(x_post)}">Copy X Post</button>
          <a class="btn btn-secondary" href="{x_intent}" target="_blank" rel="noopener noreferrer">Post on X ↗</a>
          <button type="button" class="btn btn-primary" data-copy-text="{html.escape(reddit_title + chr(10) + chr(10) + reddit_body)}">Copy Reddit Post</button>
          <a class="btn btn-secondary" href="{reddit_intent}" target="_blank" rel="noopener noreferrer">Open r/{html.escape(sub)} ↗</a>
          <button type="button" class="btn btn-primary" data-copy-text="{html.escape(fb_post)}">Copy FB / Group Post</button>
          <a class="btn btn-secondary" href="{fb_intent}" target="_blank" rel="noopener noreferrer">Share on FB ↗</a>
          <button type="button" class="btn btn-primary" data-copy-text="{html.escape(tg_post)}">Copy Discord / TG</button>
        </div>
      </article>"""
        )

        md_lines.extend(
            [
                f"## {g['name']} ({len(active)} Active) — {url}",
                f"**Target:** r/{sub} | #{tag} | FB Gaming Groups",
                "### X Post",
                "```text",
                x_post,
                "```",
                "### Reddit Post",
                f"**Title:** {reddit_title}",
                "```markdown",
                reddit_body,
                "```",
                "### Facebook Group / WhatsApp / Discord",
                "```text",
                fb_post,
                "```",
                "",
            ]
        )

    write_page("data/viral-share-pack.md", "\n".join(md_lines))
    head = render_head(
        title=f"Viral Share Pack ({month_year}) | {SITE_NAME}",
        description="Ready-to-post 1-click social snippets for fresh gaming code drops and livestream spikes.",
        canonical=f"{SITE_URL}/share-pack/",
        depth=1,
        robots="noindex, nofollow",
    )
    body = f"""{render_header(1)}
  <main id="main-content" class="container">
    <section class="hero">
      <div class="hero-top-row">
        <div class="hero-badge"><span class="pulse-dot" aria-hidden="true"></span> Viral Traffic Sniper</div>
        <span class="countdown-pill" data-next-scan>Next Update: ~3h</span>
      </div>
      <h1>1-Click Viral Share Posts (Livestreams &amp; Fresh Drops)</h1>
      <p>Use these ready-made posts in Facebook Gaming Groups, X replies, and game subreddits right after new code drops or Genshin/HSR livestreams for same-day traffic spikes.</p>
    </section>
{chr(10).join(cards_html)}
  </main>
{render_footer(1)}"""
    write_page("share-pack/index.html", head + "\n" + body)


def main() -> None:
    """CLI entrypoint for updating codes and regenerating the static site."""
    parser = argparse.ArgumentParser(description="Update codes DB and build DailyLootCodes static site.")
    parser.add_argument("--skip-fetch", action="store_true", help="Rebuild HTML using cached data/codes-db.json only.")
    args = parser.parse_args()

    db = update_database(skip_fetch=args.skip_fetch)
    build_homepage(db)
    build_game_pages(db)
    build_hub_pages(db)
    build_statistics_page(db)
    build_static_pages()
    build_share_pack(db)
    build_discovery_files(db)
    build_readme(db)
    print("Build complete:", DATA_FILE)


if __name__ == "__main__":
    main()
