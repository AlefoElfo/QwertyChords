# QwertyChords

**A high-speed, hybrid typing system for standard QWERTY keyboards using consonant skeletons (abjad), morphemic compression by "playing" 🎵 chords or 🎶 legato arpeggios.**

> This project was initially designed in Spanish. Both languages share the same core engine, with dedicated language profiles handling each language's specific rules.

For years, I looked for ways to break past my typing speed plateau. I went from refining my touch-typing on QWERTY to learning Dvorak, and eventually discovered stenography. While steno offers remarkable speed, traditional steno systems are walled gardens: they demand specialized hardware and force you to memorize thousands of arbitrary chord combinations with steep, non-intuitive learning curves.

I didn't want to throw away my regular keyboards, nor did I want to spend years memorizing an abstract shorthand language. As a linguist, I spent several months designing a better approach from first principles.

Meet **QwertyChords**. It turns any standard keyboard into a layered instrument—with no manual mode switching required.

---

## 🧭 How the Layers Work

You stay in normal QWERTY at all times and naturally step up into chords or phrases whenever you overlap keys:

```mermaid
flowchart LR
    L0["<b>Base: Standard QWERTY</b><br/>Normal typing & OS shortcuts"]
    L1["<b>Layer 1: Word Chords</b><br/>1st letter + up to 4 keys of the target word"]
    L2["<b>Layer 2: Phrase & Custom</b><br/>Space + 2 to 4 keys"]

    L0 -->|"Overlap keys<br/>(chord or arpeggio)"| L1
    L1 -->|"Anchor with Space<br/>for phrases & snippets"| L2

```

* **Base Layer — Standard QWERTY:** Your everyday keyboard, untouched. Single sequential keystrokes, punctuation, and OS shortcuts (`Ctrl+C`, `Cmd+Tab`) pass straight through as usual.
* **Layer 1 — Word Chords:** Activates automatically when you overlap 2 to 5 keys. For example, to write **`Music`**:
  * **Mandatory:** Attach the first letter of the target word (**`M`**)
  * **Optional:** Add up to 4 keys using consonant skeletons and morphological operators (**`sc`**)
  * **Result:** Outputs **`Music`** (or inflected forms when paired with an operator)
* **Layer 2 — Phrase & Custom Chords:** Activates when you hold **`Space`** as your first key together with 2 to 4 keys. It outputs high-frequency multi-word phrases (*I have*, *do you*, *in the*) or your own custom snippets, emails, and code shortcuts.

---

## ⚡ How It Works in 10 Seconds

Read this sentence: *"Ths sntnc s stll cmpltly rdbl."*

Your brain already recognizes words primarily by their initial letter and consonant frame. Instead of typing every single letter one by one, **QwertyChords** lets you strike the skeleton of a word all at once (and for short 3–4 letter words like *cat* or *boat*, you can simply chord the full letters):

| What you press | What appears on screen | Why it feels natural |
| --- | --- | --- |
| **`h` + `l**` | **hello** | First letter (`h`) + core consonant (`l`). Double letters collapse automatically. |
| **`e` + `n` + `r` + `g**` | **energy** | First letter (`e`) + main consonants (dropping vocalic `y`). |
| **`b` + `a` + `k` + `r**` | **baker** | Add a vowel to pinpoint the exact word (*baker* vs. *biker*). |
| **`e` + `d` + `c` + `;**` | **education** | Right-hand punctuation keys (like `;` or `.`) act as smart suffixes inside chords (*-tion*, *-ing*, *-ed*, *-ly*). |
| **`w` + `r` + `k` + `.**` | **working** | Root skeleton (`wrk`) + `.` (*-ing* operator). |

---

### 🧩 Smart Prefixes & Suffixes (Operators)

To keep all 26 letters free for English roots, prefixes and suffixes map to **`Caps Lock`** (remappable to `Tab` for compact boards or browser use) and the **right-hand punctuation cluster**:

- **`Caps Lock`** *(or `Tab`)* → *un- / dis- / in- / im- / -n't* (`Caps + psbl` = **impossible**, `Caps + knw` = **unknown**, `Caps + do` = **don't**)
- **`;`** → *-tion / -sion / -ment* (`act;` = **action**, `dvlp;` = **development**)
- **`'`** → *-ly / -ness / -ity* (`qck'` = **quickly**, `knd'` = **kindness**)
- **`,`** → *-ed / irregular past* (`wrk,` = **worked**, `do,` = **did**; add `n` for irregular participles like `do,n` = **done**)
- **`.`** → *-ing / -er* (`wrk.` = **working**, `rd.` = **reading**)

👉 *When tapped normally on their own, punctuation keys still type normal punctuation.*

---

### 🚀 Layer 2: Spacebar Phrases & Custom Chords

Hold **`Space`** as your first key and chord 2 to 4 letters to output entire phrases or personal shortcuts in one strike:

- **Pronoun + Auxiliary:** `Space + ihv` → **I have** | `Space + idnt` → **I don't**
- **Questions:** `Space + dyo` → **do you** | `Space + hvy` → **have you**
- **Glue Phrases:** `Space + int` → **in the** | `Space + frx` → **for example**
- **Custom Snippets:** Map `Space` + any memorable skeleton to email addresses, code blocks, or technical terms.

---

### 🔄 Cycle Matches Just Like `Alt + Tab`

What happens when multiple words share the same consonant skeleton, like **week**, **wake**, and **weak** (`w` + `k`)?

1. Press **`w` + `k`** → QwertyChords immediately outputs the most frequent match: **week**.
2. While holding the chord (or staying in the arpeggio), tap **`Space`** → It swaps **week** in place for the next match: **wake**.
3. Keep typing normally to lock in your choice and move on.

> 👉 **Note:**
>
> * **Chord (held) + `Space`** = Cycle alternative words
> * **`Space` (held) + Chord** = Layer 2 (Phrases & Custom Chords)

---

## ⌨️ Works on Any Keyboard (Desktop or Laptop)

Most standard laptop keyboards block signals when you press 4 or 5 keys at the exact same millisecond (*key ghosting*). **QwertyChords** solves this by letting you execute the same word in two ways:

- **Simultaneous Chords (For Mechanical / N-Key Rollover Keyboards):** Press the keys together like a piano chord and release.
- **Legato Arpeggios (For Laptops & Standard Keyboards):** Press the **first letter** of the word and roll your fingers across the remaining consonants—like strumming a guitar or playing a piano arpeggio. As long as your keys overlap slightly (or you hold the first letter down), the engine groups them into a single word.

---

## ✨ Why You'll Love It

- **No Productivity Drop:** You don't have to toggle modes. Type a complex password, code variable, or unfamiliar name letter-by-letter in normal QWERTY, then chord the next ten words at speed.
- **Strictly Orthographic & Predictable:** QwertyChords indexes only correctly spelled words—no messy phonetic guesswork. If you're unsure how to spell a word, type it normally in QWERTY and let your OS or browser spellchecker handle it.
- **Learn as You Type:** A compact, non-intrusive 2-row pop-up beneath your cursor shows alternative matches and quietly teaches you the fastest shortcut for any word.
- **Try in Your Browser:** No installations or drivers required to test it out. Open the web playground, run the quick keyboard rollover check, and start chording right away.

---

## 🚀 Getting Started

1. **Web Playground (No Install):** Practice with interactive lessons, a live visual keyboard, and ergonomic finger-posture guides directly in your browser.
2. **Desktop App (Windows / macOS / Linux):** A lightweight background app built with Tauri and Rust that brings **QwertyChords** to every application on your computer—from VS Code and Notion to your browser.

---

## 📐 The 5 Core Rules (Layer 1)

Every Layer 1 chord or arpeggio is governed by five deterministic laws:

1. **Law 1 — Initial Letter Invariance:** The first key registered **must** be the word's true first letter (vowel or consonant), unless an explicit Prefix Operator (`Caps Lock`) is used.
2. **Law 2 — Consonant Skeleton & The 5-Key Cap:** Following the initial letter, press subsequent consonants in orthographic order. **5 physical keys are enough** (`1st letter + up to 4 consonants/operators`). For short 3–4 letter monosyllables (*cat, boat, and*), chord the full letters.
3. **Law 3 — Automatic Idempotency:** Double letters and repeated consonants within the same execution collapse into a single keystroke (*hello* → `hl`; *coffee* → `cf`; *system* → `stm`).
4. **Law 4 — Conditional Sonorant & Clutter Elision:** In skeletons longer than 3 keys, weak sonorants (`l, r, m, n`), glides (`w, y`), and orthographic clutter (`gh`, `ck`, `tch`, medial `h` in digraphs) may be optionally omitted (*problem* → `pblm`, *important* → `iprt`, *through* → `thr`, *back* → `bk`).

> **3-Key Safety Floor:** Elision is disabled if dropping a consonant would reduce the chord to 2 keys (*part* requires `prt`, not `pt`; *work* requires `wrk`, not `wk`).

1. **Law 5 — Dynamic Vowel Disambiguation:** Add a root vowel or silent `e` anytime to filter minimal pairs in one strike (`bt` → **but**; `bta`/`bat` → **bat**; `pln` → **plan** vs. `plne` → **plane**).

---

## 📚 Want to Dive Deeper?

Curious about the linguistic theory, **Zipf's Law** frequency ranking, the **Taubman piano technique** for ergonomic chording, full English/Spanish language profiles, or the **Hexagonal TypeScript/Rust architecture**?

👉 **[Read the Full Technical Documentation](https://www.google.com/search?q=./DOCUMENTATION.md)**
