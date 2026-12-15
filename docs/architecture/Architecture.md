# QwertyChords — System Architecture Specification

This document defines the technical architecture for **QwertyChords**, a low-latency, hybrid QWERTY-chording input engine supporting modular language profiles (`en`, `es`, and future languages). The system uses a **Hexagonal Architecture (Ports and Adapters)** powered by a **single pure-Rust domain core** that runs **natively inside the Tauri desktop backend** (zero WebView IPC on the keystroke hot path for deterministic `<2 ms` latency) and compiles to **WebAssembly (WASM)** for the zero-install Web Playground—eliminating any duplication of linguistic or state-machine logic.

---

## 1. Hexagonal Architecture (UML)

The Rust domain core sits inside the hexagon with zero UI or operating-system dependencies. All external interactions cross explicitly defined **Input (Driving) Ports** and **Output (Driven) Ports**.

```plantuml
@startuml
left to right direction
skinparam shadowing false
skinparam linetype ortho
skinparam packageStyle rectangle

package "Driving Adapters" as Driving {
    class WebDomKeyListener <<Driving Adapter>> {
        +attach(target: HTMLElement)
        +detach()
        -onKeyDown(e: KeyboardEvent)
        -onKeyUp(e: KeyboardEvent)
        -forwardViaWasm(ev: KeyStroke)
    }
    class RustOsKeyHook <<Driving Adapter>> {
        +startGlobalHook()
        +suppressRawEvent()
        +detectActiveApp() : AppIdentityKey
        -forwardNative(ev: KeyStroke)
    }
}

package "Input Ports" as InPorts {
    interface IKeyInputPort {
        +handleKeyDown(stroke: KeyStroke) : void
        +handleKeyUp(stroke: KeyStroke) : void
        +onAppFocusChanged(app: AppIdentityKey) : void
        +onPointerClick() : void
        +toggleEnabled() : void
        +updateConfig(cfg: EngineConfig) : void
        +setLanguageProfile(locale: string) : void
    }
}

package "Domain Core (Rust Hexagon — Native & WASM)" as Core {
    class QwertyChordsEngine <<Application Facade>> {
        -config: EngineConfig
        -enabled: bool
        +handleKeyDown(stroke: KeyStroke) : void
        +handleKeyUp(stroke: KeyStroke) : void
    }
    class InputStateMachine <<FSM>> {
        -state: EngineState
        -activeLayer: ChordL1 | ChordL2
        -buffer: Vec<KeyStroke>
        +evaluateOverlap(stroke: KeyStroke) : Transition
        +classifyArticulation() : Chord | Arpeggio
    }
    class AppBufferRegistry <<In-RAM State>> {
        -buffers: HashMap<AppIdentityKey, AppContextBuffer>
        +getOrCreate(app: AppIdentityKey) : AppContextBuffer
        +resetSentenceFlag(app: AppIdentityKey) : void
    }
    class MorphoLexicalResolver <<Domain Service>> {
        +resolveChordL1(exec: Execution, profile: ILanguageProfile) : CandidateSet
        +resolveChordL2(keys: string) : Option<string>
        +applyVowelFilter(candidates: Candidate[], vowels: u16) : Candidate[]
    }
    interface ILanguageProfile <<Strategy>> {
        +locale: string
        +operators: OperatorMap
        +elidableRules: ElisionRule[]
        +vowelStrategy: Nuclear | Terminal
    }
    class HudProjector <<Domain Service>> {
        +project(raw: string, candidates: CandidateSet) : HudState
    }
}

package "Output Ports" as OutPorts {
    interface ITextOutputPort {
        +emit(cmd: OutputCommand) : void
    }
    interface IHudOutputPort {
        +renderHud(state: HudState) : void
        +hideHud() : void
    }
    interface ILexiconRepository {
        +lookupExact(skeleton: string) : Option<LexiconEntry>
        +lookupBitmask(initial: char, mask: u64) : Option<LexiconEntry>
        +lookupBitmaskUnanchored(mask: u64) : Option<LexiconEntry>
        +lookupChordL2(chord: string) : Option<string>
    }
    interface IUserLexiconRepository {
        +lookupCustomChordL2(chord: string) : Option<string>
        +saveCustomEntry(chord: string, phrase: string) : void
    }
    interface IConfigRepository {
        +loadConfig() : EngineConfig
        +saveConfig(cfg: EngineConfig) : void
    }
}

package "Driven Adapters" as Driven {
    class WebDomTextEmitter <<Driven Adapter>> {
        +emit(cmd: OutputCommand) : void
    }
    class RustOsUnicodeEmitter <<Driven Adapter>> {
        +emit(cmd: OutputCommand) : void
        -sendBackspaces(count: usize)
        -injectUnicode(text: string)
    }
    class ReactHudOverlay <<Driven Adapter>> {
        +renderHud(state: HudState) : void
        +hideHud() : void
    }
    class CompiledLexiconStore <<Driven Adapter>> {
        -tier1And2Index: HashMap<string, LexiconEntry>
        -anchoredMaskIndex: HashMap<(char, u64), LexiconEntry>
        -unanchoredMaskIndex: HashMap<u64, LexiconEntry>
        -builtInChordL2: HashMap<string, string>
    }
    class UserLexiconStore <<Driven Adapter>> {
        -customChordL2: HashMap<string, string>
    }
    class ConfigStore <<Driven Adapter>> {
        -localStorageOrToml: EngineConfig
    }
}

' Enforce strict left-to-right architectural column order
Driving -[hidden]right-> InPorts
InPorts -[hidden]right-> Core
Core -[hidden]right-> OutPorts
OutPorts -[hidden]right-> Driven

' Driving Adapters -> Input Ports
WebDomKeyListener --> IKeyInputPort : normalizes DOM events (WASM)
RustOsKeyHook --> IKeyInputPort : normalizes OS scan codes (Native)

' Input Ports -> Domain Core
IKeyInputPort <|.. QwertyChordsEngine

' Internal Domain Core relationships
QwertyChordsEngine *-- InputStateMachine
QwertyChordsEngine *-- AppBufferRegistry
QwertyChordsEngine *-- MorphoLexicalResolver
QwertyChordsEngine *-- HudProjector
MorphoLexicalResolver --> ILanguageProfile : applies profile rules

' Domain Core -> Output Ports
QwertyChordsEngine --> ITextOutputPort : emits INSERT / REPLACE / UNDO
QwertyChordsEngine --> IHudOutputPort : pushes 3-row HUD state
QwertyChordsEngine --> IConfigRepository : loads/persists settings
MorphoLexicalResolver --> ILexiconRepository : O(1) lookup
MorphoLexicalResolver --> IUserLexiconRepository : custom ChordL2 overrides

' Output Ports -> Driven Adapters
ITextOutputPort <|.. WebDomTextEmitter
ITextOutputPort <|.. RustOsUnicodeEmitter
IHudOutputPort <|.. ReactHudOverlay
ILexiconRepository <|.. CompiledLexiconStore
IUserLexiconRepository <|.. UserLexiconStore
IConfigRepository <|.. ConfigStore
@enduml

```

### Ports & Adapters Boundary Summary

| Architectural Layer | Responsibility | Concrete Implementations |
| --- | --- | --- |
| **Driving Adapters (Input)** | Capture physical `KEY_DOWN`/`KEY_UP` scan codes (for operators) + logical layout characters (for letters), enforce OS modifier bypass, track active app identity & global toggle hotkey, and normalize timestamps into `KeyStroke` DTOs. | Browser DOM Listener (`apps/web` $\rightarrow$ WASM), Rust OS Low-Level Hook (`apps/desktop` $\rightarrow$ Native Rust) |
| **Domain Core (Rust Hexagon)** | Pure Rust engine compiled natively (desktop) and to WASM (web): FSM timing classification, `ChordL1`/`ChordL2` routing, in-RAM per-app rolling buffers, 64-bit morpho-lexical resolution, capitalization, and 3-row HUD projection. | `qwertychords-engine` (`packages/engine`) |
| **Driven Adapters (Output)** | Inject Unicode strings, execute synthetic backspaces for Carousel replacements and Chord Undo, render the caret-following 3-row HUD, load compiled lexicons (compact 5k–10k web / full desktop), and persist user config & custom `ChordL2` dictionaries. | DOM Textarea Injector, Rust Unicode Emitter, Shared React HUD (`packages/ui`), Compact/Full Lexicon Store, User Lexicon Store, Config Store |

---

## 2. Core Architectural Components

### 2.1. Input Adapters (OS Hook & Web Listener)

Captures raw `KEY_DOWN` and `KEY_UP` events before they reach the active editor:

* **Immediate OS Modifier Bypass:** Combinations involving `Ctrl`, `Alt`, `Win`, or `Cmd` bypass the engine with no buffering so system shortcuts (`Ctrl+C`, `Alt+Tab`) remain intact.
* **Physical Scan Codes vs. Layout-Aware Letters:** Morphological operators (`Caps Lock`, `;`/`Ñ`, `'`, `,`, `.`) are bound to **physical scan codes** so finger ergonomics remain identical across ANSI, ISO-ES, and LATAM keyboards, while root letters remain layout-aware logical characters.
* **Event Suppression & `Caps Lock` Dual Behavior:** On the native desktop adapter (Tauri + Rust), raw keystrokes are suppressed while the FSM buffers an active chord, preventing fragmented characters from flashing on screen. `Caps Lock` behaves normally during sequential **QWERTY** typing, and is intercepted only when overlapped inside **`ChordL1`** as the English prefix operator (keeping the OS Caps Lock LED off; remappable to `Tab` in browsers).
* **Desktop Safety Controls & App Identity:** Exposes a user-configurable **global toggle shortcut** to activate or deactivate QwertyChords anytime, an **application exclusion list / blocklist** (password managers, games, remote desktop/VM viewers), and stable **active-application identity tracking** (process/executable name or bundle/process ID, e.g., `chrome.exe`, `Code.exe`, `Notion.exe`, `slack.exe`, plus optional sub-context/window handle).

### 2.2. Temporal Input State Machine (FSM)

Distinguishes standard sequential **QWERTY** typing from **`ChordL1`** Word Chords, **`ChordL2`** Spacebar Phrases/Abbreviations, and post-release Spacebar Carousel cycling using configurable timing thresholds (`overlapThresholdMs`, `chordWindowMs`, `spaceHoldThresholdMs`, and `carouselTimeoutMs`):

```plantuml
@startuml
top to bottom direction
skinparam shadowing false

[*] -down-> NORMAL_QWERTY

NORMAL_QWERTY -down-> CAPTURING_L1 : Key overlap >= overlapThresholdMs\n(Key1 != Space; Shift allowed start or end)
NORMAL_QWERTY -right-> SPACE_PENDING : KeyDown(Space) as Key1

SPACE_PENDING -left-> NORMAL_QWERTY : KeyUp(Space) alone OR\n1-key overlap < 150 ms
SPACE_PENDING -down-> CAPTURING_L2 : Hold Space + >=2 keys OR\nhold >= 150 ms

CAPTURING_L1 -down-> EVALUATING_L1 : All keys lifted (Legato) OR\nKey1 lifted (Anchor)
EVALUATING_L1 -down-> CAROUSEL_ACTIVE : Multi-candidate Row 1 match emitted\n(starts carouselTimeoutMs timer)
EVALUATING_L1 -right-> COOLDOWN : Single-candidate match emitted\nOR Zero-match fallback (raw keys)

CAPTURING_L2 -down-> EVALUATING_L2 : All keys lifted
EVALUATING_L2 -down-> COOLDOWN : Phrase / abbr. / snippet emitted\nOR Zero-match fallback (Space + raw keys)

CAROUSEL_ACTIVE --> CAROUSEL_ACTIVE : Tap Space alone within timeout\n(Cycle Row 1 Zipf candidate)
CAROUSEL_ACTIVE -right-> SPACE_PENDING : Hold Space first + chord keys\n(Commit ChordL1 + start ChordL2)
CAROUSEL_ACTIVE -left-> NORMAL_QWERTY : Carousel timeout expired OR\nAny letter / punctuation / Enter (Commit)

COOLDOWN -up-> NORMAL_QWERTY : pressed_keys == 0
@enduml

```

* **`NORMAL_QWERTY`:** Sequential typing where keystrokes overlap less than `overlapThresholdMs` (default `25 ms`, calibratable in the Web Playground with an overlap-ratio guard for >80 WPM typists) emits characters 1-to-1. Users naturally fall back to **QWERTY** for single characters (`Space`, `,`, `.`, `?`).
* **`CAPTURING_L1` (`ChordL1` — Word Layer):** Activated when two or more non-Space keys overlap by at least `overlapThresholdMs`. Classifies articulation automatically:
  * **Pure Chord (`Δt` between Key 1 and Key 2 under `20 ms`):** Simultaneous strike on NKRO hardware; tries `(initialChar, u64)` first and falls back to an **unanchored `u64` bitmask** if simultaneous matrix scanning reports keys out of order.
  * **Arpeggio (`Δt` at least `20 ms`):** Sequential roll strictly preserving Key 1 (Bass Note) as the initial letter (`rd` $\rightarrow$ *read* vs. `dr` $\rightarrow$ *dear*). Supports **Consecutive Legato** (`LEGATO_CONSECUTIVE`, resolves when `pressed_keys == 0`) and **Sustained Anchor** (`ANCHOR_HOLD`, resolves when Key 1 is lifted).
  * **Chordal `Shift`:** `Bass + Chord + Shift` capitalizes Option 1; `Shift` is supported both at the **end** (recommended for a clean bass note) and at the **start** of chords or arpeggios.
* **Zero-Match Fallback:** If `EVALUATING_L1` or `EVALUATING_L2` matches zero dictionary entries, the FSM gracefully emits the raw buffered characters in keydown order and transitions to `COOLDOWN` so no keystrokes are lost.
* **`SPACE_PENDING` & `CAPTURING_L2` (`ChordL2` — Phrases, Abbreviations & Custom):** Requires holding **`Space` first (mandatory)** with 2 to 4 keys (`< 150 ms` single-letter overlap passes through as normal typing). `ChordL2` is single-resolution with **no Spacebar Carousel** (conflicting chords like `IDK` vs. `DIK` are avoided by retaining only the highest-usage entry).
* **`CAROUSEL_ACTIVE` (Post-Release Sustain with Timeout):** Entered after a `ChordL1` chord is released and emits a word with multiple Row 1 matches. Tapping `Space` alone within **`carouselTimeoutMs`** dispatches a `REPLACE` command cycling Row 1 candidates in place; once the waiting limit expires—or when another key is typed—the active word commits cleanly. Holding `Space` first with chord keys commits `ChordL1`, inserts a space, and enters `ChordL2`.

### 2.3. Morpho-Lexical & Disambiguation Engine

Resolves executions against the active **`ILanguageProfile`** using a strictly orthographic **Two-Tier** pipeline (no phonetic misspelling guesswork):

* **Tier 1 (Canonical Orthographic Skeleton):** Exact initial letter + normative consonants (plus full-letter chords for short 3–4 letter English monosyllables like `cat`, `boat`, `and`).
* **Tier 2 (Ergonomic Reduction, Aliases & Morphological Operators):** Valid Law 4 sonorant/clutter elisions above the 3-key safety floor (applying the **Universal Rightmost-Elision Rule** across all languages), dual non-initial English `Y` aliases (supporting both with-`y` and without-`y` without cluttering the HUD), and language-specific morphological operators:
  * **English (`en`):** `Caps Lock` (or `Tab`) prefix + right-hand punctuation (`;`, `'`, `,`, `.`) + dedicated compound participle `,n`.
  * **Spanish (`es`):** Low-frequency letters (`W`, `K`, non-initial `H`) + right-hand punctuation (`,`, `.`, `Ñ`/`;`) + dedicated compound `,d` / `.n` flags + automatic Unicode diacritics.
* **Dynamic Vowel Filtering:** When vowel bits (Bits 32–47) are present inside a chord, the engine filters the retrieved candidate bucket in memory without bloating the static dictionary (prioritizing nuclear/silent-`e` vowels in `en` and terminal/inflectional vowels in `es`, emitting the highest-frequency word and flagging secondary vowel collisions for the Spacebar Carousel).
* **`ChordL2` Resolver:** Matches `Space`-first chords against built-in language phrase packs (`Space + ihv` $\rightarrow$ `"I have"`, `Space + dla` $\rightarrow$ `"de la"`), common abbreviations (`Space + brb` $\rightarrow$ `"BRB"`, `Space + omg` $\rightarrow$ `"OMG"`, `Space + imo` $\rightarrow$ `"IMO"`, `Space + tbh` $\rightarrow$ `"TBH"`, `Space + idk` $\rightarrow$ `"IDK"`), and user-defined custom snippets via **`IUserLexiconRepository`** (user overrides take highest precedence).

### 2.4. Pedagogical HUD Projector

Computes an immutable `HudState` payload whenever a **`ChordL1`** execution returns multiple candidates. The overlay **follows the active text caret by default** and supports user-configured repositioning, custom opacity, or deactivation via `IConfigRepository`:

* **Row 1 — Exact Orthographic (High Frequency — Carousel Active):** Slot 0 renders in **Tone 1 (Bold/Intense)** as the active word; remaining Row 1 slots render in **Tone 2 (Italic)** with direct disambiguating shortcuts underneath (`bta`, `dvlp;`, `mdca`). **Only Row 1 candidates participate in the fast Spacebar Carousel cycle.**
* **Row 2 — Exact Orthographic (Lower Frequency):** Valid lower-frequency matches respecting the same initial letter, rendered in **Tone 3 (Dimmed ~50% opacity)** with direct shortcuts underneath.
* **Row 3 — Permuted / Neighboring Matches (Visual Discovery Only):** Rendered in an even dimmer tone or separated by a subtle divider line, showing words that share the same consonant set under a *different* initial letter (e.g., *comadre* `cmd`, *cómoda* `cmda` when striking `mdc` for *médico*) along with their correct chord underneath. Purely visual—never enters the Spacebar Carousel.

### 2.5. Output Adapters & Lightweight In-RAM Per-App Buffer

Translates `OutputCommand` payloads (`INSERT`, `REPLACE`, `UNDO_LAST_CHORD`, `PASS_THROUGH`) into concrete text mutations backed by a **parallel per-application buffer held strictly in RAM** (lightweight, volatile, never persisted to disk):

* **Unicode Text Injection:** Desktop adapters emit resolved strings via OS **Unicode injection** (not raw virtual keycodes), guaranteeing reliable output for automatic Spanish diacritics (*educación*, *rápidamente*, *comió*) and symbols across layouts.
* **Application Identity Key:** Instead of volatile window titles (which change constantly across browser tabs, files, or chats), each buffer is keyed by a stable process/app identifier—executable name or bundle/process ID (e.g., `chrome.exe`, `Code.exe`, `Notion.exe`, `slack.exe`)—with optional sub-context/window handle granularity.
* **Per-App State Struct (`AppContextBuffer`):** Each active app owns a lightweight in-RAM struct containing:
  * A bounded ring buffer of recent emitted tokens/characters.
  * `sentence_start_pending: bool` (set when a token ends with `.`, `?`, or `!` followed by `Space`/`Enter`; reset on `Backspace` or pointer click so auto-capitalization never misfires).
  * Last emitted token metadata (`lastTokenLength`, `activeCandidates`, `carouselIndex`, `rawKeys`) for accurate Spacebar Carousel `REPLACE` and immediate `Backspace` **Chord-Level Undo**.
* **Capabilities Unlocked:**
  * **Zero Cross-App Context Bleed:** Typing `"Hello."` in a chat window and switching to a document never leaks sentence-start or carousel state across apps, while returning to the chat preserves its exact context.
  * **Per-App Language Profile & Mode Defaults:** Automatically switches locale or mode per application (e.g., `en` in technical/work tools, `es` in personal chats, or `strictMode` inside practice contexts).
  * **App-Aware Smart Spacing & Punctuation:** Enables smart spacing and retroactive space removal before closing punctuation (`.`, `,`, `?`, `!`, `)`) in prose/chat apps while applying minimal/rawer injection in code editors, terminals, and IDEs.
  * **Smarter Carousel, Undo & Blocklist:** Keeps `REPLACE` backspace counts and Chord-Level Undo accurate even after brief window switches, and enforces the app blocklist (password managers, games, remote desktop/VM viewers).
  * **Intrinsic Proper Nouns & Auto-Capitalization:** Combines `sentence_start_pending` with lexicon flags for intrinsic proper nouns/acronyms (`I`, `I'm`, `I've`, `Monday`–`Sunday`, `January`–`December`, `NASA`, `SQL`, `API`, `España`, `México`), keeping lowercase variants reachable via the Spacebar Carousel when dual-case pairs exist (`may`/`May`, `mark`/`Mark`).

---

## 3. Data Structures, 64-Bit Bitmasks & Lexicon Schema

To achieve single-cycle, average $O(1)$ lookup latency inside the native **Rust** core (and its **WASM** compilation target) using native unsigned 64-bit integers (`u64`—completely avoiding JavaScript's signed Bit-31 pitfall), the lexicon uses a **three-level lookup strategy**:

1. **Ordered Skeleton Hash Map (`String -> LexiconEntry`):** Primary index for Arpeggio mode (`Δt >= 20 ms`), preserving exact key order (`Key 1` = Bass Note + consonants + operators).
2. **Initial-Anchored 64-Bit Bitmask Index (`(char, u64) -> LexiconEntry`):** Primary unordered index for Pure Chord mode (`Δt < 20 ms`), anchoring on the first **root** letter (`initialChar`) while tolerating out-of-order nuance keys.
3. **Unanchored 64-Bit Bitmask Index (`u64 -> LexiconEntry`):** Fallback index for Pure Chord mode whenever simultaneous NKRO matrix scanning reports a nuance key 1 ms before the initial letter (e.g., `d-e-c` instead of `e-d-c`). Strict initial anchoring remains enforced for Arpeggio mode.

### 64-Bit Chord Bitmask Allocation (`u64`)

Moving to a 64-bit schema reserves generous space for future languages and hardware capabilities without breaking compatibility:

| Bit Range | Width | Allocation | Purpose |
| --- | --- | --- | --- |
| **Bits 0–31** | 32 bits | **Active Profile Letters / Graphemes** | Encodes the unordered root letters/graphemes of the active language profile (`A`–`Z` plus language-specific graphemes such as Spanish **`Ñ`** in *niño*, *año*, *mañana*, *español*, and future extended alphabets). |
| **Bits 32–47** | 16 bits | **Vowels & Diacritics** | Encodes core vowels (`A, E, I, O, U`) plus language-specific vowels/diacritics for runtime Law 5 minimal-pair filtering. |
| **Bits 48–63** | 16 bits | **Morphological Operators & Extension Flags** | Dedicated flags for Prefix (`Caps`/`W`), Nominalizer (`;`/`K`), Adv/Quality (`'`/`H`), Past (`,`), Progressive/Future (`.`), Plural (`Ñ`/`;` physical `R5`), compound two-key operators (`,n`, `,d`, `.n`), and spare extension flags. |

* **Ergonomic Justification for the 64-Bit Ceiling:** A human pair of hands (10 fingers) comfortably spans roughly 40–55 reachable alphanumeric, diacritic, and modifier keys on a standard keyboard. A 64-bit mask matches this biomechanical ceiling cleanly—fitting every grapheme, vowel/diacritic, and operator human hands can physically chord inside a single native 64-bit CPU register (`u64`).
* **Future-Adoption Vision (Split Spacebar & Extended Hardware):** If QwertyChords achieves broad adoption, the spare headroom inside the 64-bit mask (particularly in Bits 48–63) enables supporting advanced hardware scenarios—such as a **split spacebar** where left and right thumb bars act as independent sustain, layer, or modifier pedals—without altering the core bitmask width.
* **Positional Extraction & Collision Prevention:**
  * When a prefix operator (`Caps Lock` in `en`, `W` in `es`) is pressed, `initialChar` anchors on the **first root letter**, while the prefix sets its operator bit in Bits 48–63.
  * Dual-role Spanish letters are separated during extraction: initial `H` (*hola*) sets its grapheme bit in Bits 0–31, whereas non-initial `H` (*-mente*) sets the adverbial/quality operator bit in Bits 48–63; loanwords starting with `W` (*wifi*) match via exact root lookup or normal QWERTY.
  * Compound two-key operators (English `,n`; Spanish `,d`, `.n`) set dedicated flags in Bits 48–63 so they never collide with root consonants `n` or `d` under Law 3 idempotency (e.g., *cantar* `cnt` + `.n` stays distinct from `cnt.`).

### Compiled Lexicon Reference Schema (`lexicon.{locale}.json`)

The offline compiler sorts entries by corpus frequency and exports both a **full desktop bundle** (~50k words) and a **compact, gzipped web bundle** sliced to the **top 5,000–10,000 most-used words** for instant Web Playground loading:

```json
{
  "locale": "en",
  "version": "1.0.0",
  "tier_bundle": "web_10k",
  "chordL1": {
    "bt": {
      "bitmask_base": "0x0000000000010001",
      "candidates": [
        { "word": "but", "tier": 1, "shortcut": "bt" },
        { "word": "bet", "tier": 1, "shortcut": "bte" },
        { "word": "bit", "tier": 1, "shortcut": "bti" },
        { "word": "boat", "tier": 1, "shortcut": "bto" },
        { "word": "bat", "tier": 1, "shortcut": "bta" }
      ],
      "vowel_overrides": {
        "a": ["bat"],
        "e": ["bet", "beat"],
        "i": ["bit", "bite"],
        "o": ["boat", "boot", "bot"]
      }
    },
    "dvlp;": {
      "bitmask_base": "0x0002000000005404",
      "candidates": [
        { "word": "development", "tier": 2, "shortcut": "dvlp;" }
      ]
    },
    "mnd": {
      "bitmask_base": "0x0000000000001808",
      "candidates": [
        { "word": "Monday", "tier": 1, "shortcut": "mnd", "intrinsic_cap": true }
      ]
    }
  },
  "chordL2_phrases": {
    "ihv": "I have",
    "dyo": "do you",
    "int": "in the",
    "frx": "for example",
    "brb": "BRB",
    "omg": "OMG",
    "imo": "IMO",
    "tbh": "TBH",
    "idk": "IDK"
  }
}

```

---

## 4. Offline Compiler Pipeline & Monorepo Structure

The heavy linguistic work—corpus frequency ingestion, Zipf sorting, Tier 1 canonical extraction, Tier 2 sonorant/clutter reduction (including rightmost elision and English non-initial `y` aliases), 64-bit encoding, and exporting both full desktop and compact 5k–10k web bundles—runs offline in Python so the runtime engine remains lightweight and deterministic. *(Offline accuracy/collision evaluation metrics will be wired into `compiler/src/evaluation/` once the base lexicons are created.)*

```text
qwertychords/
├── .github/
│   └── workflows/
│
├── docs/
│   ├── adr/                            # Architecture Decision Records (Spacebar, Rust/WASM, 64-bit Bitmask)
│   ├── architecture/                   # System specs (Architecture.md)
│   ├── diagrams/                       # PlantUML / Mermaid sources
│   └── specification/                  # Linguistic & biomechanical specs (Documentation.md)
│
├── spec/
│   ├── schemas/                        # Shared contracts (lexicon, config, custom ChordL2 schemas)
│   └── conformance/                    # Language-agnostic golden KeyStroke -> Output/HUD test fixtures
│
├── compiler/                           # [OFFLINE PIPELINE - Python 3.11+]
│   ├── data/
│   │   ├── raw/                        # Raw frequency corpora (gitignored)
│   │   ├── interim/                    # Cleaned / lemmatized intermediate artifacts
│   │   ├── dictionaries/               # Hand-curated ChordL2 phrases, abbreviations & overrides (tracked)
│   │   └── processed/                  # Compiled lexicon bundles (compact 5k–10k web + full desktop)
│   ├── src/
│   │   ├── pipeline/                   # Ingestion, Tier 1/2 extraction, 64-bit encoding, web/desktop slicing
│   │   ├── profiles/                   # Language profile rules (en, es, future locales)
│   │   └── evaluation/                 # Post-lexicon Zipf accuracy, collision & KSPC reports
│   └── tests/
│
├── packages/
│   ├── engine/                         # [DOMAIN CORE - Pure Rust, 0 UI/OS deps; native + WASM]
│   │   ├── src/
│   │   │   ├── application/            # QwertyChordsEngine facade & orchestration
│   │   │   ├── buffer/                 # In-RAM per-app rolling buffers, capitalization & smart spacing
│   │   │   ├── hud/                    # 3-row, 3-tone HUD state projector (with discovery row)
│   │   │   ├── lexicon/                # Exact + anchored/unanchored 64-bit lookup & vowel filter
│   │   │   ├── ports/                  # Driving & driven traits (input, output, HUD, lexicon, config, user lexicon)
│   │   │   ├── profiles/               # Runtime language profiles (en, es)
│   │   │   ├── state/                  # Temporal FSM, Legato/Anchor buffer, ChordL1 Carousel & ChordL2
│   │   │   ├── types/                  # Domain DTOs & contracts
│   │   │   └── wasm/                   # WebAssembly bindings for the Web Playground
│   │   └── tests/
│   │
│   └── ui/                             # [SHARED REACT UI - Used by Web & Desktop]
│       └── src/
│           ├── components/             # HudOverlay, VirtualKeyboard, PostureGuide, Settings
│           └── styles/
│
├── apps/
│   ├── web/                            # [WEB PLAYGROUND - Vite + React + WASM Engine]
│   │   ├── public/
│   │   │   └── lexicons/               # Compact 5k–10k gzipped web lexicon bundles
│   │   ├── src/
│   │   │   ├── adapters/               # DOM listener, text emitter, local storage config, WASM bridge
│   │   │   ├── hooks/
│   │   │   ├── lessons/                # Interactive exercises & KRO / rollover calibration
│   │   │   └── pages/
│   │   └── tests/
│   │
│   └── desktop/                        # [NATIVE OS RUNTIME - Tauri 2.0 + Native Rust Engine]
│       ├── src/                        # Floating caret-following HUD & tray settings frontend
│       └── src-tauri/
│           ├── icons/
│           └── src/
│               ├── adapters/           # OS-specific scan-code hooks, Unicode emitters & app detector
│               └── bridge/             # Native Rust engine wiring, global hotkey & tray/config IPC
│
└── README.md

```

### Core Domain Contracts (`packages/engine/src/types` — Rust Core & WASM Boundary)

The canonical domain structs live in Rust (`packages/engine/src/types`) and are mirrored across the WASM boundary for the Web Playground and shared React UI (`packages/ui`):

```typescript
export type Locale = 'en' | 'es';
export type ArpeggioStyle = 'LEGATO_CONSECUTIVE' | 'ANCHOR_HOLD';
export type Layer = 'QWERTY' | 'ChordL1' | 'ChordL2';
export type HudPositionMode = 'FOLLOW_CARET' | 'CUSTOM_FIXED';

export interface HudPreferences {
  enabled: boolean;              // Allows deactivating HUD completely
  positionMode: HudPositionMode; // Default: 'FOLLOW_CARET'
  customOffset?: { x: number; y: number };
  opacity: number;               // User-configurable HUD opacity (0.1..1.0)
}

export interface EngineConfig {
  locale: Locale;
  overlapThresholdMs: number;    // Default: 25 ms (calibratable for >80 WPM rollover)
  chordWindowMs: number;         // Default: 20 ms (Pure Chord vs. Arpeggio)
  spaceHoldThresholdMs: number;  // Default: 150 ms (Single-key Space overlap safeguard)
  carouselTimeoutMs: number;     // Post-release waiting limit for ChordL1 Spacebar Carousel
  arpeggioStyle: ArpeggioStyle;  // Consecutive Legato vs. Sustained Initial Key
  prefixOperatorKey: 'CapsLock' | 'Tab'; // Remappable English prefix key (CapsLock stays normal in QWERTY)
  toggleHotkey: string;          // User-configurable global enable/disable shortcut
  enableChordL2: boolean;        // Toggles Spacebar Phrase, Abbreviation & Custom Layer
  strictMode: boolean;           // Training mode: requires chords/arpeggios to advance
  hud: HudPreferences;
  appBlocklist: string[];        // Stable process/app IDs excluded from hooks/injection
}

export interface KeyStroke {
  physicalCode: string;          // Physical scan code: 'KeyE', 'Semicolon', 'Space', 'CapsLock'
  logicalChar: string;           // Layout-aware normalized letter/symbol
  timestamp: number;             // Monotonic high-resolution timestamp (ms)
  modifiers: {
    ctrl: boolean;
    alt: boolean;
    meta: boolean;
    shift: boolean;
  };
}

export interface AppContextBuffer {
  appId: string;                 // Stable process/app identity (e.g., 'chrome.exe', 'Code.exe')
  recentTokens: string[];        // Lightweight bounded ring buffer (RAM-only)
  sentenceStartPending: boolean; // Auto-cap flag; reset on Backspace or mouse click
  lastEmittedLength: number;
  lastRawKeys: string;           // Used for immediate Backspace Chord-Level Undo
  carouselIndex: number;
}

export interface HudCandidate {
  word: string;
  shortcutHint?: string;         // Direct disambiguating chord (e.g., 'bta', 'dvlp;', 'mdca')
  tier: 1 | 2;                   // Strictly orthographic tiers
}

export interface HudState {
  visible: boolean;
  layer: Layer;
  rawExecution: string;
  row1Primary: HudCandidate[];   // High-freq exact initial (Carousel Active: Slot 0 Bold, 1..n Italic)
  row2Secondary: HudCandidate[]; // Low-freq exact initial (Dimmed)
  row3Discovery: HudCandidate[]; // Permuted neighbors with different initial (Visual Only — non-Carousel)
}

export interface OutputCommand {
  type: 'INSERT' | 'REPLACE' | 'UNDO_LAST_CHORD' | 'PASS_THROUGH';
  deleteCount: number;           // Backspaces dispatched during Carousel cycling or Chord Undo
  textToInsert: string;
}

```

---

## 5. Runtime Resolution Sequences

### Sequence A: `ChordL1` Word Chord with Vowel Disambiguation (`c` + `a` + `s` + `t`)

1. **Physical Input:** User strikes `c`, `a`, `s`, and `t` within an `18 ms` window (`Δt` under `20 ms`).
2. **FSM Classification:** `InputStateMachine` enters `CAPTURING_L1`, detects Pure Chord articulation, and lifts to `EVALUATING_L1` on release.
3. **64-Bit Bitmask Extraction:** `MorphoLexicalResolver` reads the initial anchor (`c`), masks Bits 0–31 for the consonant skeleton (`c_s_t`), and queries `(initialChar, u64)` (falling back to unanchored `u64` if matrix scanning reported keys out of order) to retrieve the collision bucket (`["cost", "cast", "cyst"]`).
4. **Vowel Filtering:** The engine detects the `a` bit active in Bits 32–47, queries `vowel_overrides["a"]`, and resolves `"cast"` (applying Title Case automatically if `Shift` was held or `sentence_start_pending` is true in the active `AppContextBuffer`).
5. **Emission:** `ITextOutputPort` emits `INSERT("cast")` via Unicode injection, updates the app's in-RAM buffer, and transitions to `COOLDOWN`.

### Sequence B: Post-Release Spacebar Carousel & `ChordL2` Transition

1. **`ChordL1` Collision:** User executes `w` + `k` and releases $\rightarrow$ Engine emits `"week"` (Rank #1), projects `HudState` (Row 1: `**week** | *wake* | *weak*`), starts the **`carouselTimeoutMs`** timer, and enters `CAROUSEL_ACTIVE`.
2. **Post-Release Carousel Tap:** Within the timeout window, user taps `Space` alone (down and up with no overlapping keys) $\rightarrow$ Engine dispatches `REPLACE(deleteCount: 4, textToInsert: "wake")` using the active app's `AppContextBuffer`.
3. **`ChordL2` Transition:** User holds **`Space` first (mandatory)** and strikes `i` + `h` + `v` (or `i` + `d` + `k`) $\rightarrow$ Engine commits `"wake"`, inserts a trailing space, enters `CAPTURING_L2`, resolves `chordL2_phrases["ihv"]` (`"I have"`) or `"idk"` (`"IDK"`), and emits directly with no Carousel.

---

## 6. Performance Targets & Non-Functional Specifications

The figures below represent engineering targets and initial resource estimates for the reference desktop and web implementations (to be benchmarked once lexicons are compiled):

* **Target End-to-End Latency (`<2 ms` Desktop):** Running the Rust domain core **natively inside Tauri's Rust process** eliminates WebView IPC from the keystroke hot path, keeping latency under `2 ms` from final key-release (`KEY_UP`) to OS Unicode injection even when the HUD WebView is hidden or throttled by the OS.
* **Fast Web Playground Delivery (WASM + Sliced Lexicon):** Compiling the exact same Rust core to **WebAssembly (WASM)** paired with a frequency-sorted, gzipped **5,000–10,000-word web lexicon** keeps initial browser downloads compact and responsive.
* **Estimated Desktop Memory Footprint:** Roughly `10–20 MB` RAM per loaded 50,000-word desktop language profile plus negligible per-app in-RAM ring buffers.
* **Hardware Rollover Resilience (2KRO to NKRO):** Standard non-NKRO laptop membranes commonly drop keys during 4-to-5-key simultaneous strikes. **Consecutive Legato Arpeggiation** avoids matrix ghosting by keeping only 2 keys physically overlapped at any instant while maintaining the same `ChordL1` and `ChordL2` grammar.
* **Privacy & Strictly In-RAM Context:** All dictionary lookups, custom `ChordL2` snippets, per-app rolling buffers, and keystroke processing remain strictly local in volatile RAM with no disk logging of keystrokes, no network calls, and zero telemetry.
