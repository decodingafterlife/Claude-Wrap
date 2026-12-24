"""Signals that make a wrap readable by strangers: typing style, genres, bingo, time spent, word candidates.

Collected while parse_export.py reads the export. Only counts and short
single words leave this module; no message text is kept.
"""
import re
from collections import Counter, defaultdict

SLANG = re.compile(r"\b(lol|lmao|lmfao|bro|bruh|ngl|fr|tbh|idk|imo|imho|omg|pls|plz|u|ur|rn|wyd|smh|ikr|fyi|btw|gonna|wanna|gotta|ya|yall|y'all|vibe|lowkey|highkey|deadass|bet)\b", re.I)
FORMAL = re.compile(r"\b(kindly|regards|furthermore|moreover|therefore|hence|thus|whom|shall|herewith|appreciate it|much obliged|good (morning|afternoon|evening)|dear|sincerely)\b", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]")
PLEASE = re.compile(r"\b(please|pls|plz)\b", re.I)
DO_IT = re.compile(r"^\s*(write|make|create|draft|build|generate|give me|do|fix|rewrite|summari[sz]e|list)\b", re.I)

# Claude Bingo: things almost everyone does with an assistant. Detected per chat from its title and opening messages.
BINGO = [
    ("recipe", "Asked for a recipe", r"\b(recipe|cook|bake|baking|dinner|lunch|breakfast|meal prep)\b"),
    ("resume", "Polished a résumé", r"\b(resume|résumé|cv|cover letter|linkedin)\b"),
    ("trip", "Planned a trip", r"\b(trip|itinerary|flight|travel|vacation|layover|hotel|visa)\b"),
    ("gift", "Hunted for a gift idea", r"\b(gift|present for|birthday present)\b"),
    ("email", "Wrote a nervous email", r"\b(email to|cold email|professor|manager|boss|recruiter|reply to this email)\b"),
    ("eli5", "Asked for the 5-year-old version", r"\b(eli5|like i'?m (5|five)|simple terms|in simple words)\b"),
    ("translate", "Translated something", r"\b(translate|translation|in (spanish|hindi|french|german|japanese|marathi|tamil|chinese))\b"),
    ("poem", "Asked for a poem or story", r"\b(poem|story|haiku|lyrics|rap|limerick|short story)\b"),
    ("homework", "Got homework help", r"\b(homework|assignment|exam|midterm|quiz|problem set|pset|lecture)\b"),
    ("text", "Drafted a tricky text", r"\b(text (to|my)|message to|reply to|how do i respond|apolog\w*)\b"),
    ("sheet", "Wrestled a spreadsheet", r"\b(excel|spreadsheet|google sheets|csv|vlookup|pivot table|formula)\b"),
    ("error", "Pasted an error message", r"\b(error|traceback|exception|stack ?trace|segfault|undefined is not|failed to)\b"),
    ("recs", "Asked for a recommendation", r"\b(recommend|suggest)\w*\b.*\b(book|movie|show|anime|game|podcast|song|album)s?\b"),
    ("names", "Brainstormed names", r"\b(name ideas|names for|what should i name|brand name|project name)\b"),
    ("buy", "Compared things to buy", r"\b(which should i buy|best .{0,30} under|worth it|vs\.?|versus)\b"),
    ("curious", "Learned something just for fun", r"\b(how does|why do|why does|why is|fun fact|history of|what would happen if)\b"),
    ("interview", "Prepped for an interview", r"\b(interview|behavioral question|leetcode)\b"),
    ("build", "Built an app or tool", r"\b(app|website|web app|script|bot|extension|plugin|tool)\b"),
    ("workout", "Planned a workout", r"\b(workout|gym|exercise routine|training plan|run(ning)? plan)\b"),
    ("summary", "Asked for a summary", r"\b(summari[sz]e|summary|tl;?dr|key points)\b"),
]
# filled in from counters, not text
BINGO_SPECIAL = [("night", "Chatted after 2am"), ("wrong", "Told Claude it was wrong"), ("shorter", "Said “make it shorter”"),
                 ("thanks", "Said thank you")]
_BINGO = [(i, l, re.compile(p, re.I)) for i, l, p in BINGO]

# Genres: what a chat was about, in categories anyone recognises
GENRES = [
    ("Coding", r"\b(code|coding|bug|debug|python|javascript|typescript|swift|java|rust|golang|react|api|function|class|repo|git|deploy|docker|sql|script|compile|regex)\b"),
    ("AI & data", r"\b(llm|model|prompt|dataset|training|fine-?tun\w*|neural|machine learning|ml|rl|reinforcement|embedding|transformer|eval\w*|benchmark|ppo|agent)\b"),
    ("Study", r"\b(homework|exam|midterm|course|class|lecture|proof|theorem|recurrence|algorithm|textbook|quiz|study|explain)\b"),
    ("Research", r"\b(paper|research|literature|survey|citation|arxiv|journal|thesis|experiment|hypothesis)\b"),
    ("Writing", r"\b(write|rewrite|draft|essay|blog|post|novel|story|chapter|poem|newsletter|edit|proofread|caption|tone)\b"),
    ("Career", r"\b(resume|cv|cover letter|interview|job|internship|recruiter|linkedin|salary negotiation|professor|application)\b"),
    ("Life admin", r"\b(email|form|warranty|refund|appointment|apartment|lease|insurance|schedule|deadline|bill|errand|laptop|phone|battery)\b"),
    ("Travel", r"\b(trip|flight|travel|itinerary|hotel|visa|layover|baggage|airport|vacation|passport)\b"),
    ("Food & home", r"\b(recipe|cook|bake|meal|dinner|lunch|breakfast|grocery|clean|furniture|plant)\b"),
    ("Games & fun", r"\b(game|games|anime|movie|show|music|song|meme|joke|trivia|puzzle|kaggle|chess|minecraft)\b"),
    ("Big questions", r"\b(why|meaning|philosophy|universe|space|history|future|consciousness|ethics|what if)\b"),
]
_GENRES = [(g, re.compile(p, re.I)) for g, p in GENRES]

# words too common to be anyone's word of the year
STOP = set("""a about above after again against all also am an and any are aren't as at be because been before being below between both but
by can can't cannot could couldn't did didn't do does doesn't doing don't down during each few for from further get got had hadn't has
hasn't have haven't having he her here hers herself him himself his how i i'm if in into is isn't it it's its itself just let let's me
more most my myself no nor not now of off on once only or other ought our ours ourselves out over own same she should shouldn't so
some such than that that's the their theirs them themselves then there there's these they they're this those through to too under
until up very was wasn't we we're were weren't what what's when where which while who whom why will with won't would wouldn't you
you're your yours yourself yourselves like want need make made using used use also please thanks thank okay yeah yes sure really
think know going something anything everything thing things good better best still well even much many every way help write give
tell show explain create also time first next last one two three new could would should might need able want wants need needs try
trying lets let's here there look looks looking based work works working change changes add added adding keep make makes making
part give given gets getting take takes into onto than then them they them those these this that what when where which while with
without within same different doesn't does done doing etc i've i'd i'll it'll that'll you'll you've we've they've shall maybe
instead though although however actually basically just please kindly sorry hello hey hi""".split())
WORD = re.compile(r"[a-z][a-z'-]{3,20}")


class Signals:
    def __init__(self, tz):
        self.tz = tz
        self.c = Counter()
        self.user_ts = []
        self.doc_freq = Counter()
        self.bingo = Counter()
        self.genre = Counter()
        self.month_genre = defaultdict(Counter)

    def add_user(self, text, ts):
        c = self.c
        c["msgs"] += 1
        t = text.strip()
        if not t:
            return
        self.user_ts.append(ts)
        lt = ts.astimezone(self.tz.zone_at(ts)) if hasattr(self.tz, "zone_at") else ts
        if 2 <= lt.hour < 5:
            c["after_2am"] += 1
        # Typing style only counts what the person typed: long pastes, code and logs would skew it.
        nw = len(t.split())
        if nw > 120 or t.count("\n") > 6 or "```" in t or re.search(r"(Traceback|^\s*(def|class|import|function|const|SELECT)\b)", t, re.M):
            return
        c["typed"] += 1
        c["typed_words"] += nw
        c["em_dash"] += t.count("\u2014")
        c["slang"] += len(SLANG.findall(t))
        c["formal"] += len(FORMAL.findall(t))
        c["emoji"] += len(EMOJI.findall(t))
        c["please"] += len(PLEASE.findall(t))
        c["ellipsis"] += t.count("...") + t.count("\u2026")
        c["exclaim"] += t.count("!")
        c["double_space"] += 1 if re.search(r"[.!?]  [A-Z]", t) else 0
        c["lower_start"] += 1 if t[0].islower() else 0
        c["upper_start"] += 1 if t[0].isupper() else 0
        c["all_lower"] += 1 if t == t.lower() and any(ch.isalpha() for ch in t) else 0
        c["do_it"] += 1 if DO_IT.search(t) else 0

    def add_chat(self, title, opening, month, sensitive, code_chat_hour=None):
        if sensitive:
            return
        blob = f"{title}\n{opening}"
        for bid, _, rx in _BINGO:
            if rx.search(blob):
                self.bingo[bid] += 1
        hits = [(len(rx.findall(blob)), i, g) for i, (g, rx) in enumerate(_GENRES)]
        best = max(hits)
        g = best[2] if best[0] else "Big questions"
        self.genre[g] += 1
        self.month_genre[month][g] += 1
        words = set(w.strip("'-") for w in WORD.findall(blob.lower()))
        for w in words:
            if w not in STOP and not w.isdigit():
                self.doc_freq[w] += 1

    def session_minutes(self, gap_min=30):
        ts = sorted(self.user_ts)
        if not ts:
            return 0
        total, start, prev = 0.0, ts[0], ts[0]
        for t in ts[1:]:
            if (t - prev).total_seconds() > gap_min * 60:
                total += (prev - start).total_seconds() / 60 + 2
                start = t
            prev = t
        total += (prev - start).total_seconds() / 60 + 2
        return int(total)

    def result(self, habits):
        c, n = self.c, max(1, self.c["typed"])
        per100 = lambda k: round(100 * c[k] / n, 2)
        special = {"night": c["after_2am"], "wrong": habits.get("corrections", 0), "shorter": habits.get("asked_for_shorter", 0),
                   "thanks": habits.get("thanks", 0)}
        cells = [{"id": i, "label": l, "count": self.bingo.get(i, 0)} for i, l, _ in BINGO] + \
                [{"id": i, "label": l, "count": special[i]} for i, l in BINGO_SPECIAL]
        total = sum(self.genre.values()) or 1
        genres = [{"name": g, "share": round(v / total, 3), "chats": v} for g, v in self.genre.most_common()]
        months = {m: cnt.most_common(1)[0][0] for m, cnt in self.month_genre.items() if cnt}
        return {
            "typing": {"slang_per_100": per100("slang"), "formal_per_100": per100("formal"), "emoji_per_100": per100("emoji"),
                       "please_per_100": per100("please"), "ellipsis_per_100": per100("ellipsis"), "exclaim_per_100": per100("exclaim"),
                       "double_space_share": round(c["double_space"] / n, 3), "lowercase_start_share": round(c["lower_start"] / n, 3),
                       "all_lowercase_share": round(c["all_lower"] / n, 3), "do_it_share": round(c["do_it"] / n, 3),
                       "after_2am": c["after_2am"], "typed_messages": c["typed"], "typed_avg_words": round(c["typed_words"] / n, 1),
                       "em_dash_per_100": per100("em_dash")},
            "bingo": cells,
            "genres": genres,
            "top_genre_by_month": {str(m + 1): g for m, g in sorted(months.items())},
            "genre_halves": {g: [sum(self.month_genre[m][g] for m in range(6)), sum(self.month_genre[m][g] for m in range(6, 12))] for g in self.genre},
            "hours_estimate": round(self.session_minutes() / 60, 1),
            "word_candidates": [{"word": w, "chats": k} for w, k in self.doc_freq.most_common(40) if k >= 2][:30],
        }
