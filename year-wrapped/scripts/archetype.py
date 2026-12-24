#!/usr/bin/env python3
"""Archetype, badges and Friend Code from the computed stats. Fixed rules, no model.

  python3 archetype.py assign --dir DIR [--mix builder=.4,scholar=.3,...]
      reads DIR/stats.json (+ DIR/code_stats.json, DIR/digest.md if present)
      writes DIR/archetype.json
  python3 archetype.py quick --what scholar --how night_owl --badges polite,reviser [--out DIR]
      Quick Wrap: the model picks from the same tables, labelled vibe-based
  python3 archetype.py code --dir DIR
      Claude Code only: reads DIR/code_stats.json
  python3 archetype.py decode CODE
  python3 archetype.py duo CODE_A CODE_B

Because every rule is fixed, two friends' results are comparable.
"""
import argparse, json, os, re, sys, zlib

WHAT = ["builder", "scholar", "wordsmith", "life_admin", "explorer"]
HOW = ["sprinter", "marathoner", "night_owl", "interrogator", "delegator"]
WHAT_LABEL = {"builder": "Builder", "scholar": "Scholar", "wordsmith": "Wordsmith",
              "life_admin": "Life Admin", "explorer": "Explorer"}
HOW_LABEL = {"sprinter": "Sprinter", "marathoner": "Marathoner", "night_owl": "Night Owl",
             "interrogator": "Interrogator", "delegator": "Delegator"}

# name, tagline, two theme colours (background, accent)
ARCHETYPES = {
    ("builder", "sprinter"): ("The Speedrun Builder", "Ships first, reads the docs never.", "#0f3d3e", "#7cf5c4"),
    ("builder", "marathoner"): ("The Marathon Architect", "Your threads have threads.", "#1d2a5c", "#8fb3ff"),
    ("builder", "night_owl"): ("The Midnight Builder", "Your best commits have a 2am timestamp.", "#140d2e", "#b28cff"),
    ("builder", "interrogator"): ("The Relentless Debugger", "'Try again' is your love language.", "#3b0d1e", "#ff7a9a"),
    ("builder", "delegator"): ("The Blueprint Boss", "One perfect spec, then you walk away.", "#2b2105", "#ffd166"),
    ("scholar", "sprinter"): ("The Flashcard Scholar", "Quick question. Quick question. Quick question.", "#06324a", "#5ad1ff"),
    ("scholar", "marathoner"): ("The Rabbit-Hole Scholar", "Came for one answer, stayed for the whole field.", "#22104a", "#c79bff"),
    ("scholar", "night_owl"): ("The Midnight Scholar", "Studying by the light of a chat window.", "#0b1430", "#9fc2ff"),
    ("scholar", "interrogator"): ("The Socratic Scholar", "But why? No, but WHY?", "#2e1a05", "#ffb454"),
    ("scholar", "delegator"): ("The Syllabus Commander", "Hands Claude the whole course and a deadline.", "#0e2a1a", "#6fe39a"),
    ("wordsmith", "sprinter"): ("The Quickdraw Wordsmith", "Drafts in seconds, sends in minutes.", "#3a0f2a", "#ff8fd1"),
    ("wordsmith", "marathoner"): ("The Epic Wordsmith", "Chapter 47 of a chat about chapter 3.", "#2a1406", "#ffad73"),
    ("wordsmith", "night_owl"): ("The Moonlight Wordsmith", "Your muse keeps vampire hours.", "#10102a", "#a7a7ff"),
    ("wordsmith", "interrogator"): ("The Ruthless Editor", "'Shorter.' 'Shorter.' 'Better. Shorter.'", "#2d0606", "#ff6b6b"),
    ("wordsmith", "delegator"): ("The Showrunner", "You pitch, Claude writes the room.", "#1a1a1a", "#f5d76e"),
    ("life_admin", "sprinter"): ("The Errand Ninja", "In, answered, out. Next errand.", "#062a2a", "#5ff2e0"),
    ("life_admin", "marathoner"): ("The Master Planner", "Every trip planned to the minute.", "#0f2b0f", "#9be37a"),
    ("life_admin", "night_owl"): ("The 2AM Fixer", "Solving tomorrow's problems tonight.", "#150a24", "#e08cff"),
    ("life_admin", "interrogator"): ("The Fine-Print Detective", "Read the terms. Then asked about them.", "#262006", "#ffe066"),
    ("life_admin", "delegator"): ("The Chief of Staff", "Claude handles it. You approve it.", "#0d1f33", "#7fb8ff"),
    ("explorer", "sprinter"): ("The Curious Tourist", "A hundred topics, one question each.", "#2a0f06", "#ff9f5a"),
    ("explorer", "marathoner"): ("The Deep-Sea Explorer", "No topic is too deep to dive.", "#041c33", "#4fc3ff"),
    ("explorer", "night_owl"): ("The Stargazer", "Big questions, small hours.", "#070b1f", "#ffd6a5"),
    ("explorer", "interrogator"): ("The Eternal Why", "Every answer is a new question.", "#1f0f2e", "#d39bff"),
    ("explorer", "delegator"): ("The Expedition Leader", "Points at the horizon. Claude packs the bags.", "#0f2618", "#86efac"),
}

# id: (title, emoji, description template, rule) — rule returns a strength >= 1.0 when earned
BADGES = [
    ("polite", "Polite to the Machines", "🙏", "Thanked Claude {thanks} times", lambda s, c: s["h"]["thanks_per_100_msgs"] / 12),
    ("context_dumper", "Context Dumper", "📦", "Opening messages average {avg_first} words",
     lambda s, c: s["t"]["avg_first_message_words"] / 100),
    ("serial_starter", "Serial Starter", "🧨", "{one_shot} chats ended after one message",
     lambda s, c: (s["t"]["one_shot_chats"] / s["t"]["conversations"]) / 0.35),
    ("reviser", "The Reviser", "🔁", "Said some form of 'try again' {corrections} times",
     lambda s, c: s["h"]["corrections_per_100_msgs"] / 8),
    ("3am_club", "3AM Club", "🌙", "{night_msgs} messages between midnight and 5am",
     lambda s, c: s["tm"]["share_night_0_5"] / 0.12),
    ("weekend_warrior", "Weekend Warrior", "🛹", "{weekend_pct}% of messages on weekends",
     lambda s, c: s["tm"]["share_weekend"] / 0.34),
    ("early_bird", "Early Bird", "🌅", "{morning_pct}% of messages before 11am",
     lambda s, c: s["tm"]["share_morning_5_11"] / 0.35),
    ("streak", "Streak Master", "🔥", "{streak} days in a row with Claude",
     lambda s, c: s["tm"]["longest_streak"]["days"] / 14),
    ("scroll", "Scroll of Doom", "📜", "One chat ran {longest} messages",
     lambda s, c: s["hl"]["longest_chat"]["messages"] / 100),
    ("why", "Professional Why-Asker", "❓", "Asked 'why' {why} times",
     lambda s, c: (100 * s["h"]["why_questions"] / max(1, s["t"]["messages_user"])) / 5),
    ("tldr", "TL;DR Enforcer", "✂️", "Asked for shorter answers {shorter} times",
     lambda s, c: (100 * s["h"]["asked_for_shorter"] / max(1, s["t"]["messages_user"])) / 3),
    ("eli5", "Explain It Like I'm Five", "🧸", "Asked for the simple version {eli5} times",
     lambda s, c: s["h"]["eli5"] / 12),
    ("binge", "Binge Session", "🍿", "{chattiest} messages on {chattiest_day}",
     lambda s, c: s["tm"]["chattiest_day"]["messages"] / 80),
    ("novelist", "Ghostwriter on Retainer", "📚", "Claude wrote you {novels} novels' worth of words",
     lambda s, c: s["t"]["novel_equivalents"] / 2),
    ("em_dash", "Em Dash Purist", "—", "You typed {em_user} em dashes yourself",
     lambda s, c: s["h"]["em_dash_user"] / 25),
    ("polyglot", "Polyglot Coder", "🧬", "Code in {n_langs} languages",
     lambda s, c: len(s["langs"]) / 5),
    ("terminal", "Terminal Dweller", "⌨️", "{cc_prompts} prompts in Claude Code",
     lambda s, c: (c["totals"]["prompts"] / 300) if c else 0),
    ("esc", "Esc Key Enthusiast", "🛑", "Interrupted Claude Code {cc_interrupts} times",
     lambda s, c: (c["totals"]["interrupts"] / 20) if c else 0),
]
BADGE_IDS = [b[0] for b in BADGES]

# keyword estimate of what the chats are for; the model may override with --mix
PURPOSE_WORDS = {
    "builder": r"\b(code|coding|bug|debug|build|deploy|api|script|python|swift|javascript|typescript|react|app|"
               r"server|docker|sql|database|repo|git|function|class|error|stack ?trace|refactor|test|pipeline|"
               r"architecture|backend|frontend|rl|policy|model|train\w*|eval\w*|harness|scraper|bot|game)\b",
    "scholar": r"\b(explain|homework|exam|midterm|final|course|class|lecture|proof|theorem|derive|recurrence|"
               r"algorithm|study|learn|paper|research|literature|survey|concept|math|physics|why does|how does)\b",
    "wordsmith": r"\b(write|rewrite|draft|essay|email|cover letter|resume|novel|story|chapter|poem|script|blog|"
                 r"post|caption|newsletter|copy|tone|prose|edit|proofread|outline)\b",
    "life_admin": r"\b(flight|trip|travel|visa|booking|baggage|warranty|refund|recipe|apartment|rent|insurance|"
                  r"schedule|plan my|buy|price|laptop battery|phone|form|deadline|layover|packing)\b",
    "explorer": r"\b(what if|curious|history|philosophy|universe|space|random|fun fact|opinion|debate|idea|"
                r"brainstorm|imagine|wonder|future|meaning)\b",
}


def estimate_mix(digest_path, code_stats=None):
    counts = {k: 0.0 for k in WHAT}
    if digest_path and os.path.exists(digest_path):
        for line in open(digest_path, encoding="utf-8"):
            if not line.startswith("- "):
                continue
            m = re.search(r"· (\d+) msgs", line)
            w = 1 + min(3, int(m.group(1)) / 20) if m else 1
            hits = {k: len(re.findall(p, line, re.I)) for k, p in PURPOSE_WORDS.items()}
            tot = sum(hits.values())
            if tot == 0:
                counts["explorer"] += 0.5 * w
                continue
            for k, h in hits.items():
                counts[k] += w * h / tot
    if code_stats:
        counts["builder"] += code_stats["totals"]["sessions"] * 1.5
    s = sum(counts.values()) or 1
    return {k: round(v / s, 3) for k, v in counts.items()}


def how_scores(st):
    t, h, tm = st["totals"], st["habits"], st["time"]
    n = max(1, t["conversations"])
    return {
        "night_owl": tm["share_late_22_5"] / 0.33,
        "marathoner": max(t["avg_messages_per_chat"] / 9, (t["marathon_chats"] / n) / 0.07),
        "sprinter": ((t["one_shot_chats"] / n) / 0.30) * (4 / max(2, t["avg_messages_per_chat"])),
        "interrogator": max(h["corrections_per_100_msgs"] / 9, (100 * h["why_questions"] / max(1, t["messages_user"])) / 6),
        "delegator": (t["avg_first_message_words"] / 70) * (4 / max(2, t["avg_messages_per_chat"])),
    }


def earned_badges(st, cs, limit=4):
    view = {"t": st["totals"], "h": st["habits"], "tm": st["time"], "hl": st["highlights"],
            "langs": st.get("code_languages", {})}
    fmt = {
        "thanks": st["habits"]["thanks"], "avg_first": int(st["totals"]["avg_first_message_words"]),
        "one_shot": st["totals"]["one_shot_chats"], "corrections": st["habits"]["corrections"],
        "night_msgs": st["habits"]["messages_midnight_to_5"],
        "weekend_pct": round(100 * st["time"]["share_weekend"]), "morning_pct": round(100 * st["time"]["share_morning_5_11"]),
        "streak": st["time"]["longest_streak"]["days"], "longest": st["highlights"]["longest_chat"]["messages"],
        "why": st["habits"]["why_questions"], "shorter": st["habits"]["asked_for_shorter"], "eli5": st["habits"]["eli5"],
        "chattiest": st["time"]["chattiest_day"]["messages"], "chattiest_day": st["time"]["chattiest_day"]["date"],
        "novels": st["totals"]["novel_equivalents"], "em_user": st["habits"]["em_dash_user"],
        "n_langs": len(st.get("code_languages", {})),
        "cc_prompts": cs["totals"]["prompts"] if cs else 0, "cc_interrupts": cs["totals"]["interrupts"] if cs else 0,
    }
    out = []
    for bid, title, emoji, desc, rule in BADGES:
        try:
            strength = float(rule(view, cs))
        except (KeyError, ZeroDivisionError, TypeError):
            continue
        if strength >= 1.0:
            out.append({"id": bid, "title": title, "emoji": emoji, "detail": desc.format(**fmt),
                        "strength": round(strength, 2)})
    out.sort(key=lambda b: b["strength"], reverse=True)
    return out[:limit]


# ------------------------------------------------------------- friend code
ALPH = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"  # Crockford base32
_MOD = 1 << 55                    # 11 base32 digits
_K = 0x2545F4914F6CDD1D % _MOD | 1  # odd, so the mixing step is reversible
_KINV = pow(_K, -1, _MOD)
_C = 0x1D872B41C3F6A5 % _MOD


def _b32(n, width):
    s = ""
    for _ in range(width):
        s = ALPH[n % 32] + s
        n //= 32
    return s


def _bucket(x, edges):
    for i, e in enumerate(edges):
        if x < e:
            return i
    return len(edges)


def encode_code(year, what, how, badges, busiest_hour, late_share, convs, second_what):
    bits = 0
    for b in badges:
        if b in BADGE_IDS:
            bits |= 1 << BADGE_IDS.index(b)
    conv_b = _bucket(convs, [10, 25, 50, 100, 200, 400, 800, 1600]) if convs is not None else 15
    late_b = min(15, int(round(late_share * 15))) if late_share is not None else 15
    sec = WHAT.index(second_what) if second_what in WHAT else 7
    n = WHAT.index(what)
    n = n * 5 + HOW.index(how)          # 25
    n = n * 8 + sec                     # 8
    n = n * 24 + busiest_hour % 24      # 24
    n = n * 16 + late_b                 # 16
    n = n * 16 + conv_b                 # 16
    n = n * (1 << len(BADGE_IDS)) + bits
    body = _b32((n * _K + _C) % _MOD, 11)
    chk = ALPH[zlib.crc32(f"{year}{body}".encode()) % 32]
    s = body + chk
    return f"CW{year % 100:02d}-{s[:4]}-{s[4:8]}-{s[8:]}"


def decode_code(code):
    c = code.strip().upper().replace("O", "0").replace("I", "1").replace("L", "1")
    m = re.match(r"^CW(\d\d)-([0-9A-Z]{4})-([0-9A-Z]{4})-([0-9A-Z]{4})$", c)
    if not m:
        raise ValueError("Not a Friend Code (expected CW26-XXXX-XXXX-XXXX).")
    year = 2000 + int(m.group(1))
    s = m.group(2) + m.group(3) + m.group(4)
    body, chk = s[:11], s[11]
    if ALPH[zlib.crc32(f"{year}{body}".encode()) % 32] != chk:
        raise ValueError("Friend Code checksum failed; check for a typo.")
    n = 0
    for ch in body:
        n = n * 32 + ALPH.index(ch)
    n = ((n - _C) * _KINV) % _MOD
    bits = n % (1 << len(BADGE_IDS)); n //= 1 << len(BADGE_IDS)
    conv_b = n % 16; n //= 16
    late_b = n % 16; n //= 16
    hour = n % 24; n //= 24
    sec = n % 8; n //= 8
    how = n % 5; n //= 5
    what = n
    conv_ranges = ["<10", "10-24", "25-49", "50-99", "100-199", "200-399", "400-799", "800-1599", "1600+"]
    what_k, how_k = WHAT[what], HOW[how]
    name, tag, bg, ac = ARCHETYPES[(what_k, how_k)]
    return {"year": year, "what": what_k, "how": how_k, "archetype": name, "tagline": tag,
            "second_what": WHAT[sec] if sec < 5 else None, "busiest_hour": hour,
            "late_night_share": None if late_b == 15 else round(late_b / 15, 2),
            "conversations_range": None if conv_b == 15 else conv_ranges[min(conv_b, 8)],
            "badges": [BADGE_IDS[i] for i in range(len(BADGE_IDS)) if bits >> i & 1]}


def duo(a, b):
    A, B = decode_code(a), decode_code(b)
    score, reasons = 52, []
    if A["what"] == B["what"]:
        score += 18; reasons.append(f"Both {WHAT_LABEL[A['what']]}s: same obsessions")
    elif A["second_what"] == B["what"] or B["second_what"] == A["what"]:
        score += 10; reasons.append("Your side quests are each other's main quests")
    pairs = {frozenset(("interrogator", "delegator")), frozenset(("sprinter", "marathoner")),
             frozenset(("night_owl", "sprinter"))}
    if frozenset((A["how"], B["how"])) in pairs:
        score += 14; reasons.append(f"{HOW_LABEL[A['how']]} + {HOW_LABEL[B['how']]}: you cover each other's gaps")
    elif A["how"] == B["how"]:
        score += 8; reasons.append(f"Two {HOW_LABEL[A['how']]}s: same rhythm")
    gap = min((A["busiest_hour"] - B["busiest_hour"]) % 24, (B["busiest_hour"] - A["busiest_hour"]) % 24)
    if gap <= 2:
        score += 12; reasons.append("Same peak hour: built for pair sessions")
    elif gap >= 8:
        score += 6; reasons.append("Opposite peak hours: a 24/7 tag team")
    shared = sorted(set(A["badges"]) & set(B["badges"]))
    score += 4 * len(shared)
    if shared:
        reasons.append("Shared badges: " + ", ".join(dict((x[0], x[1]) for x in BADGES)[s] for s in shared))
    owl = None
    if A["late_night_share"] is not None and B["late_night_share"] is not None and A["late_night_share"] != B["late_night_share"]:
        owl = "A" if A["late_night_share"] > B["late_night_share"] else "B"
    return {"a": A, "b": B, "compatibility": max(41, min(99, score)), "reasons": reasons, "night_owl": owl}


# ----------------------------------------------------------------- commands
def build_result(what, how, badges, mix, stats, vibe):
    name, tag, bg, ac = ARCHETYPES[(what, how)]
    second = sorted(((v, k) for k, v in (mix or {}).items() if k != what), reverse=True)
    second = second[0][1] if second else None
    t = stats["totals"] if stats else {}
    tm = stats["time"] if stats else {}
    code = encode_code(int(stats["meta"]["year"]) if stats else 2026, what, how, [b["id"] for b in badges],
                       tm.get("busiest_hour", 0) if stats else 0,
                       tm.get("share_late_22_5") if stats else None,
                       t.get("conversations") if stats else None, second)
    return {"what": what, "how": how, "what_label": WHAT_LABEL[what], "how_label": HOW_LABEL[how],
            "name": name, "tagline": tag, "colors": {"bg": bg, "accent": ac}, "purpose_mix": mix,
            "second_what": second, "badges": badges, "friend_code": code, "vibe_based": vibe}


def cmd_assign(a):
    stats = json.load(open(os.path.join(a.dir, "stats.json")))
    cpath = os.path.join(a.dir, "code_stats.json")
    cs = json.load(open(cpath)) if os.path.exists(cpath) else None
    if a.mix:
        mix = {k: float(v) for k, v in (p.split("=") for p in a.mix.split(","))}
        s = sum(mix.values()) or 1
        mix = {k: round(mix.get(k, 0) / s, 3) for k in WHAT}
    else:
        mix = estimate_mix(os.path.join(a.dir, "digest.md"), cs)
    what = max(WHAT, key=lambda k: mix.get(k, 0))
    hs = how_scores(stats)
    how = max(HOW, key=lambda k: hs[k])
    badges = earned_badges(stats, cs)
    res = build_result(what, how, badges, mix, stats, False)
    res["how_scores"] = {k: round(v, 2) for k, v in hs.items()}
    json.dump(res, open(os.path.join(a.dir, "archetype.json"), "w"), indent=1, ensure_ascii=False)
    print(f"{res['name']} — {res['tagline']}\nBadges: " + (", ".join(b["title"] for b in badges) or "none")
          + f"\nFriend Code: {res['friend_code']}")


def cmd_code(a):
    """Claude Code only: always a Builder; the 'how' comes from session habits."""
    cs = json.load(open(os.path.join(a.dir, "code_stats.json")))
    t, tm = cs["totals"], cs["time"]
    per = t["prompts"] / max(1, t["sessions"])
    hs = {"night_owl": tm["share_late_22_5"] / 0.33,
          "marathoner": max(tm["longest_session_minutes"] / 180, per / 25),
          "interrogator": (t["interrupts"] / max(1, t["prompts"])) / 0.05,
          "sprinter": 6 / max(1, per),
          "delegator": (t["tool_calls"] / max(1, t["prompts"])) / 6}
    how = max(HOW, key=lambda k: hs[k])
    bmap = {b[0]: b for b in BADGES}
    badges = []
    for bid, val, need, detail in (("terminal", t["prompts"], 300, f"{t['prompts']} prompts in Claude Code"),
                                   ("esc", t["interrupts"], 20, f"Interrupted Claude Code {t['interrupts']} times"),
                                   ("streak", tm["longest_streak_days"], 14, f"{tm['longest_streak_days']} days in a row")):
        if val >= need:
            badges.append({"id": bid, "title": bmap[bid][1], "emoji": bmap[bid][2], "detail": detail,
                           "strength": round(val / need, 2)})
    fake = {"meta": {"year": cs["meta"]["year"]}, "totals": {"conversations": None},
            "time": {"busiest_hour": tm["busiest_hour"], "share_late_22_5": tm["share_late_22_5"]}}
    res = build_result("builder", how, badges, {"builder": 1.0}, fake, False)
    res["how_scores"] = {k: round(v, 2) for k, v in hs.items()}
    json.dump(res, open(os.path.join(a.dir, "archetype.json"), "w"), indent=1, ensure_ascii=False)
    print(f"{res['name']} — Friend Code {res['friend_code']}")


def cmd_quick(a):
    if a.what not in WHAT or a.how not in HOW:
        sys.exit(f"--what must be one of {WHAT}; --how one of {HOW}")
    bmap = {b[0]: b for b in BADGES}
    badges = [{"id": i, "title": bmap[i][1], "emoji": bmap[i][2], "detail": "vibe-based", "strength": 1.0}
              for i in (a.badges.split(",") if a.badges else []) if i in bmap][:4]
    mix = {a.what: 0.6}
    if a.second:
        mix[a.second] = 0.4
    fake_stats = {"meta": {"year": a.year}, "totals": {"conversations": None},
                  "time": {"busiest_hour": a.hour, "share_late_22_5": None}}
    res = build_result(a.what, a.how, badges, mix, fake_stats, True)
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "archetype.json"), "w"), indent=1, ensure_ascii=False)
    print(f"{res['name']} (vibe-based) — Friend Code {res['friend_code']}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("assign"); p.add_argument("--dir", required=True); p.add_argument("--mix")
    q = sub.add_parser("quick"); q.add_argument("--what", required=True); q.add_argument("--how", required=True)
    q.add_argument("--badges", default=""); q.add_argument("--second"); q.add_argument("--hour", type=int, default=21)
    q.add_argument("--year", type=int, default=2026); q.add_argument("--out", default=".")
    k = sub.add_parser("code"); k.add_argument("--dir", required=True)
    d = sub.add_parser("decode"); d.add_argument("code")
    u = sub.add_parser("duo"); u.add_argument("a"); u.add_argument("b")
    sub.add_parser("tables")
    a = ap.parse_args()
    if a.cmd == "assign":
        cmd_assign(a)
    elif a.cmd == "quick":
        cmd_quick(a)
    elif a.cmd == "code":
        cmd_code(a)
    elif a.cmd == "decode":
        print(json.dumps(decode_code(a.code), indent=1, ensure_ascii=False))
    elif a.cmd == "duo":
        print(json.dumps(duo(a.a, a.b), indent=1, ensure_ascii=False))
    elif a.cmd == "tables":
        for (w, h), (n, t, _, _) in ARCHETYPES.items():
            print(f"{w:10} {h:12} {n} — {t}")
        for b in BADGES:
            print(f"badge {b[0]:16} {b[2]} {b[1]}")


if __name__ == "__main__":
    main()
