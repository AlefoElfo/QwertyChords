# QwertyChords — Second Critical Audit (Evidence-Based Rejection Review)

> **Audit Posture:** Adversarial auditor actively seeking grounds for rejection
> **Audited Artifacts:** [README.md](../README.md), [Documentation.md](../docs/specification/Documentation.md), [Architecture.md](../docs/architecture/Architecture.md), [LICENSE](../LICENSE)
> **Repository State:** `HEAD = 2fb6166` (unchanged since the [first audit](./qwertychords_critical_audit.md)). 0 lines of code, 0 lexicons, 0 tests, empty `docs/adr/`, `spec/schemas/`, `spec/conformance/`.
> **What is new in this audit:** Instead of re-arguing the first audit, this review **measures** the proposal. A collision simulator ([collision_sim.py](./simulation/collision_sim.py)) applied the spec's own `ChordL1` rules to 50,000 real English and Spanish word forms weighted by usage frequency. Then this audit checks the spec's examples against its own laws, and looks at areas the first audit did not cover: layouts, modal apps, error detectability, learnability/ROI, licensing, prior art and governance.

---

## Executive Verdict: **REJECT — the core value claim is false when measured**

> [!CAUTION]
> The proposal's central promise, *"the highest-ranked candidate is likely to be the exact word the writer intended"* ([Documentation.md L73](../docs/specification/Documentation.md#L73)), **does not hold up on real frequency data**:
> * **Spanish (the language the system was designed in):** the first candidate is wrong for **about 1 in every 3 words** (Top-1 = 66.7–73.0%).
> * **English, typed the way the README teaches it (pure abjad):** the first candidate is wrong for **about 1 in every 4–5 words** (Top-1 = 76.9–79.5%).
> * **English using the spec's "type short words in full" rule:** accuracy goes up (88–91%), but compression on the 100 most frequent words (49% of all text) drops to **~5%**. That rule also breaks the README's own headline examples.
>
> Every wrong first candidate is a **real, correctly spelled word**, so spellcheckers can't flag it. The result is silent corruption of meaning that the user has to proofread out by hand.

### Status of First-Audit Blockers

None of the eight findings from the first audit have been addressed (the repo has not changed). They all still apply, and the findings below come **on top of** them:

| First-Audit Finding | Status |
| :--- | :---: |
| Rollover paradox & hidden `KeyDown` lag | ❌ Open |
| Spacebar Carousel deadlock | ❌ Open |
| Operator overloading / Spanish `ch` | ❌ Open |
| Bitmask & unanchored-fallback contradictions | ❌ Open |
| Taubman ergonomic fallacy | ❌ Open |
| Wayland / caret / backspace / keylogger risk | ❌ Open |
| Closed-loop HUD speed ceiling | ❌ Open |
| Over-engineering / no validation | ❌ Open |

---

## Second-Audit Scorecard

| # | Domain | Core Defect | Severity |
| :-: | :--- | :--- | :---: |
| **S1** | Empirical Accuracy | Measured Top-1 accuracy falls far short of the claims (ES ≈ 70%, EN abjad ≈ 78%) | **BLOCKER** |
| **S2** | Spec Self-Consistency | Two incompatible indexing models; the flagship examples fail under the spec's own laws | **BLOCKER** |
| **S3** | Rule Logic | Rightmost-Elision, 3-Key Floor and Law 1 are broken by the spec's own examples | **HIGH** |
| **S4** | Spanish Linguistics | Diacritic-only minimal pairs (`esta/está`, `que/qué`) can't be resolved; `Ñ` is both a letter and an operator | **BLOCKER** |
| **S5** | Layout Universality | Scan-code operators land on letters on AZERTY / QWERTZ / ISO-ES | **HIGH** |
| **S6** | App Context Safety | Vim, Gmail/Figma single-key shortcuts and games get injected words as commands | **BLOCKER** |
| **S7** | Error Detectability | Errors are real words, so spellcheck can't catch them; zero-match fallback inserts consonant garbage | **HIGH** |
| **S8** | Learnability & ROI | The "zero memorization" claim is false; payback period is months, assuming the gain is real at all | **HIGH** |
| **S9** | Ecosystem Coexistence | Conflicts with autocomplete, autocorrect, CJK IMEs, screen readers, undo stacks | **MEDIUM** |
| **S10** | Privacy, Licensing & Governance | Plaintext token buffer, CC BY-SA corpus obligations, no prior-art analysis, bus factor of 1 | **MEDIUM** |

---

# Part I: Why QwertyChords Is Not Worth the Effort

## S1 (BLOCKER): Measured Accuracy Is Far Below What the Proposal Implies

**Method.** I ran the spec's canonical **Tier 1** rules (Law 1 initial letter, Law 2 consonant order with the 5-key cap, Law 3 geminate collapse + chordal dedup, English full-letter short words, Spanish consonant skeletons with accents stripped) over the **10k (web bundle) and 50k (desktop bundle)** most frequent word forms from `wordfreq` (a SUBTLEX/web/news/social blend). Accuracy is weighted by token frequency, so a miss on *the* counts far more than a miss on *zeppelin*. Operators, Tier 2 elisions and `ChordL2` were not modeled. Each of those only **adds** keys that can collide. Full output: [collision_results.txt](./simulation/collision_results.txt).

| Language / Bundle | Lookup Mode | Top-1 Token Accuracy | Wrong First Word | Tokens in Ambiguous Buckets |
| :--- | :--- | :---: | :---: | :---: |
| **EN 10k** | Arpeggio (ordered, canonical) | 91.1% | 1 in 11 | 54.4% |
| **EN 10k** | Pure Chord (anchored set) | 88.3% | 1 in 9 | 59.7% |
| **EN 10k** | Pure abjad (as sold in the README) | **79.5%** | **1 in 5** | 84.3% |
| **EN 50k** | Arpeggio (ordered, canonical) | 88.4% | 1 in 9 | 72.5% |
| **EN 50k** | Pure Chord (anchored set) | 84.9% | 1 in 7 | 81.8% |
| **EN 50k** | Pure abjad (as sold in the README) | **76.9%** | **1 in 4** | 94.1% |
| **ES 10k** | Arpeggio (ordered, canonical) | **73.0%** | **1 in 4** | 88.6% |
| **ES 50k** | Arpeggio (ordered, canonical) | **69.6%** | **1 in 3** | 97.0% |
| **ES 50k** | Pure Chord (anchored set) | **66.7%** | **1 in 3** | 98.5% |
| **ES 50k** | + 1st vowel always added (optimistic Law 5) | 83.5% | 1 in 6 | 85.5% |

```mermaid
xychart-beta
    title "Top-1 token accuracy (50k bundle) vs. ~95% needed to type without looking"
    x-axis ["EN ordered", "EN chord", "EN abjad", "ES ordered", "ES chord", "ES +vowel"]
    y-axis "Top-1 %" 50 --> 100
    bar [88.4, 84.9, 76.9, 69.6, 66.7, 83.5]
    line [95, 95, 95, 95, 95, 95]
```

**What this means:**
* **Spanish, the origin language and the proposed flagship, is the worst case.** **97%** of Spanish tokens live in ambiguous buckets. Biggest buckets: `cr` = **114 words**; `cnrst` (Pure Chord) = **146 words**.
* **Even if the user always adds a vowel** (more keys and more thinking per word), Spanish only reaches 83.5%. That is still one Carousel or Undo intervention every ~6 words.
* **The ~1,000-word "Zipf rescue" argument fails:** the colliding words *are* the frequent ones (`como/cómo/cama/come`, `costa/cuesta/costo`, `the/that/they`, `for/free/four/far`).

**Compression is weak exactly where most of the text is:**

| Metric | English | Spanish |
| :--- | :---: | :---: |
| Avg letters per token | 4.42 | 4.43 |
| Avg chord keys per token (canonical) | 3.18 | 2.43 |
| Key reduction (before Carousel/Undo/vowel overhead) | **28.2%** | 45.2% |
| Share of tokens with ≤ 4 letters | **61.4%** | 58.3% |
| Top-100 words: share of all text | 49.0% | 53.0% |
| Top-100 words: letters → chord keys | **2.78 → 2.63 (≈5% saved)** | 2.49 → 1.56 |

In English, half of everything typed gets almost no keystroke saving, while the user still pays the chord's release wait and the risk of a wrong candidate. In Spanish the compression is real, but it is paid for with a 1-in-3 error rate.

---

## S2 (BLOCKER): The Spec Has Two Irreconcilable Indexing Models

The README teaches **pure abjad** (*"Ths sntnc s stll cmpltly rdbl"*, `wk → week`, `rd → read`, `bt → but`). The English profile requires **full letters for 3–4 letter words** ([Documentation.md L314](../docs/specification/Documentation.md#L314)). Run the spec's own examples through its own rules:

| Spec Example (Source) | Promised Result | What the Spec's Own Rules Actually Produce |
| :--- | :--- | :--- |
| `w`+`k` → **week** ([README L89](../README.md#L89)), the flagship Carousel demo | week / wake / weak | *week* is 4 letters → full-letter rule → `wek`. Under canonical rules, `wk` reaches only **`wk`, `Waikiki`** |
| `rd` → **read** vs `dr` → **dear** (Law 1 rationale, [L136](../docs/specification/Documentation.md#L136)) | read / dear | *read* → `read`, *dear* → `dear`. `rd` gives **ready, radio, reader**; `dr` gives **Dr, dairy, diary** |
| `bt` → **but** ([L339](../docs/specification/Documentation.md#L339)) | but | Canonical `bt` gives **beauty, Betty, booty** first |
| `pln` → **plan** vs `plne` → **plane** ([L340](../docs/specification/Documentation.md#L340)) | plan | *plan* (4 letters) → `plan`; `pln` gives **plane, plain, pipeline**, the opposite of what's promised |
| `th`→the, `wt`→with, `wd`→would, `cd`→could ("Zipf Briefs for Free", [L316](../docs/specification/Documentation.md#L316)) | free briefs | None of these follow from the laws. `th` → **teeth, tooth**; `wt` → **witty, Wyatt**; `cd` → **CD, coded**. They are **hand-assigned briefs**, i.e. memorization |
| `edc` → **educar** (ES HUD, [L495](../docs/specification/Documentation.md#L495)) | educar | Law 2 requires the final `r` → `edcr`. `edc` gives **educado, educada, educa** |
| `cn` → con, cine, cuna, cena, cano ([L415](../docs/specification/Documentation.md#L415)) | 5 options | Law 3 chordal dedup folds **cinco, canción, conoce, ciencia, conciencia, cocina** into `cn` too |
| `tht` → **thought** ([L329](../docs/specification/Documentation.md#L329)) | thought | **Impossible:** Law 3 chordal dedup means `t` can only be pressed once. `tht` can't exist as a chord |

**Consequence:** the project can't index both models without merging their collision sets (pushing English toward the 77% abjad figure), and it can't drop either one without contradicting the README or the profile. Users get taught examples that the engine, built as specified, will not produce.

---

## S3 (HIGH): The "Deterministic Laws" Contradict Each Other

The spec says *"five deterministic laws"* ([README L129](../README.md#L129)). Its own examples break them:

1. **The Universal Rightmost-Elision Rule** ([L158](../docs/specification/Documentation.md#L158)) says the *rightmost* elidable consonant is canonical. The examples drop the **leftmost** one instead:
   * *important* `imprt` → **`iprt`** (drops `m`, leftmost; rightmost elidable is `r` → `impt`)
   * *problem* `prblm` → **`pblm`** (drops `r`; rightmost elidable is `m` → `prbl`)
   * *between* `btwn` → **`btn`** (drops `w`; rightmost elidable is `n` → `btw`)
   * *constitución* `cnstK` → **`cstK`** (drops `n`, leftmost)
2. **The 3-Key Safety Floor** ([L159](../docs/specification/Documentation.md#L159)) forbids elision down to 2 keys (`work` needs `wrk`, not `wk`). Yet `wd` (*would*: w-l-d → drop `l`), `cd` (*could*) and `wt` (*with*) are promoted as briefs. In English, *with* is a 4-letter word that the short-word rule says to type in full.
3. **Law 1 with prefix operators:** "`initialChar` anchors on the first root letter immediately following the prefix" ([L134](../docs/specification/Documentation.md#L134)). The showcase *desafortunadamente* = `WfrtH` ([L453](../docs/specification/Documentation.md#L453)) has root ***a**fortunad-*. The first root letter is `a`, not `f`. The headline Spanish example breaks Law 1.
4. **Positional `H` ambiguity after a prefix:** in *deshacer* = `W`+`hcr`, the `h` is the second physical key. Under "non-initial `H` = `-mente/-dad` operator" ([Architecture.md L293](../docs/architecture/Architecture.md#L293)), it's undefined whether it counts as a root letter or an operator.
5. **Capitalization gaps:** `Shift` capitalizes "Option #1". No rule covers capitalizing Option #2+ from the Carousel, ALL-CAPS words, or camelCase. And `Shift` as the *first* key ([L251](../docs/specification/Documentation.md#L251)) is indistinguishable from ordinary `Shift`+letter typing of a capital letter followed by fast rollover.

A spec that can't be applied consistently by its own author can't be turned into a compiler, a conformance suite or a lesson plan.

---

## S4 (BLOCKER): Spanish Has Collisions That No Key Can Resolve

### 4.1. Diacritic-only minimal pairs
The spec lists *"automatic diacritic restoration"* as Spanish's headline benefit ([L411](../docs/specification/Documentation.md#L411)). But many of Spanish's most frequent words differ **only by an accent**: same consonants, same vowels, same order. Law 5 vowel filtering can't separate them:

| Pair (all top-frequency) | Same skeleton + same vowels |
| :--- | :--- |
| **esta / está / ésta** | `est` + a |
| **que / qué** · **como / cómo** · **donde / dónde** · **cuando / cuándo** | identical |
| **el / él** · **tu / tú** · **mi / mí** · **si / sí** · **se / sé** · **mas / más** · **de / dé** · **te / té** | identical |
| **solo / sólo** · **aun / aún** · **este / esté** · **papa / papá** | identical |
| **publico / público / publicó** · **termino / término / terminó** · **practico / práctico / practicó** · **calculo / cálculo / calculó** | identical (three-way, across every regular `-ar` verb with esdrújula nouns) |

Picking between these is a **syntactic** decision (*¿Cómo estás?* vs. *como siempre*; *Esta casa* vs. *Está aquí*). A unigram Zipf ranker will get them wrong systematically. Worse, it fixes the user's accent mistakes in the wrong direction: it removes correct accents and adds wrong ones.

### 4.2. The `Ñ` key is both a letter and an operator
The Spanish plural operator is bound to the **physical `R5` home key, which is `Ñ` on ISO-ES/LATAM keyboards** ([L450](../docs/specification/Documentation.md#L450)). The same section says **`Ñ` is a root grapheme** with its own bit (*año, niño, mañana, español*, [L452](../docs/specification/Documentation.md#L452)). On the target hardware, chording `a`+`ñ` could mean *año* or *a* + plural, and `n`+`ñ` could mean *niño* or `n` + plural. There is no positional rule like the `H` one, and no fallback.

### 4.3. Inflection volume
Spanish verbs have ~50 synthetic forms each. The simulation shows `trbj` alone covers *trabajo, trabajar, trabaja, trabajaba, trabajó, trabaje, trabajé, trabajará…*. The `,` and `.` operators cover only 4–5 of those forms. The rest drop into the Carousel. This is why Spanish Top-1 sits near 70%.

---

## S5 (HIGH): "Physical Scan Codes" Break on Most Non-US Layouts

Binding operators to physical positions ([Architecture.md L187](../docs/architecture/Architecture.md#L187)) assumes those positions hold punctuation. They often hold **letters**:

| Layout | Physical `;` position (R5 home) | Physical `'` position | Physical `,` / `.` | Result |
| :--- | :--- | :--- | :--- | :--- |
| **ISO-ES / LATAM** | **`Ñ`** (letter) | `´` dead key / `{` | `,` / `.` | Plural operator collides with *ñ* words (see S4.2) |
| **French AZERTY** | **`M`** (letter!) | **`ù`** (letter) | `;` / `:` | Operators eat the letter `m` (and `ù`), and `,` moves to the `M` key position on US |
| **German QWERTZ** | **`Ö`** (letter) | **`Ä`** (letter) | `,` / `.` | Operators eat umlaut letters, blocking any future `de` profile |
| **Dvorak / Colemak** | `S` / `O` (letters) | `-` / `'` | `W`/`V` · `,`/`.` | The author's own Dvorak journey ([README L7](../README.md#L7)) is unsupported |

[Documentation.md §8](../docs/specification/Documentation.md#L504-L513) says French and German profiles can be added *"without modifying Part I"*. On their native layouts the operator design collides with letters, so that claim is false. Also, the whole biomechanical section assumes US QWERTY geometry and ignores layout.

---

## S6 (BLOCKER): Injecting Words into Apps That Treat Letters as Commands

The only protections are **"modifier active → bypass"** and a **per-process blocklist** ([Architecture.md L186–189](../docs/architecture/Architecture.md#L186-L189)). Many apps use **bare letters as commands**, with no modifier:

* **Vim / Neovim / Helix / Emacs evil-mode (normal mode):** an accidental `d`+`w` overlap (a perfectly normal Vim motion typed fast) gets turned into a chord, and the engine injects a whole word, e.g. *would*, which Vim runs as the commands `w o u l d`. That moves the cursor, opens a line, undoes, and deletes. A chord engine in a modal editor **destroys files**.
* **Web apps inside one process (`chrome.exe`):** Gmail (`j/k/e/r/#`), YouTube (`k/j/l/f/m`), GitHub (`g c`, `t`), Jira, Linear, Notion slash menus, X/Twitter. The process blocklist can't tell Gmail apart from a Google Doc in the same browser.
* **Creative and pro tools:** Figma, Photoshop, Blender, DaVinci and Ableton use single-letter tool shortcuts (`v`, `b`, `e`, `r`, `g`, `s`). Chords there trigger strings of tool switches.
* **Terminals and TUIs:** `less`, `htop`, `tig`, `lazygit`, `vim` over SSH, tmux prefixes.
* **Games:** WASD + nearby keys are pressed *simultaneously by design*. The blocklist must be manually filled in for every game, and one forgotten title gives the user broken controls (plus possible anti-cheat flags, see first audit).

The engine has **no notion of "the focused element is an editable text field."** Without that, its default behavior is unsafe.

---

## S7 (HIGH): Errors Are Silent and Undetectable

* **Real-word errors pass every spellchecker.** A QWERTY typo (*teh*) gets a red underline. A QwertyChords miss produces *weak* for *week*, *cuesta* for *costa*, *está* for *esta*, *cómo* for *como*: all valid words, all invisible to spellcheck. These are well known as the hardest class of errors to proofread. With S1's 1-in-3 (ES) to 1-in-5 (EN abjad) miss rates, every message needs **semantic proofreading**. That's a big hidden time cost, and in emails, contracts or medical notes (the spec's own `médico` example) it's a professional liability.
* **The zero-match fallback inserts garbage.** When nothing matches, the FSM *"emits the raw buffered characters in keydown order"* ([Architecture.md L229](../docs/architecture/Architecture.md#L229)), so documents get skeleton fragments like `wrk`, `dvlp;` or `Wfrt` with operators turned into literal punctuation.
* **Undo is a dead end.** Chord-level Undo deletes the word but gives no guided path forward. The user has to guess another skeleton or retype the word letter by letter, which means switching mental models mid-sentence.
* **The 3-row HUD hides the evidence.** Picking the right candidate needs the user's eyes on the HUD, but touch typists look at the text (or their notes), not at a popup by the caret.

---

## S8 (HIGH): "Zero Memorization" Is False, and the ROI Doesn't Add Up

**What a user actually has to learn** (counted from the spec):

| Item to internalize | Count |
| :--- | :---: |
| Execution laws + Safety Floor + Rightmost-Elision + Tier-2 clutter rules + dual-role `Y` | 9 rules |
| English operators × morphemes packed into them | 5 keys / **23 morphemes** |
| Spanish operators × morphemes (different keys!) | 6 keys / **26 morphemes** |
| Compound operators (`,n`, `,d`, `.n`, `,Ñ`) | 4 |
| Hand-assigned briefs (`th`, `wt`, `wd`, `cd`, `shd`, …) | open-ended |
| `ChordL2` phrases per language (arbitrary mnemonics: `tky`, `yre`, `qro`, `smb`, `prt`) | ~26 EN + ~24 ES |
| Timing modes (Pure / Legato / Anchor), Carousel window, `Shift` timing | 5 |

At typing speed, the user also has to run **orthographic analysis in real time**: which consonants are "sonorants in a complex onset", which elision is canonical, whether a word is "monosyllabic", and whether a prefix is a "true" prefix (*desafortunadamente*, S3). That is shorthand theory, the very thing the README criticizes steno for ([README L7](../README.md#L7)).

**Research doesn't support easy gains.** Word-prediction and abbreviation-expansion studies (e.g. Koester & Levine on word prediction; Shieber & Nelken on vowel-dropping abbreviated input) consistently find that **keystroke savings don't automatically turn into faster text entry**. Checking candidates and recovering from errors eats much of the saving, and vowel-dropped input becomes usable mainly when **language-model context** is added, which this proposal rules out.

**Illustrative break-even model** (generous assumptions):

| Assumption | Value |
| :--- | :--- |
| User types | 1 h/day at 70 WPM |
| Net speed gain *after* proficiency (optimistic, not demonstrated) | +20% |
| Time saved | ≈ 10 min/day |
| Training to reach parity with QWERTY (unknown; steno-like systems take far longer) | 40–80 h |
| **Payback period** | **~8–16 months of daily use** |

If the real gain is 0% or negative (as S1, S7 and first-audit Finding 7 suggest for English), the payback period is **never**.

---

## S9 (MEDIUM): It Clashes With the Text Tools People Already Use

* **Autocomplete in IDEs and browsers:** VS Code, JetBrains, Copilot ghost text, Gmail Smart Compose and URL bars accept suggestions with `Tab`/`Enter`/`Space`, the same keys QwertyChords uses for Carousel and smart spacing. Two systems fighting over the same keys produce unpredictable results.
* **OS autocorrect and Grammarly:** each burst of injected text can be "corrected" again by macOS autocorrect or Grammarly, undoing a correctly chosen Carousel candidate (e.g. changing *cómo* back based on its own context guess).
* **CJK, Vietnamese and other IME users:** a global hook sitting *in front of* an active IME breaks pre-edit composition. Bilingual CJK/Latin users can't run both.
* **Screen readers (NVDA, JAWS, VoiceOver):** synthetic backspace + Unicode bursts are read aloud as deletions and insertions. The caret-following HUD is a non-accessible floating WebView with no ARIA live region in the native OS layer. Accessibility isn't addressed anywhere in the spec.
* **Undo granularity:** many apps record each injected character, or each synthetic backspace, as its own undo step. `Ctrl+Z` after a Carousel swap can leave half-deleted words behind.
* **Mobile:** a large and growing share of text is entered on phones. The proposal has no mobile story, so habits don't carry across devices.

---

## S10 (MEDIUM): Privacy, Licensing, Prior Art and Governance

* **Plaintext text buffer in RAM:** `AppContextBuffer.recentTokens` ([Architecture.md L471](../docs/architecture/Architecture.md#L471)) keeps recent typed words for every app, including messages, health data and credentials typed in non-blocklisted browser fields. "RAM-only" doesn't protect against crash dumps, swap/pagefile, hibernation files or memory-scraping malware. The spec defines no zeroization, buffer cap or redaction.
* **"Zero telemetry" vs. a data-driven ranker:** the whole system depends on frequency ranking and threshold calibration, yet it rules out any opt-in measurement. Nobody will be able to tell whether real users get 70% or 95% Top-1.
* **Corpus licensing is ignored:** common frequency sources come with obligations. For example, `wordfreq` data is **CC BY-SA 4.0** (ShareAlike), and SUBTLEX and other corpora have their own terms. Shipping derived lexicons inside an **Apache-2.0** repo ([LICENSE](../LICENSE)) without a data-licensing policy is a legal risk for redistributors.
* **No prior-art or differentiation analysis:** the README treats steno as the only alternative. It ignores existing tools that already do parts of this on standard keyboards: **ZipChord** (open-source hybrid chording on regular QWERTY with smart spacing), **Plover** (QWERTY steno, deterministic), **Kanata / QMK combos** (firmware or user-space chords), **Espanso / TextExpander / AutoHotkey** (which already cover all of `ChordL2`'s snippet value), **CharaChorder** (hardware chording) and OS predictive text. Without a head-to-head comparison, adopters have no reason to switch.
* **Governance and delivery risk:** one maintainer (bus factor 1), 4 commits, and a spec that was rewritten wholesale in its last commit (~1,085 lines touched) with **no ADRs**, even though `docs/adr/` exists and is named for exactly those decisions. The docs read like marketing (*"Why You'll Love It"*, *"No Productivity Drop"*, *"Zero memorization"*), with claims stated as facts and no supporting evidence. Effort estimate for what's specced (Python compiler + Rust core + WASM + React UI + Tauri + 3 OS hook adapters + 2 lexicons + lessons) is **many person-months** before a single user can test whether it helps.

---

# Part II: How to Solve Each Topic

Each fix maps 1-to-1 to the findings above. The first-audit fixes (impulse-based chord detection, Carousel moved to `Tab`, native IMEs, de-overloaded operators, a Phase 0 gate) still apply. The ones below are **additional**.

## Fix S1: Make Accuracy a Measured, Gated Quantity
1. **Commit the simulator to the repo** as `compiler/src/evaluation/` (start from [collision_sim.py](./simulation/collision_sim.py)) and run it in CI on every rule change. Report Top-1, Top-3, ambiguous-token share and effective KSPC per language and bundle.
2. **Set public acceptance thresholds:** Top-1 ≥ 95% token-weighted with context (the open-loop threshold), effective KSPC ≤ 0.65 *including* Carousel and vowel keystrokes. No feature ships if it lowers either number.
3. **Add a small local context model.** A bigram/trigram reranker (2–10 MB, offline, < 0.1 ms) is the best-documented way to make vowel-dropped input usable. It fixes most `costa/cuesta`, `como/cómo` and `the/that` cases. Keep it local to stay within the privacy promise.
4. **Curate the lexicon:** remove proper names, foreign words and junk tokens (`tahoe`, `saitama`, `machu`) that fill buckets, and add a per-user frequency boost learned on-device.

## Fix S2: Choose One Indexing Model and Regenerate Every Example
1. **Pick one model per language and write it down in an ADR.** Recommended: **"Normalized key = initial + consonant sequence + optional vowel flags."** Then `wk`, `wek` and `week` all normalize to the same key and the vowels act as filters (first audit, Solution 4.3). The README's abjad examples and the profile's full-letter examples become *the same chord*.
2. **Generate all docs examples from the compiler.** Every `chord → word` pair in README/Documentation becomes a golden fixture in `spec/conformance/`, and CI fails if the docs drift from the engine.
3. **Mark curated briefs as briefs.** Keep `th`, `wt`, `wd`, `cd` if they help, but put them in a separate, clearly labeled **"Core Briefs" list (~50 entries)**, and drop the "zero memorization" claim.

## Fix S3: Turn the Laws Into an Executable Specification
1. **Write the laws as code first** (a reference Python function `skeletons(word) -> set[Key]`), with the prose spec derived from it. Ambiguous prose such as "rightmost elidable" becomes a precise algorithm.
2. **Choose one elision direction** and fix the examples. Since the examples naturally drop the *onset* sonorant (`iprt`, `pblm`), the rule should probably be **"leftmost cluster-internal sonorant"**. Let the simulator decide which direction gives fewer collisions.
3. **Define prefix roots morphologically in the lexicon** (an `prefix + root` field per entry, so `des|afortunad|amente`). The user can then type either the true root (`Wafrt…`) or the full skeleton (`dsfrt`). Both stay valid.
4. **Specify capitalization fully:** `Shift` held at release applies to *whatever candidate is committed*, including Carousel picks. Double-`Shift` gives ALL CAPS. Leading `Shift` counts only if held ≥ the chord window before the first letter.

## Fix S4: Resolve Spanish With Context and Remove the `Ñ` Conflict
1. **Handle diacritic pairs with context, not frequency.** Add a dedicated tilde classifier (bigram/POS rules: `¿`/interrogative context → `qué/cómo/dónde`; before an adjective/participle → `está`; before a noun → `esta`). Where confidence is low, emit the **unaccented form plus a one-key accent toggle** (e.g. `'` right after the word adds or removes the stress accent). It's fast, predictable and learnable.
2. **Free `Ñ` for its letter role.** Move the Spanish plural to a non-letter key (the physical `'`/`´` position, or a thumb key), or make plural automatic through `s` like the English profile. Never use a key that is a letter on the target layout as an operator.
3. **Model inflection explicitly:** generate verb paradigms from lemma + tense flags instead of listing 50 forms per verb, and add person/tense operators only where the simulator shows a measurable Top-1 gain.

## Fix S5: Make Operator Binding Layout-Aware
1. **Resolve operators by *role*, not scan code:** at startup, read the active OS layout and pick, for each operator role, the nearest key that produces **punctuation (not a letter)** on that layout. Ship tested presets: US-ANSI, ISO-ES, LATAM, AZERTY, QWERTZ, Dvorak, Colemak.
2. **Validate presets automatically:** a CI check that fails if any operator key produces a letter of the active language profile.
3. **Express ergonomic guidance per layout** (finger maps generated from a layout geometry file) instead of hard-coding US QWERTY.

## Fix S6: Only Activate in Editable Text Fields
1. **Text-field gating is mandatory.** The native IME pivot from the first audit fixes this automatically: TSF, InputMethodKit and IBus/Fcitx5 are only engaged by the OS when an editable text control has focus. Vim normal mode, Figma canvas tools and games never receive chords.
2. **On the web/extension path,** activate only on `input`, `textarea` and `[contenteditable]` elements, and respect `inputmode`/`autocomplete="off"` hints.
3. **Ship a curated default blocklist** (terminals, IDE terminals, known games, remote desktops) plus a **"modal app" mode** that needs an explicit arming key before chords are accepted.

## Fix S7: Make Errors Visible and Recoverable
1. **Show uncommitted chord output as an underlined composition** (IME pre-edit) until it's confirmed by the next word or by punctuation, so the user *sees* which words are still provisional.
2. **Add an "uncertainty marker":** when the top candidate's probability margin is low (as with `esta/está`), underline the word in a distinct color, the way IMEs flag low-confidence conversions.
3. **Replace raw-key fallback with a recoverable state:** a zero-match leaves the keys in composition and opens a one-line HUD offering spelled-out completions. Nothing gets committed to the document.
4. **Add a "review last sentence" key** that cycles through committed low-confidence words, a quick proofreading pass designed for real-word errors.

## Fix S8: Earn the Learning Curve and Prove the ROI
1. **Stage the curriculum:** Level 1 = 50 Core Briefs + `ChordL2` top 20 (immediate gain, small vocabulary); Level 2 = skeleton rule for long words only (≥ 6 letters, where compression is highest); Level 3 = operators. Users can stop at any level and still be ahead of where they started.
2. **Make long words the default target, especially in English.** The data shows short English words gain ~5%. Leave them in QWERTY and focus chords on words ≥ 6 letters, where skeletons save the most keys and collide the least.
3. **Run a small, pre-registered user study** before building native apps: 8–12 participants, 10 sessions each, measuring WPM, corrected error rate and NASA-TLX workload against their own QWERTY baseline. Publish the learning curve and the break-even point.
4. **Rewrite the docs as claims backed by evidence:** replace *"No Productivity Drop"* and *"Zero memorization"* with measured numbers once they exist.

## Fix S9: Coexist With Existing Text Tools
1. **Native IME integration** (first audit) also fixes coexistence: the OS manages composition, undo grouping, screen-reader announcements and candidate windows (accessible by default).
2. **Detect and yield to autocomplete:** when an IDE or browser suggestion popup is visible, pass `Tab`/`Enter` straight through.
3. **Offer a "suggestion-only" mode** where QwertyChords shows candidates but never auto-commits, for users who rely on Grammarly or autocorrect.
4. **Plan a mobile story** (even just a long-term Gboard/AOSP keyboard concept) so the skill isn't desktop-only.

## Fix S10: Harden Privacy, Licensing and Governance
1. **Privacy:** keep only **hashes and lengths** of recent tokens (enough for Undo and Carousel), zero buffers on focus change, cap the ring buffer at the current sentence, and disable the engine on password, OTP and `autocomplete="cc-*"` fields. Offer **opt-in, on-device aggregate metrics** (Top-1 rate, Carousel rate; never text) so quality can be measured.
2. **Licensing:** add a `DATA_LICENSES.md`, keep lexicon builds in a separate artifact with their upstream licenses (CC BY-SA attribution and ShareAlike), or build from permissively licensed corpora.
3. **Prior art:** add a comparison table (ZipChord, Plover, Kanata, Espanso, CharaChorder) to the README covering learning cost, determinism, OS support and speed evidence, and state the **one** thing QwertyChords does uniquely well (likely: *orthographic Spanish chording with automatic accents on a stock laptop*).
4. **Governance:** write the missing ADRs (Space vs. Tab Carousel, scan-code vs. role binding, abjad vs. full-letter, IME vs. hook), freeze spec rewrites behind ADR review, and recruit at least one co-maintainer per language profile.

---

## Recommended Path If the Team Proceeds

```mermaid
flowchart LR
    A["Step 1 (1 week)\nCommit simulator + golden fixtures\nResolve S2/S3 contradictions"]
    B{"Top-1 with bigram context\nEN >= 95%, ES >= 92%?"}
    C["Step 2 (2 weeks)\nSingle-page web prototype\ntext-field gated, layout-aware"]
    D{"User study: net WPM gain\n>= +15% after 10 sessions,\nreal-word error rate < 2%?"}
    E["Step 3\nRust core + native IMEs\n(TSF / IMK / IBus-Fcitx5)"]
    X["Stop or narrow scope:\nlong-words-only add-on\nor Spanish-only accent helper"]

    A --> B
    B -->|"Yes"| C
    B -->|"No"| X
    C --> D
    D -->|"Yes"| E
    D -->|"No"| X
```

> [!NOTE]
> **Simulation caveats:** `wordfreq` includes some names and foreign tokens, and operators, Tier 2 aliases and `ChordL2` were not modeled. Each caveat cuts both ways: a curated lexicon would shrink buckets a little, while Tier 2 aliases and operators would add collisions. The size of the Spanish gap (≈70% against the ~95% needed to type without looking) is far larger than any of these effects.
