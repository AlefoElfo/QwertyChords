# QwertyChords

**"Start easy, improve as you will."**

**QwertyChords** lets you type faster on any regular laptop or desktop keyboard by pressing a word's main letters together—like playing a simple chord on a piano—while keeping normal typing, your Spacebar, and every keyboard shortcut completely intact.

> Built for **English** and **Spanish** (with a design that adapts to more languages). Today the repository holds the complete design specifications, research notes, and verification scripts—production app code has not been written yet.

---

## The Need for QwertyChords

For years, I looked for ways to break past my typing speed plateau. I went from refining my touch-typing on QWERTY to learning Dvorak, and eventually discovered stenography. While steno offers remarkable speed, traditional steno systems are separate ecosystems: they generally ask for dedicated hardware and hundreds of hours learning a phonetic shorthand system before becoming comfortable for everyday work. Before building QwertyChords, I considered the available options, very good projects, but none of them quite convinced me for everyday bilingual (English and Spanish) writing on a standard laptop. I didn't want to throw away my regular keyboards, nor did I want to spend years memorizing a completely new shorthand language. As a linguist, I spent several months designing a complementary approach from first principles.

Meet **QwertyChords**. It preservers your years of practicing QWERTY but turning  any standard keyboard you already own (`$0` extra hardware) into a layered instrument—with **no manual mode switching** required, and **14 optional levels** you can adopt at your own pace.

| System | Extra Hardware | Core Approach | Strength & How It Compares to QwertyChords |
| :--- | :---: | :--- | :--- |
| **QwertyChords** | None (`$0`) | Spelling-based `ChordL1` word chords + `ChordL2` thumb chords over Standard QWERTY | Built specifically for bilingual English/Spanish daily typing with gradual 14-level onboarding and zero Day-1 drop. |
| **Plover / Stenography** | Dedicated board recommended | Phonetic steno theory & comprehensive briefs | Unmatched for verbatim 300+ WPM dictation once learned; QwertyChords aims for a gentler, spelling-based curve on stock laptops instead. |
| **ZipChord** | None | Custom chord shortcuts over normal typing (Windows) | Lightweight and great for personal shortcut lists; QwertyChords adds a cross-platform bilingual dictionary, sentence-context ranking, and staged learning levels. |
| **Kanata / QMK** | Programmable board (or software) | Key remapping, tap-hold keys, and firmware layers | Powerful foundation for keyboard ergonomics and custom layouts; QwertyChords complements that hardware layer (and maps cleanly onto split spacebars) rather than replacing it. |
| **Espanso** | None | Sequential text triggers (such as `:sig`) | Reliable and fast for template and snippet expansion; QwertyChords focuses on simultaneous multi-key chords for running prose while keeping sequential triggers compatible. |
| **CharaChorder** | Dedicated board recommended | Reduce the work of the fingers by taping in 3D | Each finger has four possible keys thah can be pressed. It have a special QWERTY keyboaord that uses arbitrary chords, as Plover. |

---

## How It Works in 10 Seconds

Notice you can still read this sentence effortlessly:

> *"Ths sntnc s stll cmpltly rdbl."*

Your brain recognizes words mostly from their **first letter** and their **consonants**. QwertyChords turns that natural reading skill into speed—here is that exact sentence, word by word:

| Word | What you press | How it works |
| :--- | :--- | :--- |
| **`This`** | **`t` + `h` + `s`** *(together)* | `ChordL1` word chord: first letter + core consonants. Capitalizes at sentence start and adds an automatic space. |
| **`sentence`** | **`s` + `n` + `t` + `c`** | First letter (`s`) + main consonants; vowels and the repeated `n` collapse automatically. |
| **`is`** | **`i`, `s`, `Space`** *(or `Right Alt` + `i` at Level 7+)* | About the **`"s"`** above: pressing `s` alone just types the letter `s`, so short 2-letter words like *is* are typed normally in Standard QWERTY—or in one tap via `ChordL2` (`Right Alt` + `i`) once Level 7 unlocks. |
| **`still`** | **`s` + `t` + `l`** | First letter (`s`) + `t` + `l`. Double `l` collapses automatically into one press. |
| **`completely`** | **`c` + `m` + `p` + `l`** | Compresses 10 letters plus the trailing space into a single comfortable chord. |
| **`readable.`** | **`r` + `d` + `b` + `l`**, then **`.`** | First letter (`r`) + core consonants. Typing `.` next automatically tucks away the trailing space. |

👉  *(Want to add an ending like **`-ing`**, **`-ed`**, or **`-tion`/`-ción`**? From Level 8 onward, just add one right-hand punctuation key—e.g. `w + r + k + '` → **`working`**, or `e + d + c + ¡` on Spanish keyboards → **`educación`** with the accent automatically. To force a Spanish accent directly, tap **`´`** right before a chord: `´` then `t + r + m + n` → **`término`**.)*

---

## Core Principles: Standard QWERTY + QwertyChords (`ChordL1` & `ChordL2`)

You do **not** switch between modes. You stay in **Standard QWERTY** at all times, and **the QwertyChords system** adds two seamless layers right on top—**`ChordL1`** and **`ChordL2`**—while leaving your **Spacebar** as a pure, zero-delay word separator:

```mermaid
%%{init: {"flowchart": {"htmlLabels": false, "wrappingWidth": 280, "padding": 16}} }%%
flowchart TD
    QWERTY["Standard QWERTY (Base)\n1-3 letter words, names,\ncode, and pure Spacebar"]

    subgraph QCSYS["QwertyChords System"]
        CH1["ChordL1 (Word Chords)\n4+ letter content words\n(~75% of everyday text)"]
        CH2["ChordL2 (Thumb Chords)\nLeft & Right thumb keys\nfor short words & phrases"]
        UNDO["One-Tap Undo\nTap Left Alt alone\nto revert the last chord"]
    end

    QWERTY -->|"Press 2-3 keys together"| CH1
    QWERTY -->|"Hold Left/Right thumb"| CH2
    CH2 -.->|"Tap Left thumb alone"| UNDO
```

| Layer | Belongs To | Which Keys You Use | What It Covers | Automatic Space? |
| :--- | :--- | :--- | :--- | :---: |
| **Standard QWERTY** | Normal keyboard *(untouched)* | Regular keys + **`Space`** | 1–3 letter words (at Levels 1–4), URLs, code, unfamiliar names, and punctuation | Manual (never delayed) |
| **`ChordL1` (Word Chords)** | **QwertyChords** | **2–3 keys pressed together** *(up to 4 on mechanical boards)* | 4+ letter content words (~75% of characters in everyday writing) | Yes |
| **`ChordL2` (Thumb Chords)** | **QwertyChords** | **Thumb key beside `Space`** + 1–3 keys *(Levels 5+)* | Top 2- and 3-letter words, common phrases (`I have`, `de la`), custom snippets, and prefixes (`un-`, `des-`) | Yes *(except prefixes)* |

**Which thumb keys power `ChordL2`?

* **Windows / Linux (standard layouts):** `Left Alt` + **`Spacebar`** + `Right Alt` *(Windows menu-bar activation is suppressed, and `Alt+Tab` / `Alt+F4` / `Alt+Arrows` continue working normally).*
* **macOS:** `Left Option` + **`Spacebar`** + `Right Command` *(keeps `Left Command` 100% native so `Cmd+C`, `Cmd+V`, `Cmd+Z`, `Cmd+Tab`, and `Cmd+Q` never break).*
* **International `AltGr` layouts (Spanish, Latin American, German, French):** Because `AltGr` (`Right Alt`) provides essential symbols like `@` and `€` on letter keys, the right thumb defaults to **`Right Ctrl` or `Menu`** instead. If you prefer using `AltGr` as your right thumb key, `Q` and `E` stay free for symbols (keeping words like *el*, *en*, and *es* in Standard QWERTY or on the left thumb), and `AltGr` + numbers/punctuation stays 100% untouched.
* **Japanese keyboards:** `Muhenkan` + **`Spacebar`** + `Henkan`.

> **Spacebar Promise:** By default, pressing `Space` after any `ChordL1` chord **always** accepts the displayed word and inserts a space. It never secretly swaps the top word behind your back.

---

## The 5 Core Rules

Every **`ChordL1`** word chord follows **five simple, spelling-based rules**—no guesswork and no phonetic tricks:

1. **Always include the first letter.** The chord must keep the word's real first letter (vowel or consonant). That cleanly separates close pairs like **`r + d`** (*read*) vs. **`d + r`** (*dear*), and keeps initial vowels anchored in words like **`o + p + n`** (*open*) or Spanish **`a + m + g`** (*amigo*). When you add a prefix using the right thumb key in `ChordL2`, the root still keeps its own first letter (for example, `in-` + **`p + s + b`** for *impossible* / *imposible* anchors on **`p`**).
2. **Focus chords on 4+ letter words (2–3 keys).** Very short words (1–3 letters) stay in Standard QWERTY (or move to one-tap `ChordL2` thumb chords at Levels 5 and 7). Longer words use the first letter plus 1–3 main consonants, staying comfortable on standard laptop keyboards.
3. **Repeated letters collapse automatically.** Double consonants and repeated letters only need to be pressed once: *hello* → **`h + l`**, *correr* → **`c + r`**, *thought* → **`t + h + g`** (you never need a second `t`).
4. **Skip the rightmost soft consonant when a chord gets crowded.** In skeletons longer than 3 keys, you may drop the rightmost soft consonant (`l, r, m, n` in Spanish; `l, r, m, n, w, y` in English): *important* → **`i + m + p + t`**, *problem* → **`p + r + b + l`**, *trabajo* → **`t + b + j`**, *empezar* → **`e + m + p + z`**.
   * **Safety guardrails:** Reductions never shrink a chord below 3 keys (*part* stays `p + r + t`; *work* stays `w + r + k`) and never overwrite one of the 500 most common words (*word* keeps `w + r + d`, so *world* cannot shorten to it; *would* keeps `w + l + d`; *which* protects `w + c + h` from *watch*).
5. **Add a vowel or accent anytime to separate twins.** Including a root or ending vowel filters instantly without changing rules (*plan* vs. *plane*, *costa* vs. *costo*, *beat* vs. *bate*). In Spanish, tapping **`´`** right before a chord picks the accented version (*término*), and from Level 8 onward the past-tense suffix key picks *terminó*.

👉 *(Pressing the remaining letters in any order after the first letter works seamlessly when you strike them simultaneously—if two keys land nearly at the exact same instant, local sentence context picks the best fit.)*

---

## Learning QwertyChords Through 14 Levels

Think of QwertyChords like learning an instrument, except your everyday typing keeps working smoothly from the very first minute. You follow **two natural paths**: progressing gently through **14 optional levels**, and customizing your own phrases or sharing packs with others whenever you want. **The higher the level you reach, the more words, phrases, and endings compress into single strikes—unlocking higher typing speeds**—while letting you stop comfortably wherever you like:

| Level Range | What You Use | Estimated Speed (`80 WPM` Base)* |
| :--- | :--- | :---: |
| **Levels 1–7** *(Everyday Tier)* | Any regular `$0` laptop keyboard (`ChordL1` word chords + `ChordL2` thumb words & phrases) | **`80` → `~155–165 WPM`** |
| **Levels 8–14** *(Pro Tier)* | Suffix keys, prefixes, custom phrase libraries, plus optional mechanical & split-spacebar hardware | **`~170` → `240–260+ WPM`** *(est.)* |

### One-Time Setup Choice: Keep Standard QWERTY or Try the 4-Key Swap

To make sure you **never have to memorize `ChordL1` chords twice**, you pick your keyboard layout **once during initial setup** (changing it later in Preferences is still allowed, with a clear muscle-memory reset warning):

| Layout Choice at Setup | Advantages | Disadvantages |
| :--- | :--- | :--- |
| **Standard QWERTY** *(Recommended)* | Zero Day-1 speed drop · works identically on every laptop, office, or borrowed keyboard · familiar left/right balance during Standard QWERTY typing (`~60% / 40%`). | Left hand works harder on `ChordL1` chords (`~64%–67%` left) · slightly more awkward 3-key chords (`~6%–11%` in rule checks). |
| **Optional 4-Key Swap (`E ↔ K`, `R ↔ J`)** | Evens out `ChordL1` chords nicely (`~53%–54%` left / `~46%–47%` right) · cuts awkward 3-key chords roughly in half (`~3%–5%`) · keeps 22 letters and `Ctrl+Z/X/C/V` unchanged. | Takes ~10–20 hours to re-adjust Standard QWERTY typing · shifts full-word normal typing to be **right-heavy** (`~57%–58%` right, because `E` is so frequent) · requires turning the remap on whenever you switch computers. |

👉  *On a regular keyboard, your three `ChordL2` thumb keys are **`Left Alt`**, **`Spacebar`**, and **`Right Alt` (`AltGr`)** (or `Left Option`, `Spacebar`, and `Right Command` on Mac; `Right Ctrl`/`Menu` when preserving `AltGr` symbols). Already own a keyboard with a physically split 3-button spacebar that puts those exact three keys right under your resting thumbs? You can enable it during initial setup so your thumb distance never needs to change later.*

### Start at Level 1 (Recommended) — Or Jump Directly to Any Level

* **Start at Level 1 *(Recommended)*:** Zero Day-1 slowdown. Once you feel comfortable, a quiet tray note gently suggests the next level—each upgrade adds just one small piece after a **3-minute focused mini-drill**.
* **Start at Any Level (1–14):** Prefer to dive right in? Choose any starting level during setup. After a quick 2-minute speed calibration, QwertyChords runs **one combined onboarding lesson** covering every earlier rule up to your chosen level.
* **Stop at Any Plateau Forever:** Every level can be your permanent home. Any key belonging to higher levels stays **100% untouched** for your operating system and apps.

### Organic Upgrades Without Unlearning

Every level strictly **adds** options—nothing you learned before breaks:

* **Standard QWERTY** and every earlier **`ChordL1`** chord continue producing the exact same result at every higher level.
* **`Tab` / `Shift+Tab`** cycling for rare close ties (introduced at Level 3) keeps working forever, even after Level 8 adds direct one-tap `#1–#4` suffix-key picks.
* **`ChordL2` thumb chords don't conflict with earlier habits:** Because 1–3 letter words are kept out of `ChordL1` at Levels 1–4, adding them to the thumb keys at Levels 5 and 7 never overwrites an old chord. Typing *the* or *de* normally continues to work while one-stroke thumb taps take over naturally. *(Upgrading later from `Alt` / `AltGr` to a physical split spacebar keeps every chord identical, changing only how far inward your thumb rests.)*

### All 14 Levels at a Glance

| Stage | Level | Name | What It Adds (Nothing Removed) | Why You'll Want It | Good Stopping Point? | Estimated Speed (`80 WPM` Base)* |
| :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| **Everyday Tier** *(any `$0` laptop keyboard)* | **1** | **Calibration & Safety** | Layout choice, personal speed calibration, keyboard rollover check, Standard QWERTY | Blocks accidental triggers while typing fast | Starting point | **`80 WPM`** |
| | **2** | **25 Starter Chords** | First 25 unmistakable 4+ letter `ChordL1` chords | Immediate win on frequent words | Easy starter | **`~85–90 WPM`** |
| | **3** | **Core 300 + Context** | Top 300 `ChordL1` chords + local sentence context + `Tab` for rare ties | Covers ~46%–72% of longer-word text | **Plateau #1 (Casual)** | **`~100–110 WPM`** |
| | **4** | **Full `ChordL1`** | Full 4+ letter `ChordL1` dictionary + comfortable thumb bottom-row reaches | No more typing long everyday words one letter at a time | `ChordL1` peak | **`~120–145 WPM`** |
| | **5** | **`ChordL2` Left Bank** | `Left Alt` + 1 key for ~26 common 3-letter words + solo-tap Undo | Speeds up *the, and, que, con* | First thumb bank | **`~134–155 WPM`** |
| | **6** | **Phrase Flow** | `Left Alt` + 2 keys for 50–80 common two-word phrases & abbreviations | Turns *of the, I have, de la* into one tap | **Plateau #2 (Daily Sweet Spot)** | **`~145–160 WPM`** |
| | **7** | **`ChordL2` Right Bank** | Right thumb (`Right Alt` / `Right Ctrl` / `Right Cmd`) + 1 key for ~24 common 2-letter words | Speeds up *of, to, in, de, la* | **Plateau #3 (`~2×` Goal)** | **`~155–165 WPM`** |
| **Pro Tier** *(optional suffixes, macros & pro hardware)* | **8** | **Suffix Keys** | 4 right-hand punctuation keys add endings (*-s, -ing, -ed, -tion/-ción*) and pick `#1–#4` ties | One-stroke inflections and faster tie picks | Peak on standard laptop | **`~170–175 WPM`** |
| | **9** | **Prefixes** | Right thumb + 2 keys for prefixes (*un-, in-, re-, des-*) with smart spelling blending | Compresses long prefixed words cleanly | Multi-part word fluency | **`~180–185 WPM`** |
| | **10** | **Custom Phrases** | `Left Alt` + 3 keys for unlimited personal phrases, email sign-offs & code macros | Removes repetitive personal typing | **Custom Pro Plateau** | **`~190–200 WPM`** |
| | **11** | **Full Multi-Key Chords** | 4-key simultaneous `ChordL1` on mechanical keyboards with full multi-key rollover | Eliminates rolling delay on pro boards | Mechanical precision | **`~200–212 WPM`** |
| | **12** | **Physical Split Spacebar** | Maps `Left Alt` / `Spacebar` / `Right Alt (AltGr)` roles onto 3 physical spacebar buttons | Shorter, more relaxed thumb travel | Hardware comfort peak | **`~212–225 WPM`** |
| | **13** | **Full Compound Words** | Smoothly chains prefix + root + suffix, plus shareable topic/bilingual word packs | Handles dense technical & bilingual writing | Specialist plateau | **`~225–240 WPM`** |
| | **14** | **Grandmaster** | Deep 200–400+ phrase library tuned for reflex-paced writing on familiar topics | Shrinks leftover Standard QWERTY typing to a tiny fraction | **Plateau #4 (Expert)** | **`~240–260+ WPM`** |

👉  *\*Speed numbers are analytical estimates based on an 80 WPM starting typist and measured word-length shares—not guaranteed results. Actual real-world speed depends on practice and cognitive pace, and Pro Tier ceilings (Levels 8–14) remain unverified until live user studies run.*

---

## Everyday Comfort, Platforms & Privacy

* **Fast-typing protection (no accidental chords):** Normal fast typing often overlaps two keys slightly—especially at 60–120 WPM. QwertyChords prevents misfires by checking only **clean word starts**, timing both key press **and** release against your personal speed calibration, and verifying the word exists in your dictionary. Inside native input methods, letters appear immediately with **zero visible typing lag**.
  * *Quick hardware note:* On ~67 Hz Bluetooth keyboards above 110 WPM, the timing check automatically widens slightly so genuine chords aren't missed; wired or 2.4 GHz keyboards are recommended if you climb into the Pro Tier.
* **Calm visual feedback (no distracting menus):** Research on word prediction shows scanning long suggestion lists often erases the speed you save. During live typing, the helper stays collapsed to a **thin single line** and opens only on rare close ties (~3%–5% of words)—where `Tab` / `Shift+Tab` (plus the 4 suffix keys from Level 8) let you pick instantly, while yielding automatically to editor/browser autocomplete popups. If a chord matches nothing, it stays gently underlined in **Waiting Mode** so you can add a vowel or press `Esc` instead of getting garbled letters.
* **Comfortable hands & safe punctuation:** Inspired by coordinated hand-and-forearm alignment from the Taubman piano approach (adapted carefully for flat, staggered computer keyboards), QwertyChords uses your thumbs on the bottom row and lets either index finger borrow center keys (`T, G, B, Y, H, N`). Commas (`,`), periods (`.`), the Spanish accent key (`´`), and Spanish **`H` / `Ñ`** stay pure and protected. Suffix keys adapt automatically to your layout:
  * **US-ANSI:** `; ' [ ]` · **Spanish (ISO-ES):** `+ - ' ¡` · **Latin American:** `+ { } -` · **French (AZERTY):** `` `) = $ *` `` · **German (QWERTZ):** `+ # - <` *(note: `<` sits on the left hand)* · **Dvorak:** `- = / \`.
* **Where it runs (planned rollout):**
  * **Web Playground & Browser Extension:** Try everything in your browser with zero installs. The extension activates **only inside editable text boxes**, skips password fields, and lets you block shortcut-heavy sites (`mail.google.com`, `github.com`, etc.). *(Google Docs uses a custom canvas editor, so full Docs support lives in the native desktop app.)*
  * **Desktop App (Windows, macOS & Linux including Wayland):** Runs as an official **native system Input Method** (no keylogger-style hooks, no flickering floating windows, automatic password-field bypass, safe mode for Vim/Helix on `Esc`, and seamless screen-reader and `Ctrl+Z` undo support) paired with a calm, pastel **Control Center** (`Onboarding`, `Playground`, `General`, `ChordsL1`, `ChordsL2`, and `Preferences` plus a slide-over offline copy of this guide).
* **100% offline & private by design:** Processing happens locally on your machine with **zero keystroke logging** and **zero background network traffic**. Recent sentence context is stored only as short-lived hashed word IDs in memory and wiped immediately when you switch windows, click elsewhere, press navigation keys, or focus a password box. Documentation updates only run if you click the manual button in Preferences. Switching QwertyChords **OFF** leaves your Spacebar completely untouched (with an optional separate toggle for 3-key custom left-thumb macros).
* **Roadmap & honesty:** Before shipping desktop apps, the project gates each step on real data: (1) verifying 50,000-word English and Spanish sentence accuracy using real conversational frequency corpora, (2) confirming under 0.5% accidental triggers with live typists in the Web Playground, (3) shipping native desktop input methods, and (4) publishing an empirical user study measuring real speed, accuracy, and cognitive workload.

---

## Bibliography

### Project Documentation & Specifications

*(Detailed technical terminology—including the full Glossary—lives in the companion documentation below.)*

* **[Linguistic, Cognitive & Biomechanical Specification (`docs/Documentation.md`)](./docs/Documentation.md)** — Complete technical manual with the full **Glossary**, theoretical foundations, English and Spanish profiles, 14-level guide, and evaluation protocol.
* **[System Architecture Specification (`docs/Architecture.md`)](./docs/Architecture.md)** — Hexagonal Rust/WebAssembly architecture, native OS input-method design, timing state machine, verified 64-bit bitmask vectors, parameter registry, and storage contracts.
* **[UI & Live Surface Specification (`docs/UI.md`)](./docs/UI.md)** — Control Center design, onboarding wizard, keyboard preview, and live typing surface contracts.
* **[Research & Bibliography Dossier — Spanish (`docs/Informe_de_investigacin_Estudios_y_autores_mencionados_en_Qw.md`)](./docs/Informe_de_investigacin_Estudios_y_autores_mencionados_en_Qw.md)** — Spanish research summary covering the 8 sources cited below.
* **[Formal Reconciliation Review (`docs/reconciliationAudit/final_report.md`)](./docs/reconciliationAudit/final_report.md)** — Synthesis of critical audits, risk register, verification scripts, and prioritized roadmap.
* **License:** [Apache License 2.0](./LICENSE).

### 1. Academic Research: Abbreviated Text Input and Prediction

* **Shieber, S. M., & Nelken, R. (2007).** "Abbreviated Text Input Using Language Modeling." *Natural Language Engineering*, 1(1), 1–19. Cambridge University Press (Division of Engineering and Applied Sciences, Harvard University).
  * URL: https://www.eecs.harvard.edu/~shieber/Biblio/Papers/abbrev-nle-submit.pdf
* **Koester, H. H., & Levine, S. P. (1996).** "Effect of a Word Prediction Feature on User Performance." *AAC: Augmentative and Alternative Communication*, Vol. 12, pp. 155–166.
  * URL: https://kpronline.com/files/KOESTER-LEVINE-Effect-of-a-word-prediction-feature-on-user-performance.pdf
* **Brysbaert, M., Keuleers, E., & New, B. (2011).** "Assessing the usefulness of Google Books’ word frequencies for psycholinguistic research on word processing." *Frontiers in Psychology*, doi: `10.3389/fpsyg.2011.00027` *(also discussed alongside SUBTLEX-US [Brysbaert & New, 2009] and SUBTLEX-ESP [Cuetos et al., 2011])*.
  * URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC3111095/pdf/fpsyg-02-00027.pdf
* **Hart, S. G. (2006).** "NASA-Task Load Index (NASA-TLX); 20 Years Later." NASA-Ames Research Center *(reviewing the scale originally introduced by Hart, S. G., & Staveland, L. E., 1988)*.
  * URL: https://www.nasa.gov/wp-content/uploads/2026/01/hfes-2006-paper.pdf?emrc=6a0d42f3d931e

### 2. Biomechanics and Piano Technique

* **Golandsky, E. (n.d.).** "The Taubman Approach: Basic Principles." *Edna Golandsky* *(summarizing the core principles developed by Dorothy Taubman)*.
  * URL: https://www.ednagolandsky.com/the-taubman-approach-basic-principles/
* **University of Ottawa (uOResearch). (n.d.).** "Translating Taubman: The biomechanics of 'curling the fingers' in piano technique." *University of Ottawa* *(author names and publication year are not listed in the retrieved excerpts)*.
  * URL: https://ruor.uottawa.ca/bitstreams/e8c34702-b092-4a46-80d8-76f72c32eff3/download

### 3. Statistical Laws and Computational Performance

* **Wikipedia. (n.d.).** "Zipf's law." *Wikipedia* *(documenting the empirical law formulated by George Kingsley Zipf in _The Psychobiology of Language_, 1935, and _Human Behavior and the Principle of Least Effort_, 1949)*.
  * URL: https://en.wikipedia.org/wiki/Zipf%27s_law
* **Amdahl, G. M. (1967).** "Validity of the Single Processor Approach to Achieving Large Scale Computing Capabilities." *AFIPS Conference Proceedings*, Vol. 30 (Atlantic City, N.J., Apr. 18–20), AFIPS Press, Reston, Va., pp. 483–485.
  * URL: https://www3.cs.stonybrook.edu/~rezaul/Spring-2012/CSE613/reading/Amdahl-1967.pdf
