#!/usr/bin/env python3
"""Combine two Duo Passes into duo.json, the data behind a Duo Wrap.

  python3 build_duo.py PASS_A PASS_B --out DIR

Each PASS can be the pass text itself (CWDUO1....), a .txt file holding it, or a wrap page (.html) that
carries it. Person A is the one asking. Prints a short summary for writing the duo content, then
build_story.py --dir DIR builds the Duo Wrap page.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from duo_pass import read_pass  # noqa: E402
import archetype  # noqa: E402
from universal import BOOKS, WATCH, compare  # noqa: E402
from universal_signals import BINGO, BINGO_SPECIAL  # noqa: E402

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
VS = [("chats", "Chats"), ("msgs", "Messages sent"), ("days", "Days with Claude"), ("streak", "Longest streak (days)"),
      ("words_claude", "Words Claude wrote you"), ("thanks", "Thank-yous"), ("why", "“But why?”s"), ("wrong", "Told Claude it was wrong")]


def load_pass(arg):
    if os.path.exists(arg):
        return read_pass(open(arg, encoding="utf-8", errors="replace").read())
    return read_pass(arg)


def bingo_grid():
    cells = [(i, l) for i, l, _ in BINGO] + list(BINGO_SPECIAL)
    cells = cells[:24]
    return cells[:12] + [("free", "Opened Claude")] + cells[12:24]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    try:
        A, B = load_pass(a.a), load_pass(a.b)
    except ValueError as e:
        sys.exit(str(e))
    if A.get("code") and A.get("code") == B.get("code"):
        sys.exit("Both passes are the same person's. Ask for the friend's Duo Pass.")
    na, nb = A.get("name") or "Player 1", B.get("name") or "Player 2"
    if na == nb:
        na, nb = na + " A", nb + " B"

    match = {"compatibility": 70, "reasons": [], "night_owl": None}
    if A.get("code") and B.get("code"):
        try:
            m = archetype.duo(A["code"], B["code"])
            match = {"compatibility": m["compatibility"], "reasons": m["reasons"], "night_owl": m["night_owl"]}
        except ValueError:
            pass
    if match["night_owl"] is None and A["n"].get("late") != B["n"].get("late"):
        match["night_owl"] = "A" if A["n"].get("late", 0) > B["n"].get("late", 0) else "B"

    vs = [{"key": k, "label": l, "a": A["n"].get(k) or 0, "b": B["n"].get(k) or 0} for k, l in VS if (A["n"].get(k) or 0) + (B["n"].get(k) or 0) > 0]

    ga = {g["name"]: g for g in A.get("genres", [])}
    gb = {g["name"]: g for g in B.get("genres", [])}
    genres = [{"name": n, "a": round(ga.get(n, {}).get("share", 0), 3), "b": round(gb.get(n, {}).get("share", 0), 3)} for n in set(ga) | set(gb)]
    genres.sort(key=lambda g: -(g["a"] + g["b"]))
    shared = [g for g in genres if g["a"] and g["b"]]
    common = max(shared, key=lambda g: min(g["a"], g["b"]))["name"] if shared else None

    def norm(v):
        m = max(v) or 1
        return [x / m for x in v]
    ha, hb = norm(A["by_hour"]), norm(B["by_hour"])
    both_hour = max(range(24), key=lambda h: min(ha[h], hb[h]))
    ma, mb = A["by_month"], B["by_month"]
    both_month = max(range(12), key=lambda m: min(ma[m], mb[m])) if any(ma) and any(mb) else None

    grid = bingo_grid()
    sa, sb = set(A.get("bingo", [])), set(B.get("bingo", [])) | {"free"}
    sa |= {"free"}
    cells = [{"id": i, "label": l, "who": ("both" if i in sa and i in sb else "a" if i in sa else "b" if i in sb else "")} for i, l in grid]
    hit = [bool(c["who"]) for c in cells]
    lines = sum(all(hit[r * 5 + c] for c in range(5)) for r in range(5)) + sum(all(hit[r * 5 + c] for r in range(5)) for c in range(5)) \
        + all(hit[i * 6] for i in range(5)) + all(hit[i * 4 + 4] for i in range(5))

    ta, tb = A["n"], B["n"]
    tog = {k: (ta.get(k) or 0) + (tb.get(k) or 0) for k in ("chats", "msgs", "words_you", "words_claude", "thanks")}
    hours = (ta.get("hours") or 0) + (tb.get("hours") or 0)
    scale = {"you_typed": dict(compare(tog["words_you"], BOOKS, "words"), words=tog["words_you"]),
             "claude_wrote": dict(compare(tog["words_claude"], BOOKS, "words"), words=tog["words_claude"])}
    if hours:
        scale["time"] = dict(compare(hours * 60, WATCH, "minutes"), hours=round(hours, 1))

    ida, idb = {x["id"] for x in A.get("badges", [])}, {x["id"] for x in B.get("badges", [])}
    duo = {
        "year": A.get("year") or B.get("year"), "names": [na, nb], "a": A, "b": B, "match": match, "vs": vs,
        "genres": genres[:6], "common_genre": common,
        "peaks": {"a": A["peak"], "b": B["peak"], "both": both_hour},
        "months": {"a": ma, "b": mb, "both": both_month},
        "ages": {"a": A["age"], "b": B["age"], "gap": abs((A["age"].get("age") or 0) - (B["age"].get("age") or 0))},
        "bingo": {"cells": cells, "together": sum(hit), "both": sum(c["who"] == "both" for c in cells), "lines": lines},
        "together": dict(tog, hours=round(hours, 1)), "scale": scale,
        "badges_shared": [x for x in A.get("badges", []) if x["id"] in idb],
        "twins": [A.get("twin"), B.get("twin")], "loves": [A.get("love"), B.get("love")], "words": [A.get("word"), B.get("word")],
    }
    ms = [x + y for x, y in zip(ma, mb)]
    last = max([i for i, v in enumerate(ms) if v] or [0])
    recent = ms[max(0, last - 2): last + 1]
    duo["forecast"] = {"pace": {"months": f"{MONTHS[max(0, last - 2)]}–{MONTHS[last]}", "chats_2027": round(sum(recent) / len(recent) * 12) if recent else 0,
                                "chats_2026": sum(ms)}, "busiest_month_together": MONTHS[both_month] if both_month is not None else None}
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "duo.json"), "w", encoding="utf-8") as f:
        json.dump(duo, f, ensure_ascii=False, indent=1)

    hr = lambda h: f"{h % 12 or 12}{'am' if h < 12 else 'pm'}"
    print(f"OK duo.json for {na} & {nb} ({duo['year']})")
    print(f"Compatibility {match['compatibility']}%: " + "; ".join(match["reasons"]))
    print(f"{na}: {A['arch']['name']}, Claude Age {A['age']['age']}, {ta['chats']} chats, peak {hr(A['peak'])}, twin {A.get('twin')}, word '{A.get('word')}'")
    print(f"{nb}: {B['arch']['name']}, Claude Age {B['age']['age']}, {tb['chats']} chats, peak {hr(B['peak'])}, twin {B.get('twin')}, word '{B.get('word')}'")
    print(f"Common ground: {common}; both online around {hr(both_hour)}; together {tog['chats']} chats, bingo {sum(hit)}/25 with {lines} lines")
    for v in vs:
        print(f"  {v['label']}: {na} {v['a']} vs {nb} {v['b']}")
    fc = duo["forecast"]
    print(f"Forecast: at the {fc['pace']['months']} pace, about {fc['pace']['chats_2027']} chats together in 2027 (vs {fc['pace']['chats_2026']} this year); busiest month together {fc['busiest_month_together']}")


if __name__ == "__main__":
    main()
