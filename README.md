# QwertyChords

**"Start easy, improve as you will."** — *Orthographic chording on any `$0` stock QWERTY keyboard, with zero Day-1 productivity drop (Level 1 begins in pure sequential QWERTY and every level keeps a 100% sequential safety net).*

> **Language & Design Note:** QwertyChords was initially conceived in Spanish and shares one pure-Rust core engine across modular language profiles (`en` and `es` today, extensible to others). This README reflects the reconciled architecture baseline in [`docs/reconciliationAudit/final_report.md`](./docs/reconciliationAudit/final_report.md).
>
> **Status:** Specification and verification-suite phase (`0` lines of production Rust/TypeScript/Python compiler code exist yet). Quantitative claims are tagged as **`[Empirically Measured]`**, **`[Modeled / Analytical Estimate]`**, or **`[Engineering Target]`**.

---

## Why QwertyChords Exists

For years, I searched for a way past my typing speed plateau—moving from touch-typing QWERTY to Dvorak, and eventually discovering stenography. Dedicated steno achieves remarkable speeds, yet it demands specialized hardware and hundreds of hours memorizing abstract phonetic theory before becoming usable for daily work.

I did not want to abandon standard laptop keyboards, nor lose productivity on Day 1. As a linguist, I designed **QwertyChords (`QC`)**: a hybrid, strictly orthographic input system built around **logical spelling rules**, **musical thumb and chord geometry**, and **14 permanent opt-in progression levels**—so you can stop at whichever plateau feels comfortable and leave every higher-level key completely untouched.

### Prior-Art Positioning

| System | Hardware | Core Input Model | Primary Niche |
| :--- | :--- | :--- | :--- |
| **QwertyChords (`QC`)** | Any `$0` stock `2KRO` laptop or `NKRO` board | Orthographic `4+` `CL1` chords + Virtual 3-Split `CL2` + `P3` local N-gram/POS LM | Bilingual (`en`/`es`) daily typing with `14` permanent `level_cap` plateaus and Native OS IMEs |
| **Plover / Stenography** | Dedicated steno machine (or NKRO board) | Phonetic steno theory & thousands of briefs | Verbatim `300+ WPM` unseen dictation after `1,500–3,000+` practice hours |
| **ZipChord** | Stock keyboard (Windows) | User-defined arbitrary chord shortcuts | Lightweight shortcut-driven chord expansion |
| **Kanata / QMK** | Programmable firmware or remapper | Low-level key remaps, tap-hold, and layers | Custom keyboard ergonomics and firmware layers |
| **Espanso** | Any OS | Sequential text trigger strings (`:sig`) | Explicit snippet and template expansion |

---

## The 3-Paradigm Speed Model & Virtual 3-Split Thumb Hierarchy

QwertyChords does **not** force every word into a consonant chord. It blends three complementary paradigms inside one engine, separating `CL2` phrases and short words onto the thumb keys flanking `Space` (**Virtual 3-Split**: `SB-L` / `SB-C` / `SB-R`) so **`Space` always stays a pure, zero-lag word delimiter**:

```mermaid
flowchart LR
    QQ["<b>QQ: Sequential QWERTY</b><br/>1–3 char words (L1–L4), URLs,<br/>code & pure Space delimiter"]
    CL1["<b>CL1: Direct Word Chords</b><br/>4+ char content words (74.5%–78.5% chars)<br/>2–3 keys (up to 4 NKRO) + P3 LM"]
    SBL["<b>SB-L Thumb Bank (L5+)</b><br/>+1: Top ~26 3-char words<br/>+2: Phrases & abbr. · +3: Custom · Tap: Undo"]
    SBR["<b>SB-R Thumb Bank (L7+)</b><br/>+1: Top ~20–24 2-char words<br/>+2: Bound prefixes (L9+)"]

    QQ -->|"Word-start 2–3 key<br/>simultaneous chord"| CL1
    QQ -->|"Hold SB-L + keys"| SBL
    QQ -->|"Hold SB-R + keys"| SBR
```

| Paradigm / Trigger | OS Mapping (Win/Linux · macOS) | Scope | Auto-Space | Key Guarantee |
| :--- | :--- | :--- | :---: | :--- |
| **`QQ`** *(Sequential)* | Standard keys + **`SB-C` (`Space`)** | `1–3` char words (`L1–L4`), URLs, code, unfamiliar names, punctuation | Manual | `0 ms` buffering lag; **`Space` never triggers `CL2` or mutates Rank `#1`** |
| **`CL1`** *(Direct Chords)* | Simultaneous `2–3` key chords *(up to `4` in `NKRO`)* | `4+` char content words (`74.5%–78.5%` of prose chars incl. space) | Yes (`LSA`) | Unified normalized key (`K1` + consonants + optional vowels), ranked by `P3` |
| **`SB-L` solo tap** *(L5+)* | `Left Alt` · **`Left Option`** | **Whole-Chord Undo** (reverts last `CL1`/`CL2` atomically) | — | Mirrors `Ctrl+Z` inside `SB`; `VK_NONAME` suppresses Win menu focus |
| **`SB-L` + 1 key** *(L5+)* | `Left Alt` · **`Left Option`** | Top `~26` **3-char words** (`the, and, for` / `que, con, los`) | Yes (`LSA`) | Zero rollover clash with `CL1`; `Alt+Tab`/`Alt+F4` pass through |
| **`SB-L` + 2 keys** *(L6+)* | `Left Alt` · **`Left Option`** | Top `50–150` **2-word phrases & abbreviations** (`of the`, `I have`, `BRB`, `de la`, `en el`) | Yes (`LSA`) | User-customizable via `.jsonl` packs |
| **`SB-L` + 3 keys** *(L10+)* | `Left Alt` · **`Left Option`** | Unlimited **custom phrases & domain macros** | Yes (`LSA`) | Shareable `.jsonl` import/export |
| **`SB-R` + 1 key** *(L7+)* | `Right Alt` *(or `Right Ctrl`/`Menu` on `AltGr`)* · **`Right Cmd`** | Top `~20–24` **2-char words** (`of, to, in, is` / `de, la, en, es`) | Yes (`LSA`) | `Left Cmd` stays 100% native on macOS; `AltGr` protected on international layouts |
| **`SB-R` + 2 keys** *(L9+)* | `Right Alt` *(or `Right Ctrl`/`Menu` on `AltGr`)* · **`Right Cmd`** | **Zero-space bound prefixes** (`un-, in-, re-, pre-, dis-` / `des-, in-, re-, pre-`) | No (bound) | `P3` allomorphic assimilation (`in-` + `posible` → `imposible`) |
| **`R-Op1–4`** *(L8+)* | Role-based non-dead punctuation presets | **Hold w/ `CL1`:** Suffix · **Bar open (`L8+`):** `#1–#4` pick · **Tap:** Punct | Snap (`LSA`) | `,` and `.` stay pure punctuation; `H` and `Ñ` stay pure Spanish letters |

> **International `AltGr` Shield & JIS Note:** On Linux XKB, **`26/26` letter keys** carry level-3 `AltGr` symbols on `es`, `latam`, `de`, and `fr` (`q→@`, `e→€`), and Windows `ISO-ES` maps `AltGr+E → €` against Spanish `el`, `en`, `es` (`[Empirically Measured]`, [`test_ergonomics_qwerty.py`](./docs/reconciliationAudit/tests/test_ergonomics_qwerty.py)). On `AltGr` layouts, `SB-R` defaults to **`Right Ctrl` or `Menu`**; if you explicitly keep `SB-R = AltGr`, `Q` and `E` are excluded from `SB-R+1` (`el/en/es` stay on `QQ`/`SB-L`), `AltGr + number/punctuation` stays 100% native, and per-letter pass-through toggles are exposed. JIS keyboards map to `Muhenkan / Space / Henkan`.

> **Permanent `level_cap` & Monotonic Superset Invariants:** At Level `N`, **every key assigned strictly to Levels `> N` passes straight through to the OS untouched**—at `L1–L4`, `Left Alt`, `Right Alt`, and all right-hand punctuation stay 100% OS-native (`Tab`/`Shift+Tab` is intercepted only while an `L3+` low-confidence status bar is unfolded and yields to open IDE/browser autocomplete popups). Advancing `N → N+1` is strictly additive (`Level N ⊂ Level N+1`): learned chords and `Tab` cycling stay valid at every higher level.

---

## How It Works in 10 Seconds

Read this sentence: *"Ths sntnc s stll cmpltly rdbl."*

Your brain recognizes words largely by their **initial letter** and **consonant frame**. By leaving `1–3` letter words in `QQ` (or thumb banks `SB-L+1`/`SB-R+1`), `CL1` focuses strictly on `4+` content words where compression pays off:

| What you press | What appears on screen | Why it feels natural |
| :--- | :--- | :--- |
| **`w` + `k`** *(then `Space`)* | **`week `** | `CL1` outputs Rank `#1` immediately; `Space` **always** commits & inserts a space. |
| **`p` + `l` + `n` + `e`** | **`plane`** | Add terminal vowel `e` to separate *plane* from *plan* (`pln`). |
| **`w` + `r` + `k` + `R-Op2`** *(L8+)* | **`working`** | Unified Progressive suffix (`-ing` / `-ando` / `-iendo`) on a non-dead right-hand punctuation key. |
| **`e` + `d` + `c` + `R-Op4`** *(L8+)* | **`education`** / **`educación`** | Unified Nominalizer (`-tion` / `-ment` / `-ción`) with automatic Unicode diacritics in Spanish. |
| **`´` then `t` + `r` + `m` + `n`** | **`término`** | Pre-chord acute flag (`Bit 45`) picks the accented esdrújula; `trmn + R-Op3` picks **`terminó`**. |
| **`SB-L` + `i` + `v`** *(L6+)* | **`I have `** | Thumb-anchored `CL2` phrase—zero conflict with `Space` typing (`SB-C`). |

**Role-Based Right-Hand Operators (`R-Op1–4`, `L8+`):** Rather than hardcoding US scan codes (which collided with letters/dead keys on `5/6` layouts), presets map **1 Operator = 1 Morpheme Family** (`Plural`, `Progressive`, `Past`, `Nominalizer`) onto non-dead punctuation (`6/6` zero letter/dead/`,.` conflicts against hand-encoded maps, `[Empirically Measured]`):
* `US-ANSI`: `[; ' [ ]]` · `ISO-ES`: `[+ - ' ¡]` · `LATAM`: `[+ { } -]` · `AZERTY`: `` `[) = $ *]` `` · `QWERTZ`: `[+ # - <]` *(note: `<` is left-hand; XKB `de(basic)` has only `3` right-hand candidates)* · `Dvorak`: `[- = / \]`.

---

## Zero-Switch Input Physics (`P1 → P2 → P3`)

Earlier drafts relied on a single scalar `overlapThresholdMs` timer (`25 ms`), which misfires constantly during normal `30–80 ms` alternating-hand rollover (`th`, `in`, `er`, `de`, `la`). QwertyChords replaces it with a **3-phase pipeline**:

1. **`P1` — Key Hygiene:** Microsecond timestamps, ignores injected events (`LLKHF_INJECTED`, etc.), triggers word boundaries strictly on **`Space↓`**, snapshots **`DHM` (`dirty_held_mask`)** so keys held across a word boundary never bleed into the next word, tags `SB-L`/`SB-R`, and enforces a `4,000 ms` stuck-key watchdog back to `QQ`.
2. **`P2` — Word-Start Gate & Dual-Edge Impulse:** Evaluates `CL1` only at a clean word start with `DHM` clear, enforcing calibrated `Δt_down ≤ onset_cap`, `shared_hold_ratio ≥ 0.65`, `Δt_up ≤ 36 ms + 0.5 · poll_ms`, and **Whole-Word Release Coherence** (`K3↓ ≤ K1↑`). In Native IME / Browser pre-edit mode, `K1`/`K2` echo immediately into the underlined composition string for **`0 ms` perceived `KeyDown` lag**.
   * *Synthetic Rollover Check (`[Modeled / Analytical Estimate]`, [`test_kinematics_rollover.py`](./docs/reconciliationAudit/tests/test_kinematics_rollover.py), `seed=42`):* Modeled `QQ` false-positive misfires drop from `9.90%–57.65%` (original `25 ms` rule) to **`0.00%–0.03%`** at `60–120 WPM` across `1000 Hz`, `125 Hz`, and `~67 Hz` polling *(gate parameters tuned after an initial run failed; `120 WPM` on `~67 Hz` BT shows a `74.25%` chord recall caveat unless `onset_cap` widens to `~36 ms`; real-typist `< 0.5%` FP is the Phase 1 exit gate)*.
3. **`P3` — Local Context, Waiting Mode & Collapsed Status Bar:**
   * A **pruned statistical 3-gram + POS LM** (`2–15 MB` RAM, `< 0.5 ms` CPU `[Engineering Target]`) uses forward-only context (`w_{i-2}, w_{i-1} → w_i`) inside uncommitted pre-edit—never silently rewriting already-committed words by default.
   * **Simultaneous jitter union (`< 12 ms`):** Only when `|t(K1) - t(K2)| < 12 ms` are both `(K1, mask)` and `(K2, mask)` candidates unioned and ranked by `P3`.
   * **Zero-Match "Waiting Mode":** Never injects raw consonant garbage. Unmatched chords stay inside the underlined IME pre-edit so you can add a vowel, refine the chord, or press `Esc` to drop into `QQ`.
   * **Collapsed 1-Line Status Bar:** Unfolds only on residual low-confidence ties (`~3–5%` target). At **`L3+`**, **`Tab` / `Shift+Tab`** cycles candidates *only while unfolded* (yielding to IDE/browser autocomplete popups). At **`L8+`**, **`R-Op1–4`** add one-tap `#1–#4` direct picks **alongside** `Tab`/`Shift+Tab` (never replacing learned tie-breaking muscle memory). *(`Space`-cycle exists strictly as an opt-in preference for unfolded low-confidence ties, never overriding Rank `#1`.)*
   * **Global OFF Purity:** When `QC` is OFF, `Space` has `0` interception (`100%` pass-through; optional *"Macros-Only (`SB-L + 3`)"* toggle available).

---

## The 5 Executable Core Rules (`CL1`)

Every `CL1` chord obeys five deterministic laws verified as reference code (`16 PASS / 0 FAIL / 2 SPEC` in [`test_lexicon_accuracy_and_savings.py`](./docs/reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py)):

1. **Law 1 — Initial Anchor Invariance:** `K1` must be the word's true first grapheme (`a–z`, `ñ`). Bound prefixes (`SB-R+2`) split morphologically (`des|afortunad|amente` keeps root `K1 = 'a'`). Ergonomic compiler pruning **never drops `K1`** (*azúcar* resolves to **`aur`** or **`acr`**, never dropping `a`).
2. **Law 2 — Unified `4+` Normalized Key:** Words of `1–3` letters bypass `CL1`. Words of `4+` letters encode `K1` + unordered root consonant bits (`Bits 8–34`) + optional positional vowels (`Bits 35–44`), targeting **`2–3` keys** on `2KRO` (up to `4` keys on `NKRO`, tolerating `5+` keys gracefully).
3. **Law 3 — Automatic Idempotency:** Adjacent geminates and repeated consonants collapse into one bit (*hello* → `hl`, *thought* → **`thg`**; a duplicate `t` collapses automatically).
4. **Law 4 — Canonical Rightmost Elision + Top-500 Zipf Guardrail:** For skeletons longer than `3` keys, drop the **rightmost** elidable sonorant/glide (`l, r, m, n` in ES; `l, r, m, n, w, y` in EN): *important* (`imprt →` **`impt`**), *problem* (`prblm →` **`prbl`**), *trabajo* (`trbj →` **`tbj`**), *empezar* (`empzr →` **`empz`**). Never elide below `3` keys, and never emit a Tier 2 elision that collides with a **Top-500 Tier 1 unordered `(K1, body_set)` key** (*world* eliding to `wrd` is blocked by Top-500 *word*, while `wld` stays owned by *would*; *watch* alias `wch` is blocked by Top-500 *which*).
5. **Law 5 — Positional Vowel & Pre-Chord Acute Filtering:** Adding a nuclear/first vowel (`Bits 35–39`), terminal vowel (`Bits 40–44`), or pre-chord `´` acute flag (`Bit 45`) filters candidates in a **single bitwise AND + compare** (Spanish `csta` matches *costa* and rejects *casto*; `costa` ≠ `casto`; `beat` ≠ `bate`).

---

## 14-Level Progressive Routine (`level_cap` Plateaus)

Rather than exposing every layer on Day 1, QwertyChords follows **two complementary learning curves**: (1) logical progression across **14 permanent `level_cap` plateaus**, and (2) optional customization and `.jsonl` pack sharing.

### Onboarding Choices (`Level 1` — Never Memorize Chords Twice)

Because memorizing spatial chord shapes twice wastes months of practice, **layout and hardware track choices happen once at Day-1 Onboarding (`L1`)** (switching later in `Preferences` remains possible behind an explicit **Muscle-Memory Reset Warning**):

| Track (`L1` Onboarding) | Advantages | Disadvantages |
| :--- | :--- | :--- |
| **`Stock QWERTY`** *(Recommended Default)* | `0%` Day-1 speed drop · works unchanged on any laptop, office, or borrowed keyboard · preserves `QQ` left/right prose familiarity (`61.8/38.2%` EN, `59.8/40.2%` ES). | Unbalanced `CL1` skeletons (`64.1/35.9%` EN, `67.2/32.8%` ES) · higher `≤ 3k` posture conflicts (`10.9%` EN, `6.1%` ES). |
| **`QC-4` (`E↔K, R↔J`)** *(Opt-In Chord-Balanced)* | Balanced `CL1` skeletons (`53.8/46.2%` EN, `53.3/46.7%` ES) · halves `≤ 3k` posture conflicts (`5.1%` EN, `3.4%` ES) while leaving `22` letters and `Ctrl+Z/X/C/V` fixed. | Temporary `~10–20 hr` `QQ` adaptation dip · flips full-word `QQ` prose right-heavy (`41.7/58.3%` EN, `42.7/57.3%` ES) · requires active remap on other machines. |

*Already own a physical QMK/VIA 3-switch split-spacebar keyboard (`2.25u + 1.25u + 2.75u`)? Bind it at `L1` Onboarding so you never adapt thumb distance later.*

### Start at Level 1 (Recommended) — Or Jump to Any Level `X`

* **Start at `L1` *(Recommended)*:** Zero Day-1 speed drop. Each upgrade unlocks **only one small feature** after a 3-minute **Delta Drill** when the quiet *"Level N+1 Ready"* tray indicator detects readiness.
* **Start at Any Level `X` (`L1–L14`):** Experienced users can jump straight to Level `X` during Onboarding. `QC` runs the 2-minute `L1` calibration/hardware probe first, then launches a **Consolidated `Levels 1..X` Onboarding Drill** teaching all prerequisite rules at once.
* **Permanent `level_cap` Lock:** Stop at any plateau forever—every key assigned strictly to levels `> level_cap` stays `100%` OS-native.

### Monotonic Muscle-Memory Guarantee (`Level N ⊂ Level N+1`)

* **Zero Refactor Across All 14 Levels:** Every `QQ` word, full-stem `CL1` chord (`wrkng`, `edctn`, `impsb`), `Tab`/`Shift+Tab` tie-breaker (`L3+`), and `CL2` chord learned at Level `N` stays **`100%` valid with identical Top-1 output** at all Levels `> N`.
* **Why `SB-L / SB-C / SB-R` Do Not Break Learned Habits:** `SB-C` (`Space`) never changes role (`L1–L14`). `SB-L` (`L5–L6`, `L10`) and `SB-R` (`L7`, `L9`) govern `1–3` char words, phrases, and bound prefixes that were **never assigned to `CL1`**, while sequential `QQ` (`t-h-e-Space`) keeps working identically—so new thumb chords replace `QQ` organically without errors or overwriting. *(Moving from Virtual `Alt` keys to a physical Split-3 bar at `L12` keeps every logical chord `100%` identical with only a `~1.5u` inward thumb shift unless enabled at `L1`.)*

### All 14 Levels at a Glance

| Act | Lvl | Level Name | What Unlocks (Additive Only) | Bottleneck Relieved | Plateau? | Modeled WPM (`80` Base)* |
| :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| **Act I: `QC T1`** (`$0` `2KRO`, Stock or `QC-4`) | **L1** | **Calibration & Shield** | Layout track (`Stock`/`QC-4`), `P25/P50/P90`, `2KRO`/Hz probe, `DHM`, pure `QQ` | Prevents false rollover triggers | Baseline | **`80`** (`1.00×`) |
| | **L2** | **25 Open Chords** | Top `25` zero-collision `4+` `CL1` words (no ties) | First high-ROI chord wins | Starter | **`~85–90`** (`1.08×`) |
| | **L3** | **Core `CL1` + `P3`** | Top `300` `CL1` + `P3` LM + 1-line bar (`Tab` cycle) | Covers `~46%–72%` of `4+` chars | **Plateau #1** | **`~100–110`** (`1.30–1.37×`) |
| | **L4** | **Full `CL1` + Free Thumbs** | Full `4+` `CL1` + `L1/R1` bottom-row postures | Remaining `4+` sequential words | `CL1` ceiling | **`~120–145`** (`1.50–1.83×`) |
| | **L5** | **`CL2` Gateway** | `SB-L+1` (`~26` `3`-char words) + solo-tap Undo | `3`-char `QQ` words (`the/que`) | 1st thumb bank | **`~134–155`** (`1.68–1.94×`) |
| | **L6** | **Phrase Flow** | `SB-L+2` (`50–80` 2-word phrases & abbr.) | Repetitive 2-word glue phrases | **Plateau #2** | **`~145–160`** *(+phrasing)* |
| | **L7** | **Full 3-Split** | `SB-R+1` (`~24` `2`-char words) | Remaining `2`-char `QQ` words (`de/of`) | **Plateau #3 (`2×`)** | **`~155–165`** (`1.94–2.06×`) |
| **Act II: `QC T2`** (Pro / `NKRO` / Split-3) | **L8** | **Dual-Role Suffixes** | `R-Op1–4` suffixes + `#1–#4` picks *(keeps `Tab`)* | Inflected word endings & multi-tap ties | Max stock HW | **`~170–175`** *(est.)* |
| | **L9** | **Morpheme Chaining** | `SB-R+2` bound prefixes + `P3` assimilation | Long prefixed words (`in-+posible`) | Poly-morphemic | **`~180–185`** *(est.)* |
| | **L10** | **Phrase Architect** | `SB-L+3` custom `.jsonl` banks & domain macros | Boilerplate emails, code & jargon | **Custom Pro** | **`~190–200`** *(est.)* |
| | **L11** | **NKRO Pure Chords** | `4`-key simultaneous chords (arpeggios off) | Arpeggio roll latency on `NKRO` boards | `NKRO` precision | **`~200–212`** *(est.)* |
| | **L12** | **Physical Split-3 `SB`** | QMK/VIA 3-switch spacebar (`2.25u+1.25u+2.75u`) | Outer thumb reach to `Alt` keys | Thumb mastery | **`~212–225`** *(est.)* |
| | **L13** | **Poly-Morphemic Overlays** | Single-flow `Prefix + Stem + R-Op` + domain `.jsonl` overlays *(no layout swap)* | Multi-affix & bilingual vocabulary | Domain expert | **`~225–240`** *(est.)* |
| | **L14** | **`QC` Grandmaster** | Deep `200–400+` phrase banks + reflex-paced `IW` | Unchorded floor minimized | **Plateau #4** | **`~240–260+`** *(unverified)* |

*\*`[Modeled / Analytical Estimate]` combining measured character-bucket shares (`74.5%–78.5%` `4+` chars) with assumed effective speedup factors (`2.25×–2.45×`, bounded by a `240–285 ms` chord motor cycle floor, excluding cognitive/verification pause). Act II ceilings (`L8–L14`) are extrapolations pending empirical user testing. Hand-balance and conflict figures come from [`test_ergonomics_qwerty.py`](./docs/reconciliationAudit/tests/test_ergonomics_qwerty.py).*

---

## Two-Track Platform Architecture & Privacy

One pure-Rust domain core (`packages/engine`, zero UI/OS dependencies) drives every target—eliminating global keylogger hooks, blind synthetic backspaces, and Wayland caret bugs:

* **Track A — MVP (Web Playground & Browser Extension):** Rust compiled to **WASM** inside a Vite/React **Web Playground** (`apps/web`) and a **Manifest V3 Browser Extension** (`apps/extension`) restricted strictly to editable DOM fields (`<input type="text">`, `<textarea>`, `[contenteditable="true"]`) with per-URL allow/blocklists (`mail.google.com`, `github.com`, etc.). *(Note: Google Docs uses a custom canvas editor rather than standard `[contenteditable]`, so full Docs support lives in Track B Native OS IMEs or requires a dedicated Docs iframe bridge.)*
* **Track B — Full Desktop (Native OS IMEs + Tauri 2.0 Control Center):**
  * **Windows 10/11:** Text Services Framework (**`TSF`**) — native caret tracking, atomic inline composition, zero keylogger/EDR flags.
  * **macOS:** **`InputMethodKit`** (`IMKInputController`) — native inline pre-edit, automatic `Secure Input` password bypass, zero Accessibility prompts.
  * **Linux (Wayland & X11):** **`IBus` / `Fcitx5`** — native Wayland compositor popup placement, zero root privileges.
  * **Tauri 2.0 Control Center (`packages/ui`):** Pastel music-inspired light/dark shell (`Onboarding` wizard + 5 routes: `Playground`, `General`, `ChordsL1`, `ChordsL2`, `Preferences`), collapsible right slide-over offline-bundled `README.md` drawer (updates checked only via a manual button in `Preferences`), and **`NO_FLOATING_WEBVIEW`** (desktop live typing renders strictly via Native OS IMEs with zero hot-path WebView IPC).
* **Privacy & Hardening:** The Shadow Context Buffer (`SB`) is a bounded (`~6` tokens) `ZeroizeOnDrop` ring buffer storing **hashed word IDs + lengths** (plus one active pre-rewrite Undo token), auto-flushed on focus change, click, navigation, or password focus. Analytics are strictly **opt-in, aggregate, and local-only**—zero keystroke logging, zero outbound telemetry.
* **Validation-Gated Roadmap:** **Phase 0** (`compiler/` `wordfreq`/SUBTLEX `50k` held-out CI gate: `Top-1 ≥ 94% EN / ≥ 92% ES`) → **Phase 1** (Rust/WASM core + Track A MVP + live `< 0.5%` `QQ` FP trial) → **Phase 2** (Track B Native OS IMEs + Tauri Control Center) → **Phase 3** (Act II `L8–L14`, `.jsonl` sharing, and pre-registered NASA-TLX user study).

---

## Bibliography & Research Foundations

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

---

## Want to Dive Deeper?

* **[Full Linguistic, Cognitive & Biomechanical Specification](./docs/Documentation.md)** — Complete 3-Paradigm model, Taubman Free-Thumb analysis, Laws 1–5, English & Spanish profiles, 14-level routine, and empirical evaluation protocol.
* **[System Architecture Specification](./docs/Architecture.md)** — Hexagonal Rust/WASM architecture, Two-Track Native OS IME design, `P1 → P2 → P3` FSM, verified `u64` bitmask vectors, `parameters.toml` registry, and hybrid storage contracts.
* **[UI & Live Surface Specification (`docs/UI.md`)](./docs/UI.md)** — Control Center shell (`Onboarding` + 5 tabs), `NO_FLOATING_WEBVIEW` contract, `UnifiedKeyboardPreview`, and unified `LiveSurfaceState` interface.
* **[Research & Bibliography Dossier (ES)](./docs/Informe_de_investigacin_Estudios_y_autores_mencionados_en_Qw.md)** — Spanish research summary documenting the 8 academic, biomechanical, and statistical sources.
* **[Formal Reconciliation Review (`final_report.md`)](./docs/reconciliationAudit/final_report.md)** — Issue-by-issue reconciliation matrix, risk register, verification scripts, and P0–P2 execution plan.

*Licensed under the [Apache License 2.0](./LICENSE).*
