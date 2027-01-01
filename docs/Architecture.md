# QwertyChords — System Architecture Specification

> **Canonical Engineering Architecture Baseline**  
> **Architecture Style:** Hexagonal (Ports & Adapters) · Pure-Rust Domain Core (Native + WASM) · **Two-Track Platform Delivery** (Web/MV3 Extension + Native OS IMEs)  
> **Authoritative Baseline:** Synthesized from [`docs/reconciliationAudit/final_report.md`](./reconciliationAudit/final_report.md)  
> **Repository Status:** Specification & stdlib verification phase (`0` lines of production Rust, TypeScript, React, or compiler code exist yet).  
> **Metric Integrity Rule:** Every quantitative claim is tagged as **`[Empirically Measured]`**, **`[Modeled / Analytical Estimate]`**, or **`[Engineering Target]`**.

---

## 1. Hexagonal Architecture & Two-Track Platform Topology

Rather than relying on global keylogger-style OS hooks (`WH_KEYBOARD_LL` / `CGEventTap` / `evdev`), blind synthetic backspaces, and floating caret-chasing WebViews—which fail on Wayland, risk antivirus/EDR quarantine, break password fields, and corrupt editors—QwertyChords pairs **one pure-Rust domain core** (`packages/engine`, zero UI/OS dependencies) with **two official platform tracks**:

* **Track A (MVP):** Rust compiled to **WASM** inside the **Web Playground** (`apps/web`) and **Manifest V3 Browser Extension** (`apps/extension`).
* **Track B (Full Desktop):** Native Rust linked directly into each OS's official **Input Method Editor (IME)** API (`TSF`, `InputMethodKit`, `IBus`/`Fcitx5`), paired with a **Tauri 2.0 Pastel Music Control Center** (`apps/desktop`)—keeping WebView IPC completely off the keystroke hot path.

```mermaid
flowchart LR
    subgraph Driving["Driving Adapters (Input)"]
        A1["Web DOM & MV3 Extension\n(Editable Fields -> WASM)"]
        A2["Windows TSF IME\n(Native Rust)"]
        A3["macOS IMKInputController\n(Native Rust)"]
        A4["Linux IBus / Fcitx5 IME\n(Wayland & X11)"]
        A5["Tauri 2.0 Control Center\n(Settings & Onboarding IPC)"]
    end

    subgraph InPorts["Input Ports"]
        IP1["IKeyInputPort\n(KeyDown/Up, Focus, Toggle)"]
        IP2["IConfigControlPort\n(level_cap, Presets, Packs)"]
    end

    subgraph Core["Domain Core (packages/engine — Pure Rust)"]
        FAC["QwertyChordsEngine\n(Application Facade)"]
        P1["P1: KeyHygiene\n(Space↓, DHM, SB-L/R, Watchdog)"]
        P2["P2: KinematicsFsm\n(Word-Start, Dual-Edge, Pre-Edit)"]
        P3["P3: ContextResolver\n(u64 Lookup, 3-Gram+POS, Tilde, Waiting Mode)"]
        SB["ShadowContextBuffer\n(ZeroizeOnDrop Hashed Ring)"]
        REG["Generated registry.rs\n(from parameters.toml)"]
        UI_P["StatusBarProjector\n(1-Line Bar / 3-Row Explorer)"]
    end

    subgraph OutPorts["Output Ports"]
        OP1["IImeCompositionPort\n(Pre-Edit, Commit, Undo)"]
        OP2["IStatusBarPort\n(Collapsed / Unfolded Tie)"]
        OP3["ILexiconLmPort\n(fst + Packed Binary Trie)"]
        OP4["IUserPackPort\n(.jsonl Custom Packs)"]
        OP5["IConfigPort\n(TOML Settings)"]
    end

    subgraph Driven["Driven Adapters (Output)"]
        D1["Browser DOM / Pre-Edit Emitter\n(NFC Graphemes)"]
        D2["OS IME Composition Surface\n(TSF / IMK / IBus Atomic Update)"]
        D3["Control Center UI (packages/ui)\n(Onboarding + 5 Tabs; NO Floating WebView)"]
        D4["Compiled Lexicon & LM Store\n(50k fst + 3-Gram/POS, 2–15 MB)"]
        D5["Local .jsonl Pack Store\n(Custom CL2 & Macros)"]
        D6["TOML Config Store\n(Offline Bundled README)"]
    end

    A1 --> IP1
    A2 --> IP1
    A3 --> IP1
    A4 --> IP1
    A5 --> IP2
    IP1 --> FAC
    IP2 --> FAC
    FAC --> P1
    P1 --> P2
    P2 --> P3
    FAC --> SB
    FAC --> REG
    FAC --> UI_P
    P3 --> OP3
    P3 --> OP4
    FAC --> OP1
    UI_P --> OP2
    FAC --> OP5
    OP1 --> D1
    OP1 --> D2
    OP2 --> D3
    OP3 --> D4
    OP4 --> D5
    OP5 --> D6
```

### 1.1. Ports & Adapters Boundary Summary

| Architectural Layer | Responsibility | Planned Implementations |
| :--- | :--- | :--- |
| **Driving Adapters (Input)** | Capture physical scan codes, logical characters, microsecond timestamps, OS input-language locale, and editable/password focus state; filter injected events. | `apps/web` DOM listener, `apps/extension` MV3 content script, Windows `TSF`, macOS `IMKInputController`, Linux `IBus`/`Fcitx5`, Tauri Control Center IPC |
| **Domain Core (Pure Rust)** | Zero UI/OS deps; compiles natively and to WASM. Executes `P1 → P2 → P3`, `level_cap` pass-through isolation, `u64` encoding/lookup, `ZeroizeOnDrop` `SB`, and `LiveSurfaceState` / 3-row explorer projection. | `packages/engine` (`qwertychords-engine`) |
| **Driven Adapters (Output)** | Atomic IME pre-edit composition updates, NFC grapheme commits/undo, caret-native candidate strip (via Native OS IMEs on desktop), memory-mapped `fst`/trie lexicon + LM lookup, `.jsonl` custom pack I/O, and `TOML` settings. | DOM emitter, `TSF`/`IMK`/`IBus` composition surfaces, `packages/ui` (see [`docs/UI.md`](./UI.md)), `fst` + binary trie store, `.jsonl` pack manager, `TOML` config store |

### 1.2. Two-Track Platform & OS IME Comparison

| Platform Track | Surface / API | Architectural Guarantees Delivered Automatically | Known Scope Caveat |
| :--- | :--- | :--- | :--- |
| **Track A — Web Playground** | `apps/web` (Vite + React + WASM) | Zero-install onboarding (`P25/P50/P90`), `2KRO`/Hz matrix probe, Delta Drills, 3-row explorer. | Browser sandbox only. |
| **Track A — Browser Extension** | `apps/extension` (Manifest V3 + WASM) | Zero system permissions; activates **only** inside `<input type="text">`, `<textarea>`, `[contenteditable="true"]` (never `password`, `one-time-code`, `cc-*`); per-URL allow/blocklist (`mail.google.com`, `github.com`, `x.com`, `youtube.com`). | **Google Docs canvas caveat:** `docs.google.com` uses a custom canvas + hidden iframe target rather than standard `[contenteditable]`, requiring a dedicated Docs iframe/`beforeinput` bridge or deferral to Track B Native OS IMEs. |
| **Track B — Windows 10/11** | **Text Services Framework (`TSF`)** | Native caret tracking across Chrome/VS Code/Office/Terminals, atomic inline composition (zero synthetic backspaces), UAC safety, **zero keylogger/EDR flags**. | Requires Track B installer + signing. |
| **Track B — macOS** | **`InputMethodKit` (`IMKInputController`)** | Native caret-following candidate window, inline pre-edit, automatic `Secure Input` password bypass, zero Accessibility/Input Monitoring popups. | Must keep `Left Cmd` 100% OS-native (`SB-L = Left Option`, `SB-R = Right Cmd`). |
| **Track B — Linux (Wayland & X11)** | **`IBus`** *(or **`Fcitx5`**)* | Native Wayland compositor caret placement, zero root privileges, Electron/GTK/Qt/terminal support. | Must respect XKB level-3 `AltGr` keys on `es/latam/de/fr`. |
| **Control Center (Desktop)** | **Tauri 2.0** (`apps/desktop`) | Pastel music-inspired light/dark shell (`Onboarding` + 5 tabs: `Playground`, `General`, `ChordsL1`, `ChordsL2`, `Preferences`), right slide-over offline `README.md` drawer, `.jsonl` pack manager. | **`NO_FLOATING_WEBVIEW`:** Zero hot-path IPC; never renders live desktop typing overlays. |

---

## 2. Core Engine Pipeline (`P1 → P2 → P3`), Safety & Coexistence

### 2.1. Input Hygiene, Virtual 3-Split Mapping & Coexistence

* **Immediate OS Modifier Bypass:** Combinations involving `Ctrl`, `Win`/`Super`, macOS `Left Cmd`, or `Alt+Tab`/`Alt+F4`/`Alt+Arrows` pass through with zero buffering.
* **OS-Safe Virtual 3-Split (`SB-L` / `SB-C` / `SB-R`) Bindings:**
  * **Windows / Linux (US & non-`AltGr`):** `SB-L = Left Alt` (`VK_NONAME`/`0xFF` suppresses Windows menu-bar focus hijacking) · `SB-C = Space` · `SB-R = Right Alt`.
  * **macOS:** **`SB-L = Left Option`** · `SB-C = Space` · **`SB-R = Right Cmd`** (leaves **`Left Cmd`** 100% OS-native!).
  * **JIS Keyboards:** `Muhenkan` / `Space` / `Henkan`.
  * **Physical Split-3 Spacebar (`L1` Onboarding or `L12`):** Maps 1-to-1 onto QMK/VIA 3-switch split-spacebars (`2.25u + 1.25u + 2.75u`). Existing Split-3 owners can enable this at `L1` Onboarding to avoid any later `~1.5u` thumb-reach shift.
* **International `AltGr` Shield (`[Empirically Measured]`, [`test_ergonomics_qwerty.py`](./reconciliationAudit/tests/test_ergonomics_qwerty.py)):**
  * Linux XKB (`/usr/share/X11/xkb/symbols/`) assigns level-3 `AltGr` symbols to **`26/26` letter keys** on `es(basic)`, `latam(basic)`, `de(basic)`, and `fr(basic)` (including `q→at`, `e→EuroSign`), vs. `0/26` on `us(basic)`.
  * Windows hand-encoded maps show `0/24` top EN/ES `2`-char words use `q`, whereas ES has `3/24` `e`-initial `2`-char words (`el, en, es`) colliding with `ISO-ES` `AltGr+E → €`.
  * **Contract:** On `AltGr` layouts, `SB-R` defaults to **`Right Ctrl` or `Menu`**. If a user explicitly binds `SB-R = AltGr`, the engine excludes `Q` and `E` from `SB-R+1` (routing `el/en/es` to `QQ`/`SB-L`), preserves `100%` native `AltGr + number/punctuation`, and exposes per-letter pass-through toggles.
* **Role-Based Non-Dead Punctuation Presets (`R-Op1–4`, `L8+`):** Legacy fixed US scan codes passed only **`1/6`** layouts (`ISO-ES`, `LATAM`, `AZERTY`, `QWERTZ`, and `Dvorak` collided with letters/dead keys). Reconciled role-based presets pass **`6/6`** with zero letter, dead-key, `,`, or `.` conflicts (`[Empirically Measured]`, hand-encoded maps):
  * `US-ANSI`: `[; ' [ ]]` · `ISO-ES`: `[+ - ' ¡]` · `LATAM`: `[+ { } -]` · `AZERTY`: `` `[) = $ *]` `` · `QWERTZ`: `[+ # - <]` *(XKB `de(basic)` exposes only `3` right-hand candidates `[+ # -]`; `<` sits on the left-hand ISO `<LSGT>` key unless rebound)* · `Dvorak`: `[- = / \]`.
  * CI fails if any preset maps to a letter, dead key, `,`, or `.`. **`´`** is never bound to `R-Op1–4` (`´ + vowel` remains native in `QQ`; `´ + chord` sets `Bit 45`).
* **Permanent `level_cap` Isolation & Monotonic Superset Invariants:** At `level_cap = N`, all keys assigned strictly to levels `> N` bypass interception completely. Exception: at `L3+` (persisting through `L8–L14` alongside `R-Op1–4` direct picks), `Tab`/`Shift+Tab` is intercepted **only while the low-confidence status bar is unfolded** (without flushing `SB`) and yields automatically whenever an IDE/browser autocomplete popup is open. Every progression step satisfies **`Level N ⊂ Level N+1`**: no learned `QQ` word, `CL1` stem, `Tab` tie-breaker, or `CL2` chord is invalidated by advancing.
* **Global OFF Purity:** When `QC` is toggled OFF, `Space` (`SB-C`) experiences **`0` interception** (`100%` pass-through). Users who want macros while `QC` is off can opt into a separate *"Macros-Only (`SB-L + 3`)"* toggle (`macrosOnlySbl`).
* **Coexistence Controls:**
  * **Default Process & URL Blocklists:** Excludes terminals, game executables, remote desktop viewers, and bare-key web apps (`mail.google.com`, `github.com`, `x.com`, `youtube.com`).
  * **Modal Editor Safe Mode (Vim / Helix / evil-mode):** Pressing `Esc` auto-pauses `QC` until an insert-mode trigger (`i`, `a`, `o`) or toggle hotkey re-arms it.
  * **Grammarly / Autocorrect Coexistence:** Offers a *"Suggestion-Only"* compatibility mode; native IMEs handle CJK coexistence, screen readers (NVDA/VoiceOver), and atomic `Ctrl+Z` undo grouping automatically.
  * **Bilingual Profile Sync:** MVP binds the active `QC` locale (`en`/`es`) directly to the **OS keyboard input language toggle** (`Win+Space` / `Ctrl+Space`, switching in `< 50 ms` `[Engineering Target]`). Simultaneous blended `en+es` code-switching is scoped to Phase 3 / P2.

### 2.2. Temporal & Contextual State Machine (`P1 → P2 → P3`)

The legacy `SPACE_PENDING` (`150 ms` `Space`-hold) state, scalar `25 ms` overlap timer, raw-consonant fallback, and global unanchored `u64` fallback are **retired**.

```mermaid
flowchart TD
    EV["Normalized KeyStroke\n(scan code, char, timestamp_us)"] --> G{"QC ON & Editable?\nNot Password / Injected / Blocklist"}
    G -->|"No"| NAT["NATIVE_BYPASS"]
    G -->|"Yes"| P1["P1: KeyHygiene\nEdge-trigger Space↓ · Snapshot DHM\n4000 ms stuck-key watchdog"]
    P1 --> T{"SB-L or SB-R Held?"}
    T -->|"Yes"| CL2["CL2_CAPTURE\n(SB-L+1/2/3, SB-R+1/2, or solo undo tap)"]
    T -->|"No"| P2{"P2: Word-Start & Dual-Edge\nClean buffer & DHM == 0?\nΔt_down ≤ onset_cap · Ratio ≥ 0.65\nΔt_up ≤ 36+0.5·poll · K3↓ ≤ K1↑"}
    P2 -->|"No"| QQ["QQ_PASSTHROUGH\n(0 ms visual lag)"]
    P2 -->|"Yes"| LK{"Active 4+ Lexicon?\n(|t(K1)-t(K2)| < 12 ms unions K1/K2)"}
    LK -->|"0 Matches"| WM["WAITING_MODE\n(Hold raw keys in IME pre-edit;\nadd vowel, refine, or Esc -> QQ)"]
    LK -->|"1..n Matches"| P3["P3: Forward 3-Gram + POS LM\nPre-chord ´ · Syntactic tilde\nIW < P10 rollback · NFC output"]
    P3 --> PE["PRE_EDIT_ACTIVE\n(1-line bar collapsed unless tie)"]
```

```mermaid
stateDiagram-v2
    [*] --> IDLE_QQ
    IDLE_QQ --> PRE_EDIT_ACTIVE : P2 candidate chord (echo K1/K2 at 0 ms)
    IDLE_QQ --> CL2_CAPTURE : SB-L↓ or SB-R↓ (L5+)
    IDLE_QQ --> ESCAPED_QQ : One-Shot Toggle / Modal Esc
    ESCAPED_QQ --> IDLE_QQ : Space↓ (if AR=true) / Insert trigger / Toggle

    CL2_CAPTURE --> IDLE_QQ : Solo SB-L tap (Whole-Chord Undo) or CL2 Commit
    PRE_EDIT_ACTIVE --> WAITING_MODE : Active 4+ lexicon returns 0 matches
    WAITING_MODE --> PRE_EDIT_ACTIVE : Vowel / refinement matches lexicon
    WAITING_MODE --> IDLE_QQ : Esc (drop to QQ) or 4000 ms watchdog

    PRE_EDIT_ACTIVE --> TIE_UNFOLDED : P3 confidence < threshold
    PRE_EDIT_ACTIVE --> IDLE_QQ : Space↓ (commit + space) / Punct (LSA snap)
    TIE_UNFOLDED --> TIE_UNFOLDED : Tab/Shift+Tab (L3+, no IDE popup)
    TIE_UNFOLDED --> IDLE_QQ : R-Op1–4 pick (L8+) / Space↓ (commit active + space)
```

#### Dual-Edge Impulse Rules & Polling Presets

`P2` evaluates `CL1` strictly at a clean word start (`DHM == 0`) with:
* `Δt_down ≤ onset_cap(profile, poll_ms)` (base calibrated from personal `P25/P50/P90` onboarding + background EWMA drift)
* `shared_hold_ratio ≥ 0.65`
* `Δt_up ≤ 36 ms + 0.5 · poll_ms`
* **Whole-Word Release Coherence:** rejects any stroke where `K3↓ > K1↑`

| Polling Preset | Hardware Regime | Half-Poll Margin | `onset_cap` Range | Notes |
| :--- | :--- | :---: | :---: | :--- |
| **`Ultra-Fast`** | `1000 Hz` wired mechanical | `~0.5 ms` | `22.0–28.0 ms` | Lowest quantization noise; Act II `T2` recommended. |
| **`Fast`** | `125 Hz` standard USB laptop/wired | `+4.0 ms` | `26.0–32.0 ms` | Clean `100%` modeled chord recall. |
| **`Standard`** | `~67 Hz` Bluetooth low-profile | `+7.5 ms` | `29.5–35.5 ms` | **`> 110 WPM` BT caveat:** auto-widen to `~36 ms` (see below). |

**Synthetic Kinematic Rollover Verification — `[Modeled / Analytical Estimate]`** ([`test_kinematics_rollover.py`](./reconciliationAudit/tests/test_kinematics_rollover.py), `seed=42`, IKI-driven `4,000` `QQ` words + `2,000` chords/profile, `18%` active `4+` bigram density):

| Profile | Polling Regime | Onset Cap | `D1` (Old `25 ms`) | `D3` (Gate+`55 ms`) | `D4` (`P1+P2`) | `D5` (`+Lex`) | `D4/D5` Recall |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `60 WPM` | `1000 Hz` | `28.0 ms` | `9.90%` | `0.22%` | **`0.00%`** | **`0.00%`** | `100.00%` |
| `60 WPM` | `~67 Hz` (BT) | `35.5 ms` | — | — | **`0.00%`** | **`0.00%`** | `99.90%` |
| `90 WPM` | `1000 Hz` | `25.0 ms` | `38.65%` | `1.95%` | **`0.00%`** | **`0.00%`** | `100.00%` |
| `90 WPM` | `125 Hz` (USB) | `29.0 ms` | — | — | **`0.00%`** | **`0.00%`** | `100.00%` |
| `90 WPM` | `~67 Hz` (BT) | `32.5 ms` | — | — | **`0.07%`** | **`0.00%`** | `99.90%` |
| `120 WPM` | `1000 Hz` | `22.0 ms` | `57.65%` | `3.23%` | **`0.10%`** | **`0.00%`** | `100.00%` |
| `120 WPM` | `125 Hz` (USB) | `26.0 ms` | — | — | **`0.20%`** | **`0.03%`** | `100.00%` |
| `120 WPM` | `~67 Hz` (BT) | `29.5 ms` | — | — | **`0.18%`** | **`0.03%`** | **`74.25%`** |

> **Tuning & Bluetooth Disclosure:** An initial simulation run (`38/34/30 ms`, ratio `≥ 0.60`, generator clamp artifact) yielded `0.20% / 3.50% / 12.95%` `D4` FP at `60/90/120 WPM`, failing a `1%` threshold. After switching to IKI-driven timing and the tighter tuned gate above, modeled `D5` FP sits at `0.00%–0.03%`, **except** `120 WPM` on `~67 Hz` BT (`15 ms` bins) drops chord recall to **`74.25%`**. Fast BT typists (`> 110 WPM`) therefore widen `onset_cap` to `~36 ms` (protected by `D5` lexicon + `P3` `IW` rollback), and real-typist trials (`< 0.5%` FP) serve as the Phase 1 exit gate.

#### `P3` Forward-Only Context, Waiting Mode & Unicode Hygiene

* **`< 12 ms` Simultaneous Jitter Union:** When `|t(K1) - t(K2)| < 12 ms`, union `(K1, mask)` and `(K2, mask)` candidates ranked by `P3`. When `Δt ≥ 12 ms`, strictly honor `K1`.
* **Pruned Statistical 3-Gram + POS LM:** Developer target budget **`2–15 MB` RAM, `< 0.5 ms` CPU** (`[Engineering Target]`, unbenchmarked), restricted to **forward context (`w_{i-2}, w_{i-1} → w_i`)** inside uncommitted pre-edit. Retroactive `N-1` rewriting of committed words is **disabled by default**.
* **Zero-Match Waiting Mode:** Unmatched chords remain in IME pre-edit (never emitting raw consonant garbage) until the user refines/adds a vowel or presses `Esc` to drop to `QQ`.
* **Unicode `NFC` + Extended Grapheme Clusters:** Output strings normalize to Unicode **`NFC`**, and `deleteCount` (in non-IME fallback/undo) is computed in extended grapheme clusters via `unicode-segmentation` so combining marks and emoji never desync.

### 2.3. Privacy-Hardened Stateless Shadow Context Buffer (`SB`)

* **No Plaintext History in RAM:** `SB` stores a bounded ring buffer of **`~6` hashed word IDs + lengths + timestamps + `IW` gaps + `LSA` flag**, plus at most **one raw pre-rewrite Undo token** (active only for immediate `SB-L` tap / `Ctrl+Z` revert, cleared on commit/flush). Implements **`ZeroizeOnDrop`** to scrub memory on teardown.
* **Mandatory Auto-Flush Triggers:** Foreground `HWND`/focus change, any mouse click, navigation/edit keys (`Arrow`, `Home`, `End`, `PgUp`, `PgDn`, `Esc`, `Enter`), `Tab` *(when the status bar is collapsed; cycling while unfolded does **not** flush `SB`)*, `Ctrl+V/T/L/Tab`, ignored processes, or password fields.
* **Cross-OS Password Detection:** Checks `UIA_IsPasswordPropertyId` (`IsPassword = true` on Windows), `AXSecureTextField` (macOS), and `ATK_ROLE_PASSWORD_TEXT` (Linux), plus `<input type="password">`, `autocomplete="one-time-code"`, and `cc-*` in Track A.
* **Zero Network Traffic & Local-Only Stats:** Startup generates **`0` outbound packets**. `README.md` is bundled offline at build time, with an explicit manual *"Check for Docs Update"* button in `Preferences`. Optional quality diagnostics (`Top-1 %`, `FP %`, never typed text) are strictly **opt-in and local-only**.

### 2.4. Shared Pastel Music UI (`packages/ui` — see [`docs/UI.md`](./UI.md))

* **Aesthetic:** Sober pastel piano/accordion palette—**Light mode** (soft shadows) and **Dark mode** (soft radiance), zero harsh contrast, zero interior gradients.
* **Control Center Shell:** 2-column responsive shell + persistent top header (`LevelCapSelector`, `OSLanguageBadge`, `HelpDrawerTrigger`) + collapsed **right slide-over drawer** (offline build-time bundled `README.md`). Left sidebar holds `[MasterToggleSwitch, CustomizableGlobalHotkey, MacrosOnlySBLToggle]` and routes **`Onboarding`**, **`Playground`**, **`General`**, **`ChordsL1`**, **`ChordsL2`**, and **`Preferences`** (progressive-disclosure dimming where `unlock_level > level_cap`). `Playground` includes `CarouselStatusBar`, `TypingZone`, `ModeSwitcher` (`QwertyChords` / `Quick Tutorial / Level Drills` / `Test Your Keyboard`), and `UnifiedKeyboardPreview` (with toggleable translucent `HandsPreview` overlay).
* **Live Typing Surface (`NO_FLOATING_WEBVIEW`):** On desktop, live inline pre-edit (`SUBTLE_SOLID` high-confidence / `AMBER_DOTTED` low-confidence `P3` margin) and the collapsed 1-line candidate strip delegate strictly to Native OS IMEs (`TSF`, `IMK`, `IBus`/`Fcitx5`)—never a floating Tauri WebView.

---

## 3. Verified 64-Bit (`u64`) Bitmask Contract, Parameter Registry & Hybrid Storage

### 3.1. Single-Register `u64` Partition (`Bits 0–63`, Zero Overlap)

A native Rust unsigned 64-bit integer (`u64`) avoids JavaScript's signed Bit-31 pitfall and partitions bits `0..=63` exhaustively with zero overlap:

| Bit Range | Width | Field | Encoding Contract |
| :---: | :---: | :--- | :--- |
| **`0–7`** | `8` bits | `K1` Initial Anchor ID | `0` = unanchored · `1..=26` = `a..z` · `27` = `ñ` · `28..=31` = reserved extended graphemes |
| **`8–34`** | `27` bits | Unordered Root Body Set | `Bits 8..=33` = `a..z` · `Bit 34` = `ñ` (pure letter — zero operator collision) |
| **`35–39`** | `5` bits | Nuclear / First Non-Initial Vowel | `a, e, i, o, u` (EN monosyllable normalization maps `bat` & `bta` identically) |
| **`40–44`** | `5` bits | Terminal Vowel | `a, e, i, o, u` (ES gender/inflection & EN silent-`e`; `0` = wildcard on queries) |
| **`45–47`** | `3` bits | Diacritic & Case Flags | `Bit 45` = Pre-chord Acute (`´`) · `Bit 46` = `TitleCase` (`Shift`) · `Bit 47` = `ALL_CAPS` |
| **`48–51`** | `4` bits | Unified `R-Op1..R-Op4` | `48` Plural (`-s/-es`) · `49` Prog (`-ing/-ando/-iendo`) · `50` Past (`-ed/-ó/-ado/-ido`) · `51` Nom (`-tion/-ment/-ción`) |
| **`52–54`** | `3` bits | Thumb / Prefix State | `Bit 52` = `SB-L` · `Bit 53` = `SB-R` · `Bit 54` = Bound Prefix chaining |
| **`55–63`** | `9` bits | Reserved Headroom | Future physical split-space / extended hardware flags |

**Single-Instruction Positional Vowel Filter:**
```rust
const VOWEL_MASK: u64 = (0x1F << 35) | (0x1F << 40);
let matches_vowels = ((candidate_mask & VOWEL_MASK) & (query_mask & VOWEL_MASK))
    == (query_mask & VOWEL_MASK);
// Because query_mask leaves omitted nuclear/terminal slots at 0 (wildcard),
// es:csta (nuc=0, term=a) matches es:costa (nuc=o, term=a) and rejects es:casto (nuc=a, term=o).
```

### 3.2. Verified Hex Reference Vectors (`[Empirically Measured]`, `24/24` PASS)

Generated directly by `python3 docs/reconciliationAudit/tests/test_bitmask_contract.py`:

| Entry | `u64` Hex | Decoded Fields | Scope Note |
| :--- | :---: | :--- | :--- |
| `en: bt (but)` | `0x0000000008000002` | `k1=b \| body={t}` | *Encoder-level only (`≤ 3` → `QQ`)* |
| `en: bat (normalized)` | `0x0000000808000002` | `k1=b \| body={t} \| nuc=a` | *Encoder-level only (`bat == bta`)* |
| `en: bta (normalized)` | `0x0000000808000002` | `k1=b \| body={t} \| nuc=a` | *Encoder-level only (`bat == bta`)* |
| `en: beat` | `0x0000001008000002` | `k1=b \| body={t} \| nuc=e` | Live `4+` `CL1` |
| `en: bate` | `0x0000020808000002` | `k1=b \| body={t} \| nuc=a \| term=e` | Live `4+` `CL1` (`beat != bate`) |
| `en: dvlp + R-Op3 (developed)` | `0x0004000020880004` | `k1=d \| body={l,p,v} \| ops=R-Op3` | Live `4+` `CL1` (`L8+`) |
| `en: dvlp + R-Op4 (development)` | `0x0008000020880004` | `k1=d \| body={l,p,v} \| ops=R-Op4` | Live `4+` `CL1` (`L8+`) |
| `en: mnd + Shift (Monday)` | `0x000040000020080D` | `k1=m \| body={d,n} \| flags=TITLE` | Fixes legacy phantom-`l` bug |
| `en: rd (read-family)` | `0x0000000000000812` | `k1=r \| body={d}` | Live `4+` `CL1` (`rd != dr`) |
| `en: dr (dear-family)` | `0x0000000002000004` | `k1=d \| body={r}` | Live `4+` `CL1` (`dr != rd`) |
| `es: costa` | `0x000001400C000003` | `k1=c \| body={s,t} \| nuc=o \| term=a` | Live `4+` `CL1` (`costa != casto`) |
| `es: casto` | `0x000008080C000003` | `k1=c \| body={s,t} \| nuc=a \| term=o` | Live `4+` `CL1` (rejected by `csta`) |
| `es: csta (costa)` | `0x000001000C000003` | `k1=c \| body={s,t} \| term=a` | Wildcard `nuc=0` query |
| `es: csto (costo)` | `0x000008000C000003` | `k1=c \| body={s,t} \| term=o` | Wildcard `nuc=0` query |
| `es: cste (coste)` | `0x000002000C000003` | `k1=c \| body={s,t} \| term=e` | Wildcard `nuc=0` query |
| `es: mch (mucho)` | `0x000000000000840D` | `k1=m \| body={c,h}` | Live `4+` `CL1` (`0` op bits) |
| `es: nch (noche)` | `0x000000000000840E` | `k1=n \| body={c,h}` | Live `4+` `CL1` (`0` op bits) |
| `es: añ (año)` | `0x0000000400000001` | `k1=a \| body={ñ}` | *Encoder-level only (`≤ 3` → `QQ`)* |
| `es: nñ (niño)` | `0x000000040000000E` | `k1=n \| body={ñ}` | Live `4+` `CL1` (`0` op bits) |
| `es: cs + R-Op1 (casas)` | `0x0001000004000003` | `k1=c \| body={s} \| ops=R-Op1` | Isolated from `ñ` (`L8+`) |
| `es: edc + R-Op4 (educación)` | `0x0008000000000C05` | `k1=e \| body={c,d} \| ops=R-Op4` | Live `4+` `CL1` (`L8+`) |
| `es: termino (plain)` | `0x0000080002300014` | `k1=t \| body={m,n,r} \| term=o` | Unique triplet mask 1/3 |
| `es: término (pre-chord ´)` | `0x0000280002300014` | `k1=t \| body={m,n,r} \| term=o \| flags=ACUTE` | Unique triplet mask 2/3 |
| `es: terminó (R-Op3 past)` | `0x0004000002300014` | `k1=t \| body={m,n,r} \| ops=R-Op3` | Unique triplet mask 3/3 (`L8+`) |

### 3.3. Codegen Single-Source-of-Truth Registry (`parameters.toml`)

Instead of hand-syncing timing constants across Rust, TypeScript, and Markdown docs, all tunable parameters and bilingual glossary entries will live once in `spec/schemas/parameters.toml` (planned P0 deliverable):

```toml
[[param]]
code_name = "min_shared_hold_ratio"
category = "kinematics"
default = 0.65
min = 0.45
max = 0.85
unit = "ratio"
user_visible = true
display_name = "Chord Hold Overlap Ratio"
description_en = "Minimum shared hold duration ratio required to classify simultaneous keystrokes as a CL1 chord."
description_es = "Proporción mínima de pulsación compartida para clasificar teclas simultáneas como acorde CL1."
```

A lightweight `build.rs` script emits:
1. `packages/engine/src/registry.rs` (typed constants, min/max validators, doc comments)
2. TypeScript configuration schemas and UI labels for `packages/ui`
3. Auto-generated Markdown glossary tables (verified against drift in CI)

### 3.4. Hybrid Storage Split & Data Licensing (`DATA_LICENSES.md`)

| Format | Used For | Why Chosen |
| :--- | :--- | :--- |
| **`TOML`** | App settings, `parameters.toml`, `R-Op1–4` layout presets | Human-editable, comment-friendly, strong typing. |
| **`JSONL` (`.jsonl`)** | Custom `CL2`/macro packs, community sharing imports/exports, `spec/conformance/*.jsonl` golden fixtures | Line-streamable, git-diff friendly, straightforward schema validation. |
| **`fst` + Packed Binary Trie** | Runtime `50k` lexicons & pruned 3-gram/POS LMs (`2–15 MB` `[Engineering Target]`) | Zero-parse memory-mapped startup and `< 0.5 ms` lookup on native Rust and WASM (`JSONL` is **not** used for runtime lexicons). |

**Example `.jsonl` Custom Pack Entry (`CL2` / Macros):**
```json
{"layer":"SB-L+2","locale":"en","keys":"fx","output":"for example","auto_space":true,"tag":"connectors"}
{"layer":"SB-L+3","locale":"es","keys":"sal","output":"Saludos cordiales,","auto_space":true,"tag":"email"}
```

**Data Licensing Separation (Planned `DATA_LICENSES.md` in P0):**
* **Engine & UI source code:** **`Apache-2.0`** ([`LICENSE`](../LICENSE)).
* **Compiled data bundles:** Packaged and attributed separately so ShareAlike corpora do not contaminate Apache-2.0 source code—preferring permissive datasets where available (**SymSpell** EN bigrams: `MIT`) and attributing `CC BY-SA 4.0` (`wordfreq`) and Wikipedia/OpenSubtitles/SUBTLEX derivations explicitly.

---

## 4. Offline Compiler Pipeline, Target Monorepo Blueprint & Domain Contracts

> **Blueprint Notice:** Today the repository contains only specification documents, audit reports, and Python verification scripts (`0` production source files). The directory tree below is the **target Phase 0–2 monorepo layout** replacing the legacy pre-reconciliation scaffold.

```text
qwertychords/
├── .github/workflows/                # CI: laws/conformance, parameters drift, link check, 50k gate
├── DATA_LICENSES.md                  # [P0] Provenance & license separation (Apache-2.0 vs data)
├── LICENSE                           # Apache License 2.0
├── README.md                         # Offline-bundled overview + bibliography
├── docs/
│   ├── Architecture.md               # This specification
│   ├── Documentation.md              # Linguistic, cognitive & biomechanical manual
│   ├── UI.md                         # Control Center & Live Surface spec (NO_FLOATING_WEBVIEW)
│   ├── Informe_de_investigacin_Estudios_y_autores_mencionados_en_Qw.md  # ES research & bibliography dossier
│   ├── adr/                          # [P0] ADRs 001–005 (Pure Space, Native IMEs, 3-Paradigm, u64, R-Op)
│   ├── audit/                        # Historical adversarial audits (read-only)
│   └── reconciliationAudit/          # final_report.md + stdlib Python verification suite
├── spec/
│   ├── schemas/
│   │   └── parameters.toml           # [P0] Single-source-of-truth constants & bilingual glossary
│   └── conformance/                  # [P1] Language-agnostic .jsonl golden KeyStroke -> Output fixtures
├── compiler/                         # [Phase 0 — Python 3.12+]
│   ├── data/{raw,interim,dictionaries,processed}/
│   ├── src/pipeline/laws.py          # Canonical Laws 1–5, Top-500 guardrail, Law-1 pruner, prefix|root
│   ├── src/profiles/{en,es}.py       # Language profile definitions & R-Op/AltGr audits
│   └── src/evaluation/               # Held-out wordfreq/SUBTLEX 50k + 3-gram/POS CI benchmarks
├── packages/
│   ├── engine/                       # [Phase 1 — Pure Rust, 0 UI/OS deps; native + WASM]
│   │   ├── build.rs                  # Codegen: parameters.toml -> registry.rs & TS types
│   │   └── src/{application,buffer,fsm,lexicon,lm,ports,profiles,registry,types,wasm}/
│   └── ui/                           # [Phase 1 — Shared Pastel React UI]
│       └── src/{components,themes,tabs}/   # Onboarding + 5 tabs, UnifiedKeyboardPreview & slide-over README drawer
└── apps/
    ├── web/                          # [Track A] Vite + React + WASM Playground
    ├── extension/                    # [Track A] MV3 Browser Extension (DOM-gated + URL blocklist)
    └── desktop/                      # [Track B] Native OS IMEs + Tauri 2.0 Control Center
        ├── ime-windows-tsf/          # Windows Text Services Framework adapter
        ├── ime-macos-imk/            # macOS InputMethodKit (IMKInputController) adapter
        ├── ime-linux-ibus/           # Linux IBus / Fcitx5 (Wayland & X11) adapter
        └── src-tauri/                # Control Center only (zero hot-path keystroke IPC)
```

### Reconciled Core Domain Contracts (Rust / WASM Boundary)

```typescript
export type Locale = 'en' | 'es';
export type PollingPreset = 'ULTRA_FAST_1000HZ' | 'FAST_125HZ' | 'STANDARD_BT_67HZ';
export type LevelCap = 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14;
export type AltGrPolicy = 'SB_R_ALT_KEY' | 'KEEP_ALTGR_EXCLUDE_QE';
export type LiveSurfaceMode = 'HIDDEN' | 'COLLAPSED_1LINE' | 'UNFOLDED_TIE' | 'WAITING_MODE';
export type PreEditUnderline = 'NONE' | 'SUBTLE_SOLID' | 'AMBER_DOTTED';
export type PickerHint = 'TAB_SHIFT_TAB' | 'TAB_OR_R_OP_1_TO_4' | 'NONE';

export interface EngineConfig {
  locale: Locale;
  startLevel: LevelCap;                 // Default 1; >1 triggers L1 calibration + consolidated 1..X drill
  levelCap: LevelCap;                   // Permanent isolation: keys for levels > levelCap stay OS-native
  enabled: boolean;                     // Global OFF = 0 interception on Space
  macrosOnlySbl: boolean;               // Optional SB-L+3-only macro escape when OFF (never touches Space)
  autoReactivateQc: boolean;            // AR: auto-rearm on Space↓ after One-Shot QQ Escape
  pollingPreset: PollingPreset;         // Determines half-poll margin & BT >110 WPM widening
  onsetCapBaseMs: number;               // Calibrated from P25/P50/P90 + EWMA drift
  minSharedHoldRatio: number;           // Default 0.65 (generated from parameters.toml)
  releaseSpreadBaseMs: number;          // Default 36 ms (+ 0.5 * poll_ms)
  stuckChordWatchdogMs: number;         // Default 4000 ms auto-flush to QQ
  allowArpeggios: boolean;              // Default false (simultaneous 2-3k); opt-in for strict 2KRO
  spaceCycleUnfolded: boolean;          // Default false; opt-in only on unfolded low-confidence tie
  retroactiveNMinus1Rewrite: boolean;   // Default false; warns about undo/screen-reader impact if enabled
  handsOverlayDefault: boolean;         // UnifiedKeyboardPreview translucent HandsPreview overlay
  suggestionOnlyMode: boolean;          // Grammarly compatibility mode
  yieldToAutocompletePopup: boolean;    // Default true (Tab/Shift+Tab yields to IDE/browser popups)
  optInLocalMetrics: boolean;           // Default false (on-device aggregate top1_pct / fp_pct only)
  modalEditorSafeMode: boolean;         // Auto-pause on Esc (Vim/Helix) until insert trigger
  altGrPolicy: AltGrPolicy;             // Default 'SB_R_ALT_KEY' (Right Ctrl/Menu) on AltGr layouts
  layoutPreset: 'US_ANSI' | 'ISO_ES' | 'LATAM' | 'AZERTY' | 'QWERTZ' | 'DVORAK';
  layoutMode: 'STOCK_QWERTY' | 'QC_4_OPT_IN'; // Chosen at L1 Onboarding (reset warning if changed later)
  physicalSplit3Enabled: boolean;       // Optional at L1 Onboarding if owned, or enabled at L12
  toggleHotkey: string;
  processBlocklist: string[];
  urlBlocklist: string[];               // Track A MV3 exclusion list
}

export interface KeyStroke {
  physicalCode: string;                 // Scan code: 'KeyE', 'AltLeft', 'ControlRight', 'Space'
  logicalChar: string;                  // Layout-aware NFC grapheme
  isDown: boolean;
  isInjected: boolean;                  // Ignored by P1 (prevents feedback loops)
  timestampUs: number;                  // Monotonic microsecond timestamp
  modifiers: { ctrl: boolean; alt: boolean; meta: boolean; shift: boolean; altGr: boolean };
}

export interface ShadowBufferEntry {
  wordIdHash: number;                   // No plaintext history retained in RAM
  charLen: number;                      // Extended grapheme cluster length
  timestampUs: number;
  interWordGapMs: number;               // IW for P3 prefix rollback
}

export interface ShadowBufferState {
  ring: ShadowBufferEntry[];            // Bounded (~6 tokens), ZeroizeOnDrop
  dirtyHeldMask: bigint;                // DHM frozen across Space↓ / chord commits
  lastSpaceWasAuto: boolean;            // LSA flag for punctuation snap
  pendingUndoRaw?: string;              // Single active Undo token only; cleared on commit/flush
}

export interface ImeCompositionCommand {
  type: 'SET_PREEDIT' | 'COMMIT' | 'REPLACE_LAST_CHORD' | 'SNAP_PUNCT' | 'PASS_THROUGH';
  textNfc: string;                      // Unicode NFC normalized
  deleteGraphemes: number;              // Computed via unicode-segmentation
  mode: LiveSurfaceMode;
  preEditUnderline: PreEditUnderline;
  insertTrailingSpace: boolean;
}

export interface LiveSurfaceState {
  mode: LiveSurfaceMode;
  preEditUnderline: PreEditUnderline;
  activeLevelCap: LevelCap;
  activeIndex: number;
  candidates: Array<{
    rank: 1 | 2 | 3 | 4;
    text: string;
    shortcutHint?: string;
    hotkeyHint: 'Tab' | 'R-Op1' | 'R-Op2' | 'R-Op3' | 'R-Op4';
    score: number;
  }>;
  pickerHint: PickerHint;               // L3+: 'TAB_SHIFT_TAB' · L8+: 'TAB_OR_R_OP_1_TO_4'
  commitTriggers: ['Space', 'Punctuation', 'AnyLetter'];
  abortTrigger: 'Escape';               // Only active in WAITING_MODE -> drops to QQ
}
```

---

## 5. Runtime Resolution Sequences

```mermaid
sequenceDiagram
    participant User as Typist / Hardware
    participant IME as OS IME / Track A Pre-Edit
    participant Core as Rust Core (P1 -> P2 -> P3)
    participant LM as fst + 3-Gram/POS LM

    Note over User,LM: Sequence A — CL1 Positional Vowel Chord (es: "csta" -> "costa")
    User->>IME: c↓, s↓, t↓, a↓ (clean word start, DHM=0)
    IME->>Core: Forward KeyStrokes (echo K1/K2 at 0 ms)
    Core->>LM: Query (k1=c, body={s,t}, term=a, nuc=0)
    LM-->>Core: Bitwise AND matches "costa" (rejects "casto")
    Core->>IME: SET_PREEDIT("costa", COLLAPSED_1LINE, SUBTLE_SOLID)
    User->>IME: Space↓ (SB-C)
    Core->>IME: COMMIT("costa ") [LSA=true], snapshot DHM

    Note over User,LM: Sequence B — Low-Confidence Tie (L3+ Tab / L8+ adds R-Op) vs. Pure Space
    User->>IME: w↓ + k↓ (wk -> tie bucket)
    Core->>LM: Query (k1=w, body={k}) + forward context
    LM-->>Core: Low-confidence tie: ["week", "wake", "weak"]
    Core->>IME: SET_PREEDIT("week", UNFOLDED_TIE, AMBER_DOTTED)
    alt Default commit (no cycling)
        User->>IME: Space↓
        Core->>IME: COMMIT("week ") — never mutates Rank #1
    else Pick alternative (L3+: Tab · L8+: Tab or R-Op2)
        User->>IME: Tab↓ (no IDE popup open, SB NOT flushed)
        Core->>IME: SET_PREEDIT("wake", UNFOLDED_TIE, AMBER_DOTTED) [activeIndex=1]
        User->>IME: Space↓
        Core->>IME: COMMIT("wake ")
    end

    Note over User,LM: Sequence C — Zero-Match Waiting Mode & Atomic Undo
    User->>IME: x↓ + q↓ + z↓ (0 lexicon hits)
    Core->>IME: SET_PREEDIT("xqz", WAITING_MODE, AMBER_DOTTED) — zero garbage committed
    User->>IME: Esc↓
    Core->>IME: PASS_THROUGH / IDLE_QQ
    User->>IME: SB-L solo tap (or Ctrl+Z) after prior CL1 commit
    Core->>IME: REPLACE_LAST_CHORD (atomic revert via pendingUndoRaw)
```

---

## 6. Performance Targets, Empirical Baselines & Validation-Gated Roadmap

### 6.1. Engineering Targets & Memory Budgets

| Metric | Target | Classification | Notes |
| :--- | :---: | :---: | :--- |
| **Desktop Hot-Path Latency** (`KeyUp` → IME update) | `< 2 ms` | `[Engineering Target]` | Native Rust in-process IME; zero WebView IPC. |
| **Pre-Edit `KeyDown` Visual Lag** | `0 ms` | `[Engineering Target]` | Immediate `K1`/`K2` echo into OS IME pre-edit. |
| **`P3` 3-Gram + POS LM Budget** | `2–15 MB` RAM, `< 0.5 ms` CPU | `[Engineering Target]` | Pruned `fst` + packed binary trie (unbenchmarked). |
| **Bilingual Profile Switch** (OS layout sync) | `< 50 ms` | `[Engineering Target]` | Tracks `Win+Space` / `Ctrl+Space` automatically. |
| **Background Outbound Network Traffic** | `0` packets | `[Engineering Target]` | Offline-bundled `README.md`; manual update check only. |
| **`50k` Held-Out Sentence `Top-1` (Phase 0 Gate)** | `≥ 94%` EN · `≥ 92%` ES | `[Engineering Target]` | Distinct from in-sample fixture check (`95.4%` EN / `96.6%` ES, `92.5%` / `94.5%` `4+` only, [`test_lexicon_accuracy_and_savings.py`](./reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py)). |
| **Live `QQ` False-Positive Misfire (Phase 1 Gate)** | `< 0.5%` | `[Engineering Target]` | Real-typist trial (`60–110 WPM`) deciding exit from Track A to Track B. |

### 6.2. Four-Phase Validation-Gated Delivery Roadmap

1. **P0 — Specification Alignment (Docs & Contracts):** Write ADRs `001–005` under `docs/adr/`, create `spec/schemas/parameters.toml`, create `DATA_LICENSES.md`, update canonical docs *(completed here)*, and archive `docs/Improvements.md` editing notes once merged.
2. **Phase 0 — Offline Corpus & Accuracy Gate (`compiler/`):** Build `compiler/src/pipeline/laws.py`, emit `spec/conformance/*.jsonl`, train pruned 3-gram/POS LMs (SymSpell MIT for EN; Wikipedia/OpenSubtitles/SUBTLEX-ESP for ES), and clear held-out `50k` **`Top-1 ≥ 94%` EN / `≥ 92%` ES** + `6/6` layout checks.
3. **Phase 1 — Pure-Rust Core & Track A MVP (`packages/engine`, `apps/web`, `apps/extension`):** Implement `build.rs` codegen, `P1/P2/P3` FSM, WASM target, Pastel Control Center (`Onboarding` + 5 tabs, Act I `L1–L7`, `L1` `Stock QWERTY` vs. `QC-4` & optional Split-3 Onboarding, and `startLevel: 1..X` consolidated drills), and DOM-gated MV3 Extension. Clear **`< 0.5%` live-typist `QQ` FP gate**.
4. **Phase 2 — Track B Desktop IMEs & Tauri Control Center (`apps/desktop`):** Ship Windows `TSF`, macOS `IMKInputController`, and Linux `IBus`/`Fcitx5` adapters linked natively to `packages/engine` + Tauri 2.0 Control Center.
5. **Phase 3 — Act II, Ecosystem & Empirical User Study:** Unlock `L8–L14` (`R-Op1–4` alongside persistent `Tab`, `SB-R+2`, `SB-L+3`, `NKRO` 4-key, QMK/VIA Split-3 upgrade, and `L13` poly-morphemic chaining & domain overlays), `.jsonl` community pack manager, blended `en+es` code-switching scorer, NVDA/VoiceOver/Grammarly compatibility pass, and a pre-registered `8–12` participant **NASA-TLX** longitudinal study (**Hart, 2006**; **Hart & Staveland, 1988**).

### 6.3. Verification Suite Reproduction Commands

```bash
python3 docs/reconciliationAudit/tests/test_bitmask_contract.py
python3 docs/reconciliationAudit/tests/test_kinematics_rollover.py
python3 docs/reconciliationAudit/tests/test_lexicon_accuracy_and_savings.py
python3 docs/reconciliationAudit/tests/test_ergonomics_qwerty.py
```

*All four scripts use only the Python 3.12 standard library plus local read-only repository/system files and exit with code `0`.*

---

## 7. Bibliography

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
