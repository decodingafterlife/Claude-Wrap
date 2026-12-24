#!/usr/bin/env python3
"""Duo Pass: the shareable half of a wrap, packed into one copyable string.

A Duo Pass holds only what the person's share cards already show: their first name, archetype and badges,
Claude Age, top genres, chat twin, love language, word of the year, bingo squares, and counts (chats,
messages, words, active days, streak, hours by time of day and month). No chat titles, no chat text.

Format: "CWDUO1." + base64url(zlib(JSON)). zlib carries its own checksum, so a typo fails loudly.
"""
import base64, json, re, zlib

PREFIX = "CWDUO1."


def make_pass(stats, uni, arch, content):
    if not stats or not uni:
        return None  # quick and code-only wraps have no exact counts to compare
    t, tm, h = stats["totals"], stats["time"], stats["habits"]
    ca = uni.get("claude_age") or {}
    word = content.get("word_of_year") or {}
    p = {
        "v": 1,
        "year": stats["meta"].get("year"),
        "name": (content.get("name") or "").split(" ")[0][:20],
        "code": arch.get("friend_code"),
        "arch": {"name": arch.get("name"), "what": arch.get("what"), "how": arch.get("how"), "tag": arch.get("tagline")},
        "badges": [{"id": b["id"], "title": b["title"], "emoji": b.get("emoji", "")} for b in arch.get("badges", [])][:6],
        "age": {"age": ca.get("age"), "label": ca.get("label")},
        "genres": [{"name": g["name"], "share": g["share"], "chats": g["chats"]} for g in uni.get("genres", [])[:6]],
        "twin": (uni.get("twin") or {}).get("name"),
        "love": (uni.get("love_language") or {}).get("name"),
        "word": word.get("word") if isinstance(word, dict) else word,
        "bingo": [c["id"] for c in (uni.get("bingo") or {}).get("cells", []) if c.get("hit")],
        "n": {"chats": t["conversations"], "msgs": t["messages_user"], "words_you": t["words_user"], "words_claude": t["words_claude"],
              "days": t["active_days"], "streak": tm["longest_streak"]["days"], "thanks": h.get("thanks", 0),
              "shorter": h.get("asked_for_shorter", 0), "wrong": h.get("corrections", 0), "why": h.get("why_questions", 0),
              "late": round(tm.get("share_late_22_5", 0), 3), "hours": uni.get("hours")},
        "by_hour": tm["by_hour"], "by_month": tm["by_month_chats"], "peak": tm["busiest_hour"],
    }
    raw = json.dumps(p, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return PREFIX + base64.urlsafe_b64encode(zlib.compress(raw, 9)).decode("ascii").rstrip("=")


def find_pass(text):
    """Find a Duo Pass in pasted text, a .txt file's text or a wrap page's HTML."""
    m = re.search(r"CWDUO1\.[A-Za-z0-9_\-]+", text)
    return m.group(0) if m else None


def read_pass(s):
    s = find_pass(s) or s.strip()
    if not s.startswith(PREFIX):
        raise ValueError("Not a Duo Pass (it starts with CWDUO1.). Copy it from the last screen of the wrap.")
    body = s[len(PREFIX):]
    try:
        raw = zlib.decompress(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
        p = json.loads(raw.decode("utf-8"))
    except Exception:
        raise ValueError("This Duo Pass is damaged or cut off. Copy it again with the Copy button on the wrap's last screen.")
    if p.get("v") != 1:
        raise ValueError("This Duo Pass is from a newer version of the skill.")
    return p
