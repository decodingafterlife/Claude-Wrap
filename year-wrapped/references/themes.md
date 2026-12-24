# Themes

A theme changes how the wrap looks and what each screen is called. The data, the numbers and `content.json` stay the same, so the person can switch themes on the finished page without anything being rewritten.

## Built-in themes

Each built-in theme is a live **world**: an animated scene behind the story, built from the person's own numbers, that reacts to the mouse, phone tilt and taps. Each world also has a 15-second game that opens the wrap, with checkpoints that flash their stats and a reveal at the end, win or lose.

| id | Name | World | What it reacts to | Game |
|---|---|---|---|---|
| `side-quest` (default) | Side Quest | Pixel platformer, an original hoodie hero and hover-bot; one level per screen; night sky for night owls | Taps make the hero jump; chat blocks pop out their real stats | Auto-runner to a portal; coins are slices of their chats |
| `night-drive` | Night Drive | Synthwave highway; speed from their pace; sunrise palette for early birds | Mouse or tilt steers, taps boost | Drive one km per word Claude wrote them; swerve past habit barriers |
| `toy-box` | Toy Box | Squishy physics toys with faces, one per handful of chats, coloured by genre | Tilt sloshes them, the mouse nudges them, taps make them hop | Pop your chats as they rain down before the box overflows |
| `deep-sea` | Deep Sea | Schools of fish by genre over a reef, sinking deeper each screen; plankton glows near the end | Fish follow the pointer and scatter on taps | Dive one metre per message sent, dodge jellyfish, find the chest |
| `starmap` | Starmap | A spiral galaxy, one star per chat, arms by genre, spiralling out from January | Mouse or tilt tilts the view, taps send a ripple | Steer a comet through twelve month black holes; they join into a constellation |

The earlier themes are kept in `themes/classic/` (`daydream`, `save-file`, `front-page`, `boarding-pass`, `forecast`) and still build with `--theme <id>`. Community themes live in `themes/community/`. `build_story.py --list-themes` lists everything available.

Every built wrap includes all five built-in themes, so viewers can switch on the title screen and the last screen. The chosen theme opens first. `--add-theme ID_OR_PATH` adds more to the switcher; `--only-theme` ships just the chosen one.

## Making a custom theme from a prompt

When someone describes a look ("make it a café chalkboard", "like a Pokémon card", "vaporwave mall"), write a theme file, validate it, and build with it:

```bash
python3 $SKILL_DIR/scripts/theme_check.py $WRAP/my-theme.json
python3 $SKILL_DIR/scripts/build_story.py --dir $WRAP --theme $WRAP/my-theme.json
```

Fix every error the checker reports. Warnings are about contrast: fix them unless the person insists.

Don't copy a brand, game, show or other company's identity (their logos, characters, names or trade dress). "A retro handheld game look" is fine; a theme named or styled as a specific franchise is not. Offer an original take instead.

### The file

```json
{
  "id": "chalkboard",                       // 2–30 lowercase letters, digits, dashes
  "name": "Chalkboard",                     // ≤24, shown on the theme switcher
  "blurb": "Your year as a café menu board.", // ≤140
  "author": "Your name",                    // optional, ≤40
  "skin": "paper",                          // panel shape: arcade | neon | brutal | abyss | hud | dream | pixel | paper | ticket | broadcast
  "backdrop": {"kind": "bands"},            // world (+ "world") | dream | pixel | paper | sky | radar | bands  (+ "scenes" for pixel)
  "icons": "none",                          // "voxel" glossy 3D objects, "pixel" flat pixel icons, "none" hides them
  "music": "jazz",                          // arcade | synthwave | marimba | ocean | cosmos | dreampop | chiptune | jazz | lofi | ambient | none
  "palette": ["#ffcf5c", "#ff8a7a"],        // optional, 2–6 colours for the dream backdrop and confetti
  "fonts": {"display": "Caveat Brush", "body": "Nunito", "brand": "Caveat Brush"},
  "display_weight": 700,                    // optional, 400–900
  "colors": {
    "bg": "#1f2a24", "ink": "#f4f1e8", "muted": "#b9c2bb",
    "panel": "#1f2a24", "panel2": "#2b3a32", "panel_ink": "#f4f1e8",
    "edge": "#f4f1e8", "accent": "#ffcf5c", "accent2": "#ff8a7a",
    "good": "#9be3a8", "bad": "#ff8a7a", "hud": "#f4f1e8"
  },
  "night_colors": {"bg": "#2a1d6e", "ink": "#ffffff"},  // optional: overrides used when their peak hour is 7pm–5am
  "labels": { "...": "see below" }
}
```

The comments are notes; write plain JSON. Themes can't hold CSS, HTML, scripts or links. That's deliberate: anyone can share a theme without it being able to do anything but restyle and reword.

### Skins (panel shapes)

| Skin | Panels | Good for |
|---|---|---|
| `dream` | Frosted glass with soft shadows and big rounded corners | Soft, airy, pastel, cosy, dreamy looks |
| `pixel` | Double-bordered game windows with hard shadows | Games, retro tech, arcades |
| `paper` | No boxes: thick top rule, thin bottom rule, columns | Print: newspapers, menus, zines, letters, field guides |
| `ticket` | Solid rounded cards with punched side notches and a dashed tear line | Tickets, passes, receipts, labels, coupons |
| `broadcast` | Translucent lower-third panels with a coloured left bar | TV, sports, news tickers, dashboards, space missions |
| `arcade` | White blocks with thick outlines and hard drop shadows | Games, toys, bright playful looks |
| `neon` | Dark glass with glowing outlines and glowing headings | Synthwave, clubs, night cities, arcades at night |
| `brutal` | Bold outlined cards with offset shadows | Stickers, zines, toy shops, loud colour |
| `abyss` | Deep frosted glass with soft glow | Water, night sky, calm and moody looks |
| `hud` | Thin frames with corner brackets | Sci-fi, space, data, control rooms |

### Backdrops

| Kind | What's drawn |
|---|---|
| `world` | A live interactive world, set with `"world"`: `platformer`, `synthwave`, `physics`, `ocean` or `galaxy`. Pick the world that suits the look, then make it yours with colours, fonts, music and wording. The worlds are built into the skill; a theme can only choose one |
| `dream` | Large soft colour clouds from `palette` that drift slowly behind every screen |
| `pixel` | Pixel landscapes, one per screen. Pick from `night_city`, `sunset`, `space`, `room`, `campus`, `meadow`, `dungeon`, `mountains` in `scenes` |
| `paper` | Flat `bg` with paper grain, faint column lines and a halftone dot burst in `accent` |
| `sky` | `bg` gradient with a dotted map and dashed flight paths in `accent2` |
| `radar` | `bg` with glowing weather blobs (`good`, `accent`, `accent2`), isobars and H/L marks |
| `bands` | `bg` with soft diagonal stripes of `accent` |

### Colours

`bg` behind everything · `ink` text on the backdrop · `panel`/`panel2` panel gradient (paper skin: `panel2` fills the "dark" boxes) · `panel_ink` text on panels · `edge` panel borders and rules · `accent` highlights, numbers, buttons · `accent2` secondary highlight · `good` progress bars · `bad` boss and roast panels · `hud` the top bar.

The checker needs `panel_ink` on `panel` and `panel2` at 4.5:1 or better, and `accent` on `panel` at 3:1.

### Music

Each theme has a generated soundtrack that starts when the viewer taps the first button and has its own mute button. It ducks under the rap. `dreampop`: slow pads and a plucked arpeggio. `chiptune`: square-wave arpeggios. `jazz`: swung chords with a walking bass. `lofi`: soft drums, electric piano, vinyl crackle. `ambient`: pads, bells and rain. `none`: silence.

### Fonts

Any Google Font by its family name. The build embeds the bundled ones (Fraunces, Plus Jakarta Sans, Pixelify Sans, Atkinson Hyperlegible, Playfair Display, Libre Franklin, UnifrakturMaguntia, Barlow, Barlow Condensed, Red Hat Display, Red Hat Text), tries to download any other from the npm registry and embed it, and otherwise links Google Fonts, which works in published artifacts but not offline. `brand` is optional: with a `masthead` label it sets the big title-screen nameplate.

### Labels (the theme's vocabulary)

Each screen has a `where` (the top-bar name) and its own words. Only include what you change; anything left out falls back to the Save File wording. Text is plain, sentence case, and may use these placeholders: `{year}` `{next}` `{prev}` `{yy}` `{owner}` (e.g. "Priya's" or "Your") `{name}` `{player}` `{since}` `{chats}` `{prompts}` `{genre}`, plus the screen-specific ones shown below.

| Screen | Keys (screen-specific placeholders) |
|---|---|
| `title` | `where`, `masthead`, `tag`, `title`, `lead`, `cta`, `menu` (list of up to 3 greyed-out items), `hint`, `theme` |
| `sheet` (stat bubbles) | `where`, `tag`, `title`, `playing_since`, `class_prefix`, `chats`, `messages`, `days`, `words_you`, `words_claude`, `em_dashes`, `chattiest`, `novels` ({novels} {ratio}) |
| `vibes` (Quick mode) | `where`, `tag`, `note` |
| `clock` (24-hour dial) | `where`, `tag`, `title` ({hour}), `peak_label`, `streak`, `late`, `weekday`, `chattiest` ({date} {n}), `power`, `streak_unit`, `streak_note`, `heat_note` |
| `npc` (one-liners as chat bubbles) | `where`, `title`, `who` |
| `quests` (themes) | `where`, `tag`, `title` |
| `map` (months) | `where`, `tag`, `title` |
| `boss` (longest chat) | `where`, `tag`, `default_name`, `stat`, `note` ({date} {hours}) |
| `inv` (habit counts) | `where`, `tag`, `title`, `items`: `thanks` `corrections` `why` `shorter` `em_claude` `abs_right` `midnight` `code` `files` |
| `code` | `where`, `tag`, `title`, `sessions`, `tools`, `projects`, `peak`, `esc`, `langs` ({langs} {hours}), `partial` ({days}) |
| `ach` (awards + trophy) | `where`, `intro`, `unique`, `trophy_card` |
| `select` | `where`, `tag`, `title` |
| `class` (archetype) | `where`, `tag`, `vibe` |
| `cut` (pixel art) | `where`, `tag` |
| `battle` (the roast rap) | `where`, `tag`, `play`, `stop`, `again`, `beat`, `round` (`{n}`, a verse), `voices`, `claude`, `end` |
| `game` | `play`, `skip`, `checkpoint`, `reveal` (`{year}`), `open`, `skipped` |
| `movie` | `where`, `tag` |
| `next` (prophecy, letter) | `where`, `tag`, `who` |
| `save` | `where`, `tag`, `title`, `code_label`, `copy`, `duo_note`, `cards_tag`, `cards_note` |
| `cards` | `header` (the line at the top of every share card) |

Good vocabulary maps each screen onto the theme's world: the boss becomes "Storm of the year" in Forecast and "Longest flight" in Boarding Pass; the inventory becomes "Classifieds" or "Baggage claim". Keep it short; the top bar truncates past ~30 characters.

## Sharing a theme with everyone (the gallery)

Community themes are plain JSON files in `themes/community/` of the GitHub repo. To add one:

1. Run `theme_check.py` on it: it must pass with no errors.
2. Build a wrap with it and take a screenshot of two or three screens.
3. Open a pull request adding `themes/community/<id>.json` with the screenshots in the description.

The maintainer reviews it (the file can't contain code, so review is about taste, originality and not copying a brand) and merges it. Everyone who updates the skill then gets it: `--list-themes` shows it and `--theme <id>` uses it.
