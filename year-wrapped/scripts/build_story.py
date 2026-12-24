#!/usr/bin/env python3
"""Fill the story template with stats, archetype and the model-written content.

  python3 build_story.py --dir DIR --preview     print every line that will appear on share cards
  python3 build_story.py --dir DIR [--out FILE]  write the story page (default DIR/claude-wrap.html)

Options: --show-titles (allow chat titles on slides), --show-project-names
(allow Claude Code project names). Both are off by default.

Reads DIR/content.json (required), DIR/archetype.json (required),
DIR/stats.json and DIR/code_stats.json (Full Wrap only).
"""
import argparse, copy, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wrapped_common import sensitive_categories, scrub

TEMPLATE = os.path.join(HERE, "..", "assets", "story_template.html")
FONTS = os.path.join(HERE, "..", "assets", "fonts")


THEMES_DIR = os.path.join(HERE, "..", "themes")
FONT_FILE = re.compile(r"^(?P<slug>[a-z0-9-]+)-(?:(?P<var>wght)|(?P<w>\d{3})-(?P<style>normal|italic))\.woff2$")


def slug(family):
    return re.sub(r"[^a-z0-9]+", "-", family.lower()).strip("-")


def fetch_font(family):
    """Try to get a missing font from the npm registry (Fontsource), cached locally. Returns a folder or None."""
    import shutil, subprocess, tarfile, tempfile
    sl = slug(family)
    cache = os.path.expanduser(f"~/.cache/year-wrapped-fonts/{sl}")
    if os.path.isdir(cache) and os.listdir(cache):
        return cache
    if not shutil.which("npm"):
        return None
    tmp = tempfile.mkdtemp()
    try:
        r = subprocess.run(["npm", "pack", f"@fontsource/{sl}", "--silent"], cwd=tmp, capture_output=True, text=True, timeout=90)
        tgz = [f for f in os.listdir(tmp) if f.endswith(".tgz")]
        if r.returncode or not tgz:
            return None
        os.makedirs(cache, exist_ok=True)
        with tarfile.open(os.path.join(tmp, tgz[0])) as tf:
            for m in tf.getmembers():
                mm = re.match(rf"^package/files/{re.escape(sl)}-latin-(\d{{3}})-(normal|italic)\.woff2$", m.name)
                if mm and mm.group(1) in ("400", "700", "800", "900"):
                    with tf.extractfile(m) as src, open(os.path.join(cache, f"{sl}-{mm.group(1)}-{mm.group(2)}.woff2"), "wb") as dst:
                        dst.write(src.read())
        return cache if os.listdir(cache) else None
    except Exception:
        return None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def font_css(families, fetch=True):
    """@font-face rules for each family (embedded), plus Google Fonts links for any we couldn't embed."""
    import base64
    faces, links = [], []
    for fam in sorted(families):
        sl, found = slug(fam), []
        for d in (FONTS, fetch_font(fam) if fetch and not any(FONT_FILE.match(f) and FONT_FILE.match(f)["slug"] == sl for f in os.listdir(FONTS)) else None):
            if not d:
                continue
            for fn in sorted(os.listdir(d)):
                m = FONT_FILE.match(fn)
                if m and m["slug"] == sl:
                    found.append((d, fn, m))
        if not found:
            links.append(f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={fam.replace(" ", "+")}:wght@400;700;900&display=swap">')
            continue
        for d, fn, m in found:
            weight = "100 900" if m["var"] else m["w"]
            style = "normal" if m["var"] else m["style"]
            b = base64.b64encode(open(os.path.join(d, fn), "rb").read()).decode()
            faces.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};font-display:swap;"
                         f"src:url(data:font/woff2;base64,{b}) format('woff2');}}")
    return "\n".join(faces), "\n".join(links)


BUILTIN = ("side-quest", "night-drive", "toy-box", "deep-sea", "starmap")


def find_theme(ref):
    """A theme by id (built-in or community gallery) or by path to a .json file."""
    if ref.endswith(".json") and os.path.exists(ref):
        return ref
    for d in (THEMES_DIR, os.path.join(THEMES_DIR, "classic"), os.path.join(THEMES_DIR, "community")):
        p = os.path.join(d, ref + ".json")
        if os.path.exists(p):
            return p
    return None


def list_themes():
    rows = []
    for d, kind in ((THEMES_DIR, "built-in"), (os.path.join(THEMES_DIR, "classic"), "classic"), (os.path.join(THEMES_DIR, "community"), "community")):
        if os.path.isdir(d):
            for fn in sorted(os.listdir(d)):
                if fn.endswith(".json"):
                    t = json.load(open(os.path.join(d, fn), encoding="utf-8"))
                    rows.append(f"{t['id']:16} {kind:10} {t['name']}: {t['blurb']}")
    return "\n".join(rows)


def load_themes(default, extra, only):
    """The four built-in themes, plus the chosen and any extra community or custom themes, all validated."""
    from theme_check import check
    themes, picked = {}, []
    for ref in [default] + list(extra):
        p = find_theme(ref)
        if not p:
            sys.exit(f"Unknown theme '{ref}'. Run with --list-themes to see them, or pass a .json path.")
        t = json.load(open(p, encoding="utf-8"))
        errors, warns = check(t)
        if errors:
            sys.exit(f"Theme {p} failed validation:\n  " + "\n  ".join(errors))
        for w in warns:
            print(f"theme warning ({t['id']}): {w}")
        themes[t["id"]] = t
        picked.append(t["id"])
    if not only:
        for i in BUILTIN:
            if i not in themes:
                themes[i] = json.load(open(os.path.join(THEMES_DIR, i + ".json"), encoding="utf-8"))
    dflt = picked[0]
    order = [dflt] + [i for i in picked[1:] if i != dflt] + [i for i in BUILTIN if i in themes and i not in picked]
    order = list(dict.fromkeys(order))
    return {"default": dflt, "order": order, "themes": {i: themes[i] for i in order}}


SPRITES = {"laptop", "robot", "book", "plane", "coffee", "gamepad", "rocket", "quill", "camera", "trophy", "globe",
           "chart", "music", "cat", "plant", "gradcap", "code", "shield", "mail", "phone", "star", "map", "flag",
           "pizza", "dumbbell", "bulb", "moon", "newspaper", "headphones", "heart", "potion", "scroll",
           "dagger", "slime", "mic", "flame", "crystal", "film", "bubble", "calendar"}
SCENES = {"night_city", "sunset", "space", "room", "campus", "meadow", "dungeon", "mountains"}
LIMITS = {"sample_note": 120, "intro_line": 140, "headline": 60, "months_title": 40, "rabbit_hole": 200,
          "receipts_comment": 140, "archetype_blurb": 240, "code_line": 150, "letter": 380}


def load(d, name, required=False):
    p = os.path.join(d, name)
    if not os.path.exists(p):
        if required:
            sys.exit(f"Missing {name} in {d}")
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def clip(s, n):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def critic(q):
    """Critic quotes are {quote, source}; a plain string is split on its last dash."""
    if isinstance(q, dict):
        quote, src = q.get("quote", ""), q.get("source", "")
    else:
        quote, _, src = str(q).rpartition(" \u2014 ") if " \u2014 " in str(q) else (str(q), "", "")
    return {"quote": clip(str(quote).strip().strip('"\u201c\u201d\''), 90), "source": clip(src, 40)}


def clean_content(c, problems):
    c = copy.deepcopy(c)
    for k, n in LIMITS.items():
        if k in c and c[k]:
            c[k] = clip(c[k], n)
    c["themes"] = [{"name": clip(t.get("name"), 48), "blurb": clip(t.get("blurb"), 120),
                    "share": max(0.0, min(1.0, float(t.get("share") or 0)))} for t in (c.get("themes") or [])][:5]
    c["one_liners"] = [clip(l, 110) for l in (c.get("one_liners") or [])][:5]
    c["eras"] = [{"name": clip(e.get("name"), 40), "months": clip(e.get("months"), 24), "line": clip(e.get("line"), 110)} for e in (c.get("eras") or [])][:5]
    if c.get("word_of_year"):
        w = c["word_of_year"]
        c["word_of_year"] = {"word": clip(str(w.get("word", "")).split()[0] if w.get("word") else "", 24), "line": clip(w.get("line"), 140)}
    c["months"] = [{"month": clip(m.get("month"), 4), "line": clip(m.get("line"), 100)} for m in (c.get("months") or [])][:8]
    c["awards"] = [{"title": clip(a.get("title"), 56), "reason": clip(a.get("reason"), 130)} for a in (c.get("awards") or [])][:4]
    c["prophecy"] = [clip(p, 140) for p in (c.get("prophecy") or [])][:3]
    if c.get("deep_dive"):
        c["deep_dive"] = {"title": clip(c["deep_dive"].get("title"), 60), "line": clip(c["deep_dive"].get("line"), 200)}
    rr = c.get("roast_rap")
    if not rr:
        # older content: a roast battle (keep Claude's verses), or a rap plus a roast
        rb = c.get("roast_battle") or {}
        ls = [l for rd in (rb.get("rounds") or []) if rd.get("mc") != "you" for l in rd.get("lines", [])]
        if not ls:
            ls = [l for l in (c.get("rap") or {}).get("lines", []) if l] + [l for l in (c.get("roast") or {}).get("lines", []) if l]
        if ls:
            rr = {"title": rb.get("title") or (c.get("rap") or {}).get("title") or "Roast rap", "bpm": rb.get("bpm") or (c.get("rap") or {}).get("bpm"), "lines": ls}
    if rr:
        ls = [clip(l, 80) for l in (rr.get("lines") or []) if str(l).strip()][:12]
        cl = [clip(l, 80) for l in (rr.get("card_lines") or []) if str(l).strip()][:4]
        c["roast_rap"] = {"title": clip(rr.get("title"), 60), "bpm": max(74, min(92, int(rr.get("bpm") or 80))), "lines": ls, "card_lines": cl or ls[-4:]} if ls else None
    for k in ("rap", "roast", "poem", "roast_battle"):
        c.pop(k, None)
    if c.get("movie"):
        m = c["movie"]
        c["movie"] = {"title": clip(m.get("title"), 40), "tagline": clip(m.get("tagline"), 90), "genre": clip(m.get("genre"), 40),
                      "rating": clip(m.get("rating"), 90), "critics": [critic(q) for q in (m.get("critics") or [])][:2]}
    if c.get("vibe_stats"):
        c["vibe_stats"] = [{"label": clip(v.get("label"), 40), "value": clip(v.get("value"), 12)} for v in c["vibe_stats"]][:6]
    pa = c.get("pixel_art")
    if pa:
        sprites = []
        for s in (pa.get("sprites") or [])[:8]:
            if s.get("name") not in SPRITES:
                problems.append(f"pixel_art: unknown sprite '{s.get('name')}' dropped")
                continue
            k = 2 if s.get("scale") == 2 else 1
            sprites.append({"name": s["name"], "x": max(0, min(64 - 16 * k, int(s.get("x", 0)))),
                            "y": max(0, min(64 - 16 * k, int(s.get("y", 0)))), "scale": k, "label": clip(s.get("label"), 40)})
        scene = pa.get("scene") if pa.get("scene") in SCENES else "night_city"
        c["pixel_art"] = {"title": clip(pa.get("title"), 50), "scene": scene, "sprites": sprites}
    return c


def creative_text(c):
    out = []
    def walk(x):
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, list):
            for y in x:
                walk(y)
        elif isinstance(x, dict):
            for k, y in x.items():
                if k not in ("mode", "scene", "name") or isinstance(y, str):
                    walk(y)
    walk(c)
    return out


def card_lines(c, a, s, u=None):
    """Everything that will be printed on the shareable PNG cards."""
    lines = []
    if u:
        ca = u.get("claude_age", {})
        lines.append(f"Claude Age card: {ca.get('age')} ({ca.get('label')}), the average of: " + "; ".join(f"{h['label']} (like {h['age']})" for h in ca.get("habits", [])))
        if u.get("genres"):
            lines.append("Top genres card: " + ", ".join(f"{g['name']} {round(100 * g['share'])}%" for g in u["genres"][:5]))
        if u.get("bingo"):
            lines.append(f"Bingo card: {u['bingo']['hits']}/25 squares, {u['bingo']['lines']} lines")
        lines.append(f"Chat twin card: {u['twin']['name']} — {u['twin']['why']}; love language {u['love_language']['name']}")
        if u.get("comparisons"):
            lines.append("Scale card: " + "; ".join(f"{v['times']}× {v['thing']}" for v in u["comparisons"].values()))
    if c.get("word_of_year", {}).get("word"):
        lines.append(f"Word of the year card: “{c['word_of_year']['word']}” {c['word_of_year'].get('line', '')}")
    if a:
        lines += [f"Archetype card: {a['name']} — {a['tagline']} ({a['what_label']} × {a['how_label']})"]
        lines += [f"  perk: {b['title']}" for b in a.get("badges", [])]
        lines += [f"  Friend Code: {a['friend_code']}"]
    if s and c.get("mode") != "quick":
        t = s["totals"]
        lines.append(f"Character sheet card: {t['conversations']} chats, {t['messages_user']} messages, {t['active_days']} days active, "
                     f"{s['time']['longest_streak']['days']}-day streak, peak hour {s['time']['busiest_hour']}:00, "
                     f"{s['habits']['thanks']} thank-yous")
    if c.get("themes"):
        lines.append("Quest log card: " + " | ".join(t["name"] for t in c["themes"]))
    if c.get("awards"):
        lines.append("Achievements card:")
        lines += [f"  {x['title']}: {x['reason']}" for x in c["awards"][:3]]
    if c.get("pixel_art"):
        lines.append(f"Cutscene card: {c['pixel_art']['title']} (scene {c['pixel_art']['scene']}; "
                     + ", ".join(sp["name"] for sp in c["pixel_art"]["sprites"]) + ")")
    if c.get("roast_rap"):
        rr = c["roast_rap"]
        lines.append(f"Roast rap (screen): {rr['title']}")
        lines += ["  " + l for l in rr["lines"]]
        lines.append("Roast rap card:")
        lines += ["  " + l for l in rr["card_lines"]]
    if c.get("movie"):
        m = c["movie"]
        lines.append(f"Movie card: {m['title']} — {m['tagline']} ({m['genre']})")
        lines += [f"  \u201c{q['quote']}\u201d \u2014 {q['source']}" for q in m.get("critics", [])]
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--list-themes", action="store_true", help="list built-in and community themes and exit")
    ap.add_argument("--out")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--show-titles", action="store_true")
    ap.add_argument("--show-project-names", action="store_true")
    ap.add_argument("--theme", default="side-quest", help="theme id (built-in or community) or a custom theme .json; it opens first")
    ap.add_argument("--theme-file", "--add-theme", dest="theme_file", action="append", default=[],
                    help="another theme id or .json to include in the switcher (repeatable)")
    ap.add_argument("--only-theme", action="store_true", help="include just the chosen theme (no switcher)")
    ap.add_argument("--no-font-fetch", action="store_true", help="don't try to download missing fonts")
    a = ap.parse_args()
    if a.list_themes:
        print(list_themes())
        return
    if not a.dir:
        sys.exit("--dir is required")

    content = load(a.dir, "content.json", True)
    duo = load(a.dir, "duo.json")
    arche = load(a.dir, "archetype.json", not duo) or {}
    stats = load(a.dir, "stats.json")
    code = load(a.dir, "code_stats.json")
    uni = load(a.dir, "universal.json")
    if content.get("mode") == "quick":
        stats, code = None, None

    problems = []
    content = clean_content(content, problems)
    for txt in creative_text(content):
        cats = sensitive_categories(txt)
        if cats:
            problems.append(f"possibly sensitive ({', '.join(cats)}): {scrub(txt, 90)}")

    if stats and not a.show_titles:
        for k in ("longest_chat", "first_chat"):
            stats["highlights"][k]["title"] = None
    if code:
        if not a.show_project_names:
            for p in code.get("projects_ranked", []):
                p["name"] = f"Project #{p['rank']}"
        code.pop("top_commands", None)

    if a.preview and duo:
        print(f"THEME: {a.theme}\nDUO: {' & '.join(duo['names'])}, {duo['match']['compatibility']}%")
        rr = content.get("roast_rap") or {}
        print("Roast rap:", " / ".join(rr.get("lines", [])) or "(none)")
        print("Predictions:", " | ".join(content.get("prophecy", [])) or "(none)")
        print("\nCHECKS:")
        print("\n".join(problems) if problems else "no problems found")
        return
    if a.preview:
        print(f"THEME: {a.theme}")
        print("SHARE CARDS WILL SHOW:")
        for l in card_lines(content, arche, stats, uni):
            print(l)
        print("\nCHECKS:")
        print("\n".join(problems) if problems else "no problems found")
        return

    themes = load_themes(a.theme, a.theme_file, a.only_theme)
    families = {f for t in themes["themes"].values() for f in t["fonts"].values()}
    faces, links = font_css(families, fetch=not a.no_font_fetch)
    data = {"stats": stats, "code_stats": code, "archetype": arche, "content": content, "universal": uni}
    if duo:
        content["mode"] = "duo"
        content.setdefault("name", " & ".join(duo["names"]))
        data = {"stats": None, "code_stats": None, "archetype": {}, "content": content, "universal": None, "duo": duo}
    else:
        from duo_pass import make_pass
        dp = make_pass(stats, uni, arche, content)
        if dp:
            data["duo_pass"] = dp
            with open(os.path.join(a.dir, "duo_pass.txt"), "w", encoding="utf-8") as f:
                f.write(dp + "\n")
    rv = load(a.dir, "rap_voice.json")
    rr = content.get("roast_rap") or {}
    if rv and rr.get("lines"):
        import hashlib
        if rv.get("hash") == hashlib.sha1("\n".join(rr["lines"]).encode("utf-8")).hexdigest()[:12] and len(rv.get("lines", [])) == len(rr["lines"]):
            data["rap_voice"] = {k: rv[k] for k in ("voice", "bpm", "lines", "mp3")}
        else:
            print("NOTE: rap_voice.json is from an older version of the rap; using the browser voice. Re-run voice_rap.py.")
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    tblob = json.dumps(themes, ensure_ascii=False).replace("</", "<\\/")
    html = open(TEMPLATE, encoding="utf-8").read().replace("/*__WORLDS__*/", open(os.path.join(HERE, "..", "assets", "worlds.js"), encoding="utf-8").read())
    year = content.get("year") or (stats or {}).get("meta", {}).get("year") or ""
    title = f"{content.get('name') + chr(8217) + 's' if content.get('name') else 'My'} Claude Wrap {year}".strip()
    html = (html.replace("/*__FONTS__*/", faces).replace("<!--__FONT_LINKS__-->", links)
            .replace("__WRAP_DATA__", blob).replace("__WRAP_THEMES__", tblob)
            .replace("__WRAP_TITLE__", title.replace("&", "&amp;").replace("<", "&lt;")))
    out = a.out or os.path.join(a.dir, "claude-wrap-duo.html" if duo else "claude-wrap.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"OK wrote {out} ({len(html)//1024} KB) · opens in '{themes['default']}' · themes: {', '.join(themes['order'])}"
          + (f" · fonts loaded from Google Fonts: {links.count('<link')}" if links else ""))
    if problems:
        print("CHECKS:\n" + "\n".join(problems))


if __name__ == "__main__":
    main()
