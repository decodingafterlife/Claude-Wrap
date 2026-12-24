# content.json

Everything the model writes for the story (the comments below are notes; write plain JSON). Every field is optional except `mode` and `year`: a slide whose field is missing is skipped. Text over the limit is trimmed by `build_story.py`, so write to fit.

```json
{
  "mode": "full",                       // "full" | "quick" | "code"
  "year": 2026,
  "name": "Priya",                      // first name for the cover; omit if unknown
  "intro_line": "...",                  // ≤140 chars. Cover subtitle: a playful one-line summary of the year

  "vibe_stats": [                       // QUICK MODE ONLY, 3–6 items, no precise counts
    {"label": "of chats were about ideas", "value": "~45%"},
    {"label": "peak time", "value": "late"}
  ],

  "one_liners": [                       // 3–5 quick observations Claude "says" in dialogue boxes, ≤110 chars each
    "You said thanks 434 times. That's more than most people say hello."
  ],

  "themes": [                           // 3–5 top topics of the year, ranked by how much of the year they took
    {"name": "Teaching a robot to fight", "blurb": "PPO, reward shaping and one exploding reward function.", "share": 0.28}
  ],                                    // name ≤48, like a chapter title; blurb ≤120; share = your estimate of the year's share (0–1)

  "months_title": "From Pune to LA",    // ≤40
  "months": [                           // 4–8 of the most interesting months, in order 
    {"month": "Sep", "line": "USC begins. DP recurrences everywhere."}
  ],                                    // month = 3-letter name; line ≤120

  "deep_dive": {"title": "The application marathon", "line": "..."},  // the longest chat: title = a name for it (≤60), line ≤200
  "rabbit_hole": "...",                 // ≤200. The topic they went deepest on

  "receipts_comment": "...",            // ≤140. A joke about one or two habit numbers, shown with the habit counts
  "code_line": "...",                   // ≤160. Only with Claude Code data. Refer to projects as "your top project", never by repo name unless the user allowed names

  "awards": [                           // 3–4 achievements, shown under "If 2026 gave out awards, you'd get:"
    {"title": "Most likely to start nine side projects", "reason": "..."}
  ],                                    // title ≤56; reason is the one-liner, ≤130; each tied to a real fact

  "archetype_blurb": "...",             // ≤240. Why this archetype fits them, specifically

  "pixel_art": {
    "title": "The year of building everything",   // ≤50
    "scene": "night_city",              // night_city | sunset | space | room | campus | meadow | dungeon | mountains
    "sprites": [                        // 3–6 objects, each one standing for a theme; the FIRST is the hero
      {"name": "robot", "label": "the battle-bot"},
      {"name": "laptop", "label": "AgentUndo"}
    ]
  },

  "roast_rap": {
    "title": "Lowercase Legend",        // ≤60
    "bpm": 80,                          // 74–92; slower sounds more natural
    "lines": ["...", "..."],            // 8 or 12 bars, ≤80 chars each; every 4th bar is a punchline
    "card_lines": ["...", "..."]        // the best 4 bars for the share card
  },

  "movie": {
    "title": "Reward Hacking",          // ≤40
    "tagline": "One grad student. Nine projects. Zero sleep.",  // ≤90
    "genre": "Sci-fi comedy",
    "rating": "Rated PG-13 for intense debugging",
    "critics": [{"quote": "I laughed, I cried, I retrained.", "source": "The Gradient Descent Gazette"}]  // 2, made-up outlets only
  },

  "prophecy": ["...", "...", "..."],    // exactly 3 sober, trend-based predictions from universal.json forecast, ≤140 each; see writing.md
  "letter": "..."                       // ≤380. A short, warm note from Claude. No sign-off needed
}
```

## Pixel art

Layout is automatic; don't give coordinates (old `x`, `y`, `scale` fields are ignored). The first sprite is the hero: drawn large, centre stage. Up to two more stand on the ground at the front; sky things (plane, rocket, moon, star, bubble, music, heart, mail, bulb, crystal, gradcap) float above and bob. Each object gets an outline, shading and the scene's light, and viewers can tap or hover it to see its label, so every sprite needs a short `label`.

Sprites: laptop, robot, book, plane, coffee, gamepad, rocket, quill, camera, trophy, globe, chart, music, cat, plant, gradcap, code, shield, mail, phone, star, map, flag, pizza, dumbbell, bulb, moon, newspaper, headphones, heart, potion, scroll, dagger, slime, hole, mic, flame, crystal, film, bubble, calendar.

Pick the scene that fits the year: `night_city` (late nights, building), `sunset` (travel, a big move), `space` (ambition, research), `room` (studying, working from home), `campus` (school), `meadow` (a calm year), `dungeon` (a hard-fought year, RPG feel), `mountains` (a climb).

## Where the numbers come from

Use these paths in `stats.json` when a line quotes a number:

| Fact | Path |
|---|---|
| Chats, messages, words, active days | `totals.conversations`, `totals.messages_user`, `totals.words_user`, `totals.words_claude`, `totals.active_days` |
| One-message chats, 40+ message chats | `totals.one_shot_chats`, `totals.marathon_chats` |
| Novels' worth of replies | `totals.novel_equivalents` |
| Peak hour, busiest weekday, peak month | `time.busiest_hour`, `time.busiest_weekday`, `time.peak_month` |
| Longest streak, chattiest day | `time.longest_streak`, `time.chattiest_day` |
| Late-night / weekend / morning share | `time.share_late_22_5`, `time.share_night_0_5`, `time.share_weekend`, `time.share_morning_5_11` |
| Longest chat | `highlights.longest_chat.messages`, `.minutes`, `.date` |
| Thanks, try-agains, whys, "shorter", ELI5 | `habits.thanks`, `habits.corrections`, `habits.why_questions`, `habits.asked_for_shorter`, `habits.eli5` |
| Em dashes, "You're absolutely right" | `habits.em_dash_user`, `habits.em_dash_claude`, `habits.claude_absolutely_right` |
| Claude Code | `code_stats.json`: `totals.prompts`, `.sessions`, `.tool_calls`, `.interrupts`, `time.busiest_hour`, `time.longest_session_minutes`, `languages` |

## Shareable-edition fields

```json
"eras": [
  {"name": "The Red-Team Era", "months": "Jan – Apr", "line": "Breaking models on purpose, for science."},
  {"name": "The Grad School Era", "months": "Sep – Oct", "line": "Recurrences, B+ trees and cold emails."}
],
"word_of_year": {"word": "shorter", "line": "Claude got the hint. Eventually."}
```

- `eras`: 3–5 items in time order. `name` ≤ 40 characters, `months` ≤ 24, `line` ≤ 110. When present they replace the month-by-month screen.
- `word_of_year.word`: one word, taken from `universal.json` → `word_candidates`. The screen shows how many chats it appeared in.
- When `universal.json` exists, the classic topics ("quests") screen and the longest-chat ("boss") screen are left out: genres and the scale screen cover them for strangers. `themes` and `deep_dive` are still used by the poem, the rap and the awards, so keep writing them.
