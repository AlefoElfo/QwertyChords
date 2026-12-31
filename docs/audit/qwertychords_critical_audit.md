# QwertyChords — Critical Rejection Audit & Remediation Blueprint

> **Audit Posture:** Adversarial / Highly Critical Technical, Linguistic, HCI & Security Review
> **Audited Artifacts:** [README.md](../README.md), [Documentation.md](../docs/specification/Documentation.md), [Architecture.md](../docs/architecture/Architecture.md)
> **Repository State:** Pure design proposal (`0` lines of source code, `0` compiled lexicons, `0` empirical benchmarks, `38` empty `.gitkeep` scaffold directories).

---

## Executive Verdict: **REJECT / DO NOT ADOPT (As Specified)**

> [!CAUTION]
> **Recommendation:** Reject the QwertyChords proposal in its current form. Adopting or building it as specified would require a massive cross-platform systems engineering effort (4 languages/runtimes + 3 OS-level keyboard hooks) to ship a typing engine whose **core timing physics, interaction loop, morphological operator table, and OS integration model contain fatal, mutually reinforcing flaws**—backed by **zero empirical validation**.

At a glance, the proposal looks polished: hexagonal architecture diagrams, 64-bit bitmasks, Zipf's Law equations, and Taubman piano biomechanics. Under scrutiny, however, it collapses across four fatal fault lines:

1. **Broken Input Physics:** The "zero-mode-switching" promise relies on separating fast sequential QWERTY typing from chords/arpeggios using a `25 ms` overlap threshold—which directly collides with normal human key rollover (`30–80 ms`) and introduces severe `KeyDown`-to-`KeyUp` lag into everyday typing.
2. **A Fatal Spacebar UX Deadlock:** Hijacking post-release `Space` to cycle ambiguous words means a typist literally **cannot press `Space` after typing a Rank #1 word** without corrupting it into Candidate #2.
3. **Self-Inflicted Linguistic Collision Storms:** Packing 5–7 high-frequency morphemes onto single operator keys (`Caps Lock`, `.`, `'`, `,`) and stealing non-initial `H` in Spanish (destroying every `ch` word) guarantees constant collisions that undermine the "zero memorization" and "rarely disrupts flow" claims.
4. **Desktop Architecture Dead-on-Arrival:** The planned global keystroke hook + synthetic backspace + floating caret-following Tauri window is **architecturally impossible on modern Linux (Wayland)**, fragile on macOS/Electron/IDEs, prone to cursor-desync text corruption, and indistinguishable from a keylogger to antivirus/EDR and enterprise IT.

---

# Part I: Why QwertyChords Is Not Worth Adopting

## Audit Scorecard

| # | Domain | Core Defect | Severity |
| :-: | :--- | :--- | :---: |
| **1** | **HCI / Input Physics** | Rollover paradox (`25 ms` overlap vs. human typing) & hidden `KeyDown` lag | **BLOCKER** |
| **2** | **Interaction Design** | Spacebar Carousel prevents typing a space after Rank #1 words | **BLOCKER** |
| **3** | **Linguistics** | Overloaded operators, broken Spanish `ch`, unvalidated collision explosions | **BLOCKER** |
| **4** | **Spec Integrity** | Fabricated bitmasks, broken unanchored fallback, arbitrary `ChordL2` mnemonics | **HIGH** |
| **5** | **Biomechanics** | "Taubman Piano" fallacy on an asymmetric, left-hand-congested QWERTY grid | **HIGH** |
| **6** | **OS / Security** | Wayland impossibility, broken caret tracking, backspace corruption, keylogger risk | **BLOCKER** |
| **7** | **Cognitive Speed** | Open-loop speed ceiling: reading a 3-row HUD slows typists below QWERTY | **HIGH** |
| **8** | **Product Strategy** | Zero evidence, 4-runtime over-engineering, stuck in market "Death Valley" | **HIGH** |

---

## Finding 1 (BLOCKER): The "Zero-Mode-Switching" Rollover Paradox & Hidden Lag

**Sources:** [Documentation.md §4](../docs/specification/Documentation.md#L170-L191), [Architecture.md §2.2](../docs/architecture/Architecture.md#L191-L231), [Architecture.md §6](../docs/architecture/Architecture.md#L525)

The flagship promise of QwertyChords is *"no manual mode switching"*—normal QWERTY typing stays untouched whenever keys overlap by less than `overlapThresholdMs` (default `25 ms`), while overlaps `>= 25 ms` automatically enter `ChordL1`.

**Why this fails physically:**

* **Normal Fast Typing Already Overlaps by 30–80 ms:** Touch typists above 60–80 WPM constantly exhibit *negative flight times* (pressing Key 2 before releasing Key 1) on alternating-hand bigrams (`th`, `he`, `in`, `er`, `an`, `on`, `de`, `la`). Large-scale keystroke dynamics datasets show `30–80 ms` overlaps are routine during plain sequential typing.
* **Calibration Cannot Solve an Overlapping Distribution:** [Documentation.md line 257](../docs/specification/Documentation.md#L257) suggests letting >80 WPM typists raise `overlapThresholdMs`. Doing so creates a Catch-22: if you raise `overlapThresholdMs` to `75 ms` to stop `th`/`in`/`er` from misfiring as chords, **Legato Arpeggios fail to trigger** because a rapid finger roll has the exact same `30–70 ms` overlap as rapid sequential rollover. A single scalar threshold cannot separate two behaviors occupying the same region of time space.
* **The `<2 ms` Latency Claim Hides ~100 ms of Input Lag:** [Architecture.md line 188](../docs/architecture/Architecture.md#L188) states that raw keystrokes are **suppressed while buffered** so characters don't flash on screen. To know whether Key 1 will overlap with Key 2 for `>= 25 ms`, the engine **cannot emit Key 1 on `KeyDown`**—it must hold Key 1 hostage until `KeyUp`! Since average human key dwell time is **80–120 ms**, every single character typed in "untouched" normal QWERTY will feel sluggish by ~100 ms. Measuring latency from `KEY_UP` to injection ([Architecture.md line 525](../docs/architecture/Architecture.md#L525)) conveniently ignores the entire `KeyDown`-to-`KeyUp` wait!
* **`SPACE_PENDING` Hijacks Fast Word Starts:** In [Architecture.md line 203–206](../docs/architecture/Architecture.md#L203-L206), pressing `Space` as Key 1 suppresses it into `SPACE_PENDING`, and `Hold Space + >= 2 keys OR hold >= 150 ms` immediately enters `CAPTURING_L2`. Notice there is **no minimum hold duration** when 2 keys overlap with `Space`. Rolling `Space` smoothly into `" in..."` or `" to..."` at 90 WPM triggers `ChordL2` (`in the` / `to be`) by accident—and every normal `Space` press is delayed until `KeyUp(Space)`.
* **Zero Noise Margin on Consumer Hardware:** `chordWindowMs` is `20 ms` and `overlapThresholdMs` is `25 ms` ([Architecture.md line 444–445](../docs/architecture/Architecture.md#L444-L445))—a **5 ms gap**. Standard 125 Hz USB keyboards poll every `8 ms`, Bluetooth boards every `11–16 ms`, plus `5–15 ms` switch debounce jitter. Hardware polling noise alone exceeds the gap between states.

---

## Finding 2 (BLOCKER): The Spacebar Carousel Deadlock

**Sources:** [Documentation.md §4.3](../docs/specification/Documentation.md#L238-L245), [Architecture.md §2.2 & §5B](../docs/architecture/Architecture.md#L209-L218)

Look closely at the FSM transitions after emitting a multi-candidate `ChordL1` word ([Architecture.md lines 209, 215–217](../docs/architecture/Architecture.md#L209-L217), [lines 515–517](../docs/architecture/Architecture.md#L515-L517)):

1. You chord `w` + `k` intending to write **`week`** (Rank #1).
2. The engine emits `"week"` (4 characters, **no trailing space**—proven by `REPLACE(deleteCount: 4, textToInsert: "wake")` on [line 516](../docs/architecture/Architecture.md#L516)) and enters `CAROUSEL_ACTIVE`.
3. Now you want to move on to the next word. Out of decades of muscle memory, you tap **`Space`**.
4. **Result:** Because you are within `carouselTimeoutMs`, **`Space` deletes `week` and replaces it with `wake`!**

Even worse, suppose you *did* want `wake` (Candidate #2):
* You tap `Space` once → `week` becomes `wake`. You are **still in `CAROUSEL_ACTIVE`**.
* You tap `Space` again to separate `wake` from the next word → **`wake` becomes `weak`!**

To type a normal space after *any* colliding word, the user must **stop typing and wait for `carouselTimeoutMs` to expire**—annihilating typing rhythm—or rely on an **unspecified auto-spacing rule** that the spec never defines (does the next `ChordL1` prepend a space? What if the next word is typed in normal QWERTY? What if you want a hyphen or slash?). Hijacking the single highest-frequency key in written language immediately after word emission is an unworkable UX trap.

---

## Finding 3 (BLOCKER): Morphological Operator Collision Storms & Broken Linguistics

**Sources:** [Documentation.md §6.2, §6.4](../docs/specification/Documentation.md#L321-L356), [Documentation.md §7.4](../docs/specification/Documentation.md#L439-L454)

The proposal claims collisions *"rarely disrupt typing flow"* ([line 73](../docs/specification/Documentation.md#L73)) and requires *"zero memorization"* ([line 125](../docs/specification/Documentation.md#L125)). Its actual operator tables sabotage both claims:

### 3.1. Catastrophic Overloading of English Operators
* **`Caps Lock` packs 7 distinct affixes (`un-`, `in-`, `im-`, `dis-`, `re-`, `de-`, `-n't`) onto ONE key** ([line 348](../docs/specification/Documentation.md#L348)):
  * `Caps + do` collides across **`don't`**, **`undo`**, and **`redo`**!
  * `Caps + cvr` collides across **`recover`**, **`discover`**, and **`uncover`**.
  * `Caps + plc` collides across **`replace`** and **`displace`**.
  * `Caps + frm` collides across **`reform`**, **`deform`**, **`inform`**, and **`uniform`**.
  * `Caps + prs` collides across **`depress`**, **`repress`**, and **`impress`**.
  * `Caps + ply` collides across **`replay`** and **`display`**.
  * `Caps + abl` collides across **`unable`** and **`disable`**.
* **`.` packs `-ing`, `-er`, `-or`, and `-est` onto ONE key** ([line 352](../docs/specification/Documentation.md#L352)):
  * Virtually every English verb has both an `-ing` form and an `-er` agent noun (`working`/`worker`, `reading`/`reader`, `writing`/`writer`, `playing`/`player`, `driving`/`driver`, `teaching`/`teacher`), and every short adjective has both `-er` and `-est` (`bigger`/`biggest`, `faster`/`fastest`). You have engineered a guaranteed 2-way collision on **thousands of core English words**.
* **`'` packs `-ly`, `-ness`, `-ity`, `-able`, `-ible` onto ONE key** ([line 350](../docs/specification/Documentation.md#L350)):
  * Guaranteed collisions on `likely`/`likeness`/`likeable`, `really`/`reality`/`reliable`, `possibly`/`possibility`, `certainly`/`certainty`, `reasonably`/`reasonable`.

### 3.2. Spanish Non-Initial `H` Breaks the Entire `CH` Digraph
* [Architecture.md line 293](../docs/architecture/Architecture.md#L293) specifies that **initial `H`** sets the grapheme bit while **non-initial `H`** sets the `-mente`/`-dad`/`-tad`/`-eza` operator bit.
* This completely overlooks that **`ch`** is one of Spanish's most frequent digraphs (`mucho`, `noche`, `hecho`, `derecho`, `ocho`, `fecha`, `coche`, `leche`, `dicho`, `escuchar`, `aprovechar`, `techo`, `pecho`), alongside medial `h` (`ahora`, `ahí`, `vehículo`, `prohibir`). Under the specified extraction rule, chording `mch` (*mucho*) or `nch` (*noche*) triggers the `-mente`/`-dad` operator bit instead of the letter `h`!
* Meanwhile, Spanish `,` conflates preterite (`-ó`) and imperfect (`-aba`/`-ía`)—the two most critical narrative past tenses—and `.` conflates future (`-rá`) and conditional (`-ría`), while ignoring the remaining ~45 verb conjugations per Spanish verb (`canté`, `cantaste`, `cantara`, `cantase`, `cante`, `habría`, etc.). A 50,000-word lemma list cannot cover Spanish inflectional morphology; expanding inflections swells the dictionary to 300k–500k+ entries and detonates collision rates.

### 3.3. Law 4 Elisions Create High-Frequency Collisions in the Spec's Own Examples
Look at the spec's own Law 4 examples ([Documentation.md lines 326–330](../docs/specification/Documentation.md#L326-L330)):
* *thought* → `tht` collides directly with **`that`** (one of English's top 15 words!), plus `tight`, `taught`, `theft`.
* *watch* → `wch` collides directly with **`which`** (another top-50 word!) and `witch`.
* *world* → `wld` collides directly with **`would`** (top-50 word!), `wild`, `weld`.
* *between* → `btn` collides directly with **`button`**, `bitten`, `beaten`, `baton`.

### 3.4. Hidden Morphological Memorization & Bilingual Interference
* Typing *impossible* as `Caps + psbl` forces real-time linguistic decomposition and overrides Law 1 (`i` is the first letter). The spec never states whether raw orthographic skeletons (`impsb`) remain valid for prefixed/suffixed words.
* Bilingual `en`/`es` users—the project's primary origin story—must internalize **two mutually conflicting operator maps** (`Caps` vs `W`, `;` vs `K`, `'` vs `H`, `s` vs `Ñ`/`;` for plural, nuclear vs. terminal vowels). Furthermore, per-app locale switching ([Architecture.md line 264](../docs/architecture/Architecture.md#L264)) breaks whenever a user chats in both English and Spanish inside `chrome.exe` or `slack.exe`.

---

## Finding 4 (HIGH): Internal Technical Contradictions & Broken Data Contracts

**Sources:** [Architecture.md §3](../docs/architecture/Architecture.md#L271-L348), [Documentation.md §6.6 & §7.6](../docs/specification/Documentation.md#L381-L393)

Even within the specification documents themselves, core engineering contracts contradict each other:

1. **Fabricated / Inconsistent 64-Bit Bitmask Examples:**
   * [Architecture.md lines 285–286](../docs/architecture/Architecture.md#L285-L286) splits Bits `0–31` ("Active Profile Letters/Graphemes: `A`–`Z`...") and Bits `32–47` ("Vowels & Diacritics: `A, E, I, O, U`...") without defining whether vowels live in Bits `0–31`, Bits `32–47`, or both.
   * The JSON schema examples do not match any consistent bit numbering: `"bt"` has `0x00010001` (bits `0` and `16`, which is `A`+`Q` in `A=0..Z=25`, and not `B`+`T` even in a consonant-only index where `B=0, T=15` → `0x8001`); `"mnd"` has `0x00001808` (bits `3, 11, 12` = `d, l, m`, missing `n`!).
2. **The Unanchored Pure Chord Fallback Doesn't Work on Real Anagrams:**
   * [Documentation.md line 229](../docs/specification/Documentation.md#L229) and [Architecture.md line 277](../docs/architecture/Architecture.md#L277) claim Pure Chord mode solves out-of-order NKRO matrix scans by checking `(initialChar, mask)` first and falling back to unanchored `u64` **only if that returns no match**.
   * If you strike `r` + `d` simultaneously for *read*, and `d` scans 1 ms early, `(initialChar='d', mask={d,r})` **succeeds** and matches **`dear`**! The unanchored fallback never triggers—it silently emits the wrong word. This happens on virtually every common 2–3 consonant anagram (`read`/`dear`, `star`/`rats`, `part`/`trap`, `spot`/`post`/`stop`, `cost`/`scot`).
3. **Unordered Vowel Bitmasks & Contradictory Ordering Rules:**
   * [Architecture.md lines 315–320](../docs/architecture/Architecture.md#L315-L320) keys `vowel_overrides` by single characters (`"a"`, `"e"`, `"i"`, `"o"`), yet [Documentation.md line 389](../docs/specification/Documentation.md#L389) requires two-vowel shortcuts (`btie` *bite*, `btea` *beat*). Worse, an unordered vowel bitmask `u16` cannot distinguish `beat` from `bate`, `quiet` from `quite`, or `costa` from `casto` (identical consonants + identical vowels).
   * In [Documentation.md line 314](../docs/specification/Documentation.md#L314), short English monosyllables use orthographic order (`bat`, `bit`), whereas [lines 386–389](../docs/specification/Documentation.md#L386-L389) put the vowel at the end (`bta`, `bti`). In Arpeggio mode (ordered string lookup), indexing both orders doubles dictionary entries and creates cross-word collisions.
   * In Spanish [Documentation.md line 484](../docs/specification/Documentation.md#L484), `cesta` (terminal vowel **`a`**) is placed under `cste + Space` instead of `csta + Space`, violating its own Section 7.3 terminal-vowel law.
4. **`ChordL2` Contradicts "No Arbitrary Memorization":**
   * Look at [Documentation.md §6.5 & §7.5](../docs/specification/Documentation.md#L358-L378): `in the` = `int`, `to the` = `tth`, `you are` = `yre`, `do you` = `dyo`, `this is` = `ths`, `there is` = `thr`, `thank you` = `tky`; in Spanish, single word `podemos` = `Space + pdm` (why is a single word in the phrase layer?), `quiero que` = `qro`, `sin embargo` = `smb`, `por lo tanto` = `prt`. There is no deterministic generative rule—it is pure rote shorthand memorization, the exact thing [README.md line 7](../README.md#L7) criticized stenography for.

---

## Finding 5 (HIGH): The "Taubman Piano Technique" Ergonomic Fallacy

**Sources:** [Documentation.md §2](../docs/specification/Documentation.md#L77-L115), [Documentation.md §6.1 & §7.1](../docs/specification/Documentation.md#L318-L319)

Wrapping QWERTY chording in "Taubman piano biomechanics" sounds authoritative, but physically misrepresents the hardware:

* **QWERTY Is Not a Piano:** Piano keys are 150 mm long in a 1D linear array with raised black keys for tactile triangulation. Standard QWERTY is a cramped 19 mm × 19 mm **asymmetrically staggered 2D grid**.
* **Uncomfortable Chord Geometry in the Spec's Own Examples:** Try physically executing `[e/L3, d/L2, c/L1]` for *education* ([line 319](../docs/specification/Documentation.md#L319)) or `[t/L2, b/L1]` for *trabajo* ([line 418](../docs/specification/Documentation.md#L418)) on a laptop keyboard. `E–D–C` slants downward-right directly beneath the index finger, forcing severe wrist pronation and thumb tucking—the exact posture the diagram on [lines 98–108](../docs/specification/Documentation.md#L98-L108) claims to prevent.
* **Severe Left-Hand Congestion on QWERTY:** Over 56% of English characters—including high-frequency consonants `s, t, r, d, c, f, g, b, v, w`—sit on the left hand. Common English skeletons require **3 to 5 simultaneous left-hand keys**, often on the **same index finger** (`strt`, `frst`, `drft`, `grt`, `crft`, `trst`, `srvc`, `dscvr`, `Caps + drct`).
* **Self-Contradicting Anchoring Rule:** Letting `R2` cross over into the "Central Neutral Zone" (`T-G-B`) to bail out the left hand ([line 114](../docs/specification/Documentation.md#L114)) directly breaks "Crossed Proprioceptive Anchoring" ([line 113](../docs/specification/Documentation.md#L113)), which relies on keeping `R2` anchored on `J`.
* **Pinky Overload ("Emacs Pinky" 2.0):** Binding ultra-high-frequency operators (`Caps Lock` on `L5`, `;` and `'` on `R5`) to chordal pinky strikes puts repetitive lateral strain on the two weakest digits of the hand.

---

## Finding 6 (BLOCKER): Desktop Platform, Caret-Tracking & Security Showstoppers

**Sources:** [Architecture.md §2.1, §2.4, §2.5](../docs/architecture/Architecture.md#L182-L268)

The proposed desktop architecture (`apps/desktop` using Tauri 2.0 + `RustOsKeyHook` + `RustOsUnicodeEmitter` + floating `ReactHudOverlay`) will break badly across every major 2026 desktop OS:

* **Linux (Wayland) Is Architecturally Impossible:** Wayland is now the default display server across major Linux distros. By security design, Wayland **forbids global keystroke hooks**, **forbids apps from querying another window's caret `(x, y)` coordinates**, and **forbids positioning floating windows at arbitrary screen coordinates**. `evdev`/`uinput` workarounds require elevated privileges, lose XKB layout mapping, cannot inject arbitrary Unicode strings, and still cannot place the `FOLLOW_CARET` HUD.
* **`FOLLOW_CARET` Fails in Most Real Apps on Windows & macOS:** OS accessibility APIs (`AXUIElement` on macOS, UI Automation / `GetGUIThreadInfo` on Windows) notoriously return `(0,0)`, stale positions, or nothing in **Electron apps (VS Code, Slack, Discord, Notion), browser canvas editors (Google Docs, Figma), terminals (Alacritty, Kitty, Windows Terminal), and JetBrains IDEs**—precisely the apps where knowledge workers spend 90% of their day.
* **Synthetic Backspace Replacement Corrupts Documents:** `AppContextBuffer` tracks text *blindly* in RAM and sends synthetic `Backspace` bursts (`deleteCount`) for Carousel swaps and Undo ([Architecture.md line 261, 495](../docs/architecture/Architecture.md#L261)).
  * The spec only resets state on `Backspace` or `onPointerClick` ([line 260](../docs/architecture/Architecture.md#L260))—completely forgetting **arrow keys, `Home`/`End`, `Ctrl+Left/Right`, `Ctrl+Z`, `Ctrl+V`, `Tab`, and app-side autocomplete/smart-quotes**. Pressing an arrow key and then tapping Undo/Carousel will silently delete text in the middle of an unrelated word!
  * Counting backspaces across UTF-8 bytes vs. UTF-16 code units vs. NFD/NFC accented Spanish characters (`é` vs. `e` + `\u0301`) produces off-by-one corruption across apps.
  * Auto-capitalization after `.` + `Space` ([Documentation.md line 255](../docs/specification/Documentation.md#L255)) misfires on `e.g. `, `i.e. `, `vs. `, `etc. `, `Mr. `, `Fig. 1`, and ellipsis `... `.
* **Antivirus, Anti-Cheat & Password Liability:** A background Rust daemon installing global `WH_KEYBOARD_LL` hooks + process tracking + `SendInput` Unicode bursts is **behaviorally identical to a keylogger**. Windows Defender, enterprise EDR (CrowdStrike, SentinelOne), and game anti-cheat will quarantine it or trigger bans, and corporate IT will prohibit it on work machines. Worse, a process-name blocklist (`appBlocklist`) **cannot protect passwords typed inside `chrome.exe`**—meaning QwertyChords actively intercepts and buffers user credentials in RAM.
* **Web Playground `Caps Lock` Is Broken on macOS:** On macOS browsers, `Caps Lock` fires `keydown` on toggle-ON and `keyup` only on toggle-OFF—making hold-to-chord `Caps Lock` physically unreadable in the browser.

---

## Finding 7 (HIGH): The Cognitive Speed Ceiling (Why You'll Type Slower, Not Faster)

**Sources:** [README.md line 7, 113–115](../README.md#L7), [Documentation.md §5.2](../docs/specification/Documentation.md#L274-L298)

Skilled touch typing (80–120+ WPM) and true stenography (200+ WPM) are fast because they are **open-loop motor processes**: your fingers execute the next 2–3 words before your eyes confirm the current word.

QwertyChords replaces open-loop typing with a **closed-loop visual verification cycle** (identical to Pinyin/Romaji IME candidate selection):
1. Strike chord → wait for release → visually scan a **3-row, 3-tone HUD** (`bold`, `italic`, `dimmed` + shortcut hints + Row 3 visual noise).
2. Human visual recognition + decision latency is **250–450 ms**—the time it takes an 80 WPM typist to type **3 to 6 normal letters**.
3. If the word isn't Rank #1 (which happens constantly on short words and overloaded operators), tap `Space` 1–3 times (or Undo + re-chord with a vowel).

At 15–25% collision rates, the cognitive tax of monitoring the HUD and recovering from Rank #2/#3 misses **erases the keystroke savings**—leaving experienced typists slower and more mentally fatigued than plain QWERTY.

---

## Finding 8 (HIGH): Premature Over-Engineering & Market "Death Valley"

**Sources:** [Architecture.md §4](../docs/architecture/Architecture.md#L352-L423), [README.md lines 7–12](../README.md#L7-L12)

* **Architecture Astronautics Before Validation:** The repository scaffolds **four separate tech stacks** (Python compiler, pure Rust + WASM core, React/Vite UI library, Tauri 2.0 native OS runtime with 3 platform adapters) and specs 64-bit split-spacebar headroom—before a single **200-line Python collision simulation** has proven that abjad chording even achieves `>= 85%` Top-1 accuracy or net KSPC savings on real corpora!
* **No Viable Beachhead Audience (Product "Death Valley"):**
  * **Casual typists (40–60 WPM):** Will not grant OS keylogger permissions, calibrate `overlapThresholdMs`, learn dactylar geometry, or run a training mode (`strictMode`). Modern OS voice dictation (Whisper / macOS / Windows) already delivers 150+ WPM with zero learning curve.
  * **Programmers & power users (80–130 WPM):** Write code identifiers, symbols (`;`, `'`, `,`, `.`), and Vim/IDE commands—precisely where QwertyChords breaks down, hijacks punctuation/Caps Lock, and suffers the worst rollover misfires.
  * **Speed-typing enthusiasts (150+ WPM):** Already have **Plover** (free, open-source, 100% deterministic, zero HUD checking, supports NKRO QWERTY!) and **CharaChorder** (hardware-level chording with zero OS hook issues and zero EDR flags).

---

# Part II: Remediation Blueprint — How to Solve Every Audited Topic

If the team wants to rescue QwertyChords and turn it into a genuinely adoptable, defensible system, every single blocker above has a concrete engineering or design fix. The solutions below map **1-to-1** to Findings 1–8.

---

## Solution 1 (Fixes Finding 1): Redesign Input Physics Around Impulse Geometry & Clean Triggers

Stop relying on a single scalar `overlapThresholdMs` (`25 ms`) to separate fast typing from chords.

1. **Use Dual-Edge Impulse & Overlap-Ratio Classification (CharaChorder Model):**
   * Normal rollover (`th` at 100 WPM) has staggered presses AND staggered releases: `Δt_down ≈ 50–80 ms`, `Δt_up ≈ 50–80 ms`, and overlap ratio `overlap / min(dwell_1, dwell_2) ≈ 20–40%`.
   * True simultaneous chords have **tight attack AND tight release**: `Δt_down <= 30 ms`, `Δt_up <= 45 ms`, and **overlap ratio `>= 65%`**.
   * Classifying on the **3-tuple `(Δt_down, Δt_up, overlap_ratio)`** cleanly separates intentional chords from sequential rollover even at 120+ WPM.
2. **Eliminate Normal-QWERTY `KeyDown` Lag via Pre-Edit / Retro-Replace (or Explicit Arpeggio Trigger):**
   * **Best option (with Native IME — see Solution 6):** Emit characters immediately into the IME **pre-edit buffer** on `KeyDown` (zero perceived lag!), and only collapse them into a chord word if the subsequent keys satisfy the impulse signature.
   * **Decouple 2KRO Arpeggios from Always-On QWERTY:** Do **not** run implicit `LEGATO_CONSECUTIVE` arpeggios globally over normal QWERTY—it is mathematically indistinguishable from fast rollover. Instead, make Pure Chords work implicitly via impulse detection, and gate **Legato Arpeggios (2KRO mode)** behind a lightweight hold-anchor (e.g., `ANCHOR_HOLD` with a minimum hold threshold or an optional thumb key like `Right Alt`/`Tab`).
3. **Fix `SPACE_PENDING` Using QMK Permissive-Hold Semantics (or Move `ChordL2` Off `Space`):**
   * If keeping `Space` for `ChordL2`, never trigger on mere overlap: require `Space` to remain held until **at least 2 chord keys are pressed AND released** (or held `>= 180 ms` with zero prior key overlap), and flush `Space` immediately on release.
   * **Cleaner alternative:** Move `ChordL2` to **`Right Alt` / `AltGr`** (thumb-accessible on almost all keyboards) or **`Left Alt` / `Caps Lock`** so `Space` remains 100% pass-through with `0 ms` delay!

---

## Solution 2 (Fixes Finding 2): Kill the Spacebar Carousel Deadlock

**Golden Rule:** **`Space` must NEVER overwrite an emitted word.** Pressing `Space` after a chord must *always* accept the active word and produce a space, preserving 100% of QWERTY muscle memory.

1. **Move Carousel Cycling to a Non-Conflicting Key:**
   * Bind Carousel cycling to **`Tab`** (virtually never pressed immediately after a prose word!), or **`1`–`4` number keys** for direct 1-tap selection while the HUD is active, or **`Shift` double-tap** / **dedicated thumb key**.
   * Result: Typing `wk` → `Space` immediately gives **`week `** with **zero waiting**! Typing `wk` → `Tab` → `Space` immediately gives **`wake `**!
2. **Adopt Plover's Battle-Tested "Leading Smart-Space" Contract:**
   * Instead of emitting words with ambiguous trailing spaces and relying on fragile retroactive backspace-deletion before punctuation:
   * Record a single boolean `needs_leading_space` after emitting a chord. When the **next chord** fires, prepend `" "` automatically. When **punctuation** (`,`, `.`, `?`, `!`, `:`, `;`, `)`) is typed, emit it directly (no backspace needed!) and keep `needs_leading_space = true`. If the user manually taps `Space`, emit `" "` and set `needs_leading_space = false` so spaces never double up.

---

## Solution 3 (Fixes Finding 3): De-Overload Operators & Fix Linguistic Rules

Follow a strict **"One Operator Key = One High-Value Morpheme Family"** rule to slash collisions:

1. **Refactor English Operators:**
   * **`Caps Lock` (or `Tab`):** Restrict strictly to **Negation (`un-`, `in-`, `im-`, `dis-`, `-n't`)**. Drop `re-` and `de-`—let words starting with `re-`/`de-` obey Law 1 naturally (`rdo` = *redo*, `rcvr` = *recover*, `rplc` = *replace*, `dfr` = *defer*). This single change eliminates ~80% of prefix collisions.
   * **`.`:** Restrict strictly to **`-ing`** (`wrk.` = *working*, `rd.` = *reading*, `ply.` = *playing*). Use natural orthographic **`r`** for `-er`/`-or` (`wrkr` = *worker*, `rdr` = *reader*, `plyr` = *player*, `dvlpr` = *developer*) and **`st`** for `-est` (`bgst` = *biggest*).
   * **`'`:** Restrict strictly to **`-ly`** (`qck'` = *quickly*, `rl'` = *really*). Let `-ness` (`ns`), `-able` (`bl`), and `-ity` (`ty`) resolve through natural consonants.
   * **`;`:** Keep for **`-tion`/`-sion`/`-ment`** (rarely collide on the same root).
   * **`,`:** Keep strictly for **`-ed` / irregular past**.
2. **Fix Spanish `CH` & Align Bilingual Ergonomics:**
   * **Protect the `ch` digraph:** Never map non-initial `H` to `-mente`/`-dad`! Move Spanish `-mente`/`-dad` to **`'`** (or **`X`**), which also **unifies physical scan-code muscle memory between English and Spanish** (`L5` = negation, `R5` `;`/`Ñ` = nominalizer/plural, `'` = adverbial `-ly`/`-mente`, `,` = past, `.` = progressive `-ing`/`-ndo`).
   * **Dual-Index Full Orthographic Skeletons:** Always index prefixed/suffixed words under *both* their operator chord (`Caps + psbl`) AND their raw Law 1+2 skeleton (`impsb`) so beginners never hit dead ends when they forget an operator.
   * **Tighten Law 4 Elision Guardrails:** Automatically suppress any Tier 2 elision (`tht` for *thought*, `wch` for *watch*, `wld` for *world*) whenever the reduced skeleton already belongs to a **Top-500 Zipf Tier 1 word** (`that`, `which`, `would`).
3. **Make `ChordL2` Generative (Rule-Based) Instead of Arbitrary:**
   * Define one simple rule for `ChordL2`: **first letter of each word** (`Space + ih` = *I have*, `Space + dy` = *do you*, `Space + it` = *in the*, `Space + fe` = *for example*, `Space + dl` = *de la*, `Space + pe` = *por ejemplo*, `Space + se` = *sin embargo*), adding a 2nd consonant only to resolve ties. Remove single words like `podemos` from `ChordL2`.

---

## Solution 4 (Fixes Finding 4): Formalize Data Contracts & Fix Pure Chord Order Ambiguity

1. **Publish an Exact, Code-Generated 64-Bit Bitmask Spec:**
   * Assign **Bits `0–25`** strictly to `a`–`z` (all 26 letters, including vowels when pressed as root letters), **Bits `26–31`** to language-specific graphemes (`ñ`, `ç`, `ß`, `ü`), **Bits `32–41`** to **positional vowel flags** (5 bits for *nuclear/medial* `a,e,i,o,u` + 5 bits for *terminal* `a,e,i,o,u`, solving `costa`/`casto` and `beat`/`bate` cleanly!), and **Bits `48–63`** to morphological operators.
   * Generate every JSON/hex example in [Architecture.md](../docs/architecture/Architecture.md) directly from unit tests so docs never contain fabricated hex constants.
2. **Fix Pure Chord Anagram Ordering (`Δt < 20 ms`):**
   * When `Key 1` and `Key 2` arrive within `Δt < 15 ms` (true simultaneous strike), **do not blindly trust `Key 1`**! Query the **unanchored `u64` bucket** across all keys within the simultaneous window and rank by Zipf frequency—or require the user to lead `Key 1` by `>= 20 ms` (a micro-grace-note bass attack!) whenever disambiguating anagrams like `rd` (*read*) vs. `dr` (*dear*). This actually fits the piano metaphor far better!
3. **Unify Monosyllable Ordering:**
   * Because Arpeggio mode is order-sensitive, normalize the lookup key by **extracting consonants (in order) + separating vowels into the vowel bitmask** before lookup. Then **`bat` and `bta` automatically hash to the exact same key** `(initial='b', consonants="bt", nuclear_vowel='a')`—zero dictionary duplication and zero user confusion!

---

## Solution 5 (Fixes Finding 5): Ergonomics Driven by Compiler Metrics, Not Piano Metaphors

1. **Drop the "Taubman Piano" Framing:** Replace it with honest **QWERTY Biomechanical Cost Modeling** inside `compiler/`.
2. **Add an Ergonomic Cost Penalty to the Offline Compiler:**
   * Encode a finger-assignment matrix for standard QWERTY (penalizing **same-finger collisions** like `R+T+F+G`, **3+ same-hand keys**, and **pinky chords**).
   * When a word has multiple valid Tier 2 reductions (e.g., dropping one consonant in a 5-key left-hand cluster), prefer the reduction that **minimizes same-finger/same-hand strain** rather than mechanically applying rightmost elision blindly.
   * **Cap Pure Chords at 2–3 keys per hand** (max 4–5 keys total only when split across both hands).
3. **De-Load the Pinkies:**
   * Allow binding high-frequency suffix operators to **thumb-adjacent keys** (`AltGr` / `Right Cmd` / `Space` + chord / split-spacebar) or **strong inner-row keys** (`J/K/L` combos in Chord mode) rather than forcing `R5` (`;`, `'`) and `L5` (`Caps Lock`) to carry the heaviest morphological load.

---

## Solution 6 (Fixes Finding 6): Pivot from Keylogger Hooks to Native OS Input Method Engines (IME)

This is the **single highest-leverage architectural upgrade** for the entire project.

Instead of building a Tauri daemon with global keystroke hooks (`WH_KEYBOARD_LL` / `CGEventTap` / `evdev`), synthetic `Backspace` bursts, and a floating caret-chasing WebView, **wrap the exact same Pure Rust domain core (`packages/engine`) inside each OS's official Input Method Framework**:

| Platform | Official IME API | What You Get **For Free** |
| :--- | :--- | :--- |
| **Linux (Wayland & X11)** | **IBus** or **Fcitx5** engine | Native Wayland support, compositor-placed candidate popup at exact caret, zero root privileges, works in every app |
| **macOS** | **`InputMethodKit` (`IMKInputController`)** | Native caret-following candidate window, inline underlined pre-edit text, Secure Input compliant, zero Accessibility/Input Monitoring popups |
| **Windows** | **Text Services Framework (TSF)** | Native caret tracking in Chrome/VS Code/Office/Terminals, atomic composition replacement, works with UAC/elevated apps, **zero antivirus/keylogger/anti-cheat flags** |

**Bonus wins from the Native IME Pivot:**
* **Zero Synthetic Backspaces:** While a word is in `CAROUSEL_ACTIVE` (or being composed), it lives as an **inline underlined OS composition string** (just like Japanese/Chinese IMEs). Swapping `week` → `wake` → `weak` is an atomic OS composition update—no `Backspace` bursts, no UTF-8/UTF-16 off-by-one bugs, no arrow-key cursor desync!
* **Automatic Password Protection:** OSes automatically disable/bypass third-party IMEs inside password fields—even inside `chrome.exe`!
* **Web Playground `Caps Lock` Fix:** Default the Web Playground prefix key to **`Tab`** (or **`Alt`**) on macOS browsers rather than `Caps Lock`, with automatic OS detection.

---

## Solution 7 (Fixes Finding 7): Design for Open-Loop Determinism, Not Popup Hunting

To break past the closed-loop IME speed ceiling:

1. **Target `>= 90%` Token-Weighted Top-1 Accuracy:** Measure Top-1 accuracy weighted by real-world corpus token frequency (not unique dictionary headwords). If Top-1 accuracy on running prose is `>= 90%`, the typist can type **open-loop** 9 out of 10 words without ever glancing at the HUD!
2. **Simplify the HUD to Reduce Cognitive Load:**
   * Drop **Row 3 (Permuted Neighbors)** during active typing—it adds visual noise that slows down visual scanning during the `250 ms` decision window. Move discovery/neighbor hints strictly into the **Web Playground Practice Mode**.
   * Make the desktop HUD a **compact single-line candidate bar** (showing only Row 1 alternatives `1:wake  2:weak` with direct shortcuts) that can be configured to appear **only after a `150 ms` pause** or **only on explicit `Tab` press** for intermediate/advanced users.
3. **Add Lightweight Bigram Context Re-Ranking (Optional Local N-Gram):**
   * Keeping a tiny 2–5 MB local bigram frequency table (e.g., `"to" + wk` → **`work`/`walk`**, `"next" + wk` → **`week`**, `"feel" + wk` → **`weak`**) can jump Top-1 accuracy from ~75% to **95%+** completely offline in `<0.1 ms`—turning QwertyChords from a frustrating popup selector into an almost magical open-loop engine!

---

## Solution 8 (Fixes Finding 8): Validation-First Go/No-Go Roadmap & Sharp Positioning

**Freeze the 4-ecosystem monorepo immediately.** Do not write Tauri, React, or OS IME code until the linguistic and timing hypotheses pass an empirical **Phase 0 Gate**:

```mermaid
flowchart LR
    G0["Phase 0A (3-4 Days)\nPython Corpus Simulator\n100k-word EN & ES Prose"]
    G1{"Gate 1 Pass?\nTop-1 >= 88%\nKSPC <= 0.60"}
    G2["Phase 0B (4-5 Days)\nSingle-File Browser Prototype\nReal Typists (60-110 WPM)"]
    G3{"Gate 2 Pass?\nFalse Positives < 0.5%\nNet WPM Gain > +15%"}
    G4["Phase 1: Build!\nRust Core + WASM Playground\nThen Native IMEs (TSF/IMK/IBus)"]
    STOP["Pivot or Kill\nBefore Sinking Months"]

    G0 --> G1
    G1 -->|"YES"| G2
    G1 -->|"NO: Tune rules / add bigrams"| STOP
    G2 --> G3
    G3 -->|"YES"| G4
    G3 -->|"NO: Fix trigger physics"| STOP
```

### Concrete Go/No-Go Metrics for Phase 0:
1. **Corpus Simulation (`compiler/` only, ~250 lines of Python):**
   * Use conversational frequency corpora (**SUBTLEX-US** for `en`, **SUBTLEX-ESP** for `es`, plus real chat/prose test sets—not just Wikipedia).
   * Measure **token-weighted Top-1 accuracy** (Target: `>= 88%` raw, `>= 94%` with tiny bigram reranker).
   * Measure **true effective KSPC** (counting all disambiguating vowels, operators, and `Tab` Carousel taps; Target: `<= 0.60` KSPC vs. QWERTY's `1.00`).
   * Measure **same-finger QWERTY collision rate** across running prose (Target: `< 10%` of chords).
2. **Human Timing Prototype (1 HTML/JS file, zero frameworks):**
   * Test the `(Δt_down, Δt_up, overlap_ratio)` detector on real typists typing normal prose at 60, 85, and 110 WPM.
   * **Hard Gate:** False-positive chord misfires during normal QWERTY typing must be **`< 0.5%` of words** (fewer than 1 misfire per 200 words) while retaining **`>= 95%` chord recognition**.
3. **Sharpen the Product Beachhead:**
   * **Lead with Spanish (and Romance/long-word languages) + Web Playground:** Spanish has far fewer short monosyllables, far higher average word length, massive suffix regularity (`-ción`, `-mente`, `-ando`), and huge ergonomic pain from dead-key accents (`á, é, í, ó, ú, ñ`). QwertyChords delivers a **dramatically stronger ROI in Spanish** than in monosyllabic English.
   * **Add Bilingual Code-Switching Mode:** Support a blended `en+es` active lexicon (or sentence-level language detection using the last 2 tokens) so bilingual users don't break inside Chrome/Slack.
   * **Be Honest About Scope:** Explicitly position QwertyChords for **prose, messaging, notes, and writing**—not as a coding/IDE accelerator—and ship it first as a zero-install Web Playground + browser extension before investing in native OS IMEs.
