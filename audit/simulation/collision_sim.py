"""Quick-and-dirty collision simulator for the QwertyChords ChordL1 rules.

Approximates the *canonical Tier 1* skeleton rules from Documentation.md:
  - Law 1: initial letter kept (vowel or consonant)
  - Law 2: subsequent consonants in orthographic order, first 5 keys
  - Law 3: adjacent geminates collapse + chordal dedup (each letter once)
  - en: 3-4 letter words chorded with full letters; non-initial 'y' dropped
  - es: consonant skeleton for every word, diacritics stripped (ñ kept)
Morphological operators / Tier 2 elisions / ChordL2 are NOT simulated.
Frequencies: wordfreq (SUBTLEX + web/news/social blend).
"""
import sys
import unicodedata
from collections import defaultdict

from wordfreq import top_n_list, word_frequency

VOWELS = set("aeiou")


def strip_accents(w):
    out = []
    for ch in w:
        if ch == "ñ":
            out.append(ch)
            continue
        d = unicodedata.normalize("NFD", ch)
        out.append("".join(c for c in d if unicodedata.category(c) != "Mn"))
    return "".join(out)


def dedup(seq):
    seen, out = set(), []
    for c in seq:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def skeleton(word, lang):
    w = strip_accents(word.lower())
    if lang == "en" and len(w) <= 4:
        keys = list(w)
    else:
        keys = [w[0]] + [c for c in w[1:] if c not in VOWELS and not (lang == "en" and c == "y")]
    return "".join(dedup(keys)[:5])


def abjad(word):
    """Pure abjad key as marketed in the README ('Ths sntnc s stll rdbl')."""
    w = strip_accents(word.lower())
    keys = [w[0]] + [c for c in w[1:] if c not in VOWELS and c != "y"]
    return "".join(dedup(keys)[:5])


def first_vowel_key(word, lang):
    """Optimistic Law 5: user also adds the first non-initial vowel."""
    w = strip_accents(word.lower())
    base = skeleton(word, lang)
    v = next((c for c in w[1:] if c in VOWELS), "")
    return base + ("+" + v if v else "")


def analyse(lang, n, keyfn, ordered=True):
    words = [w for w in top_n_list(lang, n * 2) if w.isalpha()][:n]
    freq = {w: word_frequency(w, lang) for w in words}
    buckets = defaultdict(list)
    for w in words:
        k = keyfn(w)
        if not ordered:
            k = (k[0], frozenset(k))
        buckets[k].append(w)
    total = sum(freq.values())
    top1 = sum(max(ws, key=freq.get) and freq[max(ws, key=freq.get)] for ws in buckets.values())
    ambiguous_tokens = sum(sum(freq[w] for w in ws) for ws in buckets.values() if len(ws) > 1)
    worst = sorted(buckets.items(), key=lambda kv: -len(kv[1]))[:3]
    return {
        "words": len(words),
        "keys": len(buckets),
        "top1_token_acc": top1 / total,
        "tokens_in_ambiguous_buckets": ambiguous_tokens / total,
        "miss_every_n_words": 1 / (1 - top1 / total) if top1 < total else float("inf"),
        "largest_buckets": [(k if isinstance(k, str) else "".join(sorted(k[1])), len(v), sorted(v, key=lambda x: -freq[x])[:8]) for k, v in worst],
    }, buckets, freq


def show_bucket(lang, n, key, keyfn):
    words = [w for w in top_n_list(lang, n * 2) if w.isalpha()][:n]
    hits = [w for w in words if keyfn(w) == key]
    hits.sort(key=lambda w: -word_frequency(w, lang))
    return hits[:8]


if __name__ == "__main__":
    for lang in ("en", "es"):
        for n in (10_000, 50_000):
            for label, fn, ordered in (
                ("Arpeggio (ordered, canonical)", lambda w, l=lang: skeleton(w, l), True),
                ("Pure Chord (anchored set)", lambda w, l=lang: skeleton(w, l), False),
                ("Ordered + 1st vowel (optimistic Law 5)", lambda w, l=lang: first_vowel_key(w, l), True),
                ("Pure abjad (README marketing)", abjad, True),
            ):
                res, _, _ = analyse(lang, n, fn, ordered)
                print(f"[{lang} top-{n}] {label}: top1={res['top1_token_acc']:.1%} "
                      f"ambiguous_tokens={res['tokens_in_ambiguous_buckets']:.1%} "
                      f"miss=1/{res['miss_every_n_words']:.1f} keys={res['keys']} "
                      f"largest={res['largest_buckets'][0][:2]}")
        print()

    print("--- Spec example buckets (ordered canonical, top-50k) ---")
    checks = {
        "en": ["th", "wt", "fr", "wd", "cd", "shd", "hl", "wk", "tht", "wch", "wld", "btn", "stm", "enrg", "pln", "bt", "rd", "dr"],
        "es": ["hl", "cn", "cst", "mdc", "tbj", "trbj", "cm", "pblm", "prblm", "mch", "nch", "edc"],
    }
    for lang, keys in checks.items():
        for k in keys:
            print(lang, k, "canonical:", show_bucket(lang, 50_000, k, lambda w, l=lang: skeleton(w, l)),
                  "| abjad:", show_bucket(lang, 50_000, k, abjad))
