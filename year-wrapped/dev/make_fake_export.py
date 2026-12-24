"""Generate a realistic fake claude.ai export zip and Claude Code logs for testing.

Mirrors the claude.ai export layout: a zip holding conversations.json,
projects.json and users.json. Messages carry both `text` and `content`
blocks (text, tool_use, tool_result, thinking) like real exports.
"""
import json, random, uuid, zipfile, os, sys
from datetime import datetime, timedelta, timezone

random.seed(7)
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/testdata"
os.makedirs(OUT, exist_ok=True)

THEMES = {
    "agents": (["Build an RL policy for the battle-bot", "PPO reward shaping for bot steering",
                "Debug Gymnasium env reset bug", "Sim-to-real gap for combat robot"],
               "I'm training a PPO policy for our battle-bot. The reward keeps exploding after 200k steps. Here's my reward function:\n```python\ndef reward(s):\n    return s.speed * 2 - s.collisions\n```"),
    "llm_security": (["Prompt injection eval harness", "Jailbreak taxonomy for paper", "LLM-as-judge rubric for care pillar",
                      "Red teaming plan for agent tools"],
                     "Help me design an eval harness that measures prompt injection success rates across 5 models. I need it reproducible."),
    "coursework": (["CSCI 570 DP problem", "Explain B+ tree splits", "DBMS normalization homework", "Graph algorithms midterm prep"],
                   "Can you explain why the recurrence OPT(i,w) = max(OPT(i-1,w), v_i + OPT(i-1,w-w_i)) works? walk me through it"),
    "career": (["Tailor resume for FLS Lab", "Cold email to Prof about RA", "Grader application answers", "Internship cover letter"],
               "Rewrite this cold email to a professor so it's shorter and sounds less desperate. I'm asking about RA positions paid or unpaid."),
    "game_dev": (["WW1 strategy game architecture", "Hibernation schedule for matches", "Python oracle for spec 001", "Unit pathfinding on province graph"],
                 "I'm building a non pay to win WW1 grand strategy game. Design the server tick system so matches can hibernate 12h a day."),
    "newsletter": (["AI India newsletter pipeline", "WhatsApp to Telegram bridge with Baileys", "JobSpy scraper for AI jobs", "Newsletter edition draft"],
                   "Write the startup spotlight section for this week's AI India newsletter. Keep it punchy."),
    "life_admin": (["Emirates baggage allowance", "Samsung warranty claim email", "Fix MSI laptop battery", "LA to Mumbai via Dubai layover"],
                   "how much checked baggage do I get on Emirates economy LAX to BOM via DXB"),
    "writing": (["Cyberpunk novel outline", "Royal Road serial chapter 1", "Make prose sound less AI", "Vlog script for intro video"],
                "Outline a cyberpunk novel about orphaned sibling contract workers. The prose must not sound AI-generated."),
    "indie": (["AgentUndo architecture on macOS", "FSEvents snapshot design", "Freemium pricing for dev tools", "Landing page copy for AgentUndo"],
              "Design the snapshot engine for a Mac app that lets you undo what an AI coding agent did. APFS clones or git?"),
    "kaggle": (["Santa 2026 Elf Calculator literature", "Shortest arithmetic program search", "Beam search for program synthesis"],
               "Do a literature survey on shortest program synthesis for arithmetic expressions before I start the Santa competition"),
}
WEIGHTS = {"agents": 12, "llm_security": 14, "coursework": 16, "career": 10, "game_dev": 9, "newsletter": 9,
           "life_admin": 8, "writing": 7, "indie": 8, "kaggle": 4}
MONTH_BIAS = {  # theme -> months with extra weight
    "career": [8, 9, 10, 11], "game_dev": [10, 11], "indie": [12], "kaggle": [11, 12], "life_admin": [7, 8, 12],
    "coursework": [9, 10, 11, 12], "writing": [11], "agents": [9, 10, 11],
}
SENSITIVE = [("Feeling anxious before exams", "I've been really stressed and not sleeping well before midterms, any advice?"),
             ("Budget for first semester", "My savings are getting low, help me budget rent and food in LA")]
REPLIES = ["Good question — let's break it down step by step.", "You're absolutely right, I made an error there.",
           "Here's a cleaner version:", "Great idea. A few thoughts:", "Let me think about the tradeoffs here."]
FOLLOWUPS = ["thanks!", "that's wrong, try again", "can you make it shorter", "why?", "ok now add tests",
             "perfect thank you", "hmm that didn't work", "explain like I'm 5", "go deeper on point 2", "yes do it"]

def ts(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

def pick_time(month):
    day = random.randint(1, 28)
    # user lives in UTC+5:30 then UTC-8: bias late-night local
    hour_local = random.choices(range(24), weights=[6, 5, 4, 2, 1, 1, 1, 1, 2, 3, 4, 5, 5, 5, 5, 6, 6, 6, 7, 8, 9, 10, 9, 8])[0]
    offset = 5.5 if month < 8 else -8
    dt = datetime(2026, month, day, hour_local, random.randint(0, 59), tzinfo=timezone.utc) - timedelta(hours=offset)
    return dt

convs = []
for _ in range(420):
    month = random.choices(range(1, 13), weights=[4, 4, 5, 5, 5, 6, 6, 9, 12, 13, 14, 10])[0]
    w = {t: WEIGHTS[t] * (3 if month in MONTH_BIAS.get(t, []) else 1) for t in THEMES}
    theme = random.choices(list(w), weights=list(w.values()))[0]
    titles, opener = THEMES[theme]
    start = pick_time(month)
    n_turns = random.choices([1, 2, 3, 5, 8, 14, 30, 60], weights=[18, 20, 18, 16, 12, 8, 5, 1])[0]
    msgs, t = [], start
    for i in range(n_turns):
        h = opener if i == 0 else random.choice(FOLLOWUPS)
        if random.random() < 0.08 and i > 0:
            h += " api key is sk-ant-api03-ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789abcd"
        msgs.append({"uuid": str(uuid.uuid4()), "text": h, "content": [{"type": "text", "text": h, "start_timestamp": ts(t), "stop_timestamp": ts(t), "citations": []}],
                     "sender": "human", "created_at": ts(t), "updated_at": ts(t),
                     "attachments": ([{"file_name": "notes.pdf", "file_size": 20000, "file_type": "pdf", "extracted_content": "..."}] if random.random() < 0.05 else []),
                     "files": []})
        t += timedelta(seconds=random.randint(10, 90))
        body = random.choice(REPLIES) + " " + ("Some explanation — with details. " * random.randint(3, 40))
        content = []
        if random.random() < 0.15:
            content.append({"type": "thinking", "thinking": "Let me consider...", "start_timestamp": ts(t), "stop_timestamp": ts(t)})
        if random.random() < 0.12:
            content.append({"type": "tool_use", "name": "web_search", "input": {"query": "x"}, "start_timestamp": ts(t), "stop_timestamp": ts(t)})
            content.append({"type": "tool_result", "name": "web_search", "content": [{"type": "text", "text": "results"}], "is_error": False})
        if theme in ("game_dev", "indie", "agents") and random.random() < 0.3:
            content.append({"type": "tool_use", "name": "artifacts", "input": {"id": "a", "type": "application/vnd.ant.code", "command": "create"}})
            body += "\n```python\nprint('hi')\n```\n"
        if theme in ("indie",) and random.random() < 0.3:
            body += "\n```swift\nlet x = 1\n```\n"
        content.append({"type": "text", "text": body, "start_timestamp": ts(t), "stop_timestamp": ts(t), "citations": []})
        msgs.append({"uuid": str(uuid.uuid4()), "text": body, "content": content, "sender": "assistant",
                     "created_at": ts(t), "updated_at": ts(t), "attachments": [], "files": []})
        t += timedelta(minutes=random.randint(1, 25))
    convs.append({"uuid": str(uuid.uuid4()), "name": random.choice(titles), "summary": "", "created_at": ts(start),
                  "updated_at": ts(t), "account": {"uuid": "acc-1"}, "chat_messages": msgs})
for title, text in SENSITIVE:
    st = pick_time(10)
    convs.append({"uuid": str(uuid.uuid4()), "name": title, "summary": "", "created_at": ts(st), "updated_at": ts(st),
                  "account": {"uuid": "acc-1"}, "chat_messages": [
                      {"uuid": str(uuid.uuid4()), "text": text, "content": [{"type": "text", "text": text}], "sender": "human", "created_at": ts(st), "updated_at": ts(st), "attachments": [], "files": []},
                      {"uuid": str(uuid.uuid4()), "text": "That sounds hard.", "content": [{"type": "text", "text": "That sounds hard."}], "sender": "assistant", "created_at": ts(st), "updated_at": ts(st), "attachments": [], "files": []}]})
# a 2025 conversation that must be filtered out
old = pick_time(3).replace(year=2025)
convs.append({"uuid": str(uuid.uuid4()), "name": "Old 2025 chat", "created_at": ts(old), "updated_at": ts(old), "account": {"uuid": "acc-1"},
              "chat_messages": [{"uuid": "o1", "text": "hello 2025", "sender": "human", "created_at": ts(old), "content": []}]})
# an empty conversation
convs.append({"uuid": str(uuid.uuid4()), "name": "", "created_at": ts(pick_time(5)), "updated_at": ts(pick_time(5)), "chat_messages": []})
random.shuffle(convs)

projects = [{"uuid": str(uuid.uuid4()), "name": n, "description": "", "is_private": True, "is_starter_project": False,
             "created_at": ts(pick_time(m)), "updated_at": ts(pick_time(m)), "docs": [{"uuid": "d", "filename": "a.md", "content": "x"}]}
            for n, m in [("DBMS", 9), ("Internship Application", 10), ("Game Playing Agents", 10), ("Agent Trust", 11),
                         ("How to use Claude", 1)]]
projects[-1]["is_starter_project"] = True
users = [{"uuid": "acc-1", "full_name": "Test User", "email_address": "test@example.com", "verified_phone_number": None}]

zpath = os.path.join(OUT, "data-2026-12-18-fake.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("conversations.json", json.dumps(convs))
    z.writestr("projects.json", json.dumps(projects))
    z.writestr("users.json", json.dumps(users))
print("wrote", zpath, len(convs), "conversations")

# ---- Claude Code logs ----
cc = os.path.join(OUT, "claude_projects")
for proj, n_sess, langs in [("-Users-test-code-agentundo", 18, ["swift", "py"]), ("-Users-test-code-ww1-game", 25, ["ts", "py"]),
                            ("-Users-test-code-llm-care-eval", 9, ["py"]), ("-Users-test-code-client-secret-repo", 4, ["go"])]:
    os.makedirs(os.path.join(cc, proj), exist_ok=True)
    for s in range(n_sess):
        sid = str(uuid.uuid4())
        t = pick_time(random.choice([11, 12]))
        lines = []
        cwd = "/" + proj.strip("-").replace("-", "/", 3)
        for k in range(random.randint(3, 25)):
            lines.append({"type": "user", "sessionId": sid, "cwd": cwd, "timestamp": ts(t), "uuid": str(uuid.uuid4()),
                          "message": {"role": "user", "content": random.choice(["fix the failing test", "refactor the snapshot store", "add a CLI flag",
                                                                               "why is this slow", "export OPENAI_API_KEY=sk-proj-abcdefghijklmnopqrstuvwxyz1234 then run"])}})
            t += timedelta(seconds=30)
            tool = random.choice(["Read", "Edit", "Bash", "Write", "Grep", "Glob"])
            fp = f"{cwd}/src/main.{random.choice(langs)}"
            lines.append({"type": "assistant", "sessionId": sid, "cwd": cwd, "timestamp": ts(t), "uuid": str(uuid.uuid4()),
                          "message": {"role": "assistant", "model": random.choice(["claude-opus-5-5", "claude-sonnet-5-5"]),
                                      "content": [{"type": "text", "text": "On it."},
                                                  {"type": "tool_use", "id": "t", "name": tool, "input": {"file_path": fp, "command": "pytest -q"}}],
                                      "usage": {"input_tokens": random.randint(1000, 30000), "output_tokens": random.randint(100, 4000),
                                                "cache_read_input_tokens": random.randint(0, 100000)}}})
            lines.append({"type": "user", "sessionId": sid, "timestamp": ts(t), "uuid": str(uuid.uuid4()),
                          "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t", "content": "DB_PASSWORD=hunter2 secret output"}]}})
            t += timedelta(minutes=random.randint(1, 6))
        with open(os.path.join(cc, proj, sid + ".jsonl"), "w") as f:
            for l in lines:
                f.write(json.dumps(l) + "\n")
print("wrote claude code logs to", cc)
