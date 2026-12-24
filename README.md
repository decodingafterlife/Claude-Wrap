# Claude Wrap

**Your year with Claude, as a playable, shareable story.** Claude Wrap is a skill for Claude that turns your chat history into a Spotify-Wrapped-style year in review: your Claude Age, top genres, eras, word of the year, Claude Bingo, a roast rap Claude performs over a beat, a one-of-a-kind 3D trophy and share cards for your stories. It opens with a 15-second game in the world you pick, and you can make a **Duo Wrap** with a friend.

It runs entirely inside your own Claude chat. Your conversations never go to anyone else's server.

<p align="center">
  <img src="docs/game-side-quest.gif" width="240" alt="Side Quest: the opening platformer game">
  <img src="docs/game-night-drive.gif" width="240" alt="Night Drive: the opening driving game">
  <img src="docs/game-starmap.gif" width="240" alt="Starmap: flying through twelve month black holes">
</p>
<p align="center"><sub>Every wrap opens with a 15-second game built from your own numbers. Finish it, crash or skip: it always ends by opening your wrap.</sub></p>

<p align="center"><a href="https://github.com/decodingafterlife/Claude-Wrap/releases/latest/download/year-wrapped.skill"><b>⬇ Download year-wrapped.skill</b></a> · <a href="#1-install-the-skill">Install guide</a> · <a href="#duo-wrap-with-a-friend">Duo Wrap</a></p>

![The five themes](docs/themes.jpg)

> Claude Wrap is an unofficial fan project. It isn't made by, affiliated with or endorsed by Anthropic.

---

## Contents

- [What you get](#what-you-get)
- [What you need](#what-you-need)
- [1. Install the skill](#1-install-the-skill)
- [2. Export your Claude data](#2-export-your-claude-data)
- [3. Make your wrap](#3-make-your-wrap)
- [Quick Wrap (no export)](#quick-wrap-no-export)
- [Add your Claude Code year](#add-your-claude-code-year)
- [Duo Wrap with a friend](#duo-wrap-with-a-friend)
- [Viewing and sharing your wrap](#viewing-and-sharing-your-wrap)
- [Prompts cheat sheet](#prompts-cheat-sheet)
- [Privacy](#privacy)
- [Troubleshooting](#troubleshooting)
- [Themes and contributing](#themes-and-contributing)
- [How it works](#how-it-works)
- [Credits and licence](#credits-and-licence)

---

## What you get

A tap-through story page with up to 25 screens, built from your own numbers:

![A few screens](docs/screens.jpg)

- **Claude Age:** how old you type. Skipping capital letters reads young, two spaces after a full stop reads… less young. Tap any habit to see the number behind it.
- **Top genres:** what you used Claude for (Coding, Study, Writing, Career, Travel…).
- **Eras:** your year in three to five named chapters.
- **Word of the year:** the word that kept coming up.
- **Claude Bingo:** a 5×5 card of things everyone does with Claude. How many did you hit?
- **Love language and chat twin:** a literary character who chats like you do.
- **For scale:** "you typed 12 Declarations of Independence; Claude wrote you a Moby-Dick".
- **A 24-hour clock, stats bubbles, habits as stickers, awards, a personality card, a pixel-art scene and a movie poster.**
- **A roast rap:** Claude roasts your year over a beat, in a recorded voice, with the lyrics lighting up.
- **Your own 3D trophy,** generated just for you.
- **Sober predictions for next year,** based on your actual trends.
- **Share cards** (1080 × 1920), drawn in your theme, ready for Instagram or WhatsApp stories.

![Share cards](docs/cards.jpg)

### Themes

Every wrap carries all five themes, and you can switch on the first and last screens.

| Theme | Your year as… | The game that opens your wrap |
|---|---|---|
| **Side Quest** | a pixel platformer with an original hoodie hero and a hover-bot | tap to jump; every coin is a slice of your chats |
| **Night Drive** | an endless synthwave highway; your peak hour sets the sky | drive one km per word Claude wrote you, swerving past "Make it shorter ×252" |
| **Toy Box** | squishy physics toys with faces, coloured by genre | pop your chats before the box overflows |
| **Deep Sea** | your genres as schools of fish over a reef | dive one metre per message you sent |
| **Starmap** | a spiral galaxy with one star per chat | steer a comet through twelve month black holes |
| **Your own** | describe it ("a café chalkboard menu") and Claude writes the theme | |

Every game takes about 15 seconds, flashes your stats at checkpoints and always ends by opening your wrap, even if you crash.

---

## What you need

- A **Claude account** on any plan (Free, Pro, Max, Ultra, Team or Enterprise).
- **Code execution turned on:** Settings › Capabilities › **Code execution and file creation** (on some accounts it's called **Create and edit files**). On Team and Enterprise, an owner controls this.
- Claude on the **web** (claude.ai) or **Claude Desktop** for exporting your data. Making and viewing the wrap also works on a phone.

---

## 1. Install the skill

1. Download **[`year-wrapped.skill`](https://github.com/decodingafterlife/Claude-Wrap/releases/latest/download/year-wrapped.skill)** (or find it on the [Releases](https://github.com/decodingafterlife/Claude-Wrap/releases/latest) page).
2. On claude.ai or in Claude Desktop, open **Plugins** in the sidebar ([claude.ai/plugins](https://claude.ai/plugins)).
   - If your sidebar still says **Customize**, open **Customize › Skills** instead.
3. Select **Add › Upload plugin** (or **Upload skill**) and choose the `year-wrapped.skill` file you downloaded.
4. Check that it's **turned on** under **Your plugins**.

That's it. Claude uses the skill on its own whenever you ask for your wrap.

**On a phone:** the iPhone app can add plugins under Settings › Plugins. The Android app has no Plugins page, so add the skill on the web or desktop first; it then works in your phone chats too.

**In Claude Code:** copy the `year-wrapped` folder into `~/.claude/skills/`, then ask for your Claude Wrap inside Claude Code.

> **Updating:** download the new `year-wrapped.skill` from Releases, open the skill's three-dot menu on the Plugins page and choose **Upload new version** (or delete it and upload again).

---

## 2. Export your Claude data

The full wrap uses your official Claude data export, so every number is exact.

1. On **claude.ai in a browser or in Claude Desktop** (not the phone apps), open **Settings › Privacy** ([direct link](https://claude.ai/settings/data-privacy-controls)).
2. Select **Export data**. Choose **All** (or a date range covering this year), then **Export**. If it asks, enter the code it emails you.
3. Wait for the email. It can take a while. The link goes to the email address on your account.
4. **Open the link while signed in to the same Claude account** and download your data straight away.
   - The link **expires after 24 hours** and **may work only once**.
   - If you get a single zip (`data-….zip`), that's everything.
   - If you get a small **`manifest.json`** file instead, open it: it lists one link per file (for example `conversations-000.zip`, `memories-000.zip`, `light_metadata-000.zip`). While signed in, **open one link at a time and let each download finish** before opening the next.
   - The file that matters is the **conversations** zip (all parts, if there are several). The others are optional.
   - Some newer chats can be in a separate zip. Download them all.
5. Keep the zip files as they are. You don't need to unzip them.

> **Link stopped working?** Request a new export (step 2) and download the conversations file first.
>
> **Team or Enterprise:** you can export your own data only if an owner has turned on "Allow members to export their own data".
>
> **Not in the export:** Claude Code sessions, and possibly some Cowork tasks. To include your Claude Code year, see [below](#add-your-claude-code-year).

The `manifest.json` on its own won't work: its links only open when you're signed in, so Claude can't download them for you.

---

## 3. Make your wrap

1. Start a **new chat** in Claude.
2. **Attach** your export zip, or every conversations zip if your export came in parts.
3. Send:

   > **Make my Claude Wrap**

4. Claude asks two quick things:
   - **Which theme:** Side Quest, Night Drive, Toy Box, Deep Sea, Starmap, or describe your own. You can switch later anyway.
   - **The diss track:** whether to include the roast rap (keep it, make it gentler, or leave it out).

   It doesn't show you any stats first. Everything is revealed in the wrap.
5. Wait about **3–6 minutes**. Recording the rap's voice takes about a minute more; the first time, it also downloads the voice model.
6. Your wrap opens as an **artifact** (a web page in Claude). Press **Play** for the opening game, or **Skip to my wrap**.

**Tips**

- Say "use my name as Alex", "make it Night Drive" or "no roast rap" in the same message to skip the questions.
- Wrapping a different year? Say "Make my 2025 Claude Wrap".
- Have more than one Claude account? Attach all the exports in the same chat.

---

## Quick Wrap (no export)

No export, or can't wait for the email? Send:

> **Make my quick Claude Wrap**

It's built from what Claude remembers about you, so it shows vibes instead of exact counts, and it's done in 1–2 minutes. It works best if memory is turned on.

---

## Add your Claude Code year

Claude Code sessions aren't in the claude.ai export, but you can add them:

- **Easiest:** run the skill **inside Claude Code** and ask for your Claude Wrap. It reads your local logs directly.
- **Or attach them:** zip your Claude Code projects folder and attach it next to your export:
  - macOS and Linux: `~/.claude/projects`
  - Windows: `C:\Users\<you>\.claude\projects`

  One zip covers every project on that computer. Make one per computer if you use several.

Claude Code deletes logs after 30 days by default. To keep a fuller history for next year's wrap, raise `cleanupPeriodDays` in your Claude Code settings now.

---

## Duo Wrap with a friend

A Duo Wrap puts two people's years in one story:
- a compatibility score with reasons
- head-to-head stats
- both activity clocks on one dial
- both Claude Ages
- the genre you share most
- your chat twins and words of the year
- a shared bingo card
- your year together "for scale" and your months side by side
- a project to build together
- a roast rap about both of you
- duo share cards

In Side Quest your heroes run together, and in Night Drive you drive side by side.

![Duo Wrap](docs/duo.jpg)

**How to make one**

1. **Both of you make a full Claude Wrap** (steps above). Quick Wraps don't have a Duo Pass.
2. On the **last screen** of your wrap, press **Copy Duo Pass**. It's a long code that starts with `CWDUO1.`.
3. **Swap passes** with your friend (WhatsApp, iMessage, email…).
4. In a **new chat**, paste both passes and send:

   > **Make a Duo Wrap with these two passes**
   > `CWDUO1.…` (yours)
   > `CWDUO1.…` (your friend's)

   Instead of pasting, you can attach your friend's wrap file (`claude-wrap.html`), since the pass is inside it.
5. Claude asks about the diss track, then builds your Duo Wrap in a few minutes.

**What's in a Duo Pass:** only what your share cards already show (first name, archetype, badges, Claude Age, genres, chat twin, word of the year, bingo squares and counts such as chats and messages). It never contains chat titles or chat text.

**Only have Friend Codes?** Your last screen also shows a short **Friend Code** (`CW26-XXXX-XXXX-XXXX`). Paste two of them and say "Duo Report" for a quick compatibility report in chat.

---

## Viewing and sharing your wrap

- **Navigate:** tap the right side of the screen for the next screen and the left side to go back, or use the arrow keys. Press the music button for sound (the roast rap needs it).
- **Details:** tap anything on a phone, or hover on a computer, for the detail behind it.
- **Share cards:** on the last screen, long-press (phone) or right-click (computer) a card to save it, then post it to your story.
- **Share the whole wrap:** the artifact is private to you until you share it. Use the artifact's **Share** option to get a link, or download the page and send the file.
- **Switch themes:** on the first and last screens.
- **Replay the game:** press **Play** in the top bar.

---

## Prompts cheat sheet

| You want | Say |
|---|---|
| Your full wrap | "Make my Claude Wrap" (with your export attached) |
| A wrap without exporting | "Make my quick Claude Wrap" |
| A specific theme | "Make my Claude Wrap in Starmap" |
| Your own theme | "Make my Claude Wrap with a theme like a café chalkboard menu" |
| No roast rap | "Make my Claude Wrap, no diss track" |
| A different year | "Make my 2025 Claude Wrap" |
| Only Claude Code | "Make a Claude Wrap of my Claude Code year" |
| A Duo Wrap | "Make a Duo Wrap with these two passes: …" |
| A Duo Report | "Duo Report for CW26-… and CW26-…" |
| A gentler roast | "Rewrite the diss track, keep it gentle" |

---

## Privacy

- **Everything stays in your chat.** The counting is done by scripts in your chat's own sandbox. There's no server, account or tracking.
- **Claude sees a scrubbed summary,** not your raw history: chat titles and the first lines of each chat, with API keys, emails, phone numbers and links removed.
- **Sensitive chats stay out.** Chats that look sensitive (health, money, relationships, legal and similar) are hidden from the creative part.
- **Titles stay off the slides.** Chat titles and Claude Code project names don't appear unless you ask for them.
- **Claude checks the share cards** and keeps private details such as names, employers and health off them before building.
- **Your real age is never shown.** Claude Age comes from typing patterns. If you've told Claude your age before, the Claude Age lands a little under it; your real age, and where it came from, never appear in the wrap or the chat.
- **Duo Passes and Friend Codes** carry only what your share cards show.
- **The artifact is private** until you choose to share it.

---

## Troubleshooting

**"No conversations found" or "This is the export's list of download links"**
You attached the `manifest.json` or another part of the export. Download the conversations zip from the links in it (see [step 2](#2-export-your-claude-data)) and attach that.

**The export link says it has already been used, or it expired**
Links last 24 hours and may work only once. Request a new export and download the conversations file first, one link at a time.

**Claude doesn't use the skill**
Check that it's turned on under Plugins › Your plugins, that code execution is on, and mention it by name: "use the year-wrapped skill to make my Claude Wrap".

**The upload on the Plugins page fails**
Upload `year-wrapped.skill` from Releases as it is. Don't unzip it, and don't upload the GitHub "Source code" zip, which has the wrong folder layout.

**The rap is silent or sounds robotic**
- **Turn the sound on** with the music button. Phones in silent mode may also mute web audio.
- **If the studio voice is missing:** the wrap normally carries a recorded studio voice. If your network settings block downloads from GitHub, Claude can't record it, and the wrap uses your browser's voice instead.
- **Browser voices:** Edge and Chrome have the most natural ones. On Apple devices, download an Enhanced voice in Settings › Accessibility › Spoken Content.

**Text looks cut off on my phone**
Rotate back to portrait and reload. If it persists, please open an issue with a screenshot and your phone model.

**My Claude Code year is missing**
It isn't in the claude.ai export. See [Add your Claude Code year](#add-your-claude-code-year).

**The Duo Pass won't work**
Copy it again with the **Copy Duo Pass** button. A pass that has been cut off or edited won't open. Both people need a full wrap.

---

## Themes and contributing

Themes are small JSON files: colours, font names, a panel style, a backdrop and the words each screen uses. They can't contain code, so they're safe to share.

To add yours to the community gallery:

1. Check it: `python3 year-wrapped/scripts/theme_check.py my-theme.json` (no errors).
2. Build a wrap with it (`--theme my-theme.json`) and screenshot a few screens.
3. Open a pull request adding `year-wrapped/themes/community/<id>.json`, with the screenshots.

Please keep themes original: no logos, characters or names from games, shows or brands. The full guide is in [`year-wrapped/references/themes.md`](year-wrapped/references/themes.md).

Bug reports and ideas are welcome as [issues](https://github.com/decodingafterlife/Claude-Wrap/issues).

---

## How it works

```
year-wrapped/
├── SKILL.md                     instructions Claude follows
├── scripts/
│   ├── parse_export.py          export zip(s) → stats.json + a scrubbed digest
│   ├── parse_claude_code.py     Claude Code logs → code_stats.json
│   ├── universal_signals.py     typing habits, bingo squares, genres, word candidates
│   ├── universal.py             Claude Age, genres, bingo, love language, chat twin, for scale, forecast
│   ├── archetype.py             archetype, badges, Friend Code, Duo Report
│   ├── voice_rap.py             records the roast rap with an offline neural voice (optional)
│   ├── duo_pass.py              packs share-card numbers into a Duo Pass
│   ├── build_duo.py             two Duo Passes → a Duo Wrap
│   ├── build_story.py           everything → one self-contained HTML page
│   └── theme_check.py           validates a theme file
├── assets/                      story template, game worlds, bundled fonts
├── themes/                      built-in, classic and community themes
├── references/                  writing guide, content schema, theme guide
└── dev/                         fake-data generator and screenshot tool for testing
```

Scripts compute every number, and Claude only writes the words (eras, awards, the rap, predictions) from a scrubbed digest. The result is a single HTML file with fonts, music, games and the recorded voice inside. It needs no internet once built.

**Developing:** `python3 year-wrapped/dev/make_fake_export.py OUTDIR` writes a realistic fake export to test with, and `year-wrapped/dev/screenshot_slides.py PAGE OUTDIR [WxH]` screenshots every screen (needs Playwright and Chrome).

**Releasing:** push a version tag (`git tag v1.1.0 && git push origin v1.1.0`) and the GitHub Action in `.github/workflows/release.yml` builds `year-wrapped.skill` and publishes the release, using `RELEASE_NOTES.md` as its description.

**Building the release file by hand:** zip the `year-wrapped` folder itself (so the zip contains `year-wrapped/SKILL.md`), leave out `dev/`, and name it `year-wrapped.skill`:

```bash
zip -r year-wrapped.skill year-wrapped -x "year-wrapped/dev/*" "*/__pycache__/*" "*.DS_Store"
```

---

## Credits and licence

- **Code:** MIT licence, see [`LICENSE`](LICENSE).
- **Fonts** (bundled in `assets/fonts`): Fraunces, Plus Jakarta Sans, Pixelify Sans, Atkinson Hyperlegible, Playfair Display, Libre Franklin, UnifrakturMaguntia, Barlow, Barlow Condensed, Red Hat Display, Red Hat Text, Audiowide, Bricolage Grotesque, Chakra Petch, DM Sans, Exo 2, Fredoka, IBM Plex Sans and Nunito, all under the SIL Open Font License.
- **Voice:** the rap is recorded with [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) (Apache-2.0), which is downloaded on first use and not bundled.
- **Characters and worlds** are original. There are no characters, logos or names from games, shows or brands.

Claude Wrap is an unofficial fan project. It isn't made by, affiliated with or endorsed by Anthropic. "Claude" is a trademark of Anthropic.
