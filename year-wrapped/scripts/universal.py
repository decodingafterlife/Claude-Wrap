#!/usr/bin/env python3
"""The shareable layer: things a stranger understands without knowing your chats.

  python3 universal.py --dir DIR        reads stats.json (+ archetype.json, code_stats.json), writes universal.json
  python3 universal.py --quick --dir DIR --age 31 --twin sherlock --love words
                                        Quick Wrap: pick from the same tables, labelled vibe-based

Everything here is a fixed rule over the counted stats, so two friends' results
are comparable: Claude Age, chat twin, love language, chronotype, Claude Bingo,
top genres, and size comparisons with famous books, films and flights.
"""
import argparse, json, os, sys

# ------------------------------------------------------------------ Claude Age
# How old you "type". Starts at 30; each habit nudges it, with a cap per habit.
# Claude Age: every typing habit "belongs" to an age, on a deliberately young scale (skipping capitals reads 17,
# two spaces after a full stop 33). The Claude Age is the average of those ages, weighted by how strongly each habit
# shows up, so it lands close to a typical user's real age and usually a little under it, never decades over.
# If the person's real age is known (they said it), the result is pulled to just below it: 1–4 years younger,
# depending on how young their habits read. The real age itself is never shown.
AGE_HABITS = [
    # key, label, typical age, strength 0–1, detail
    ("lower", "Skips capital letters", 17, lambda r: r["all_lowercase_share"] / .6, lambda r: f"{r['all_lowercase_share']:.0%} of your messages have no capital letters"),
    ("slang", "Says “ngl”, “fr” and “lol”", 18, lambda r: r["slang_per_100"] / 6, lambda r: f"{r['slang_per_100']:.1f} slang words per 100 messages"),
    ("late", "Does the real work after 10pm", 19, lambda r: (r["late"] - .1) / .35, lambda r: f"{r['late']:.0%} of your messages after 10pm"),
    ("emoji", "Uses emoji with an AI", 20, lambda r: r["emoji_per_100"] / 6, lambda r: f"{r['emoji_per_100']:.1f} emoji per 100 messages"),
    ("exclaim", "Generous with exclamation marks", 21, lambda r: r["exclaim_per_100"] / 30, lambda r: f"{r['exclaim_per_100']:.0f} exclamation marks per 100 messages"),
    ("long", "Writes in full paragraphs", 24, lambda r: (r["avg_words"] - 20) / 50, lambda r: f"{r['avg_words']:.0f} words per typed message"),
    ("morning", "Best thinking before 11am", 26, lambda r: (r["morning"] - .15) / .3, lambda r: f"{r['morning']:.0%} of your messages before 11am"),
    ("dashes", "Types em dashes by hand", 27, lambda r: r["em_dash_user_per_100"] / 3, lambda r: f"{r['em_dash_user_per_100']:.1f} em dashes per 100 typed messages"),
    ("please", "Says “please” to an AI", 28, lambda r: r["please_per_100"] / 12, lambda r: f"“please” in {r['please_per_100']:.0f} of every 100 messages"),
    ("formal", "Writes “kindly” and “regards”", 30, lambda r: r["formal_per_100"] / 3, lambda r: f"{r['formal_per_100']:.1f} formal words per 100 messages"),
    ("spaces", "Two spaces after a full stop", 33, lambda r: r["double_space_share"] / .25, lambda r: f"{r['double_space_share']:.0%} of your messages"),
]
AGE_STANDARD, AGE_MIN, AGE_MAX = 22, 15, 33
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def claude_age(s, real_age=None):
    t, ty, tm, h = s["totals"], s["universal"]["typing"], s["time"], s["habits"]
    mu = max(1, t["messages_user"])
    raw = dict(ty, em_dash_user_per_100=ty.get("em_dash_per_100", 100 * h["em_dash_user"] / mu), morning=tm["share_morning_5_11"],
               late=tm["share_late_22_5"], avg_words=ty.get("typed_avg_words", t["words_user"] / mu))
    habits = []
    for key, label, age, strength, det in AGE_HABITS:
        try:
            w = max(0.0, min(1.0, strength(raw)))
            detail = det(raw)
        except (KeyError, ValueError, TypeError, ZeroDivisionError):
            continue
        if w >= .15:
            habits.append({"key": key, "label": label, "age": age, "weight": round(w, 2), "detail": detail})
    total = sum(x["weight"] for x in habits)
    std = max(0.0, 1.5 - total)  # little stands out: lean on standard typing
    avg = (sum(x["weight"] * x["age"] for x in habits) + std * AGE_STANDARD) / ((total + std) or 1)
    age = int(round(max(AGE_MIN, min(AGE_MAX, avg))))
    tuned = False
    if real_age and 13 <= real_age <= 110:
        youth = (AGE_MAX - avg) / (AGE_MAX - 17)          # 1 = reads very young, 0 = reads grown-up
        age = max(13, real_age - int(round(1 + 3 * max(0.0, min(1.0, youth)))))
        tuned = True
    habits.sort(key=lambda x: -x["weight"])
    return {"age": age, "habits": habits[:4], "standard_weight": round(std, 2), "label": age_label(age), "tuned": tuned}


def age_label(a):
    for top, lab in ((15, "Group-chat prodigy"), (17, "Fresh out of the group chat"), (19, "Chronically online"), (21, "Lowercase lifer"),
                     (23, "Main-character energy"), (26, "Has a LinkedIn, rarely uses it"), (29, "Says “circle back” ironically"),
                     (34, "Owns a label maker"), (45, "Replies with full sentences"), (200, "Distinguished correspondent")):
        if a <= top:
            return lab


def forecast(s, u):
    """Sober, trend-based facts for the 2027 predictions. Claude words them; the numbers come from here."""
    bm, meta = s["time"]["by_month_chats"], s["meta"]
    last = max([i for i, v in enumerate(bm) if v] or [0])
    months = list(bm[:last + 1])
    try:
        import datetime, calendar
        d = datetime.date.fromisoformat(meta["last_date"])
        if d.month - 1 == last and d.day < 25:  # partial last month: scale it up
            months[last] = round(months[last] * calendar.monthrange(d.year, d.month)[1] / max(1, d.day))
    except (KeyError, ValueError):
        pass
    out = {}
    recent = months[-3:]
    if len(months) >= 4 and sum(recent):
        pace = round(sum(recent) / len(recent) * 12)
        out["pace"] = {"months": f"{MON[last - len(recent) + 1]}–{MON[last]}", "chats_2027": pace, "chats_2026": sum(bm), "ratio": round(pace / max(1, sum(bm)), 1)}
    h1, h2 = sum(bm[:6]), sum(bm[6:])
    if h1 and h2:
        out["halves"] = {"first": h1, "second": h2, "change": round(h2 / h1, 1)}
    gh = u.get("genre_halves") or {}
    moves = [(g, a, b) for g, (a, b) in gh.items() if a + b >= 8]
    if moves:
        g, a, b = max(moves, key=lambda x: x[2] - x[1])
        if b - a >= 4:
            out["rising"] = {"genre": g, "first_half": a, "second_half": b}
        g, a, b = min(moves, key=lambda x: x[2] - x[1])
        if a - b >= 4:
            out["fading"] = {"genre": g, "first_half": a, "second_half": b}
    tg = u.get("top_genre_by_month") or {}
    if tg:
        from collections import Counter
        top, n = Counter(tg.values()).most_common(1)[0]
        out["steady"] = {"genre": top, "months_on_top": n, "of_months": len(tg)}
    return out


# ------------------------------------------------------------------ chat twin (public-domain characters only)
TWINS = {
    ("builder", "sprinter"): ("Robinson Crusoe", "Builds whatever’s needed from whatever’s on hand, fast."),
    ("builder", "marathoner"): ("Captain Nemo", "Built a submarine and never came up for air."),
    ("builder", "night_owl"): ("Victor Frankenstein", "Does the real building after midnight. Results may vary."),
    ("builder", "interrogator"): ("Daedalus", "Tests every design twice before anyone flies."),
    ("builder", "delegator"): ("Tom Sawyer", "Somehow gets someone else to paint the fence."),
    ("scholar", "sprinter"): ("Alice", "Curiouser and curiouser, one question at a time."),
    ("scholar", "marathoner"): ("Captain Ahab", "Chased one question across the whole ocean."),
    ("scholar", "night_owl"): ("Count Dracula", "Does all the reading at night."),
    ("scholar", "interrogator"): ("Sherlock Holmes", "Never accepts the first explanation."),
    ("scholar", "delegator"): ("Mycroft Holmes", "Sits back and has the answers brought in."),
    ("wordsmith", "sprinter"): ("Puck", "Quick wit, quicker drafts."),
    ("wordsmith", "marathoner"): ("Scheherazade", "A thousand and one drafts, and every one keeps going."),
    ("wordsmith", "night_owl"): ("Jo March", "Writes in the attic long after everyone’s asleep."),
    ("wordsmith", "interrogator"): ("Elizabeth Bennet", "Sharp, honest, and never satisfied with the first draft."),
    ("wordsmith", "delegator"): ("Christian de Neuvillette", "Has a Cyrano writing the beautiful parts."),
    ("life_admin", "sprinter"): ("The White Rabbit", "Always late, always sorting something out."),
    ("life_admin", "marathoner"): ("Phileas Fogg", "Every minute of the trip, planned."),
    ("life_admin", "night_owl"): ("The Shoemaker’s Elves", "Everything gets done overnight."),
    ("life_admin", "interrogator"): ("Hercule Poirot", "Reads the fine print, then asks about it."),
    ("life_admin", "delegator"): ("Bertie Wooster", "Has a Jeeves for everything."),
    ("explorer", "sprinter"): ("Peter Pan", "Flits from topic to topic and never grows bored."),
    ("explorer", "marathoner"): ("Odysseus", "The long way round, every time."),
    ("explorer", "night_owl"): ("Sinbad", "Sets sail on a new question every night."),
    ("explorer", "interrogator"): ("Gulliver", "Lands somewhere strange and asks about everything."),
    ("explorer", "delegator"): ("Aladdin", "Found a genie and makes good use of the wishes."),
}


# ------------------------------------------------------------------ love language
def love_language(s):
    t, h = s["totals"], s["habits"]
    n, mu = max(1, t["conversations"]), max(1, t["messages_user"])
    ty = s["universal"]["typing"]
    scores = {
        "Words of affirmation": h["thanks_per_100_msgs"] / 10,
        "Quality time": t["avg_messages_per_chat"] / 8,
        "Acts of service": (ty["do_it_share"] / .2) + (t["avg_first_message_words"] / 120),
        "Receiving gifts": (t["artifacts"] + t["code_blocks"] / 3) / n / .6,
    }
    why = {
        "Words of affirmation": f"You thanked Claude {h['thanks']:,} times.",
        "Quality time": f"Your chats run {t['avg_messages_per_chat']} messages on average.",
        "Acts of service": "You ask Claude to just get things done.",
        "Receiving gifts": f"Claude made you {t['artifacts'] + t['code_blocks']:,} things: files, code and drafts.",
    }
    best = max(scores, key=scores.get)
    return {"name": best, "why": why[best], "scores": {k: round(v, 2) for k, v in scores.items()}}


def chronotype(s):
    tm = s["time"]
    late, morn, wk = tm["share_late_22_5"], tm["share_morning_5_11"], tm["share_weekend"]
    if late >= .3:
        lab = "Night owl"
    elif morn >= .3:
        lab = "Early bird"
    elif wk >= .35:
        lab = "Weekend warrior"
    else:
        lab = "Nine-to-five brain"
    return {"label": lab, "late_share": late, "morning_share": morn, "weekend_share": wk, "peak_hour": tm["busiest_hour"]}


# ------------------------------------------------------------------ size comparisons with famous things
# approximate lengths, public figures; smallest first
BOOKS = [("the Gettysburg Address", 272), ("the Declaration of Independence", 1458), ("The Metamorphosis", 21810),
         ("The Old Man and the Sea", 26601), ("The Great Gatsby", 47094), ("Frankenstein", 74800),
         ("Pride and Prejudice", 122189), ("Moby-Dick", 206052), ("War and Peace", 587287)]
WATCH = [("a football match", 90), ("Titanic", 195), ("the extended Lord of the Rings trilogy", 686), ("a flight from London to Sydney", 1320)]


def compare(amount, refs, unit_word):
    """Pick the famous thing that makes the number most vivid: a ratio between ~1 and ~12."""
    best = None
    for name, size in refs:
        r = amount / size
        if r >= 0.9:
            best = (name, r)
    if not best:
        name, size = refs[0]
        best = (name, amount / size)
    name, r = best
    k = round(r, 1) if r < 10 else int(round(r))
    size = dict(refs)[name]
    nxt = next(((n, z) for n, z in refs if z > size), None)
    out = {"thing": name, "times": k, "unit": unit_word, "size": size}
    if nxt:
        out["next"] = {"thing": nxt[0], "share": round(amount / nxt[1], 2)}
    return out


def comparisons(s):
    t, u, L = s["totals"], s["universal"], s["highlights"]["longest_chat"]
    out = {
        "you_typed": dict(compare(t["words_user"], BOOKS, "words"), words=t["words_user"]),
        "claude_wrote": dict(compare(t["words_claude"], BOOKS, "words"), words=t["words_claude"]),
        "time": dict(compare(u["hours_estimate"] * 60, WATCH, "minutes"), hours=u["hours_estimate"]),
    }
    if L.get("words"):
        out["longest_chat"] = dict(compare(L["words"], BOOKS, "words"), words=L["words"])
    return out


# ------------------------------------------------------------------ Claude Bingo (5 × 5 with a free centre)
def bingo(s):
    cells = s["universal"]["bingo"][:24]
    grid = cells[:12] + [{"id": "free", "label": "Opened Claude", "count": 1}] + cells[12:24]
    hit = [c["count"] > 0 for c in grid]
    lines = 0
    for r in range(5):
        lines += all(hit[r * 5 + c] for c in range(5))
    for c in range(5):
        lines += all(hit[r * 5 + c] for r in range(5))
    lines += all(hit[i * 6] for i in range(5)) + all(hit[i * 4 + 4] for i in range(5))
    return {"cells": [dict(c, hit=h) for c, h in zip(grid, hit)], "hits": sum(hit), "lines": lines}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--age", type=int, help="quick mode: vibe-based Claude Age")
    ap.add_argument("--real-age", type=int, help="the person's real age, only if they have said it; the Claude Age lands just below it and it is never shown")
    ap.add_argument("--twin")
    ap.add_argument("--love")
    a = ap.parse_args()
    arch = json.load(open(os.path.join(a.dir, "archetype.json")))
    if a.quick:
        names = {v[0].lower().split()[-1]: v for v in TWINS.values()}
        tw = names.get((a.twin or "").lower()) or TWINS.get((arch["what"], arch["how"]))
        loves = {"words": "Words of affirmation", "time": "Quality time", "service": "Acts of service", "gifts": "Receiving gifts"}
        res = {"vibe_based": True, "claude_age": {"age": a.age or 30, "habits": [], "label": age_label(a.age or 30)},
               "twin": {"name": tw[0], "why": tw[1]}, "love_language": {"name": loves.get(a.love, "Quality time"), "why": ""}}
    else:
        s = json.load(open(os.path.join(a.dir, "stats.json")))
        tw = TWINS[(arch["what"], arch["how"])]
        res = {"vibe_based": False, "claude_age": claude_age(s, a.real_age), "twin": {"name": tw[0], "why": tw[1]},
               "love_language": love_language(s), "chronotype": chronotype(s), "comparisons": comparisons(s),
               "bingo": bingo(s), "genres": s["universal"]["genres"][:6], "hours": s["universal"]["hours_estimate"],
               "word_candidates": s["universal"]["word_candidates"], "top_genre_by_month": s["universal"]["top_genre_by_month"]}
        res["forecast"] = forecast(s, s["universal"])
    json.dump(res, open(os.path.join(a.dir, "universal.json"), "w"), indent=1, ensure_ascii=False)
    ca = res["claude_age"]
    print(f"Claude Age {ca['age']} ({ca['label']}) · twin {res['twin']['name']} · love language {res['love_language']['name']}"
          + (f" · bingo {res['bingo']['hits']}/25, {res['bingo']['lines']} lines" if "bingo" in res else ""))


if __name__ == "__main__":
    main()
