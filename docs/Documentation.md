# QwertyChords — Linguistic, Cognitive & Biomechanical Specification

> **Reference Manual: From Phonotactic Theory & Biomechanics to Physical Execution**  
> *Core Specification (Language-Agnostic) + Modular Language Profiles (`en`, `es`)*  
> **Tagline:** *"Start easy, improve as you will."* — Orthographic chording on any `$0` stock QWERTY keyboard, with zero Day-1 productivity drop.  
> **Authoritative Baseline:** Synthesized from [`docs/reconciliationAudit/final_report.md`](./reconciliationAudit/final_report.md).  
> **Metric Integrity Rule:** Every quantitative claim is explicitly tagged as **`[Empirically Measured]`** (with reproduction script), **`[Modeled / Analytical Estimate]`** (with stated assumptions), or **`[Engineering Target]`** (unbenchmarked budget).

---

## TL;DR

**QwertyChords (`QC`)** is a hybrid, strictly orthographic typing system for standard QWERTY keyboards. Instead of forcing every word into a consonant chord or sacrificing `Space` responsiveness, `QC` combines **three complementary paradigms** across a **Virtual 3-Split thumb bar (`SB-L` / `SB-C` / `SB-R`)** and a **3-phase pipeline (`P1 → P2 → P3`)**:

* **`QQ` (Sequential QWERTY):** Handles `1–3` character words (`L1–L4`), URLs, code identifiers, unfamiliar names, and single punctuation. **`SB-C` (`Space`) is always a pure, zero-lag word delimiter** and never triggers `CL2` or silently mutates a Rank `#1` word.
* **`CL1` (Direct Word Chords):** Handles **`4+` character content words** (`74.5%–78.5%` of prose characters incl. space) using simultaneous **`2–3` key chords** on `2KRO` laptops (up to `4` keys in Act II `NKRO`), encoded with one unified normalized key (`K1` + unordered root consonant set + optional positional vowels) and ranked by a lightweight **`P3` pruned 3-gram + POS language model** (`2–15 MB`, `< 0.5 ms` `[Engineering Target]`).
* **`CL2` (Virtual 3-Split Thumb Banks):** Moves `3`-char words (`SB-L+1`), multi-word phrases & abbreviations (`SB-L+2`), custom macros (`SB-L+3`), `2`-char words (`SB-R+1`), and zero-space bound prefixes (`SB-R+2`) onto the thumb keys flanking `Space`—with full **macOS `Left Cmd` safety** (`Left Option / Space / Right Cmd`) and **international `AltGr` protection** (`Right Ctrl`/`Menu` default on `AltGr` layouts).
* **Layout-Safe Morphology & Spanish Restoration:** Spanish `H`, `Ñ`, `W`, and `K` are **pure graphemes** (`0` operator bits). Four unified right-hand operators (**`R-Op1–4`**, `L8+`) follow **1 Operator = 1 Morpheme Family** (`Plural`, `Progressive`, `Past`, `Nominalizer`) via non-dead punctuation presets (`6/6` layouts verified free of letter/dead/`,.` conflicts). Spanish diacritic triplets separate via `P3` syntactic rules, pre-chord **`´`** (`Bit 45`), and `R-Op3` Past (`Bit 50`).
* **Calm Ergonomics & 14 Permanent Plateaus:** Uses a **Taubman Free-Thumb (`L1/R1`) + Cross-Hand Center** rule model, a **collapsed 1-line status bar** that unfolds only on residual low-confidence ties (`Tab`/`Shift+Tab` at `L3+`; `L8+` adds `R-Op1–4` picks alongside `Tab`), IME **Waiting Mode** on zero matches, and **14 permanent `level_cap` plateaus** so every higher-level key remains 100% OS-native.

---

## Table of Contents

* [Canonical Variables & Nomenclature Glossary](#canonical-variables--nomenclature-glossary)

### Part I: Universal Core Specification
1. [Linguistic, Cognitive & Statistical Foundations](#1-linguistic-cognitive--statistical-foundations)
2. [Biomechanics, Ergonomics & Taubman Free-Thumb Model](#2-biomechanics-ergonomics--taubman-free-thumb-model)
3. [Virtual 3-Split Hierarchy & The 5 Universal Executable Laws](#3-virtual-3-split-hierarchy--the-5-universal-executable-laws)
4. [Articulation Dynamics & 4-Layer Collision Defense (`P1 → P2 → P3`)](#4-articulation-dynamics--4-layer-collision-defense-p1--p2--p3)
5. [Layout-Aware Morphological Operators (`R-Op1–4`) & Pedagogical UI](#5-layout-aware-morphological-operators-r-op14--pedagogical-ui)

### Part II: Language Profiles
6. [Language Profile: English (`en`)](#6-language-profile-english-en)
7. [Language Profile: Spanish (`es`)](#7-language-profile-spanish-es)
8. [Extending to New Languages](#8-extending-to-new-languages)

### Part III: Learning Progression & Empirical Evaluation
9. [The 14-Level Progressive Gameplay Routine & Validation Protocol](#9-the-14-level-progressive-gameplay-routine--validation-protocol)
10. [Bibliography](#10-bibliography)

---

## Canonical Variables & Nomenclature Glossary

> **Single Source of Truth Plan:** All runtime timing, kinematic, LM, UI, and safety parameters will be declared once in `spec/schemas/parameters.toml` (planned P0 deliverable) and code-generated into `packages/engine/src/registry.rs`, TypeScript types, and this glossary to guarantee zero drift.

| Term / Code Name | Full Name | Definition & Scope |
| :--- | :--- | :--- |
| **`QC`** | QwertyChords | The hybrid orthographic chording input engine (`en`, `es`, extensible). |
| **`QQ`** | Sequential QWERTY | Standard 1-key-at-a-time typing with manual `Space`; handles `1–3` char words (`L1–L4`), URLs, code, names, and fallback. |
| **`CL1`** | Chord Level 1 | Direct simultaneous word chords for `4+` letter content words with auto-spacing (`LSA = true`). |
| **`CL2`** | Chord Level 2 | Thumb-anchored layer (`SB-L` / `SB-R`) for top `2–3` char words, phrases, abbreviations, custom macros, and bound prefixes. |
| **`SB-L` / `SB-C` / `SB-R`** | Virtual 3-Split Thumb Bar | Left thumb (`Left Alt` / macOS `Left Option`), center delimiter (`Space`), right thumb (`Right Alt`, `Right Ctrl`/`Menu` on `AltGr`, or macOS `Right Cmd`). |
| **`R-Op1–4`** | Unified Right-Hand Operators | Role-based non-dead punctuation keys (`L8+`): `Plural`, `Progressive`, `Past`, `Nominalizer` when chorded; `#1–#4` picks when bar unfolded; normal punctuation when tapped. |
| **`FF`** | Fast-Typing Rollover | Pressing Key 2 before releasing Key 1 (`30–100 ms` overlap common in `60–120 WPM` sequential `QQ`). |
| **`IW`** | Inter-Word Pause | Elapsed time (`ms`) from `Space↓` or chord release to the first keystroke of the next word. |
| **`SFB`** | Same-Finger Bigram | Two consecutive keys typed by the same finger (`0 ms` rollover capability). |
| **`2KRO` / `NKRO`** | Key Rollover Limits | `2`-Key Rollover (common laptop membrane matrix ghosting on `3+` keys) vs. N-Key Rollover (mechanical/gaming boards). |
| **`P1` / `P2` / `P3`** | 3-Phase Pipeline | `P1` Key Hygiene → `P2` Word-Start Gate & Dual-Edge Kinematics → `P3` Local Context, Diacritics & Pre-Edit Adjudication. |
| **`DHM`** | `dirty_held_mask` | Bitmask freezing keys still held across a word boundary (`Space↓` or chord commit) until their `KeyUp`. |
| **`SB`** | Shadow Context Buffer | Bounded (`~6` hashed word IDs + lengths) `ZeroizeOnDrop` ring buffer holding timing gaps, `IW`, `LSA`, and active Undo state. |
| **`AR`** | `auto_reactivate_qc` | Boolean controlling whether One-Shot `QQ` Escape auto-rearms `QC` on the next `Space↓`. |
| **`LSA`** | `last_space_was_auto` | Boolean tracking whether the trailing space was auto-inserted so closing punctuation snaps cleanly without double-spacing. |
| **`level_cap`** | Permanent Level Ceiling | Runtime profile lock (`L1–L14`): keys assigned strictly to levels `> level_cap` remain `100%` OS-native. |
| **`Waiting Mode`** | Pre-Edit Zero-Match State | Keeps unmatched chords inside the underlined IME pre-edit for vowel refinement, completion, or `Esc` to `QQ`—never injects raw garbage. |
| **`QC-4`** | Opt-In Ergonomic Layout | Onboarding (`L1`) preset swapping `E↔K, R↔J` to balance `CL1` skeletons (`~53.8/46.2%` L/R) without memorizing chords twice; Stock QWERTY stays the recommended default. |

---

## Part I: Universal Core Specification

The linguistic foundations, biomechanical heuristics, Virtual 3-Split hierarchy, 5 laws, 3-phase pipeline, and operator rules in Part I apply identically across all supported languages.

---

### 1. Linguistic, Cognitive & Statistical Foundations

#### 1.1. Abbreviated Text Input & Language Modeling

In comparative linguistics, an **abjad** writes consonants and leaves readers to recover vowels from context. **Shieber & Nelken (2007)** demonstrated that abbreviated text input—omitting non-initial vowels and collapsing repeated consonants to reduce character entry by `26.4%`—can be decoded accurately using **statistical language models** (n-grams and finite-state transducers) without forcing writers to hunt through interactive prediction menus mid-sentence.

**QwertyChords** adapts this principle to real-time QWERTY chording:

* **Consonants anchor structure:** On `4+` letter content words, the initial letter (`K1`) and primary consonant frame encode most lexical identity.
* **Vowels carry selective disambiguation:** Non-initial vowels are omitted by default in longer `CL1` chords and included in **positional slots** (nuclear/first vs. terminal) whenever separating minimal pairs.
* **Context closes the gap:** A tiny pruned statistical **3-gram + POS language model (`P3`)** replaces unigram guesswork so blind typing remains fluent on everyday prose.

#### 1.2. Cognitive Scanning Cost & Why the Status Bar Stays Collapsed

A foundational HCI finding from **Koester & Levine (1996)** showed that although word prediction cuts physical keystrokes sharply (median `38%`), the **perceptual and cognitive cost** of scanning candidate lists wipes out most net speed gain (median improvement of only `4%`).

QwertyChords internalizes this lesson directly in its UI and commit semantics:

* **Zero forced mid-word scanning:** The live interface collapses to a **thin 1-line status bar** during normal typing (~`95%` target text) and unfolds **only** when `P3` encounters a residual low-confidence tie.
* **No surprise Rank `#1` mutations:** Pressing `Space` (`SB-C`) always accepts the active word and inserts a space by default.

#### 1.3. Strict Orthographic Philosophy

QwertyChords indexes **only correctly spelled, normative words**. It does not attempt phonetic spelling correction or fuzzy misspelling guesses. Because the engine is hybrid and keeps `QQ` always active, writers who are unsure how to spell an unfamiliar name, technical token, or foreign word simply type it sequentially in `QQ` and rely on their editor or OS spellchecker. On zero-match chords, **Waiting Mode** holds raw buffered keys in pre-edit instead of inserting garbled consonants.

#### 1.4. Zipf's Law, Conversational Corpora & Unigram Collision Reality

As formulated by George Kingsley Zipf (*The Psychobiology of Language*, 1935; *Human Behavior and the Principle of Least Effort*, 1949; documented in **Wikipedia, n.d.**), natural-language word frequency $f(r)$ scales inversely with rank $r$:

$$f(r) \propto \frac{1}{r^s} \quad (s \approx 1)$$

A small core of high-frequency tokens dominates running prose, so Zipf-ordered ranking resolves many skeletons on Rank `#1`. However, frequency priors must match **conversational language** rather than solely encyclopedic prose. Following psycholinguistic corpus research by **Brysbaert, Keuleers, & New (2011)**—discussed alongside **SUBTLEX-US** (Brysbaert & New, 2009) and **SUBTLEX-ESP** (Cuetos et al., 2011)—subtitle-derived frequency lists model everyday typing far better than archaic book counts.

**Measured Unigram Baselines (`[Empirically Measured]`, [`docs/audit/simulation/collision_results.txt`](./audit/simulation/collision_results.txt), `wordfreq` `50k`):**

| Language & Corpus Size | Pure Abjad | Ordered Canonical | Unordered `Pure Chord` | Ordered + 1st Vowel |
| :--- | :---: | :---: | :---: | :---: |
| **English (`10k` / `50k`)** | `— / 76.9%` | `91.1% / 88.4%` | `88.3% / 84.9%` | `— / 92.4%` |
| **Spanish (`10k` / `50k`)** | `72.2% / 68.8%` | `73.0% / 69.6%` | `70.7% / 66.7%` | `— / 83.5%` |

> **Explicit Unordered-Body Trade-Off:** Encoding root consonants as an **unordered 27-bit set** (`Pure Chord`) rather than an ordered consonant tuple simplifies simultaneous chord ergonomics (`bat == bta` encoder-level; non-`K1` fingers may strike simultaneously in any order), but costs **`3.5` pp unigram Top-1 on EN `50k`** (`88.4% → 84.9%`) and **`2.9` pp on ES `50k`** (`69.6% → 66.7%`). That gap is precisely why QwertyChords combines **`≤ 3` char removal**, **positional vowel bits**, and **`P3` 3-gram + POS context**.

**Mechanism Verification vs. Phase 0 Gate (`[Empirically Measured]`, [`test_lexicon_accuracy_and_savings.py`](./reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py)):**

| Disambiguation Stage | EN Eval Prose (`848` tok) | EN `4+` Only (`520` tok) | ES Eval Prose (`672` tok) | ES `4+` Only (`415` tok) |
| :--- | :---: | :---: | :---: | :---: |
| `1_raw_abjad` (all words) | `78.1%` (`662/848`) | — | `77.7%` (`522/672`) | — |
| `2_qq3_unigram` (`≤ 3` `QQ` + `4+` skel) | `88.6%` (`751/848`) | `81.3%` | `87.9%` (`591/672`) | `80.5%` |
| `3_plus_vowel` (`+` positional vowel) | `95.0%` (`806/848`) | `91.9%` | `94.6%` (`636/672`) | `91.3%` |
| **`4_plus_p3_ctx` (`+ P3` context/tilde)** | **`95.4%` (`809/848`)** | **`92.5%`** | **`96.6%` (`649/672`)** | **`94.5%`** |

> **Important In-Sample Caveat:** This bundled evaluation is an **in-sample mechanism check**—the eval-prose tokens are injected into frequency priors (`EN +15`, `ES +5`), EN priors derive from technical repository Markdown docs, the local ES list holds `460` curated words (not `50,000`), and Stage 4 uses hand-written context rules standing in for the statistical LM. It verifies that the pipeline separates target collisions, **not** that `50k` held-out accuracy is already achieved. Re-running on held-out prose with `wordfreq`/SUBTLEX (`50k`) + a trained pruned 3-gram/POS LM (**target: `≥ 94%` EN, `≥ 92%` ES**) is the mandatory **Phase 0 CI gate**.

#### 1.5. The 3-Paradigm Speed Model & Amdahl's Law

Under **Amdahl's Law** (**Amdahl, 1967**), total system speedup is bounded by the fraction of typing that remains unaccelerated in sequential `QQ`. Removing short `1–3` letter words from `CL1` preserves accuracy while moving them to dedicated thumb banks (`SB-L+1` / `SB-R+1`) keeps the accelerated character share high:

**Measured Character-Bucket Shares (including trailing space) — `[Empirically Measured]`** ([`test_lexicon_accuracy_and_savings.py`](./reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py)):

| Corpus Sample | Avg Len (w/ Space) | Bucket A (`1–2` chars) | Bucket B (`3` chars) | Bucket C (`4+` chars) | Top-25 `4+` (`L2`) | Top-300 `4+` (`L3`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **EN Repo Docs** (`21,745` tok, filtered `en_US.dic`) | `5.60` | `11.6%` | `11.6%` | **`76.8%`** | `13.1%` | `46.4%` |
| **EN Eval Prose** (`848` tok) | `5.53` | `5.3%` | `20.2%` | **`74.5%`** | `12.3%` | `61.2%` |
| **ES Eval Prose** (`672` tok) | `5.74` | `12.9%` | `8.6%` | **`78.5%`** | `13.1%` | `71.7%` |

* Accelerating Bucket C (`4+` chars) in `CL1` already covers **`74.5%–78.5%`** of keystrokes.
* Adding Bucket B (`SB-L+1`, `L5`) and Bucket A (`SB-R+1`, `L7`) lifts the accelerated share past **`~87%–92.5%`**, placing `2× QQ` (`~155–165 WPM` from an `80 WPM` baseline) inside analytical reach on stock hardware before phrasing pushes Act II higher (see §9.4).

---

### 2. Biomechanics, Ergonomics & Taubman Free-Thumb Model

#### 2.1. Dactylar Notation (Piano Fingering `1–5`)

Rigid touch-typing column locks were designed for 19th-century mechanical typewriters executing one key at a time. For multi-key chords, `QC` uses piano-style fingering (`1` = Thumb through `5` = Pinky), unlocking **`L1` and `R1`** as independent bottom-row fingers:

| Finger | Left Hand | Right Hand | Primary Biomechanical Role in `QC` |
| :---: | :---: | :---: | :--- |
| **Thumb (`1`)** | `L1` | `R1` | Free bottom-row reach (`X, C, V, B, N` / `B, N, M`) in `CL1`; `SB-L`/`SB-C`/`SB-R` pedaling in `CL2`. |
| **Index (`2`)** | `L2` | `R2` | Homing anchor (`F`/`J`) and cross-hand center-column reach (`T, G, B, Y, H, N`). |
| **Middle (`3`)** | `L3` | `R3` | Longest digit; upper-row and step-over reach (`E`/`I`, `W`/`O`). |
| **Ring (`4`)** | `L4` | `R4` | Outer-mid harmonic support. |
| **Pinky (`5`)** | `L5` | `R5` | Outer edge anchor (`A`) and right-hand operators (`R-Op1–4`). |

* **Syntax:** `[key/finger, ...]` (Spanish UI localizes `L`/`R` to `I`/`D` for *Izquierda* / *Derecha*).

#### 2.2. Taubman Principles Applied to a Flat, Staggered QWERTY Grid

Drawing on the core principles developed by Dorothy Taubman (**Golandsky, n.d.**) and qualitative biomechanical analysis translating Taubman pedagogy into anatomical terminology (**University of Ottawa, n.d.**), QwertyChords aims to reduce finger isolation, extreme curling, and muscle co-contraction:

1. **Aligned Hand-Forearm Unit:** Fingers do not stretch laterally away from a pinned palm or curl tightly beneath stiff neighbors; the forearm, wrist, and hand rotate as a coordinated lever so each finger drops cleanly onto its target key.
2. **Crossed Proprioceptive Anchoring:** Because computer keyboards lack raised black keys, tactile homing bars on **`F`** and **`J`** serve as spatial counterweights when one hand forms a chord triangle.
3. **Central Neutral Zone (`T, G, B, Y, H, N`):** Either index finger (`L2` or `R2`) borrows center-column keys depending on which hand has freer geometry.

> **Staggered QWERTY Geometry Caveat:** Taubman pedagogy evolved for piano keys with symmetric front-to-back white/black geometry, whereas stock ANSI/ISO keyboards stagger rows diagonally (`+0.25u` home, `+0.50u` bottom). QwertyChords therefore treats Taubman principles as a **rule-based compiler posture heuristic**—not a clinical injury-prevention guarantee—and validates ergonomics empirically rather than asserting piano equivalence.

#### 2.3. Four Non-`QQ` Stock-QWERTY Postures & `pinned_thumb` Asymmetry

| Posture | Biomechanical Principle | Stock QWERTY Examples | Collisions Resolved |
| :--- | :--- | :--- | :--- |
| **1. Cross-Hand Center Borrow** | Opposite index crosses `T/G/B` or `Y/H/N` | `F+R+S+T`: `L4=S, L3=R, L2=F, R2=T` | Horizontal left-index overloads (`R+T`, `F+T`, `G+T`, `T+B`) |
| **2. Free-Thumb Natural Arch** | `L1`/`R1` rest directly under the bottom row | `E+D+C`: `L3=E, L2=D, L1=C` · `T+H+N`: `L2=T, R2=H, R1=N` | Left verticals (`E+D+C`, `R+F+V`), scissors (`C+R`), right-index clashes (`H+N`) |
| **3. Right-Hand `/` Piano Triad** | Matches natural bottom-left to top-right slope | `N+J+I`: `R1=N, R2=J, R3=I` | Right-hand diagonal/vertical stacks |
| **4. 2-Key Step-Over** | Longer middle (`R3`) takes upper key over ring (`R4`) | `O+L`: `R3=O, R4=L` | Right-side 2-key verticals (`O+L`, `I+K`) |

* **`pinned_thumb` Tracking:** In `CL1`, `pinned_thumb = None` (both `L1` and `R1` are free). In `CL2`, holding `SB-L` pins `L1` (leaving `R1` free) and holding `SB-R` pins `R1` (leaving `L1` free to cross over for center-bottom keys like `N`).

#### 2.4. Compiler Ergonomic Scorer, Law-1 Pruning & `QC-4` Verification

The offline dictionary compiler scores every candidate chord using a deterministic heuristic:
* **Hard Rejects (`+100`):** Far-edge pinky verticals (`A+Z`, `Q+A`, `P+Ñ`), right-hand `\` 3-key stacks (`U+J+M`), `4`-key same-hand clusters, or chords requiring a `pinned_thumb` or exceeding calibrated `2KRO` limits.
* **Soft Penalties (`+20`):** `3`-key strict same-hand clusters.
* **Law-1-Preserving Pruning:** Pruning **never** drops `K1` (`candidate[0] == word.root[0]`). For example, in Spanish *azúcar*, the canonical 4-key chord `azcr` hits a hard conflict (`+100`, `A+Z` pinky vertical); dropping `a` would break Law 1, so the reconciled compiler emits **`aur`** (penalty `0`, cross-hand balanced) or **`acr`** (penalty `20`, Law-1 safe).

**Measured Hand Balance & Rule-Model Conflict Rates (`[Empirically Measured]`, [`test_ergonomics_qwerty.py`](./reconciliationAudit/tests/test_ergonomics_qwerty.py)):**

*(Note: Unweighted `156` EN / `147` ES `4+` word lists. Conflict rates reflect the script's rule-based posture scorer `score_taubman_free_thumb`, not physical EMG/biomechanical human measurements.)*

| Lang | Layout | Full-Word `QQ` (L/R) | `CL1` Skeleton (L/R) | `≤ 3k` Strict `QQ` → Free-Thumb | `≤ 4k` Strict `QQ` → Free-Thumb |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **EN** | **Stock QWERTY (Default)** | `61.8% / 38.2%` | `64.1% / 35.9%` | `37.8%` → **`10.9%`** | `47.4%` → **`17.3%`** |
| **EN** | `QC-4` (`E↔K, R↔J`, `L1` Opt-In) | **`41.7% / 58.3%`** | **`53.8% / 46.2%`** | `35.9%` → **`5.1%`** | `46.2%` → **`13.5%`** |
| **ES** | **Stock QWERTY (Default)** | `59.8% / 40.2%` | `67.2% / 32.8%` | `32.7%` → **`6.1%`** | `42.2%` → **`12.2%`** |
| **ES** | `QC-4` (`E↔K, R↔J`, `L1` Opt-In) | **`42.7% / 57.3%`** | **`53.3% / 46.7%`** | `27.9%` → **`3.4%`** | `37.4%` → **`8.2%`** |

**Onboarding Layout Decision (`L1` — Avoid Memorizing Chords Twice):** Because rearranging keys *after* building chord memory forces learners to relearn spatial shapes from scratch, the `Stock QWERTY` vs. `QC-4` choice is made **once at Day-1 Onboarding (`L1`)**—not deferred to Act II. Switching later in `Preferences` remains available behind an explicit **Muscle-Memory Reset Warning**.

| Layout Track | Advantages | Disadvantages |
| :--- | :--- | :--- |
| **`Stock QWERTY`** *(Recommended Default)* | `0%` Day-1 speed drop · works unchanged on any laptop, office, or borrowed machine · preserves familiar left/right `QQ` prose balance (`61.8/38.2%` EN, `59.8/40.2%` ES). | Left-heavy `CL1` skeletons (`64.1/35.9%` EN, `67.2/32.8%` ES) · higher `≤ 3k` posture conflicts (`10.9%` EN, `6.1%` ES). |
| **`QC-4` (`E↔K, R↔J`)** *(Opt-In Chord-Balanced)* | Balances `CL1` skeletons (`53.8/46.2%` EN, `53.3/46.7%` ES) · halves `≤ 3k` posture conflicts (`5.1%` EN, `3.4%` ES) · leaves `22` letters and `Ctrl+Z/X/C/V` untouched. | Temporary `~10–20 hr` `QQ` adaptation dip · **flips full-word `QQ` prose right-heavy** (`41.7/58.3%` EN, `42.7/57.3%` ES, because `E` alone carries high prose frequency) · requires active remap on other keyboards. |

* **Keep `CL1` Centered on `2–3` Keys:** The `~3%–6%` rule-model conflict floor holds specifically on `≤ 3`-key chords (`6.1%` ES Stock, `3.4%` ES `QC-4`, `5.1%` EN `QC-4`), whereas `4`-key Stock chords jump to `12.2%–17.3%`.

---

### 3. Virtual 3-Split Hierarchy & The 5 Universal Executable Laws

#### 3.1. The Virtual 3-Split Spacebar (`SB-L` / `SB-C` / `SB-R`)

A standard 6.25u keyboard spacebar contains only one physical switch. QwertyChords achieves a 3-way thumb bar on every stock laptop using the two modifier keys flanking `Space`:

```text
Win/Linux (US/non-AltGr): [ Left Alt    ] [       Spacebar       ] [ Right Alt          ]
Win/Linux (AltGr layout): [ Left Alt    ] [       Spacebar       ] [ Right Ctrl / Menu* ]
macOS:                    [ Left Option ] [       Spacebar       ] [ Right Cmd          ]
JIS:                      [ Muhenkan    ] [       Spacebar       ] [ Henkan             ]
                            SB-L (L1)             SB-C (Pure)         SB-R (R1)
```

*\*On `AltGr` layouts (`ISO-ES`, `LATAM`, `DE`, `FR`), `SB-R` defaults to `Right Ctrl` or `Menu` so `AltGr` stays `100%` native. macOS keeps **`Left Cmd` 100% OS-native** so `Cmd+C/V/Z/Tab/Q` never break. QMK/VIA physical 3-switch split-spacebar keyboards (`2.25u + 1.25u + 2.75u`) map 1-to-1 and can be bound at **`L1` Onboarding** (if already owned) or upgraded at **`L12`** (`0` logical chord refactor; only a `~1.5u` inward thumb shift).*

| Trigger | Level | Scope | Auto-Space | Notes & Safety |
| :--- | :---: | :--- | :---: | :--- |
| **`QQ`** *(Sequential + `SB-C`)* | `L1+` | `1–3` char words (`L1–L4`), URLs, code, names, punct | Manual | `Space` always commits Rank `#1` & inserts space (`0 ms` lag). |
| **`CL1`** *(2–3k chord; 4k NKRO)* | `L2+` | `4+` char content words (`74.5%–78.5%` of chars) | Yes (`LSA`) | Unified normalized key + `P3` 3-gram/POS ranking. |
| **`SB-L` solo tap** | `L5+` | **Whole-Chord Undo** (reverts last `CL1`/`CL2`) | — | Mirrors `Ctrl+Z` inside `SB`; `VK_NONAME` (`0xFF`) suppresses Win menu focus. |
| **`SB-L` + 1 key** | `L5+` | Top `~26` **3-char words** (`the, and` / `que, con`) | Yes (`LSA`) | `Alt+Tab`, `Alt+F4`, `Alt+Arrows` always pass through. |
| **`SB-L` + 2 keys** | `L6+` | Top `50–150` **2-word phrases & abbreviations** | Yes (`LSA`) | `.jsonl` customizable (`I have`, `BRB`, `de la`, `en el`). |
| **`SB-R` + 1 key** | `L7+` | Top `~20–24` **2-char words** (`of, to` / `de, la`) | Yes (`LSA`) | `AltGr` shield: if `SB-R = AltGr`, excludes `Q`/`E` & keeps `AltGr+num/punct` native. |
| **`R-Op1–4`** *(Hold / Tap)* | `L8+` | Suffixes (`CL1`), `#1–#4` picks (bar open), punct (tap) | Snap (`LSA`) | Non-dead punctuation presets; `,` and `.` stay pure punctuation. |
| **`SB-R` + 2 keys** | `L9+` | **Bound prefixes** (`un-, in-, re-` / `des-, in-, pre-`) | No (bound) | `P3` allomorphic assimilation (`in-` + `posible` → `imposible`). |
| **`SB-L` + 3 keys** | `L10+` | Unlimited **custom phrases & domain macros** | Yes (`LSA`) | Shareable `.jsonl` import/export packs. |

**`AltGr` Empirical Safety Audit (`[Empirically Measured]`, [`test_ergonomics_qwerty.py`](./reconciliationAudit/tests/test_ergonomics_qwerty.py)):**
* Linux XKB (`/usr/share/X11/xkb/symbols/`) defines level-3 symbols on **`26/26` letter keys** for `es(basic)`, `latam(basic)`, `de(basic)`, and `fr(basic)` (including `q → at` and `e → EuroSign`), vs. **`0/26`** on `us(basic)`.
* `0/24` top EN and ES `2`-char words use `q`, while ES contains `3/24` `e`-initial `2`-char words (`el, en, es`), which conflict with Windows `ISO-ES` `AltGr+E → €`.
* Consequently, **`SB-R` defaults to `Right Ctrl`/`Menu` on `AltGr` layouts**, and users who explicitly opt into `SB-R = AltGr` get automatic `Q`/`E` exclusion (routing `el/en/es` to `QQ`/`SB-L`), `100%` native `AltGr + number/punctuation`, and per-letter pass-through toggles.

**Permanent `level_cap` Isolation Invariant:** At `level_cap = N`, every key assigned strictly to Levels `> N` passes straight through to the OS untouched (`100%` native). At `L1–L4`, `Left Alt`, `Right Alt`, and all right-hand punctuation keys remain completely OS-native.

#### 3.2. The 5 Universal Executable Laws (`CL1`)

All five laws are defined as pure executable reference logic (planned in `compiler/src/pipeline/laws.py`), keeping documentation examples and `spec/conformance/*.jsonl` fixtures drift-free. In [`test_lexicon_accuracy_and_savings.py`](./reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py), **`16` PASS / `0` FAIL / `2` SPEC** (morphological splitting for `educación` and `desafortunadamente` is specified for Phase 0 implementation).

1. **Law 1 — Initial Anchor Invariance (`K1`):**
   * The first key (`Bits 0–7` in the single-register `u64` mask; see [`Architecture.md` §3](./Architecture.md#3-verified-64-bit-u64-bitmask-contract-parameter-registry--hybrid-storage)) **must** be the word's true first grapheme (`a–z`, `ñ`).
   * **Prohibition of Apheresis & Safe Pruning:** Initial vowels or silent letters are never omitted (*important* starts with `i`; *empezar* starts with `e`; ergonomic pruning of *azúcar* keeps `a` → **`aur`/`acr`**).
   * **Morphological Prefix Split (`prefix | root`):** Bound prefixes (`SB-R+2`) never steal `K1`. Spanish *desafortunadamente* splits as `des | afortunad | amente`, so the root anchors on **`a`** (`SB-R+2(des) + afrtn`), never `f`.
2. **Law 2 — Unified `4+` Normalized Key:**
   * Words of `1–3` letters bypass `CL1` entirely (routing to `QQ` or `SB-L+1`/`SB-R+1`).
   * Words of `4+` letters encode `K1` (`Bits 0–7`) + unordered root consonants (`Bits 8–34`) + optional positional vowels (`Bits 35–44`), targeting **`2–3` keys** on `2KRO` (up to `4` keys on `NKRO`, tolerating `5+` rolled keys gracefully in input).
3. **Law 3 — Automatic Idempotency:**
   * Adjacent geminates and repeated consonants collapse into a single bit (*hello* → `hl`; *correr* → `cr`; *thought* → **`thg`** — a repeated trailing `t` collapses automatically).
4. **Law 4 — Canonical Rightmost Elision + Top-500 Zipf Guardrail:**
   * For skeletons longer than `3` keys, drop the **rightmost** elidable sonorant/glide (`l, r, m, n` in `es`; `l, r, m, n, w, y` in `en`): *important* (`imprt →` **`impt`**), *problem* (`prblm →` **`prbl`**), *trabajo* (`trbj →` **`tbj`**), *empezar* (`empzr →` **`empz`**).
   * **3-Key Safety Floor:** Elision never drops a chord below `3` keys (*part* keeps `prt`; *work* keeps `wrk`).
   * **Top-500 Zipf Guardrail:** Tier 2 elisions and clutter aliases are **compared on the unordered `(K1, body_set)` key** and blocked if they collide with a Top-500 Tier 1 entry: *world* (`wrld` → `wrd`) is blocked by Top-500 **`word`**, while `wld` remains owned by Top-500 **`would`**; clutter-reduced *watch* (`wch`) shares `('w', {c, h})` with Top-500 **`which` (`whc`)** and is blocked.
5. **Law 5 — Positional Vowel & Pre-Chord Acute Filtering:**
   * Nuclear/first vowel (`Bits 35–39`) and terminal vowel (`Bits 40–44`) filter candidates in a **single bitwise AND + compare** (`0` = wildcard). Pre-chord **`´`** (`Bit 45`) selects Spanish accented variants deterministically.

---

### 4. Articulation Dynamics & 4-Layer Collision Defense (`P1 → P2 → P3`)

Because fast `60–120 WPM` typists routinely overlap sequential `QQ` keystrokes by `30–80 ms` (`th`, `in`, `er`, `de`, `la`), a naive scalar timer (`25 ms`) fails catastrophically. `QC` defends blind-typing accuracy across **four deterministic layers**:

```mermaid
flowchart TD
    IN["Hardware / DOM KeyEvent"] --> SAFE{"Editable Field?\nNot Password / Blocklist / QC-ON?"}
    SAFE -->|"No"| PASS["100% Native OS Pass-Through"]
    SAFE -->|"Yes"| P1["P1: Key Hygiene\nIgnore injected · Edge-trigger Space↓\nSnapshot DHM · Tag SB-L / SB-R"]
    P1 --> ESC{"Modal Esc / Toggle /\nOne-Shot QQ Escape?"}
    ESC -->|"Yes"| QQOUT["Pure QQ (auto-rearm on Space↓ if AR=true)"]
    ESC -->|"No"| THUMB{"SB-L or SB-R Held?"}
    THUMB -->|"Yes"| CL2["CL2 / Bound Prefix Lookup\n(Zero Space hold lag)"]
    THUMB -->|"No"| P2{"P2: Word-Start Gate & Dual-Edge\nClean start + DHM clear?\nΔt_down ≤ onset_cap · Ratio ≥ 0.65\nΔt_up ≤ 36+0.5·poll · K3↓ ≤ K1↑"}
    P2 -->|"No (Sequential QQ)"| PRE["Emit Immediately to QQ / Pre-Edit\n(0 ms visual lag)"]
    P2 -->|"Yes (Candidate Chord)"| LEX{"Active 4+ Lexicon Match?\n(Δt < 12 ms unions K1/K2)"}
    LEX -->|"Zero Match"| WAIT["Waiting Mode (IME Pre-Edit)\nNever inject raw garbage!"]
    LEX -->|"Match (1..n)"| P3["P3: Local Context & Diacritics\nPruned 3-gram + POS (2–15 MB, <0.5 ms target)\nPre-chord ´ · Syntactic tilde · IW rollback"]
    P3 --> EMIT["Atomic IME Pre-Edit Update\nCollapsed 1-line status bar\n(Unfolds only on low-confidence tie)"]
    EMIT --> NEXT{"Next User Key"}
    NEXT -->|"Space (SB-C)"| COMMIT["Commit active word + insert Space"]
    NEXT -->|"Punct (, . ? ! : ;)"| SNAP["Commit + snap punct (LSA=false)"]
    NEXT -->|"R-Op1–4 (L8+, bar open)"| PICK["Instant #1–#4 pick & commit"]
    NEXT -->|"Tab / Shift+Tab (L3+, bar open)"| CYCLE["Cycle candidate (yields to IDE popup)"]
    NEXT -->|"SB-L tap / Ctrl+Z"| UNDO["Whole-Chord Undo (Ctrl+Shift+Z Redo)"]
```

#### Layer 1 — Automatic Kinematic Prevention (`P1` + `P2`)

* **`P1` Key Hygiene:** Microsecond timestamps, filters out `QC`'s own synthetic events (`LLKHF_INJECTED`, etc.), triggers word boundaries strictly on **`Space↓`** (preventing Leading `FF`), snapshots **`DHM` (`dirty_held_mask`)** on `Space↓` and chord commits until `KeyUp` (blocking Trailing/Double-Bridge `FF`), tags `SB-L`/`SB-R`, and runs a **`4,000 ms` stuck-key watchdog** reverting cleanly to `QQ`.
* **`P2` Word-Start Gate & Dual-Edge Impulse:** Evaluates `CL1` **only** at a clean word start with `DHM == 0`. Enforces:
  1. `Δt_down ≤ onset_cap` (calibrated from personal `P25/P50/P90` onboarding + background EWMA drift).
  2. `shared_hold_ratio ≥ 0.65`.
  3. `Δt_up ≤ 36 ms + 0.5 · poll_ms`.
  4. **Whole-Word Release Coherence:** Rejects any stroke where `K3↓` arrives after `K1↑`.
* **Zero Perceived `KeyDown` Lag:** Inside Native IME / Browser pre-edit mode, `K1`/`K2` echo immediately into the underlined composition string (`0 ms` visual lag).
* **Articulation Defaults (`2KRO` vs. `NKRO`):** `CL1` defaults to **simultaneous `2–3` key chords** (no arpeggio prefix required on standard `2KRO` laptops). Optional legato arpeggiation (`LEGATO_CONSECUTIVE` / `ANCHOR_HOLD`) remains selectable for restrictive `2KRO` keyboards, while Act II `L11` enables pure `NKRO` `4`-key simultaneous chords with arpeggios disabled.
* **Hardware Polling Presets & Bluetooth Caveat (`[Modeled / Analytical Estimate]`, [`test_kinematics_rollover.py`](./reconciliationAudit/tests/test_kinematics_rollover.py), `seed=42`):**
  * **Ultra-Fast (`1000 Hz` wired):** `onset_cap = 22–28 ms` (`0.00%` `D5` modeled FP, `100.0%` recall).
  * **Fast (`125 Hz` USB):** Adds `+4 ms` half-poll (`onset_cap = 26–32 ms`, `0.00%–0.03%` FP, `100.0%` recall).
  * **Standard (`~67 Hz` Bluetooth):** Adds `+7.5 ms` half-poll (`onset_cap = 29.5–35.5 ms`, `0.00%–0.03%` FP). **Caveat:** At `120 WPM` on `~67 Hz` (`15 ms` poll) Bluetooth, tightening `onset_cap` to `29.5 ms` **drops modeled chord recall to `74.25%`**. Fast BT typists (`> 110 WPM`) automatically widen `onset_cap` to `~36 ms` (leaning on `D5` lexicon + `P3` `IW` rollback) and are advised to use wired/2.4 GHz keyboards for Act II `T2`.
  * *Model Disclosure:* Synthetic IKI-driven distributions (`4,000` `QQ` words + `2,000` chords/profile, assumed `18%` active bigram density). Gate parameters were tuned after an initial draft model exceeded `1%` FP (`0.20%/3.50%/12.95%` at `60/90/120 WPM`); real-typist `< 0.5%` FP in Phase 1 is the deciding exit gate.

#### Layer 2 — Silent Forward-Only Context Resolution (`P3`)

* **`D5` Active Lexicon Check & `< 12 ms` Simultaneous Jitter Union:** Non-matching bigrams stay `QQ`. When `|t(K1) - t(K2)| < 12 ms` (true simultaneous hardware scan jitter on anagrams like `read`/`dear`), `P3` unions both `(K1, mask)` and `(K2, mask)` candidates and ranks them contextually; when `Δt ≥ 12 ms`, `K1` is strictly enforced. Global unanchored fallback is deprecated.
* **Pruned Statistical 3-Gram + POS LM:** Reads the last `~5–6` hashed word IDs from `SB` (`2–15 MB` RAM, `< 0.5 ms` CPU `[Engineering Target]`) using **forward-only context (`w_{i-2}, w_{i-1} → w_i`)** inside uncommitted pre-edit. **Retroactive `N-1` rewrites of already-committed words are disabled by default** to protect undo stacks, screen readers, and mid-sentence attention.
* **`LSA` Punctuation Snap & `IW` Rollback:** Closing punctuation (`. , ; : ! ? ) ] }`) removes trailing auto-space cleanly (`LSA = false`); `Enter`/`Backspace` strips trailing auto-space. Compressed `IW < P10` preceding a `C1` trigger that forms a valid prefix with the prior token rolls back to `QQ`.
* **Complete Capitalization Matrix:**
  * `Shift` held at chord release capitalizes **whichever candidate is committed** (Rank `#1` or carousel pick).
  * Double-tap `Shift` activates `ALL CAPS` (`Bit 47`).
  * `Shift + K1` held *before* onset triggers capitalized `CL1` only if `K1` + `K2` pass `P2` impulse timing (otherwise normal capitalized `QQ`).
  * Intrinsic proper nouns/acronyms (`I`, `Monday`–`Sunday`, `NASA`, `SQL`, `API`, `España`, `México`) and post-sentence-terminal punctuation capitalize automatically (with lowercase dual-case twins reachable in the bar).
* **Unicode `NFC` Hygiene:** All emitted text is normalized to Unicode **`NFC`**, and replacement/undo counts use **extended grapheme clusters** (`unicode-segmentation`) so accented characters and emoji never desync.

#### Layer 3 — Pure `Space` Commit & Unfolded Tie Selection

* **`SB-C` (`Space`) Purity:** By default, tapping `Space` after **any** `CL1` chord always commits the active word and inserts a space (`wk → Space` always yields `"week "`).
* **Collapsed 1-Line Status Bar:** Unfolds only on residual low-confidence ties (`~3–5%` target bucket):
  * **`L3+`:** **`Tab` / `Shift+Tab`** cycles candidates **only while the status bar is unfolded** (exempt from `SB` flush in that state, yielding automatically whenever an IDE or browser autocomplete popup is open).
  * **`L8+`:** **`R-Op1–4`** add instant one-tap `#1–#4` direct picks **alongside** `Tab`/`Shift+Tab` (never disabling learned tie-breaking muscle memory).
  * **Opt-In `Space`-Cycle Preference:** Bridges legacy muscle memory by acting *only* while the status bar is unfolded on a low-confidence tie—never overriding a high-confidence Rank `#1` commit.
* **Global OFF Purity:** When `QC` is toggled OFF, `Space` receives **`0` interception** (`100%` pass-through; optional *"Macros-Only (`SB-L + 3`)"* toggle available).

#### Layer 4 — Waiting Mode, Undo/Redo & Safety Auto-Pauses

* **Pre-Edit Confidence Underlines & Waiting Mode:** Low-confidence `P3` margins render with an amber/dotted uncertainty underline so proofreading targets only risky words. Zero-match chords stay in **Waiting Mode** inside pre-edit so you can add a vowel, pick a nearest completion, or tap `Esc` to drop into `QQ`—**never injecting raw consonant garbage**.
* **Atomic Undo / Redo:** **`SB-L` solo tap** (`L5+`) or **`Ctrl+Z`** reverts the last `CL1`/`CL2` chord atomically; **`Ctrl+Shift+Z`** redoes.
* **One-Shot `QQ` Escape (`AR`):** Tap the customizable toggle hotkey to enter pure `QQ` for a URL or identifier; with `AR = true`, the next `Space↓` automatically re-arms `QC`.
* **Modal Editor Safe Mode & Auto-Flush:** Optional safe mode auto-pauses `QC` on `Esc` in Vim/Helix until an insert trigger (`i, a, o`) or manual toggle re-arms it. `SB` is a `ZeroizeOnDrop` buffer of hashed word IDs auto-flushed on focus change, mouse click, cursor navigation, `Ctrl+V/T/L/Tab`, ignored processes, or OS password fields (`UIA_IsPasswordPropertyId`, `AXSecureTextField`, `ATK_ROLE_PASSWORD_TEXT`).

---

### 5. Layout-Aware Morphological Operators (`R-Op1–4`) & Pedagogical UI

#### 5.1. One Operator Slot = One Morpheme Family (`L8+`)

Legacy drafts packed `4–7` affixes onto `Caps Lock`, `;`, `'`, `,`, and `.` via fixed US scan codes—breaking `5/6` non-US layouts (`[Empirically Measured]`, `1/6` PASS). The reconciled baseline retires `Caps Lock` as a morpheme key, **protects `,` and `.` as pure punctuation**, restores Spanish `H`/`Ñ`, and enforces **1 Operator = 1 Morpheme Family**:

| Operator Slot | `u64` Bit | Morpheme Family | English (`en`) | Spanish (`es`) | Unfolded Bar Role (`L8+`) |
| :---: | :---: | :--- | :--- | :--- | :---: |
| **`R-Op1`** | `Bit 48` | **Plural** | `-s`, `-es` | `-s`, `-es` | Pick `#1` |
| **`R-Op2`** | `Bit 49` | **Progressive** | `-ing` | `-ando`, `-iendo` | Pick `#2` |
| **`R-Op3`** | `Bit 50` | **Past** | `-ed` *(irreg. past via stem/P3)* | `-ó`, `-ado`, `-ido` | Pick `#3` |
| **`R-Op4`** | `Bit 51` | **Nominalizer** | `-tion`, `-sion`, `-ment` | `-ción`, `-sión`, `-miento` | Pick `#4` |

*(Bound prefixes `un-, in-, dis-, re-, pre-` / `des-, in-, re-, pre-` live exclusively on **`SB-R + 2`** from `L9+`. Adverbial `-ly` / `-mente` remains natural orthographic ending in `CL1` or an optional 5th user-bound key.)*

#### 5.2. Verified Role-Based Non-Dead Punctuation Presets (`6/6` PASS)

Validated against hand-encoded maps + Linux XKB files (`[Empirically Measured]`, [`test_ergonomics_qwerty.py`](./reconciliationAudit/tests/test_ergonomics_qwerty.py)):

| Layout | `R-Op1` (Plural) | `R-Op2` (Prog) | `R-Op3` (Past) | `R-Op4` (Nom) | Letter / Dead / `,.` Conflicts | Hand / XKB Note |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`US-ANSI`** | `;` | `'` | `[` | `]` | `0` | All right-hand |
| **`ISO-ES`** | `+` | `-` | `'` | `¡` | `0` | All right-hand (`Ñ`, `´` protected) |
| **`LATAM`** | `+` | `{` | `}` | `-` | `0` | All right-hand (`Ñ`, `´` protected) |
| **`AZERTY`** | `)` | `=` | `` `$` `` | `*` | `0` | All right-hand |
| **`QWERTZ`** | `+` | `#` | `-` | `<` | `0` | **`<` is left-hand** *(XKB `de(basic)` has only `3` right-hand non-dead keys: `+ # -`)* |
| **`Dvorak`** | `-` | `=` | `/` | `\` | `0` | All right-hand |

#### 5.3. Live 1-Line Status Bar vs. Playground 3-Row Discovery Explorer

* **Live Typing (Collapsed 1-Line Status Bar — `NO_FLOATING_WEBVIEW`):** On desktop, inline pre-edit (`SUBTLE_SOLID` high-confidence / `AMBER_DOTTED` low-confidence `P3` margin) and the candidate strip delegate strictly to Native OS IMEs (`TSF`, `IMK`, `IBus`/`Fcitx5`)—never a floating WebView. Collapses to a thin status indicator on high-confidence commits (`~95%` target); unfolds only on residual low-confidence ties or `WAITING_MODE`.
* **Control Center / Playground (Rich 3-Row Discovery View):** Inside the Pastel Music UI (`Onboarding` + 5 routes: `Playground`, `General`, `ChordsL1`, `ChordsL2`, `Preferences`, specified in [`docs/UI.md`](./UI.md)), `UnifiedKeyboardPreview` (with toggleable translucent `HandsPreview` overlay) and an optional 3-row pedagogical breakdown let learners inspect:
  * **Row 1 (Primary Exact `K1`):** High-frequency Zipf matches sharing the exact `K1` and consonant mask.
  * **Row 2 (Secondary Exact `K1`):** Lower-frequency exact-`K1` variants with direct vowel/operator shortcuts.
  * **Row 3 (Permuted Neighbors — Visual Only):** Same consonant set under a *different* `K1` (e.g., *comadre* / *cómoda* when practicing *médico*), never entering the live candidate cycler.

---

## Part II: Language Profiles

Each profile configures only the rules, operator families, `CL2` banks, and examples unique to that language without changing Part I.

---

### 6. Language Profile: English (`en`)

#### 6.1. 3-Paradigm Short-Word & `4+` Content Strategy

* **`1–3` letter words (`QQ` at `L1–L4`; thumb banks at `L5+`/`L7+`):** Words like *the, and, for, you, not, but, bat, bet, bit, cat, of, to, in, is, on* stay out of `CL1`, eliminating massive short-word collisions (`bt` does **not** compete with content words).
  * `SB-L+1` (`L5+`): Top `~26` `3`-char words (*the, and, for, you, not, are, can, all, one, out, has, new...*).
  * `SB-R+1` (`L7+`): Top `~20–24` `2`-char words (*of, to, in, is, on, it, at, be, by, or, as, we, he, my...*).
* **`4+` content words (`CL1`):** Use unified consonant skeletons + optional positional vowels (`system → stm` `[s/L4, t/L2, m/R2]`, `education → edc + R-Op4`, `development → dvlp + R-Op4`, `Monday → mnd + Shift`).

#### 6.2. Phonotactic Elisions, Clutter Forgiveness & Dual-Role `Y` (Law 4 — `en`)

Elisions apply only to skeletons longer than `3` keys, enforce the **3-Key Safety Floor**, follow **Rightmost Elision**, and obey the **Top-500 Zipf Guardrail** (unordered `(K1, body_set)` check):

* **Rightmost Sonorants & Glides (`l, r, m, n, w, y`):** *important* (`imprt` → **`impt`**, drops `r`), *problem* (`prblm` → **`prbl`**, drops `m`), *between* (`btwn` → **`btn`**).
* **Top-500 Guardrail Examples (`[Empirically Measured]`):**
  * *world* (`wrld`): rightmost elision `wrd` collides with Top-500 **`word`** → blocked; `wld` remains owned by Top-500 **`would`**.
  * *watch* (`wtch`): clutter alias `wch` shares `('w', {c, h})` with Top-500 **`which` (`whc`)** → blocked.
  * *thought*: Law 3 deduplicates repeated `h` and `t` to **`thg`** (`tht` is impossible under Law 3).
* **Orthographic Clutter (Tier 2 aliases when guardrail-safe):** Silent `gh` / medial `h` (*through* → `thr`), redundant `ck` / `tch` (*block* → `blk`, while `back` keeps `bck` under the 3-key floor).
* **Dual-Role `Y`:** Initial `Y` (*yes, you, year*) is always locked as `K1`. Non-initial `Y` (*system, energy, happy*) accepts both with-`y` and without-`y` keys inside the compiler without duplicating HUD slots.

#### 6.3. Vowel Disambiguation Strategy (Law 5 — `en`)

For `4+` words, English prioritizes **nuclear (first non-initial) vowels** (`Bits 35–39`) and **silent-`e` / multi-vowel terminal markers** (`Bits 40–44`):
* *beat* (`nuc=e`) ≠ *bate* (`nuc=a, term=e`) ≠ *bite* (`nuc=i, term=e`).
* *plan* (`pln`) vs. *plane* (`plne`, `term=e`).
* *(Note: `bat == bta` and `bt` are verified encoder-level `u64` invariants; in live 3-Paradigm typing, `3`-letter words route to `QQ` or `SB-L+1`.)*

#### 6.4. English Operators (`R-Op1–4`) & Bound Prefixes (`SB-R+2`)

* **`R-Op1` (Plural):** `bks` / `bk + R-Op1` → *books*, `dvlp + R-Op1` → *develops*.
* **`R-Op2` (Progressive):** `wrk + R-Op2` → *working*, `dvlp + R-Op2` → *developing*.
* **`R-Op3` (Past):** `wrk + R-Op3` → *worked*, `dvlp + R-Op3` → *developed*.
* **`R-Op4` (Nominalizer):** `edc + R-Op4` → *education*, `dvlp + R-Op4` → *development*, `dcs + R-Op4` → *decision*.
* **`SB-R+2` (Bound Prefixes, `L9+`):** `un-`, `in-`, `im-`, `dis-`, `re-`, `pre-`, `de-` with `P3` allomorphic assimilation (`in-` + `possible` → *impossible*).

#### 6.5. English `CL2` Phrases & Abbreviations (`SB-L+2`, `L6+`)

| Category | `SB-L+2` Chord | Output *(auto-spaced)* |
| :--- | :--- | :--- |
| **Pronoun + Auxiliary** | `SB-L + iv` / `SB-L + yv` | **I have** / **you have** |
| | `SB-L + im` / `SB-L + yr` | **I am** / **you are** |
| | `SB-L + dn` / `SB-L + wn` | **I don't** / **would not** |
| **Questions** | `SB-L + dy` / `SB-L + hy` | **do you** / **have you** |
| | `SB-L + cy` / `SB-L + ay` | **can you** / **are you** |
| **High-Freq Glue** | `SB-L + nt` / `SB-L + ft` | **in the** / **of the** |
| | `SB-L + ot` / `SB-L + tt` | **on the** / **to the** |
| | `SB-L + tb` / `SB-L + fx` | **to be** / **for example** |
| **Abbreviations** | `SB-L + br` / `SB-L + om` | **BRB** / **OMG** |
| | `SB-L + io` / `SB-L + th` / `SB-L + ik` | **IMO** / **TBH** / **IDK** |

*(Default phrase tables are `.jsonl`-editable; `SB-L+3` at `L10+` holds unlimited personal macros and `3`-key combos.)*

#### 6.6. English Live Status Bar & Playground Examples

* **Live `CL1` tie (`wk` — low-confidence unfolded bar):**
  * **High-confidence default (`Space` commits):** `week `
  * **Unfolded 1-line bar:** `[1] week  ·  [2] wake  ·  [3] weak` (`Tab` cycles at `L3+`; `L8+` adds `R-Op1–3` direct picks alongside `Tab`).
* **Playground 3-Row Explorer (`dvlp`):**
  * **Row 1:** **develop** · *development* (`dvlp+R-Op4`) · *developing* (`dvlp+R-Op2`) · *developed* (`dvlp+R-Op3`)
  * **Row 2:** developer (`dvlpr`) · develops (`dvlp+R-Op1`)

---

### 7. Language Profile: Spanish (`es`)

Spanish shares all of Part I while **restoring `H`, `Ñ`, `W`, and `K` as pure graphemes** (`0` operator bits set), prioritizing **terminal inflectional vowels**, and resolving diacritic-only minimal pairs through **3 orthogonal channels** with automatic Unicode `NFC` accents (*educación*, *médico*, *término*, *terminó*).

#### 7.1. Pure Grapheme Restoration & Short-Word Strategy

* **`H` and `Ñ` are 100% pure letters:** *mucho* (`mch`), *noche* (`nch`), and *niño* (`nñ`) set zero operator bits (verified in `test_bitmask_contract.py`). `W` and `K` remain normal letters for loanwords (*wifi*, *kilo*).
* **`1–3` letter words (`QQ` at `L1–L4`; thumb banks at `L5+`/`L7+`):** *que, con, los, por, sin, uno, año* bypass `CL1`.
  * `SB-L+1` (`L5+`): Top `~26` `3`-char words (*que, con, los, por, las, una, del, más, sus, nos...*).
  * `SB-R+1` (`L7+`): Top `~20–24` `2`-char words (*de, la, el, en, es, no, se, lo, un, al, si, su, te, mi...* — note `AltGr` shield: on `ISO-ES`/`LATAM`, `SB-R` defaults to `Right Ctrl`/`Menu`; if `AltGr` is retained, `el/en/es` stay on `QQ`/`SB-L`).
* **Fingering Examples** *(UI displays `I`/`D`)*: *trabajo* (`tbj`: `[t/I2, b/I1, j/D2]`), *educar* (`edcr`: `[e/I3, d/I2, c/I1, r/I2]`), *educación* (`edc + R-Op4`).

#### 7.2. Phonotactic Elisions (Law 4 — `es`)

Above the `3`-key floor, Spanish applies **Rightmost Elision** to sonorants (`l, r, m, n`):
* Complex onsets: *trabajo* (`trbj` → **`tbj`**), *problema* (`prblm` → **`prbl`**).
* Implosive nasals / trailing liquids: *importante* (`imprt` → **`impt`**), *empezar* (`empzr` → **`empz`**), *constitución* (`cnst + R-Op4` → `cnstK` retired in favor of `R-Op4`).
* Law-1-preserving pruning: *azúcar* (`azcr` hard conflict `+100`) → **`aur`** (`0`) or **`acr`** (`20`), never dropping `a`.

#### 7.3. Vowel Disambiguation Strategy (Law 5 — `es`)

Spanish minimal pairs cluster around **terminal vowels** (`Bits 40–44`) driving gender, derivation, and verb person:
* `costa` (`nuc=o, term=a`) ≠ `casto` (`nuc=a, term=o`).
* Abbreviated query `csta` (`nuc=0, term=a`) matches **`costa`** and rejects **`casto`** in a single bitwise AND + compare (`csto` → *costo*; `cste` → *coste*).

#### 7.4. 3-Channel Spanish Diacritic & Verb-Triplet Resolution

Because Spanish contains over 20 high-frequency diacritic-only pairs (*esta/está*, *que/qué*, *como/cómo*, *el/él*, *de/dé*, *mas/más*, *aun/aún*) and dozens of 3-way verb triplets (*termino/término/terminó*, *publico/público/publicó*), `QC` separates them via **three orthogonal channels**:

1. **`P3` Syntactic Tilde Classifier:** Context resolves standard syntactic cues automatically (leading `¿` → *qué/cómo/dónde*; determiner `el` + noun vs. pronoun `él` + verb; preposition `para/de` + `mí`; `no` + `sé`).
2. **Pre-Chord Dead-Key Acute Flag (`Bit 45`):** Pressing **`´`** immediately *before* a chord sets `FLAG_ACUTE` (`Bit 45`), deterministically selecting the accented / esdrújula form (**`´ + trmn → término`**). Sequential `´ + vowel` in `QQ` stays `100%` native; **`´` is never assigned to `R-Op1–4`**.
3. **Unified Past Operator (`R-Op3`, `Bit 50`, `L8+`):** Splits preterite `-ó` and participles (`-ado/-ido`): **`trmn + R-Op3 → terminó`**. *(At Act I `L1–L7`, triplets rely on channels 1–2 plus the unfolded bar.)*

All three masks for `termino` / `término` / `terminó` are verified unique in `u64` (see [`Architecture.md` §3](./Architecture.md#3-verified-64-bit-u64-bitmask-contract-parameter-registry--hybrid-storage)).

#### 7.5. Spanish Operators (`R-Op1–4`) & Bound Prefixes (`SB-R+2`)

* **`R-Op1` (Plural):** `cs + R-Op1` → *casas* (`Ñ` stays a pure letter!).
* **`R-Op2` (Progressive):** `cnt + R-Op2` → *cantando*, `cm + R-Op2` → *comiendo*.
* **`R-Op3` (Past):** `cnt + R-Op3` → *cantó / cantado*, `trmn + R-Op3` → *terminó*.
* **`R-Op4` (Nominalizer):** `edc + R-Op4` → *educación*, `dvs + R-Op4` → *división*, `pns + R-Op4` → *pensamiento*.
* **`SB-R+2` (Bound Prefixes, `L9+`):** `des-`, `in-`, `re-`, `pre-`, `sub-` with `P3` allomorphic assimilation (`in-` + `posible` → *imposible*; **`des|afortunad|amente`** = `SB-R+2(des) + afrtn`, keeping root `K1 = 'a'`).

#### 7.6. Spanish `CL2` Phrase Chords (`SB-L+2`, `L6+`)

| Category | `SB-L+2` Chord | Output *(auto-spaced)* |
| :--- | :--- | :--- |
| **Prepositional Chains** | `SB-L + dl` / `SB-L + ds` | **de la** / **de los** |
| | `SB-L + el` / `SB-L + eq` | **en el** / **en que** |
| | `SB-L + pq` / `SB-L + qs` | **por qué** / **que se** |
| **Verbal Periphrases** | `SB-L + tq` / `SB-L + va` | **tengo que** / **vamos a** |
| | `SB-L + hq` / `SB-L + ns` | **hay que** / **no sé** |
| **Discourse Connectors** | `SB-L + pe` / `SB-L + sm` | **por ejemplo** / **sin embargo** |
| | `SB-L + ed` / `SB-L + pt` | **es decir** / **por lo tanto** |
| **Conversational** | `SB-L + pf` / `SB-L + mg` | **por favor** / **muchas gracias** |
| | `SB-L + dn` / `SB-L + qt` | **de nada** / **qué tal** |

#### 7.7. Spanish Live Status Bar & Playground Examples

* **Live `CL1` tie (`trmn`):** High-confidence default commits `termino` (or `terminó` when `P3` sees temporal context); unfolded bar surfaces `[1] termino · [2] término (´) · [3] terminó (R-Op3)`.
* **Playground 3-Row Explorer (`mdc`):**
  * **Row 1:** **médico** · *médica* (`mdca`)
  * **Row 2:** medicina (`mdcn`) · mediación (`mdc + R-Op4`)
  * **Row 3 *(Visual Only)*:** comadre (`cmd`) · cómoda (`cmda`)

---

### 8. Extending to New Languages

To add a new language profile (e.g., French `fr`, German `de`, Portuguese `pt`) without modifying Part I, provide these six sections plus CI checks:

1. **Short-Word & `3`-Paradigm Partition:** Top `~26` `3`-char words (`SB-L+1`) and top `~20–24` `2`-char words (`SB-R+1`), confirming `1–3` char exclusion from `CL1`.
2. **Phonotactic Elisions (Law 4):** Sonorant/glide set, Rightmost Elision examples, 3-key floor, and Top-500 unordered `(K1, body_set)` guardrail verification.
3. **Vowel & Diacritic Strategy (Law 5):** Nuclear vs. terminal priority plus dead-key / syntactic diacritic rules.
4. **Pure Graphemes, `R-Op1–4` & `AltGr` Audit:** Verify zero letter, dead-key, `,`, and `.` conflicts on target OS layouts (using Linux XKB / Windows maps) and assign safe `SB-R` defaults.
5. **`CL2` Phrase Bank (`SB-L+2`):** `.jsonl`-formatted seed bank of `50–150` high-frequency phrases and abbreviations.
6. **Held-Out Corpus Gate:** Compile `wordfreq`/SUBTLEX `50k` lexicon + pruned 3-gram/POS LM and pass sentence-level CI accuracy checks before enabling the profile.

---

## Part III: Learning Progression & Empirical Evaluation

### 9. The 14-Level Progressive Gameplay Routine & Validation Protocol

#### 9.1. Onboarding Choices: Layout Track & Starting Level (`L1` or Any Level `X`)

QwertyChords involves **two complementary learning curves**: (1) **logical system progression (`L1–L14`)** across permanent `level_cap` plateaus, and (2) **personal optimization & sharing** (customizing hotkeys, `CL1` overrides, `R-Op1–4` bindings, and shareable `.jsonl` packs in `Preferences`).

To prevent wasted practice and support both cautious beginners and experienced chorders, Day-1 Onboarding makes two decisions explicit:

1. **Single-Memorization Layout & Hardware Choice (`L1`):**
   * Choose **`Stock QWERTY`** *(Recommended Default)* or **`QC-4` (`E↔K, R↔J`)** *before* learning chord shapes (see advantages/disadvantages table in §2.4). Changing layouts later in `Preferences` remains allowed behind an explicit **Muscle-Memory Reset Warning**.
   * If you already own a physical QMK/VIA 3-switch split-spacebar keyboard (`2.25u + 1.25u + 2.75u`), enable `physicalSplit3Enabled` at `L1` Onboarding so thumb reach is locked in from Day 1.
2. **Start at Level `1` *(Recommended)* — Or Jump Straight to Any Level `X` (`startLevel: 1..14`):**
   * **`startLevel = 1` *(Recommended)*:** Guarantees `0%` Day-1 speed drop. You progress one small feature at a time via 3-minute **Delta Drills** whenever the quiet *"Level N+1 Ready"* tray indicator detects readiness (`≥ 95%` Top-1 stability, low rollback rate, stable `IW`).
   * **`startLevel = X` *(Freedom to Start Anywhere)*:** Users who prefer learning faster can select any starting level `X` (`L1–L14`) during Onboarding. `QC` still runs the mandatory 2-minute `L1` kinematic/hardware probe first, then launches a **Consolidated `Levels 1..X` Onboarding Drill** teaching every prerequisite rule up to Level `X` at once.
   * **Permanent `level_cap` Lock:** Stopping at any plateau (`L3`, `L6`, `L7`, `L10`, `L14`, or any level) is permanent—every key assigned strictly to levels `> level_cap` stays `100%` OS-native.

#### 9.2. Monotonic Muscle-Memory Guarantee & `SB-L / SB-C / SB-R` Continuity

Every transition from Level `N` to Level `N+1` obeys the **Strict Input Superset Rule (`Level N ⊂ Level N+1`)**:

1. **Zero Refactor of Learned `CL1` or `QQ` Habits:** Every `QQ` word, full-stem `CL1` chord (e.g., `wrkng`, `edctn`, `impsb`), and `CL2` chord learned at Level `N` remains **`100%` valid with identical Top-1 output** at all Levels `> N`. Suffixes (`L8`), bound prefixes (`L9`), and `4`-key `NKRO` strikes (`L11`) layer *on top* as optional shortcuts rather than invalidating earlier stems.
2. **Tie-Breaking Persistence (`Tab` Stays Active):** `Tab`/`Shift+Tab` cycling introduced at `L3` stays active through `L8–L14` alongside `R-Op1–4` `#1–#4` direct picks—so learned tie-breaking reflexes never break.
3. **`SB-L / SB-C / SB-R` Are Strictly Additive (Zero `CL1` Collision):**
   * **`SB-C` (`Space`):** **`0%` muscle-memory change (`L1–L14`)**—always a pure zero-lag word delimiter and active-word commit.
   * **`SB-L` (`L5–L6`, `L10`) & `SB-R` (`L7`, `L9`):** Because `1–3` char words are **excluded from `CL1` at `L1–L4`**, learners never memorize temporary `CL1` chords for *the, and, que, con, of, de* that would later be overwritten. Sequential `QQ` (`t-h-e-Space`, `d-e-Space`) keeps working `100%` identically after `L5`/`L7` unlock, letting 1-stroke thumb chords replace `QQ` organically with zero error penalty.
   * **Orthogonal `pinned_thumb` Postures:** `L4` Free-Thumb bottom-row reaches (`X,C,V,B,N,M`) apply solely to unmodified `CL1` chords (`pinned_thumb = None`), never colliding with thumb-held `SB-L`/`SB-R` chords.
4. **Two Honest Thumb Coordinate Caveats & Mitigations:**
   * *Laptop `Alt` Reach Awareness:* `L1` Onboarding displays the resting `SB-L / SB-C / SB-R` landmarks visually so thumbs know where future banks live (users wanting full 3-Split thumb muscle memory from Day 1 may jump straight to `L5–L7`).
   * *Virtual `Alt` → Physical Split-3 Spacebar (`L12`):* Upgrading to a QMK/VIA 3-switch spacebar keeps **every logical chord `100%` identical** (`0` dictionary refactor), introducing only a `~1.5u` inward thumb coordinate shift (`~3–8 hrs` motor adaptation)—eliminated entirely if existing Split-3 owners opt in at `L1` Onboarding.

#### 9.3. Clear 14-Level Guide (`Act I: L1–L7` & `Act II: L8–L14`, Organic "Bottleneck-Pull")

Each level relieves the **single clearest remaining typing bottleneck** exposed after mastering the prior level:

| Act | Lvl | Level Name | Spacebar / HW | What Unlocks *(Additive Only)* | Bottleneck Relieved ("Why Upgrade?") | Plateau? | Modeled WPM (`80` Base)* |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :---: |
| **Act I: `QC T1`** (`$0` `2KRO`, Stock or `QC-4`) | **1** | **Calibration & Shield** | `SB-C` *(or Split-3)* | Layout track (`Stock`/`QC-4`), `P25/P50/P90`, `2KRO`/Hz probe, `DHM`, pure `QQ` | Prevents accidental rollover misfires | Baseline | **`80 WPM`** (`1.00×`) |
| | **2** | **25 Open Chords** | `SB-C` only | Top `25` zero-collision `4+` `CL1` chords (no ties) | Instant ROI on top content words | Starter | **`~85–90 WPM`** (`1.08×`) |
| | **3** | **Core `CL1` + `P3` Brain** | `SB-C` only | Top `300` `CL1` + `P3` LM + 1-line bar (`Tab` cycle) | Covers `~46%–72%` of `4+` chars | **Plateau #1** *(Casual)* | **`~100–110 WPM`** (`1.30–1.37×`) |
| | **4** | **Full `CL1` + Free Thumbs** | `SB-C` only | Full `4+` `CL1` + Free-Thumb (`L1/R1`) postures | Eliminates remaining `4+` sequential words | `CL1` ceiling | **`~120–145 WPM`** (`1.50–1.83×`) |
| | **5** | **`CL2` Gateway** | 2-Split (`L/C`) | `SB-L+1` (`~26` `3`-char words) + solo-tap Undo | `3`-char `QQ` words (`the/and/que/con`) | 1st thumb bank | **`~134–155 WPM`** (`1.68–1.94×`) |
| | **6** | **Phrase Flow** | 2-Split (`L/C`) | `SB-L+2` (`50–80` 2-word phrases & abbreviations) | Repetitive 2-word glue (`of the/de la`) | **Plateau #2** *(Daily Sweet Spot)* | **`~145–160 WPM`** *(+phrasing)* |
| | **7** | **Full 3-Split** | Virtual 3-Split | `SB-R+1` (`~24` `2`-char words) | Remaining `2`-char `QQ` words (`de/of/in`) | **Plateau #3** *(`2× QQ` Target)* | **`~155–165 WPM`** (`1.94–2.06×`) |
| **Act II: `QC T2`** (Pro / `NKRO` / Split-3) | **8** | **Dual-Role Suffixes** | Stock or `QC-4` | `R-Op1–4` suffixes + `#1–#4` picks *(keeps `Tab`)* | Inflected endings & multi-tap ties | Max stock HW | **`~170–175 WPM`** *(est.)* |
| | **9** | **Morpheme Chaining** | Stock or `QC-4` | `SB-R+2` bound prefixes + `P3` assimilation | Long prefixed words (`in-+posible`) | Poly-morphemic | **`~180–185 WPM`** *(est.)* |
| | **10** | **Phrase Architect** | Stock or `QC-4` | `SB-L+3` custom `.jsonl` banks & domain macros | Boilerplate emails, code & jargon | **Custom Pro Plateau** | **`~190–200 WPM`** *(est.)* |
| | **11** | **NKRO Pure Chords** | `NKRO` board | `4`-key simultaneous chords (arpeggios off) | Arpeggio roll latency on `NKRO` boards | `NKRO` precision | **`~200–212 WPM`** *(est.)* |
| | **12** | **Physical Split-3 `SB`** | QMK/VIA Split-3 | Physical 3-switch `SB` (`2.25u+1.25u+2.75u`) | Outer thumb reach to `Alt` keys | Thumb mastery | **`~212–225 WPM`** *(est.)* |
| | **13** | **Poly-Morphemic Overlays** | Full `T2` Stack | Single-flow `Prefix+Stem+R-Op` + domain `.jsonl` overlays *(no layout swap; `QC-4` lives at `L1`)* | Multi-affix & bilingual vocabulary | Domain expert | **`~225–240 WPM`** *(est.)* |
| | **14** | **`QC` Grandmaster** | Full `T2` Stack | Deep `200–400+` phrase banks + reflex-paced `IW` | Unchorded `QQ` floor minimized | **Plateau #4** *(Expert)* | **`~240–260+ WPM`** *(familiar prose, unverified)* |

* **Zero-Penalty `QQ` Safety Net:** At every level (`L1–L14`), typing sequentially in `QQ` works seamlessly.

#### 9.4. Modeled Amdahl WPM Calibration (`[Modeled / Analytical Estimate]`)

Combining measured EN repo-doc character shares ([`test_lexicon_accuracy_and_savings.py`](./reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py)) with **Amdahl's Law** (**Amdahl, 1967**) at an `80 WPM` base (`150 ms/char`) and **assumed** effective per-level speedup factors (`2.25×–2.45×`, bounded below the `3.74×` raw `285 ms`-cycle reference, excluding cognitive/verification pause):

| Level | Accel. Share | Assumed Eff. Speedup | Modeled WPM | Ratio vs. `80 WPM` `QQ` |
| :--- | :---: | :---: | :---: | :---: |
| **`L1`** (`QQ` baseline) | `0.0%` | `1.00×` | `80.0 WPM` | `1.00×` |
| **`L2`** (Top-25 `4+` `CL1`) | `13.1%` | `2.30×` | `86.4 WPM` | `1.08×` |
| **`L3`** (Top-300 `4+` `CL1`) | `46.4%` | `2.40×` | `109.7 WPM` | `1.37×` |
| **`L4`** (Full `4+` `CL1`) | `76.8%` | `2.45×` | `146.7 WPM` | `1.83×` |
| **`L5`** (`+ SB-L+1` `3`-char, `0.65×` mult.) | `84.4%` | `2.35×` | `155.3 WPM` | `1.94×` |
| **`L7`** (`+ SB-R+1` `2`-char, `0.70×` mult.) | `92.5%` | `2.25×` | `164.5 WPM` | `2.06×` |

#### 9.5. Validation-Gated Delivery & NASA-TLX Empirical User Study

All claims are gated by measurable milestones before moving forward:

1. **Phase 0 (Offline Corpus & Accuracy Gate):** Port `compiler/src/pipeline/laws.py` + `wordfreq`/SUBTLEX `50k` held-out sentence benchmarks + pruned 3-gram/POS LM. **Exit gate:** `Top-1 ≥ 94%` (EN) and `≥ 92%` (ES), `6/6` layout checks PASS.
2. **Phase 1 (Core + Track A MVP):** Rust/WASM engine, Web Playground (featuring `L1` `Stock`/`QC-4` selection + `startLevel` consolidated drills), and MV3 Browser Extension (`L1–L7`). **Exit gate:** Live typist timing trial (`60–110 WPM`) confirms `< 0.5%` `QQ` false-positive misfires.
3. **Phase 2 (Track B Desktop IMEs):** Native OS IMEs (`TSF`, `IMKInputController`, `IBus/Fcitx5`) + Tauri 2.0 Control Center.
4. **Phase 3 (Act II & Pre-Registered Empirical Study):** `8–12` participants over `10` sessions comparing net WPM, real-word error rate, and subjective cognitive/physical/temporal workload measured via the **NASA-Task Load Index (NASA-TLX)** (**Hart, 2006**; originally introduced by **Hart & Staveland, 1988**) against each participant's `QQ` baseline. Results will be published transparently alongside the repository.

---

## 10. Bibliography

The references below document the academic, biomechanical, statistical, and computational foundations cited throughout QwertyChords. *(See also the companion Spanish research summary: [`docs/Informe_de_investigacin_Estudios_y_autores_mencionados_en_Qw.md`](./Informe_de_investigacin_Estudios_y_autores_mencionados_en_Qw.md).)*

### 1. Academic Research: Abbreviated Text Input and Prediction

* **Shieber, S. M., & Nelken, R. (2007).** "Abbreviated Text Input Using Language Modeling." *Natural Language Engineering*, 1(1), 1–19. Cambridge University Press (Division of Engineering and Applied Sciences, Harvard University).
  * URL: https://www.eecs.harvard.edu/~shieber/Biblio/Papers/abbrev-nle-submit.pdf
  * *Relevance:* Grounds vowel-reduced consonant skeletons decoded by statistical language models (n-grams / FSTs) without forcing interactive menu selection (§1.1).
* **Koester, H. H., & Levine, S. P. (1996).** "Effect of a Word Prediction Feature on User Performance." *AAC: Augmentative and Alternative Communication*, Vol. 12, pp. 155–166.
  * URL: https://kpronline.com/files/KOESTER-LEVINE-Effect-of-a-word-prediction-feature-on-user-performance.pdf
  * *Relevance:* Establishes that scanning candidate lists adds perceptual/cognitive overhead (median `38%` keystroke savings vs. only `4%` net speed gain), motivating the collapsed 1-line status bar and pure `Space` commit rule (§1.2, §4).
* **Brysbaert, M., Keuleers, E., & New, B. (2011).** "Assessing the usefulness of Google Books’ word frequencies for psycholinguistic research on word processing." *Frontiers in Psychology*, doi: `10.3389/fpsyg.2011.00027` *(also discussed alongside SUBTLEX-US [Brysbaert & New, 2009] and SUBTLEX-ESP [Cuetos et al., 2011])*.
  * URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC3111095/pdf/fpsyg-02-00027.pdf
  * *Relevance:* Supports subtitle-based frequency priors (SUBTLEX-US/SUBTLEX-ESP) for conversational Zipf ranking in the Phase 0 `50k` lexicon compiler (§1.4, §9.5).
* **Hart, S. G. (2006).** "NASA-Task Load Index (NASA-TLX); 20 Years Later." NASA-Ames Research Center *(reviewing the scale originally introduced by Hart, S. G., & Staveland, L. E., 1988)*.
  * URL: https://www.nasa.gov/wp-content/uploads/2026/01/hfes-2006-paper.pdf?emrc=6a0d42f3d931e
  * *Relevance:* Defines the multidimensional workload instrument used to evaluate cognitive, physical, and temporal load in the Phase 3 longitudinal user study (§9.5).

### 2. Biomechanics and Piano Technique

* **Golandsky, E. (n.d.).** "The Taubman Approach: Basic Principles." *Edna Golandsky* *(summarizing the core principles developed by Dorothy Taubman)*.
  * URL: https://www.ednagolandsky.com/the-taubman-approach-basic-principles/
  * *Relevance:* Informs coordinated hand-forearm alignment and rotational approach angles adapted as a compiler posture heuristic (§2.2).
* **University of Ottawa (uOResearch). (n.d.).** "Translating Taubman: The biomechanics of 'curling the fingers' in piano technique." *University of Ottawa* *(author names and publication year are not listed in the retrieved excerpts)*.
  * URL: https://ruor.uottawa.ca/bitstreams/e8c34702-b092-4a46-80d8-76f72c32eff3/download
  * *Relevance:* Translates Taubman pedagogical concepts into anatomical biomechanics regarding finger isolation and muscle co-contraction (§2.2).

### 3. Statistical Laws and Computational Performance

* **Wikipedia. (n.d.).** "Zipf's law." *Wikipedia* *(documenting the empirical law formulated by George Kingsley Zipf in _The Psychobiology of Language_, 1935, and _Human Behavior and the Principle of Least Effort_, 1949)*.
  * URL: https://en.wikipedia.org/wiki/Zipf%27s_law
  * *Relevance:* Documents the rank-frequency power law underpinning dictionary ordering and the Top-500 Zipf Guardrail (§1.4, §3.2).
* **Amdahl, G. M. (1967).** "Validity of the Single Processor Approach to Achieving Large Scale Computing Capabilities." *AFIPS Conference Proceedings*, Vol. 30 (Atlantic City, N.J., Apr. 18–20), AFIPS Press, Reston, Va., pp. 483–485.
  * URL: https://www3.cs.stonybrook.edu/~rezaul/Spring-2012/CSE613/reading/Amdahl-1967.pdf
  * *Relevance:* Frames the theoretical throughput ceiling imposed by unchorded sequential `QQ` characters across the 14-level progression (§1.5, §9.4).
