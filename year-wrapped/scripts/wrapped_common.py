"""Shared helpers: time zones, streaks, secret scrubbing and sensitive-topic flags."""
import re
from datetime import datetime, timezone, date, timedelta

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None


def parse_ts(s):
    """Parse an ISO timestamp from an export into an aware UTC datetime (or None)."""
    if not s or not isinstance(s, str):
        return None
    s = s.strip().replace("Z", "+00:00")
    # trim sub-second precision beyond 6 digits, which fromisoformat rejects on older Pythons
    m = re.match(r"^(.*T\d\d:\d\d:\d\d)(\.\d+)?(.*)$", s)
    if m:
        frac = (m.group(2) or "")[:7]
        s = m.group(1) + frac + m.group(3)
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def get_tz(name):
    if not name or name.upper() == "UTC" or ZoneInfo is None:
        return timezone.utc
    try:
        return ZoneInfo(name)
    except Exception:
        return timezone.utc


def longest_streak(days):
    """days: iterable of date objects. Returns (length, start, end)."""
    ds = sorted(set(days))
    if not ds:
        return 0, None, None
    best = (1, ds[0], ds[0])
    run_start, prev, run = ds[0], ds[0], 1
    for d in ds[1:]:
        if d - prev == timedelta(days=1):
            run += 1
        else:
            run, run_start = 1, d
        if run > best[0]:
            best = (run, run_start, d)
        prev = d
    return best


# ---------------------------------------------------------------- scrubbing
SECRET_PATTERNS = [
    re.compile(r"sk-(?:ant|proj|live|test)?[-_]?[A-Za-z0-9_\-]{16,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"xox[abposr]-[A-Za-z0-9-]{10,}"),
    re.compile(r"AIza[0-9A-Za-z_\-]{30,}"),
    re.compile(r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{5,}"),  # JWT
    re.compile(r"(?i)\b([A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|PASSWD|PWD)[A-Z0-9_]*)\s*[=:]\s*\S+"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<!\d)(?:\+?\d[\s-]?){9,14}\d(?!\d)")
LONG_BLOB = re.compile(r"[A-Za-z0-9+/=_\-]{40,}")
URL = re.compile(r"https?://\S+")


def scrub(text, max_len=None):
    """Remove secrets, contact details, URLs and long blobs; collapse whitespace."""
    if not text:
        return ""
    t = text
    for p in SECRET_PATTERNS:
        t = p.sub("[secret]", t)
    t = EMAIL.sub("[email]", t)
    t = URL.sub("[link]", t)
    t = PHONE.sub("[number]", t)
    t = LONG_BLOB.sub("[blob]", t)
    t = re.sub(r"```.*?```", " [code] ", t, flags=re.S)
    t = re.sub(r"\s+", " ", t).strip()
    if max_len and len(t) > max_len:
        t = t[: max_len - 1].rstrip() + "…"
    return t


# ------------------------------------------------------- sensitive topics
# Deliberately broad: a false positive only hides a chat from the creative
# pass; a false negative could put something private on a share card.
SENSITIVE_TERMS = {
    "health": r"\b(anxious|anxiety|depress\w*|therap\w*|panic|diagnos\w*|symptom\w*|medication|meds|doctor|hospital|"
              r"sick|illness|cancer|pregnan\w*|adhd|autis\w*|insomnia|not sleeping|mental health|self[- ]harm|"
              r"suicid\w*|eating disorder|weight loss|calorie\w*|rehab|addict\w*|grief|griev\w*|funeral|passed away|died)\b",
    "money": r"\b(debt|loan|salary|savings|bank|credit score|bankrupt\w*|broke|can't afford|rent is|budget|tax(es)?|"
             r"invest(ing|ment|ments|or|ors|ed)?|crypto|stocks?)\b",
    "relationships": r"\b(breakup|broke up|divorce|girlfriend|boyfriend|my ex|dating|crush|cheat\w*|lonely|loneliness|"
                     r"husband|wife|partner left|marriage)\b",
    "legal": r"\b(lawyer|lawsuit|arrest\w*|police|court|visa|immigration|deport\w*|criminal|sued|custody)\b",
    "identity": r"\b(religio\w*|caste|sexual\w*|gay|lesbian|trans(gender)?|coming out|politic\w*|vote|election)\b",
    "distress": r"\b(stressed|overwhelmed|crying|hopeless|burn(ed|t)? ?out|hate my life|can't cope|scared|afraid)\b",
}
_SENS = {k: re.compile(v, re.I) for k, v in SENSITIVE_TERMS.items()}


def sensitive_categories(*texts):
    blob = " ".join(t for t in texts if t)
    return sorted(k for k, p in _SENS.items() if p.search(blob))


# ------------------------------------------------------------- code langs
FENCE = re.compile(r"```([A-Za-z0-9_+#.\-]*)")
LANG_ALIASES = {"py": "python", "python3": "python", "js": "javascript", "ts": "typescript", "tsx": "typescript",
                "jsx": "javascript", "sh": "bash", "shell": "bash", "zsh": "bash", "yml": "yaml", "c++": "cpp",
                "cc": "cpp", "golang": "go", "rs": "rust", "kt": "kotlin", "rb": "ruby", "md": "markdown",
                "ipynb": "python", "h": "c", "hpp": "cpp", "cs": "csharp", "m": "objective-c", "jl": "julia"}
EXT_LANGS = {"py": "python", "js": "javascript", "ts": "typescript", "tsx": "typescript", "jsx": "javascript",
             "swift": "swift", "go": "go", "rs": "rust", "java": "java", "kt": "kotlin", "c": "c", "h": "c",
             "cpp": "cpp", "cc": "cpp", "hpp": "cpp", "cs": "csharp", "rb": "ruby", "php": "php", "sh": "bash",
             "sql": "sql", "html": "html", "css": "css", "scss": "css", "md": "markdown", "json": "json",
             "yaml": "yaml", "yml": "yaml", "toml": "toml", "ipynb": "python", "r": "r", "jl": "julia",
             "lua": "lua", "dart": "dart", "vue": "vue", "svelte": "svelte", "m": "objective-c", "tex": "latex"}


def norm_lang(l):
    l = (l or "").strip().lower()
    return LANG_ALIASES.get(l, l)


def word_count(t):
    return len(re.findall(r"\b\w+\b", t or ""))


class TZSchedule:
    """A home time zone plus optional moves, e.g. Asia/Kolkata then America/Los_Angeles from 2026-08-10.

    Stats use the zone the person was living in on each day, so a move abroad
    doesn't turn their evenings into fake 4am sessions.
    """

    def __init__(self, base="UTC", changes=()):
        self.base = get_tz(base)
        self.base_name = base or "UTC"
        self.changes = []  # (utc datetime, tz, name)
        for ch in changes:
            d, _, name = ch.partition("=")
            start = parse_ts(d.strip() + "T00:00:00")
            if start and name.strip():
                self.changes.append((start, get_tz(name.strip()), name.strip()))
        self.changes.sort(key=lambda x: x[0])

    def zone_at(self, dt):
        z = self.base
        for start, tz, _ in self.changes:
            if dt >= start:
                z = tz
        return z

    def local(self, dt):
        return dt.astimezone(self.zone_at(dt))

    def __str__(self):
        if not self.changes:
            return self.base_name
        return self.base_name + "".join(f" → {n} (from {s:%Y-%m-%d})" for s, _, n in self.changes)
