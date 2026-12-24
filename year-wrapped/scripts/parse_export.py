#!/usr/bin/env python3
"""Turn a claude.ai data export into exact year stats plus a compact digest.

Usage:
  python3 parse_export.py EXPORT [EXPORT ...] --out DIR [--year 2026] [--tz Asia/Kolkata]
                          [--digest-chars 90000]

EXPORT can be the export .zip (or several, if the export came split), an
unzipped folder, or conversations.json itself. Newer exports come in parts
(conversations-000.zip, memories-000.zip, light_metadata-000.zip): pass them all.

Writes:
  DIR/stats.json   every number on the story, computed here, never by the model
  DIR/digest.md    one scrubbed line per chat, grouped by month, for the model to read
  DIR/private.json chat ids -> titles, for local lookups only; never shown on cards

Nothing is sent anywhere. The raw export is read once and never copied.
"""
import argparse, json, os, re, sys, zipfile, random
from collections import Counter, defaultdict
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from universal_signals import Signals
from wrapped_common import (parse_ts, get_tz, TZSchedule, longest_streak, scrub, sensitive_categories,
                            FENCE, norm_lang, word_count)

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

THANKS = re.compile(r"\b(thanks|thank you|thx|ty|tysm|appreciate it)\b", re.I)
PLEASE = re.compile(r"\b(please|pls|plz)\b", re.I)
CORRECTION = re.compile(r"(that'?s (wrong|not right|incorrect)|try again|doesn'?t work|didn'?t work|not what i|"
                        r"you (are|'re) wrong|no,? that|still (broken|wrong|failing)|wrong again|redo)", re.I)
WHY = re.compile(r"^\s*why\b|\bbut why\b", re.I)
SORRY = re.compile(r"\b(sorry|my bad|apologi[sz]e)\b", re.I)
ABS_RIGHT = re.compile(r"you'?re absolutely right|you are absolutely right", re.I)
GREAT_Q = re.compile(r"\b(great|good|excellent) question\b", re.I)
SHORTER = re.compile(r"\b(shorter|more concise|tl;?dr|too long)\b", re.I)
ELI5 = re.compile(r"\b(eli5|like i'?m (5|five)|explain like)\b", re.I)
SWEAR = re.compile(r"\b(damn|hell|wtf|shit|fuck\w*|crap|bs)\b", re.I)
LOL = re.compile(r"\b(lol|lmao|haha+|rofl)\b", re.I)


# ------------------------------------------------------------------ loading
def _parse_blob(name, raw):
    """Yield parsed JSON from a .json or .jsonl file's bytes."""
    if name.endswith(".jsonl"):
        for line in raw.decode("utf-8", "replace").splitlines():
            line = line.strip()
            if line:
                try:
                    yield json.loads(line)
                except ValueError:
                    pass
    else:
        try:
            yield json.loads(raw.decode("utf-8", "replace"))
        except ValueError:
            pass


def load_json_from(path, depth=0):
    """Yield (name, parsed_json) for every .json/.jsonl file at path, looking inside zips (and zips in zips)."""
    def from_zip(z):
        for n in z.namelist():
            base = os.path.basename(n).lower()
            if base.endswith((".json", ".jsonl")):
                for d in _parse_blob(base, z.read(n)):
                    yield base, d
            elif base.endswith(".zip") and depth < 2:
                import io
                with zipfile.ZipFile(io.BytesIO(z.read(n))) as inner:
                    yield from from_zip(inner)
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            yield from from_zip(z)
    elif os.path.isdir(path):
        for root, _, files in os.walk(path):
            for fn in files:
                full = os.path.join(root, fn)
                if fn.lower().endswith(".zip"):
                    yield from load_json_from(full, depth + 1)
                elif fn.lower().endswith((".json", ".jsonl")):
                    for d in _parse_blob(fn.lower(), open(full, "rb").read()):
                        yield fn.lower(), d
    else:
        for d in _parse_blob(os.path.basename(path).lower(), open(path, "rb").read()):
            yield os.path.basename(path).lower(), d


def _is_conv(c):
    return isinstance(c, dict) and ("chat_messages" in c or ("uuid" in c and "messages" in c))


def _is_manifest(d):
    return isinstance(d, dict) and isinstance(d.get("data_files"), list) and any(isinstance(f, dict) and "export_url" in f for f in d["data_files"])


def load_export(paths):
    convs, projects, manifest = {}, {}, None
    for p in paths:
        for name, data in load_json_from(p):
            if _is_manifest(data):
                manifest = data
                continue
            items = data if isinstance(data, list) else data.get("conversations") if isinstance(data, dict) and isinstance(data.get("conversations"), list) else [data]
            if name.startswith("projects") and isinstance(data, list):
                for pr in data:
                    if isinstance(pr, dict):
                        projects[pr.get("uuid") or id(pr)] = pr
                continue
            for c in items:
                if _is_conv(c):
                    if "chat_messages" not in c:
                        c = dict(c, chat_messages=c.get("messages") or [])
                    convs[c.get("uuid") or id(c)] = c
    if not convs:
        if manifest:
            names = ", ".join(f.get("filename", "?") for f in manifest["data_files"])
            sys.exit("This is the export's list of download links, not the data. The links only work when you're signed in, "
                     f"so download the files yourself ({names}) and attach them; the conversations zip is the one that matters.")
        sys.exit("No conversations found. Pass the export .zip (or all of its parts) or its conversations.json.")
    return list(convs.values()), list(projects.values())


def message_text(m):
    """Visible text of a message. Prefers content blocks, falls back to `text`."""
    parts = []
    for b in m.get("content") or []:
        if isinstance(b, dict) and b.get("type") == "text" and b.get("text"):
            parts.append(b["text"])
    if not parts and isinstance(m.get("text"), str):
        parts.append(m["text"])
    return "\n".join(parts)


def message_tools(m):
    names = []
    for b in m.get("content") or []:
        if isinstance(b, dict) and b.get("type") == "tool_use":
            names.append(b.get("name") or "tool")
    return names


# ------------------------------------------------------------------ main pass
def analyze(convs, projects, year, tz, digest_chars):
    by_hour = [0] * 24
    by_wd = [0] * 7
    heat = [[0] * 24 for _ in range(7)]
    by_month_chats = [0] * 12
    by_month_msgs = [0] * 12
    day_msgs = Counter()
    days = set()
    hab = Counter()
    langs = Counter()
    tools = Counter()
    first_words = []
    chats = []
    tot = Counter()
    sig = Signals(tz)

    for c in convs:
        msgs = c.get("chat_messages") or []
        start = parse_ts(c.get("created_at"))
        if start is None and msgs:
            start = parse_ts(msgs[0].get("created_at"))
        if start is None:
            continue
        if tz.local(start).year != year:
            continue
        human = [m for m in msgs if m.get("sender") == "human"]
        bot = [m for m in msgs if m.get("sender") == "assistant"]
        if not human:
            continue
        loc_start = tz.local(start)
        m_idx = loc_start.month - 1
        by_month_chats[m_idx] += 1
        title = (c.get("name") or "").strip()
        first = message_text(human[0])
        cats = sensitive_categories(title, first, *(message_text(m) for m in human[:4]))
        cw_user = cw_all = 0
        last_ts = start
        for m in msgs:
            ts = parse_ts(m.get("created_at")) or start
            last_ts = max(last_ts, ts)
            text = message_text(m)
            if m.get("sender") == "human":
                lt = tz.local(ts)
                by_hour[lt.hour] += 1
                by_wd[lt.weekday()] += 1
                heat[lt.weekday()][lt.hour] += 1
                by_month_msgs[lt.month - 1] += 1
                day_msgs[lt.date()] += 1
                days.add(lt.date())
                wc = word_count(text)
                cw_user += wc
                cw_all += wc
                sig.add_user(text, ts)
                tot["words_user"] += wc
                tot["messages_user"] += 1
                hab["thanks"] += len(THANKS.findall(text))
                hab["please"] += len(PLEASE.findall(text))
                hab["corrections"] += 1 if CORRECTION.search(text) else 0
                hab["why"] += 1 if WHY.search(text) else 0
                hab["sorry_user"] += len(SORRY.findall(text))
                hab["shorter"] += 1 if SHORTER.search(text) else 0
                hab["eli5"] += 1 if ELI5.search(text) else 0
                hab["swears"] += len(SWEAR.findall(text))
                hab["lols"] += len(LOL.findall(text))
                hab["em_dash_user"] += text.count("\u2014")
                hab["questions"] += text.count("?")
                hab["attachments"] += len(m.get("attachments") or []) + len(m.get("files") or [])
                if 0 <= lt.hour < 5:
                    hab["msgs_midnight_to_5"] += 1
            else:
                tot["messages_claude"] += 1
                wcc = word_count(text)
                tot["words_claude"] += wcc
                cw_all += wcc
                hab["em_dash_claude"] += text.count("\u2014")
                hab["absolutely_right"] += len(ABS_RIGHT.findall(text))
                hab["great_question"] += len(GREAT_Q.findall(text))
                for lang in FENCE.findall(text)[::2]:  # opening fences only
                    lang = norm_lang(lang)
                    tot["code_blocks"] += 1
                    if lang:
                        langs[lang] += 1
                for t in message_tools(m):
                    tools[t] += 1
        first_words.append(word_count(first))
        dur_min = max(0, int((last_ts - start).total_seconds() // 60))
        chats.append({"id": c.get("uuid"), "title": title, "start": loc_start, "month": m_idx,
                      "n_user": len(human), "n_total": len(human) + len(bot), "first": first,
                      "first_words": word_count(first), "words_user": cw_user, "minutes": dur_min,
                      "sensitive": cats, "words_all": cw_all})
        sig.add_chat(title, "\n".join(message_text(m) for m in human[:3]), m_idx, cats)

    if not chats:
        sys.exit(f"No chats found in {year}. Check --year.")

    n = len(chats)
    # first chat ever, from every year in the export ("playing since")
    ever = [parse_ts(c.get("created_at")) for c in convs]
    ever = [tz.local(e) for e in ever if e]
    since = min(ever).date().isoformat() if ever else None
    streak, s_start, s_end = longest_streak(days)
    chattiest = max(day_msgs.items(), key=lambda kv: kv[1])
    busiest_hour = max(range(24), key=lambda h: by_hour[h])
    busiest_wd = max(range(7), key=lambda d: by_wd[d])
    by_len = sorted(chats, key=lambda c: c["n_total"], reverse=True)
    longest = by_len[0]
    first_chat = min(chats, key=lambda c: c["start"])
    mu = tot["messages_user"] or 1
    weekend = sum(by_wd[5:]) / mu
    night = sum(by_hour[0:5]) / mu
    late = sum(by_hour[22:24]) / mu + night
    morning = sum(by_hour[5:11]) / mu
    one_shot = sum(1 for c in chats if c["n_user"] == 1)
    marathons = sum(1 for c in chats if c["n_total"] >= 40)
    sens_n = sum(1 for c in chats if c["sensitive"])
    artifacts = sum(v for k, v in tools.items() if k in ("artifacts", "create_file", "str_replace", "Artifact"))
    searches = sum(v for k, v in tools.items() if "search" in k.lower() or "fetch" in k.lower())
    active_months = [MONTHS[i] for i in range(12) if by_month_chats[i]]
    peak_month = max(range(12), key=lambda i: by_month_msgs[i])

    def safe_title(c):
        return None if c["sensitive"] else (c["title"] or None)

    stats = {
        "meta": {"source": "claude.ai export", "year": year, "tz": str(tz), "mode": "full",
                 "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "first_date": first_chat["start"].date().isoformat(),
                 "last_date": max(c["start"] for c in chats).date().isoformat(),
                 "active_months": active_months, "claude_since": since},
        "totals": {
            "conversations": n,
            "messages_user": tot["messages_user"],
            "messages_claude": tot["messages_claude"],
            "words_user": tot["words_user"],
            "words_claude": tot["words_claude"],
            "words_ratio_claude_per_user": round(tot["words_claude"] / max(1, tot["words_user"]), 1),
            "active_days": len(days),
            "avg_messages_per_chat": round(tot["messages_user"] / n, 1),
            "avg_first_message_words": round(sum(first_words) / n, 1),
            "one_shot_chats": one_shot,
            "marathon_chats": marathons,
            "code_blocks": tot["code_blocks"],
            "artifacts": artifacts,
            "web_searches": searches,
            "attachments": hab["attachments"],
            "projects": sum(1 for p in projects if not p.get("is_starter_project")),
            "novel_equivalents": round(tot["words_claude"] / 90000, 1),  # ~90k words per novel
        },
        "time": {
            "by_hour": by_hour, "by_weekday": by_wd, "heatmap": heat,
            "by_month_chats": by_month_chats, "by_month_messages": by_month_msgs,
            "busiest_hour": busiest_hour, "busiest_weekday": WEEKDAYS[busiest_wd],
            "peak_month": MONTHS[peak_month],
            "chattiest_day": {"date": chattiest[0].isoformat(), "messages": chattiest[1],
                              "weekday": WEEKDAYS[chattiest[0].weekday()]},
            "longest_streak": {"days": streak, "start": s_start.isoformat() if s_start else None,
                               "end": s_end.isoformat() if s_end else None},
            "share_night_0_5": round(night, 3), "share_late_22_5": round(late, 3),
            "share_morning_5_11": round(morning, 3), "share_weekend": round(weekend, 3),
        },
        "highlights": {
            "longest_chat": {"messages": longest["n_total"], "date": longest["start"].date().isoformat(),
                             "minutes": longest["minutes"], "words": longest["words_all"], "title": safe_title(longest)},
            "first_chat": {"date": first_chat["start"].date().isoformat(), "title": safe_title(first_chat)},
        },
        "habits": {
            "thanks": hab["thanks"], "please": hab["please"], "corrections": hab["corrections"],
            "why_questions": hab["why"], "sorry_from_user": hab["sorry_user"],
            "asked_for_shorter": hab["shorter"], "eli5": hab["eli5"], "swears": hab["swears"],
            "lols": hab["lols"], "question_marks": hab["questions"],
            "em_dash_user": hab["em_dash_user"], "em_dash_claude": hab["em_dash_claude"],
            "claude_absolutely_right": hab["absolutely_right"], "claude_great_question": hab["great_question"],
            "messages_midnight_to_5": hab["msgs_midnight_to_5"],
            "thanks_per_100_msgs": round(100 * hab["thanks"] / mu, 1),
            "corrections_per_100_msgs": round(100 * hab["corrections"] / mu, 1),
        },
        "code_languages": dict(langs.most_common(10)),
        "tools_used": dict(tools.most_common(10)),
        "privacy": {"sensitive_chats_hidden_from_creative": sens_n},
    }
    stats["universal"] = sig.result(stats["habits"])
    digest = build_digest(chats, digest_chars, stats)
    private = {c["id"]: c["title"] for c in chats if c["id"]}
    return stats, digest, private


def build_digest(chats, budget, stats):
    """One line per chat, grouped by month, within a character budget.

    Sensitive chats appear only as a count. If everything doesn't fit, the
    longest chats in each month are kept first, then a random sample, so
    every month stays represented.
    """
    safe = [c for c in chats if not c["sensitive"]]
    snippet = 220
    def line(c, sn):
        t = scrub(c["title"], 80) or "(untitled)"
        f = scrub(c["first"], sn)
        return f"- {c['start']:%m-%d %H:%M} · {c['n_total']} msgs · {t} — {f}"

    while True:
        total = sum(len(line(c, snippet)) + 1 for c in safe)
        if total <= budget or snippet <= 60:
            break
        snippet -= 20
    keep = set(id(c) for c in safe)
    if sum(len(line(c, snippet)) + 1 for c in safe) > budget:
        per_month = defaultdict(list)
        for c in safe:
            per_month[c["month"]].append(c)
        avg = max(1, sum(len(line(c, snippet)) + 1 for c in safe) // len(safe))
        cap = max(5, budget // avg)
        quota = max(3, cap // max(1, len(per_month)))
        keep = set()
        rnd = random.Random(42)
        for m, lst in per_month.items():
            lst = sorted(lst, key=lambda c: c["n_total"], reverse=True)
            top = lst[: quota // 2]
            rest = lst[quota // 2:]
            rnd.shuffle(rest)
            for c in top + rest[: quota - len(top)]:
                keep.add(id(c))
    out = [f"# Chat digest {stats['meta']['year']} ({len(chats)} chats; times in {stats['meta']['tz']})",
           "Format: date time · total messages · title — opening message (scrubbed).",
           f"Chats hidden as possibly sensitive: {sum(1 for c in chats if c['sensitive'])} "
           "(never write about these).", ""]
    shown = 0
    for m in range(12):
        lst = sorted((c for c in safe if c["month"] == m and id(c) in keep), key=lambda c: c["start"])
        total_m = sum(1 for c in chats if c["month"] == m)
        if not total_m:
            continue
        out.append(f"## {MONTHS[m]} — {total_m} chats" + (f" (showing {len(lst)})" if len(lst) < total_m else ""))
        out += [line(c, snippet) for c in lst]
        shown += len(lst)
        out.append("")
    out.append(f"_Shown {shown} of {len(chats)} chats._")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--year", type=int, default=datetime.now().year)
    ap.add_argument("--tz", default="UTC", help="IANA time zone, e.g. America/Los_Angeles")
    ap.add_argument("--tz-change", action="append", default=[], metavar="YYYY-MM-DD=ZONE",
                    help="the person moved on this date; repeatable")
    ap.add_argument("--digest-chars", type=int, default=90000,
                    help="digest size budget (~4 chars per token). Lower it on the Free plan.")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    convs, projects = load_export(a.inputs)
    stats, digest, private = analyze(convs, projects, a.year, TZSchedule(a.tz, a.tz_change), a.digest_chars)
    with open(os.path.join(a.out, "stats.json"), "w") as f:
        json.dump(stats, f, indent=1)
    with open(os.path.join(a.out, "digest.md"), "w") as f:
        f.write(digest)
    with open(os.path.join(a.out, "private.json"), "w") as f:
        json.dump(private, f)
    t = stats["totals"]
    print(f"OK {t['conversations']} chats · {t['messages_user']} messages from you · "
          f"{t['active_days']} active days · digest {len(digest):,} chars · "
          f"{stats['privacy']['sensitive_chats_hidden_from_creative']} sensitive chats hidden")


if __name__ == "__main__":
    main()
