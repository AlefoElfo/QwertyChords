# P0_CONTRACT_SRS.md` (v0.1 — Pending QA Review)

> **Status:** Draft for formal peer inspection and QA validation
> **Repository:** `AlefoElfo/QwertyChords` (Source license: Apache-2.0)
> **Document Purpose:** Define, negotiate, and validate the minimum verifiable scope (**P0 Contract**) whose sign-off authorizes the 48-hour P0 contract freeze and unblocks **Phase 0 (`compiler/`)**.

## 1. Purpose, Scope, and Stakeholders

### Why this section is here

In conception and elicitation (Pressman, Pohl, UTPL), you first establish clear project boundaries (*what the product is and is not*) and map stakeholder success criteria so design decisions do not reflect only a single viewpoint.

### Draft Content

**1.1. Product Statement and Scope**

QwertyChords (`QC`) is a hybrid, orthographic text-input system for standard stock QWERTY keyboards targeting English and Spanish under the tagline *"Start easy, improve as you will"*. It blends three typing paradigms—sequential `QQ`, direct `CL1` chords for 4+ character words, and `CL2` thumb banks on a Virtual 3-Split bar (`SB-L`/`SB-C`/`SB-R`)—across 14 permanent `level_cap` plateaus.

* **In scope for the P0 Contract (next 48 hours):** Locking constants (`spec/schemas/parameters.toml`), Architectural Decision Records (`docs/adr/001`–`005` plus the `QC-4` placement decision), corpus license separation (`DATA_LICENSES.md`), archiving deprecated notes (`docs/Improvements.md`), and defining golden conformance test contracts (`spec/conformance/*.jsonl`) governing Phase 0 (`compiler/`) and Track A feasibility.

* **Out of scope for the MVP:** Accelerating source-code/IDE symbol editing, full Google Docs canvas editing inside the Track A MV3 extension (supported natively only in Track B), simultaneous `en+es` code-switching scoring (deferred to post-MVP), and unmeasured marketing claims such as *"zero memorization"* or *"no productivity drop"*.

**1.2. Stakeholder Map (Pohl Model)**

| Role / Stakeholder | Primary Need | Acceptance / Success Criterion |
| --- | --- | --- |
| **End user (EN / ES / bilingual)** | Type faster without losing `Space` muscle memory, breaking OS shortcuts, or suffering silent errors | `Space` leaves Rank #1 commits untouched; `< 0.5%` false positives in `QQ`; recoverable state on zero match |
| **Domain expert (Linguistics / Ergonomics)** | Keep Spanish `H` and `Ñ` pure, separate diacritic minimal pairs, respect Law 1, and avoid non-US layout collisions | 3-channel split for triplets like *termino/término/terminó*; `R-Op1–4` free of letters and dead keys on 6/6 presets |
| **Requirements engineer / Maintainer** | Single source of truth (SSOT) with zero drift across docs, code, and simulations | `parameters.toml` generates `registry.rs`, TS types, and glossary; `docs/Improvements.md` archived out of the active path |
| **QA / Quality team** | Unambiguous, consistent, testable requirements traceable to executable checks before coding begins | Every `RF`/`RI`/`RNF` maps to a concrete fixture or phase gate; zero unresolved P0 conflicts |
| **Developers (Rust Core / Track A / Track B)** | Stable binary, storage, and adapter interface contracts (`u64`, ports, formats) | `u64` bitmask frozen; Track A DOM strategy verified by a throwaway operational prototype before full scaffolding

 |

---

## 2. Feasibility Study and Empirical Baseline

### Why this section is here

Both Sommerville and Volere place a feasibility review ahead of heavy implementation. Separating **measured facts**, **modeled estimates**, and **unbenchmarked engineering targets** keeps QA grounded in evidence rather than assumptions.

### Draft Content

| Feasibility Area | Current Evidence | Epistemological Tag | Risk / Validation Gate |
| --- | --- | --- | --- |
| **Single-register `u64` schema** | `test_bitmask_contract.py`: 24/24 hex vectors pass; single bitwise AND + compare vowel filter | Empirically measured | Low. Contract ready to freeze |
| **Role-based non-US operators** | `test_ergonomics_qwerty.py`: 6/6 presets free of letter/dead-key/`,`/`.` conflicts (`QWERTZ` uses left-hand `<`; Linux XKB shows `AltGr` occupies 26/26 letters on `es/latam/de/fr`) | Empirically measured (hand-encoded maps + Linux XKB) | Medium. Requires `Right Ctrl`/`Menu` fallback for `SB-R` on `AltGr` layouts |
| **`CL1` unigram accuracy (no context)** | `collision_results.txt` (50k unordered body): EN 84.9% (ordered 88.4%); ES 66.7% (ordered 69.6%) | Empirically measured | **Critical.** Insufficient for blind typing without `P3` and 3-paradigm routing |
| **3-paradigm + `P3` accuracy** | `test_lexicon_accuracy_and_savings.py`: EN 95.4%, ES 96.6% (rule-based P3 stand-in, *in-sample* fixture) | In-sample mechanism check (does not predict 50k held-out) | **Blocker.** Must clear **Phase 0 Gate** (`≥ 94%` EN, `≥ 92%` ES) |
| **Rollover vs. chord gate (`P1→P2`)** | `test_kinematics_rollover.py` (`seed=42`): 0.00%–0.03% modeled D5 FP; **74.25%** chord recall on ~67 Hz BT at 120 WPM with `onset_cap = 29.5 ms` | Modeled / analytical estimate (synthetic timing, tuned after initial failed run) | **Blocker.** Must clear **Phase 1 Gate** with live typists (`< 0.5%` FP) |
| **3-gram + POS LM budget** | 2–15 MB RAM, `< 0.5 ms` CPU | Engineering target (unbenchmarked) | Medium-High. Benchmark during Phase 0 |
| **Track A DOM feasibility (MV3)** | Untested against React/ProseMirror, browser `Alt`/`Option` interception, and `event.key === "Dead"` | Unverified | **Blocker for Track A.** Requires 2-day operational prototype

 |

---

## 3. Conflict Negotiation and Requirements Volatility

### Why this section is here

The spiral requirements model reserves an explicit axis for resolving **requirements conflicts** before freezing a baseline, and distinguishing **enduring** invariants from **volatile** parameters lets QA lock architecture without prematurely freezing tunable thresholds.

### Draft Content

**3.1. Open P0 Conflicts Requiring Negotiation Before the Freeze**

| Conflict ID | Tension Found Across Specs | Proposed Resolution for QA Sign-Off | Freezing Artifact | Status |
| --- | --- | --- | --- | --- |
| **NEG-01** | `final_report.md` assigns opt-in `QC-4` (`E↔K`, `R↔J`) to Act II (`L13` / P2), while `Documentation.md` and `Architecture.md` place Stock vs. `QC-4` selection in Day-1 Onboarding (`L1` / Phase 1) | Defer `QC-4` to **Phase 3 / Act II (`L13`)** to avoid doubling the Phase 1 onboarding and test matrix; ship Stock QWERTY only in Phase 1 (maintainer may override via ADR) | ADR-006 (or ADR-003 addendum) + `parameters.toml` | **Decision needed** |
| **NEG-02** | Keeping `Space-cycle` as an *opt-in* preference on an unfolded low-confidence bar re-introduces the Audit 1 deadlock: pressing `Space` reflexively to accept Rank #1 overwrites it with Rank #2 | **Option A (QA recommended):** remove `Space-cycle` entirely (`Tab`/`Shift+Tab` at `L3–L7`, `R-Op1–4` at `L8+`). **Option B:** keep it *opt-in* only with an explicit non-`Space` confirm key (e.g., `Enter`) for Rank #1 | ADR-001 + `spec/conformance/` | **Decision needed** |
| **NEG-03** | `docs/Improvements.md` still retains overruled ideas (55–60 ms scalar overlap threshold, auto-fetching `README.md` from GitHub, forcing `Space`-held `CL2` while OFF, retroactive `N-1` rewrites, `azúcar → zur`) | Move `docs/Improvements.md` to `docs/archive/Improvements_historical.md` with a *DEPRECATED* banner; fix stale relative links in `README.md` and `docs/audit/` | P0 hygiene PR + CI link checker | **Agreed / Pending PR** |
| **NEG-04** | Constants and licensing contracts remain planned rather than committed (`parameters.toml`, `DATA_LICENSES.md`, ADRs) | Block creation of `packages/engine` until those P0 artifacts exist in the repo | `spec/schemas/parameters.toml` + `DATA_LICENSES.md` + ADRs 001–005 | **Blocked / P0**

 |

**3.2. Enduring vs. Volatile Requirements**

* **Enduring (frozen at P0 sign-off; changing them requires a new ADR or contract PR):** pure `SB-C` (`Space`) delimiter behavior, 3-paradigm split (`1–3` chars excluded from `CL1`), Spanish `H`/`Ñ` purity and Law 1 preservation (`candidate[0] == word.root[0]`), single-register `u64` layout, *1 operator = 1 morpheme family* for `R-Op1–4`, Waiting Mode (no raw garbage injection on zero match), Hexagonal architecture with native OS IMEs on Track B, and default zero-background-network privacy posture.

* **Volatile (tunable during Phases 0–3 via `parameters.toml` or data PRs without rewriting ADRs):** calibrated defaults for `onset_cap`, `Δt_up`, and `shared_hold_ratio` after human trials; 3-gram + POS weights; exact `SB-L+1` (top ~26) and `SB-R+1` (top ~20–24) word lists; default process blocklist entries; UI copy and level-readiness thresholds.

---

## 4. Functional Requirements Specification (`RF`)

### Why this section is here

Following Sommerville's **verifiability** rule and UTPL's requirement-granularity guidance, each functional requirement is atomic, uniquely numbered, and written as **[Precondition / Constraint] → [Observable Result + Measurable Qualifier]**, folding critical edge cases directly into the contract.

### Draft Content

| ID | Title | Verifiable Specification (Constraint → Result + Qualifier) | Traceability |
| --- | --- | --- | --- |
| **RF-01** | Pure `SB-C` (`Space`) & Lateral-Thumb `CL2` | **Whenever** `QC` operates in `QQ` or normal flow (and at all times when `QC = OFF`), pressing `Space` **must** commit the active word and emit a space with `0 ms` extra buffering target, without triggering `CL2` or overwriting a Rank #1 word. `CL2` triggers strictly via `SB-L` or `SB-R`. | B2, ADR-001 |
| **RF-02** | `P1` Hygiene (`event.repeat`, watchdog, `DHM`) | **Given** an event in an editable field, `P1` **must** ignore self-injected events (`LLKHF_INJECTED` or OS equivalent) and OS key-repeat events (`event.repeat == true`), set word boundaries strictly on `Space↓`, snapshot held letters into `DHM` until `KeyUp`, and enforce a **4,000 ms** stuck-key watchdog reverting stuck keys cleanly to `QQ` (clarify exemption or inclusion of intentional `pinned_thumb` holds in ADR-001). | B1, QA edge case |
| **RF-03** | Mid-Word Caret Boundary Check | **After** a pointer click or cursor-navigation key, adapters **must** inspect the character immediately preceding the caret where exposed by the platform; if it is non-whitespace (not start-of-field, space, or newline), the word buffer **must** remain dirty until the next `Space↓`, preventing mid-word `CL1` misfires. | B1, QA edge case |
| **RF-04** | `P2` Dual-Edge Impulse & Release Coherence | **Only** at a clean word start (`DHM == 0`), `P2` **must** classify an onset as a `CL1` candidate only when all four checks pass: `Δt_down ≤ onset_cap`, `shared_hold_ratio ≥ 0.65`, `Δt_up ≤ 36 ms + 0.5·poll_ms`, and whole-word release coherence (`K3↓ ≤ K1↑`). Any failure routes sequentially to `QQ`. | B1, `test_kinematics_rollover.py` |
| **RF-05** | `u64` Contract & `< 12 ms` Jitter Union | `CL1` encoding **must** use the single-register `u64` schema (`K1`: bits 0–7; Body: 8–34; Nuclear V: 35–39; Terminal V: 40–44; Diacritic/Case: 45–47; Ops/Thumbs: 48–63). **If** ` | t(K1) - t(K2) | < 12 ms`,`P3` **must** union candidates for `(K1, mask)` and `(K2, mask)` and rank them contextually; when `Δt ≥ 12 ms`,`K1` is strictly enforced. Global unanchored fallback is prohibited. | S4, ADR-004 |
| **RF-06** | Spanish Diacritics, `H`/`Ñ` Purity & Law 1 | **In** the `es` profile, `H` and `Ñ` **must** carry `0` operator bits. Diacritic triplets (*termino / término / terminó*) **must** resolve to distinct `u64` keys via: (1) `P3` syntactic tilde rules, (2) pre-chord `´` acute flag (**Bit 45**), and (3) `R-Op3` Past (**Bit 50**, from `L8`). Compiler pruning **must** reject candidates where `candidate[0] != word.root[0]` (e.g., *azúcar* produces `aur`/`acr`, not `zur`). | S1, S2, H1, ADR-005 |
| **RF-07** | Zero-Match Waiting Mode & Atomic Undo | **If** a valid `P2` candidate matches zero active `4+` lexicon entries, the engine **must not** inject raw consonant fragments; it **must** hold keys in pre-edit *Waiting Mode* until refined with a vowel, selected, or dismissed via `Esc`. `Ctrl+Z` and solo `SB-L` tap (`L5+`) **must** revert the last committed chord atomically. | H3, B4 |
| **RF-08** | Contraction-Safe `R-Op1–4` Operators | **From** `L8+`, each role-bound `R-Op1–4` key **must** represent exactly one morpheme family (`Bit 48` Plural, `Bit 49` Progressive, `Bit 50` Past, `Bit 51` Nominalizer) and exclude `,` and `.`. **During** sequential fast typing of contractions or hyphenated words (`don't`, `it's`, `we're`), `'` and `-` **must** pass `P2` as literal punctuation without triggering suffixes. | S2, QA edge case |
| **RF-09** | `level_cap` Isolation & Popup Yielding | **At** any locked `level_cap = N`, keys exclusive to levels `> N` **must** pass through untouched to the OS. When the `L3+` ambiguity bar is unfolded, `Tab`/`Shift+Tab` **must** yield whenever an editor/browser autocomplete popup is detected (explicit signals such as `aria-expanded="true"`, `aria-activedescendant`, plus a manual bypass hotkey when undetectable). | B2, M3, QA edge case |
| **RF-10** | Unicode `NFC` & Extended Grapheme Hygiene | All emitted text **must** be normalized to Unicode **NFC**. Any `deleteCount` used by undo or non-IME fallback rewrites **must** be computed in extended grapheme clusters (e.g., `unicode-segmentation`) to avoid off-by-one drift on accents and emoji. | Risk #8 (`final_report.md`)

 |

---

## 5. Interface Requirements Specification (`RI`)

### Why this section is here

Separating external boundary contracts (browser DOM, native OS IMEs, codegen, and file formats) from pure domain logic keeps coupling low and makes Track A platform risks explicit before implementation.

### Draft Content

* **RI-01 — Track A Adapter (Web Playground & MV3 Extension):** Activates strictly inside `<input>`, `<textarea>`, and `[contenteditable]` elements while skipping `password`, OTP, `autocomplete="cc-*"` fields, and user/default URL blocklists (`mail.google.com`, `github.com`, Notion, etc.). A pre-scaffold operational spike must verify: (a) mapping Spanish dead key `´` despite browsers reporting `event.key === "Dead"` (via layout-aware `event.code` + modifiers); (b) reliable `preventDefault()` interception of `SB-L` (`Alt` on Win/Linux, `Option` on macOS) without triggering browser menus or native Unicode dead keys (`å`, `ç`); and (c) an injection strategy that avoids breaking controlled React/ProseMirror state or `Ctrl+Z` history.
* **RI-02 — Track B Adapters (Native OS IMEs & Tauri Control Center):** Windows (`TSF`), macOS (`IMKInputController`), and Linux (`IBus`/`Fcitx5` on Wayland and X11) link `packages/engine` natively in-process; Tauri 2.0 hosts the Control Center only (zero keystroke hot-path IPC). Bindings: Win/Linux = `Left Alt (VK_NONAME)` / `Space` / `Right Alt` (on `AltGr` layouts, `SB-R` defaults to `Right Ctrl`/`Menu`, or omits `Q`/`E` with per-letter pass-through); macOS = `Left Option` / `Space` / `Right Cmd` (leaving `Left Cmd` untouched for OS shortcuts).
* **RI-03 — Single-Source Codegen Contract (`SSOT`):** `spec/schemas/parameters.toml` defines canonical parameter names, types, default values, `min`/`max` bounds, `user_visible`, `display_name`, and the bilingual glossary. `packages/engine/build.rs` generates `registry.rs`, TypeScript definitions, and documentation tables; CI rejects drift between TOML and generated outputs.
* **RI-04 — Storage & Interchange Formats:** `TOML` for configuration and `parameters.toml`; `JSONL` for user `CL2`/macro packs, community sharing, and `spec/conformance/*.jsonl` fixtures; `fst` + packed binary trie for runtime 50k lexicons and LMs (no JSONL parsing on startup lookup).

---

## 6. Non-Functional Requirements and Constraints (`RNF`)

### Why this section is here

Quality attributes are stated with measurable budgets, binary checks, or explicit phase gates instead of vague adjectives like *"fast"* or *"secure"*, matching standard Requirements Engineering validation guidance.

### Draft Content

| ID | Category | Quantifiable Target / Constraint | Phase / Gate |
| --- | --- | --- | --- |
| **RNF-01** | **Accuracy** | On held-out 50k conversational sentence benchmarks (separate from frequency-prior tuning fixtures), `CL1` + `P3` must reach **Top-1 ≥ 94% (EN)** and **Top-1 ≥ 92% (ES)** before exiting Phase 0. | Phase 0 Gate |
| **RNF-02** | **Performance / Latency** | Engineering targets: native IME hot path (`KeyUp → IME update`) **< 2 ms**; pre-edit `KeyDown` visual lag **0 ms**; `P3` 3-gram + POS LM **2–15 MB RAM**, **< 0.5 ms CPU**; OS input-language profile switch **< 50 ms**. | Phase 0–2 targets |
| **RNF-03** | **Reliability / False Positives** | In live-typist trials (60–110 WPM), accidental `CL1` triggers during normal `QQ` typing must stay **< 0.5%** (< 1 misfire per 200 words). On ~67 Hz BT keyboards above 110 WPM, `onset_cap` widens (~36 ms) to mitigate the modeled 74.25% recall drop. | Phase 1 Gate |
| **RNF-04** | **Security & Privacy** | **0 outbound background network packets** at startup/idle (`README.md` bundled offline; manual update button only). `SB` holds **hashed word IDs + lengths** only (~6 tokens, current sentence), applies `ZeroizeOnDrop`, and flushes/bypasses on password fields (`IsPassword`, `AXSecureTextField`, `ATK_ROLE_PASSWORD_TEXT`). Optional stats remain strictly local and opt-in (no typed text). | Security review + packet test |
| **RNF-05** | **Portability** | `R-Op1–4` presets free of letter, dead-key, `,`, and `.` conflicts across **6/6 layouts** (`US-ANSI`, `ISO-ES`, `LATAM`, `AZERTY`, `QWERTZ`, `Dvorak`), documenting `<` as the left-hand 4th slot on `QWERTZ`. | Phase 0 CI |
| **RNF-06** | **Legal / Licensing** | `DATA_LICENSES.md` explicitly separates **Apache-2.0** source code from data bundles (`wordfreq` CC BY-SA 4.0, SymSpell EN bigrams MIT, Wikipedia/OpenSubtitles/SUBTLEX attribution). | Blocker P0 |
| **RNF-07** | **Usability / Workload** | Single-line collapsed live status bar (Row 3 excluded from active typing). Pre-registered Phase 3 study with **8–12 participants** over 10 sessions measuring net WPM, real-word errors, and **NASA-TLX** workload. | Phase 1 / Phase 3

 |

---

## 7. QA Validation Plan, Traceability Matrix (RTM), and Sign-Off

### Why this section is here

Gottesdiener's V&V mapping, Sommerville's validation criteria, and UTPL's peer-review / prototype / acceptance-test table establish that every frozen requirement already has a concrete pass/fail test before production coding begins.

### Draft Content

**7.1. QA Static Inspection Checklist**

QA marks `YES / NO` on each criterion prior to approving the freeze:

* [ ] **Validity:** Does each requirement serve a verified user need rather than leftover draft scope?
* [ ] **Consistency:** Are `NEG-01` (`QC-4` `L1` vs. `L13`), `NEG-02` (`Space-cycle`), and `NEG-03` (`docs/Improvements.md` archival) resolved with no contradicting text?
* [ ] **Completeness:** Are all 8 runtime edge cases specified (mid-word click, controlled DOM/React rewrite, browser `Alt`/`Option`, `event.repeat` + 4,000 ms watchdog, `event.key === "Dead"`, `Space-cycle`, autocomplete popup signals, and contraction/hyphen rollover)?
* [ ] **Realism:** Are measured figures, synthetic estimates, and unbenchmarked targets clearly distinguished, with unsupported slogans removed?
* [ ] **Verifiability:** Can every `RF`/`RI`/`RNF` be executed as a binary `PASS`/`FAIL` check or threshold gate?
* [ ] **Non-redundancy & Traceability:** Does each requirement appear once with a unique ID tied to an ADR and verification method?

**7.2. P0 Contract Requirements Traceability Matrix (RTM)**

| Req. ID | P0 / Design Artifact | Test Level | Test Case / Fixture / Prototype (`spec/conformance/*.jsonl`) | Go / No-Go Criterion |
| --- | --- | --- | --- | --- |
| `RF-01` | ADR-001 + `parameters.toml` | Unit / System | `tc_space_pure.jsonl`: `wk → Space` = `"week "`; `QC=OFF` = 0 interception | Pass |
| `RF-02` | ADR-001 + `P1` FSM | Unit / Integration | `tc_p1_hygiene.jsonl`: `event.repeat`, `LLKHF_INJECTED`, 4,000 ms watchdog vs. `pinned_thumb` | Pass |
| `RF-03` | ADR-002 + Adapters | Integration | `tc_midword_caret.jsonl`: click inside `"hola"` + fast rollover emits no `CL1` before `Space↓` | Pass |
| `RF-04` | `parameters.toml` + `P2` | Simulation / Acceptance | `test_kinematics_rollover.py` (Phase 0) + human trial 60–110 WPM (Phase 1) | `< 0.5%` live FP |
| `RF-05` | ADR-004 | Unit | `test_bitmask_contract.py` + `tc_jitter_anagram.jsonl` (`rd`/`dr` at `Δt = 8 ms` vs. `15 ms`) | 24/24 + Pass |
| `RF-06` | ADR-005 + `laws.py` | Unit / CI | 3 distinct masks for `termino`/`término`/`terminó`; `azúcar → aur/acr`; `mch`/`nch`/`nñ` intact | Pass |
| `RF-07` | ADR-003 + `P3` FSM | Unit / System | `tc_waiting_mode.jsonl`: zero match stays in pre-edit; `Esc` clears; `SB-L` reverts chord | Pass |
| `RF-08` | ADR-005 + `R-Op1–4` | Unit / CI | `tc_contractions_rop.jsonl`: `don't`, `it's`, `we're`, ES hyphenation without suffix trigger | Pass |
| `RF-09` | ADR-001 + `level_cap` | System / Manual | Compatibility check: VS Code Copilot, Gmail Smart Compose, Slack `@`, Notion `/`, `level_cap=3` | No stolen keys |
| `RF-10` | `packages/engine` | Unit | `tc_unicode_nfc.jsonl`: NFD inputs, accents, emoji → exact grapheme `deleteCount` | `0` off-by-one errors |
| `RI-01` | Track A Spike (2 days) | **Operational prototype** | Throwaway HTML/MV3 PoC: `Alt`/`Option`, `Dead`, React `[contenteditable]` + `Ctrl+Z` | Feasibility confirmed |
| `RNF-01` | `compiler/` + LM | **Phase 0 Gate** | Held-out 50k sentences (SUBTLEX/OpenSubtitles/Wikipedia) + RAM/CPU benchmark | `≥ 94%` EN, `≥ 92%` ES |
| `RNF-04` | Security review | Audit + Packet test | Startup network capture + `ZeroizeOnDrop` + password field bypass | `0` packets / `0` leaks |
| `RNF-05` | `test_ergonomics_qwerty.py` | Static CI | 6 layouts (`US/ES/LATAM/AZERTY/QWERTZ/Dvorak`) | 6/6 Pass |
| `RNF-06` | `DATA_LICENSES.md` | Legal / CI | Inventory separating Apache-2.0 vs. CC BY-SA 4.0 / MIT | Signed in P0

 |

**7.3. Exit Criteria (48-Hour P0 Freeze Sign-Off) and Change Control**

The P0 Contract Freeze is cleared—authorizing **Phase 0 (`compiler/`)** and the **2-day Track A spike**, while holding full Rust/Tauri/IME scaffolding behind Phase 0/1 gates—once:

1. `NEG-01` and `NEG-02` have signed decisions resolving `QC-4` placement and `Space-cycle`.
2. `spec/schemas/parameters.toml`, `docs/adr/001`–`005` (plus the `QC-4` decision), `DATA_LICENSES.md`, and `docs/qa/P0_CONTRACT_SRS.md` (`v1.0`) are committed.
3. `docs/Improvements.md` is archived and the Markdown link checker passes in CI.
4. **Post-freeze change control:** Changes to **enduring** requirements require a new ADR or contract PR assessing impact on `parameters.toml`, `spec/conformance/*.jsonl`, and Phase 0/1 gates; **volatile** parameters are updated via PR on `parameters.toml` with test evidence.

| Role | Decision (`APPROVED / NEEDS CHANGES / REJECTED`) | Date | Signature / Note |
| --- | --- | --- | --- |
| Maintainer / Requirements Lead | `PENDING` | `____-__-__` | Resolve `NEG-01`, `NEG-02`, and `RF-02` |
| QA Engineer | `PENDING` | `____-__-__` | Static inspection §7.1 + RTM §7.2 |

---

## 3 Decisions Needed to Finalize `v1.0`

Reply with your call on these three open items so I can lock `v1.0` (and draft `spec/schemas/parameters.toml` plus the initial `.jsonl` fixtures next):

1. **`NEG-01` (`QC-4`):** Keep `QC-4` (`E↔K`, `R↔J`) deferred to **Act II / `L13` (Phase 3)** for a simpler MVP, or include it in **Day-1 Onboarding (`L1` / Phase 1)**?
2. **`NEG-02` (`Space-cycle` opt-in):** Remove `Space-cycle` permanently (using only `Tab`/`Shift+Tab` and `R-Op1–4`), or retain it opt-in with an explicit non-`Space` confirm key (e.g., `Enter`) for Rank #1?
3. **`RF-02` (4,000 ms watchdog vs. `pinned_thumb`):** Should the 4,000 ms stuck-key timeout reset **only** alphanumeric keys (sparing intentional `SB-L`/`SB-R` holds while thinking), or release `SB-L`/`SB-R` too?

---
