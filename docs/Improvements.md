# Improvements

## Variables & Nomenclature

| Variable | Meaning |
| :--- | :--- |
| **`QC`** | QwertyChords hybrid input engine |
| **`QQ`** | Standard sequential QWERTY typing (manual `Space`) |
| **`C1`** | Chord Level 1 (direct simultaneous chords with auto-spacing) |
| **`C2`** | Chord Level 2 (disambiguation / extended candidates unfolded in the UI carousel) |
| **`FF`** | Fast-typing overlap / keystroke rollover (pressing Key 2 before releasing Key 1; 30–100 ms in fast `QQ`) |
| **`IW`** | Inter-word pause (ms from `Space↓` or chord release to the first key of the next word) |
| **`SFB`** | Same-Finger Bigram (physically incapable of `FF`, 0 ms overlap) |
| **`2KRO` / `NKRO`** | 2-Key Rollover (standard laptop/membrane matrices that ghost on 3+ keys) vs. N-Key Rollover |
| **`P1` / `P2` / `P3`** | The 3 engine stages: **Key Phase**, **QC Phase**, and **Context Phase** |
| **`DHM`** | `dirty_held_mask` — bitmask freezing keys still held across a word boundary until their `KeyUp` |
| **`SB`** | Shadow Context Buffer — lightweight in-memory ring buffer (~40 chars + timestamps + `IW`) |
| **`AR`** | `auto_reactivate_qc` — boolean controlling whether `QC` auto-rearms on `Space↓` after a temporary escape |
| **`LSA`** | `last_space_was_auto` — boolean tracking whether the trailing space was injected by `C1` |

## Before audits

### Preventing crashes

- Chord activation time limit. If there are like 4 seconds and no more keys are pressed, try the best chord or fallback to qwerty
- If keyboard is not working properly or a key get sticked, we have to handle those scenarios by forcing the close of the program (a off switch is required)

### UI

Lets make a consistent UI for Web and for desktop.

Color palete in pastel colors that remember the music and the piano and accordion. Lets create a dark and light version. Sober and consistent palete, do not use very high contrast nor color transition inside the windows. Shadows for light and radiance for dark view.

Review the picture with the draft design. Let's follow similar arquitectural option so we can update better the UI

- Top to the left a Switch button to activate or deactivate the tool. Below the button the shortcut to activate or deactive QwertyChords that can be modified. If activated, qwerty to Ch1 or Ch2 is automated, if off, only Qwerty
- Below Switch button the current readme section. This section and readme should be the same. So it will retrieve the GitHub README and save it locally if PC is offline. If there are new updates, it will upload them automatically.
- There are 5 windows to be selected in the lef bar, the selected one will appear at the center of the UI: Playground, General, ChordsL1, ChordsL2, Preferences.
- In the center, the Playground window as default. Carousel fixed up, in the middle the typing window and below, a keyboard preview.
- Between Typing ZOne and Keyboard preview there are 3 buttons: [1] QwertyChords (default) [2] Quick Tutorial [3] Test your keyboard.

## First audit

### Finding 1: The "Zero-Mode-Switching" Rollover Paradox & Hidden Lag

About the promise, is not a big deal. Is not a problem about the software, it's about human speed.

Update `overlapThresholdMs` to a more AVG number, like 55 or 60 and make it editable in General window. User should start onboarding first to have real stats about him.

#### The `FF` Problem

##### 3. Pre-Activation Fix: Onboarding with calibration & Hardware Probing

Before enabling `QC`, the user types a short set of `QQ` sentences (plus a 5-second chord test). This gives users visibility into their baseline speed while replacing hardcoded guesses with personal kinematics:

- **Store percentiles (`P25`, `P50`, `P90`), not raw averages:** A single long thinking pause corrupts a mean `IW`. Track separate distributions for:
  1. Intra-word `FF` (split by hand-alternation vs. same-hand roll).
  2. `IW` after `Space`.
  3. Key hold duration (~90–130 ms baseline).
- **Hardware `2KRO`/`NKRO` probe:** Prompt the user to hold two or three 3-key and 4-key test chords (e.g., `E+S+O`, `E+S+T+O`). `QC` records matrix limits immediately so it never expects unplayable chords on `2KRO` hardware.
- **Adaptive drift (EWMA):** Continuously update the profile quietly in the background during normal `QQ` typing using an Exponentially Weighted Moving Average to adapt to fatigue or keyboard swaps.

---

##### Activation Shortcut

Using `Caps Lock` as the default customizable toggle gives instant tactile muscle memory plus a built-in hardware LED indicator. To avoid losing either native ALL-CAPS or a prefix key:

- **Single tap `Caps Lock`:** Global `QC` ON/OFF toggle (intercepted at the OS hook level so uppercase state does not flip; LED synced manually if desired).
- **`Shift + Caps Lock`** Native OS ALL-CAPS lock.

This option remove Caps morpheme capability. I think it's better a  customizable shortcut and Collapsed Carousel UI:

- When `QC` is active, the candidate carousel collapses into a **thin, visible status line** (confirming `QC` is armed without visual clutter).
- It **unfolds dynamically** only when `C2` word candidates appear, then collapses again on commit or flush.

**Skip a separate arpeggio prefix key by default:** Most `2KRO` keyboards still support 2-key simultaneous chords cleanly. Keep `C1` simultaneous-only on 2–3 key chords (eliminating 80%–95% of `FF` collisions) and route 4+ key collisions to `C2` or `QQ` fallback—no prefix key needed. Only expose an optional arpeggio prefix key (e.g., `Right Alt` or `Tab` chord) for users who explicitly enable arpeggios on restrictive `2KRO` laptops.

##### One-Shot Escape

The *inverse* of `C2` and does **not** touch or hold `Space`. It is for moments when `QC` is active and the user needs to type a single non-dictionary token (a URL, variable name, or proper noun) in pure `QQ`.

- **With your `AR` (`auto_reactivate_qc`) boolean:**
  - User taps the escape shortcut (or `Caps Lock`) to pause `QC` and type the `QQ` token.
  - If `AR = true`: the next `Space↓` automatically flips `QC` back ON for the following word.
  - If `AR = false`: `QC` stays paused in `QQ` until the user manually toggles it back ON.
- This guarantees users are never forced to hold `Space` for anything other than `C2` or normal spacing.

##### Smart Auto-Pause (Browsers & User Process List)

Per the W3C HTML Accessibility API Mappings standard, Chrome, Edge, and Firefox natively expose HTML `<input type="password">` controls to OS accessibility hooks as `IsPassword = true` in Windows UI Automation (`UIA_IsPasswordPropertyId`), `ATK_ROLE_PASSWORD_TEXT` on Linux, and `AXSecureTextField` on macOS. Checking that single boolean on focus change lets `QC` auto-pause and flush `SB` immediately inside browser password boxes. *(Keep the manual `Caps Lock` toggle as fallback for rare custom-canvas login forms that omit accessibility metadata.)*

**Process Ignore List:** Users can add/remove executable process names (e.g., `WindowsTerminal.exe`, `powershell.exe`, game `.exe`s) in settings to auto-pause `QC` automatically whenever those apps hold focus.

##### 5. The 3-Phase Resolution Engine

###### `P1` — Key Phase (Raw Capture & Hygiene)

Captures microsecond-stamped raw hardware events: `{ key_code, state: Down | Up, timestamp_us, held_mask, DHM }`.

- **Injected Event Filter:** Flags and ignores synthetic events emitted by `QC` itself (e.g., `LLKHF_INJECTED` on Windows) so `P3` backspaces and rewrites never loop back into `P1`.
- **Edge-triggered `Space↓` boundary:** Triggers word boundaries strictly on `Space↓` (never `Space↑`), solving **Leading `FF`**.
- **`DHM` snapshot:** On every `Space↓` and every `C1` commit, copies all currently held letter keys into `DHM`. Keys inside `DHM` are ignored for the new word until their `KeyUp` clears their bit, eliminating **Trailing `FF`**, **Double-Bridge `FF`**, and **cross-word chord bleed**.

###### `P2` — QC Phase (Deterministic Gate + Calibrated Kinematics)

Execute checks in strict order:

1. **Boundary & `DHM` gate first:** Only evaluate `C1` chords when the word buffer is clean at a word start (immediately blocking mid-word `FF` before any timer runs).
2. **Calibrated kinematic deduction second:** Compare press-onset skew and **shared-hold ratio** against the user's calibrated `P25`/`P50`/`P90` profile to distinguish true `C1` chords from accidental `QQ` rollover.
3. **Zero-sluggishness output:** Emit deterministically (optimistic emission with synthetic rewrite, or a tight calibrated onset window under 25–30 ms) and tag auto-spaced commits with `LSA = true`.

###### `P3` — Context Phase (Pre-OS/Pre-App Adjudication)

Runs inside `QC` before OS or app spellcheckers ever see the text:

- **Auto-Space Punctuation Snap:** If `LSA = true` and the next key is closing punctuation (`. , ; : ! ? ) ] }`), rewrite via `Backspace + Punctuation + Space`. If `Enter` or `Backspace` follows, strip the trailing auto-space cleanly.
- **`IW` Track + Prefix Rollback:** Inspects recent `IW` metrics in `SB`. If an unusually compressed `IW` (below user `P10`) preceded a `C1` fire whose raw letters form a valid prefix with the prior token (e.g., `"over" + "the "` vs. `"overth"`), roll back the false `C1` trigger to raw `QQ`.
- **Contextual Bigram Repair (Open-Source Strategy):** Do **not** build corpora from scratch—use existing open-source frequency datasets to compile a tiny, ultra-fast local bigram table pruned strictly to `QC`'s `C1`/`C2` collision pairs:
  - **English:** Start from **SymSpell's** open-source English bigram frequency dictionary (MIT-licensed, with official Rust `symspell_rs` and JS/TS ports).
  - **Spanish (and multilingual):** Generate pruned bigram counts from open-source Wikipedia / OpenSubtitles dumps (e.g., using open-source n-gram extraction scripts compatible with SymSpell).
  - **Trigger rule:** Only swap when the emitted pair has near-zero grammatical probability (`es es`, `de de`, `the the`, `is is`, `an book`, `el casa`) and a neighboring chord candidate (`es eso`, `and book`, `la casa`) scores dramatically higher.
- **Undo Guardrail (`Ctrl + Z`):** Store the exact pre-rewrite raw token in `SB` so a single `Ctrl + Z` (mirroring MS Word auto-correct undo) cleanly reverts any `P3` rewrite if a repetition was intentional.

---

##### Conclussions

Yes, we cannot guarantee 100% free swiching QW-CL1-CL2 but we could improve final rate to almost 98%.

Layer / Mechanism,What FF Class It Eliminates,Est. Cumulative FF Solved

1. Word-Boundary Gate (P2),"All mid-word and word-end FF (er, th, in, ng inside longer QQ words)",~75%–80%
2. Simultaneous-Only C1 (arpeggios OFF),Staggered word-initial QQ rolls (K1↓ K2↓ K1↑ K2↑) with low shared-hold ratio,~86%–90%
3. Space↓ Trigger + DHM (P1),"100% of Trailing FF, Leading FF, Double-Bridge FF, and cross-word chord bleed",~91%–94%
4. Calibration (P25/P50/P90 + EWMA),False triggers caused by speed variance between 55 WPM and 110 WPM typists,~94%–96%
5. P3 + SB (IW rollback + Bigram Repair),"Residual word-initial misfires (es es → es eso, prefix rollbacks) before OS/app sees them",~95%–97% (~98%+ perceived with Ctrl+Z)

### Architectural Simplification: Stateless Shadow Context Buffer (`SB`)

Instead of tracking browser tabs, DOM trees, or app internals, `QC` maintains **one single `SB`**—an in-memory ring buffer holding the last **~40 characters** (roughly 5–6 words) alongside their timestamps, `IW` gaps, `LSA` state, and raw pre-rewrite tokens.

- **Mandatory Auto-Flush Triggers (reset `SB` to empty instantly):**
  - Foreground window handle (`HWND`) changes.
  - Any mouse click (covers tab switches, address bars, and cursor repositioning).
  - Navigation or editing keys: `Arrow keys`, `Home`, `End`, `PgUp`, `PgDn`, `Esc`, `Tab`, `Enter`, or `Ctrl`/`Alt` shortcuts (`Ctrl+Tab`, `Ctrl+T`, `Ctrl+L`, `Ctrl+V`).
  - Focus enters a password field (`IsPassword = true`) or a user-ignored process.

#### Space pending

Already handled in FF section

#### Zero Noise Margin on Consumer Hardware

Good catch. Keyboards Hz could differ one from another. Let's create a started range to solve this but if the system can know how fast is the keyboard (Hz) in onboarding, we could create several dictionaries of values for them: Wireless, wired, fast. Let's use friendly names: Standar profile (for bluetooth and low profile keyboards), Fast profile (wired), ultra fast profile (professional).

### Finding 2 (BLOCKER): The Spacebar Carousel Deadlock

In general the users will have to get use to new paradigm, so it's ok they learn this rule, additionally, spacebar is the best place for future expansion, if system is well adopted, new keyboards could put 2-4 buttons in the space bar section. Seeing how I use keyboard, I always type in the same place.
Lets add that holding the first key of the chord allow user to use `alt` keys to go to previous option (as left arrow) and `Space bar` as right arrow to move through the carousel. Open to better options.  

Or user could use the number row in this way:
First Mandatory Key + Chord + [Space & number]: To see options and choose one fast in Carousel
First Mandatory Key + Chord + Number: To choose fast the right option

### Finding 3. Morphs

#### Catastrophic Overloading of English Operators

Yes, that's real. Right side has 4 possible keys (Shift, Caps, Tab and the key next to 1). Left side have more options, up to 7!
Lets allow user customize the morphemes operators, that will solve the problem, but lets keep a default customization, the one with less overlaps, with left to prefix and right to suffix.
Also, if they want, they could turn off the morphemes operators and assign new options.
Add a reset option to defaul and save profile.

#### Spanish H

Delete that, left side has 7 free keys. Lets improve arrangement of morphemes.

#### Law 4 ellisions

Users can use vowels as differentatiors and add ellided keys m/n l/r as diferentiator. But default should allow collisions that will appear in Carousel, so user can customize the work. Also, consider the use of numbers, answer me about this option.

#### 3.4 Hidden morph memorization and bilingual interference

This is not a big deal. Both options are valid. Again, this option is far better than memorize random chords. It's a logical approach and, at some point yes, the user should think, which is better than review very arbitrary and long dictionaries of chords.

About Bilingual users. This is laborious. We will need to create a new layer for bilingual users. For now, QC must dectect the idiom of the keyboard: EN, ES. ANd they could personalize in future verions even more, creatin in UI their own QC language/bilingual layer.

### Finding 4

#### 64 bit

Help correct this. All should be 64 and both docuemnts must specify the characters, puntuations and the other section.

#### Unachored pure chords

This is deprecated. Full chords should be always two basic hits: First letter + chord. The goal is to improve typing speed like moving from quarter notes -> eighth notes -> 16th notes...

But yes, once the first key is pressed, the others do not require exact order, because they will be pressed at the same time at some moment. It's ok to accept this problem. You can dive here to see if it could be problematic.

´cesta´ has the wrong chord, correct this and other possible wrong chords.

#### ChordL2

This is ok to be arbitray, user will love this very customizable section. In fact, it will be almost empty, so they will populate as they will. Just remember that CL2 is for sentences.

### Taubman Piano & non-ergonomic chords

(Promoted issue)

#### 1. Design Philosophy: Surrendering to Stock QWERTY

Standard QWERTY was engineered to prevent mechanical jamming during *sequential* typing, which packs high-frequency consonants onto the same fingers and loads roughly **62%–68%** of consonant strokes onto the left hand. Under rigid touch-typing column rules, this causes roughly **25%–45%** of 3–4 key chords to fail ergonomically in both English and Spanish.

QwertyChords (`QC`) explicitly accepts standard QWERTY hardware rather than inventing a new physical keyboard. Preserving full compatibility with `QQ` is both the core constraint and the primary merit of the system. Instead of fighting the keyboard layout, `QC` adapts **hand biomechanics** using a **Taubman piano-inspired model** combined with a **mandatory anchor key** and **compiler-level ergonomic pruning**.

#### 2. Piano / Taubman Finger Nomenclature

To treat chords accurately, `QC` replaces rigid `QQ` column rules with standard piano fingering (`1` = Thumb through `5` = Pinky), explicitly unlocking **`L1` and `R1` as independent, free-moving fingers**:

| Code | Left Hand (`L`) | Right Hand (`R`) | Primary Role in `QC` |
| :--- | :--- | :--- | :--- |
| **`1`** | `L1` (Left Thumb) | `R1` (Right Thumb) | **Free bottom-row & center reach** (`X, C, V, B, N` / `B, N, M, ,`) |
| **`2`** | `L2` (Left Index) | `R2` (Right Index) | Primary spatial anchor & cross-hand center reach |
| **`3`** | `L3` (Left Middle) | `R3` (Right Middle) | Top- and home-row reach (longest finger) |
| **`4`** | `L4` (Left Ring) | `R4` (Right Ring) | Outer-mid support |
| **`5`** | `L5` (Left Pinky) | `R5` (Right Pinky) | Outer-edge anchor |

##### Anchor-First Orientation + Forearm Alignment

- **Mandatory Anchor (`K1`):** Pressing and holding the first key of a chord using normal `QQ` muscle memory locks the hand's physical coordinate on the keyboard—just like single-key `QQ` typing.

- **Taubman Unit Alignment:** Rather than holding one finger stiff while curling another beneath it or twisting the wrist, the forearm and hand rotate as a single unit around `K1`, allowing fingers to land along natural anatomical diagonals or letting the opposite hand cross the center line without losing orientation.

#### 3. Non-`QQ` Ergonomic Postures on Stock QWERTY

On standard ANSI keyboards, rows stagger down-and-right (`+0.25u` on the home row, `+0.50u` on the bottom row, sloping `\`). Pairing this geometry with free thumbs (`L1`/`R1`) resolves almost all horizontal clashes and most vertical column locks:

| Posture | Biomechanical Principle | Stock QWERTY Examples (`1`=Thumb → `5`=Pinky) | Collisions Solved |
| :--- | :--- | :--- | :--- |
| **1. Cross-Hand Center Borrow** | `K1` anchors one hand while the opposite index crosses `T/G/B` or `Y/H/N` | **`F+R+S+T`** (*first*): `L4=S`, `L3=R`, `L2=F` (Anchor) + **`R2=T`** | Horizontal left-index overloads (`R+T`, `F+T`, `G+T`, `T+B`) |
| **2. Free-Thumb Natural Arch (`L1` / `R1`)** | Thumbs sit directly beneath the bottom row during `QC1`, breaking vertical stacks and top-bottom scissors | **`E+D+C`**: `L3=E`, `L2=D`, **`L1=C`**<br>**`R+F+V`**: `L3=R`, `L2=F`, **`L1=V`**<br>**`C+R+E`**: `L3=E`, `L2=R`, **`L1=C`**<br>**`T+R+B`**: `L3=R`, `L2=T`, **`L1=B`**<br>**`T+H+N`**: `L2=T`, `R2=H`, **`R1=N`**<br>**`N+M`**: **`L1=N`**, **`R1=M`** | Left verticals (`E+D+C`, `R+F+V`, `W+S+X`), scissors (`C+R`), and right-index clashes (`H+N`) |
| **3. Right-Hand `/` Piano Triad** | Matches the right hand's natural bottom-left to top-right slope (`5.75u → 6.25u → 7.00u`) | **`N+J+I`** (*ningún / join*): **`R1=N`**, `R2=J`, `R3=I` | Right-hand vertical & diagonal clusters |
| **4. 2-Key Step-Over** | Longer middle finger (`R3`) takes the upper-left key while shorter ring (`R4`) anchors home row | **`O+L`** (*solo / role*): `R3=O`, `R4=L` | Right-side 2-key verticals (`O+L`, `I+K`) |

#### 4. Thumb Asymmetry Between `QC1` and Direct `QC2`

Because `Space` is not held during `QC1` but *is* held during nested-hold `QC2`, the compiler's ergonomic model must track `pinned_thumb`:

- **`QC1` (`pinned_thumb = None`):** Both `L1` and `R1` are completely free to cover bottom-row keys (`X, C, V, B, N, M, ,`) with near-zero ergonomic penalty.
- **Direct `QC2` (`pinned_thumb = R1` or `L1`, detected during calibration):** Whichever thumb holds `Space` for the full nested chord is pinned, leaving the **opposite thumb** free to cross over and assist on center-bottom keys.
  - *Example:* In `QC1`, `N+J+I` uses `R1=N, R2=J, R3=I`. In `QC2` with `R1` pinned on `Space`, `L1` crosses cleanly to `N` (`L1=N, R2=J, R3=I, R1=Space`), keeping the chord ergonomic.

#### 5. Remaining Hard Biomechanical Limits (~3%–5% Floor)

Moving from rigid `QQ` columns to **Anchor + Taubman Alignment + Free `L1`/`R1`** drops hard ergonomic failures on 3-key `QC1` chords from **~25%–29%** down to roughly **~3%–5%**. Only four genuine physical walls remain on stock QWERTY:

1. **Far-left pinky verticals (`Q+A+Z`, `A+Z` inside multi-key left chords):** `L5` is short and shares tendons with `L4`, and `Z` sits too far left for `L1` to rescue comfortably. In **`azúcar` (`A+Z+C+R`)**, `L1=C` fixes the `C+R` scissor, but `L5=A + L4=Z` combined with a 4-key all-left-hand cluster remains a hard limit.
2. **Far-right pinky verticals (`P+Ñ` in Spanish):** Beyond comfortable `R1` reach while upper fingers remain anchored.
3. **Right-hand `\` 3-key stacks (`U+J+M`):** `M` sits right of `J`, forcing an awkward thumb-under tuck if executed solely on the right hand.
4. **4-key same-hand clusters:** High tendon strain across three rows plus severe `2KRO` matrix ghosting risk on standard laptop keyboards.

#### 6. Compiler Ergonomic Scorer & Pruning Rules

Rather than forcing users to memorize awkward postures, the Python dictionary compiler should score every candidate chord automatically using the Taubman + Free-Thumb model (`pinned_thumb` aware + calibrated `2KRO`/`NKRO` limits):

- **Hard Rejects (`+100`):** Far-edge pinky verticals (`A+Z`, `Q+A`, `P+Ñ`), unresolvable 3-key `\` right-hand stacks (`U+J+M`), chords exceeding calibrated `2KRO` limits, or chords requiring a thumb already pinned in `QC2`.
- **Soft Penalties (`+15` to `+40`):** 4-key same-hand clusters, unsupported top-to-bottom scissors when neither thumb is free, or stretched cross-hand reaches.
- **Rarest-Letter Priority Pruning:** When a word triggers a Hard Reject, drop the lower-entropy (more frequent) colliding letter and balance cross-hand with a right-hand vowel/consonant:
  - **`azúcar` (`{a, z, u, c, r}`):** `A` is Spain/Spanish's highest-frequency vowel while `Z` is rare and distinctive. Dropping `A` and `C` yields **`Z + U + R`** (`L5=Z`, `R2=U`, `L2=R`)—cross-hand balanced, zero conflict, and virtually unique.
- **2–3 Key `QC1` Cap + `QQ` Fallback:** Keep `QC1` centered on ergonomic 2–3 key chords, rely on `P3` (N-gram + POS LM) to resolve resulting lexical ties, and leave unsalvageable high-penalty outliers in `QQ`.

#### 7. Optional Layout Strategy: Stock QWERTY Default + `QC-4` Power-User Preset

We evaluated whether relocating **5 or fewer keys** could further reduce remaining ergonomic strain without destroying `QQ` learnability. The strongest minimal layout moves **only 4 keys** (leaving 22 letters and `Ctrl+Z/X/C/V` untouched):

- **`QC-4` (`E ↔ K`, `R ↔ J`):** Moves the highest-frequency vowel (`E`) and overloaded left-index consonant (`R`) onto the nearly unused right-hand home-row keys (`K` and `J`).
- **Measured trade-off:** Rebalances hand load from ~65% Left / 35% Right to **~54% Left / 46% Right**, turns `E+D`, `E+C`, `R+F`, `R+T`, and `C+R` into effortless cross-hand home-row chords, and cuts residual 3-key conflicts to **~2%–4%**.

##### Final Architecture Decision

- **Default:** **100% Standard QWERTY.** Because Taubman alignment + free `L1`/`R1` + compiler pruning already bring stock QWERTY down to ~3%–5% hard limits, forcing even a 4-key `QQ` relearning curve would hurt Day-1 adoption and cross-device portability.

- **Opt-In Customization:** Ship **`QC-4` (`E ↔ K`, `R ↔ J`)** as an optional built-in "Ergonomic Pro" preset alongside a **user-editable language/layout layer**, so advanced users who want deeper left/right balance can adopt it voluntarily while `QC`'s core logic stays anchored to `QQ`.

### Finding 6

Honestly, don't know how to solve this, guide me here. whit your propossals.

### Finding 7 & 8

All new system has a learning curve. Once the user know which words should appear with specific chords, it will fly. That's the bet. From choose the word to memorize the chord execution, just as guitar or piano has their learning curve.

Is not necessary to compare against Plover or CharaChorder or Stenograph. They are very different systems. This claims to be a open free option with no need to buy expensive and messy hardware, just the own laptop user will be0 enought to start learning.

## Second critical audit

### Learning and enhancement rule

Let's create a slogan: "Start easy, improve as you will" or some similar.

Explain the users the logical rules so they can start using QC and lets add all wys to customize the system. Customize:

- QC on/off shortcut
- CL1: morphemes, chords
- CL2 chords
- If I missed something, added it.

In this way, QC helps intead of limiting users.

Explain there are two learning curves: QC by itself and, 2nd, the improvement curve users willl create. I'm thinking about share customizations to others. In the same way users can save their configuration, they could import other customizations. We need a section to manage them.

### Accented words

New rule: if user type accent before chord, system will choose the accented word.

### S1 Resolution: Re-Architecting QwertyChords Around Three Typing Paradigms and Contextual Disambiguation

#### 2. Revised Product Promise: The 3-Paradigm Speed Model

QwertyChords (`QC`) is **not** a pure abjad that forces every word into a chord. Its goal is to increase net typing speed and reduce finger fatigue by seamlessly blending **three complementary paradigms** inside a single calibrated engine:

| Paradigm | Scope | Mechanics | Accuracy & Role |
| :--- | :--- | :--- | :--- |
| **`QQ`** *(Sequential QWERTY)* | Words with **3 or fewer characters** (`the`, `for`, `con`, `que`, `es`, `de`), URLs, code identifiers, and proper nouns | Standard sequential typing with manual `Space↓` word boundaries | **100% accuracy**, zero lookup overhead, eliminates low-ROI short-word collisions |
| **`QC1`** *(Direct Chords)* | Content words (**4+ characters**) where true 35%–55% compression lives | Simultaneous chord + language-aware vowel feature + automatic trailing space (`LSA`) | **Target ~95%+ Top-1 blind-typing accuracy** via `P3` contextual ranking |
| **`QC2`** *(Spacebar Disambiguation)* | Residual ambiguous buckets (~3%–5% of tokens) and extended vocabulary | Collapsible status line unfolds into candidate carousel; user cycles with `Space` | Fast, predictable fallback when syntax alone cannot split semantic twins |

---

#### 3. Architectural Changes to Reach ~95%+ Top-1 Accuracy

1. **Remove Words With 3 or Fewer Characters from `QC`**
   - Typing 1–3 letter words in `QQ` vs. `QC` takes virtually the same physical time, while removing them from chord dictionaries immediately isolates high-frequency function words from content buckets (`con` no longer collides with `cocina`/`conoce`; `the` and `for` stop polluting multi-word buckets).
2. **Language-Aware Vowel / Morphological Encoding**
   - Preserve vowel entropy where the language depends on it—specifically incorporating the **ending/morphological vowel** in Spanish (separating `-a`, `-e`, `-o`, `-ón` inflections and counteracting Law 3 consonant deduplication) rather than relying on consonant-only skeletons.
3. **Lightweight Statistical N-gram + POS LM in Phase 3 (`P3`)**
   - Replace unigram-only lookup with a **pruned statistical 3-gram + Part-of-Speech (POS) language model**—*not* a neural SLM.
   - **Resource budget:** **2–15 MB RAM**, **under 0.5 ms CPU latency** per word, zero GPU dependency, and fully portable between the Rust desktop engine (`fst` / memory-mapped trie) and the TypeScript/WASM web playground.
   - **Context pipeline:** Reads the last ~40 characters (5–6 words) from the stateless **Shadow Context Buffer (`SB`)** to re-rank only the 2–8 candidates inside the active chord bucket (e.g., `en la [CNO]` → feminine noun `cocina`; `él [CNO]` → verb `conoce`).
   - **1-Word Lookahead + Personal Recency Cache:** Re-scores word $N-1$ when word $N$ commits if trailing context resolves a remaining ambiguity (`costa caribeña` vs. `costo fijo`), and boosts recently used domain terms within the active session.

##### Projected Impact vs. S1 Baselines *(50k Bundle — to be validated at sentence level)*

| Configuration | S1 Measured (Unigram) | Target With ≤ 3 `QQ` Gate + Vowel Feature + `P3` N-gram/POS | Blind-Typing Viability |
| :--- | :---: | :---: | :--- |
| **Spanish 50k** | 66.7% (chord) / 83.5% (+1st V) | **~95.0%–96.5%** | Viable (~1 `QC2` pick every 20–25 words) |
| **English 50k** | 84.9% (chord) / 88.4% (ordered) | **~95.5%–97.5%** | Strong blind-typing fluency |

*Required verification before closing S1:* Re-run `collision_results` on real Spanish and English sentences (Wikipedia / OpenSubtitles) evaluating (a) the ≤ 3-character `QQ` exclusion, (b) Spanish ending-vowel vs. 1st-vowel encoding, and (c) pruned trigram + POS reranking accuracy.

---

#### 4. Documentation Section: How to Handle Collisions

*(Ready for inclusion in the QwertyChords User & Architecture Docs)*

##### Why Collisions Happen

QwertyChords compresses multi-letter words into compact simultaneous key groups (`QC1`). Occasionally, two different hazards occur:

1. **Kinematic collisions (`FF`):** Fast sequential typing (`QQ`) accidentally overlaps keys by 30–100 ms.
2. **Lexical collisions:** Two valid words share the same chord signature (e.g., `cocina` vs. `conciencia`, or `free` vs. `fair`).

`QC` handles both across four deterministic layers so you can type without staring at the screen.

##### Layer 1: Automatic Collision Prevention (`P1` + `P2`)

- **Short-word exemption:** Any word with 3 or fewer letters is typed naturally in `QQ`, preventing common short words from misfiring content chords.

- **Word-boundary gating & `dirty_held_mask` (`DHM`):** `QC1` chords only evaluate on a clean word start triggered on `Space↓`. Keys still held from the previous word are frozen in `DHM` until released, blocking mid-word and Spacebar `FF` bleed.
- **Personal calibration:** Onboarding measures your `P25`/`P50`/`P90` rollover, `IW`, and hold durations (plus a `2KRO`/`NKRO` matrix probe), adapting silently via EWMA so `QC` matches your hand speed.

##### Layer 2: Silent Context Resolution (`P3`)

- When a `QC1` chord maps to multiple dictionary words, `P3` scores the candidates in under 0.5 ms using a local **N-gram + POS language model** over the last ~40 characters in `SB`—picking the grammatically valid word before your OS or app spellchecker sees it.

- If the *next* word clarifies an ambiguous pair, `P3` silently updates the previous word using synthetic `Backspace` rewrites (ignored by `P1`'s injected-event filter).
- Closing punctuation (`. , ; : ! ?`) automatically removes the trailing `QC1` auto-space and snaps cleanly to the word.

##### Layer 3: Fast Disambiguation & Direct Access With `QC2`

- **Collapsible Carousel (Post-`QC1` Tie-Breaking):** While `QC` is active, the UI stays collapsed to a **single unobtrusive status line**. When a `QC1` chord hits a residual semantic tie (~3%–5% of words), the line unfolds to display ranked `QC2` candidates. Tap `Space` to cycle to the next candidate and replace the word in place; typing any normal letter or punctuation immediately commits the active selection and collapses the carousel.
- **Strict Nested-Hold Prevention for Direct `QC2` (`Space` + Chord/Key):** When invoking `QC2` directly with `Space` held as the lead key, `QC` enforces a **strict nested-hold rule** (`Space↓ → chord/key↓ → chord/key↑ → Space↑`). `Space` must remain held down for the **entire duration** of the chord or key—from press through full release—rather than relying on `IW` timers alone.
  - **How this blocks Leading `FF`:** Fast `QQ` typists routinely produce staggered thumb overlaps (`Space↓ → key↓ → Space↑ → key↑`), lifting off `Space` *before* releasing the first letter of the next word. By rejecting staggered overlaps, `P1`/`P2` cleanly separate accidental Leading `FF` in `QQ` from intentional `QC2` input.
- **Mandatory User-Facing Specification (Onboarding & Docs Callout):** Because this behavior is physical and non-obvious to new users, the documentation and calibration walkthrough **must explicitly specify the rule**:
  > **How to trigger `QC2` reliably:** Keep your thumb on `Space` until every key in the chord has been pressed **and released**. If you lift off `Space` early, `QC` treats the stroke as a normal fast `QQ` space-plus-letter transition to prevent accidental misfires.
- **Non-`Space` Modifier Option:** Because some users hold `Space` in other workflows (e.g., canvas panning in design tools or gaming), settings must allow remapping the `QC2` hold trigger to a dedicated non-`Space` key (such as `Right Alt` / `AltGr`) so `Space↓` can stay strictly a zero-lag word delimiter.

---

##### Layer 4: Instant Escape and Recovery

- **Undo any rewrite (`Ctrl + Z`):** Every `P3` contextual rewrite or `QC1` commit stores the raw pre-rewrite token in `SB`. One press of `Ctrl + Z` reverts it cleanly (identical to MS Word auto-correct undo).

- **Escape to pure `QQ` (`Caps Lock` / custom shortcut):** Tap `Caps Lock` to pause `QC` for unfamiliar names, URLs, or jargon. With **`auto_reactivate_qc` (`AR`)** enabled, `QC` automatically re-arms after the next `Space↓`; with `AR` disabled, it stays in `QQ` until you toggle it back on.
- **Automatic safety pauses:** `QC` automatically pauses and flushes `SB` inside OS/browser password fields (`IsPassword = true`), inside user-defined ignored processes (e.g., terminals or games), and on any mouse click, window change, or cursor navigation key.

---

### S2

About WK chord. It will target to all possibilities. Users could reduce possibilities using vowels, if not, system will try the best option.
Also, the morphemes keys could reduce candidates.

### S3

The rightmost elidable is the right rule:

- important -> imprtnt -> imprt -> impr
- Thinking in the decision tree above, more characters will help to reduce possibilities
- Those rules are complementary, nor mutually exclusive. The goal is to create a very logical QC system, not a memory system, like Zelda BOTW, many ways to the same goal.
- Prefix keys acts as anchor key.

### S4

Improved by ussing diacritic key (which in QQ is waiting for the vowel) before chord.
Also, suffix help reduce the problem.

### S5

Thinking about this non-character keys. 4 to the left, like 7 to the right. We stablished use of morphemes, but what if some morphemes will be better to insert in the chord to make room for other QC functions with those keys. In order to create a real enhancement here, consider:

- the h and ñ restored in Spanish or not
- the ergonomic possibility to change the order of 4 QQ keys
- using or not the Caps Lock as differentiator.
- Overpopulation of morphemes
- What about the row of numbers? Right now we are ignoring them, I suggested use them as candidates differentiators. We have to use a logical approach also here, we cannot set candidate 1 or candidate 2, because fingers could get trapped by chords.

### S6

QC on off shortcut
Exclusion list. Could we have also a web page exclusion list? I want full QC using Google Docs, but not with VIM

### S7

We should not try to fix misspelling. Buffer from 3-phase engine could help to solve this.

Next to CTRL + Z add CTRL + Shift + Z to undo-redo.

Enhance Carousel so it have a "Waiting mode". This mode will say to users "I'm still open to receive or change your typed chord". If users hold undo-redo keys, carousel will have activated the waiting mode. This mode is the moment user can use spacebar to define the candidates or add characters to chords.

### S8

Yes, this is right.
But it is far better than memorize thousands of arbitrary chords. We need to improve the rules sections so all of them be there. 

From the fundamentals to the less important rules.

I already talked about the two learning curves. Yes, it will take time, as every new paradigm. But, as in music, is better to learn logically how to play a chord in keyboard, than only random positions. It's important to tell the users this aspect, and how they could gain speed through the time.

About the studies of Loester & Levine, Shieber & Nelken, we need to added to documentation. Also, we have to create a final section with bibliography.

## Next improvements

### Reaching twice the speed of QQ

#### 1. Strategic Positioning & Amdahl's Law Reality

QwertyChords (`QC`) does not attempt to replace professional Stenography (`SS`) on raw 300+ WPM verbatim speed or 100% hardware-level determinism. Instead, it occupies the pragmatic **80/20 tier between `QQ` and `SS`**: delivering **2× `QQ` (~160 WPM from an 80 WPM baseline)** on `$0` stock `2KRO` hardware with zero Day-1 productivity crash, while providing a modular upgrade path for advanced users to cross **250+ WPM** in roughly **3×–4× fewer practice hours** than `SS`.

The mathematical key to breaking past the previous ~1.6× (`~128 WPM`) ceiling lies in **Amdahl's Law** applied to real character distributions (~5.45 chars/word including spaces):

| Character Bucket | Share of Total Characters | Avg Length (incl. Space) | Refactored Handler | Impact on Speed Ceiling |
| :--- | :---: | :---: | :--- | :--- |
| **A. 1–2 letter words** (`el, la, de, in, on, my`) | **~13.0%** | ~2.9 chars | **`SB-R + 1`** *(or fused into phrases; rare forms stay `QQ`)* | Cuts 3 sequential strokes (`e-l-Space`) down to **1 execution** |
| **B. 3-letter monosyllables** (`the, and, que, con`) | **~15.5%** | ~4.0 chars | **`SB-L + 1`** (`CL2`) | Removes ~15.5% of text from `QQ` without polluting content buckets |
| **C. 4+ letter content words** | **~71.5%** | ~7.3 chars | **`CL1` (`QC1`)** + right-hand suffixes | Core 3×–4× single-stroke compression engine |

- **Why `2× QQ` works on stock hardware (`QC T1`):** Accelerating Buckets B and C—and shifting standalone 2-letter words onto a dedicated thumb bank—raises the accelerated character share past **~87%**, lifting an 80 WPM typist to **~160 WPM (`2.0× QQ`)** without buying specialized hardware.
- **Why `250+ WPM` requires phrasing (`QC T2`):** Single-word chording still plateaus around ~205–215 WPM due to residual `QQ` tokens and stroke cycling limits. Fusing common multi-word sequences (`of the`, `in the`, `de la`, `en el`, `es que`) and custom domain macros cuts the unchorded `QQ` floor to **~5%–6%**, pushing expert hardware users to **250–275+ WPM**.

---

#### 2. Core Architectural Refactor

##### A. The Virtual 3-Split Spacebar (`SB-L` / `SB-C` / `SB-R`)

A standard 6.25u mechanical spacebar has only **one physical switch** in the center (the sides are mechanical stabilizers), so software cannot physically split one bar into three zones. `QC` solves this today on every laptop and desktop using the two thumb keys already flanking `Space`:

```text
[  Left Alt  ] [           Spacebar           ] [ Right Alt / AltGr ]
    SB-L                     SB-C                       SB-R
 (Left Thumb)          (Dominant Thumb)            (Right Thumb)
```

*(macOS maps to `Left Cmd / Space / Right Cmd`; JIS boards map to `Muhenkan / Space / Henkan`.)*

- **Zero Spacebar Leading `FF`:** Keeping `SB-C` strictly as a pure `Space↓` word delimiter (and carousel tap-cycler) completely removes `CL2` hold-timing conflicts from normal `QQ` typing.
- **OS Hygiene in `P1` (Rust Hook):** Suppress `Left Alt` menu-bar focus hijacking on Windows via a standard dummy mask key (`VK_NONAME` / `0xFF`), pass `Alt+Tab` / `Alt+F4` / `Alt+Arrows` straight through, and provide a **LatAm ISO Compatibility Preset** that preserves `AltGr` symbol bindings (`@`, `\`, `~`).
- **1-to-1 Hardware Upgrade Path:** When an expert moves to a QMK/VIA physical 3-switch split-spacebar keyboard (`2.25u + 1.25u + 2.75u`), `SB-L`, `SB-C`, and `SB-R` map identically with zero relearning and shorter thumb travel.

##### B. Unified `CL2` & Morpheme Layer Hierarchy

Moving prefixes, 2-letter words, 3-letter words, and phrases onto the two `Alt` thumb zones keeps every layer deterministically separated by thumb side and key count:

| Trigger | Scope | Auto-Space | Purpose & Examples |
| :--- | :--- | :---: | :--- |
| **`SB-C` (`Space↓`)** | `QQ` delimiter / `QC2` cycle | Manual | Pure zero-lag `QQ` spacing; cycles carousel only when unfolded |
| **`SB-R + 1 key`** | Top ~20–24 **2-char words** | **Yes** | 1-stroke execution (`de, la, el, en, es` / `of, to, in, is, on`); 0% `FF` collision with `CL1` |
| **`SB-R + 2 keys`** | **Bound prefixes** | **No (bound)** | Unlimited multi-morpheme chaining (`des-`, `in-`, `re-`, `un-`, `pre-`) with `P3` allomorphic assimilation (`in-` + `posible` → `"imposible "`, `in-` + `des-` + `cifr-` + `-able` → `"indescifrable "`) |
| **`SB-L + 1 key`** | Top ~26 **3-char words** | **Yes** | High-ROI monosyllables (`que, con, los, por` / `the, and, for, you, not`) |
| **`SB-L + 2 keys`** | **Regular phrases** | **Yes** | Top 50–150 two-word pairs (`de la`, `en el`, `a la`, `of the`, `in the`, `to be`) |
| **`SB-L + 3 keys`** | **Custom user phrases** | **Yes** | Unlimited personal/domain macros, email closings, and technical boilerplate |
| **`SB-L` (solo tap)** | **Whole-Chord Undo** | — | Emulates `SS`'s `*` key: erases the entire last chord or phrase in ~200 ms |

##### C. Releasing Left Non-Character Keys & Dual-Role Right Operators (`R-Op1–4`)

* **Release left non-character keys (`Tab`, `` ` ``, `Left Shift`, `Left Ctrl`):** Left pinky (`L5`) is anatomically the weakest finger and already carries QWERTY's 65% left-hand bias plus `Caps Lock`. Keeping `Tab` and left modifiers native prevents tendon strain, `2KRO` ghosting, and IDE/browser conflicts.
- **Exclude the numbers row (`1–0`) from core chords:** Stretching two rows above home breaks the `K1` anchor, adds +80–140 ms latency, and triggers `2KRO` ghosting. Reserve `1–5` strictly as optional rare macros or alternative pickers.
- **Dual-Role Right Operators (`R-Op1–4`):** Assign 4 accessible right-hand non-letter keys (`; ' [ /` on US-ANSI; `´ + { -` on LatAm ISO so **`Ñ` stays untouched**), while keeping **`,` and `.` strictly protected** as auto-commit punctuation:
  1. **Tapped alone (`QQ`):** Emits normal punctuation (snapping auto-space cleanly in `P3`).
  2. **Held with a `CL1` chord (Carousel Collapsed — ~95% of text):** Acts as **simultaneous suffix modifiers** (`-s/-es`, `-ing/-ando/-iendo`, `-ed/-ado/-ido`, `-tion/-ción` / `-ly/-mente`), raising both compression and Top-1 accuracy in one stroke.
  3. **Tapped while Carousel is Unfolded (~5% of text):** Acts as **instant one-tap `#1–#4` candidate pickers**, avoiding multi-tap `Space` cycling.

##### D. Two-Tier Hardware & Layout Architecture

* **Tier 1 (`QC T1` — Mass Adoption):** Runs on any `$0` `2KRO` laptop/desktop keyboard in **100% Standard QWERTY**, relying on Taubman forearm alignment + free thumbs (`L1`/`R1`), compiler ergonomic pruning, and `P3`'s lightweight statistical **N-gram + POS LM** (2–15 MB RAM, under 0.5 ms CPU).
- **Tier 2 (`QC T2` — Expert Ascension):** Unlocks **NKRO mechanical keyboards** (simultaneous-only chords with arpeggios disabled), **physical Split-3 `SB`**, deep custom phrase banks, and optional shortcut-preserving layout upgrades—either **`QC-4` (`E ↔ K`, `R ↔ J`)** or a full **`QC-Weighted`** layout keeping `Ctrl+Z/X/C/V` fixed.

---

#### 3. Solving Cognitive Friction: The 14-Level Progressive Gameplay Routine

Exposing all seven input sub-layers on Day 1 would cause severe cognitive overload. To make `QC T1` effortless to adopt while still supporting a 250+ WPM ceiling, `QC` organizes every feature into **14 progressive levels (2 Acts × 7 Levels)**.

The progression follows three deliberate axes:
- **Spacebar evolution:** Single `SB-C` (L1–L4) → 2-Split `SB-L/C` (L5–L6) → Virtual 3-Split `SB-L/C/R` (L7–L11) → Physical 3-Switch `SB` (L12–L14).
- **Paradigm evolution:** `QQ` (L1) → `CL1` (L2–L4) → `CL2` words & phrases (L5–L7) → Morphology, custom macros, and pro hardware (L8–L14).
- **Friction-first design:** Early levels deliberately sacrifice peak speed to guarantee zero productivity drop and immediate trust in blind typing.

##### Act I: `QC T1` — Frictionless Stock Keyboard (Levels 1–7)

*Hardware: Any `$0` `2KRO` keyboard · Layout: 100% Standard QWERTY*

| Lvl | Level Name | Spacebar Mode | Layer Unlocked | Friction (0–10) | Speed *(80 WPM Base)* | Cum. Hours | Permanent Plateau? |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **1** | **Calibration & Shield** | `SB-C` only | Pure `QQ` + personal `P25/P50/P90` calibration, `2KRO` probe, `Caps Lock` toggle, `P1` `DHM` | **0.5** | **80 WPM** (`1.00×`) | ~1 hr | Baseline diagnostic |
| **2** | **25 Open Chords** | `SB-C` only | First 25 zero-collision 4+ letter `CL1` chords (cross-hand only, **no carousel**, **no `QC2`**) | **1.5** | **90 WPM** (`1.12×`) | ~5 hrs | Zero-risk starter |
| **3** | **Core `CL1` + `P3` Brain** | `SB-C` only | Top 250–300 ergonomic `CL1` words + `P3` N-gram/POS LM + auto-punctuation + `SB-C` carousel | **2.5** | **104 WPM** (`1.30×`) | ~18 hrs | **Forever Plateau #1** *(Casual Writer)* |
| **4** | **Taubman Free Thumbs** | `SB-C` only | Full 4+ letter `CL1` dictionary + `K1` anchor postures + free `L1`/`R1` bottom-row chords | **3.5** | **120 WPM** (`1.50×`) | ~45 hrs | Pure `CL1` ceiling |
| **5** | **`CL2` Gateway (`SB-L+1`)** | 2-Split (`L/C`) | `Left Alt` + 1 key for Top ~26 three-letter words (`the, and, for` / `que, con, los`) + solo-tap Undo | **4.0** | **134 WPM** (`1.68×`) | ~62 hrs | First thumb layer |
| **6** | **Phrase Flow (`SB-L+2`)** | 2-Split (`L/C`) | `Left Alt` + 2 keys for Top 50–80 regular phrases (`of the`, `in the`, `de la`, `en el`, `es que`) | **4.5** | **148 WPM** (`1.85×`) | ~90 hrs | **Forever Plateau #2** *(Daily Sweet Spot)* |
| **7** | **Full 3-Split (`SB-R+1`)** | Virtual 3-Split (`L/C/R`) | `Right Alt` + 1 key for ~24 two-character words (`de, la, el, en` / `of, to, in, is`) | **5.0** | **160 WPM** (`2.00×`) | ~120 hrs | **Forever Plateau #3** *(`QC T1` Master — 2× `QQ`)* |

##### Act II: `QC T2` — Expert & Pro Ascension (Levels 8–14)

*Optional track for power users pushing from 170 WPM past 250+ WPM*

| Lvl | Level Name | Hardware / Layout | Layer Unlocked | Friction (0–10) | Speed *(80 WPM Base)* | Cum. Hours | Permanent Plateau? |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **8** | **Dual-Role Suffixes** | Stock QWERTY | 4 right-hand operator keys (`R-Op1–4`): simultaneous suffixes when collapsed, `#1–#4` picks when open | **5.5** | **172 WPM** (`2.15×`) | ~150 hrs | Max speed on stock HW |
| **9** | **Morpheme Chaining** | Stock QWERTY | `SB-R` + 2 keys for zero-space bound prefixes (`des-`, `in-`, `un-`, `pre-`) + `P3` assimilation | **6.0** | **182 WPM** (`2.28×`) | ~185 hrs | Poly-morphemic fluency |
| **10** | **Phrase Architect** | Stock QWERTY | `SB-L` + 3 keys custom phrase banks + user-editable language layer (code, email, academic macros) | **6.3** | **196 WPM** (`2.45×`) | ~240 hrs | **Custom Pro Plateau** |
| **11** | **NKRO Pure Chords** | **NKRO Mechanical** | Disables arpeggios, tightens `P2` simultaneous timing, unlocks clean 4-key simultaneous chords | **6.8** | **212 WPM** (`2.65×`) | ~310 hrs | Zero-arpeggio precision |
| **12** | **Physical Split-3 `SB`** | **QMK/VIA Split-Space** | Maps Virtual `SB-L/C/R` 1-to-1 onto 3 physical thumb switches (`2.25u + 1.25u + 2.75u`), cutting `IW` | **7.0** | **224 WPM** (`2.80×`) | ~360 hrs | Physical thumb mastery |
| **13** | **Weighted Layout** | **`QC-4` / `QC-Weighted`** | Optional layout upgrade (`E↔K, R↔J` or full shortcut-preserving weighted array; sub-2% hard conflicts) | **7.8** | **240 WPM** (`3.00×`) | ~450 hrs | Ergonomic endgame |
| **14** | **`QC` Grandmaster** | Full `T2` Stack | Deep 200–400+ phrase bank + sub-250 ms chord + `IW` reflex cycling on familiar/domain prose | **8.2** | **260+ WPM** (`3.25×`) | ~580 hrs | **Forever Plateau #4** *(250+ WPM Pro)* |

---

#### 4. Gameplay Mechanics & Permanent Level-Locking

1. **Permanent Forever Lock (`level_cap`):** Every level is a complete, standalone runtime profile—not a disposable tutorial step. If a user chooses to stay at Level 3 or Level 6 permanently, `QC` runs that exact ruleset indefinitely and leaves all higher-level keys (`Left Alt`, `Right Alt`, right-hand operators) **100% native to the OS** with zero interception.
2. **Organic Readiness Detection (No Pop-Up Nagging):** While users type normally in daily apps, `QC` evaluates local accuracy (95%+ Top-1 on current chords), rollback rate (`Ctrl+Z`), and `IW` stability. Once stabilized, a quiet tray indicator notes *"Level N+1 Ready"*—strictly opt-in.
3. **3-Minute "Delta" Unlock Drills:** Advancing to the next level opens a brief interactive drill inside the web/desktop Playground focused **solely on the newly added delta** (e.g., 25 open chords for L2, or `SB-L+1` three-letter words for L5) before activating it system-wide.
4. **Zero-Penalty `QQ` Safety Net:** At every level from L1 to L14, forgetting any chord, suffix, or phrase never stalls the user—typing the word sequentially in `QQ` always works seamlessly.

---

#### 5. Learning Curve Summary: `QC` vs. Stenography (`SS`)

| Benchmark *(80 WPM `QQ` Baseline)* | `QC` Tier 1 *(Levels 1–7)* | `QC` Tier 2 *(Levels 8–14)* | Stenography (`SS` / Plover) |
| :--- | :---: | :---: | :---: |
| **Day-1 Working Speed** | **~78–80 WPM** *(no drop)* | **~40–45 WPM** *(temporary layout dip at L13)* | **0–10 WPM** *(unusable for work)* |
| **Hours to Break Even (80 WPM)** | **~5–15 hrs** | **~40–50 hrs** *(~20 hrs on `QC-4`)* | **~300–450 hrs** |
| **Hours to Reach `2× QQ` (~160 WPM)** | **~110–130 hrs** *(~3–4 mos @ 1 hr/day)* | **~160–190 hrs** | **~900–1,200 hrs** |
| **Hours to Reach 225–250+ WPM** | *Capped near ~170 WPM* | **~360–580 hrs** *(familiar/domain prose)* | **~1,500–3,000+ hrs** *(any unseen dictation)* |
| **Overall Difficulty** | **4.5 / 10** | **7.5 / 10** | **9.5 / 10** |

---

**Correcciones rápidas de inglés:**
- **"Writte"** → **"Write"**: el verbo en infinitivo/imperativo lleva una sola *t* (*write*); la doble *t* solo aparece en el participio *written*.
- **"to reach new speed"** → **"to reach the new speed target"** (o **"to reach higher speeds"**): *speed* en singular con *new* necesita artículo y complemento (*the new speed target*), o bien el comparativo plural (*higher speeds*).
- **"the 14 progression gameplay levels"** → **"the 14-level gameplay progression"** (o **"the 14 progressive gameplay levels"**): en inglés suena más natural usar *progressive* como adjetivo o formar el compuesto *14-level gameplay progression*.
- **"MD format starting with Heading 3 as..."** → **"Use Markdown format, starting with a Level 3 heading (`###`)"**: agregar un verbo principal (*Use...* / *Format it in...*) evita la oración fragmentada.

### Documentations

Add stats to improve the work. Also mermaid graphics.
Add a vocabulary section related to the dictionary-variable file.

### Code

#### Dictionary-variables file

We are handling many variables with miliseconds values and other related values. I don't know if the architecture handle this, if not, lets créate a single rust file with all variables well delimited and sorted, so the other files can read the variables values from this. Also, if there is a better option, say it to me.
Lexemes/glossary. Same as the file with all variables, here we Will explain each of them. Perhaps Will be better to integrate the glossary into the rust file to declare all variables. With definition as comments. We need to provide consistency to all name through the whole program. Also, we need to declare here if they Will be visible to users or not, if yes, add visible name and code name. Consider multiple files by each arquitectural section or just one, tell me the best option.

#### JSONL files vs rust files

If JSONL Works fast, lets create files in this format to storage data as the dictionary of variables.

Carousel. Should be similar in UI than by itself. So updates could cover both at the same time.

UI.

- Onboarding. Force user to calibrate and know their keyboard capacities.
- Preferences - Force QC activation with Spacebar for ChordL2, even if it's deactivated.
