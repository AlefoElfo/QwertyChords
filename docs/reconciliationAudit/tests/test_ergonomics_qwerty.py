"""QWERTY hand-balance, Taubman Free-Thumb ergonomic scorer, Law-1-preserving
compiler pruning, QC-4 preset comparison, and multi-layout operator / AltGr validator.

Reports both 2-3 key (max_keys=3) and 4-key (max_keys=4) chord hard-conflict rates,
and both full-word alphabetic hand load (including vowels like E) and consonant-
skeleton-only hand load for Stock QWERTY vs. QC-4 (E<->K, R<->J).

Deterministic. Stdlib only.
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

VOWELS = set("aeiou")

QQ_HAND = {
    **{c: "L" for c in "qwertasdfgzxcvb"},
    **{c: "R" for c in "yuiophjklnm"},
}
QQ_FINGER = {
    "q": "L5", "a": "L5", "z": "L5",
    "w": "L4", "s": "L4", "x": "L4",
    "e": "L3", "d": "L3", "c": "L3",
    "r": "L2", "f": "L2", "v": "L2", "t": "L2", "g": "L2", "b": "L2",
    "y": "R2", "h": "R2", "n": "R2", "u": "R2", "j": "R2", "m": "R2",
    "i": "R3", "k": "R3",
    "o": "R4", "l": "R4",
    "p": "R5", "ñ": "R5",
}


def apply_qc4(ch: str) -> str:
    return {"e": "k", "k": "e", "r": "j", "j": "r"}.get(ch, ch)


HARD_PAIRS = {
    frozenset(("a", "z")),
    frozenset(("q", "a")),
    frozenset(("p", "ñ")),
}
LEFT_THUMB_KEYS = set("xcvb")
RIGHT_THUMB_KEYS = set("bnm")
CENTER_BORROW_KEYS = set("tgbyhn")

EN_4PLUS = [
    "that", "with", "from", "have", "this", "will", "your", "what", "when", "make",
    "like", "time", "just", "know", "take", "into", "year", "good", "some", "could",
    "them", "other", "than", "then", "look", "only", "come", "over", "think", "also",
    "back", "after", "work", "first", "well", "even", "want", "because", "these", "give",
    "most", "people", "world", "great", "right", "still", "where", "should", "system", "word",
    "chord", "chords", "space", "fast", "hand", "hands", "left", "keys", "text", "type",
    "typing", "start", "speed", "mode", "plan", "plane", "week", "wake", "weak", "read",
    "dear", "watch", "which", "button", "between", "problem", "important", "energy", "develop",
    "development", "working", "reading", "education", "thought", "through", "block", "check",
    "before", "after", "report", "draft", "review", "clear", "simple", "local", "model",
    "context", "buffer", "layer", "rules", "profile", "layout", "memory", "safety", "field",
    "window", "mouse", "click", "press", "short", "write", "never", "always", "change",
    "design", "build", "create", "share", "learn", "better", "comfort", "relax", "strain",
    "finger", "thumb", "wrist", "anchor", "sound", "music", "piano", "guitar", "craft",
    "trust", "street", "service", "discover", "direct", "record", "secret", "perfect",
    "result", "format", "number", "letter", "normal", "native", "desktop", "browser",
    "laptop", "support", "privacy", "license", "update", "search", "control", "default",
]

ES_4PLUS = [
    "para", "como", "cómo", "pero", "este", "esté", "esta", "está", "entre", "cuando",
    "cuándo", "sobre", "también", "hasta", "donde", "dónde", "quien", "desde", "todo",
    "todos", "durante", "contra", "otros", "antes", "unos", "tanto", "estos", "mucho",
    "muchos", "mucha", "noche", "quienes", "nada", "poco", "ella", "estar", "estas",
    "algo", "nosotros", "trabajo", "trabajar", "trabaja", "trabajaba", "trabajó",
    "problema", "problemas", "importante", "educar", "educación", "educado", "médico",
    "médica", "medicina", "costa", "costo", "coste", "cuesta", "casta", "casto",
    "cesta", "conoce", "cocina", "cinco", "canción", "ciencia", "conciencia", "azúcar",
    "empezar", "constitución", "desafortunadamente", "español", "niño", "mañana",
    "semana", "tiempo", "vida", "forma", "parte", "mundo", "grupo", "sistema", "proceso",
    "punto", "datos", "error", "ciudad", "escuela", "tarde", "lunes", "correo", "nota",
    "proyecto", "equipo", "cambio", "ejemplo", "acorde", "acordes", "usuario", "palabra",
    "palabras", "contexto", "precisión", "calma", "oficina", "archivo", "seguridad",
    "libertad", "velocidad", "rápidamente", "comió", "fácil", "difícil", "primero",
    "segundo", "número", "letra", "teclado", "modelo", "reglas", "idioma", "perfil",
    "ventana", "memoria", "control", "camino", "siempre", "nunca", "quiere", "quiero",
    "vamos", "tengo", "puede", "pueden", "porque", "aunque", "ahora", "aquí", "cerca",
    "lejos", "bueno", "buena", "grande", "pequeño", "nuevo", "nueva", "viejo", "listo",
]


def strip_keep_n_tilde(w: str) -> str:
    out = []
    for ch in w.lower():
        if ch == "ñ":
            out.append("ñ")
            continue
        d = unicodedata.normalize("NFD", ch)
        out.append("".join(c for c in d if unicodedata.category(c) != "Mn"))
    return "".join(out)


def to_skeleton(word: str, lang: str, max_keys: int = 4) -> str:
    w = strip_keep_n_tilde(word)
    keys = [w[0]] + [c for c in w[1:] if c not in VOWELS and not (lang == "en" and c == "y")]
    seen, out = set(), []
    for c in keys:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return "".join(out[:max_keys])


def score_strict_qq(skel: str, use_qc4: bool = False) -> bool:
    mapped = [apply_qc4(c) for c in skel] if use_qc4 else list(skel)
    fingers = [QQ_FINGER[c] for c in mapped if c in QQ_FINGER]
    return len(fingers) != len(set(fingers))


def score_taubman_free_thumb(skel: str, use_qc4: bool = False) -> tuple[bool, int]:
    mapped = [apply_qc4(c) for c in skel] if use_qc4 else list(skel)
    key_set = set(mapped)

    for hp in HARD_PAIRS:
        if hp <= key_set:
            return True, 100
    if {"u", "j", "m"} <= key_set:
        return True, 100

    l_cnt = sum(1 for c in mapped if QQ_HAND.get(c) == "L" and c not in CENTER_BORROW_KEYS)
    r_cnt = sum(1 for c in mapped if QQ_HAND.get(c) == "R" and c not in CENTER_BORROW_KEYS)
    if l_cnt >= 4 or r_cnt >= 4:
        return True, 100

    options: list[list[str]] = []
    for c in mapped:
        opts = [QQ_FINGER[c]]
        if c in LEFT_THUMB_KEYS:
            opts.append("L1")
        if c in RIGHT_THUMB_KEYS:
            opts.append("R1")
        if c in CENTER_BORROW_KEYS:
            opts.extend(["L2", "R2"])
        options.append(list(dict.fromkeys(opts)))

    def can_assign(idx: int, used: set[str]) -> bool:
        if idx == len(options):
            return True
        for f in options[idx]:
            if f not in used:
                used.add(f)
                if can_assign(idx + 1, used):
                    return True
                used.remove(f)
        return False

    if not can_assign(0, set()):
        return True, 100

    penalty = 20 if (l_cnt >= 3 or r_cnt >= 3) else 0
    return False, penalty


def hand_load_pct(strings: list[str], use_qc4: bool = False) -> tuple[float, float]:
    l_tot = r_tot = 0
    for s in strings:
        for ch in strip_keep_n_tilde(s):
            c = apply_qc4(ch) if use_qc4 else ch
            h = QQ_HAND.get(c)
            if h == "L":
                l_tot += 1
            elif h == "R":
                r_tot += 1
    tot = max(1, l_tot + r_tot)
    return l_tot / tot * 100.0, r_tot / tot * 100.0


FIXED_US_SCAN_CODES = {
    "US-ANSI": {"Semicolon": (";", "punct"), "Quote": ("'", "punct"), "Comma": (",", "punct"), "Period": (".", "punct")},
    "ISO-ES": {"Semicolon": ("ñ", "LETTER"), "Quote": ("´", "DEAD_KEY"), "Comma": (",", "punct"), "Period": (".", "punct")},
    "LATAM": {"Semicolon": ("ñ", "LETTER"), "Quote": ("{", "punct"), "Comma": (",", "punct"), "Period": (".", "punct")},
    "AZERTY": {"Semicolon": ("m", "LETTER"), "Quote": ("ù", "LETTER"), "Comma": (";", "punct"), "Period": (":", "punct")},
    "QWERTZ": {"Semicolon": ("ö", "LETTER"), "Quote": ("ä", "LETTER"), "Comma": (",", "punct"), "Period": (".", "punct")},
    "Dvorak": {"Semicolon": ("s", "LETTER"), "Quote": ("-", "punct"), "Comma": ("w", "LETTER"), "Period": ("v", "LETTER")},
}

ROLE_BASED_PRESETS = {
    "US-ANSI": [";", "'", "[", "]"],
    "ISO-ES": ["+", "-", "'", "¡"],
    "LATAM": ["+", "{", "}", "-"],
    "AZERTY": [")", "=", "$", "*"],
    "QWERTZ": ["+", "#", "-", "<"],
    "Dvorak": ["-", "=", "/", "\\"],
}

ALTGR_LETTER_SYMBOLS = {
    "LATAM": {"q": "@"},
    "ISO-ES": {"e": "€"},
}

# Physical hand of each preset key (hand-encoded from standard ISO/ANSI key positions).
# QWERTZ '<' sits on the ISO <LSGT> key, left of 'Y' -> LEFT hand.
PRESET_KEY_HAND = {
    "US-ANSI": ["R", "R", "R", "R"],
    "ISO-ES": ["R", "R", "R", "R"],
    "LATAM": ["R", "R", "R", "R"],
    "AZERTY": ["R", "R", "R", "R"],
    "QWERTZ": ["R", "R", "R", "L"],
    "Dvorak": ["R", "R", "R", "R"],
}

# --- Read-only Linux XKB parsing (layout facts read from the OS, not hand-encoded) ---
XKB_DIR = Path("/usr/share/X11/xkb/symbols")
RIGHT_PUNCT_POS = ["AE11", "AE12", "AD11", "AD12", "AC10", "AC11", "BKSL", "AB08", "AB09", "AB10"]
LETTER_KEYSYMS = {"ssharp", "udiaeresis", "odiaeresis", "adiaeresis", "ntilde", "ugrave", "ccedilla",
                  "egrave", "eacute", "agrave"}


def _xkb_sections(file: str) -> tuple[dict[str, str], str | None]:
    text = re.sub(r"//[^\n]*", "", (XKB_DIR / file).read_text(encoding="utf-8", errors="ignore"))
    out: dict[str, str] = {}
    default = None
    for m in re.finditer(r'((?:\w+\s+)*)xkb_symbols\s+"([^"]+)"\s*\{', text):
        depth, i = 1, m.end()
        while depth and i < len(text):
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        out[m.group(2)] = text[m.end():i - 1]
        if default is None and "default" in m.group(1):
            default = m.group(2)
    return out, default or next(iter(out), None)


def xkb_keymap(spec: str, depth: int = 0) -> dict[str, list[str]]:
    """Resolve 'file(section)' with includes; returns {keycode: [level1, level2, level3, ...]}."""
    file, _, sec = spec.partition("(")
    sections, default = _xkb_sections(file)
    body = sections.get(sec.rstrip(")") or default or "", "")
    keys: dict[str, list[str]] = {}
    for m in re.finditer(r'include\s+"([^"]+)"|key\s*<(\w+)>\s*\{([^}]*)\}', body):
        if m.group(1):
            for inc in m.group(1).split("+"):
                if depth < 8 and inc:
                    try:
                        keys.update(xkb_keymap(inc, depth + 1))
                    except (OSError, KeyError):
                        pass
        else:
            sm = re.search(r"\[([^\[\]]*,[^\[\]]*)\]", m.group(3))
            if sm:
                keys[m.group(2)] = [s.strip() for s in sm.group(1).split(",")]
    return keys


def main() -> None:
    print("=== QwertyChords Ergonomics, Law-1 Pruning & Multi-Layout Validation ===\n")

    # 1. Hand load (Full-Word QQ vs. Consonant-Skeleton CL1) & Chord Conflict Rates (2-3 key vs. 4-key)
    print("--- 1A. Hand Balance: Full-Word QQ vs. Consonant-Skeleton CL1 (Unweighted Word Lists) ---")
    print(f"{'Lang':<6} {'Layout':<14} {'Full-Word QQ (L/R)':<22} {'CL1 Skeleton (L/R)'}")
    print("-" * 66)
    for lang, words in [("EN", EN_4PLUS), ("ES", ES_4PLUS)]:
        skels4 = [to_skeleton(w, lang, max_keys=4) for w in words]
        for lname, qc4 in [("Stock QWERTY", False), ("QC-4 (E↔K,R↔J)", True)]:
            wl, wr = hand_load_pct(words, use_qc4=qc4)
            sl, sr = hand_load_pct(skels4, use_qc4=qc4)
            print(f"{lang:<6} {lname:<14} {wl:>5.1f}% / {wr:>5.1f}%       {sl:>5.1f}% / {sr:>5.1f}%")

    print("\n--- 1B. Hard-Conflict Rates: 2-3 Key Chords vs. 4-Key Chords ---")
    print(f"{'Lang':<6} {'Cap':<8} {'Layout':<14} {'Strict QQ Coll.':<18} {'Taubman Free-Thumb'}")
    print("-" * 72)
    for lang, words in [("EN", EN_4PLUS), ("ES", ES_4PLUS)]:
        for cap in (3, 4):
            skels = [to_skeleton(w, lang, max_keys=cap) for w in words]
            for lname, qc4 in [("Stock QWERTY", False), ("QC-4 (E↔K,R↔J)", True)]:
                strict_bad = sum(score_strict_qq(s, use_qc4=qc4) for s in skels)
                taub_bad = sum(score_taubman_free_thumb(s, use_qc4=qc4)[0] for s in skels)
                print(
                    f"{lang:<6} {'<=' + str(cap) + 'k':<8} {lname:<14} "
                    f"{strict_bad:>3}/{len(skels)} ({strict_bad/len(skels)*100:>4.1f}%)     "
                    f"{taub_bad:>3}/{len(skels)} ({taub_bad/len(skels)*100:>4.1f}%)"
                )

    # 2. Law-1-Preserving Ergonomic Pruning Demo: azúcar
    print("\n--- 2. Law-1-Preserving Compiler Pruning Case Study: 'azúcar' ---")
    candidates = [
        ("azcr (canonical 4-key)", "azcr"),
        ("zur  (dev draft pruning)", "zur"),
        ("acr  (Law-1 safe vowel-drop)", "acr"),
        ("aur  (Law-1 safe C-drop)", "aur"),
    ]
    for label, chord in candidates:
        hard, pen = score_taubman_free_thumb(chord, use_qc4=False)
        law1_ok = chord[0] == "a"
        print(f"  {label:<30} | Law1(k1='a')={str(law1_ok):<5} | hard_conflict={str(hard):<5} | penalty={pen}")
    assert score_taubman_free_thumb("azcr")[0] is True
    assert "zur"[0] != "a"
    assert score_taubman_free_thumb("acr")[0] is False and "acr"[0] == "a"
    assert score_taubman_free_thumb("aur")[0] is False and "aur"[0] == "a"

    # 3. Fixed US Scan-Code Failures vs. Role-Based Non-Dead Punctuation Presets
    print("\n--- 3. Multi-Layout R-Op1..R-Op4 Safety Audit (6 Keyboard Layouts) ---")
    print("  [A] Legacy Fixed US Scan Codes (Semicolon, Quote, Comma, Period):")
    legacy_pass = 0
    for layout, mapping in FIXED_US_SCAN_CODES.items():
        issues = []
        for sc in ("Semicolon", "Quote", "Comma", "Period"):
            ch, kind = mapping[sc]
            if kind != "punct":
                issues.append(f"{sc}->{ch}({kind})")
        status = "PASS" if not issues else "FAIL"
        legacy_pass += int(not issues)
        detail = "0 collisions" if not issues else ", ".join(issues)
        print(f"    [{status}] {layout:<10}: {detail}")
    print(f"  Legacy Fixed Scan-Code Pass Rate: {legacy_pass}/{len(FIXED_US_SCAN_CODES)}")

    print("\n  [B] Reconciled Role-Based Non-Dead Punctuation Presets (R-Op1..R-Op4) [hand-encoded layout maps]:")
    role_pass = 0
    for layout, keys in ROLE_BASED_PRESETS.items():
        bad = [k for k in keys if k.isalpha() or k in {",", ".", "´", "`", "^"}]
        uniq = len(set(keys)) == 4
        ok = not bad and uniq
        role_pass += int(ok)
        left = [k for k, h in zip(keys, PRESET_KEY_HAND[layout]) if h != "R"]
        hand_note = "all right-hand" if not left else f"LEFT-hand key(s): {left}"
        print(f"    [{'PASS' if ok else 'FAIL'}] {layout:<10}: R-Op1..4 = {keys} | letter/dead/comma-period conflicts = {len(bad)} | {hand_note}")
    print(f"  Role-Based Preset Pass Rate (non-letter/non-dead only): {role_pass}/{len(ROLE_BASED_PRESETS)}")
    assert role_pass == 6

    if (XKB_DIR / "de").exists():
        de = xkb_keymap("de(basic)")
        cands = []
        for pos in RIGHT_PUNCT_POS:
            l1 = de.get(pos, ["?"])[0]
            if l1.startswith("dead_") or l1 in LETTER_KEYSYMS or (len(l1) == 1 and l1.isalpha()) or l1 in {"comma", "period"}:
                continue
            cands.append(f"{pos}={l1}")
        print(f"  [XKB de(basic)] right-hand unshifted non-letter/non-dead/non-,. keys: {len(cands)} -> {cands}")
        print("    => QWERTZ has only these right-hand candidates; a 4th R-Op slot must be left-hand ('<'), shifted, or user-chosen.")
    else:
        print("  [XKB] /usr/share/X11/xkb/symbols/de not found -> QWERTZ right-hand check skipped.")

    # 4. AltGr Symbol Safety Audit on SB-R + 1
    print("\n--- 4. AltGr Third-Level Symbol Safety Audit (SB-R + 1 Letter) ---")
    print("  [A] Hand-encoded Windows maps (commonly used AltGr letters only):")
    for layout, sym_map in ALTGR_LETTER_SYMBOLS.items():
        conflicts = [f"AltGr+{k}->{v}" for k, v in sym_map.items()]
        print(f"  {layout:<10}: {len(conflicts)}/26 letter key(s) carry common AltGr symbols: {', '.join(conflicts)}")
    two_char_es = {"de", "la", "el", "en", "es", "un", "al", "lo", "no", "se", "su", "si", "sí", "mi", "mí", "me", "te", "ti", "le", "ya", "ni", "ha", "ir", "va"}
    two_char_en = {"of", "to", "in", "is", "on", "it", "be", "as", "at", "so", "we", "he", "by", "or", "do", "if", "me", "my", "up", "an", "go", "no", "us", "am"}
    assert not any("q" in w for w in two_char_es | two_char_en)
    e_init_es = sorted(w for w in two_char_es if w.startswith("e"))
    e_init_en = sorted(w for w in two_char_en if w.startswith("e"))
    print(f"  PASS: 0/{len(two_char_es)} top ES and 0/{len(two_char_en)} top EN 2-char words contain 'q' (AltGr+Q='@' never needed by SB-R+1).")
    print(f"  NOTE: e-initial 2-char words: ES {e_init_es}, EN {e_init_en} -> on ISO-ES do not bind 'e' under SB-R=AltGr;")
    print("        route them to QQ/SB-L or let SB-R use an alternate physical key on AltGr layouts.")

    print("  [B] Linux XKB level-3 symbols on letter keys (read from /usr/share/X11/xkb/symbols):")
    for spec in ("es(basic)", "latam(basic)", "de(basic)", "fr(basic)", "us(basic)"):
        if not (XKB_DIR / spec.split("(")[0]).exists():
            print(f"    {spec:<14}: file not found -> skipped")
            continue
        km = xkb_keymap(spec)
        letters = {lv[0]: lv for lv in km.values() if len(lv[0]) == 1 and "a" <= lv[0] <= "z"}
        l3 = {k: lv[2] for k, lv in letters.items() if len(lv) > 2 and lv[2] not in {"NoSymbol", k, k.upper()}}
        sample = ", ".join(f"{k}->{l3[k]}" for k in sorted(l3) if k in "qe") or "-"
        print(f"    {spec:<14}: {len(l3):>2}/{len(letters)} letter keys define a level-3 symbol (q/e: {sample})")
    print("\nPASS: Ergonomics, pruning, layout-role, and AltGr validation completed.")


if __name__ == "__main__":
    main()
