# QwertyChords — Formal Reconciliation Review & Unified Architecture Baseline

> **Role:** Principal Systems Architect & Conciliatory Technical Reviewer  
> **Repository:** `AlefoElfo/QwertyChords` (License: Apache-2.0)  
> **Review Scope:** Full synthesis of original specifications, both adversarial critical audits, existing simulation artifacts, and the developer's counter-proposals (`docs/Improvements.md`)  
> **Verification Suite:** Self-contained stdlib-only Python 3.12 scripts in [`docs/reconciliationAudit/tests/`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/)  
> **Metric Integrity Rule:** Every quantitative claim in this report is explicitly tagged as **`[Empirically Measured]`** (with script path and reproduction command) or **`[Modeled / Analytical Estimate]`** (with explicit assumptions).

---

## 1. Executive Summary

### Overall Readiness Verdict: **`Ready After Minor Alignment`**

> [!TIP]
> **Why `Ready After Minor Alignment` (and not a rejection):** Zero lines of production code exist today, meaning **zero migration debt and zero sunk rewrite cost**. Between the original specs and [`docs/Improvements.md`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/Improvements.md), the developer already resolved the heaviest conceptual flaws raised by both audits—including removing `≤ 3`-character words from `CL1`, separating word-boundary/rollover (`P1/P2/P3`) logic from naive scalar timers, introducing a lightweight local N-gram/POS reranker, restoring Spanish `H`/`Ñ`, collapsing the HUD to a single status line, and staging adoption across 14 permanent `level_cap` plateaus. Only **targeted P0 specification alignment** remains before coding the validation-gated MVP.

### How the Reconciled Design Keeps the Core Vision Intact While Closing Every Risk

The developer's core product thesis—***"Start easy, improve as you will"*** on `$0` stock laptop QWERTY keyboards, anchored in **logical orthographic rules**, **musical thumb/chord geometry**, and **zero mandatory specialized hardware**—emerges **stronger and simpler** from this reconciliation:

1. **Cleaner Input Physics Without Losing Zero-Switch Feel:** The reconciled `P1 → P2 → P3` pipeline combines `Space↓` word-boundary gating, `dirty_held_mask` (`DHM`), Dual-Edge impulse timing (`Δt_down`, `shared_hold_ratio`, `Δt_up`), whole-word release coherence, and active-lexicon filtering. In our synthetic IKI-driven simulation (`seed=42`), false-positive rollover misfires drop from **`9.90%–57.65%`** (original `25 ms` rule) to **`0.00%–0.03%`** at `60–120 WPM` across `1000 Hz` and `125 Hz` USB keyboards (`[Modeled / Analytical Estimate]`, [`test_kinematics_rollover.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_kinematics_rollover.py); synthetic timing, gate parameters tuned after a first model run failed — see `B1` disclosure; real-typist validation remains the P1 exit gate).
2. **Spacebar Restored as Pure Delimiter:** Separating `CL2` onto the Virtual 3-Split thumb keys (`SB-L` / `SB-R`) eliminates `Space` buffering lag in normal `QQ` typing. Post-chord `Space` handling is reconciled with an unambiguous opt-in carousel rule (never silently mutating a committed Rank `#1` word in normal flow).
3. **High Blind-Typing Accuracy via the 3-Paradigm Split + `P3` Local LM:** Routing `1–3` letter words out of `CL1` (to `QQ` or thumb-key `SB-L+1`/`SB-R+1`), preserving positional vowel entropy on `4+` content words, and adding a tiny pruned statistical N-gram + POS reranker (`2–15 MB`, `< 0.5 ms` — developer estimates, not yet benchmarked) lifts evaluation-prose Top-1 accuracy from **`78.1% → 95.4%` (EN)** and **`77.7% → 96.6%` (ES)** (`[Empirically Measured]` on bundled prose fixtures, [`test_lexicon_accuracy_and_savings.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py)). **Caveat:** this is an *in-sample mechanism check* — the eval tokens are also in the frequency priors, and the `P3` stage is a set of hand-written context rules standing in for the LM — so it does **not** predict `50k`/held-out accuracy; the `wordfreq` `50k` baseline stays a mandatory CI gate for Phase 1.
4. **Safe, Wayland-Ready Desktop Architecture (Answering the Developer's Open Question on Finding 6):** Rather than global keylogger-style hooks + blind synthetic backspaces + floating caret-chasing WebViews, the unified baseline pairs **one pure-Rust hexagonal domain core** with **Track A (Browser Extension + Web Playground MVP)** and **Track B (Native OS IMEs: Windows TSF, macOS `InputMethodKit`, Linux IBus/Fcitx5 + Tauri Control Center)**. This automatically solves Wayland, caret positioning, password fields, Vim/Figma/game bare-key safety, atomic inline composition, screen readers, and antivirus/EDR trust.
5. **Executable, Layout-Safe Rules & Verified 64-Bit Contract:** Spanish `CH` and `Ñ` are fully restored, `R-Op1–4` shift from fixed US scan codes (`1/6` layouts pass) to **role-based non-dead punctuation presets** (`6/6` layouts free of letter/dead-key conflicts against hand-encoded layout maps, `[Empirically Measured]`; QWERTZ's 4th slot `<` is left-hand), and the single-register `u64` bitmask schema passes **24/24 verified hex vectors** with vowel filtering as a single bitwise AND + compare ([`test_bitmask_contract.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_bitmask_contract.py)).

### Inventory of Source Files Inspected (Ground Truth)

| Requested Source | Actual Path Found | Lines | Status & Discrepancies Noted |
| :--- | :--- | :---: | :--- |
| `README.md` | [`README.md`](file:///home/antigravity/AlefoElfo/QwertyChords/README.md) | 144 | Present. **Stale links on L144:** points to `./docs/specification/Documentation.md` and `./docs/architecture/Architecture.md` instead of `./docs/Documentation.md` and `./docs/Architecture.md`. |
| `Documentation.md` | [`docs/Documentation.md`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/Documentation.md) | 513 | Present (relocated from `docs/specification/` in `HEAD`). |
| `Architecture.md` *(or `Arquitecture.md`)* | [`docs/Architecture.md`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/Architecture.md) | 529 | Present (relocated from `docs/architecture/` in `HEAD`). Spelling variant `Arquitecture.md` checked and **absent**. |
| `qwertychords_critical_audit.md` | [`docs/audit/qwertychords_critical_audit.md`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/audit/qwertychords_critical_audit.md) | 336 | Present (relocated from `audit/`). Internal links still reference pre-move paths (`../docs/specification/...`). |
| `qwertychords_second_critical_audit.md` | [`docs/audit/qwertychords_second_critical_audit.md`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/audit/qwertychords_second_critical_audit.md) | 335 | Present (relocated from `audit/`). Internal links still reference pre-move paths. |
| Audit index | [`docs/audit/README.md`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/audit/README.md) | 34 | Present. Commands still reference `audit/simulation/...` instead of `docs/audit/simulation/...`. |
| `Improvements.md` | [`docs/Improvements.md`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/Improvements.md) | 610 | Present (re-introduced in `docs/`). Contains **3 chronological design layers** (initial audit answers, 3-Paradigm + `P3` redesign, and Virtual 3-Split + 14-Level architecture) plus minor untranslated Spanish editing notes (L583–587) that create a few internal contradictions resolved below. |
| Existing simulations | [`collision_sim.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/audit/simulation/collision_sim.py), [`savings.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/audit/simulation/savings.py), [`collision_results.txt`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/audit/simulation/collision_results.txt) | 119 / 13 / 65 | Present. Cannot be re-run locally because `wordfreq` is not installed in the VM; saved outputs in `collision_results.txt` are used as read-only reference baselines. |
| Repository license | [`LICENSE`](file:///home/antigravity/AlefoElfo/QwertyChords/LICENSE) | 202 | Present (**Apache License 2.0**). |
| Production code & scaffold | *(None)* | 0 | **Zero** Rust, TypeScript, React, or Python compiler source files exist. The 38 empty `.gitkeep` scaffold directories referenced by `Architecture.md` §4 and both audits are no longer present in the working tree. |

---

## 2. Issue-by-Issue Reconciliation Matrix

Stable IDs deduplicate overlapping points across **Audit 1 (`F1–F8`)**, **Audit 2 (`2-S1–2-S10`)**, the **original docs**, and **internal tensions inside `docs/Improvements.md`**.

> **ID legend:** `F#` = Audit 1 findings · `2-S#` = Audit 2 sections · `Imp L#` = line in `docs/Improvements.md` · this report's own IDs: `B#` Blocker, `S#` Critical, `H#` High, `M#` Medium, `LW#` Low (this report's `S1–S4` are **not** Audit 2's `S` numbers).

### Master Summary Table (20 Deduplicated Issues)

| ID | Severity | Sources | Audit Concern vs. Developer Direction (`Improvements.md`) | Resolution | Agreed Architectural Decision | Verification / Acceptance Criterion |
| :---: | :---: | :--- | :--- | :---: | :--- | :--- |
| **`B1`** | **Blocker** | `F1`, `Imp` L44–156 | Scalar `25 ms` overlap collides with `30–80 ms` fast `QQ` rollover and hides ~`100 ms` `KeyDown` lag vs. `P1/P2/P3` + calibration + `2KRO`/`NKRO` profiles. | **Harmonized Hybrid** | Word-boundary `Space↓` + `DHM` + Dual-Edge impulse (`Δt_down`, `shared_hold_ratio ≥ 0.65`, `Δt_up`) + whole-word release coherence + `D5` lexicon gate + IME pre-edit (zero visual lag). | [`test_kinematics_rollover.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_kinematics_rollover.py) (modeled `0.00%–0.03%` `D5` FP with gate parameters tuned after a failed first run; BT `120 WPM` recall caveat; real-typist `< 0.5%` FP gate in P1). |
| **`B2`** | **Blocker** | `F2`, `F1`, `Imp` L157–165, L383–388, L489, L610 | Post-chord `Space` mutates Rank `#1` words; `Improvements.md` internally clashes (`Space`-held `CL2` vs. pure `SB-C` `Space` vs. force `CL2` when off). | **Harmonized Hybrid** | **`SB-C` (`Space`) is strictly pure delimiter in `QQ` and normal flow.** `CL2` lives on `SB-L`/`SB-R` (zero `Space` hold). Carousel uses **non-`Space` explicit cycle/pick**: `L3–L7` = `Tab`/`Shift+Tab` cycle **only while the status bar is unfolded** (exempt from `SB` flush in that state; yields to open IDE/browser autocomplete); `L8+` adds `R-Op1–4` direct `#1–#4` picks. Developer's `Space`-cycle survives as an **opt-in** preference that acts only on an unfolded low-confidence bar, never on high-confidence Rank `#1`. By default `Space` always accepts & inserts space (`LSA`-safe). | Conformance test: `wk → Space` always outputs `"week "`; `wk → Tab → Space` (bar unfolded) outputs `"wake "` at `L3+`; `wk → R-Op2` outputs `"wake"` at `L8+`; `Space` never buffers in `QQ`. |
| **`B3`** | **Blocker** | `2-S1`, `2-S2`, `F7`, `Imp` L317–399, L456–472 | Unigram Top-1 fails (`66.7%–69.6%` ES, `76.9%` EN abjad) and README abjad clashes with full-letter short words vs. 3-Paradigm (`≤ 3` `QQ` / `CL1` `4+` / `P3` N-gram+POS). | **Harmonized Hybrid** | Adopt **3-Paradigm Speed Model** (`1–3` chars out of `CL1`; unified normalized key for `4+` words) + **pruned statistical 3-gram + POS LM** (`2–15 MB`, `< 0.5 ms` — developer estimates, unbenchmarked) + mandatory `wordfreq`/SUBTLEX CI gate. | [`test_lexicon_accuracy_and_savings.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py) (EN `95.4%`, ES `96.6%` on eval prose — **in-sample mechanism check**, rule-based `P3` stand-in; Phase 1 held-out `50k` CI target: `≥ 94%` EN, `≥ 92%` ES). |
| **`B4`** | **Blocker** | `F6`, `2-S6`, `2-S9`, `Imp` L286–289, L430–433 | Wayland impossibility, broken caret tracking, password capture, Vim/Gmail/game bare-key destruction, synthetic backspace corruption, keylogger EDR flags vs. dev asking for guidance. | **Audit 1** | **2-Track Delivery:** Track A = Web Playground + Browser Extension (DOM-field gated + URL blocklist for Gmail/GitHub/Notion); Track B = **Native OS IMEs** (`TSF` / `InputMethodKit` / `IBus-Fcitx5`) + Tauri Control Center. | Editable-field focus check = true by OS design; zero global hooks, zero synthetic backspaces in IME mode, automatic password/Secure Input bypass. |
| **`S1`** | **Critical** | `2-S4.1`, `2-S4.3`, `Imp` L313–316, L415–419 | Spanish diacritic-only minimal pairs (`esta/está`, `que/qué`, `termino/término/terminó`) and ~50 verb forms cannot be split by consonant skeleton alone. | **Harmonized Hybrid** | **3-Channel Resolution:** (1) `P3` bigram/POS + syntactic tilde classifier (`¿`, determiner vs. verb); (2) **Pre-chord `´` acute flag (`Bit 45`)** for manual override; (3) `R-Op3` Past (`-ó/-ado/-ido`) splits 3-way triplets (`termino` / `´+termino` / `termino+R-Op3`) — available from `L8`; at `L1–L7` triplets rely on channels (1)–(2) plus the carousel. | [`test_bitmask_contract.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_bitmask_contract.py) asserts 3 distinct `u64` masks for `termino / término / terminó`; eval prose ES `96.6%` (in-sample mechanism check). |
| **`S2`** | **Critical** | `F3`, `2-S4.2`, `2-S5`, `Imp` L168–178, L420–429, L507–515 | Overloaded operators (`Caps`=7 affixes, `.`=4, `'`=5), non-initial `H` breaks `CH`, `Ñ` letter/operator clash, fixed US scan codes eat `M/Ö/Ä/S` on non-US layouts. | **Harmonized Hybrid** | **Restore Spanish `H` & `Ñ` as pure letters.** Enforce **1 Operator = 1 Morpheme Family** on unified `R-Op1–4` (`Plural`, `Progressive`, `Past`, `Nominalizer`) via **role-based non-dead punctuation presets** per OS layout; protect `,` and `.`. | [`test_ergonomics_qwerty.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_ergonomics_qwerty.py): Legacy scan codes **`1/6` PASS** vs. Role-based presets **`6/6` PASS** (`0` letter/dead conflicts, hand-encoded maps). XKB `de(basic)` read from the OS shows only `3` right-hand candidates (`+ # -`), so QWERTZ's 4th slot (`<`) is left-hand. |
| **`S3`** | **Critical** | `2-S3`, `F3.3`, `Imp` L179–182, L406–414 | Contradictory elision examples (`imprt→iprt` drops leftmost, not rightmost), `tht` impossible under Law 3, `WfrtH` violates Law 1, `Shift` & Top-500 collision gaps. | **Harmonized Hybrid** | **Code-first executable laws** (`spec/conformance/`): canonical Law 4 = **Rightmost Elision** (`imprt→impt`, `prblm→prbl`) with **Top-500 Zipf Guardrail** (compared on the **unordered** `K1`+body key) blocking `tht/wch/wrd` overwrites; morphological `prefix\|root` split for `des\|afortunad\|amente`; explicit `Shift` matrix. | [`test_lexicon_accuracy_and_savings.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py): **`16` PASS / `0` FAIL / `2` SPEC** (not executable yet: `educación`, `desafortunadamente`) — `thought→thg`, `world→wrd` blocked by `word`, `wld→would`, `watch` alias `wch` blocked by `which`. |
| **`S4`** | **Critical** | `F4`, `Imp` L191–202 | Fabricated hex bitmasks (`0x1808` missing `n`), ambiguous `A–Z`/vowel split, unordered vowels lose `costa/casto`, unanchored fallback misfires on `read/dear`. | **Harmonized Hybrid** | **Single-register `u64` schema** (`K1` in Bits `0–7`, Body `8–34`, Nuclear V `35–39`, Terminal V `40–44`, Diacritic/Case `45–47`, Ops/Thumbs `48–63`). **Deprecate global unanchored fallback**; apply `< 12 ms` simultaneous jitter union ranked by `P3`. Accept the unordered body's measured accuracy cost (`collision_results.txt`: EN `50k` ordered `88.4%` → unordered `84.9%`; ES `50k` `69.6%` → `66.7%`) in exchange for order-free chording (developer choice, `Imp` L199). | [`test_bitmask_contract.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_bitmask_contract.py): **24/24 vectors PASS**, `bat == bta` (encoder-level; `≤ 3`-letter words route to `QQ`), `costa != casto`, single bitwise AND + compare filter. |
| **`H1`** | **High** | `F5`, `Imp` L207–285 | Rigid QWERTY ergonomics causes left-hand congestion; `azúcar→zur` breaks Law 1; `QC-4` hand-load claim needed verification. | **Harmonized Hybrid** | Keep **Stock QWERTY default** + **Taubman Free-Thumb (`L1/R1`) + Cross-Hand Center (`T,G,B,Y,H,N`)** compiler scorer. Enforce **Law-1-preserving pruning** (`azcr→acr/aur`, never `zur`). Ship `QC-4` (`E↔K, R↔J`) as opt-in T2 preset with honest `QQ` overshoot disclosure. | [`test_ergonomics_qwerty.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_ergonomics_qwerty.py): `≤ 3k` ES conflicts `32.7%→6.1%` (Stock), `3.4%` (`QC-4`) under the script's own Free-Thumb rule model (not a biomechanical measurement); `QC-4` `CL1` `53.8/46.2%` vs `QQ` `41.7/58.3%`. |
| **`H2`** | **High** | `F1`, `2-S5`, `2-S6`, `Imp` L477–506 | Virtual 3-Split (`Left Alt / Space / Right Alt`) conflicts with macOS `Cmd` shortcuts (`Cmd+C/V/Z/Q`) and international `AltGr` (`@`, `€`, `\`, `~`). | **Harmonized Hybrid** | Per-OS bindings: **Win/Linux** `Left Alt` (`VK_NONAME` mask) / `Space` / `Right Alt`; **macOS** `Left Option` / `Space` / `Right Cmd` (leaves `Left Cmd` 100% OS-native!). On **AltGr layouts** (ES, LATAM, DE, FR), `SB-R` defaults to a user-selectable alternate key (e.g., `Right Ctrl`/`Menu`); users who keep `AltGr` get an `SB-R+1` set that excludes `Q` and `E` (ES `el/en/es` go to `QQ`/`SB-L`) plus per-letter pass-through toggles. `AltGr+number/punct` always native. | [`test_ergonomics_qwerty.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_ergonomics_qwerty.py): `0/24` top EN/ES 2-char words contain `q`; ES has `3/24` `e`-initial (`el, en, es`); Linux XKB: `26/26` letter keys carry a level-3 symbol on `es/latam/de/fr` (incl. `q→@`, `e→€`), `0/26` on `us`. |
| **`H3`** | **High** | `2-S7`, `Imp` L435–442 | Real-word errors evade spellcheck; zero-match fallback inserts garbage (`Wfrt;`); no guided recovery. | **Harmonized Hybrid** | Keep uncommitted chords underlined in **IME pre-edit** with low-confidence margin styling (wavy/amber underline). **Never inject raw consonant garbage on zero-match:** leave in pre-edit "Waiting Mode" (dev idea!) for editing/vowel-refinement; support `Ctrl+Z` / `Ctrl+Shift+Z` undo/redo. | Unit/FSM test: zero-match chord keeps keys in pre-edit, commits nothing until user accepts, refines, or presses `Esc`. |
| **`H4`** | **High** | `2-S8`, `F7`, `Imp` L290–295, L298–312, L443–453, L523–580 | "Zero memorization" claim & uncalibrated WPM curve overpromise vs. developer's 2 learning curves, 14-level `level_cap` progression, and citation request. | **Harmonized Hybrid** | Retire *"zero memorization"* / *"no productivity drop"* slogans; adopt ***"Start easy, improve as you will."*** Keep 14-level `level_cap` plateaus, publish **modeled Amdahl + stroke-cycle ranges**, and add formal bibliography (Koester & Levine; Shieber & Nelken). | [`test_lexicon_accuracy_and_savings.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py) Exp A measures bucket shares; WPM ranges are modeled from **assumed** speedup factors; P0 docs include bibliography & honest caveats. |
| **`H5`** | **High** | `F8`, `2-S10.4`, `Imp` L294 | Building 4 runtimes (Python + Rust + React + Tauri + 3 OS adapters) before validating accuracy and timing invites months of rework. | **Audit 1** | **Validation-Gated Delivery:** Phase 0 (`compiler/` `wordfreq`/SUBTLEX + bigram simulation) → Phase 1 (`packages/engine` Rust/WASM + Web/Extension MVP, Levels 1–7) → Phase 2 (Native OS IMEs + Tauri Control Center) → Phase 3 (Act II Levels 8–14). | Each phase gated by quantitative exit criteria (`Top-1 ≥ 92%–94%` on `50k` CI prose; `< 0.5%` real-typist `QQ` FP in Web Playground). |
| **`H6`** | **High** | `Imp` L596–605 | Developer asks whether to put all timing constants & glossary in one Rust file vs. multiple files, and whether `JSONL` works fast for storage. | **Harmonized Hybrid** | **Codegen Single Source of Truth:** `spec/schemas/parameters.toml` (canonical values, glossary, `user_visible`, `display_name`, min/max bounds) generates `packages/engine/src/registry.rs`, TS types, and docs tables. **Hybrid storage:** `TOML` (config), `JSONL` (custom packs, conformance fixtures, exports), **`fst` + packed binary trie** (runtime lexicons/LMs). | CI check ensures `parameters.toml` and generated `registry.rs`/docs never drift; runtime lookup remains `< 0.5 ms` with zero JSONL startup parse lag. |
| **`M1`** | Medium | `2-S10.1`, `2-S10.2`, `Imp` L139–148 | Plaintext `recentTokens` in RAM risks crash-dump/swap exposure; "zero telemetry" blocks calibration quality visibility. | **Harmonized Hybrid** | Store **hashed word IDs + lengths** (no plaintext strings outside active pre-edit), bounded to current sentence (~6 tokens), `ZeroizeOnDrop`, mandatory auto-flush on `HWND`/click/nav/password. Add strictly **opt-in local-only stats** (Top-1 %, FP %, never text). | Security review checklist: zero plaintext persisted; `zeroize` called on focus/password change; `P1` ignores injected events (`LLKHF_INJECTED` etc.). |
| **`M2`** | Medium | `2-S10.3`, `Imp` L119–122 | `Apache-2.0` repo vs. `CC BY-SA 4.0` (`wordfreq`) / OpenSubtitles / SymSpell licensing exposure. | **Harmonized Hybrid** | Create **`DATA_LICENSES.md`**. Separate Apache-2.0 engine code from compiled data bundles; prefer MIT/permissive sources (e.g., SymSpell MIT for EN bigrams) or ship ShareAlike corpora as separate attributed artifacts. | `DATA_LICENSES.md` committed in P0 with explicit provenance, license, and ShareAlike separation per bundle. |
| **`M3`** | Medium | `2-S9` | Clashes with IDE/browser autocomplete (`Tab`/`Enter`), Grammarly/autocorrect, CJK IMEs, screen readers, and per-char undo stacks. | **Audit 2** | Native IME architecture fixes screen readers, CJK coexistence, and atomic undo grouping automatically. Detect/yield `Tab`/`Enter` when autocomplete popup is open; provide "Suggestion-Only" compatibility mode for Grammarly users. | Manual test matrix across VS Code Copilot, Gmail Smart Compose, NVDA/VoiceOver, and macOS autocorrect. |
| **`M4`** | Medium | `F3.4`, `Imp` L187 | Bilingual `en`/`es` users inside one app (`chrome.exe`, `slack.exe`) break per-app locale switching. | **Developer** | **MVP:** Bind active `QC` profile to **OS keyboard input language / layout toggle** (`Win+Space` / `Ctrl+Space`). **Post-MVP (P2):** Optional blended `en+es` language-scoring layer with user-editable bilingual profiles. | Profile tracks OS IME/layout switch cleanly in `< 50 ms` without manual settings changes. |
| **`LW1`** | Low | `Imp` L37 | Auto-fetching `README.md` from GitHub in the desktop UI violates the "zero network calls" privacy guarantee. | **Harmonized Hybrid** | **Bundle `README.md` offline at build time.** Add an explicit, user-triggered *"Check for Docs Update"* button in `Preferences` so background traffic stays **zero**. | Network capture on startup shows `0` outbound packets. |
| **`LW2`** | Low | Repo hygiene, `2-S10.4` | Broken relative links (`README.md` L144, `docs/audit/*.md`), missing `docs/adr/`, stray editing notes (`Imp` L583–587), bus factor 1. | **Audit 2** | Fix all relative Markdown links, clean `Improvements.md` editing notes into archival status once merged, author **ADRs `001–005`**, and add a concise prior-art positioning note (referencing ZipChord/Plover/Espanso briefly so evaluators understand QwertyChords' niche: `$0` stock-laptop orthographic ES/EN chording). | Link-checker CI passes; 5 ADRs committed under `docs/adr/`. |

---

### Detailed Reconciliation Notes — Blocker, Critical & High Items

#### `B1` — Input Rollover (`FF`), Hidden `KeyDown` Lag & Polling Noise (`Blocker`)
* **Tension:** Audit 1 proved that a single scalar `overlapThresholdMs = 25 ms` triggers constantly during normal `30–80 ms` alternating-hand typing (`th`, `in`, `er`, `de`, `la`) and forces suppressing `KeyDown` until `KeyUp` (~`85–108 ms` dwell lag). `Improvements.md` introduced an excellent 3-phase `P1/P2/P3` architecture with `Space↓` boundaries, `DHM`, personal `P25/P50/P90` calibration, and hardware Hz presets (`Standard` BT, `Fast` USB, `Ultra-Fast` 1000 Hz), yet retained a vague `55–60 ms` threshold suggestion on L48.
* **Reconciled Resolution (`Harmonized Hybrid`):** Drop any global scalar overlap threshold. Gate `CL1` strictly through **`P1` (`Space↓` + `DHM` word-start hygiene) → `P2` (Dual-Edge impulse: `Δt_down ≤ onset_cap`, `shared_hold_ratio ≥ 0.65`, `Δt_up ≤ 36 ms + 0.5·poll_ms`, plus Whole-Word Release Coherence rejecting any stroke where `K3↓` arrives after `K1↑`) → `P3` (active `4+` lexicon membership + `IW` rollback)**. Inside Native IME / Browser pre-edit mode, echo `K1`/`K2` immediately into the underlined composition string for **`0 ms` perceived `KeyDown` lag**.
* **Verification Evidence — `[Modeled / Analytical Estimate]`** (`python3 docs/reconciliationAudit/tests/test_kinematics_rollover.py`, `seed=42`, IKI-driven `4,000` `QQ` words + `2,000` chords/profile, `18%` active `4+` bigram density):

| Profile | Polling Regime | Onset Cap | `D1` (Orig `25 ms`) | `D3` (Gate + `55 ms`) | `D4` (`P1+P2`) | `D5` (`+Lex`) | `D4/D5` Chord Recall |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `60 WPM` | `1000 Hz` | `28.0 ms` | `9.90%` | `0.22%` | **`0.00%`** | **`0.00%`** | `100.00%` |
| `60 WPM` | `~67 Hz` (BT) | `35.5 ms` | — | — | **`0.00%`** | **`0.00%`** | `99.90%` |
| `90 WPM` | `1000 Hz` | `25.0 ms` | `38.65%` | `1.95%` | **`0.00%`** | **`0.00%`** | `100.00%` |
| `90 WPM` | `125 Hz` (USB) | `29.0 ms` | — | — | **`0.00%`** | **`0.00%`** | `100.00%` |
| `90 WPM` | `~67 Hz` (BT) | `32.5 ms` | — | — | **`0.07%`** | **`0.00%`** | `99.90%` |
| `120 WPM` | `1000 Hz` | `22.0 ms` | `57.65%` | `3.23%` | **`0.10%`** | **`0.00%`** | `100.00%` |
| `120 WPM` | `125 Hz` (USB) | `26.0 ms` | — | — | **`0.20%`** | **`0.03%`** | `100.00%` |
| `120 WPM` | `~67 Hz` (BT) | `29.5 ms` | — | — | **`0.18%`** | **`0.03%`** | **`74.25%`** *(see §4.10)* |

> [!WARNING]
> **Key Empirical Catch on High-Speed Bluetooth:** At `120 WPM` on `~67 Hz` (`15 ms` poll) Bluetooth keyboards, tightening `OnsetCap` to `29.5 ms` keeps false positives at `0.03%` but **drops chord recall to `74.25%`** due to `15 ms` quantization bins splitting `0–20 ms` onset spreads. Fast Bluetooth typists (`> 110 WPM`) must either widen `OnsetCap` under the BT profile (relying on `D5` lexicon + `P3` `IW` rollback) or use a wired/2.4 GHz keyboard (`125–1000 Hz`) for Act II `T2` precision.

* **Model Disclosure (read before citing these numbers):** The first version of this simulation (onset caps `38/34/30 ms`, `shared_hold_ratio ≥ 0.60`, plus a generator clamp artifact) produced `D4` FP of `0.20% / 3.50% / 12.95%` at `60 / 90 / 120 WPM @ 1000 Hz`, failing the `1%` re-plan trigger. The model was then rewritten (IKI-driven timing, caps `28/25/22 ms + 0.5·poll`, ratio `≥ 0.65`, release spread `≤ 36 ms`, whole-word coherence), which yields the table above. Results therefore depend on those tuned parameters and on synthetic dwell/IKI distributions, not on recorded keystrokes. The `D5` lexicon filter assumes a random `18%` active-bigram density (not measured from a lexicon). Read the table as **evidence that the gate design is plausible**, not as a measured FP rate; the P1 real-typist trial (`< 0.5%` FP) is the deciding test.

#### `B2` — Spacebar Carousel Trap & Internal `CL2` Trigger Contradiction (`Blocker`)
* **Tension:** Audit 1 exposed the deadlock of tapping `Space` after a Rank `#1` word and having it swap to Rank `#2`. Meanwhile, `docs/Improvements.md` contradicts itself across three edits: (a) L384 keeps `Space` nested-hold for direct `QC2`; (b) L489 moves `CL2` to `SB-L`/`SB-R` specifically so `SB-C` (`Space`) stays pure with zero Leading `FF`; and (c) L610 asks to *"Force QC activation with Spacebar for ChordL2, even if it's deactivated."*
* **Reconciled Resolution (`Harmonized Hybrid`):** Make **L489 the single authoritative rule**. **`SB-C` (`Space`) is ALWAYS a pure zero-lag word delimiter.** By default, after any `CL1` chord, pressing `Space` **always commits the active word and inserts a space** (never overwriting `week` with `wake`). When the collapsed 1-line status bar unfolds on a residual low-confidence ambiguous bucket (`~3–5%` of words — developer estimate, unbenchmarked), candidate picking respects `level_cap`: at **`L3–L7`** (before `R-Op` keys unlock), **`Tab` / `Shift+Tab`** cycles candidates **only while the status bar is unfolded** (exempt from `SB` auto-flush in that state, and yielding whenever an IDE/browser autocomplete popup is open); from **`L8+`**, **`R-Op1–4`** add one-tap `#1–#4` direct picks. As a bridge to the developer's muscle-memory design, **`Space`-cycle survives as an opt-in preference** that acts *only* while the status bar is unfolded on a low-confidence tie—never on a high-confidence Rank `#1` commit. *Global OFF truly means `0` interception on `Space`*; optional "Always-On Snippets" remain accessible strictly via `SB-L + 3 keys` (not `Space`). *(Auto-space uses `needs_leading_space` / `LSA` snap so closing punctuation never double-spaces.)*

#### `B3` — Unigram Collision Rate, Dual Indexing Models & 3-Paradigm + `P3` LM (`Blocker`)
* **Tension:** Existing baseline measurements in [`docs/audit/simulation/collision_results.txt`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/audit/simulation/collision_results.txt) (`[Empirically Measured]` via `wordfreq`, `50k` words) showed severe unigram collisions: **`66.7%–69.6%` ES** (`83.5%` w/ 1st vowel) and **`76.9%` EN pure abjad** (`88.4%` canonical ordered). `README.md` taught pure abjad while `Documentation.md` taught full-letter `3–4` letter words (`S2`).
* **Reconciled Resolution (`Harmonized Hybrid`):** Adopt the developer's **3-Paradigm Speed Model** (`1–3` letters out of `CL1`; `4+` content words in `CL1` using **one unified normalized key** `k1 + consonants + optional vowel flags`) plus a **pruned statistical 3-gram + POS language model (`P3`; `2–15 MB` RAM, `< 0.5 ms` CPU — developer target budgets, unbenchmarked)** reading the last `~5–6` tokens from `SB`.
* **Verification Evidence — `[Empirically Measured]`** (`python3 docs/reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py`, in-sample mechanism fixture check):

| Configuration | English Eval Prose (`848` tok / `76,827` EN dict) | EN `4+` Only (`520` tok) | Spanish Eval Prose (`672` tok / `460` curated ES dict) | ES `4+` Only (`415` tok) | Nearest `wordfreq` `50k` Config (not identical, `collision_results.txt`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `1_raw_abjad` (all words) | `78.1%` (`662/848`) | — | `77.7%` (`522/672`) | — | EN `76.9%` / ES `68.8%` |
| `2_qq3_unigram` (`≤ 3` `QQ` + `4+` skel) | `88.6%` (`751/848`) | `81.3%` | `87.9%` (`591/672`) | `80.5%` | EN `88.4%` / ES `69.6%` (canon.) |
| `3_plus_vowel` (`+` positional vowel) | `95.0%` (`806/848`) | `91.9%` | `94.6%` (`636/672`) | `91.3%` | EN `92.4%` / ES `83.5%` (+1st V) |
| **`4_plus_p3_ctx` (`+ P3` bigram/POS/tilde)** | **`95.4%` (`809/848`)** | **`92.5%`** | **`96.6%` (`649/672`)** | **`94.5%`** | *(Unmeasured on `50k` — Phase 0 gate)* |

> [!NOTE]
> **Data Caveat (In-Sample Mechanism Check):** This local evaluation is **in-sample**: the eval-prose tokens themselves are injected into the frequency priors (`EN +15`, `ES +5`), EN baseline priors come from the repository's technical Markdown docs rather than general prose, the local ES lexicon contains `460` curated words (far smaller than the `50,000`-word `wordfreq` Spanish benchmark where `97.0%` of tokens sit in ambiguous buckets), and Stage 4 (`4_plus_p3_ctx`) uses hand-written context rules tailored to these fixtures rather than a trained statistical LM. Therefore, `95.4%` EN / `96.6%` ES (`92.5%` / `94.5%` on `4+` only) prove that **the disambiguation pipeline and vowel/tilde features separate target collision pairs**, **not** that the `50k` held-out accuracy target is already met. Re-running on held-out prose with `wordfreq`/SUBTLEX (`50k`) + a trained pruned 3-gram/POS LM (`EN` SymSpell MIT + `ES` Wikipedia/OpenSubtitles) is **mandatory P1 Gate 0**.

#### `B4` — Desktop Platform, Wayland, Password, Modal-App & Backspace Safety (`Blocker`)
* **Tension:** The developer candidly wrote *"Honestly, don't know how to solve this, guide me here"* ([`Improvements.md` L288](file:///home/antigravity/AlefoElfo/QwertyChords/docs/Improvements.md#L288)) and asked for per-webpage exclusions so Google Docs works while Vim/web shortcuts stay untouched ([L433](file:///home/antigravity/AlefoElfo/QwertyChords/docs/Improvements.md#L433)). Global hooks (`WH_KEYBOARD_LL` / `CGEventTap` / `evdev`) cannot place caret popups on Wayland, miss `chrome.exe` passwords/web-apps, risk antivirus/EDR quarantine, and corrupt documents with blind synthetic backspaces.
* **Reconciled Resolution (`Audit 1` — Two-Track Platform Architecture, incorporating Audit 2 safety gates):**
  * **Track A (MVP — Fast Launch, Zero Permissions):** Pure-Rust core compiled to **WASM** inside (1) the **Web Playground** and (2) a **Chromium/Firefox Browser Extension** using Manifest V3 content scripts. Activates **only** inside `<input type="text">`, `<textarea>`, and `[contenteditable="true"]` (never `<input type="password">`, `autocomplete="one-time-code"`, or `cc-*`). Supports the developer's **per-URL/domain allowlist & blocklist** natively (exclude `mail.google.com`, `github.com`, `x.com`, `youtube.com`). *(Caveat on `docs.google.com`: Google Docs uses a custom canvas + hidden iframe input target rather than standard `[contenteditable]`, so Track A requires a dedicated Docs iframe/clipboard adapter or defers full Google Docs support to Track B Native OS IMEs — see §4 Risk #11.)*
  * **Track B (Full Desktop — Native OS IME + Tauri Control Center):** Keep **Tauri 2.0** strictly for the **pastel music-inspired Settings, Onboarding, Playground & Visualization Control Center** (5-tab sidebar from `Improvements.md` L38–40), and wrap `packages/engine` inside each OS's official Input Method API:

| OS Platform | Official IME Wrapper | Wins Delivered Automatically |
| :--- | :--- | :--- |
| **Windows 10/11** | **Text Services Framework (`TSF`)** | Native caret tracking across Chrome/VS Code/Office/Terminals, atomic inline composition (zero synthetic backspaces), UAC/elevated app safety, **zero keylogger/antivirus/EDR flags**. |
| **macOS** | **`InputMethodKit` (`IMKInputController`)** | Native caret-following candidate window, inline pre-edit, automatic `Secure Input` password bypass, zero Accessibility/Input Monitoring popups. |
| **Linux (Wayland & X11)** | **IBus** *(or **Fcitx5**)* engine | Native Wayland compatibility, compositor-placed caret popup, zero root privileges, works across Electron/GTK/Qt/terminals. |

  * **Modal Editor Protection (Vim / Helix / evil-mode):** OS IMEs still consider terminal/editor buffers editable, so pair IME gating with (a) a default process exclusion list (terminals, game executables) and (b) an optional **"Modal Editor Safe Mode"** where pressing `Esc` auto-pauses `QC` until an insert-mode trigger (`i`, `a`, `o`) or `QC` toggle re-arms it.

#### `S1` — Spanish Diacritic-Only Minimal Pairs & Verb Inflections (`Critical`)
* **Tension:** Over 20 top-frequency Spanish pairs (`esta/está`, `que/qué`, `como/cómo`, `el/él`, `de/dé`, `mas/más`, `solo/sólo`, `aun/aún`) and dozens of 3-way triplets (`termino/término/terminó`, `publico/público/publicó`) share identical consonants and vowels.
* **Reconciled Resolution (`Harmonized Hybrid`):** Combine **3 orthogonal, predictable channels** inside the `u64` contract and `P3`:
  1. **`P3` Syntactic Tilde Classifier:** Context resolves standard syntactic cues automatically (e.g., leading `¿` → `qué/cómo/dónde`; determiner `el` + noun vs. pronoun `él` + verb; preposition `para/de` + `mí`; `no` + `sé`; exact corpus coverage to be benchmarked in Phase 0 Gate 0).
  2. **Pre-Chord Dead-Key Acute Flag (`Bit 45`, Developer's Idea from L315/L417):** Pressing `´` immediately *before* a chord sets `FLAG_ACUTE` (`Bit 45`), deterministically forcing the accented/esdrújula variant (`´ + trmn → término`). Sequential `´ + vowel` remains untouched for native `QQ`.
  3. **Unified Past Operator (`R-Op3`, `Bit 50`, Act II `L8+`):** Disambiguates preterite `-ó` / participle `-ado/-ido` (`trmn + R-Op3 → terminó`) from Level 8 onward; at Act I `L1–L7`, triplets rely on channels (1)–(2) plus the unfolded carousel. All 3 forms map to unique `u64` keys (verified in `test_bitmask_contract.py`).

#### `S2` — Morphological Operator Overloading, Spanish `CH`/`Ñ` & Non-US Layouts (`Critical`)
* **Tension:** Packing 4–7 affixes per key destroyed precision (`Caps+do` = `don't`/`undo`/`redo`), non-initial `H` destroyed every Spanish `ch` word (`mucho`, `noche`), `Ñ` collided with plural, and fixed US scan codes broke `ISO-ES`, `LATAM`, `AZERTY`, `QWERTZ`, and `Dvorak`.
* **Reconciled Resolution (`Harmonized Hybrid`):**
  * **Restore `H` and `Ñ` as pure graphemes** (0 operator bits set — verified on live `4+` `CL1` keys `mch`, `nch`, `nñ` [`niño`] and encoder-level `añ` [`año`, `≤ 3` → `QQ`]).
  * **One Operator Slot = One Morpheme Family** across unified `R-Op1–4` (`Bit 48`: Plural `-s/-es`; `Bit 49`: Progressive `-ing/-ando/-iendo`; `Bit 50`: Past `-ed/-ó/-ado/-ido`; `Bit 51`: Nominalizer `-tion/-ment/-ción`). Bound prefixes (`des-`, `in-`, `un-`, `re-`, `pre-`) live exclusively on `SB-R + 2` (Act II L9), eliminating `Caps Lock` overloading! (Adverbial `-ly/-mente` remains natural orthographic ending in `CL1` or optional 5th user-bound key.)
  * **Protect `,` and `.`** as pure auto-commit punctuation with `LSA` auto-space snap.
  * **Role-Based Non-Dead Punctuation Presets:** Verified **`[Empirically Measured]`** against hand-encoded layout maps + OS XKB files in [`test_ergonomics_qwerty.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_ergonomics_qwerty.py):
    * Legacy fixed US scan codes (`Semicolon, Quote, Comma, Period`): **`1/6` PASS** (fails `ISO-ES`, `LATAM`, `AZERTY`, `QWERTZ`, `Dvorak`).
    * Reconciled role-based presets (`R-Op1..4`): **`6/6` PASS** (`0` letter, dead-key, or `,`/`.` collisions): `US-ANSI [; ' [ ]]`, `ISO-ES [+ - ' ¡]`, `LATAM [+ { } -]`, `AZERTY [) = $ *]`, `QWERTZ [+ # - <]`, `Dvorak [- = / \]`. *(Hardware caveat measured from Linux XKB `de(basic)`: German `QWERTZ` has only **`3`** right-hand unshifted non-letter/non-dead/non-`,.` keys [`+`, `#`, `-`], so its 4th slot `<` sits on the **left-hand** ISO `<LSGT>` key unless rebound by the user.)*

#### `S3` — Executable Laws, Elision Direction, Top-500 Guardrail & Capitalization (`Critical`)
* **Tension:** Examples contradicted Rightmost Elision (`imprt→iprt`), `tht` was impossible under Law 3 dedup, `WfrtH` skipped root `a`, and `Shift` rules had gaps.
* **Reconciled Resolution (`Harmonized Hybrid`):** Write the 5 laws as **pure reference code first** (`compiler/src/pipeline/laws.py`), generating all docs examples and `spec/conformance/*.jsonl` fixtures directly in CI:
  * **Canonical Law 4 = Rightmost Elision** (`imprt→impt`, `prblm→prbl`, `trbj→tbj` — **`16` PASS / `0` FAIL / `2` SPEC** in [`test_lexicon_accuracy_and_savings.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py); `educación` and `desafortunadamente` are marked `SPEC` pending the morphological splitter). Optional clutter/leftmost aliases remain low-priority Tier 2 keys *only* when allowed by the **Top-500 Zipf Guardrail**, which compares on the **unordered `u64` key `(K1, body_set)`**: rightmost elision of `world` (`wrld`) yields **`wrd`**, colliding with Top-500 **`word` (`wrd`)** and therefore blocked (while `wld` stays owned by Top-500 **`would`**); clutter-reduced `wch` for `watch` (`wtch`) has unordered key `('w', {c, h})`, colliding with Top-500 **`which` (`whc`)** and therefore blocked; and `thought` deduplicates under Law 3 to **`thg`**, proving `tht` is impossible.
  * **Morphological Prefix Boundary (`prefix | root`):** `desafortunadamente` decomposes to `des | afortunad | amente`, so `K1` of the root is **`a`** (`SB-R+2(des) + afrtn`), never `f`.
  * **Complete Capitalization Matrix:** `Shift` held at chord release capitalizes **whichever candidate is committed** (Rank `#1` or Carousel pick); double-tap `Shift` = `ALL CAPS`; `Shift + K1` held *before* onset only triggers `CL1` if `K1` + `K2` satisfy `P2` impulse timing (otherwise standard capitalized `QQ`).

#### `S4` — Single-Register 64-Bit (`u64`) Schema & Simultaneous Anagram Jitter (`Critical`)
* **Tension:** Old JSON examples contained fabricated hex values (`0x00001808` lacked `n`), split vowels ambiguously, and fell back to unanchored lookups that broke `read`/`dear`.
* **Reconciled Resolution (`Harmonized Hybrid`):** Adopt the non-overlapping single-register `u64` layout verified in [`test_bitmask_contract.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_bitmask_contract.py) (**24/24 vectors PASS**, vowel filtering via a single bitwise AND + compare; complete specification in §3.3). **Explicit Unordered-Body Trade-Off (`[Empirically Measured]`, [`collision_results.txt`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/audit/simulation/collision_results.txt)):** Using an unordered 27-bit body set (`Pure Chord`) instead of an ordered consonant tuple costs **`3.5` pp unigram Top-1 on EN `50k`** (`88.4% → 84.9%`; EN `10k`: `91.1% → 88.3%`) and **`2.9` pp on ES `50k`** (`69.6% → 66.7%`; ES `10k`: `73.0% → 70.7%`). The developer explicitly chose order-free body keys (`Improvements.md` L199) for simultaneous chord ergonomics, making positional vowel bits (`Bits 35–44`) and `P3` context essential to recover that margin. **Deprecate blind unanchored fallback:** when `|t(K1) - t(K2)| < 12 ms` (true simultaneous matrix jitter on anagrams like `rd`/`dr`), union both `(K1, mask)` and `(K2, mask)` candidate sets and rank via `P3` context; when `Δt ≥ 12 ms`, strictly honor `K1`. *(Note: `bt`, `bat`, `bta`, and `añ` are encoder-level vectors only; `≤ 3`-letter words route to `QQ` under the 3-Paradigm rule.)*

#### `H1` — Stock QWERTY Congestion, Free Thumbs, Law-1 Pruning & `QC-4` (`High`)
* **Tension:** Audit 1 critiqued "Taubman piano" rhetoric on a staggered QWERTY grid; `Improvements.md` contributed a genuinely strong Free-Thumb (`L1/R1`) + Cross-Hand Center (`T,G,B,Y,H,N`) biomechanical model and opt-in `QC-4` (`E↔K, R↔J`), but its `azúcar → zur` pruning broke Law 1 and its `~54/46` hand-balance / `~3–5%` conflict claims needed checking.
* **Reconciled Resolution (`Harmonized Hybrid`):** Keep **Stock QWERTY** as the sole default, adopt the **Taubman Free-Thumb (`L1/R1`) + Cross-Hand Center (`T,G,B,Y,H,N`)** compiler scorer with **Law-1-preserving pruning**, and expose `QC-4` (`E↔K, R↔J`) as an opt-in Act II (`L13`) chord-optimized preset with transparent `QQ` hand-load disclosure.
* **Verification Evidence — `[Empirically Measured]`** (`python3 docs/reconciliationAudit/tests/test_ergonomics_qwerty.py`, unweighted `156` EN / `147` ES `4+` word lists; conflict rates reflect the script's own rule-based posture scorer `score_taubman_free_thumb`, not physical biomechanical/EMG human measurements):

| Lang | Layout | Full-Word `QQ` (L/R) | `CL1` Skeleton (L/R) | `≤ 3k` Strict `QQ` → Free-Thumb | `≤ 4k` Strict `QQ` → Free-Thumb |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **EN** | Stock QWERTY | `61.8% / 38.2%` | `64.1% / 35.9%` | `37.8%` → **`10.9%`** | `47.4%` → **`17.3%`** |
| **EN** | `QC-4` (`E↔K, R↔J`) | **`41.7% / 58.3%`** | **`53.8% / 46.2%`** | `35.9%` → **`5.1%`** | `46.2%` → **`13.5%`** |
| **ES** | Stock QWERTY | `59.8% / 40.2%` | `67.2% / 32.8%` | `32.7%` → **`6.1%`** | `42.2%` → **`12.2%`** |
| **ES** | `QC-4` (`E↔K, R↔J`) | **`42.7% / 57.3%`** | **`53.3% / 46.7%`** | `27.9%` → **`3.4%`** | `37.4%` → **`8.2%`** |

* **Key Reconciled Findings:**
  1. The developer's `~54/46` `QC-4` balance is **confirmed for consonant-skeleton `CL1` chords** (`53.8/46.2%` EN, `53.3/46.7%` ES), **but `QC-4` flips full-word `QQ` typing to right-heavy (`41.7/58.3%` EN, `42.7/57.3%` ES)** because `E` alone carries high prose frequency! Therefore, **Stock QWERTY remains the sole default**, and `QC-4` is accurately labeled an opt-in Act II (`L13`) **chord-optimized** preset.
  2. Under the rule scorer, the `~3–5%` conflict floor holds **specifically on `≤ 3`-key chords** (`6.1%` ES Stock, `3.4%` ES `QC-4`, `5.1%` EN `QC-4`), **not** `4`-key chords (`12.2%–17.3%` Stock). Keep `CL1` centered on **`2–3`-key chords** (`P3` resolving extra ties).
  3. **Law-1-Preserving Pruning:** In `azúcar`, `azcr` triggers hard conflict (`+100`, far-left pinky vertical `A+Z`) and `zur` breaks Law 1 (`K1 ≠ 'a'`). The reconciled compiler locks `K1` and emits **`aur`** (penalty `0`, cross-hand balanced) or **`acr`** (penalty `20`, Law-1 safe).

#### `H2` — Virtual 3-Split (`SB-L/C/R`) OS Shortcut & `AltGr` Protection (`High`)
* **Tension:** Binding `Left Cmd` on macOS (`Improvements.md` L487) hijacks `Cmd+C`, `Cmd+V`, `Cmd+Z`, `Cmd+Tab`, and `Cmd+Q`. Binding `Right Alt / AltGr` on `LATAM`/`ISO-ES`/`DE`/`FR` collides with third-level symbols (`@`, `€`, `\`, `~`, `{`, `}`, plus Linux XKB level-3 letter bindings).
* **Reconciled Resolution (`Harmonized Hybrid`):** Use **OS- and layout-safe thumb mappings**:
  * **Windows / Linux (US & non-AltGr layouts):** `SB-L = Left Alt` (suppress menu-bar focus via `VK_NONAME`/`0xFF` on Win; pass `Alt+Tab`/`Alt+F4`/`Alt+Arrows` straight through) · `SB-C = Space` · `SB-R = Right Alt`.
  * **macOS:** **`SB-L = Left Option`** · `SB-C = Space` · `SB-R = Right Cmd` (leaves **`Left Cmd`** 100% OS-native!).
  * **International `AltGr` Shield (`[Empirically Measured]`, [`test_ergonomics_qwerty.py`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/reconciliationAudit/tests/test_ergonomics_qwerty.py)):** On Windows hand-encoded maps, `0/24` top EN and `0/24` top ES 2-char words contain **`q`** (so Windows `LATAM` `AltGr+Q → @` has zero collision), whereas Windows `ISO-ES` maps `AltGr+E → €` against ES `e`-initial 2-char words `['el', 'en', 'es']`. Furthermore, parsing OS Linux XKB files (`/usr/share/X11/xkb/symbols/`) shows **`26/26` letter keys** carry a level-3 `AltGr` symbol on `es(basic)`, `latam(basic)`, `de(basic)`, and `fr(basic)` (including both `q→at` and `e→EuroSign`), vs. `0/26` on `us(basic)`. Therefore: (1) on `AltGr` layouts, **default `SB-R` to a non-`AltGr` physical key** (e.g., `Right Ctrl` or `Menu`, keeping `AltGr` 100% native); (2) if a user explicitly binds `SB-R = AltGr`, omit `Q` and `E` from `SB-R+1` (routing `el/en/es` to `QQ` or `SB-L` chords), keep `AltGr + number/punctuation` (`\`, `~`, `{`, `}`, `[`, `]`) 100% native, and expose per-letter `AltGr` pass-through toggles.

#### `H3` — Silent Real-Word Errors, Zero-Match Garbage & "Waiting Mode" (`High`)
* **Reconciled Resolution (`Harmonized Hybrid`):** Replace raw-consonant fallback (`Wfrt;`) with the developer's **"Waiting Mode"** (`Improvements.md` L441) rendered inside the **native IME underlined pre-edit buffer**:
  * High-confidence commit: standard subtle underline until next word/punctuation.
  * Low-confidence `P3` margin (e.g., `esta`/`está` below threshold): distinct amber/dotted uncertainty underline so proofreading focuses **only** on risky words.
  * Zero-match chord: **never inject garbage**—hold raw buffered keys in pre-edit "Waiting Mode" so the user can add a vowel, pick a nearest completion, or press `Esc` to drop into `QQ`. Support `Ctrl+Z` / `Ctrl+Shift+Z` chord-level Undo/Redo inside `SB`.

#### `H4` — Honest Learnability, Calibrated 14-Level `level_cap` Plateaus & Bibliography (`High`)
* **Reconciled Resolution (`Harmonized Hybrid`):** Retire *"zero memorization"* and *"no productivity drop"* claims in favor of ***"Start easy, improve as you will,"*** keep the 14-level `level_cap` plateau model, present WPM projections strictly as modeled ranges with stated assumptions, and add the formal HCI/computational-linguistics bibliography.
* **Bucket Distribution Verification — `[Empirically Measured]`** (`python3 docs/reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py`, incl. trailing space):

| Corpus Sample | Avg Len (w/ Sp) | `A` (`1–2` chars) | `B` (`3` chars) | `C` (`4+` chars) | Top-25 `4+` (L2) | Top-300 `4+` (L3) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **EN Repo Docs** (`21,745` tok, filtered `en_US.dic`) | `5.60` | `11.6%` | `11.6%` | **`76.8%`** | `13.1%` | `46.4%` |
| **EN Eval Prose** (`848` tok) | `5.53` | `5.3%` | `20.2%` | **`74.5%`** | `12.3%` | `61.2%` |
| **ES Eval Prose** (`672` tok) | `5.74` | `12.9%` | `8.6%` | **`78.5%`** | `13.1%` | `71.7%` |

  *(Note: These samples are drawn from repository technical Markdown docs and author-written evaluation fixtures; their `74.5%–78.5%` `4+` character shares are consistent in order of magnitude with `Improvements.md` L464–468 [`13.0% / 15.5% / 71.5%`], slightly higher on technical prose.)*
* **Modeled WPM Calibration — `[Modeled / Analytical Estimate]`** (`80 WPM` base = `150 ms/char`; bucket shares measured above, combined with **assumed** effective per-level speedup factors `2.30× / 2.40× / 2.45× / 2.35× / 2.25×` and **assumed** `L5`/`L7` partial-adoption multipliers `0.65 / 0.70` chosen below the `3.74×` raw `285 ms`-cycle reference, excluding cognitive/verification pause):
  * `L1` (`QQ` baseline): **`80.0 WPM`** (`1.00×`) vs. dev `80 WPM`.
  * `L2` (Top-25 `4+` `CL1`, `13.1%` share @ assumed `2.30×`): **`86.4 WPM`** (`1.08×`) vs. dev `90 WPM`.
  * `L3` (Top-300 `4+` `CL1`, `46.4%` share @ assumed `2.40×`): **`109.7 WPM`** (`1.37×`) vs. dev `104 WPM`.
  * `L4` (Full `4+` `CL1`, `76.8%` share @ assumed `2.45×`): **`146.7 WPM`** (`1.83×`) vs. dev `120 WPM` *(dev estimate discounts additional `P3`/learning overhead)*.
  * `L5` (`+ SB-L+1` `3`-char, `84.4%` modeled share @ assumed `2.35×`): **`155.3 WPM`** (`1.94×`) vs. dev `134 WPM`.
  * `L7` (`+ SB-R+1` `2`-char, `92.5%` modeled share @ assumed `2.25×`): **`164.5 WPM`** (`2.06×`) vs. dev `160 WPM`.
* **Takeaway:** The developer's **14-level `level_cap` progression** follows a sound Amdahl structure, though actual net WPM depends on human motor/cognitive latency. Publish realistic **modeled ranges** (not guarantees), retire *"zero memorization"*, and add the requested Bibliography citing **Koester & Levine** (word-prediction throughput trade-offs) and **Shieber & Nelken** (abbreviated vowel-dropped text entry needing LM context).

#### `H5` — Validation-First Delivery Gates (`High`)
* **Reconciled Resolution (`Audit 1`):** Rather than building all 4 stacks at once, execute strictly in 4 gated phases: **Phase 0 (`compiler/` `wordfreq`/SUBTLEX + 3-gram/POS CI gate)** → **Phase 1 (`packages/engine` Rust/WASM + Web Playground + Browser Extension, Act I Levels 1–7)** → **Phase 2 (Native OS IMEs `TSF`/`IMK`/`IBus-Fcitx5` + Tauri Control Center)** → **Phase 3 (Act II Levels 8–14, `QC-4`, custom `.jsonl` sharing)**.

#### `H6` — Central Parameter/Glossary Registry & `JSONL` vs. Binary Storage (`High`)
* **Reconciled Resolution (`Harmonized Hybrid`):** Directly answers [`Improvements.md` L596–605](file:///home/antigravity/AlefoElfo/QwertyChords/docs/Improvements.md#L596-L605):
  * **Single Source of Truth (`parameters.toml` → Codegen):** Do *not* maintain hand-synced Rust constants, UI labels, and Markdown tables separately. Store every timing/ergonomic constant once in `spec/schemas/parameters.toml` with fields: `code_name`, `category` (`timing|kinematics|lm|ui|safety`), `default`, `min`, `max`, `unit`, `user_visible`, `display_name`, `description_en`, `description_es`. A lightweight build script (`build.rs`) emits `packages/engine/src/registry.rs`, TypeScript contracts, and the Documentation Glossary table—guaranteeing **zero drift**.
  * **Format Selection (`JSONL` vs. `TOML` vs. `fst`/Binary):**
    * **`TOML`:** App settings, `parameters.toml`, layout presets (human-editable, supports comments).
    * **`JSONL` (`.jsonl`):** **Ideal** for user-shared custom `CL2`/macro packs, `spec/conformance/` golden test fixtures, and community profile imports/exports (line-streaming, git-diff friendly, easy schema validation).
    * **`fst` / Compact Binary Trie (NOT `JSONL`):** **Required** for runtime `50k` word lexicons and pruned 3-gram/POS LMs (`2–15 MB` developer target budget) — enabling memory-mapped zero-parse startup and sub-millisecond (`< 0.5 ms` target) lookup across Rust native and WASM.

#### Concise Notes on Medium & Low Items (`M1–M4`, `LW1–LW2`)
* **`M1` (Privacy / `SB`):** Store **hashed word IDs + lengths** only (plus raw token for active single-word Undo only, cleared on commit/flush), enforce `ZeroizeOnDrop`, cap at current sentence (~6 tokens), flush on `HWND`/click/nav/password (`IsPassword=true`, `AXSecureTextField`, `ATK_ROLE_PASSWORD_TEXT`). Keep analytics **opt-in, aggregate, and strictly local** (Top-1 %, FP %, never typed text).
* **`M2` (Licensing):** Add `DATA_LICENSES.md` separating Apache-2.0 source code from lexicon/LM bundles (`wordfreq` = CC BY-SA 4.0; SymSpell EN bigrams = MIT; OpenSubtitles/Wikipedia = attributed separately).
* **`M3` (Coexistence):** Native IMEs solve screen readers, CJK IME coexistence, and atomic `Ctrl+Z` grouping. Add popup-yield detection for IDE/browser autocomplete (`Tab`/`Enter`) and a "Suggestion-Only" mode for Grammarly users.
* **`M4` (Bilingual):** MVP follows the **OS keyboard input language toggle** (`Win+Space`/`Ctrl+Space`) automatically; simultaneous `en+es` code-switching scorer is scoped to P2.
* **`LW1` (Offline README):** Bundle `README.md` into the web/desktop UI at build time; keep *"Check for Updates"* strictly manual behind a button in `Preferences` (zero silent startup traffic).
* **`LW2` (Repo Hygiene & ADRs):** Fix broken links in `README.md` L144 and `docs/audit/*.md`, author ADRs `001–005`, retire stray editing notes from `Improvements.md` once merged, and include a concise honest comparison against **ZipChord, Plover, Kanata/QMK, and Espanso** highlighting QwertyChords' unique niche.

---

## 3. Unified Final Proposal (Reconciled Architecture Baseline)

This section is ready to serve as the **single canonical baseline** when updating [`README.md`](file:///home/antigravity/AlefoElfo/QwertyChords/README.md), [`docs/Documentation.md`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/Documentation.md), and [`docs/Architecture.md`](file:///home/antigravity/AlefoElfo/QwertyChords/docs/Architecture.md).

### 3.1. Product Model: 3 Paradigms + Virtual 3-Split Thumb Hierarchy

**Tagline:** *"Start easy, improve as you will — orthographic chording on any stock keyboard, with zero Day-1 productivity drop."*

| Paradigm / Trigger | OS Key Mapping (Win/Linux · macOS) | Scope | Auto-Space | Notes |
| :--- | :--- | :--- | :---: | :--- |
| **`QQ`** *(Sequential)* | Standard keys + **`SB-C` (`Space`)** | `1–3` char words (L1–L4), URLs, code, names, unknown words | Manual | `0 ms` buffering lag; **`Space` never triggers `CL2` or mutates Rank `#1`**. |
| **`CL1`** *(Direct Chords)* | Simultaneous `2–3` key chords *(up to `4` in `NKRO`)* | `4+` letter content words (`74%–79%` of chars) | Yes (`LSA`) | Unified normalized key (`k1 + cons + optional V`). Ranked by `P3`. |
| **`SB-L` + 1 key** *(L5+)* | `Left Alt` · **`Left Option`** | Top `~26` **3-char words** (`the, and, for` / `que, con, los`) | Yes (`LSA`) | Zero `FF` clash with `CL1`. `Alt+Tab`/`Alt+F4` pass through. |
| **`SB-L` + 2 keys** *(L6+)* | `Left Alt` · **`Left Option`** | Top `50–150` **2-word phrases** (`of the`, `de la`, `en el`) | Yes (`LSA`) | User-customizable via `.jsonl` packs. |
| **`SB-L` + 3 keys** *(L10+)* | `Left Alt` · **`Left Option`** | Unlimited **custom phrases & domain macros** | Yes (`LSA`) | Shares import/export `.jsonl` format. |
| **`SB-L` solo tap** *(L5+)* | `Left Alt` · **`Left Option`** | **Whole-Chord Undo** (reverts last `CL1`/`CL2` atomically) | — | Mirrors `Ctrl+Z` inside `SB`; `VK_NONAME` suppresses Win menu focus. |
| **`SB-R` + 1 key** *(L7+)* | `Right Alt` *(or `Right Ctrl`/`Menu` on `AltGr` layouts)* · **`Right Cmd`** | Top `~20–24` **2-char words** (`de, la, el, en` / `of, to, in, is`) | Yes (`LSA`) | `AltGr` layouts default to `Right Ctrl`/`Menu` (if `AltGr` kept: excludes `Q`/`E` & keeps `AltGr+num/punct` native). |
| **`SB-R` + 2 keys** *(L9+)* | `Right Alt` *(or `Right Ctrl`/`Menu` on `AltGr` layouts)* · **`Right Cmd`** | **Bound prefixes** (`des-`, `in-`, `un-`, `re-`, `pre-`) | No (bound) | `P3` allomorphic assimilation (`in-` + `posible` → `imposible`). |
| **`R-Op1–4`** *(L8+)* | Role-based non-dead punct *(see §3.4)* | **Hold w/ `CL1`:** Suffix · **Open Carousel (`L8+`):** `#1–#4` pick · **Tap:** Punct | Snap (`LSA`) | `,` and `.` stay pure punctuation. *(At `L3–L7`, unfolded carousel uses `Tab`/`Shift+Tab`.)* |

> **Permanent `level_cap` Isolation Invariant:** At Level `N`, **every key assigned to Levels `> N` passes straight through to the OS untouched** (e.g., users locked at Level 3 or Level 4 keep `Left Alt`, `Right Alt`, and all right-hand punctuation `100%` OS-native; only `Tab`/`Shift+Tab` is intercepted while an `L3+` ambiguity status bar is actively unfolded, yielding whenever an IDE/browser autocomplete popup is open).

### 3.2. Reconciled 3-Phase Pipeline (`P1 → P2 → P3`)

```mermaid
flowchart TD
    IN["Hardware / DOM KeyEvent"] --> SAFE{"Active Field Editable?\nNot Password / Blocklist / QC-ON?"}
    SAFE -->|"No"| BYPASS["100% Native OS Pass-Through"]
    SAFE -->|"Yes"| P1["P1: Key Hygiene\nIgnore injected events · Edge-trigger Space↓\nSnapshot DHM · Tag OS thumb (SB-L/R)"]
    P1 --> ESC{"Modal Esc / Global Toggle\nor One-Shot QQ Escape?"}
    ESC -->|"Yes"| QQOUT["Pure QQ (auto-rearm on Space↓ if AR=true)"]
    ESC -->|"No"| THUMB{"SB-L or SB-R Held?"}
    THUMB -->|"Yes"| CL2["CL2 / Bound Prefix Lookup\n(Strict key+release, zero Space lag)"]
    THUMB -->|"No"| P2{"P2: Word-Start Gate & Dual-Edge\nClean buffer + DHM clear?\nΔt_down ≤ onset_cap · Ratio ≥ 0.65\nΔt_up ≤ 36+0.5·poll · K3↓ ≤ K1↑"}
    P2 -->|"No (Sequential QQ)"| PRE["Emit Immediately to QQ / Pre-Edit\n(0 ms visual lag)"]
    P2 -->|"Yes (Candidate Chord)"| LEX{"Active 4+ Lexicon Match?\n(Simultaneous Δt<12ms unions K1/K2)"}
    LEX -->|"Zero Match"| WAIT["Waiting Mode (IME Pre-Edit)\nNever inject raw garbage!"]
    LEX -->|"Match (1..n)"| P3["P3: Local Context & Diacritic Engine\nPruned 3-gram + POS (2–15 MB, <0.5 ms target)\nPre-chord ´ flag · Syntactic tilde · IW rollback"]
    P3 --> EMIT["Atomic IME Composition Update\nCollapsed 1-line status bar\n(Unfolds only on low-confidence tie)"]
    EMIT --> POST{"Next User Key"}
    POST -->|"Space (SB-C)"| ACC["Commit active word + insert Space"]
    POST -->|"Punct (, . ? ! : ;)"| SNAP["Commit + snap punct (LSA=false)"]
    POST -->|"R-Op1–4 (L8+, bar open)"| PICK["Instant #1–#4 pick & commit"]
    POST -->|"Tab/Shift+Tab (L3+, bar open)"| CYC["Cycle candidate (yields to IDE popup)"]
    POST -->|"SB-L tap / Ctrl+Z"| UNDO["Whole-Chord Undo (Ctrl+Shift+Z Redo)"]
```

**Calibrated Hardware Polling Presets (generated from `parameters.toml`):**
* **Ultra-Fast (`1000 Hz`, wired mechanical):** `onset_cap_base = 22–28 ms` (calibrated from `P25/P50/P90`), `min_shared_ratio = 0.65`, `release_spread_cap = 36 ms`.
* **Fast (`125 Hz`, standard USB laptop/wired):** Adds `+4 ms` half-poll margin (`onset_cap = 26–32 ms`).
* **Standard (`~67 Hz`, Bluetooth low-profile):** Adds `+7.5 ms` half-poll margin (`onset_cap = 29.5–35.5 ms`). *For typists `> 110 WPM` on BT, automatically widen onset cap to `36 ms` and rely on `D5` lexicon + `P3` `IW` rollback to protect chord recall (see §4.10).*
* **Watchdog & Safety:** Stuck-key/chord timeout at `4,000 ms` flushes back to `QQ` automatically. `SB` is a bounded `ZeroizeOnDrop` ring buffer (~6 hashed word IDs + timestamps + `IW` + `LSA` + single pre-rewrite Undo token), auto-flushed on `HWND`/focus change, pointer click, arrow/`Home`/`End`/`PgUp`/`PgDn`/`Enter`/`Esc`, `Tab` *(when the status bar is collapsed; while unfolded on a tie, `Tab`/`Shift+Tab` cycles candidates without flushing `SB`)*, `Ctrl+V/T/L/Tab`, or password focus.

### 3.3. Executable Core Laws & Verified 64-Bit (`u64`) Bitmask Schema

1. **Law 1 — Initial Anchor Invariance:** `K1` is the word's true first grapheme (`a–z`, `ñ`). Bound prefixes (`SB-R+2`) split morphologically (`des|afortunad|amente` → prefix `des` + root `K1='a'`). Compiler pruning **never drops `K1`**.
2. **Law 2 — Unified `4+` Normalized Key:** Words `1–3` letters bypass `CL1`. Words `4+` letters strip non-initial vowels into positional bits (`Bits 35–44`), anchoring `K1` in `Bits 0–7` and encoding root consonants into the unordered body set (`Bits 8–34`; default **`2–3` key target** on `2KRO`, up to `4` keys on `NKRO`, `5`-key overflow tolerated gracefully in input).
3. **Law 3 — Automatic Idempotency:** Adjacent geminates and repeated consonants collapse into one bit (`hello→hl`, `thought→thg` — *`tht` is impossible*).
4. **Law 4 — Canonical Rightmost Elision + Top-500 Guardrail:** For skeletons `> 3` keys, drop the rightmost elidable sonorant/glide (`l, r, m, n` in ES; `l, r, m, n, w, y` in EN) — e.g., `imprt→impt`, `prblm→prbl`, `trbj→tbj`. Never elide below `3` keys, and **never emit a Tier 2 elision colliding with a Top-500 Tier 1 unordered `(K1, body_set)` key** (`word` blocks `world→wrd`; `would` keeps `wld`; `which` blocks `watch` alias `wch`).
5. **Law 5 — Positional Vowel & Pre-Chord Acute Filtering:** Bitwise AND + compare filter (`0` = wildcard). Spanish `csta` (`term=a`, `nuc=0`) matches `costa` and filters out `casto` via a **single bitwise AND + compare**.

| Bit Range | Width | Field | Encoding Contract |
| :---: | :---: | :--- | :--- |
| **`0–7`** | 8 bits | `K1` Initial Anchor ID | `0` = unanchored · `1..=26` = `a..z` · `27` = `ñ` · `28..=31` = reserved extended graphemes |
| **`8–34`** | 27 bits | Unordered Root Body Set | `Bits 8..=33` = `a..z` · `Bit 34` = `ñ` (pure letter — zero operator collision) |
| **`35–39`** | 5 bits | Nuclear / First Vowel | `a, e, i, o, u` (EN monosyllable normalization maps `bat` & `bta` identically) |
| **`40–44`** | 5 bits | Terminal Vowel | `a, e, i, o, u` (ES gender/inflection & EN silent-`e`; wildcard `0` on abbreviated queries) |
| **`45–47`** | 3 bits | Diacritic & Case Flags | `Bit 45` = Pre-chord Acute (`´`) · `Bit 46` = `TitleCase` (`Shift`) · `Bit 47` = `ALL_CAPS` |
| **`48–51`** | 4 bits | Unified `R-Op1..R-Op4` | `48` Plural (`-s/-es`) · `49` Prog (`-ing/-ando/-iendo`) · `50` Past (`-ed/-ó/-ado/-ido`) · `51` Nom (`-tion/-ment/-ción`) |
| **`52–54`** | 3 bits | Thumb / Prefix State | `Bit 52` = `SB-L` · `Bit 53` = `SB-R` · `Bit 54` = Bound Prefix chaining |
| **`55–63`** | 9 bits | Reserved Headroom | Future physical split-space / extended hardware flags |

**Verified Reference Vectors — `[Empirically Measured]`** (`python3 docs/reconciliationAudit/tests/test_bitmask_contract.py`, `24/24` PASS):
* `en: bt` = `0x0000000008000002` · `en: bat == bta` = `0x0000000808000002` · `en: beat` = `0x0000001008000002` · `en: bate` = `0x0000020808000002`
* `en: dvlp + R-Op4 (development)` = `0x0008000020880004` · `en: mnd + Shift (Monday)` = `0x000040000020080D` · `rd` = `0x0000000000000812` ≠ `dr` = `0x0000000002000004`
* `es: costa` = `0x000001400C000003` ≠ `casto` = `0x000008080C000003` · `es: csta` = `0x000001000C000003` (`nuc=0`, matches `costa`, rejects `casto`)
* `es: mch` = `0x000000000000840D` · `es: añ` = `0x0000000400000001` · `es: cs + R-Op1` = `0x0001000004000003` · `es: edc + R-Op4` = `0x0008000000000C05`
* `es: termino` = `0x0000080002300014` · `término` (`´`) = `0x0000280002300014` · `terminó` (`R-Op3`) = `0x0004000002300014`
*(Note: `bt`, `bat`, `bta`, and `añ` [`año`] are encoder-level bit-layout vectors; in live 3-Paradigm typing, `≤ 3`-letter words route to `QQ`, whereas 4-letter `nñ` [`niño`] is a live `CL1` key.)*

### 3.4. Layout-Aware Operators (`R-Op1–4`) & Compiler Ergonomic Scoring

* **Role-Based Non-Dead Punctuation Presets** (`6/6` verified zero letter/dead/`,.` conflict against hand-encoded maps): `US-ANSI [; ' [ ]]` · `ISO-ES [+ - ' ¡]` · `LATAM [+ { } -]` · `AZERTY [) = $ *]` · `QWERTZ [+ # - <]` *(4th slot `<` is left-hand; XKB `de(basic)` has only `3` right-hand candidates)* · `Dvorak [- = / \]`. CI fails if any preset maps to a letter, dead key, `,`, or `.`.
* **Taubman Free-Thumb Compiler Scorer (Rule-Based Posture Heuristic):** Models `L1` (`X,C,V,B`), `R1` (`B,N,M`), and cross-hand center (`T,G,B,Y,H,N`), tracking `pinned_thumb` in `CL2`. Hard-rejects (`+100`) far-pinky verticals (`A+Z`, `Q+A`, `P+Ñ`), `U+J+M`, and `4`-key same-hand clusters; soft-penalizes (`+20`) `3`-key strict same-hand clusters. Applies **Law-1-preserving pruning** (`azúcar`: `azcr` rejected → emits `aur` [0] or `acr` [20]).

### 3.5. Calibrated 14-Level Progressive Routine (`level_cap` Plateaus)

| Act / Hardware | Level | Layer Unlocked | Permanent Plateau? | Modeled Speed Range (`80 WPM` Base)* |
| :--- | :---: | :--- | :--- | :--- |
| **Act I: `QC T1`** (`$0` `2KRO`, Stock QWERTY) | **L1** | Calibration, `2KRO`/Hz probe, `DHM`, `QQ` shield | Baseline diagnostic | **`80 WPM`** (`1.00×`) |
| | **L2** | Top `25` zero-collision `4+` `CL1` chords (no carousel) | Zero-risk starter | **`~85–90 WPM`** (`1.08×`) |
| | **L3** | Top `300` `CL1` + `P3` LM + `1`-line status bar | **Plateau #1 (Casual)** | **`~100–110 WPM`** (`1.30–1.37×`) |
| | **L4** | Full `4+` `CL1` + Free-Thumb (`L1/R1`) postures | Pure `CL1` ceiling | **`~120–145 WPM`** (`1.50–1.83×`) |
| | **L5** | `SB-L+1` (`~26` `3`-char words) + solo-tap Undo | First thumb layer | **`~134–155 WPM`** (`1.68–1.94×`) |
| | **L6** | `SB-L+2` (`50–80` 2-word phrases) | **Plateau #2 (Daily Sweet Spot)** | **`~145–160 WPM`** *(+phrasing)* |
| | **L7** | `SB-R+1` (`~24` `2`-char words, full 3-Split) | **Plateau #3 (`2× QQ` Target)** | **`~155–165 WPM`** (`1.94–2.06×`) |
| **Act II: `QC T2`** (Pro / `NKRO` / Split-3) | **L8–L10** | `R-Op1–4` suffixes, `SB-R+2` prefixes, `SB-L+3` custom `.jsonl` | **Custom Pro Plateau** | **`~170–200 WPM`** *(est.)* |
| | **L11–L14** | `NKRO` 4-key pure chords, physical Split-3 `SB`, opt-in `QC-4`, deep macros | **Plateau #4 (Expert)** | **`~210–260+ WPM`** *(familiar prose, unverified)* |

*\*`[Modeled / Analytical Estimate]` combining measured character-bucket shares from `test_lexicon_accuracy_and_savings.py` with **assumed** effective speedup factors (`2.25×–2.45×`, bounded by a `240–285 ms` chord motor cycle floor). Act II ceilings (`L8–L14`) are extrapolations pending real-user testing.*

### 3.6. Hexagonal Software, UI & Storage Architecture

* **Pure-Rust Core (`packages/engine`, 0 UI/OS deps):** Compiles natively (for TSF/IMK/IBus IMEs) and to **WASM** (Web Playground + Browser Extension). Single `parameters.toml` generates `registry.rs`, TS definitions, and docs glossary.
* **Consistent Pastel Music UI (`packages/ui`):** Dark (soft radiance) & Light (soft shadows) pastel piano/accordion palette, 5-window sidebar (`Playground`, `General`, `ChordsL1`, `ChordsL2`, `Preferences`), top-left ON/OFF switch + customizable hotkey, offline-bundled `README.md` viewer, collapsed 1-line status bar in live typing.
* **Storage Split:** `TOML` (config & `parameters.toml`) · **`JSONL`** (custom `CL2`/macro packs, community sharing, `spec/conformance/` fixtures) · **`fst` + compact binary trie** (`50k` lexicons & pruned 3-gram/POS LMs, `2–15 MB` developer target budget).

---

## 4. Remaining Risks & Constructive Mitigations

Cross-feature tensions and subtle blind spots uncovered during this reconciliation (including catches missed by **both** prior audits and `docs/Improvements.md`):

| # | Blind Spot / Cross-Feature Tension | Impact | Concrete, Low-Friction Mitigation |
| :-: | :--- | :--- | :--- |
| **1** | **macOS `Left Cmd` (`SB-L`) hijack** (`Improvements.md` L487) | Breaks `Cmd+C/V/Z/Tab/Q` across all macOS apps. | Remap macOS `SB-L` to **`Left Option`** and `SB-R` to `Right Cmd`; keep `Left Cmd` 100% OS-native. |
| **2** | **Spanish `´` 3-way collision** (native dead-key vs. pre-chord acute vs. `R-Op1`) | Typing `á, é, í, ó, ú` in `QQ` breaks or clashes with operator key. | Never assign `´` to `R-Op1–4`. Handle `´` inside the IME: `´ + vowel` emits native accented vowel; `´ + chord` sets `Bit 45` (`FLAG_ACUTE`); `R-Op3` handles `-ó`. |
| **3** | **Compiler pruning (`azúcar → zur`) breaking Law 1** | Teaches users to omit the initial vowel, breaking lexical partitioning. | Add a hard invariant in `compiler/` ergonomic pruning: `candidate[0] == word.root[0]`. Emits `aur` (`0` penalty) or `acr` (`20` penalty). |
| **4** | **Retroactive `N-1` lookahead rewrites** (`Improvements.md` L341, L378) | Corrupts undo stacks, screen readers, and mid-sentence attention on already-committed words. | Restrict `P3` re-ranking to **forward context** (`w_{i-2}, w_{i-1} → w_i`) and **uncommitted IME pre-edit composition** only. Keep retroactive rewrite disabled by default. |
| **5** | **Auto-fetching GitHub `README.md`** (`Improvements.md` L37) | Violates *"zero network calls / zero telemetry"* privacy contract. | Bundle `README.md` at build time; gate update checks behind a manual button in `Preferences`. |
| **6** | **Forcing `Space`-held `CL2` when `QC` is OFF** (`Improvements.md` L610) | Re-introduces `Space` buffering lag and contradicts `SB-C` purity (L489). | Never overload `Space` when `QC` is OFF; keep `Global OFF` 100% pass-through (offer an optional *"Macros-Only (`SB-L`)"* toggle instead). |
| **7** | **Amdahl math ignoring motor cycle & verification cost** | Early adopters expect instant `160 WPM` from raw keystroke ratio alone. | Present WPM targets as modeled ranges capped by `240–285 ms` chord cycle floors; publish real user-study numbers once collected. |
| **8** | **Unicode `NFC`/`NFD` & emoji grapheme desync** | Non-IME web fallback (`contenteditable`) can suffer off-by-one `deleteCount` bugs. | Normalize all engine output to Unicode **`NFC`** and compute `deleteCount` in extended grapheme clusters (`unicode-segmentation` crate). |
| **9** | **`QC-4` right-hand overshoot in `QQ` prose** *(Empirically Measured)* | `E↔K, R↔J` shifts `QQ` prose from `~60/40%` L/R to `~42/58%` L/R (right-heavy). | Keep Stock QWERTY default; clearly label `QC-4` in UI as an optional Act II **chord-balanced (`~54/46%` `CL1`)** preset. |
| **10** | **`120 WPM` Bluetooth `15 ms` quantization recall drop** *(Modeled / Analytical Estimate)* | Tight `29.5 ms` BT onset cap drops `D4/D5` chord recall to **`74.25%`** in synthetic polling sim. | On BT profiles for `> 110 WPM` typists, widen onset cap (`~36 ms`) backed by `D5` lexicon/`IW` rollback, and recommend wired/2.4 GHz hardware for Act II `T2`. |
| **11** | **Google Docs canvas / hidden-iframe surface vs. Track A Extension** (`Improvements.md` L433) | Standard MV3 DOM content scripts (`<input>`, `<textarea>`, `[contenteditable]`) cannot directly inject into Google Docs' canvas editor. | Scope MVP Track A Extension to standard editable DOM fields (or add a dedicated Docs hidden-iframe/`beforeinput` bridge), while Track B Native OS IMEs work in Google Docs natively. |
| **12** | **Linux `AltGr` (`26/26` letters) & German `QWERTZ` (`3` right-hand punct keys) scarcity** *(Empirically Measured via OS XKB)* | `SB-R = AltGr` steals level-3 symbols on `es/latam/de/fr` Linux; `QWERTZ` lacks a 4th right-hand unshifted operator key. | Default `SB-R` to `Right Ctrl`/`Menu` on `AltGr` layouts (or omit `Q`/`E` + per-letter pass-through toggles); document `<` as a left-hand 4th `R-Op` slot (or user-rebindable) on `QWERTZ`. |

---

## 5. Prioritized Action Plan

### P0 — Doc & Spec Alignment Before Coding

- [ ] **Write 5 Architecture Decision Records (`docs/adr/`):** `001-pure-space-and-virtual-3split.md`, `002-native-ime-and-browser-extension.md`, `003-3paradigm-and-p3-ngram-pos.md`, `004-single-register-u64-bitmask.md`, `005-role-based-operators-and-spanish-diacritics.md`.
- [ ] **Create `spec/schemas/parameters.toml`:** Canonical registry & bilingual glossary (`code_name`, bounds, `user_visible`, `display_name`) replacing scattered hardcoded constants.
- [ ] **Create `DATA_LICENSES.md`:** Document Apache-2.0 code vs. corpus licenses (`CC BY-SA 4.0` `wordfreq`, `MIT` SymSpell EN bigrams, OpenSubtitles/Wikipedia attribution).
- [ ] **Update `README.md`, `docs/Documentation.md`, and `docs/Architecture.md`:**
  - Fix stale relative links (`README.md` L144, `docs/audit/*.md`).
  - Merge §3 Unified Final Proposal (3-Paradigm model, `P1→P2→P3`, `u64` table w/ verified hex vectors, role-based `R-Op1–4`, `SB-L/C/R` win/linux/macOS/AltGr bindings, per-level carousel key staging & `level_cap` unfolded-`Tab` exception, 14-level `level_cap` table, Native IME + Browser Extension diagram w/ Google Docs canvas note, honest slogans + Bibliography).
  - Archive `docs/Improvements.md` (clean stray Spanish editing notes L583–587) once merged.

### P1 — Next Release Implementation (Validation-Gated MVP)

- [ ] **Gate 0 — Offline Corpus & Accuracy CI (`compiler/`):**
  - Port `collision_sim.py` + `test_lexicon_accuracy_and_savings.py` into `compiler/src/evaluation/` using real `wordfreq`/SUBTLEX-US/SUBTLEX-ESP corpora.
  - Build executable `compiler/src/pipeline/laws.py` (Rightmost Elision, Top-500 unordered-key guardrail, Law-1-preserving Taubman Free-Thumb pruner, `prefix|root` split) and emit `spec/conformance/*.jsonl`.
  - Compile pruned statistical **3-gram + POS LMs** (`2–15 MB` target; SymSpell MIT for EN, attributed Wikipedia/OpenSubtitles for ES) into `fst` + packed binary artifacts.
  - **Exit Gate:** `Top-1 ≥ 94%` (EN `50k`) and `≥ 92%` (ES `50k`) on held-out running prose sentences, `6/6` layout preset checks PASS, `100%` conformance fixtures PASS.
- [ ] **Core Engine (`packages/engine`):**
  - Implement `build.rs` codegen (`parameters.toml → registry.rs` + TS types).
  - Implement `P1/P2/P3` FSM (`Space↓`, `DHM`, Dual-Edge + Whole-Word Release Coherence, `4,000 ms` watchdog, `ZeroizeOnDrop` hashed `SB`, Waiting Mode, `Ctrl+Z`/`Ctrl+Shift+Z`, `NFC` grapheme counting, `level_cap` pass-through invariant + unfolded-`Tab` carousel exception) + WASM target.
- [ ] **Track A — Web Playground & Browser Extension (`apps/web`, `packages/ui`):**
  - Ship pastel dark/light 5-tab UI (bundled offline `README.md`, 1-line collapsible status bar, `P25/P50/P90` onboarding + `2KRO`/Hz probe, Act I Levels `1–7` Delta Drills).
  - Ship MV3 Browser Extension gated strictly to editable fields + per-domain blocklist (`mail.google.com`, `github.com`, etc.).
  - **Exit Gate:** Live typist timing trial (`60–110 WPM`) confirms `< 0.5%` `QQ` false-positive misfires before investing in native OS IMEs.
- [ ] **Track B — Native OS IME Wrappers + Tauri Control Center (`apps/desktop`):**
  - Wrap `packages/engine` inside Windows `TSF`, macOS `IMKInputController` (`Left Option`/`Right Cmd`), and Linux `IBus`/`Fcitx5` (Wayland-native, inline pre-edit, `Esc` modal-app safe mode).
  - Connect Tauri 2.0 strictly as the Settings/Tray/Onboarding Control Center (zero hot-path WebView IPC).

### P2 — Deferred / Post-MVP Enhancements

- [ ] **Act II Levels `8–14`:** Enable `R-Op1–4` suffixes, `SB-R+2` bound prefixes w/ allomorphic assimilation, `SB-L+3` custom macros, `NKRO` 4-key mode, QMK/VIA physical Split-3 `SB` templates, and opt-in `QC-4` preset.
- [ ] **Community Profile Sharing:** `.jsonl` import/export manager with schema validation and conflict preview inside `Preferences`.
- [ ] **Bilingual `en+es` Simultaneous Code-Switching:** Blended dual-lexicon `P3` scorer (extending MVP OS-layout auto-sync).
- [ ] **Empirical User Study:** Pre-registered 8–12 participant, 10-session study measuring net WPM, real-word error rate, and NASA-TLX cognitive workload vs. QWERTY baseline; publish results in `README.md`.
- [ ] **Mobile Concept & Accessibility Polish:** Explore Gboard/AOSP concept and complete NVDA/JAWS/VoiceOver + Grammarly "Suggestion-Only" compatibility pass.

---

### Verification & Reproduction Commands

```bash
python3 docs/reconciliationAudit/tests/test_bitmask_contract.py
python3 docs/reconciliationAudit/tests/test_kinematics_rollover.py
python3 docs/reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py
python3 docs/reconciliationAudit/tests/test_ergonomics_qwerty.py
```

*All four scripts use only the Python 3.12 standard library plus local read-only repository/system files (`/usr/share/hunspell/en_US.dic`, `/usr/share/X11/xkb/symbols/` with graceful skip if absent, and `docs/audit/simulation/collision_results.txt`) and exit with code `0`.*
