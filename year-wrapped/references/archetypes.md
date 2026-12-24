# Archetypes and badges

An archetype is **what** the year was for × **how** the person uses Claude. `archetype.py` assigns both from fixed rules, so friends can compare.

## What (from the purpose mix)

| Key | Meaning |
|---|---|
| builder | Code, systems, projects, debugging |
| scholar | Courses, explanations, research, studying |
| wordsmith | Drafting, rewriting, emails, stories, posts |
| life_admin | Travel, purchases, forms, planning, errands |
| explorer | Curiosity, big questions, brainstorming, fun |

## How (from stats)

| Key | Rule of thumb |
|---|---|
| night_owl | 33%+ of messages between 10pm and 5am |
| marathoner | 9+ messages per chat on average, or many 40+ message chats |
| sprinter | Lots of one-message chats and short threads |
| interrogator | Frequent "try again" or "why" |
| delegator | Long, detailed opening messages, then few follow-ups |

## The 25 archetypes

| What | How | Name | Tagline |
|---|---|---|---|
| builder | sprinter | The Speedrun Builder | Ships first, reads the docs never. |
| builder | marathoner | The Marathon Architect | Your threads have threads. |
| builder | night_owl | The Midnight Builder | Your best commits have a 2am timestamp. |
| builder | interrogator | The Relentless Debugger | 'Try again' is your love language. |
| builder | delegator | The Blueprint Boss | One perfect spec, then you walk away. |
| scholar | sprinter | The Flashcard Scholar | Quick question. Quick question. Quick question. |
| scholar | marathoner | The Rabbit-Hole Scholar | Came for one answer, stayed for the whole field. |
| scholar | night_owl | The Midnight Scholar | Studying by the light of a chat window. |
| scholar | interrogator | The Socratic Scholar | But why? No, but WHY? |
| scholar | delegator | The Syllabus Commander | Hands Claude the whole course and a deadline. |
| wordsmith | sprinter | The Quickdraw Wordsmith | Drafts in seconds, sends in minutes. |
| wordsmith | marathoner | The Epic Wordsmith | Chapter 47 of a chat about chapter 3. |
| wordsmith | night_owl | The Moonlight Wordsmith | Your muse keeps vampire hours. |
| wordsmith | interrogator | The Ruthless Editor | 'Shorter.' 'Shorter.' 'Better. Shorter.' |
| wordsmith | delegator | The Showrunner | You pitch, Claude writes the room. |
| life_admin | sprinter | The Errand Ninja | In, answered, out. Next errand. |
| life_admin | marathoner | The Master Planner | Every trip planned to the minute. |
| life_admin | night_owl | The 2AM Fixer | Solving tomorrow's problems tonight. |
| life_admin | interrogator | The Fine-Print Detective | Read the terms. Then asked about them. |
| life_admin | delegator | The Chief of Staff | Claude handles it. You approve it. |
| explorer | sprinter | The Curious Tourist | A hundred topics, one question each. |
| explorer | marathoner | The Deep-Sea Explorer | No topic is too deep to dive. |
| explorer | night_owl | The Stargazer | Big questions, small hours. |
| explorer | interrogator | The Eternal Why | Every answer is a new question. |
| explorer | delegator | The Expedition Leader | Points at the horizon. Claude packs the bags. |

## Badges (up to 4, strongest first)

| Id | Badge | Earned when |
|---|---|---|
| polite | Polite to the Machines | thanks ≥ 12 per 100 messages |
| context_dumper | Context Dumper | opening messages average 100+ words |
| serial_starter | Serial Starter | 35%+ of chats end after one message |
| reviser | The Reviser | "try again" in 8+ of every 100 messages |
| 3am_club | 3AM Club | 12%+ of messages between midnight and 5am |
| weekend_warrior | Weekend Warrior | 34%+ of messages on weekends |
| early_bird | Early Bird | 35%+ of messages before 11am |
| streak | Streak Master | 14+ days in a row |
| scroll | Scroll of Doom | a 100+ message chat |
| why | Professional Why-Asker | "why" in 5+ of every 100 messages |
| tldr | TL;DR Enforcer | asks for shorter in 3+ of every 100 messages |
| eli5 | Explain It Like I'm Five | 12+ asks for the simple version |
| binge | Binge Session | 80+ messages in one day |
| novelist | Ghostwriter on Retainer | Claude wrote 2+ novels' worth of words (~90k each) |
| em_dash | Em Dash Purist | they typed 25+ em dashes themselves |
| polyglot | Polyglot Coder | code in 5+ languages |
| terminal | Terminal Dweller | 300+ Claude Code prompts |
| esc | Esc Key Enthusiast | 20+ Claude Code interrupts |

In Quick mode, pass only badges you have real evidence for (`--badges why,3am_club`).
