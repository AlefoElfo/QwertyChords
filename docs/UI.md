# `UI_SPEC.md` — QwertyChords Control Center & Live Surface

```yaml
spec_target: packages/ui (React/TS) -> apps/web (WASM) & apps/desktop (Tauri 2.0)
authority: final_report.md (Reconciled Baseline)
rendering_boundary:
  control_center: packages/ui (Settings, Onboarding, Playground, Tray)
  live_typing_desktop: Native OS IMEs ONLY (Windows TSF, macOS InputMethodKit, Linux IBus/Fcitx5)
  live_typing_web: Track A Browser Extension (input, textarea, [contenteditable])
schema_sources:
  parameters: spec/schemas/parameters.toml (user_visible == true)
  custom_packs: "*.jsonl"
  docs: README.md (bundled at build time)
  licenses: DATA_LICENSES.md

```

---

## 1. Hard Invariants (RFC-2119)

* **NO_FLOATING_WEBVIEW:** Desktop live typing **MUST NOT** render a floating caret-chasing Tauri WebView or emit synthetic backspace bursts; inline pre-edit and candidate bars **MUST** delegate to native OS IMEs.
* **OFF_IS_PASSTHROUGH:** When Master Toggle is `OFF`, the engine **MUST** enforce 100% OS pass-through (zero Spacebar interception, zero key buffering). Optional `macros_only_sbl` mode **MUST** be a separate toggle restricted strictly to `SB-L + 3`.
* **LEVEL_CAP_ISOLATION:** At `level_cap = N` (Act I: `L1–L7`, Act II: `L8–L14`), all keys bound to levels `> N` **MUST** pass straight through to the OS untouched. Only `Tab`/`Shift+Tab` may intercept at `L3+` while an ambiguity status bar is actively unfolded, and **MUST** yield when an IDE/browser autocomplete popup is open.
* **SPACE_PURITY:** `SB-C` (`Space`) **MUST** default to a pure zero-lag word delimiter (commit active word + insert space, never mutating Rank `#1`). Space-cycling **MUST** be opt-in and active *only* when the status bar is unfolded on a low-confidence tie.
* **ZERO_GARBAGE_FALLBACK:** Zero-match chords **MUST NOT** inject raw consonant strings; they **MUST** enter `WAITING_MODE` inside pre-edit until the user adds a vowel, selects a completion, or presses `Esc` (fallback to QQ).
* **OPERATOR_SAFETY:** UI keybinders **MUST** block `,`, `.`, `´`, and core letters (`a–z`, Spanish `H`/`Ñ`) from being assigned to `R-Op1–4`.
* **ZERO_SILENT_NETWORK:** `README.md` **MUST** be bundled offline at build time. Documentation updates **MUST** trigger only via an explicit manual button in `Preferences`.
* **PRIVACY_ANALYTICS:** Local metrics **MUST** be opt-in, on-device only, and aggregate-only (`top1_pct`, `fp_pct`; zero typed text storage).

---

## 2. Design Tokens & Layout Shell

```yaml
theme:
  aesthetic: "Sober pastel piano/accordion palette; zero harsh contrast; zero interior gradients"
  light_mode: { elevation: "soft_shadows" }
  dark_mode:  { elevation: "soft_radiance" }
layout:
  structure: "2-column responsive shell + persistent top header + slide-over right drawer"
  sidebar_left:
    top_controls: [MasterToggleSwitch, CustomizableGlobalHotkey, MacrosOnlySBLToggle]
    nav_items: [Onboarding, Playground, General, ChordsL1, ChordsL2, Preferences]
    progressive_disclosure: "Badge/dim features where feature.unlock_level > state.level_cap"
  header_top:
    left: "LevelCapSelector (Act I: L1–L7 | Act II: L8–L14)"
    right: ["OSLanguageBadge (auto-synced EN/ES)", "HelpDrawerTrigger (?)"]
  drawer_right:
    default_state: collapsed
    content: "Offline bundled README.md (rules, learning curves, bibliography, prior-art table)"

```

---

## 3. Component & Route Specifications

### Route: `Onboarding` (Mandatory First-Run Wizard)

* **Step 1 (`HardwareProbe`):** Detect `2KRO` vs. `NKRO` and USB/BT polling rate (`1000 Hz`, `125 Hz`, `BT ~15 ms`). Auto-recommend widened onset cap (`~36 ms`) if BT + `>110 WPM`.
* **Step 2 (`KinematicsCalibration`):** Capture QQ baseline sentences + 5-second chord test; compute personal `P25`/`P50`/`P90` timings and `IW` pauses to seed Dual-Edge parameters (no global scalar `overlapThresholdMs`).
* **Step 3 (`EnvironmentAndPlateau`):** Auto-detect OS (`Win`/`Linux`/`macOS`) and layout (`ANSI`/`ISO-ES`/`LATAM`/`AZERTY`/`QWERTZ`/`Dvorak`), display safe `SB-L`/`SB-C`/`SB-R` bindings, and initialize `level_cap` (`DEFAULT: L1` or `L2`).

### Route: `Playground` (Default Center View — Must Fit Viewport Without Vertical Scroll)

* **`CarouselStatusBar` (Pinned Top):** Mirrors the collapsed 1-line live status bar. Unfolds only on low-confidence P3 tie or `WAITING_MODE`. Renders dynamic picker hints: `Tab`/`Shift+Tab` (`L3–L7`) and `R-Op1–4` `#1–#4` (`L8+`).
* **`TypingZone` (Middle):**
* Renders inline pre-edit underlines: `subtle_solid` (high-confidence) and `amber_dotted` (low-confidence P3 margin, e.g., *esta*/*está*).
* Footer strip: `Net WPM`, `KSPC`, `Top-1 %`, plus visual indicators for `SB-L` solo-tap Undo and `Ctrl+Z` / `Ctrl+Shift+Z`.

* **`ModeSwitcher` (Pill Bar Between TypingZone & Keyboard):**

1. `QwertyChords` (Default live sandbox with P3 context)
2. `Quick Tutorial / Level Drills` (`L1–L7` & Act II delta drills, including L2's 25 zero-collision starter chords)
3. `Test Your Keyboard` (2KRO/NKRO matrix + polling visualizer)

* **`UnifiedKeyboardPreview` (Bottom):**
* Merges `HandsPreview` as a **toggleable translucent overlay** over the virtual keyboard (highlights Taubman forearm alignment, Free-Thumb `L1/R1`, and Cross-Hand Center `T,G,B,Y,H,N`).
* Renders OS/layout-aware Virtual 3-Split bottom row (`SB-L` | `SB-C` | `SB-R`).

### Route: `General`

* **`OSLanguageSync`:** Read-only indicator synced to OS input toggle (`Win+Space` / `Ctrl+Space`); shows loaded `fst`/trie lexicon version.
* **`PersonalWordList`:** CRUD table for custom words not in the 50k base lexicon.
* **`SafetyAndExclusions`:**
* Track A: Per-URL/domain blocklist (defaults: shortcut-heavy web apps; inline note that `docs.google.com` requires Track B Native IME for full support).
* Track B: Process blocklist (terminals, games, remote desktops) + `ModalEditorSafeMode` toggle (`Esc` auto-pauses QC until insert trigger `i`/`a`/`o` or toggle).
* Read-only security badge confirming password/secure-field bypass (`IsPassword`, `AXSecureTextField`, `ATK_ROLE_PASSWORD_TEXT`).

### Route: `ChordsL1`

* **`WordExclusionList`:** Words forced to sequential QQ (note: `1–3` char words are excluded from CL1 by default).
* **`LayoutPresetSelector`:**
* `Stock QWERTY` (`DEFAULT`)
* `QC-4 (E↔K, R↔J)` (`OPT-IN`, `unlock_level: L13`) — **MUST** display load trade-off (`~54/46%` CL1 vs. `~42/58%` QQ).

* **`MorphemeOperators` (`R-Op1–4`, `unlock_level: L8`):**
* Enforces **1 Slot = 1 Morpheme Family**: `Bit 48` (Plural), `Bit 49` (Progressive), `Bit 50` (Past), `Bit 51` (Nominalizer).
* Role-based non-dead presets: US-ANSI `[; ' [ ]]`, ISO-ES `[+ - ' ¡]`, LATAM `[+ { } -]`, AZERTY `[) = $ *]`, QWERTZ `[+ # - <]` (flag `<` as left-hand `<LSGT>`), Dvorak `[- = / \]`.
* Actions: Per-slot toggle, `Save Profile`, `Reset to Default`.

### Route: `ChordsL2`

* **`ThumbLayerAccordion`:** Grouped by trigger and `level_cap`:

| Layer Trigger | Unlock | Scope | Auto-Space |
| --- | --- | --- | --- |
| `SB-L` (solo tap) | `L5` | Whole-Chord Undo | `false` |
| `SB-L + 1 key` | `L5` | Top ~26 3-char words | `true (LSA)` |
| `SB-L + 2 keys` | `L6` | Top 50–150 2-word phrases | `true (LSA)` |
| `SB-L + 3 keys` | `L10` | Custom user phrases & macros | `true (LSA)` |
| `SB-R + 1 key` | `L7` | Top ~20–24 2-char words | `true (LSA)` |
| `SB-R + 2 keys` | `L9` | Bound prefixes + P3 assimilation preview | `false (bound)` |

* **`ThumbHardwareMapping`:**
* `Win/Linux (US)`: `SB-L = Left Alt` (`VK_NONAME/0xFF` menu suppression), `SB-C = Space`, `SB-R = Right Alt`.
* `Win/Linux (AltGr: es/latam/de/fr)`: `SB-R` defaults to `Right Ctrl` or `Menu`. If user overrides to `AltGr`, auto-exclude `Q`/`E` from `SB-R+1`, keep `AltGr + num/punct` native, and expose per-letter pass-through toggles.
* `macOS`: `SB-L = Left Option`, `SB-C = Space`, `SB-R = Right Cmd` (`Left Cmd` untouched).

* **`PackManager`:** Import/Export `.jsonl` packs with conflict preview.

### Route: `Preferences`

* **`EngineParameters`:** Dynamically generated from `parameters.toml` (`user_visible == true`), plus `HardwareProfile` (`Wired/2.4 GHz` vs. `Bluetooth 15 ms`) and `Re-run Calibration` action.
* **`CarouselAndCommit`:**
* `space_cycle_unfolded`: `DEFAULT: false` (opt-in only when status bar is open on low-confidence tie).
* `retroactive_n_minus_1_rewrite`: `DEFAULT: false` (show undo-stack/screen-reader warning if enabled).

* **`Appearance`:** `Light` / `Dark` theme switch; `hands_overlay_default` boolean.
* **`Coexistence`:** `suggestion_only_mode` (Grammarly compatibility), `yield_to_autocomplete_popup` (`DEFAULT: true`).
* **`PrivacyAndDocs`:** `opt_in_local_metrics` (`DEFAULT: false`), manual `Check for Docs Update` button, and `View DATA_LICENSES.md` link.

---

## 4. Live Typing Surface Contract (Outside Control Center)

```typescript
interface LiveSurfaceState {
  mode: "HIDDEN" | "COLLAPSED_1LINE" | "UNFOLDED_TIE" | "WAITING_MODE";
  preEditUnderline: "NONE" | "SUBTLE_SOLID" | "AMBER_DOTTED";
  candidates: Array<{ rank: 1 | 2 | 3 | 4; text: string; hotkeyHint: "Tab" | "R-Op1" | "R-Op2" | "R-Op3" | "R-Op4" }>;
  activeLevelCap: 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14;
  commitTriggers: ["Space", "Punctuation", "AnyLetter"];
  abortTrigger: "Escape"; // Only active in WAITING_MODE -> drops to QQ
}

```

---
