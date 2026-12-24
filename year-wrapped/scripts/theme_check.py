#!/usr/bin/env python3
"""Validate a theme file, so custom and community themes are safe to share.

  python3 theme_check.py THEME.json [THEME.json ...]

A theme is data only: colours, font names, a skin and backdrop picked from fixed
lists, and replacement wording for each screen. No CSS, HTML, scripts or URLs,
so a theme someone shares can change how a wrap looks and reads, never what it
does. Exit code 0 means every file passed; warnings don't fail.
"""
import json, re, sys

SKINS = {"pixel", "paper", "ticket", "broadcast", "dream", "arcade", "neon", "brutal", "abyss", "hud"}
BACKDROPS = {"pixel", "paper", "sky", "radar", "bands", "dream", "world"}
WORLDS = {"platformer", "synthwave", "physics", "ocean", "galaxy"}
MUSIC = {"dreampop", "chiptune", "jazz", "lofi", "ambient", "arcade", "synthwave", "marimba", "ocean", "cosmos", "none"}
SCENES = {"night_city", "sunset", "space", "room", "campus", "meadow", "dungeon", "mountains"}
COLOR_KEYS = ["bg", "ink", "muted", "panel", "panel2", "panel_ink", "edge", "accent", "accent2", "good", "bad", "hud"]
PLACEHOLDERS = {"times", "thing", "hits", "lines", "year", "next", "prev", "yy", "owner", "name", "player", "since", "chats", "prompts", "genre", "novels",
                "ratio", "hour", "weekday", "date", "n", "start", "end", "late", "hours", "langs", "days"}
# every screen and the words a theme may replace on it
LABEL_KEYS = {
    "cards": {"header"},
    "title": {"where", "masthead", "tag", "title", "lead", "cta", "menu", "hint", "theme", "play", "skip"},
    "sheet": {"where", "tag", "title", "playing_since", "class_prefix", "chats", "messages", "days", "words_you", "words_claude", "novels", "em_dashes", "chattiest"},
    "vibes": {"where", "tag", "note"},
    "clock": {"where", "tag", "title", "power", "chattiest", "streak", "streak_unit", "streak_note", "heat_note", "peak_label", "late", "weekday"},
    "npc": {"where", "who", "title"},
    "quests": {"where", "tag", "title"},
    "map": {"where", "tag", "title"},
    "boss": {"where", "tag", "default_name", "stat", "note"},
    "inv": {"where", "tag", "title", "items"},
    "code": {"where", "tag", "title", "sessions", "tools", "projects", "peak", "esc", "langs", "partial"},
    "ach": {"where", "intro", "unique", "trophy_card"},
    "select": {"where", "tag", "title"},
    "class": {"where", "tag", "vibe"},
    "cut": {"where", "tag"},
    "poem": {"where", "tag"},
    "rap": {"where", "tag", "play", "beat", "stop", "again"},
    "battle": {"where", "tag", "play", "stop", "again", "beat", "round", "voices", "studio", "novoice", "vnote", "vnote_studio", "claude", "you", "horn", "ooh", "crowd", "verdict", "end", "target"},
    "game": {"play", "skip", "checkpoint", "reveal", "open", "skipped"},
    "roast": {"where", "tag", "title"},
    "movie": {"where", "tag"},
    "next": {"where", "tag", "who"},
    "save": {"where", "tag", "title", "code_label", "copy", "duo_note", "cards_tag", "cards_note"},
    "age": {"where", "tag", "note", "like", "std", "how_title", "how", "how_short", "how_tuned"},
    "scale": {"where", "tag", "title", "typed", "claude", "time", "longest"},
    "genres": {"where", "tag", "title"},
    "eras": {"where", "tag"},
    "word": {"where", "tag", "note"},
    "bingo": {"where", "tag", "title", "lines", "none"},
    "love": {"where", "tag"},
    "twin": {"where", "tag", "note"},
}
ITEM_KEYS = {"thanks", "corrections", "why", "shorter", "em_claude", "abs_right", "midnight", "code", "files"}
SHORT = {"where": 40, "tag": 60, "cta": 28, "who": 40, "stat": 40, "theme": 20, "masthead": 30, "copy": 20, "play": 24,
         "beat": 20, "stop": 12, "again": 20, "streak_unit": 12}
FONT = re.compile(r"^[A-Za-z0-9 ]{2,40}$")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
BAD = re.compile(r"[<>`]|url\(|javascript:|https?://|@import|\\", re.I)


def lum(h):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    n = int(h[1:], 16)
    return 0.2126 * ch(n >> 16) + 0.7152 * ch(n >> 8 & 255) + 0.0722 * ch(n & 255)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def check(t):
    errors, warns = [], []
    if not isinstance(t, dict):
        return ["theme must be a JSON object"], []
    allowed = {"id", "name", "blurb", "author", "skin", "backdrop", "icons", "music", "palette", "fonts", "colors", "night_colors", "labels", "display_weight"}
    for k in t:
        if k not in allowed:
            errors.append(f"unknown key '{k}'")
    if not re.match(r"^[a-z0-9][a-z0-9-]{1,29}$", str(t.get("id", ""))):
        errors.append("id: 2–30 lowercase letters, digits or dashes")
    for k, n in (("name", 24), ("blurb", 140), ("author", 40)):
        v = t.get(k)
        if k != "author" and not v:
            errors.append(f"{k} is required")
        if v is not None and (not isinstance(v, str) or len(v) > n or BAD.search(v)):
            errors.append(f"{k}: plain text up to {n} characters")
    if t.get("skin") not in SKINS:
        errors.append(f"skin must be one of {sorted(SKINS)}")
    b = t.get("backdrop") or {}
    if not isinstance(b, dict) or b.get("kind") not in BACKDROPS:
        errors.append(f"backdrop.kind must be one of {sorted(BACKDROPS)}")
    else:
        extra = set(b) - {"kind", "scenes", "world"}
        if extra:
            errors.append(f"backdrop: unknown keys {sorted(extra)}")
        if b.get("kind") == "world" and b.get("world") not in WORLDS:
            errors.append(f"backdrop.world must be one of {sorted(WORLDS)}")
        if b.get("kind") != "world" and "world" in b:
            errors.append("backdrop.world only goes with kind 'world'")
        sc = b.get("scenes")
        if sc is not None and (not isinstance(sc, list) or not set(sc) <= SCENES):
            errors.append(f"backdrop.scenes must be a list from {sorted(SCENES)}")
    if t.get("icons", "none") not in ("pixel", "voxel", "none"):
        errors.append("icons must be 'voxel', 'pixel' or 'none'")
    if t.get("music", "dreampop") not in MUSIC:
        errors.append(f"music must be one of {sorted(MUSIC)}")
    pal = t.get("palette")
    if pal is not None and (not isinstance(pal, list) or not 2 <= len(pal) <= 6 or not all(HEX.match(str(x)) for x in pal)):
        errors.append("palette: a list of 2–6 #rrggbb colours (backdrop blobs and confetti)")
    if "display_weight" in t and t["display_weight"] not in (400, 500, 600, 700, 800, 900):
        errors.append("display_weight must be 400–900 in steps of 100")
    f = t.get("fonts") or {}
    for k in ("display", "body"):
        if not FONT.match(str(f.get(k, ""))):
            errors.append(f"fonts.{k}: a font family name (letters, digits, spaces)")
    if "brand" in f and not FONT.match(str(f["brand"])):
        errors.append("fonts.brand: a font family name")
    if set(f) - {"display", "body", "brand"}:
        errors.append(f"fonts: unknown keys {sorted(set(f) - {'display', 'body', 'brand'})}")
    c = t.get("colors") or {}
    for k in COLOR_KEYS:
        if not HEX.match(str(c.get(k, ""))):
            errors.append(f"colors.{k}: a #rrggbb colour")
    if set(c) - set(COLOR_KEYS):
        errors.append(f"colors: unknown keys {sorted(set(c) - set(COLOR_KEYS))}")
    nc = t.get("night_colors")
    if nc is not None:
        if not isinstance(nc, dict) or set(nc) - set(COLOR_KEYS) or not all(HEX.match(str(v)) for v in nc.values()):
            errors.append("night_colors: some of the colour keys, each #rrggbb (used when the person's peak hour is at night)")
    if not errors:
        for a, bb, need, what in (("panel_ink", "panel", 4.5, "panel text on panels"), ("panel_ink", "panel2", 4.5, "panel text on dark panels"),
                                  ("accent", "panel", 3.0, "accent on panels"), ("hud", "bg", 3.0, "top bar on background")):
            r = contrast(c[a], c[bb])
            if r < need:
                (errors if r < need * 0.75 else warns).append(f"contrast {what} is {r:.1f}:1 (want {need}:1)")
        if t.get("backdrop", {}).get("kind") != "pixel" and contrast(c["ink"], c["bg"]) < 4.5:
            warns.append(f"contrast of ink on background is {contrast(c['ink'], c['bg']):.1f}:1 (want 4.5:1)")

    labels = t.get("labels") or {}
    if not isinstance(labels, dict):
        errors.append("labels must be an object")
        labels = {}
    for screen, words in labels.items():
        if screen not in LABEL_KEYS:
            errors.append(f"labels.{screen}: unknown screen")
            continue
        if not isinstance(words, dict):
            errors.append(f"labels.{screen} must be an object")
            continue
        for k, v in words.items():
            path = f"labels.{screen}.{k}"
            if k not in LABEL_KEYS[screen]:
                errors.append(f"{path}: unknown label")
            elif k == "items":
                if not isinstance(v, dict) or set(v) - ITEM_KEYS:
                    errors.append(f"{path}: object with keys from {sorted(ITEM_KEYS)}")
                else:
                    for ik, iv in v.items():
                        errors += text_errors(f"{path}.{ik}", iv, 40)
            elif k == "menu":
                if not isinstance(v, list) or len(v) > 3:
                    errors.append(f"{path}: a list of up to 3 strings")
                else:
                    for i, iv in enumerate(v):
                        errors += text_errors(f"{path}[{i}]", iv, 30)
            else:
                errors += text_errors(path, v, SHORT.get(k, 160))
    return errors, warns


def text_errors(path, v, n):
    if not isinstance(v, str) or not v.strip():
        return [f"{path}: non-empty text"]
    out = []
    if len(v) > n:
        out.append(f"{path}: at most {n} characters")
    if BAD.search(v):
        out.append(f"{path}: plain text only (no <, >, backticks, links or CSS)")
    for ph in re.findall(r"\{(\w+)\}", v):
        if ph not in PLACEHOLDERS:
            out.append(f"{path}: unknown placeholder {{{ph}}}")
    return out


def main():
    ok = True
    for p in sys.argv[1:]:
        try:
            t = json.load(open(p, encoding="utf-8"))
        except Exception as e:
            print(f"{p}: not valid JSON ({e})")
            ok = False
            continue
        errors, warns = check(t)
        status = "OK" if not errors else "FAILED"
        print(f"{p}: {status}" + (f" ({len(warns)} warnings)" if warns else ""))
        for e in errors:
            print("  error:", e)
        for w in warns:
            print("  warning:", w)
        ok &= not errors
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
