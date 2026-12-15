# 🔍 QwertyChords — Critical Audits

## Why these files exist

These audits were written **on purpose from an adversarial point of view**, by a reviewer whose job was to try to *reject* QwertyChords. They are not a verdict on the project's future. They are a **tool for improving it**.

Their intent is to:

* **Improve the tool:** find every weak spot in the specification and architecture *before* any code is written, while fixing them is still cheap.
* **Prepare for real scenarios:** go through situations real users will actually hit (fast rollover typing, Spanish accents, non-US keyboard layouts, Vim and other modal apps, Wayland, password fields, autocomplete, screen readers) and plan solutions ahead of time.
* **Make the developer (me) think hard and deep:** challenge every assumption, every "zero memorization" claim and every example in the docs, so that each design decision is backed by evidence instead of intuition.

Each audit has two parts: **Part I** argues as strongly as possible why the project is *not* worth adopting, and **Part II** proposes concrete ways to solve each of those problems.

## Contents

| File | Description |
| :--- | :--- |
| [qwertychords_critical_audit.md](./qwertychords_critical_audit.md) | **First audit:** input physics and rollover, the Spacebar Carousel deadlock, overloaded morphological operators, bitmask contradictions, ergonomics, OS/desktop security, cognitive speed ceiling, product strategy. Includes a remediation blueprint. |
| [qwertychords_second_critical_audit.md](./qwertychords_second_critical_audit.md) | **Second audit (evidence-based):** collision simulation results, self-contradicting rules and examples, Spanish diacritic pairs and the `Ñ` conflict, keyboard layouts, modal apps, undetectable real-word errors, learnability and ROI, privacy, licensing, prior art. Includes a remediation blueprint. |
| [simulation/collision_sim.py](./simulation/collision_sim.py) | Collision simulator that applies the spec's canonical `ChordL1` rules to the top 10k/50k English and Spanish word forms, weighted by frequency. |
| [simulation/savings.py](./simulation/savings.py) | Keystroke-savings calculator (average letters vs. chord keys per token). |
| [simulation/collision_results.txt](./simulation/collision_results.txt) | Raw output of the simulator used in the second audit. |

## Reproducing the simulation

```bash
pip install wordfreq
python3 audit/simulation/collision_sim.py
python3 audit/simulation/savings.py
```

> [!NOTE]
> The simulation approximates only the canonical Tier 1 rules. It does not model morphological operators, Tier 2 elisions or `ChordL2`. Frequency data comes from [`wordfreq`](https://github.com/rspeer/wordfreq), whose data is licensed CC BY-SA 4.0.
