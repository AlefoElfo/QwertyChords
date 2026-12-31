# QwertyChords

Linguistic & Biomechanical Specification

> **Reference Manual: From Phonotactic Theory to Physical Execution**<br>
> *Core Specification (Language-Agnostic) + Modular Language Profiles (`en`, `es`)*

## TL;DR

**QwertyChords** is a hybrid, zero-mode-switching typing system for standard QWERTY keyboards. Normal sequential **QWERTY** typing, `Caps Lock`, punctuation, and OS shortcuts stay intact; overlapping keys trigger high-speed word and phrase chords.

* **Works on Any Keyboard:** Strike keys simultaneously (**Pure Chords** on NKRO mechanical boards) or roll them with slight overlap (**Legato Arpeggios** on 2KRO laptop keyboards).
* **Two-Layer Architecture (`ChordL1` & `ChordL2`):**
  * **`ChordL1` (Words):** Press the **first letter first + up to 4 consonants/operators** (strictly orthographic, ranked by Zipf's Law). Short English monosyllables use full letters (`cat`, `boat`); longer words use consonant skeletons (`imprt`, `tbj`).
  * **`ChordL2` (Phrases, Abbreviations & Custom):** Hold **`Space` first (mandatory) + 2–4 keys** to output high-frequency phrases (`Space + ihv` $\rightarrow$ *I have*; `Space + dla` $\rightarrow$ *de la*), common abbreviations (`BRB`, `OMG`, `IMO`, `TBH`, `IDK`), or user-defined snippets.

> 👉 **Quick Control Rules:**
>
> * **`ChordL1` (release) + `Space`** *(within timeout)* = Cycle alternative words (Spacebar Carousel)
> * **`ChordL1` + `Shift`** = Capitalize 1st option (Title Case)
> * **`Space` (held first) + Chord** = **`ChordL2`** (Phrases, Abbreviations & Custom Chords — no sustain)

* **Morphological Operators:** Bound to **physical scan codes** to preserve finger ergonomics across ANSI/ISO layouts—mapped to `Caps Lock` and right-hand punctuation (`;`, `'`, `,`, `.`) in **English**, and low-frequency letters (`W`, `K`, non-initial `H`) plus punctuation/`Ñ` in **Spanish** (with automatic Unicode diacritics like *educación*, *rápidamente*, *comió*).
* **Ergonomics & Feedback:** Uses **Taubman piano biomechanics** (hand-forearm alignment, crossed proprioceptive anchoring) and a **3-row, 3-tone caret-following HUD** (with a visual-only discovery row) that can be moved, dimmed, or deactivated anytime.

---

## Table of Contents

### Part I: Universal Core Specification

1. [Linguistic & Statistical Foundations](#1-linguistic--statistical-foundations)
2. [Biomechanics, Ergonomics & Dactylar Notation](#2-biomechanics-ergonomics--dactylar-notation)
3. [The Two-Layer System & The 5 Universal Execution Laws](#3-the-two-layer-system--the-5-universal-execution-laws)
4. [Articulation Dynamics: Chords, Arpeggios & Spacebar Mechanics](#4-articulation-dynamics-chords-arpeggios--spacebar-mechanics)
5. [Priority Tiers & The Pedagogical HUD](#5-priority-tiers--the-pedagogical-hud)

### Part II: Language Profiles

6. [Language Profile: English (`en`)](#6-language-profile-english-en)
7. [Language Profile: Spanish (`es`)](#7-language-profile-spanish-es)
8. [Extending to New Languages](#8-extending-to-new-languages)

---

## Part I: Universal Core Specification

The principles, biomechanics, two-layer design, timing thresholds, and interface architecture in Part I apply across all supported languages.

---

### 1. Linguistic & Statistical Foundations

#### 1.1. The Abjad Principle

In comparative linguistics, an **abjad** is a writing system in which symbols represent consonants, leaving the reader to supply vowels from syntactic and semantic context. Psycholinguistic research indicates that human lexical retrieval relies heavily on two anchor points: **the initial letter** and **the consonant frame**.

Interior vowels carry relatively low informational entropy in isolation, yet account for roughly 40% of physical keystrokes in standard alphabetic text. **QwertyChords** restructures text entry around this cognitive asymmetry:

* **Consonants are structural:** The user inputs the word's **initial letter + primary consonant skeleton**.
* **Vowels are diacritical:** Non-initial vowels are omitted by default in longer words and pressed only when needed to disambiguate minimal pairs (or kept in full for very short monosyllables).

#### 1.2. Orthographic-Only Philosophy

**QwertyChords** indexes **only correctly spelled, normative words** across all languages. It does not attempt to guess phonetic misspellings. Because the system is hybrid, if a writer is unsure how to spell a word, they can type it sequentially in standard QWERTY and let their OS, browser, or word processor spellchecker handle the correction. Keeping the lexicon strictly orthographic prevents low-quality collisions and keeps the interface fast and predictable.

#### 1.3. Statistical Resolution via Zipf's Law

In natural language corpora, word frequency $f(r)$ is inversely proportional to its frequency rank $r$:

$$f(r) \propto \frac{1}{r^s} \quad (s \approx 1)$$

A small core of roughly 100 words typically accounts for around 50% of all written tokens, and the top 1,000 lemmas cover over 80%. Because **QwertyChords** indexes every consonant skeleton in descending Zipf order, consonant collisions rarely disrupt typing flow: in most everyday sentences, the highest-ranked candidate associated with a skeleton is likely to be the exact word the writer intended.

---

### 2. Biomechanics, Ergonomics & Dactylar Notation

#### 2.1. Dactylar Notation System

Traditional touch-typing enforces rigid vertical column assignments designed for sequential 19th-century mechanical typewriters. When executing multi-key chords, strict column locking forces the hand into straining isometric stretches.

**QwertyChords** replaces column assignment with piano-style chordal geometry. Fingers are numbered `1` (Thumb) to `5` (Pinky) across both hands:

| Finger | Left Hand | Right Hand | Biomechanical Role |
| --- | --- | --- | --- |
| **Thumb** | `L1` | `R1` | Spacebar pedaling (`ChordL1` Carousel & `ChordL2` Bass Anchor) and bottom-row (`Z–M`) triangulation. |
| **Index** | `L2` | `R2` | Primary inner-column anchor (`F`/`J`) & central reach. |
| **Middle** | `L3` | `R3` | Longest digit; naturally rests on upper-row keys (`E`/`I`, `W`/`O`). |
| **Ring** | `L4` | `R4` | Secondary harmonic support on outer home/upper columns. |
| **Pinky** | `L5` | `R5` | Outer anchor (`A`), left-hand prefix (`Caps Lock`), and right-hand morphological operators. |

* **Execution Syntax:** `[key/finger, key/finger, ...]`
* **Localization Note:** Localized interfaces may display language-native hand prefixes (e.g., `I1–I5` / `D1–D5` for *Izquierda / Derecha* in Spanish). This specification uses `L`/`R` uniformly across all profiles.

#### 2.2. Taubman Piano Technique on a Flat Keyboard

```text
Harmful Posture                          Taubman Posture
(Anchored palm, twisted wrist)           (Aligned forearm, natural thumb arc)
----------------------------------       ------------------------------------
  [E]   [D]  <- Overstretched              [E]   [D]  <- Natural finger arc
     [C]     <- Thumb tucked under            [C]     <- Thumb falls on 'C'
   \  |  /      anchored palm               | | |
    \ | /                                   | | |     <- Neutral wrist; forearm
   (Ulnar/Radial wrist deviation)          (Forearm)     rotates as a single unit

```

To help prevent ulnar deviation, tendonitis, and median nerve compression (Carpal Tunnel Syndrome), physical execution follows three rules derived from the **Taubman keyboard technique**:

1. **The Hand-Forearm Unit:** Fingers do not stretch laterally in isolation, nor does the thumb tuck beneath a stationary palm. The forearm, wrist, and hand move as a single aligned lever, adjusting the approach angle so each finger falls vertically atop its target key.
2. **Crossed Proprioceptive Anchoring:** Unlike a piano, a computer keyboard lacks raised black keys for blind spatial orientation—its primary tactile landmarks are the homing bars on **`F`** and **`J`**. Whenever one hand leaves the home row to form a three-dimensional triangle (such as `L3` on `E`, `L2` on `D`, and `L1` on `C`), the opposite hand remains anchored on its homing bump (`J`). This physical counterweight allows the traveling hand to return to home position without looking at the keyboard.
3. **The Central Neutral Zone:** Columns `T-G-B` and `Y-H-N` act as shared central territory. Either index finger (`L2` or `R2`) may strike these keys depending on which hand has freer geometry in the active chord, avoiding forearm collisions.

---

### 3. The Two-Layer System & The 5 Universal Execution Laws

**QwertyChords** separates single-word typing from multi-word phrasing, abbreviations, and personal shortcuts using a clean **Two-Layer Architecture** over standard **QWERTY**:

| Layer | Trigger | Purpose | Mental Model |
| --- | --- | --- | --- |
| **Base: `QWERTY`** | **Single sequential keys** | Everyday typing, punctuation (`,`, `.`, `?`, `Space`), `Caps Lock`, and OS shortcuts. | Untouched standard keyboard; natural fallback for single characters. |
| **`ChordL1`: Words** | **1st Letter first + up to 4 keys** | Single-word entry (roots + morphological operators). Release + `Space` cycles alternatives; `+ Shift` capitalizes. | Zero memorization; strictly orthographic. |
| **`ChordL2`: Phrases & Custom** | **Hold `Space` first + 2 to 4 keys** | High-frequency multi-word phrases, common abbreviations (`BRB`, `OMG`, `IMO`, `TBH`, `IDK`), and user-defined custom chords (snippets, emails, code). | Thumb-anchored expansion; single-resolution (no sustain/carousel). |

#### The 5 Universal Execution Laws (`ChordL1`)

Every **`ChordL1`** chord or arpeggio is governed by five deterministic laws. Laws 1–3 are invariant across languages; Laws 4–5 define universal mechanisms whose exact phoneme sets are configured per Language Profile.

##### Law 1: Initial Letter Invariance

The first key registered in any **`ChordL1`** execution **must** be the word's true first letter (whether vowel or consonant), **unless** an explicit Prefix Operator (`Caps Lock` in English, `W` in Spanish) is used—in which case `initialChar` anchors on the **first root letter** immediately following the prefix operator.

* **Why it matters:** Partitioning the lexicon by the exact initial grapheme divides a large dictionary into clean initial buckets, matches the visual-motor memory typists already have on QWERTY, and cleanly distinguishes close anagrams such as `rd` (*read*) vs. `dr` (*dear*).
* **Prohibition of Apheresis:** Omitting initial vowels or silent initial letters is invalid (e.g., *important*/*importante* must begin with `i`, not `m`; *and* must begin with `a`, not `n`; *empezar* must begin with `e`, not `m`).

##### Law 2: Consonant Skeleton & The 5-Key Cap

Following the initial letter, the user presses the word's subsequent consonants in orthographic order up to a **maximum required limit of 5 physical keys** (`1st letter + up to 4 consonants/operators`).

* **Input Overflow Tolerance:** If a user rolls 6 or more keys during an arpeggio to satisfy their spelling intuition (e.g., `s-t-r-n-g-t-h` or `c-n-s-t-i-t-u-c-i-o-n`), the engine processes the full string smoothly while ensuring that the first 5 keys are sufficient to isolate the target word.

##### Law 3: Automatic Idempotency

Double letters and repeated consonants within the same execution collapse into a single keystroke:

* **Adjacent geminates:** Consecutive identical consonants reduce to one (`hello` $\rightarrow$ `hl`; `correr` $\rightarrow$ `cr`; `acción` $\rightarrow$ `acn`).
* **Chordal deduplication:** In a simultaneous chord, pressing a consonant once covers all occurrences of that letter within the 5-key window (`system` $\rightarrow$ `stm`; `constitución` $\rightarrow$ `cnstK`).

##### Law 4: Conditional Sonorant Elision (with 3-Key Safety Floor)

In linguistics, **liquids (`l`, `r`)** and **nasals (`m`, `n`)** are **sonorants**—the consonants acoustically closest to vowels. Across Indo-European languages (English, Spanish, French, German, Portuguese), sonorants sit on the inner margins of consonant clusters (adjacent to vowels) and carry lower perceptual distinctiveness than stops and fricatives (`p, t, k, s, f`).

In skeletons longer than 3 keys, sonorants inside dense consonant clusters may be optionally omitted to reduce finger travel and prevent single-hand crowding.

* **Universal Rightmost-Elision Rule:** When a word contains multiple consonants that could be omitted (e.g., *empezar* containing both `m` and `r`), **the last (rightmost) elidable character is the canonical one to omit**. This matches the natural left-to-right flow of typing: as a user plays the opening skeleton and reaches the 5-key cap (e.g., `e-m-p-z`), they can naturally stop there without needing the trailing consonant. This rule applies across all language profiles.
* **The 3-Key Safety Floor:** Elision is disabled whenever dropping a consonant would reduce the execution to a 2-key skeleton (e.g., *part*/*parte* require `prt`, not `pt`; *camp*/*campo* require `cmp`, not `cp`; *back* requires `bck`, not `bk`).
* *Additional language-specific orthographic reductions are defined in each Language Profile.*

##### Law 5: Dynamic Vowel Disambiguation

Adding a vowel key inside any execution acts as an instant filter to narrow candidate lists without bloating the static dictionary.

* *Whether a language prioritizes full monosyllables/nuclear vowels or terminal inflectional vowels is defined in each Language Profile.*

---

### 4. Articulation Dynamics: Chords, Arpeggios & Spacebar Mechanics

To support both N-Key Rollover (NKRO) mechanical keyboards and 2-Key Rollover (2KRO) laptop membranes, the engine interprets physical timing across configurable thresholds (calibratable in the Web Playground for fast typists above 80 WPM):

```text
[KeyDown Event]
       │
       ├──► 1. OS Modifier Active (Ctrl, Alt, Win, Cmd)?
       │       └──► YES: IMMEDIATE NATIVE BYPASS (OS shortcuts untouched)
       │
       ├──► 2. Key 1 == SPACE (held first) and overlapping >= 2 keys (or held >= 150 ms)?
       │       └──► YES: ChordL2 EXECUTION (Phrases, Abbreviations & Custom Chords)
       │
       ├──► 3. Key Overlap < overlapThresholdMs (Default: 25 ms, Sequential tap & release)?
       │       └──► YES: NORMAL QWERTY MODE (1-to-1 character emission)
       │
       └──► 4. Key Overlap >= overlapThresholdMs (2 or more overlapping keys)?
               └──► YES: ChordL1 EXECUTION (Words)
                        ├── Δt(Key 1, Key 2) < 20 ms  ──► PURE CHORD (Simultaneous strike)
                        └── Δt(Key 1, Key 2) >= 20 ms ──► ARPEGGIO (Sequential legato roll)

```

#### Musical Anatomy of a Chord

Think of every execution as playing a chord on a piano:

* **Bass Note (Low Note):** The foundational anchor pressed first—the **first letter** in **`ChordL1`** (mandatory to distinguish close anagrams like `rd` $\rightarrow$ *read* vs. `dr` $\rightarrow$ *dear*), or **`Space`** held first in **`ChordL2`**.
* **Nuance Keys (High Notes):** The remaining consonants, vowels, or morphological operators that color and shape the word or phrase.
* **Attack & Sustain Pedal (`Space`):**
  * In **`ChordL1`**, the attack is **`tap-tap` (closely overlapped keys) $\rightarrow$ release $\rightarrow$ optional `Space` sustain pedal** within a configurable waiting time limit to cycle alternative words (2nd option, 3rd option...).
  * In **`ChordL2`**, **`Space`** serves as the **bass note** itself and there is **no sustain/carousel**: colliding chords (such as `IDK` *I don't know* vs. `DIK` *Do I know?*) are avoided by keeping only the most-used entry (*I don't know*).
* **Capitalization Accent (`Shift`):** Works in parallel with the Spacebar sustain—`Bass + Chord + Space` cycles to the **2nd option**, while `Bass + Chord + Shift` capitalizes the **1st option**.

```mermaid
flowchart LR
    subgraph L1["ChordL1: Words (Attack + Optional Sustain)"]
        B1["Bass Note (Low)\n1st Letter First\ne.g. r in rd (read)"]
        H1["Nuance Keys (High)\nConsonants / Vowels / Ops\ne.g. + d (overlapped)"]
        R1["Release\nEmits Rank #1 Word"]
        S1["Optional Space Sustain\nTap within waiting timeout\nCycles Row 1 Alternatives"]
        SH1["Optional Shift Accent\nBass + Chord + Shift\nCapitalizes Option #1"]
        B1 --> H1 --> R1
        R1 -.->|"Within timeout"| S1
        H1 -.->|"End (best) or Start"| SH1
    end

    subgraph L2["ChordL2: Phrases, Abbr. & Custom (No Sustain)"]
        B2["Bass Note (Low)\nHold Space First\n(Mandatory)"]
        H2["Nuance Keys (High)\n2 to 4 Keys\ne.g. i+d+k or i+h+v"]
        R2["Release\nDirect Single Emission\ne.g. IDK / I have\n(No Carousel)"]
        B2 --> H2 --> R2
    end
```

#### 4.1. Simultaneous Chords (`Δt < 20 ms`)

When a user strikes all keys simultaneously like a piano chord, electrical matrix scanning may report keys a few milliseconds out of orthographic order (e.g., `w-k-r` instead of `w-r-k`, or `d-e-c` instead of `e-d-c`).

* In Pure Chord mode, the resolver first checks the `(initialChar, mask)` index. If that lookup returns no match (for example, `d` registered 1 ms before `e`), the engine falls back to an **unanchored 64-bit bitmask index** (`u64` without initial-letter anchoring), matching the unordered key set to its highest-frequency lemma. Strict initial anchoring is reserved for Arpeggio mode (`Δt >= 20 ms`), where `Key 1` is intentionally ordered.

#### 4.2. Arpeggio Articulation Styles (`Δt >= 20 ms`)

When keys are rolled sequentially with at least `overlapThresholdMs` of overlap, keypress order is strictly preserved (`Key 1` = Bass Note / Initial letter). Users can choose between two physical articulation styles:

1. **Consecutive Legato (`LEGATO_CONSECUTIVE` — Default):** The user presses Key 1, presses Key 2 before releasing Key 1, and continues rolling across the remaining keys. Key 1 does **not** need to be held down for the entire word; as long as at least one finger remains on the keyboard (`pressed_keys > 0`), the execution buffer stays open. The word emits the instant all fingers lift (`pressed_keys == 0`).
2. **Sustained Anchor (`ANCHOR_HOLD`):** Key 1 acts like an anchor pedal. The user holds down Key 1 while tapping the remaining consonants sequentially, and the word resolves the exact millisecond Key 1 is released.

#### 4.3. Spacebar Dual Mechanics: Post-Release Carousel vs. `ChordL2` Bass Trigger

Because `Space` is the most frequently pressed key in normal typing, the engine cleanly separates its three roles using **key order, key count, release state, and a waiting timeout**:

1. **Normal Space & Single-Character QWERTY Fallback:** If a letter is pressed *before* `Space`, or if `Space` overlaps with only **1 letter** briefly (`< 150 ms`) during fast sequential typing (e.g., typing `" the"`), it passes through as a normal space + character. Users naturally fall back to standard **QWERTY** whenever they want to type single characters like `Space`, `,`, `.`, or `?`.
2. **`ChordL1` Spacebar Carousel (Post-Release Sustain with Waiting Time Limit):** Immediately after a **`ChordL1`** chord is released and emits a word with multiple Row 1 matches, **tapping `Space` alone** within a configurable **waiting time limit** (`carouselTimeoutMs`) replaces Candidate #1 in place with Candidate #2, cycling through Row 1 Zipf-ranked alternatives. Once the waiting window expires—or when the user types any next letter, punctuation, or `Enter`—the active word is committed and `Space` resumes normal spacing.
3. **`ChordL2` Activation (Hold `Space` First + Chord):** Holding **`Space` first (mandatory)** together with **2 to 4 keys** (e.g., `Space + i + h + v` $\rightarrow$ *I have*; `Space + i + d + k` $\rightarrow$ *IDK*) immediately enters **`ChordL2`** with zero delay. If `CAROUSEL_ACTIVE` was open, holding `Space` + chord keys commits the `ChordL1` word, inserts a space, and resolves the `ChordL2` chord seamlessly. `ChordL2` has no Spacebar Carousel.

#### 4.4. Capitalization, Smart Spacing & Error Recovery

* **Chordal `Shift` Capitalization:**
  * `Bass + Chord + Space` *(post-release)* $\rightarrow$ Cycles to **2nd option** (Carousel).
  * `Bass + Chord + Shift` $\rightarrow$ Capitalizes **1st option** (Title Case).
  * **Timing in Chords & Arpeggios:** Adding `Shift` **at the end** of the chord or arpeggio is recommended to keep the initial bass note clean, but pressing `Shift` **first** is also fully supported in both chords and arpeggios to respect established QWERTY muscle memory.
* **`Caps Lock` (`Mayús`) Dual Behavior:** In normal sequential **QWERTY** typing, `Caps Lock` behaves as standard `ALL CAPS`. Inside **`ChordL1`** executions, `Caps Lock` retains its role as the English Prefix Operator (intercepted on desktop so the OS Caps Lock state does not toggle unintentionally).
* **Automatic Capitalization (In-RAM Buffer & Lexicon):**
  * **Intrinsic Proper Nouns & Acronyms:** Entries that are virtually always capitalized (`I`, `I'm`, `I've`, `Monday`–`Sunday`, `January`–`December`, `NASA`, `SQL`, `API`, `España`, `México`) emit capitalized automatically. When a dual-case pair exists (e.g., `may`/`May`, `mark`/`Mark`), the lowercase variant remains reachable via the Spacebar Carousel.
  * **Sentence-Boundary Tracking:** Inside the engine's lightweight in-RAM per-app buffer, if the previous emitted token ended with terminal punctuation (`.`, `?`, `!`) followed by `Space` or `Enter`, the next `ChordL1` chord automatically capitalizes its first letter. Pressing `Backspace` or clicking elsewhere with the mouse resets `sentence_start_pending` so capitalization never misfires.
* **Smart Spacing & App-Aware Punctuation:** Managed through the per-app in-RAM rolling buffer—handling clean spacing and retroactive space removal before closing punctuation (`.`, `,`, `?`, `!`, `)`) in prose/chat apps while using minimal/rawer injection in code editors, terminals, and IDEs.
* **Rollover Calibration & Chord-Level Undo:** Fast typists (>80 WPM) can calibrate `overlapThresholdMs` (and overlap-ratio safeguards) in the Web Playground to prevent sequential bigram rollovers (`th`, `er`, `de`, `la`) from misfiring. Pressing `Backspace` immediately after a chord performs a **chord-level Undo** using the buffer's last-emitted-token metadata.

---

### 5. Priority Tiers & The Pedagogical HUD

#### 5.1. Two-Tier Priority System

Because **QwertyChords** is strictly orthographic, the lexicon uses **two clean priority tiers**:

| Tier | Priority Level | Definition | HUD Placement & Visual Style |
| --- | --- | --- | --- |
| **Tier 1** | **Maximum** | **Canonical Orthographic Skeleton:** Matches the exact written initial letter and normative consonants. | **Row 1** — Primary Slot (**Bold / Intense**) or High-Frequency Alternative (*Italic*). |
| **Tier 2** | **High** | **Ergonomic Reduction:** Uses valid Law 4 sonorant/clutter elisions, non-initial `y` aliases, or language-specific morphological operators. | **Row 1** — Alternative Slot (*Italic* + shortcut tag). |

*(Lower-frequency valid words respecting the initial letter are placed in **Row 2**; permuted neighbor words with a different initial letter appear in **Row 3** for passive visual discovery only.)*

#### 5.2. The 3-Row / 3-Tone Pedagogical HUD (with Discovery Row)

Whenever a **`ChordL1`** execution resolves to multiple candidates, a minimalist pop-up **follows the active text cursor (*caret*) by default**—and can be **repositioned, dimmed (custom opacity), or deactivated** entirely by the user. To balance rapid Carousel cycling with passive learning, the HUD uses **3 structured rows**:

1. **Row 1 — Exact Orthographic (High Frequency — Carousel Active):**
   * **Slot 0 — Tone 1 (`**bold**`):** The default word already inserted into the document.
   * **Slots 1..n — Tone 2 (`*italic*` + ``shortcut``):** High-frequency alternatives sharing the exact initial letter and skeleton, with their one-strike shortcut underneath. **Only Row 1 candidates enter the fast Spacebar Carousel cycle.**
2. **Row 2 — Exact Orthographic (Lower Frequency):**
   * **Tone 3 (Dimmed ~50% opacity + ``shortcut``):** Less common valid variants that still respect the initial letter, shown with their direct shortcut underneath.
3. **Row 3 — Permuted / Neighboring Matches (Visual Discovery Only):**
   * Rendered in an **even dimmer tone** or separated by a **subtle divider line**, displaying words that share the same consonant set with a *different* initial letter along with their correct chord underneath. Purely visual—**never enters the Spacebar Carousel**.

**Illustrative 3-Row HUD (`mdc` in Spanish):**

```txt
mdc

**médico**         *médica*                     <- Row 1 (High-Freq Exact — Carousel Active)
                   `mdca`
  medicina          mediación                   <- Row 2 (Low-Freq Exact — Same initial 'm')
  `mdcn`            `mdcK`
──────────────────────────────────────────────  <- Subtle Divider
  comadre           cómoda                      <- Row 3 (Permuted Neighbors — Visual Only)
  `cmd`             `cmda`
```

---

## Part II: Language Profiles

Each profile below specifies only the linguistic rules, operator mappings, `ChordL2` phrase chords, and HUD examples unique to that language.

---

### 6. Language Profile: English (`en`)

#### 6.1. Dactylar, Zipf & Short Monosyllable Strategy

Because English is heavily monosyllabic, **3- and 4-letter words already fit comfortably inside the 5-key cap**:

* **Short Monosyllables (Full Letters):** Instead of stripping vowels out of 3-letter words and creating massive collisions (`bt` $\rightarrow$ *bat, bet, bit, bot, but*), chord the full letters you see (`cat`, `bat`, `bit`, `and`, `boat`).
* **Long Words (2+ Syllables):** Use the Abjad consonant skeleton (`imprt`, `dvlp;`, `cmptr`).
* **Zipf Briefs for Free:** High-frequency function words naturally compress to 2–3 keys while obeying Law 1: `th` (**the**), `wt` (**with**), `fr` (**for**), `wd` (**would**), `cd` (**could**), `shd` (**should**).
* **Fingering Examples:**
* *system* (`sstm` $\rightarrow$ `stm`): `[s/L4, t/L2, m/R2]`
* *education* (`edc;`): `[e/L3, d/L2, c/L1, ;/R5]`

#### 6.2. Phonotactic Elisions, English `Y` & Orthographic Clutter Forgiveness (Law 4 — `en`)

In skeletons longer than 3 keys, the compiler indexes both the full orthographic skeleton (Tier 1) and the clutter-reduced skeleton (Tier 2) so whichever one the user's fingers naturally reach for succeeds without memorization (following the **Universal Rightmost-Elision Rule** when multiple elidable consonants occur):

1. **Universal Sonorants (`l, r, m, n`) & Glides (`w, y`) in Clusters:**
   * Complex onsets (*tr, pr, br, cr, dr, fr, gr, pl, bl, cl, fl, gl, tw, sw, qu*): *problem* $\rightarrow$ `prblm` or **`pblm`**; *between* $\rightarrow$ `btwn` or **`btn`**.
   * Preconsonantal codas (*-mp-, -nt-, -nd-, -nk-, -ns-, -rt-, -rd-, -lt-, -ld-*): *important* $\rightarrow$ `imprt` or **`iprt`**; *world* $\rightarrow$ `wrld` or **`wld`**; *government* $\rightarrow$ `gvrnm` or **`gvn;`**.
2. **Orthographic Clutter (Invisible Tier 2 Forgiveness):**
   * **Medial `h` & silent `gh` in digraphs (`th, sh, ch, gh, ph, wh`):** *through* $\rightarrow$ `thrgh` or **`thr`**; *thought* $\rightarrow$ `thght` or **`tht`**; *machine* $\rightarrow$ `mchn` or **`mcn`**.
   * **Redundant `c` in `ck` and `t` in `tch`:** *block* $\rightarrow$ `blck` or **`blk`**; *watch* $\rightarrow$ `wtch` or **`wch`** *(note: 3-consonant words like **back** still require `bck`, not `bk`, under the 3-Key Safety Floor)*.
3. **Dual-Role English `Y` (Consonant vs. Vowel):**
   * **Initial `Y`** (*yes, you, year*): Always remains the required first key under Law 1 (Initial Letter Invariance).
   * **Non-Initial `Y`** (*system, type, cry, happy, energy*): Because English speakers naturally perceive medial/final `y` either as a consonant or a vowel, the engine accepts **both forms** (with `y` and without `y`) up to the 5-key cap. The canonical orthographic skeleton stays in **Tier 1** (e.g., `sstm`/`stm` vs. `systm`, `enrg` vs. `enrgy`) while the alternative is indexed as a valid **Tier 2 / alias match** so the HUD stays clean without duplicate entries.

#### 6.3. Vowel Disambiguation Strategy (Law 5 — `en`)

English vowel filtering centers on **nuclear (root) vowels** and **silent-E markers**:

* **Nuclear Vowel:** `bt` (**but**) | `bta` / `bat` (**bat**) | `bte` / `bet` (**bet** / **beat**) | `bti` / `bit` (**bit** / **bite**) | `bto` / `bot` (**bot** / **boat**).
* **Silent-E / Long Vowel:** `pln` (**plan**) vs. `plne` (**plane**); `rat` (**rat**) vs. `rate` (**rate**).

#### 6.4. Morphological Operators & Verb Inflections (`en`)

Because English uses all 26 letters heavily across core roots, morphological operators map to **`Caps Lock`** (left-hand prefix, remappable to `Tab`) and the **right-hand punctuation cluster** (`;`, `'`, `,`, `.`), bound to **physical scan codes** so finger ergonomics remain identical across ANSI and ISO boards. Tapped alone in sequential **QWERTY** mode, punctuation keys emit standard punctuation and **`Caps Lock`** retains normal all-caps behavior; pressed inside a **`ChordL1`** chord or arpeggio, they compress affixes:

| Operator Key | Finger | Morphological Role | Compressed Morphemes | Execution Examples |
| --- | --- | --- | --- | --- |
| **`Caps Lock`** *(or `Tab`)* | `L5` (Home Row) | **Negative / Reversal Prefix** | `un-`, `in-`, `im-`, `dis-`, `re-`, `de-`, `-n't` | • `Caps` + `psbl` $\rightarrow$ **impossible**<br>• `Caps` + `knw` $\rightarrow$ **unknown**<br>• `Caps` + `do` $\rightarrow$ **don't** |
| **`;`** | `R5` (Home Row) | **Nominalizer** | `-tion`, `-sion`, `-ment`, `-ance`, `-ence` | • `edc` + `;` $\rightarrow$ **education**<br>• `dvlp` + `;` $\rightarrow$ **development**<br>• `dcs` + `;` $\rightarrow$ **decision** |
| **`'`** | `R5` (Inner Adjacent) | **Adverbial / Abstract State** | `-ly`, `-ness`, `-ity`, `-able`, `-ible` | • `qck` + `'` $\rightarrow$ **quickly**<br>• `hpp` + `'` $\rightarrow$ **happiness**<br>• `scrt` + `'` $\rightarrow$ **security** |
| **`,`** | `R3` (Lower Row) | **Past / Irregular Past** | `-ed` / irregular past | • `wrk` + `,` $\rightarrow$ **worked**<br>• `do` + `,` $\rightarrow$ **did**<br>• `hv` + `,` $\rightarrow$ **had** |
| **`.`** | `R4` (Lower Row) | **Progressive / Agentive / Comp.** | `-ing`, `-er`, `-or`, `-est` | • `wrk` + `.` $\rightarrow$ **working**<br>• `do` + `.` $\rightarrow$ **doing**<br>• `bg` + `.` $\rightarrow$ **bigger / biggest** |

* **Irregular Participles:** Use `,` + `n` (adjacent `R3`+`R2`, encoded on a dedicated 64-bit compound operator flag so it never collides with roots containing `n`) or the natural participle skeleton: `do,n` / `dn` $\rightarrow$ **done**, `tk,n` / `tkn` $\rightarrow$ **taken**, `be,n` / `bn` $\rightarrow$ **been**.
* **Natural Pluralization & 3rd Person (`s`):** Append `s` (`L4` home row) directly (`bks` $\rightarrow$ **books**, `dos` $\rightarrow$ **does**, `hvs` $\rightarrow$ **has**).
* **Compositional Verbs (2-Chord Cadence):** Auxiliaries (`hv`, `be`, `do`) behave as standard 2-key verbs, keeping declarative and question syntax identical: `[hv.]` + `[wrk,]` (**having worked**); `[hv]` + `[you]` + `[wrk,]` (**have you worked**).

#### 6.5. `ChordL2`: Natural English Phrase & Abbreviation Chords (Hold `Space` First + Chord)

`ChordL2` compresses English's highest-frequency pronoun+auxiliary blocks, glue phrases, and everyday abbreviations into single thumb-anchored strikes (single-resolution, no Spacebar Carousel—conflicting entries like `IDK` vs. `DIK` are avoided by keeping the highest-usage entry):

| Category | `ChordL2` Chord | Output Phrase / Abbreviation |
| --- | --- | --- |
| **Pronoun + Auxiliary** | `Space + ihv` / `Space + yhv` | **I have** / **you have** |
| | `Space + iam` / `Space + yre` | **I am** / **you are** |
| | `Space + idnt` / `Space + ihvn` | **I don't** / **I haven't** |
| | `Space + iwld` / `Space + icld` | **I would** / **I could** |
| **Questions** | `Space + dyo` / `Space + hvy` | **do you** / **have you** |
| | `Space + ary` / `Space + cny` | **are you** / **can you** |
| **High-Frequency Glue** | `Space + int` / `Space + oft` | **in the** / **of the** |
| | `Space + ont` / `Space + tth` | **on the** / **to the** |
| | `Space + tb` / `Space + iti` | **to be** / **it is** |
| | `Space + ths` / `Space + thr` | **this is** / **there is** |
| **Connectors & Polite** | `Space + frx` / `Space + asw` | **for example** / **as well as** |
| | `Space + wlt` / `Space + tky` | **would like to** / **thank you** |
| **Common Abbreviations** | `Space + brb` / `Space + omg` | **BRB** / **OMG** |
| | `Space + imo` / `Space + tbh` / `Space + idk` | **IMO** / **TBH** / **IDK** |

#### 6.6. HUD Examples (`en`)

**Example 1 — Monosyllabic Vowel Disambiguation (`bt`):**

```txt
bt

**but**            *bet*              *bit*              *boat*
                   `bte`              `bti`              `bto`
  bat                bite               beat
 `bta`              `btie`             `btea`

```

*(Note: Under Law 3 idempotency, double vowels collapse—so `bto` resolves to **boat** first and surfaces **boot** / **bot** via the Spacebar Carousel.)*

**Example 2 — Morphological Operator Discovery (`dvlp`):**

```txt
dvlp

**develop**        *development*      *developing*       *developed*
                   `dvlp;`            `dvlp.`            `dvlp,`
  developer          developers
 `dvlpr`            `dvlps`

```

---

### 7. Language Profile: Spanish (`es`)

Spanish shares the entire Universal Core (Part I) and diverges in four areas: phonotactic elisions, terminal vowel disambiguation, repurposing low-frequency letters as morphological operators, and Spanish **`ChordL2`** phrase chords. A headline ergonomic benefit in Spanish is **automatic diacritic restoration**—words like *educación*, *rápidamente*, *comió*, and *médico* are emitted with full Unicode accents without dead-key sequences.

#### 7.1. Dactylar & Zipf Examples

* **Zipf Resolution:** Striking `h` + `l` resolves immediately to **hola** (Rank #1); `c` + `n` resolves to **con**, cycling via `Space` to **cine**, **cuna**, **cena**, **cano**.
* **Fingering Examples** *(Spanish UI renders `L`/`R` as `I`/`D`)*:
  * *educación* (`edcK`): `[e/L3, d/L2, c/L1, K/R3]` (`[e/I3, d/I2, c/I1, K/D3]`)
  * *trabajo* (`tbj`): `[t/L2, b/L1, j/R2]` (`[t/I2, b/I1, j/D2]`)

#### 7.2. Phonotactic Elisions (Law 4 — `es`)

In skeletons longer than 3 keys, Spanish applies Universal Sonorant Elision to two consonant classes (respecting the **Universal Rightmost-Elision Rule** when multiple consonants are elidable):

1. **Satellite Liquids (`l`, `r`) in Complex Onsets:** In stop/fricative + liquid clusters (*tr, pr, br, cr, dr, fr, gr, pl, bl, cl, fl, gl*):
   * *trabajo* $\rightarrow$ `trbj` or **`tbj`**
   * *problema* $\rightarrow$ `prblm` or **`pblm`**
2. **Implosive Nasals (`m`, `n`) in Preconsonantal Codas:** Immediately preceding another consonant (*-mp-, -mb-, -nt-, -nd-, -ns-, -nc-*):
   * *importante* $\rightarrow$ `imprt` or **`iprt`**
   * *empezar* $\rightarrow$ `empzr`, **`empz`** *(canonical rightmost elision of trailing `r` at the 5-key cap)*, or `epzr` *(nasal elision)*
   * *constitución* $\rightarrow$ `cnstK` or **`cstK`**

#### 7.3. Vowel Disambiguation Strategy (Law 5 — `es`)

Unlike English's root-vowel focus, Spanish minimal pairs are predominantly governed by **terminal vowels** (grammatical gender, derivation, and verbal inflection):

* **Gender & Derivation:** `cst` (*costo, costa, coste, casta, casto*) $\rightarrow$ `csta` (**costa**) | `csto` (**costo**) | `cste` (**coste**). When a secondary pair shares the same terminal vowel (e.g., *costa* vs. *casta*, *coste* vs. *cesta*), the **most frequent word** emits immediately and the secondary collision is flagged in the **Spacebar Carousel**.
* **Instant Verbal Inflection:** `cm` (*como*) $\rightarrow$ `cmi` (**comí**) | `cmo` (**comió**).

#### 7.4. Morphological Operators (`es`)

In native Spanish vocabulary, `W`, `K`, and non-initial `H` have minimal lexical frequency while sitting under strong fingers. Spanish maps its morphological operators across these **low-frequency letters plus right-hand punctuation** (bound to **physical scan codes** so `R5` home row—`Ñ` on ISO-ES/LATAM or `;` on ANSI—and `,`/`.` stay in the same ergonomic finger positions across layouts):

| Operator Key | Finger | Morphological Role | Compressed Morphemes | Execution Examples |
| --- | --- | --- | --- | --- |
| **`W`** | `L4` (Top Row) | **Negative / Reversal Prefix** | `des-`, `in-`, `im-`, `i-`, `ir-`, `a-` | • `W` + `hcr` $\rightarrow$ **deshacer**<br>• `W` + `psb` $\rightarrow$ **imposible**<br>• `W` + `lgl` $\rightarrow$ **ilegal** |
| **`K`** | `R3` (Home Row) | **Action / Process Nominalizer** | `-ción`, `-sión`, `-miento` | • `edc` + `K` $\rightarrow$ **educación**<br>• `pns` + `K` $\rightarrow$ **pensamiento**<br>• `dvs` + `K` $\rightarrow$ **división** |
| **`H`** *(non-initial)* | `R2` (Home Row) | **Adverbial / Abstract Quality** | `-mente`, `-dad`, `-tad`, `-eza` | • `rpd` + `H` $\rightarrow$ **rápidamente**<br>• `sgr` + `H` $\rightarrow$ **seguridad**<br>• `lbr` + `H` $\rightarrow$ **libertad** |
| **`,`** | `R3` (Lower Row) | **Past / Participle** | `-ó`, `-aba`, `-ía`, `-ado`, `-ido` | • `cnt` + `,` $\rightarrow$ **cantó / cantaba**<br>• `cnt` + `,d` $\rightarrow$ **cantado** |
| **`.`** | `R4` (Lower Row) | **Future / Conditional / Gerund** | `-rá`, `-ría`, `-ndo` | • `cnt` + `.` $\rightarrow$ **cantará / cantaría**<br>• `cnt` + `.n` $\rightarrow$ **cantando** |
| **`Ñ` / `;`** *(Physical `R5`)* | `R5` (Home Row) | **Nominal & Verbal Plural** | `-s`, `-es`, `-mos`, `-aron`, `-ieron` | • `cs` + `Ñ` $\rightarrow$ **casas**<br>• `cnt` + `Ñ` $\rightarrow$ **cantamos**<br>• `cnt` + `,Ñ` $\rightarrow$ **cantábamos** |

* **Disambiguation of Dual-Role Letters & `Ñ` (64-Bit Schema):** In the 64-bit bitmask, root graphemes (including Spanish **`Ñ`** in words like *niño*, *año*, *mañana*, *español*) occupy dedicated grapheme bits separate from operator flags. Positional extraction distinguishes initial `H` (*hola*) from non-initial `H` (*-mente*), initial `W` prefix (*deshacer*) from loanwords (*wifi*, typed normally or matched by exact root), and encodes compound operators (`,d`, `.n`) on dedicated operator flags so they never collide with roots containing `d` or `n`.
* **Compound Chaining:** `W` (*des-*) + `frt` (*fortun-*) + `H` (*-mente*) $\rightarrow$ **`WfrtH`** = **desafortunadamente** (18 letters compressed into 5 keys).

#### 7.5. `ChordL2`: Natural Spanish Phrase Chords (Hold `Space` First + Chord)

`ChordL2` compresses Spanish's most frequent prepositional chains, connectors, and verbal periphrases (single-resolution, no Spacebar Carousel):

| Category | `ChordL2` Chord | Output Phrase |
| --- | --- | --- |
| **Prepositional Chains** | `Space + dla` / `Space + dls` | **de la** / **de los** |
| | `Space + enq` / `Space + enel` | **en que** / **en el** |
| | `Space + prq` / `Space + pqu` | **por qué** / **para que** |
| | `Space + qse` / `Space + ql` | **que se** / **que el** |
| **Verbal Periphrases** | `Space + tgq` / `Space + vma` | **tengo que** / **vamos a** |
| | `Space + hq` / `Space + nse` | **hay que** / **no sé** |
| | `Space + pdm` / `Space + qro` | **podemos** / **quiero que** |
| **Discourse Connectors** | `Space + pej` / `Space + smb` | **por ejemplo** / **sin embargo** |
| | `Space + apd` / `Space + esd` | **a pesar de** / **es decir** |
| | `Space + prt` / `Space + adq` | **por lo tanto** / **además de que** |
| **Conversational** | `Space + prf` / `Space + mcg` | **por favor** / **muchas gracias** |
| | `Space + dnd` / `Space + qtl` | **de nada** / **qué tal** |

#### 7.6. HUD Examples (`es`)

**Example 1 — Terminal Vowel Disambiguation with Carousel Flagging (`cst`):**

```txt
cst

**costo**          *costa*             *coste*
                   `csta`              `cste`
  casta             casto               cesta
 `csta + Space`    `csto + Space`      `cste + Space`

```

*(Vowels narrow directly to the highest-frequency match—`csta` $\rightarrow$ **costa**, `cste` $\rightarrow$ **coste**—while secondary vowel collisions like **casta**, **casto**, and **cesta** are flagged for one-tap Spacebar Carousel access.)*

**Example 2 — Root + Morphological Operators (`edc`):**

```txt
edc

**educar**         *educación*         *educado*
                   `edcK`              `edc,`
  edición           educativo
 `edcn`            `edcv`

```

---

### 8. Extending to New Languages

To add a new language (e.g., French `fr`, German `de`, Portuguese `pt`) to this specification, append a new **Language Profile** section following this 6-part schema without modifying Part I:

1. **Dactylar, Zipf & Short-Word Strategy:** Top-rank collision examples, localized finger notation (if applicable), and how short monosyllables are handled.
2. **Phonotactic Elisions (Law 4):** Universal sonorant clusters (`l, r, m, n`), rightmost-elision examples, and any language-specific orthographic clutter reductions above the 3-key safety floor.
3. **Vowel Disambiguation Strategy (Law 5):** Primary disambiguation role (root/nuclear vs. terminal/inflectional).
4. **Morphological Operators:** Key-to-morpheme table (repurposing unused letters or physical scan-code punctuation/`Caps Lock`) plus chaining and pluralization rules.
5. **`ChordL2` Phrase & Abbreviation Chords:** Curated list of high-frequency phrases, abbreviations, auxiliaries, and connectors triggered via holding `Space` first + chord (single-resolution, no sustain).
6. **HUD Examples:** Representative 3-row / 3-tone HUD blocks illustrating vowel disambiguation, morphological operators, and visual-only Row 3 discovery neighbors.
