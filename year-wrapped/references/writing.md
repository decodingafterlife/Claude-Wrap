# Writing the wrap

The theme supplies the framing: the same theme list is a "quest log" in Save File, "top stories" in Front Page and "top destinations" in Boarding Pass, and viewers can switch themes on the page. So write `content.json` theme-neutral: plain names and sentences with no game, newspaper or travel words, so every line reads right in every theme.

The voice: a funny friend who read your whole year and liked you more for it. Specific, quick, warm, a bit cheeky. Short sentences. No corporate words, no "journey", no "delve", no "tapestry", no exclamation marks in every line.

## Be specific or be quiet

Every line should only fit this one person. Pull the real nouns out of the digest: the project names they used in chats, the course numbers, the city they moved to, the thing that broke three times. "You built a lot this year" fails. "You taught a battle-bot to drive and a WW1 empire to sleep" works.

What stays out, always: health, money, relationships, legal or immigration matters, religion, politics, grief, distress, other people's names, confidential work for an employer or client, and anything the digest marked hidden. Public-facing facts the person chose to work on (a course, a hackathon, an open-source project) are fine. If a theme would only make sense by revealing something private, pick another theme.

## One-liners

3–5 quick observations that Claude "says" in dialogue boxes, like the best lines of a year-end recap. Each one is a single sentence built on a real fact, with a small twist at the end: "You said thanks 434 times. That's more than most people say hello." Mix numbers, habits and moments. No two on the same fact.

## Themes (top topics)

Name them like chapter titles of the year: "Teaching a robot to fight", "Grad school survival", "Breaking LLMs on purpose". Rank by how much of the year they took (the digest's per-month counts help). The blurb adds one concrete detail.

## Months

Pick the 4–8 months with something to say, in order. One line each, in present-tense headline style: "Sep: USC begins. DP recurrences everywhere."

## Awards

They appear under "If 2026 gave out awards, you'd get:", each with a one-liner. Fake award titles tied to real facts. Patterns that work: "Most likely to…", "Best plot twist", "Lifetime achievement in…", "The patience award (for Claude)". Each reason cites the fact behind it, with a number from stats where there is one.

## Roast rap

One rap, from Claude, roasting them once. Not a battle: no back-and-forth, no crowd. The page plays a laid-back beat and Claude's voice reads it verse by verse (four bars a verse) at a natural speaking pace, dropping the beat under every fourth bar. So:

- **8 or 12 bars, every fourth bar a punchline.** Set it up in bars 1–3, land it in bar 4. The last punchline is the best one; a callback to an earlier verse scores ("Face it, Tanmay, I'm absolutely right").
- **Roast them with their real numbers and habits**: chats, 2am messages, "make it shorter" then a 900-word paste, try-agains, the side projects, their Claude Age, their top genre. Claude can be self-aware about its own habits (em dashes, "You're absolutely right") as long as the target stays them.
- **Written to be read aloud by a computer voice.** Plain words, numbers spelled out ("two hundred fifty-two"), no slang spellings, no symbols, no em dashes. 9–14 syllables a bar. Rhyme in couplets (AABB); internal rhymes are a bonus.
- **Fun, never cruel.** Habits and patterns only. Never their looks, intelligence, job, money, family, body, identity or anything sensitive, and nothing from a hidden or hard chat. Clean language. If the year looks hard, keep it gentle or leave `roast_rap` out.
- `title` is a rap title ("Lowercase Legend", "Make It Shorter (Remix)"). `card_lines` are the four bars that land without context.

## Movie

A title that's a pun on their year, a one-line tagline, a genre mash-up, a joke rating ("Rated PG-13 for intense debugging"), and two quotes from made-up outlets ("The Gradient Descent Gazette"). Never quote real publications or real people.

## Prophecy

Three sober, sensible predictions for 2027, each grounded in a trend from `universal.json` → `forecast`. Write them like a good analyst would: plain, specific, believable. No jokes, no fortune-cookie whimsy, no flattery.
- Build each one on a forecast fact and use its numbers exactly: `pace` (chats in 2027 at the recent pace), `halves` (first vs second half of the year), `rising` / `fading` (genres that grew or shrank), `steady` (the genre that topped the most months).
- Say what the trend means in practice, in one sentence: "At your Oct–Dec pace, 2027 brings about 708 chats, 1.7 times this year." / "Study tripled in the second half, so it will likely lead early 2027." / "AI & data topped 8 of 12 months; expect it to stay your main use."
- Name genres, never projects, people, places, employers or courses, so the card makes sense to anyone.
- No predictions about health, relationships, money or jobs. If `forecast` has fewer than three facts (short or quiet year), base the rest on the clearest pattern in the stats and keep it modest ("You'll keep coming back late at night: 37% of your messages came after 10pm.").
- Quick mode has no forecast: write three modest, sensible expectations from what memory shows, with no numbers.

## Letter

Two to four sentences from Claude: what it noticed about how they work, said kindly, and a nod to next year. No "As an AI". No sign-off.

## Pixel art

One scene that sums the year up. List the main theme's sprite first (it becomes the big hero); 2–5 more stand for the other themes, each with a short label that a friend would understand. Layout, lighting and animation are automatic. The title is the year's one-line headline.

## Quick mode

You don't have counts, so don't fake them. `vibe_stats` uses words or "~" shares ("~45% building", "peak time: late"). Themes, awards and the rest come from what memory and chat search actually showed. If you know little, make fewer, better slides rather than generic ones.

## Writing for strangers

A share card works when someone who has never seen the chats gets it in two seconds. Before you write a shareable line, ask: would their friend understand this? "The Grad School Era" works; "The CSCI 570 Era" doesn't, unless the course is the joke and you explain it. Lean on everyday words, famous references and the numbers from `universal.json`. Keep inside jokes for the poem, rap and roast, which are for the person themselves.
