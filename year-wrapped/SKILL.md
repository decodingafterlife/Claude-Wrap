---
name: year-wrapped
description: Make a playful, shareable year in review of someone's Claude use, built around things anyone gets at a glance - a Claude Age, top genres, eras, a word of the year, Claude Bingo, a love language, a literary chat twin and "your year measured in famous books and films" - plus a roast rap Claude performs over a beat, a 3D trophy and share cards, opened by a short game in the theme they pick. Use when the user asks for their Claude Wrap or Claude Wrapped, year in review, "wrap my year", a recap of their Claude chats or Claude Code use, wants a Duo Wrap with a friend, or pastes a Duo Pass (CWDUO1...) or Friend Code (CW26-...).
---

# Claude Wrap

An unofficial fan project, not made by or affiliated with Anthropic. When you talk about it, call it "Claude Wrap".

Turns a person's year with Claude into a tap-through story and share cards. This edition leads with **universal references**, things a stranger understands without knowing the person's chats, the way everyone knows songs and artists:

- **Claude Age**: how old they type. Each habit reads like an age (skipping capitals about 19, "please" to an AI about 50, two spaces after a full stop about 61); their age is the average, weighted by how strongly each habit shows up.
- **Top genres**: their chats sorted into 11 everyday genres (Coding, Study, Writing, Career, Travel…), like top artists.
- **Eras**: the year as 3–5 named eras.
- **Word of the year**: one word picked from the words that came up in the most chats.
- **Claude Bingo**: a 5×5 card of things everyone does with Claude ("Said make it shorter", "Chatted after 2am").
- **Love language**: Words of affirmation, Quality time, Acts of service or Receiving gifts.
- **Chat twin**: the public-domain literary character who'd use Claude the same way (Sherlock Holmes, Alice, Daedalus…).
- **For scale**: their words and hours in famous units ("3× Moby-Dick", "22 flights from London to Sydney").

It also has a **roast rap**: one rap, Claude roasting them over a laid-back beat in the most natural voice the device has, verse by verse, the beat dropping out under each punchline. The movie, awards, trophy and personality card stay. It plays inside a live, interactive theme they choose (see Themes), with music. Every person also gets a one-of-a-kind 3D trophy generated from their Friend Code and archetype. Built-in themes: **Daydream** (pastel, glossy, the default), **Save File** (16-bit RPG), **Front Page** (newspaper), **Boarding Pass** (travel), **Forecast** (weather broadcast). They can also describe their own and you write it (see `references/themes.md`). All built-in themes ship inside every wrap, so viewers can switch on the page. Ways in:

| Mode | When | What it uses |
|---|---|---|
| **Full Wrap** | The user attached their claude.ai data export (`data-….zip`, its parts such as `conversations-000.zip`, or `conversations.json`) | Exact numbers from the export |
| **Code add-on** | A Claude Code `projects` folder or zip is available, or you are running in Claude Code | Coding stats, merged into the Full Wrap or shown alone |
| **Quick Wrap** | No export | Memory and what you can see of past chats. No exact numbers |
| **Duo Wrap** | The user gives two Duo Passes (or wrap files), or their own plus a friend's | A full wrap for two |
| **Duo Report** | Only two Friend Codes | A short compatibility report in chat |

`SKILL_DIR` below means the folder this file is in. Work in a fresh folder, e.g. `WRAP=./wrap` (`mkdir -p $WRAP`).

## The rules that never bend

1. **Scripts count, you write.** Every number on any slide or card comes from `stats.json` / `code_stats.json`. Never estimate, round up, or invent a count. In Quick mode there are no counts at all, only clearly labelled vibes.
2. **Private stays private.** Never put on a slide or card: health, money, relationships, legal or immigration matters, religion, politics, grief, anything distressing, other people's names, employers' or clients' confidential work, or chat titles (unless the user turns titles on). The digest already hides chats that look sensitive; never write about them or hint that they exist. When unsure, leave it out.
3. **You check the cards, the wrap reveals them.** Run `build_story.py --preview` and make sure every shareable line is free of private detail (names of people, employers, health, money, anything sensitive). Don't show results to the user before the build; the only question is whether to include the diss track.
4. **Fun, never cruel.** The roast teases habits (try-agains, 2am chats, nine side projects), never the person, their looks, ability, money or circumstances. If the year looks hard (lots of hidden sensitive chats, or the person says so), keep everything warm and skip the roast.
5. **Raw data never leaves the scripts.** Read only `digest.md`, `code_digest.md` and the stats files, never the raw export or logs.

## Full Wrap

1. **Settle the facts, in one question round at most.**
   - Theme: ask with the theme names only, in this order: Side Quest, Night Drive, Toy Box, Deep Sea, Starmap, Describe your own. No descriptions, no "Recommended" tag and no favourite: the choice is theirs, and every wrap carries all five so they can switch later. If they don't answer, use Side Quest. A custom theme: write it now (step 7b).
   - Their age: never ask. If they have already said how old they are (in this chat or in memory), pass it as `--real-age` in step 5b so the Claude Age lands just under it. Never mention that you used it or where it came from, in chat or in the wrap; the page doesn't show it either.
   - Year: the current year unless they say otherwise.
   - Time zone: use the one you already know for the user. Ask only if unknown. If they moved during the year (memory or the chat shows it), pass the move with `--tz-change`.
   - Their first name for the cover: use it if you know it, otherwise leave it out.
2. **Parse the export.**
   ```bash
   python3 $SKILL_DIR/scripts/parse_export.py EXPORT.zip --out $WRAP --year 2026 --tz Asia/Kolkata \
       [--tz-change 2026-08-10=America/Los_Angeles] [--digest-chars 60000]
   ```
   Pass every zip if the export came in parts (newer exports arrive as `conversations-000.zip`, `memories-000.zip` and `light_metadata-000.zip`; the conversations parts are the ones that matter). Use `--digest-chars 50000` for very large exports (over ~1,500 chats) or when the user is on the Free plan, to save their usage.
3. **Claude Code (optional).** If logs are available, list projects first and let the user drop any (one question, can share the turn with step 1):
   ```bash
   python3 $SKILL_DIR/scripts/parse_claude_code.py SOURCE --list --tz ZONE
   python3 $SKILL_DIR/scripts/parse_claude_code.py SOURCE --out $WRAP --tz ZONE [--exclude client-repo]
   ```
   `SOURCE` is `~/.claude/projects` in Claude Code, or the zip the user attached. If the script says the history is partial, say so on the slide (the template does this) and mention `cleanupPeriodDays` in your reply.
4. **Read.** Read `$WRAP/digest.md` in full, `$WRAP/stats.json`, and `$WRAP/code_digest.md` if present. Find the year's real story: the projects, the arcs, the turning points, the running jokes in their habits.
5. **Assign the archetype.** Estimate what share of the year went to each purpose from your reading (builder, scholar, wordsmith, life_admin, explorer), then:
   ```bash
   python3 $SKILL_DIR/scripts/archetype.py assign --dir $WRAP --mix builder=.45,scholar=.3,wordsmith=.15,life_admin=.07,explorer=.03
   ```
   The "how" half and the badges come from fixed rules. Never edit `archetype.json` by hand.
5b. **Compute the universal layer.**
   ```bash
   python3 $SKILL_DIR/scripts/universal.py --dir $WRAP [--real-age 22]
   ```
   This writes `universal.json`: Claude Age, genres, bingo, love language, chat twin, chronotype, the "for scale" comparisons and `forecast` (trend facts for the 2027 predictions). All of it comes from rules; never edit it by hand. Read `word_candidates` and `top_genre_by_month` from it for the next step.
6. **Write `$WRAP/content.json`.** Follow `references/content_schema.md` for the fields and `references/writing.md` for voice, the roast rap and the pixel art. Be specific: name their actual projects and arcs from the digest. Generic lines ("you explored many topics") are a failure. Two fields belong to this edition:
   - `eras`: 3–5 named eras in order, using `top_genre_by_month` and the digest ("The Grad School Era", Sep – Oct). Names a stranger can picture, no private detail.
   - `word_of_year`: one word chosen from `word_candidates` (never invent one), the funniest or most telling, with a one-line caption. Skip names, employers and anything private.
   Shareable lines (eras, word, one-liners) should make sense to someone who has never seen the chats.
7. **Check, then ask one thing.**
   ```bash
   python3 $SKILL_DIR/scripts/build_story.py --dir $WRAP --preview
   ```
   7b. **Custom theme** (only if they asked for one): write `$WRAP/theme.json` following `references/themes.md`, then `python3 $SKILL_DIR/scripts/theme_check.py $WRAP/theme.json` and fix every error. Map each screen onto their world in `labels`.
   The preview is for you: fix anything under CHECKS yourself. **Don't show the user any stats, card text, ages, genres, awards or lyrics before the wrap is built: everything is revealed inside the wrap.** Ask exactly one question: whether the wrap may include the diss track, a roast rap where Claude playfully roasts their year (options: keep it, keep it gentle, leave it out). Don't quote the lyrics. If they say gentle, soften the lines; if they say leave it out, delete `roast_rap` from `content.json`. If they don't answer, keep it.
8. **Record the rap, then build and deliver.**
   ```bash
   python3 $SKILL_DIR/scripts/voice_rap.py --dir $WRAP          # optional voice: warm (default), bright, deep, playful, british
   python3 $SKILL_DIR/scripts/build_story.py --dir $WRAP --theme side-quest      # or night-drive, toy-box, deep-sea, starmap, a classic or community id, or $WRAP/theme.json
   ```
   `voice_rap.py` records the final rap with an offline neural voice (first run installs it and downloads about 120 MB from GitHub, then about a minute per rap), so the rap sounds the same on every phone and in-app viewer. Run it after the rap text is final; if the rap changes, run it again. If it prints SKIPPED, build anyway: the page falls back to the browser's voice.
   Deliver `$WRAP/claude-wrap.html`: publish it as an artifact if you can (it starts private), otherwise share the file. Then reply in a few lines without giving away any results (no stats, age, genre, twin, class or trophy: the wrap reveals them). Say that it's ready, that they can switch themes on the first and last screens, that tapping (or hovering over) bubbles, squares and objects shows the detail behind them, that the wrap opens with a short game (or a skip), that the roast rap needs sound on, that there's music and the rap plays with voice (sound on), that the last screen has share cards (right-click or long-press to save), and that it also has their Friend Code and Duo Pass for making a Duo Wrap with a friend. If they made a custom theme, offer the theme file and say how to submit it to the gallery (`references/themes.md`). Don't recap every screen.

## Code-only Wrap

No export, but Claude Code logs are available: run step 3 of the Full Wrap, then
```bash
python3 $SKILL_DIR/scripts/archetype.py code --dir $WRAP
```
Write `content.json` with `"mode": "code"` from `code_digest.md` (themes = their projects described generically, awards, pixel art, roast rap), then check, ask about the diss track and build as usual. The story shows the real coding counts and skips the chat-only slides.

## Quick Wrap

1. Say in one line that this is the memory-based version and how to get the exact one (claude.ai in a browser or Claude Desktop → Settings → Privacy → Export data; the email can take a while).
2. Gather: what memory holds about them, and, if you have past-chat tools, at most 5 searches or listings for the year's main topics. Note what you actually found.
3. Pick the archetype from the tables in `references/archetypes.md` and run:
   ```bash
   python3 $SKILL_DIR/scripts/archetype.py quick --what explorer --how night_owl --second wordsmith --badges why,3am_club --hour 23 --out $WRAP
   python3 $SKILL_DIR/scripts/universal.py --quick --dir $WRAP --age 27 --love words   # --twin alice to override
   ```
   Only give badges you have real evidence for. In quick mode the Claude Age and love language are your read of how they write in this chat and memory (`--love` is words, time, service or gifts); the screen says it's a vibe. There's no bingo, genres or scale in quick mode, because those need counts. You can still write `eras` and a `word_of_year` you are sure of.
4. Write `content.json` with `"mode": "quick"` and `vibe_stats` instead of numbers: words or rough shares marked with "~", never precise counts.
5. Check, ask about the diss track and build exactly as in the Full Wrap.

## Themes

All five built-in themes ship in every wrap and viewers switch between them on the first and last screens. Each is a live world drawn from the person's own numbers that reacts to the mouse, phone tilt and taps. Each also has a **15-second game** that opens the wrap: the title screen offers "Play to open your wrap" or "Skip to my wrap". Checkpoints in the game flash their stats, and the game always ends in a reveal that opens the story, whether they finish, crash or skip. The Play button in the top bar replays it.

| Theme | World | The game (its goal is their own number) |
|---|---|---|
| `side-quest` | Pixel platformer with an original hoodie hero and a hover-bot | Auto-runner: tap to jump gaps and bugs; every coin is a slice of their chats; flags at checkpoints; a portal at the end |
| `night-drive` | Synthwave highway; sunrise sky for early birds | Drive one km per word Claude wrote them, swerving between three lanes past barriers named after universal habits with their counts ("Make it shorter ×252", "Em dash ×54,004"); "Thanks" pickups boost; checkpoint gates; finish line |
| `toy-box` | Squishy physics toys, coloured by genre | Their chats rain down as toys; tap to pop them before the pile hits the line |
| `deep-sea` | Schools of fish by genre over a reef | Dive one metre per message they sent, dodging jellyfish and grabbing pearls, down to a treasure chest |
| `starmap` | Spiral galaxy, one star per chat | Steer a comet through twelve black holes, one per month (their gravity helps); each shows that month's chats and top genre; at the end they join into a constellation |

The old themes (Daydream, Save File, Front Page, Boarding Pass, Forecast) are still there under `--theme <id>` as classics (no game). A custom theme can pick any of the five worlds (`"backdrop": {"kind": "world", "world": "ocean"}`) with its own colours, fonts and wording; worlds and games are built-in code, themes stay data only.

## Themes only

If they already have a wrap and want another look, don't redo anything: write or pick the theme and rebuild with `--theme`. `build_story.py --list-themes` lists built-in and community themes.

## Duo Wrap

Two people's years in one wrap: both characters in the world, a compatibility score, head-to-head stats, both clocks, both Claude Ages, the genres they share, chat twins, words of the year, a shared bingo card, their year together "for scale", months side by side, one thing to build together, a roast rap about both of them, sober predictions for the pair and duo share cards.

Each full wrap's last screen has a **Duo Pass** (a `CWDUO1.…` string, also saved as `$WRAP/duo_pass.txt`). It holds only what that person's share cards show: name, archetype, badges, Claude Age, genres, twin, love language, word of the year, bingo squares and counts. No chat titles or text. Quick and code-only wraps have no Duo Pass.

1. Get both passes. Each can be pasted text, a `.txt`, or the person's wrap `.html` (the pass is inside). If the user has only their own wrap from this chat, ask once for the friend's Duo Pass. If they have only Friend Codes, give the short Duo Report below instead.
2. Combine them (person A is the one asking):
   ```bash
   python3 $SKILL_DIR/scripts/build_duo.py PASS_A PASS_B --out $DUO
   ```
   It prints a summary. Use it to write `$DUO/content.json`: `"mode": "duo"`, `intro_line`, `duo_title` (a team name, ≤50), `twins_line`, `words_line`, `build_together` (`{"title", "line"}`, one project that suits both), `roast_rap` (one rap that roasts both of them evenly, same rules as `references/writing.md`) and `prophecy` (three sober predictions built on the printed forecast and shared stats). Only facts from the summary; never invent numbers.
3. Same single question as a solo wrap: may it include the diss track. Show no stats or lyrics first.
4. Record and build:
   ```bash
   python3 $SKILL_DIR/scripts/voice_rap.py --dir $DUO
   python3 $SKILL_DIR/scripts/build_story.py --dir $DUO --theme side-quest
   ```
   Deliver `$DUO/claude-wrap-duo.html` like a solo wrap, without giving away results. Side Quest shows two heroes and Night Drive two cars; the other worlds stay as they are.

## Duo Report (Friend Codes only)

```bash
python3 $SKILL_DIR/scripts/archetype.py duo CODE_A CODE_B
```
Write it in chat, short and fun: both archetypes, the compatibility score from the script (never change it), its reasons, who's the night owl, one thing they should build together, and a two-line "duo rap". Codes carry no chat content, only archetype, badges, peak hour and rough volume. Then mention that swapping Duo Passes makes a full Duo Wrap.

## Delivering on different plans

Works on Free, Pro, Max and up; it needs code execution on. To stay light on usage: the scripts do the counting, you read one digest once and write `content.json` once. Don't re-read the digest or rewrite the whole file for small edits; patch the field that changes and rebuild.

## Troubleshooting

- "No conversations found": they attached the wrong file. If the message says it's the list of download links (a manifest `.json` with `export_url` entries), explain that the links only work when they're signed in, so they need to download the files themselves (at least the conversations zip) and attach those. Never try to fetch the links. Each link can expire after 24 hours or after one use; if one stops working, they can request a fresh export in Settings → Privacy.
- "No chats found in YEAR": check `--year`, or the export is from a new account.
- Card text looks wrong: fix `content.json`, then run `--preview` and the build again.
- Very long titles or lines are trimmed automatically to fit the cards.
