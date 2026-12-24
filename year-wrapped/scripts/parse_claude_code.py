#!/usr/bin/env python3
"""Turn Claude Code session logs into coding stats plus a small scrubbed digest.

Usage:
  python3 parse_claude_code.py [SOURCE ...] --out DIR [--year 2026] [--tz ZONE]
                               [--exclude NAME ...] [--list]

SOURCE is a Claude Code projects folder (default ~/.claude/projects) or a .zip
of it. One folder holds every project on that computer; pass several sources
to merge computers.

--list prints the projects found (name, sessions, dates) and exits, so the
person can choose which to leave out with --exclude.

Writes DIR/code_stats.json and DIR/code_digest.md. Raw logs hold full tool
output (file contents, terminal output, sometimes secrets); none of it is
copied. Only counts, file extensions and short scrubbed prompts leave this
script.
"""
import argparse, io, json, os, re, sys, zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wrapped_common import (parse_ts, TZSchedule, longest_streak, scrub, sensitive_categories, EXT_LANGS)

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
EDIT_TOOLS = {"Edit", "MultiEdit", "Write", "NotebookEdit", "str_replace_based_edit_tool"}
INTERRUPT = "[Request interrupted by user"


def iter_sessions(sources):
    """Yield (project_folder, session_name, lines_iterable)."""
    for src in sources:
        src = os.path.expanduser(src)
        if src.lower().endswith(".zip"):
            with zipfile.ZipFile(src) as z:
                for n in z.namelist():
                    if n.endswith(".jsonl"):
                        parts = n.strip("/").split("/")
                        proj = parts[-2] if len(parts) >= 2 else "project"
                        with z.open(n) as f:
                            yield proj, parts[-1], io.TextIOWrapper(f, encoding="utf-8", errors="replace")
        elif os.path.isdir(src):
            for root, _, files in os.walk(src):
                for fn in files:
                    if fn.endswith(".jsonl"):
                        proj = os.path.basename(root)
                        with open(os.path.join(root, fn), encoding="utf-8", errors="replace") as f:
                            yield proj, fn, f


def prompt_text(msg):
    """The person's typed prompt, or None for tool results and injected text."""
    c = msg.get("content")
    if isinstance(c, str):
        text = c
    elif isinstance(c, list):
        texts = [b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text"]
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
            return None
        text = "\n".join(texts)
    else:
        return None
    t = text.strip()
    if not t or t.startswith("<command-") or t.startswith("<local-command") or t.startswith("Caveat:") \
            or t.startswith("<system-reminder"):
        return None
    return t


def project_name(folder, cwds):
    if cwds:
        path = cwds.most_common(1)[0][0].rstrip("/\\")
        base = re.split(r"[\\/]", path)[-1]
        if base:
            return base
    return folder.strip("-").split("-")[-1] or folder


def collect(sources, year, tz):
    projects = defaultdict(lambda: {"sessions": set(), "cwds": Counter(), "prompts": [], "first": None,
                                    "last": None, "tools": 0})
    sess = {}
    for folder, sname, lines in iter_sessions(sources):
        key = (folder, sname)
        s = sess.setdefault(key, {"folder": folder, "start": None, "end": None, "prompts": 0})
        for line in lines:
            try:
                e = json.loads(line)
            except Exception:
                continue
            ts = parse_ts(e.get("timestamp"))
            if ts is None:
                continue
            if tz.local(ts).year != year:
                continue
            p = projects[folder]
            if e.get("cwd"):
                p["cwds"][e["cwd"]] += 1
            s["start"] = ts if s["start"] is None else min(s["start"], ts)
            s["end"] = ts if s["end"] is None else max(s["end"], ts)
            p["first"] = ts if p["first"] is None else min(p["first"], ts)
            p["last"] = ts if p["last"] is None else max(p["last"], ts)
            p["sessions"].add(sname)
            e["_ts"] = ts
            e["_folder"] = folder
            e["_session"] = key
            yield e, p, s
    collect.projects = projects
    collect.sessions = sess


def analyze(sources, year, tz, exclude):
    by_hour = [0] * 24
    heat = [[0] * 24 for _ in range(7)]
    by_month = [0] * 12
    days = set()
    tools, models, langs, bash_cmds = Counter(), Counter(), Counter(), Counter()
    files_edited = set()
    tok = Counter()
    n_prompts = interrupts = git_commits = 0
    excl = [x.lower() for x in exclude]

    events = list(collect(sources, year, tz))
    projects = collect.projects
    names = {f: project_name(f, d["cwds"]) for f, d in projects.items()}
    skip = {f for f, nm in names.items() if any(x in nm.lower() or x in f.lower() for x in excl)}

    for e, p, s in events:
        if e["_folder"] in skip:
            continue
        msg = e.get("message") or {}
        lt = tz.local(e["_ts"])
        if e.get("type") == "user" and not e.get("isMeta"):
            c = msg.get("content")
            if isinstance(c, list):
                for b in c:
                    if isinstance(b, dict) and b.get("type") == "text" and INTERRUPT in (b.get("text") or ""):
                        interrupts += 1
            elif isinstance(c, str) and INTERRUPT in c:
                interrupts += 1
            t = prompt_text(msg)
            if t and INTERRUPT not in t:
                n_prompts += 1
                s["prompts"] += 1
                by_hour[lt.hour] += 1
                heat[lt.weekday()][lt.hour] += 1
                by_month[lt.month - 1] += 1
                days.add(lt.date())
                p["prompts"].append((lt, t))
        elif e.get("type") == "assistant":
            if msg.get("model") and not str(msg["model"]).startswith("<"):
                models[msg["model"]] += 1
            u = msg.get("usage") or {}
            for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"):
                if isinstance(u.get(k), int):
                    tok[k] += u[k]
            for b in msg.get("content") or []:
                if not isinstance(b, dict) or b.get("type") != "tool_use":
                    continue
                name = b.get("name") or "tool"
                tools[name] += 1
                p["tools"] += 1
                inp = b.get("input") or {}
                fp = inp.get("file_path") or inp.get("notebook_path") or inp.get("path")
                if isinstance(fp, str) and "." in os.path.basename(fp):
                    ext = os.path.basename(fp).rsplit(".", 1)[-1].lower()
                    lang = EXT_LANGS.get(ext)
                    if lang and name in EDIT_TOOLS:
                        langs[lang] += 1
                        files_edited.add(fp)
                if name == "Bash" and isinstance(inp.get("command"), str):
                    cmd = inp["command"].strip()
                    first = re.split(r"\s+", cmd)[0] if cmd else ""
                    first = os.path.basename(first)
                    if first and re.match(r"^[A-Za-z0-9_.\-]+$", first) and "=" not in first:
                        bash_cmds[first] += 1
                    git_commits += len(re.findall(r"\bgit\s+commit\b", cmd))

    if not n_prompts:
        sys.exit(f"No Claude Code prompts found for {year}.")

    kept = {f: d for f, d in projects.items() if f not in skip and d["sessions"]}
    sessions = [s for k, s in collect.sessions.items() if s["folder"] in kept and s["start"] and s["prompts"]]
    longest = max(sessions, key=lambda s: (s["end"] - s["start"]).total_seconds())
    streak, a, b = longest_streak(days)
    ranked = sorted(kept.items(), key=lambda kv: len(kv[1]["sessions"]), reverse=True)
    mu = max(1, n_prompts)
    first_date = min(d["first"] for d in kept.values())
    span_days = (max(d["last"] for d in kept.values()) - first_date).days + 1

    stats = {
        "meta": {"source": "Claude Code logs", "year": year, "tz": str(tz),
                 "first_date": tz.local(first_date).date().isoformat(), "span_days": span_days,
                 "likely_partial": span_days < 60,
                 "note": "Claude Code deletes logs after 30 days unless cleanupPeriodDays is raised."},
        "totals": {"projects": len(kept), "sessions": len(sessions), "prompts": n_prompts,
                   "tool_calls": sum(tools.values()), "files_edited": len(files_edited),
                   "interrupts": interrupts, "git_commits": git_commits, "active_days": len(days),
                   "tokens": dict(tok), "tokens_total": sum(tok.values())},
        "time": {"by_hour": by_hour, "heatmap": heat, "by_month_prompts": by_month,
                 "busiest_hour": max(range(24), key=lambda h: by_hour[h]),
                 "share_late_22_5": round((sum(by_hour[22:]) + sum(by_hour[:5])) / mu, 3),
                 "longest_streak_days": streak,
                 "longest_session_minutes": int((longest["end"] - longest["start"]).total_seconds() // 60)},
        "tools": dict(tools.most_common(12)),
        "languages": dict(langs.most_common(8)),
        "models": dict(models.most_common(5)),
        "top_commands": dict(bash_cmds.most_common(8)),
        # names are private by default; cards show "Project #1" unless the person opts in
        "projects_ranked": [{"rank": i + 1, "name": names[f], "sessions": len(d["sessions"]),
                             "prompts": len(d["prompts"]), "tool_calls": d["tools"]}
                            for i, (f, d) in enumerate(ranked)],
        "excluded_projects": len(skip),
    }

    lines = [f"# Claude Code digest {year} ({len(kept)} projects, {n_prompts} prompts)",
             "Project names are private: refer to them as Project #N on anything shareable.", ""]
    for i, (f, d) in enumerate(ranked):
        lines.append(f"## Project #{i + 1}: {names[f]} — {len(d['sessions'])} sessions, {len(d['prompts'])} prompts")
        ps = sorted(d["prompts"], key=lambda x: x[0])
        step = max(1, len(ps) // 12)
        for lt, t in ps[::step][:12]:
            if sensitive_categories(t):
                continue
            lines.append(f"- {lt:%m-%d %H:%M} {scrub(t, 160)}")
        lines.append("")
    return stats, "\n".join(lines), names, skip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sources", nargs="*", default=["~/.claude/projects"])
    ap.add_argument("--out", default=".")
    ap.add_argument("--year", type=int, default=datetime.now().year)
    ap.add_argument("--tz", default="UTC")
    ap.add_argument("--tz-change", action="append", default=[])
    ap.add_argument("--exclude", action="append", default=[], help="project name (or part of it) to leave out")
    ap.add_argument("--list", action="store_true", help="list projects and exit")
    a = ap.parse_args()
    tz = TZSchedule(a.tz, a.tz_change)
    if a.list:
        list(collect(a.sources, a.year, tz))
        rows = sorted(collect.projects.items(), key=lambda kv: len(kv[1]["sessions"]), reverse=True)
        if not rows:
            sys.exit("No Claude Code sessions found.")
        for f, d in rows:
            if d["sessions"]:
                print(f"{project_name(f, d['cwds'])}\t{len(d['sessions'])} sessions\t"
                      f"{tz.local(d['first']):%Y-%m-%d} → {tz.local(d['last']):%Y-%m-%d}")
        return
    os.makedirs(a.out, exist_ok=True)
    stats, digest, names, skip = analyze(a.sources, a.year, tz, a.exclude)
    with open(os.path.join(a.out, "code_stats.json"), "w") as f:
        json.dump(stats, f, indent=1)
    with open(os.path.join(a.out, "code_digest.md"), "w") as f:
        f.write(digest)
    t = stats["totals"]
    print(f"OK {t['projects']} projects · {t['sessions']} sessions · {t['prompts']} prompts · "
          f"{t['tool_calls']} tool calls · history spans {stats['meta']['span_days']} days"
          + (" (likely partial)" if stats["meta"]["likely_partial"] else "")
          + (f" · {len(skip)} excluded" if skip else ""))


if __name__ == "__main__":
    main()
