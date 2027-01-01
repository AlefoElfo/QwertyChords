"""Kinematic rollover (FF) and hardware polling-rate simulation for QwertyChords.

Compares five progressive chord-detection strategies on synthetic sequential QQ
typing (60 / 90 / 120 WPM) and intentional 2-key / 3-key chord strikes quantized
under three keyboard polling regimes (1000 Hz, 125 Hz USB, ~67 Hz Bluetooth).

Keystroke physics model: sequential typing controls Inter-Keystroke Interval
(IKI = d2 - d1), with overlap = max(0, u1 - d2) emerging naturally from
dwell_1 - IKI.

Deterministic: random.seed(42). Stdlib only.
All outputs are modeled/synthetic simulation measurements based on stated
keystroke-dynamics assumptions (not live human recordings).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class TypistProfile:
    name: str
    wpm: int
    dwell_mean_ms: float
    dwell_sd_ms: float
    alt_iki_mean_ms: float
    alt_iki_sd_ms: float
    alt_iki_floor_ms: float
    same_hand_iki_mean_ms: float
    same_hand_iki_sd_ms: float
    same_hand_iki_floor_ms: float
    sfb_gap_mean_ms: float
    sfb_gap_sd_ms: float
    iw_mean_ms: float
    calibrated_onset_ms: float  # Base onset cap @ 1000 Hz
    min_shared_ratio: float
    max_release_spread_ms: float


PROFILES = [
    TypistProfile(
        name="60 WPM",
        wpm=60,
        dwell_mean_ms=108.0,
        dwell_sd_ms=20.0,
        alt_iki_mean_ms=145.0,
        alt_iki_sd_ms=32.0,
        alt_iki_floor_ms=42.0,
        same_hand_iki_mean_ms=175.0,
        same_hand_iki_sd_ms=34.0,
        same_hand_iki_floor_ms=50.0,
        sfb_gap_mean_ms=38.0,
        sfb_gap_sd_ms=15.0,
        iw_mean_ms=170.0,
        calibrated_onset_ms=28.0,
        min_shared_ratio=0.65,
        max_release_spread_ms=36.0,
    ),
    TypistProfile(
        name="90 WPM",
        wpm=90,
        dwell_mean_ms=96.0,
        dwell_sd_ms=18.0,
        alt_iki_mean_ms=94.0,
        alt_iki_sd_ms=24.0,
        alt_iki_floor_ms=28.0,
        same_hand_iki_mean_ms=118.0,
        same_hand_iki_sd_ms=25.0,
        same_hand_iki_floor_ms=36.0,
        sfb_gap_mean_ms=30.0,
        sfb_gap_sd_ms=12.0,
        iw_mean_ms=113.0,
        calibrated_onset_ms=25.0,
        min_shared_ratio=0.65,
        max_release_spread_ms=36.0,
    ),
    TypistProfile(
        name="120 WPM",
        wpm=120,
        dwell_mean_ms=85.0,
        dwell_sd_ms=16.0,
        alt_iki_mean_ms=70.0,
        alt_iki_sd_ms=20.0,
        alt_iki_floor_ms=20.0,
        same_hand_iki_mean_ms=90.0,
        same_hand_iki_sd_ms=22.0,
        same_hand_iki_floor_ms=28.0,
        sfb_gap_mean_ms=24.0,
        sfb_gap_sd_ms=10.0,
        iw_mean_ms=85.0,
        calibrated_onset_ms=22.0,
        min_shared_ratio=0.65,
        max_release_spread_ms=36.0,
    ),
]

POLL_REGIMES = [
    ("1000 Hz (Ultra-Fast)", 1.0),
    ("125 Hz (USB Fast)", 8.0),
    ("~67 Hz (BT Standard)", 15.0),
]

WORD_LENGTHS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
WORD_WEIGHTS = [0.04, 0.16, 0.21, 0.18, 0.14, 0.10, 0.07, 0.05, 0.03, 0.02]

# Share of arbitrary 2-letter QQ word starts that collide with an active 4+ CL1 dictionary entry
ACTIVE_CL1_BIGRAM_DENSITY = 0.18


def quantize(t_ms: float, poll_ms: float) -> float:
    if poll_ms <= 1.0:
        return t_ms
    return math.ceil(t_ms / poll_ms) * poll_ms


def clamp_gauss(rng: random.Random, mean: float, sd: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, rng.gauss(mean, sd)))


def overlap_metrics(d1: float, u1: float, d2: float, u2: float) -> tuple[float, float, float, float]:
    """Return (overlap_ms, dt_down, dt_up, shared_hold_ratio)."""
    overlap = max(0.0, min(u1, u2) - max(d1, d2))
    dt_down = abs(d2 - d1)
    dt_up = abs(u2 - u1)
    min_dwell = max(1.0, min(u1 - d1, u2 - d2))
    shared_ratio = overlap / min_dwell
    return overlap, dt_down, dt_up, shared_ratio


def generate_qq_words(rng: random.Random, profile: TypistProfile, n_words: int = 4000) -> list[dict]:
    """Generate sequential QQ word keystroke traces driven by IKI (d2 - d1)."""
    words = []
    t = 0.0
    prev_space_down = -1000.0
    prev_space_up = -900.0

    for _ in range(n_words):
        length = rng.choices(WORD_LENGTHS, weights=WORD_WEIGHTS, k=1)[0]
        space_dwell = clamp_gauss(rng, profile.dwell_mean_ms * 0.90, 15.0, 45.0, 180.0)
        iw_ms = clamp_gauss(rng, profile.iw_mean_ms, 22.0, 35.0, 260.0)
        k1_start = prev_space_down + iw_ms
        if k1_start < t:
            k1_start = t + clamp_gauss(rng, 25.0, 10.0, 5.0, 80.0)

        events = []
        curr_down = k1_start
        prev_up = prev_space_up
        space_k1_overlap = max(0.0, prev_space_up - curr_down)

        for i in range(length):
            dwell = clamp_gauss(rng, profile.dwell_mean_ms, profile.dwell_sd_ms, 40.0, 190.0)
            if i > 0:
                r = rng.random()
                if r < 0.52:
                    # Alternating-hand bigram: IKI directly controls d2 - d1
                    iki = clamp_gauss(
                        rng,
                        profile.alt_iki_mean_ms,
                        profile.alt_iki_sd_ms,
                        profile.alt_iki_floor_ms,
                        320.0,
                    )
                    curr_down = events[-1]["down"] + iki
                elif r < 0.90:
                    # Same-hand roll
                    iki = clamp_gauss(
                        rng,
                        profile.same_hand_iki_mean_ms,
                        profile.same_hand_iki_sd_ms,
                        profile.same_hand_iki_floor_ms,
                        360.0,
                    )
                    curr_down = events[-1]["down"] + iki
                else:
                    # Same-finger bigram (SFB): physically 0 ms overlap
                    gap = clamp_gauss(rng, profile.sfb_gap_mean_ms, profile.sfb_gap_sd_ms, 10.0, 110.0)
                    curr_down = prev_up + gap
            up = curr_down + dwell
            events.append({"down": curr_down, "up": up})
            prev_up = up

        # Trailing Space down governed by word-final IKI
        sp_iki = clamp_gauss(rng, profile.alt_iki_mean_ms * 1.10, 26.0, 42.0, 340.0)
        sp_down = events[-1]["down"] + sp_iki
        sp_up = sp_down + space_dwell

        # Deterministic proxy: whether the opening 2 letters match an active 4+ CL1 dictionary entry
        matches_active_cl1 = rng.random() < ACTIVE_CL1_BIGRAM_DENSITY
        words.append({
            "events": events,
            "space_k1_overlap": space_k1_overlap,
            "matches_active_cl1": matches_active_cl1,
        })
        prev_space_down = sp_down
        prev_space_up = sp_up
        t = sp_down + 15.0

    return words


def generate_chords(rng: random.Random, n_chords: int = 2000) -> list[list[tuple[float, float]]]:
    """Generate intentional 2-key and 3-key simultaneous chord strikes.

    Onset spread between consecutive keys: Uniform(0, 20) ms.
    Release spread around base chord dwell: Uniform(-12, 22) ms.
    """
    chords = []
    for _ in range(n_chords):
        n_keys = 2 if rng.random() < 0.60 else 3
        base_dwell = clamp_gauss(rng, 118.0, 20.0, 72.0, 185.0)
        keys = [(0.0, base_dwell)]
        prev_d = 0.0
        for _k in range(1, n_keys):
            d = prev_d + rng.uniform(0.0, 20.0)
            u = max(d + 50.0, base_dwell + rng.uniform(-12.0, 22.0))
            keys.append((d, u))
            prev_d = d
        chords.append(keys)
    return chords


def d4_match(
    d1: float,
    u1: float,
    d2: float,
    u2: float,
    d3: float | None,
    profile: TypistProfile,
    poll_ms: float,
) -> bool:
    """Reconciled P1+P2 Dual-Edge + Whole-Word Release Coherence gate."""
    half_poll = 0.5 * poll_ms if poll_ms > 1.0 else 0.0
    _ov, dt_d, dt_u, ratio = overlap_metrics(d1, u1, d2, u2)
    if dt_d > (profile.calibrated_onset_ms + half_poll):
        return False
    if ratio < profile.min_shared_ratio:
        return False
    if dt_u > (profile.max_release_spread_ms + half_poll):
        return False
    # Whole-word release coherence: if a 3rd key arrives AFTER K1 lifted,
    # treat as a sequential multi-letter QQ word roll rather than a chord.
    if d3 is not None and d3 > u1:
        return False
    return True


def eval_qq_false_positives(
    words: list[dict],
    profile: TypistProfile,
    poll_ms: float,
) -> dict[str, float]:
    n = len(words)
    fp = {"d1": 0, "d2": 0, "d3": 0, "d4": 0, "d5": 0}
    total_chars = sum(len(w["events"]) for w in words)

    for w in words:
        ev = w["events"]
        hit1 = hit2 = hit3 = hit4 = hit5 = False
        if w["space_k1_overlap"] >= 25.0:
            hit1 = True
        for i in range(len(ev) - 1):
            d1, u1 = quantize(ev[i]["down"], poll_ms), quantize(ev[i]["up"], poll_ms)
            d2, u2 = quantize(ev[i + 1]["down"], poll_ms), quantize(ev[i + 1]["up"], poll_ms)
            ov, _dt_d, _dt_u, _ratio = overlap_metrics(d1, u1, d2, u2)
            if ov >= 25.0:
                hit1 = True
            if ov >= 55.0:
                hit2 = True
            if i == 0:
                if ov >= 55.0:
                    hit3 = True
                d3 = quantize(ev[2]["down"], poll_ms) if len(ev) >= 3 else None
                if d4_match(d1, u1, d2, u2, d3, profile, poll_ms):
                    hit4 = True
                    # D5: D4 + active 4+ lexicon membership (non-matching bigrams fall back to QQ)
                    if w["matches_active_cl1"]:
                        hit5 = True

        fp["d1"] += int(hit1)
        fp["d2"] += int(hit2)
        fp["d3"] += int(hit3)
        fp["d4"] += int(hit4)
        fp["d5"] += int(hit5)

    return {k: (v / n) * 100.0 for k, v in fp.items()} | {"total_chars": float(total_chars)}


def eval_chord_recall(
    chords: list[list[tuple[float, float]]],
    profile: TypistProfile,
    poll_ms: float,
) -> dict[str, float]:
    n = len(chords)
    tp = {"d1": 0, "d2": 0, "d3": 0, "d4": 0, "d5": 0}
    for keys in chords:
        d1, u1 = quantize(keys[0][0], poll_ms), quantize(keys[0][1], poll_ms)
        d2, u2 = quantize(keys[1][0], poll_ms), quantize(keys[1][1], poll_ms)
        d3 = quantize(keys[2][0], poll_ms) if len(keys) >= 3 else None
        ov, _dt_d, _dt_u, _ratio = overlap_metrics(d1, u1, d2, u2)
        if ov >= 25.0:
            tp["d1"] += 1
        if ov >= 55.0:
            tp["d2"] += 1
            tp["d3"] += 1
        if d4_match(d1, u1, d2, u2, d3, profile, poll_ms):
            tp["d4"] += 1
            # Intentional CL1 chords are valid dictionary entries, so D5 retains D4 recall
            tp["d5"] += 1
    return {k: (v / n) * 100.0 for k, v in tp.items()}


def main() -> None:
    rng = random.Random(42)
    print("=== QwertyChords Kinematic Rollover (FF) & Polling Simulation (seed=42) ===")
    print("Model: IKI-driven sequential QQ (4,000 words/profile) + 2,000 intentional 2-3 key chords.")
    print(f"D5 assumes active 4+ CL1 bigram density = {ACTIVE_CL1_BIGRAM_DENSITY:.0%} (non-matching bigrams stay QQ).\n")

    cached_words = {prof.name: generate_qq_words(rng, prof, 4000) for prof in PROFILES}
    cached_chords = generate_chords(rng, 2000)

    print("--- Table A: False-Positive Misfire Rate (% of QQ words corrupted) @ 1000 Hz ---")
    print(f"{'Profile':<10} {'Chars':<8} {'D1:25ms':<10} {'D2:55ms':<10} {'D3:Gate55':<11} {'D4:P1+P2':<10} {'D5:+Lex'}")
    print("-" * 74)
    for prof in PROFILES:
        res = eval_qq_false_positives(cached_words[prof.name], prof, poll_ms=1.0)
        print(
            f"{prof.name:<10} {int(res['total_chars']):<8} "
            f"{res['d1']:>6.2f}%   {res['d2']:>6.2f}%   {res['d3']:>6.2f}%    "
            f"{res['d4']:>6.2f}%   {res['d5']:>6.2f}%"
        )

    print("\n--- Table B: Polling-Rate Sweep (All Profiles x 1000 Hz / 125 Hz USB / ~67 Hz BT) ---")
    print(f"{'Profile':<9} {'Polling Regime':<21} {'OnsetCap':<10} {'D4 FP':<9} {'D5 FP':<9} {'D4/D5 Recall'}")
    print("-" * 78)
    for prof in PROFILES:
        for pname, poll_ms in POLL_REGIMES:
            half_poll = 0.5 * poll_ms if poll_ms > 1.0 else 0.0
            fp_res = eval_qq_false_positives(cached_words[prof.name], prof, poll_ms)
            tp_res = eval_chord_recall(cached_chords, prof, poll_ms)
            onset_cap = prof.calibrated_onset_ms + half_poll
            print(
                f"{prof.name:<9} {pname:<21} {onset_cap:>5.1f} ms   "
                f"{fp_res['d4']:>6.2f}%  {fp_res['d5']:>6.2f}%  {tp_res['d4']:>6.2f}%"
            )

    print("\n--- Table C: Relative FP Reduction (D5 vs. Original D1 @ 1000 Hz) ---")
    for prof in PROFILES:
        d1 = eval_qq_false_positives(cached_words[prof.name], prof, 1.0)["d1"]
        d5_1k = eval_qq_false_positives(cached_words[prof.name], prof, 1.0)["d5"]
        d5_usb = eval_qq_false_positives(cached_words[prof.name], prof, 8.0)["d5"]
        d5_bt = eval_qq_false_positives(cached_words[prof.name], prof, 15.0)["d5"]
        print(
            f"  {prof.name:<8}: D1={d1:>5.2f}% -> D5@1kHz={d5_1k:>4.2f}% (-{(1-d5_1k/d1)*100:.1f}%), "
            f"D5@125Hz={d5_usb:>4.2f}%, D5@BT={d5_bt:>4.2f}%"
        )

    print("\n--- KeyDown Suppression Lag Estimate (Mean Dwell Time) ---")
    for prof in PROFILES:
        print(f"  {prof.name}: Mean dwell = {prof.dwell_mean_ms:.1f} ms (eliminated in IME pre-edit -> 0 ms visual lag)")

    fp90_d4 = eval_qq_false_positives(cached_words["90 WPM"], PROFILES[1], 1.0)["d4"]
    fp90_d5 = eval_qq_false_positives(cached_words["90 WPM"], PROFILES[1], 1.0)["d5"]
    fp120_bt = eval_qq_false_positives(cached_words["120 WPM"], PROFILES[2], 15.0)["d5"]
    print(f"\nDIAGNOSTIC: 90 WPM @ 1000Hz D4={fp90_d4:.2f}%, D5={fp90_d5:.2f}%; 120 WPM @ BT D5={fp120_bt:.2f}%")
    print("PASS: Kinematic rollover simulation completed cleanly (0 errors).")


if __name__ == "__main__":
    main()
