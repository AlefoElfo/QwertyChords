# QwertyChords — System Architecture Specification

This document defines the technical architecture for **QwertyChords**, a low-latency, hybrid QWERTY-chording input engine supporting modular language profiles (`en`, `es`, and future languages). The system uses a **Hexagonal Architecture (Ports and Adapters)** so a single pure-TypeScript domain core powers both a zero-install Web Playground and a native desktop runtime (Tauri + Rust) without duplicating linguistic or state-machine logic.

---

## 1. Hexagonal Architecture (UML)

The domain core sits inside the hexagon with zero UI or operating-system dependencies. All external interactions cross explicitly defined **Input (Driving) Ports** and **Output (Driven) Ports**.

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
    }
    class RustOsKeyHook <<Driving Adapter>> {
        +startGlobalHook()
        +suppressRawEvent()
        -forwardToCore(ev: KeyStroke)
    }
}

package "Input Ports" as InPorts {
    interface IKeyInputPort {
        +handleKeyDown(stroke: KeyStroke) : void
        +handleKeyUp(stroke: KeyStroke) : void
        +updateConfig(cfg: EngineConfig) : void
        +setLanguageProfile(locale: string) : void
    }
}

package "Domain Core (Hexagon)" as Core {
    class QwertyChordsEngine <<Application Facade>> {
        -config: EngineConfig
        +handleKeyDown(stroke: KeyStroke) : void
        +handleKeyUp(stroke: KeyStroke) : void
    }
    class InputStateMachine <<FSM>> {
        -state: EngineState
        -activeLayer: 1 | 2
        -buffer: KeyStroke[]
        +evaluateOverlap(stroke: KeyStroke) : Transition
        +classifyArticulation() : Chord | Arpeggio
    }
    class MorphoLexicalResolver <<Domain Service>> {
        +resolveLayer1(exec: Execution, profile: ILanguageProfile) : Candidate[]
        +resolveLayer2(keys: string) : string
        +applyVowelFilter(candidates: Candidate[], vowels: string) : Candidate[]
    }
    interface ILanguageProfile <<Strategy>> {
        +locale: string
        +operators: OperatorMap
        +elidableRules: ElisionRule[]
        +vowelStrategy: Nuclear | Terminal
    }
    class HudProjector <<Domain Service>> {
        +project(raw: string, candidates: Candidate[]) : HudState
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
        +lookupExact(skeleton: string) : LexiconEntry
        +lookupBitmask(initial: string, mask: number) : LexiconEntry
        +lookupLayer2(chord: string) : string
    }
}

package "Driven Adapters" as Driven {
    class WebDomTextEmitter <<Driven Adapter>> {
        +emit(cmd: OutputCommand) : void
    }
    class RustOsTextEmitter <<Driven Adapter>> {
        +emit(cmd: OutputCommand) : void
        -sendBackspaces(count: number)
        -injectUtf8(text: string)
    }
    class ReactHudOverlay <<Driven Adapter>> {
        +renderHud(state: HudState) : void
        +hideHud() : void
    }
    class CompiledLexiconStore <<Driven Adapter>> {
        -tier1And2Index: Map<string, LexiconEntry>
        -bitmaskIndex: Map<number, LexiconEntry>
        -customLayer2: Map<string, string>
        +lookupExact(skeleton: string) : LexiconEntry
        +lookupBitmask(initial: string, mask: number) : LexiconEntry
        +lookupLayer2(chord: string) : string
    }
}

' Enforce strict left-to-right architectural column order
Driving -[hidden]right-> InPorts
InPorts -[hidden]right-> Core
Core -[hidden]right-> OutPorts
OutPorts -[hidden]right-> Driven

' Driving Adapters -> Input Ports
WebDomKeyListener --> IKeyInputPort : normalizes DOM events
RustOsKeyHook --> IKeyInputPort : normalizes OS scan codes

' Input Ports -> Domain Core
IKeyInputPort <|.. QwertyChordsEngine

' Internal Domain Core relationships
QwertyChordsEngine *-- InputStateMachine
QwertyChordsEngine *-- MorphoLexicalResolver
QwertyChordsEngine *-- HudProjector
MorphoLexicalResolver --> ILanguageProfile : applies profile rules

' Domain Core -> Output Ports
QwertyChordsEngine --> ITextOutputPort : emits INSERT / REPLACE
QwertyChordsEngine --> IHudOutputPort : pushes 2-row HUD state
MorphoLexicalResolver --> ILexiconRepository : O(1) lookup

' Output Ports -> Driven Adapters
ITextOutputPort <|.. WebDomTextEmitter
ITextOutputPort <|.. RustOsTextEmitter
IHudOutputPort <|.. ReactHudOverlay
ILexiconRepository <|.. CompiledLexiconStore
@enduml

```

### Ports & Adapters Boundary Summary

| Architectural Layer | Responsibility | Concrete Implementations |
| --- | --- | --- |
| **Driving Adapters (Input)** | Capture physical `KEY_DOWN`/`KEY_UP` scan codes, enforce OS modifier bypass, and normalize timestamps into `KeyStroke` DTOs. | Browser DOM Listener (`apps/web`), Rust OS Low-Level Hook (`apps/desktop`) |
| **Domain Core (Hexagon)** | Pure TypeScript engine: FSM timing classification, Layer 1/Layer 2 routing, language-profile morphological resolution, and HUD projection. | `@qwertychords/engine` (`packages/engine`) |
| **Driven Adapters (Output)** | Inject UTF-8 strings, execute synthetic backspaces for Spacebar Carousel replacements, render the 2-row inline HUD, and load compiled lexicons. | DOM Textarea Injector, Rust `SendInput`/Enigo Emitter, React HUD, JSON/SQLite Lexicon Store |

---

## 2. Core Architectural Components

### 2.1. Input Adapters (OS Hook & Web Listener)

Captures raw `KEY_DOWN` and `KEY_UP` events before they reach the active editor:

* **Immediate OS Modifier Bypass:** Combinations involving `Ctrl`, `Alt`, `Win`, or `Cmd` bypass the engine with no buffering so system shortcuts (`Ctrl+C`, `Alt+Tab`) remain intact.
* **Event Suppression:** On the desktop adapter (Tauri + Rust), raw keystrokes are suppressed while the FSM buffers an active chord, preventing fragmented characters from flashing on screen. In the desktop runtime, `Caps Lock` toggling is also intercepted when used as the English prefix operator so the OS Caps Lock LED stays off; in browser environments where OS-level `Caps Lock` suppression is restricted, users can remap the prefix operator to `Tab`.

### 2.2. Temporal Input State Machine (FSM)

Distinguishes standard sequential typing from Layer 1 Word Chords, Layer 2 Spacebar Phrases, and Spacebar Carousel cycling using three configurable timing thresholds (`overlapThresholdMs`, `chordWindowMs`, and `spaceHoldThresholdMs`):

```plantuml
@startuml
top to bottom direction
skinparam shadowing false

[*] -down-> NORMAL_QWERTY

NORMAL_QWERTY -down-> CAPTURING_L1 : Key overlap >= 25 ms\n(Key1 != Space)
NORMAL_QWERTY -right-> SPACE_PENDING : KeyDown(Space) as Key1

SPACE_PENDING -left-> NORMAL_QWERTY : KeyUp(Space) alone OR\n1-key overlap < 150 ms
SPACE_PENDING -down-> CAPTURING_L2 : Space + >=2 keys OR\nhold >= 150 ms

CAPTURING_L1 -down-> EVALUATING_L1 : All keys lifted (Legato) OR\nKey1 lifted (Anchor)
EVALUATING_L1 -down-> CAROUSEL_ACTIVE : Multi-candidate match emitted
EVALUATING_L1 -right-> COOLDOWN : Single-candidate match emitted

CAPTURING_L2 -down-> EVALUATING_L2 : All keys lifted
EVALUATING_L2 -down-> COOLDOWN : Phrase / custom snippet emitted

CAROUSEL_ACTIVE --> CAROUSEL_ACTIVE : Tap Space alone\n(Cycle Zipf candidate)
CAROUSEL_ACTIVE -right-> SPACE_PENDING : Hold Space + chord keys\n(Commit L1 + start L2)
CAROUSEL_ACTIVE -left-> NORMAL_QWERTY : Any letter / punctuation / Enter\n(Commit)

COOLDOWN -up-> NORMAL_QWERTY : pressed_keys == 0
@enduml

```

* **`NORMAL_QWERTY`:** Sequential typing where keystrokes have less than `25 ms` of overlap emits characters 1-to-1.
* **`CAPTURING_L1` (Word Layer):** Activated when two or more non-Space keys overlap by at least `25 ms`. Classifies articulation automatically:
* **Pure Chord (`Δt` between Key 1 and Key 2 under `20 ms`):** Simultaneous strike on NKRO hardware; supports order-independent fallback.
* **Arpeggio (`Δt` at least `20 ms`):** Sequential roll preserving Key 1 as the initial letter. Supports **Consecutive Legato** (`LEGATO_CONSECUTIVE`, resolves when `pressed_keys == 0`) and **Sustained Anchor** (`ANCHOR_HOLD`, resolves when Key 1 is lifted).

* **`SPACE_PENDING` & `CAPTURING_L2` (Phrase & Custom Layer):** Prevents accidental Spacebar rollover misfires during fast typing. A brief single-letter overlap with `Space` (under `150 ms`) passes through as a normal space plus character, whereas `Space` held with 2 to 4 keys immediately enters **Layer 2**.
* **`CAROUSEL_ACTIVE`:** Entered after a Layer 1 chord emits a word with multiple valid matches. Tapping `Space` alone dispatches a `REPLACE` command to swap in the next Zipf-ranked candidate; holding `Space` with chord keys commits the Layer 1 word, appends a space, and transitions into Layer 2.

### 2.3. Morpho-Lexical & Disambiguation Engine

Resolves executions against the active **`ILanguageProfile`** using a strictly orthographic **Two-Tier** pipeline (no phonetic misspelling guesswork):

* **Tier 1 (Canonical Orthographic Skeleton):** Exact initial letter + normative consonants (plus full-letter chords for short 3–4 letter English monosyllables like `cat`, `boat`, `and`).
* **Tier 2 (Ergonomic Reduction & Morphological Operators):** Valid Law 4 sonorant/clutter elisions above the 3-key safety floor and language-specific morphological operators:
* **English (`en`):** `Caps Lock` (or `Tab`) prefix + right-hand punctuation (`;`, `'`, `,`, `.`) + irregular participle `,n`.
* **Spanish (`es`):** Low-frequency letters (`W`, `K`, non-initial `H`) + right-hand punctuation (`,`, `.`, `Ñ`/`;`).

* **Dynamic Vowel Filtering:** When vowel bits are present inside a chord, the engine filters the retrieved candidate bucket in memory without bloating the static dictionary (prioritizing nuclear/silent-`e` vowels in `en` and terminal/inflectional vowels in `es`).
* **Layer 2 Resolver:** Matches `Space`-anchored chords against built-in language phrase packs (`Space + ihv` $\rightarrow$ `"I have"`, `Space + dla` $\rightarrow$ `"de la"`) and user-defined custom snippets, giving user overrides highest precedence.

### 2.4. Pedagogical HUD Projector

Computes an immutable `HudState` payload whenever a Layer 1 execution returns multiple candidates:

* **Row 1 — Valid Primary & High-Rank Alternatives:** Slot 0 renders in **Tone 1 (Bold/Intense)** as the active word; remaining Row 1 slots render in **Tone 2 (Italic)** with their direct disambiguating shortcut underneath (e.g., `bta`, `dvlp;`, `edcK`).
* **Row 2 — Lower-Frequency Valid Matches:** Renders in **Tone 3 (Dimmed 50% opacity)** with direct shortcuts underneath so users can learn one-strike disambiguations passively.

### 2.5. Output Adapters (Synthetic Emitter & Replacement Buffer)

Translates `OutputCommand` payloads (`INSERT`, `REPLACE`, `PASS_THROUGH`) into concrete text mutations:

* **Direct Injection:** Emits the resolved UTF-8 string with smart spacing around punctuation.
* **Retroactive Replacement Buffer:** Tracks `lastTokenLength`, `activeCandidates`, and `carouselIndex`. On each Spacebar Carousel tap, the emitter dispatches `lastTokenLength` synthetic `BACKSPACE` events followed by the next candidate string.

---

## 3. Data Structures, Bitmasks & Lexicon Schema

To achieve average $O(1)$ lookup latency in TypeScript/V8 (where bitwise operators act natively on 32-bit integers), the lexicon uses a **dual-index strategy**:

1. **Ordered Skeleton Hash Map (`string -> LexiconEntry`):** Primary index for Arpeggio mode, preserving exact key order (`Key 1` + consonants + operators).
2. **Initial-Anchored 32-Bit Bitmask Index (`(initialChar, uint32) -> LexiconEntry`):** Fallback index for Pure Chord mode when simultaneous NKRO matrix scanning reports keys slightly out of orthographic order.

### 32-Bit Chord Bitmask Allocation

| Bit Range | Width | Allocation | Purpose |
| --- | --- | --- | --- |
| **Bits 0–20** | 21 bits | 21 Consonants (`B`–`Z`) | Encodes the unordered consonant set of the chord. |
| **Bits 21–25** | 5 bits | 5 Vowels (`A, E, I, O, U`) | Enables runtime vowel filtering for minimal pairs. |
| **Bits 26–30** | 5 bits | Core Morphological Operators | Flags for Prefix (`Caps`/`W`), Nominalizer (`;`/`K`), Adv/Quality (`'`/`H`), Past (`,`), Progressive/Future (`.`). |
| **Bit 31** | 1 bit | Extended / Plural Flag | Encodes `Ñ`/`;` plural operator (`es`) or extended Layer 2 flag. |

### Compiled Lexicon Reference Schema (`lexicon.{locale}.json`)

```json
{
  "locale": "en",
  "version": "1.0.0",
  "layer1": {
    "bt": {
      "bitmask_base": "0x00010001",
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
        "o": ["boat", "bot"]
      }
    },
    "dvlp;": {
      "bitmask_base": "0x08005404",
      "candidates": [
        { "word": "development", "tier": 2, "shortcut": "dvlp;" }
      ]
    }
  },
  "layer2_phrases": {
    "ihv": "I have",
    "dyo": "do you",
    "int": "in the",
    "frx": "for example"
  }
}

```

---

## 4. Offline Compiler Pipeline & Monorepo Structure

The heavy linguistic work—corpus frequency ingestion, Zipf sorting, Tier 1 canonical extraction, Tier 2 sonorant/clutter reduction, and operator expansion—runs offline in Python so the runtime engine remains lightweight and deterministic.

```text
qwertychords/
├── compiler/                           # [OFFLINE PIPELINE - Python 3.11+]
│   ├── data/
│   │   ├── raw/                        # Frequency corpora (en: SUBTLEX/COCA; es: CREA/FreeLing)
│   │   └── processed/                  # Generated lexicon.en.json & lexicon.es.json
│   ├── profiles/
│   │   ├── en_rules.py                 # Caps/punctuation operators, clutter/sonorant elision, CVC rules
│   │   └── es_rules.py                 # W/K/H/Ñ operators, liquid/nasal elision, terminal vowels
│   └── build_lexicon.py                # Deterministic Tier 1 & Tier 2 compiler
│
├── packages/
│   └── engine/                         # [DOMAIN CORE - Pure TypeScript, 0 UI/OS deps]
│       └── src/
│           ├── ports/                  # IKeyInputPort, ITextOutputPort, IHudOutputPort, ILexiconRepository
│           ├── types/                  # KeyStroke, EngineConfig, HudState, OutputCommand
│           ├── profiles/               # LanguageProfile implementations (en.ts, es.ts)
│           ├── state/                  # FSM, Legato/Anchor buffer, Spacebar Layer 2 & Carousel
│           ├── lexicon/                # Dual O(1) lookup (exact + 32-bit bitmask) & vowel filter
│           ├── hud/                    # 2-row, 3-tone HUD state projector
│           └── index.ts                # QwertyChordsEngine facade
│
├── apps/
│   ├── web/                            # [WEB PLAYGROUND - Vite + React + TypeScript]
│   │   └── src/
│   │       ├── adapters/               # WebDomKeyListener, WebDomTextEmitter, LocalStorageConfig
│   │       └── components/             # PracticeArea, VirtualKeyboard, HudOverlay, KRODiagnostic
│   │
│   └── desktop/                        # [NATIVE OS RUNTIME - Tauri 2.0 (Rust + React)]
│       └── src-tauri/src/
│           ├── hook.rs                 # Global low-level OS keyboard hook & Caps Lock interceptor
│           └── emitter.rs              # Synthetic UTF-8 injection & backspace replacement
│
├── README.md
├── DOCUMENTATION.md                    # Linguistic & biomechanical specification
└── ARCHITECTURE.md                     # This document

```

### Core TypeScript Domain Contracts (`packages/engine/src/types`)

```typescript
export type Locale = 'en' | 'es';
export type ArpeggioStyle = 'LEGATO_CONSECUTIVE' | 'ANCHOR_HOLD';

export interface EngineConfig {
  locale: Locale;
  overlapThresholdMs: number;    // Default: 25 ms (Sequential QWERTY vs. Execution)
  chordWindowMs: number;         // Default: 20 ms (Pure Chord vs. Arpeggio)
  spaceHoldThresholdMs: number;  // Default: 150 ms (Single-key Space overlap safeguard)
  arpeggioStyle: ArpeggioStyle;  // Consecutive Legato vs. Sustained Initial Key
  prefixOperatorKey: 'CapsLock' | 'Tab'; // Remappable English prefix key
  enableLayer2: boolean;         // Toggles Spacebar Phrase & Custom Layer
  strictMode: boolean;           // Training mode: requires chords/arpeggios to advance
}

export interface KeyStroke {
  code: string;                  // Physical scan code: 'KeyE', 'KeyD', 'Space', 'CapsLock'
  char: string;                  // Normalized character or operator token
  timestamp: number;             // Monotonic high-resolution timestamp (ms)
  modifiers: {
    ctrl: boolean;
    alt: boolean;
    meta: boolean;
    shift: boolean;
  };
}

export interface HudCandidate {
  word: string;
  shortcutHint?: string;         // Direct disambiguating chord (e.g., 'bta', 'dvlp;', 'edcK')
  tier: 1 | 2;                   // Strictly orthographic tiers
}

export interface HudState {
  visible: boolean;
  layer: 1 | 2;
  rawExecution: string;
  row1Primary: HudCandidate[];   // Slot 0 = Tone 1 (Bold); Slots 1..n = Tone 2 (Italic)
  row2Secondary: HudCandidate[]; // Tone 3 (Dimmed) lower-frequency valid matches
}

export interface OutputCommand {
  type: 'INSERT' | 'REPLACE' | 'PASS_THROUGH';
  deleteCount: number;           // Backspaces dispatched during Spacebar Carousel cycling
  textToInsert: string;
}

```

---

## 5. Runtime Resolution Sequences

### Sequence A: Layer 1 Word Chord with Vowel Disambiguation (`c` + `a` + `s` + `t`)

1. **Physical Input:** User strikes `c`, `a`, `s`, and `t` within an `18 ms` window (`Δt` under `20 ms`).
2. **FSM Classification:** `InputStateMachine` enters `CAPTURING_L1`, detects Pure Chord articulation, and lifts to `EVALUATING_L1` on release.
3. **Bitmask Extraction:** `MorphoLexicalResolver` reads the initial anchor (`c`), masks bits 0–20 for the consonant skeleton (`c_s_t`), and retrieves the collision bucket (`["cost", "cast", "cyst"]`).
4. **Vowel Filtering:** The engine detects bit 21 (`a`) active in the bitmask, queries `vowel_overrides["a"]`, and resolves `"cast"`.
5. **Emission:** `ITextOutputPort` emits `INSERT("cast")` and transitions to `COOLDOWN`.

### Sequence B: Spacebar Carousel & Layer 2 Phrase Transition

1. **Layer 1 Collision:** User executes `w` + `k` $\rightarrow$ Engine emits `"week"` (Rank #1), projects `HudState` (`**week** | *wake* | *weak*`), and enters `CAROUSEL_ACTIVE`.
2. **Carousel Tap:** User taps `Space` alone (down and up with no overlapping keys) $\rightarrow$ Engine dispatches `REPLACE(deleteCount: 4, textToInsert: "wake")`.
3. **Layer 2 Transition:** User holds `Space` and strikes `i` + `h` + `v` $\rightarrow$ Engine commits `"wake"`, appends a trailing space, enters `CAPTURING_L2`, resolves `layer2_phrases["ihv"]`, and emits `"I have"`.

---

## 6. Performance Targets & Non-Functional Specifications

The figures below represent engineering targets and initial resource estimates for the reference desktop and web implementations (to be benchmarked against full corpora during Phase 1):

* **Target End-to-End Latency:** Under `2 ms` from final key-release (`KEY_UP`) to synthetic OS buffer injection in the Rust/Tauri desktop runtime.
* **Estimated Memory Footprint:** Roughly `10–20 MB` RAM per loaded 50,000-word language profile compiled into hash and bitmask lookup tables.
* **Hardware Rollover Resilience (2KRO to NKRO):** Standard non-NKRO laptop membranes commonly drop keys during 4-to-5-key simultaneous strikes. **Consecutive Legato Arpeggiation** avoids matrix ghosting by keeping only 2 keys physically overlapped at any instant while maintaining the same Layer 1 and Layer 2 grammar.
* **Privacy & Offline Execution:** All dictionary lookups, custom Layer 2 snippets, and keystroke processing remain strictly local in memory with no network calls or keystroke telemetry.
