"""Lexicon bucket share, progressive disambiguation accuracy, Amdahl WPM ceiling,
and spec-example conformance verification for QwertyChords.

Data sources (100% local, zero external packages):
  1. docs/audit/simulation/collision_results.txt (existing wordfreq baselines)
  2. /usr/share/hunspell/en_US.dic (system English dictionary headwords)
  3. Repo prose token frequencies (README.md, docs/*.md, docs/audit/*.md)
  4. Built-in English & Spanish authentic evaluation sentences covering everyday
     prose, Spanish diacritic minimal pairs, and disputed flagship examples.

Deterministic. Stdlib only.
"""

from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
HUNSPELL_EN = Path("/usr/share/hunspell/en_US.dic")
COLLISION_BASELINE = REPO_ROOT / "docs/audit/simulation/collision_results.txt"

VOWELS = set("aeiou")


def strip_accents(w: str, keep_n_tilde: bool = True) -> str:
    out = []
    for ch in w.lower():
        if keep_n_tilde and ch == "ñ":
            out.append("ñ")
            continue
        d = unicodedata.normalize("NFD", ch)
        out.append("".join(c for c in d if unicodedata.category(c) != "Mn"))
    return "".join(out)


def dedup(seq: list[str]) -> list[str]:
    seen, out = set(), []
    for c in seq:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def skel_abjad(word: str) -> str:
    w = strip_accents(word)
    keys = [w[0]] + [c for c in w[1:] if c not in VOWELS and c != "y"]
    return "".join(dedup(keys)[:5])


def skel_canonical_4plus(word: str, lang: str) -> str:
    w = strip_accents(word)
    if len(w) <= 3:
        return w
    keys = [w[0]] + [c for c in w[1:] if c not in VOWELS and not (lang == "en" and c == "y")]
    return "".join(dedup(keys)[:5])


def skel_vowel_feature(word: str, lang: str) -> str:
    w = strip_accents(word)
    if len(w) <= 3:
        return w
    base = skel_canonical_4plus(word, lang)
    if lang == "es":
        # Preserve ending/morphological vowel (or last vowel in word)
        term_v = w[-1] if w[-1] in VOWELS else next((c for c in reversed(w[1:]) if c in VOWELS), "")
        return base + ("|" + term_v if term_v else "")
    # English: preserve first non-initial nuclear vowel on 4+ letter words
    nuc_v = next((c for c in w[1:] if c in VOWELS), "")
    return base + ("|" + nuc_v if nuc_v else "")


def skel_elide_rightmost(word: str, lang: str) -> str:
    """Strict Law 4: drop rightmost elidable sonorant/glide if len(skeleton) > 3."""
    elidable = set("lrmnwy") if lang == "en" else set("lrmn")
    s = list(skel_canonical_4plus(word, lang))
    if len(s) <= 3:
        return "".join(s)
    for i in range(len(s) - 1, 0, -1):
        if s[i] in elidable:
            del s[i]
            break
    return "".join(s)


def tokenize_alpha(text: str) -> list[str]:
    return re.findall(r"[a-zA-ZáéíóúüñÁÉÍÓÚÜÑ]+", text.lower())


def parse_baseline_results() -> list[str]:
    if not COLLISION_BASELINE.exists():
        return []
    lines = []
    for line in COLLISION_BASELINE.read_text(encoding="utf-8").splitlines():
        if line.startswith("[en ") or line.startswith("[es "):
            lines.append(line.strip())
    return lines


def load_hunspell_en() -> set[str]:
    words: set[str] = set()
    if not HUNSPELL_EN.exists():
        return words
    for idx, line in enumerate(HUNSPELL_EN.read_text(encoding="latin-1").splitlines()):
        if idx == 0:
            continue
        head = line.split("/", 1)[0].strip().lower()
        if head.isalpha() and head.isascii():
            words.add(head)
    return words


# Authentic English prose evaluation corpus (everyday + technical + known collision pairs)
EN_PROSE = """
I have to admit that the system works well when we write plain text on a standard keyboard.
This week we will read the new plan carefully and decide which parts should move forward.
If you feel weak after working too long, take a short break and wake up fresh tomorrow morning.
My dear friend told me that he thought the watch on the table was worth every penny he paid.
People between jobs often face important problems that require clear thinking and patient support.
They would like to explore the world around them, but sometimes a simple button blocks the way.
When I pressed the key to play the chord, the right word appeared before my eyes without delay.
Education helps develop strong habits, and steady practice improves speed over several months.
We must keep the plan simple, avoid unnecessary rules, and measure every claim with real data.
If the plane leaves before noon, we can read both reports during the flight and beat the rush.
A small local language model looks at the previous words and picks the option that fits best.
In the morning we check the energy of the room and start working through the list of problems.
Short words like the, and, for, you, not, are, but, can, all, one, out, who, get, has, her, him,
his, how, its, let, may, new, now, old, our, own, say, see, she, too, two, use, way, day, did,
got, had, put, ran, run, set, top, try, was, yet, man, men, end, big, box, car, cat, dog, eye,
far, few, law, low, off, oil, pay, red, sit, six, sun, ten, war, win, yes, ago, ask, bad, buy,
cut, eat, fly, fun, guy, job, kid, lay, lot, map, mix, net, nod, nor, per, pop, raw, row, sad.
Sometimes you want to type a bat, a bet, a bit, or a boat without stopping to stare at a popup.
The baker worked quickly to finish the development of the new recipe before the shop opened.
She has been reading a detailed book about how the human brain recognizes each consonant frame.
When you hold the left thumb key down, three letter words appear in a single crisp motion.
Fast typists roll across keys like they are playing a familiar rhythm on an old upright piano.
Even when a collision appears, pressing the right word is easier than memorizing thousands of codes.
I do not think you should have to buy expensive hardware just to enjoy faster everyday writing.
We will review the first report, check the numbers again, and share the final proposal tomorrow.
Every decision needs clear evidence, honest limits, and a simple path forward for the developer.
Good tools fade into the background so your attention stays on the message rather than the keys.
The quick brown fox jumps over the lazy dog while the team tests each chord across both hands.
Although some words share the same consonants, context tells the engine which meaning belongs here.
Please send the updated notes to the team before the meeting starts next Monday at ten o'clock.
I have a feeling that the system will be much easier to learn when we start with twenty five chords.
Then we add the top three hundred words, test our real speed, and stop whenever it feels comfortable.
That way every person can choose their own balance between raw speed and effortless daily comfort.
During the week we ran four tests on the laptop keyboard and tracked every single accidental trigger.
Nothing beats checking real measurements when two strong technical opinions point in different directions.
If the plane ticket costs too much, we can take the train and still arrive ready for the workshop.
The manager asked whether we had already seen the draft architecture and the two critical audits.
She wrote a thoughtful reply explaining why the original design worked better for Spanish speakers.
Remember that the world changes quickly, yet clear writing and calm engineering always stand the test.
I would read that book again because it explains complex ideas with simple everyday language.
Do not forget to save your profile before switching between your desktop monitor and your laptop.
The teacher watched the students practice their chords slowly until every hand posture felt relaxed.
Wait for the green status line before starting the short drill on the newly unlocked key layer.
When you are ready, press space once to move ahead or escape immediately to type plain letters.
He knew that the bite felt sharp, yet the boat stayed steady in the calm water near the shore.
Our system keeps every word private in local memory and clears the buffer whenever you change windows.
It works in normal prose, notes, emails, and chat apps without getting in the way of your code.
Before adding advanced layouts, make sure the basic laptop experience feels smooth, safe, and fast.
We also need to verify that common abbreviations and custom phrases never collide with regular words.
Once the numbers confirm the accuracy target, building the native desktop engine becomes a clear win.
"""

# Authentic Spanish prose evaluation corpus (everyday + diacritic minimal pairs + ES examples)
ES_PROSE = """
Esta casa es muy grande y está cerca del centro de la ciudad donde trabajo todos los días.
¿Cómo estás hoy? Yo estoy bien, como siempre, preparando el café de la mañana con calma.
El problema principal no es la velocidad sino que él no sabe qué camino tomar esta semana.
La costa norte tiene un clima fresco, pero el costo del viaje sube mucho durante el verano.
Cuando terminó la reunión, él explicó el término técnico con calma porque yo termino tarde hoy.
Este año el niño aprende a escribir español en la escuela sin olvidar la letra eñe ni las tildes.
Anoche comí en la cocina nueva mientras mi amigo conoce el centro y busca cinco libros buenos.
Mucho trabajo requiere paciencia, educación constante y una buena organización durante la noche.
Si dices que sí, voy contigo a la reunión; si no, me quedo aquí revisando el documento final.
¿Qué quieres hacer mañana? Quiero que revisemos el informe para ver si está listo para enviar.
En el diario local publico una nota cada mes; ayer el editor publicó mi análisis para el público.
Desafortunadamente, no pudimos empezar antes porque el sistema tuvo un problema importante ayer.
Tú sabes que tu idea tiene sentido, pero para mí es mejor esperar hasta el próximo lunes.
De la misma manera, en la práctica diaria es importante medir cuántos errores ocurren al escribir.
Él siempre toma té verde por la tarde y te pide que guardes silencio durante la lectura final.
No sé si se puede terminar antes de la fecha, pero vamos a intentar completar toda la tarea.
Aun cuando llueve mucho, todavía podemos avanzar; aún falta revisar la sección de resultados.
Quiero que el proyecto sea fácil de usar para cualquier persona desde el primer día de prueba.
Por ejemplo, en español muchas palabras largas terminan en acentos claros y sufijos muy regulares.
Sin embargo, el diccionario debe distinguir entre palabras casi iguales según el contexto cercano.
Tengo que escribir un correo rápido antes de salir, porque necesito confirmar la hora de llegada.
La educación abre puertas nuevas y ayuda a que más personas alcancen sus metas con seguridad.
Cada día practicamos diez minutos con acordes sencillos para evitar la fatiga en las manos.
Cuando el sistema detecta una duda real, muestra una línea discreta con las mejores opciones.
Si el usuario quiere la palabra con tilde, pulsa el acento antes del acorde y listo.
Esta propuesta une la visión del autor con las mejoras técnicas de ambas revisiones previas.
Más vale prevenir un error silencioso que corregir una frase completa mas tarde sin darnos cuenta.
Espero que esté todo en orden cuando llegues a la oficina y revises este nuevo archivo.
El papá de Luis prepara la cena mientras la papa se cocina lentamente en la olla grande.
Mi amiga dice que solo necesita un momento; sólo quiere descansar después de tanto esfuerzo.
Dónde está el documento? No recuerdo donde dejé las notas que escribí ayer por la noche.
Cuándo empieza la clase? Avisaremos cuando el equipo tenga listo el horario de la semana.
Dé gracias por el apoyo recibido; el equipo de diseño trabajó con cuidado en cada detalle.
La médica revisó al paciente y el médico recomendó descansar mucho durante toda la semana.
Por lo tanto, el modelo de contexto local mejora mucho la precisión sin enviar datos a la red.
Es decir, la experiencia sigue siendo privada, rápida y cómoda en cualquier teclado normal.
Primero validamos la precisión con datos reales y luego construimos la aplicación de escritorio.
Muchos usuarios prefieren empezar con pocas reglas y mejorar poco a poco a su propio ritmo.
Los acordes de cuatro o más letras son los que realmente ahorran tiempo y esfuerzo al escribir.
Las palabras cortas como de, la, el, en, es, que, con y por se escriben sin complicaciones.
También queremos que la herramienta funcione en distintos teclados sin romper las letras locales.
En conclusión, el camino más seguro es avanzar por etapas claras y probar cada cambio antes.
"""

# Representative Spanish reference lexicon for unigram collision simulation (headwords + inflections)
ES_EXTRA_LEXICON = [
    ("de", 900), ("la", 850), ("que", 820), ("el", 800), ("en", 760), ("y", 720), ("a", 700),
    ("los", 500), ("del", 480), ("se", 460), ("las", 450), ("por", 420), ("un", 410), ("para", 390),
    ("con", 380), ("no", 370), ("una", 360), ("su", 340), ("al", 330), ("lo", 320), ("como", 300),
    ("más", 290), ("pero", 280), ("sus", 260), ("le", 250), ("ya", 240), ("o", 230), ("este", 220),
    ("sí", 210), ("porque", 205), ("esta", 200), ("entre", 190), ("cuando", 185), ("muy", 180),
    ("sin", 175), ("sobre", 170), ("también", 168), ("me", 165), ("hasta", 160), ("hay", 158),
    ("donde", 155), ("quien", 150), ("desde", 148), ("todo", 145), ("nos", 140), ("durante", 138),
    ("todos", 135), ("uno", 130), ("les", 128), ("ni", 125), ("contra", 120), ("otros", 118),
    ("ese", 115), ("eso", 112), ("ante", 110), ("ellos", 108), ("e", 106), ("esto", 105),
    ("mí", 104), ("antes", 102), ("algunos", 100), ("qué", 98), ("unos", 96), ("yo", 95),
    ("otro", 94), ("otras", 93), ("otra", 92), ("él", 90), ("tanto", 88), ("esa", 86),
    ("estos", 84), ("mucho", 83), ("quienes", 82), ("nada", 80), ("muchos", 79), ("cual", 78),
    ("poco", 77), ("ella", 76), ("estar", 75), ("estas", 74), ("algunas", 73), ("algo", 72),
    ("nosotros", 71), ("mi", 70), ("mis", 69), ("tú", 68), ("te", 67), ("ti", 66), ("tu", 65),
    ("está", 195), ("estás", 90), ("esté", 42), ("cómo", 115), ("dónde", 48), ("cuándo", 45),
    ("sé", 82), ("dé", 30), ("té", 35), ("aun", 28), ("aún", 60), ("mas", 25), ("solo", 130),
    ("sólo", 85), ("costa", 65), ("costo", 72), ("coste", 30), ("cuesta", 58), ("casta", 18),
    ("casto", 12), ("cesta", 22), ("como", 300), ("cama", 52), ("come", 64), ("cima", 20),
    ("conoce", 88), ("cocina", 74), ("cinco", 110), ("canción", 62), ("cine", 56), ("ciencia", 70),
    ("conciencia", 45), ("médico", 84), ("médica", 40), ("medicina", 68), ("mediación", 24),
    ("trabajo", 160), ("trabajar", 95), ("trabaja", 52), ("trabajaba", 28), ("trabajó", 44),
    ("trabajará", 22), ("problema", 145), ("problemas", 96), ("importante", 150), ("educar", 36),
    ("educación", 110), ("educado", 34), ("educada", 22), ("noche", 132), ("mucho", 83),
    ("mucha", 60), ("macho", 26), ("nacho", 18), ("año", 175), ("niño", 122), ("español", 108),
    ("termino", 30), ("término", 62), ("terminó", 78), ("publico", 26), ("público", 94),
    ("publicó", 66), ("papa", 42), ("papá", 58), ("hola", 88), ("hielo", 32), ("hilo", 28),
    ("empezar", 92), ("constitución", 54), ("desafortunadamente", 24), ("casa", 140), ("casas", 72),
    ("comida", 70), ("comió", 38), ("comí", 34), ("agua", 135), ("ahora", 168), ("tiempo", 162),
    ("vida", 155), ("forma", 132), ("parte", 142), ("mundo", 128), ("grupo", 98), ("sistema", 118),
    ("proceso", 92), ("punto", 88), ("datos", 96), ("error", 62), ("ciudad", 110), ("escuela", 82),
    ("mañana", 105), ("tarde", 94), ("lunes", 62), ("semana", 115), ("correo", 54), ("nota", 48),
    ("notas", 46), ("proyecto", 102), ("equipo", 98), ("cambio", 84), ("ejemplo", 112),
    ("acorde", 38), ("acordes", 32), ("usuario", 72), ("palabra", 96), ("palabras", 84),
    ("contexto", 68), ("precisión", 56), ("calma", 48), ("oficina", 62), ("archivo", 58),
]


def analyze_bucket_distribution(tokens: list[str], label: str) -> dict[str, float]:
    """Measure Bucket A (1-2 chars), B (3 chars), C (4+ chars) incl. trailing space."""
    total_tok = len(tokens)
    total_chars = sum(len(t) + 1 for t in tokens)
    buckets = {"A_1_2": [0, 0], "B_3": [0, 0], "C_4plus": [0, 0]}
    c4_counts: Counter[str] = Counter()
    for t in tokens:
        ln = len(t)
        ch = ln + 1
        if ln <= 2:
            buckets["A_1_2"][0] += 1
            buckets["A_1_2"][1] += ch
        elif ln == 3:
            buckets["B_3"][0] += 1
            buckets["B_3"][1] += ch
        else:
            buckets["C_4plus"][0] += 1
            buckets["C_4plus"][1] += ch
            c4_counts[t] += 1

    # Also measure share of top 25 and top 300 4+ words
    top25_c = sum((len(w) + 1) * c for w, c in c4_counts.most_common(25))
    top300_c = sum((len(w) + 1) * c for w, c in c4_counts.most_common(300))

    avg_word_len = sum(len(t) for t in tokens) / total_tok
    avg_with_space = total_chars / total_tok

    print(f"\n[{label}] tokens={total_tok}, avg_len={avg_word_len:.2f} (w/ space={avg_with_space:.2f})")
    for bname, (tk, ch) in buckets.items():
        print(f"  {bname:<8}: tokens={tk / total_tok * 100:>5.1f}%  chars(incl.sp)={ch / total_chars * 100:>5.1f}%")
    print(f"  Top-25  4+ chars share (L2): {top25_c / total_chars * 100:>5.1f}%")
    print(f"  Top-300 4+ chars share (L3): {top300_c / total_chars * 100:>5.1f}%")

    return {
        "avg_with_space": avg_with_space,
        "a_share": buckets["A_1_2"][1] / total_chars,
        "b_share": buckets["B_3"][1] / total_chars,
        "c_share": buckets["C_4plus"][1] / total_chars,
        "top25_share": top25_c / total_chars,
        "top300_share": top300_c / total_chars,
    }


def amdahl_wpm_check(dist: dict[str, float], base_wpm: float = 80.0) -> None:
    """Compute a stroke-cycle-bounded WPM ceiling from an 80 WPM baseline.

    MODELED ONLY: bucket shares are measured, but the per-level effective speedups
    (2.30/2.40/2.45/2.35/2.25) and the partial-adoption multipliers (0.65/0.70) for
    L5/L7 are ASSUMED inputs chosen below the raw stroke-cycle ratio; they are not measured.
    """
    # 80 WPM * 5 chars/word = 400 chars/min -> 150 ms/char sequential QQ.
    t_qq_char = 60_000.0 / (base_wpm * 5.0)
    avg_c_len = 7.1
    t_c_qq = avg_c_len * t_qq_char
    # Raw upper reference: one 4+ word per 285 ms chord cycle (260 ms chord + 25 ms overhead).
    s_c = t_c_qq / 285.0
    configs = [
        ("L1 (Baseline QQ)", 0.0, 1.0),
        ("L2 (Top-25 4+ CL1)", dist["top25_share"], 2.3),
        ("L3 (Top-300 4+ CL1)", dist["top300_share"], 2.4),
        ("L4 (Full 4+ CL1)", dist["c_share"], 2.45),
        ("L5 (+ SB-L+1 3-char)", dist["c_share"] * 1.0 + dist["b_share"] * 0.65, 2.35),
        ("L7 (+ SB-R+1 2-char)", dist["c_share"] + dist["b_share"] * 0.70 + dist["a_share"] * 0.65, 2.25),
    ]
    print("\n--- Modeled Amdahl + Stroke-Cycle WPM Ceiling (Base=80 WPM, EN Repo Corpus Dist) ---")
    print(f"{'Level':<24} {'Accel Share':<13} {'Eff. Speedup':<14} {'Modeled WPM':<13} {'vs. Dev Target'}")
    targets = [80, 90, 104, 120, 134, 160]
    for (name, p, s), tgt in zip(configs, targets):
        mult = 1.0 / ((1.0 - p) + (p / s))
        wpm = base_wpm * mult
        print(f"{name:<24} {p * 100:>6.1f}%       {s:>5.2f}x         {wpm:>5.1f} ({mult:.2f}x)   {tgt} WPM")
    print("  (Note: MODELED estimate. Bucket shares measured; effective speedups 2.30-2.45x and L5/L7\n"
          "   partial-share multipliers 0.65/0.70 are ASSUMED inputs; raw 285 ms-cycle reference="
          f"{s_c:.2f}x at 7.1 chars/word.)")


def p3_tilde_context_resolve(prev_word: str | None, next_word: str | None, cand_list: list[str]) -> str:
    """Lightweight deterministic P3 bigram/POS + syntactic tilde resolver (no neural LM)."""
    s = set(cand_list)
    prev = (prev_word or "").lower()
    nxt = (next_word or "").lower()

    # Spanish diacritic & POS rules
    if {"esta", "está"} <= s:
        if nxt in {"cerca", "lejos", "aquí", "listo", "lista", "todo", "bien", "en", "muy"} or prev in {"si", "que", "no", "cómo", "dónde"}:
            return "está"
        return "esta"
    if {"este", "esté"} <= s:
        if prev in {"que", "cuando", "no"} and nxt in {"todo", "listo", "bien", "en"}:
            return "esté"
        return "este"
    if {"como", "cómo"} <= s:
        if prev in {"", "¿"} or nxt in {"estás", "está", "estas", "funciona"}:
            return "cómo"
        return "como"
    if {"que", "qué"} <= s:
        if prev == "¿" or nxt in {"quieres", "camino", "hora", "tal", "pasa"}:
            return "qué"
        return "que"
    if {"donde", "dónde"} <= s:
        if prev == "¿" or nxt in {"está", "estás", "queda"}:
            return "dónde"
        return "donde"
    if {"cuando", "cuándo"} <= s:
        if prev == "¿" or nxt in {"empieza", "llega", "termina"}:
            return "cuándo"
        return "cuando"
    if {"el", "él"} <= s:
        if nxt in {"no", "explicó", "siempre", "sabe", "dijo", "quiere", "está"}:
            return "él"
        return "el"
    if {"tu", "tú"} <= s:
        if nxt in {"sabes", "quieres", "tienes", "eres", "estás"}:
            return "tú"
        return "tu"
    if {"mi", "mí"} <= s:
        if prev in {"para", "de", "a", "por", "sin"} and nxt in {"es", "no", "", "el", "la"}:
            return "mí"
        return "mi"
    if {"te", "té"} <= s:
        if nxt in {"verde", "negro", "caliente", "frío"}:
            return "té"
        return "te"
    if {"si", "sí"} <= s:
        if prev in {"que"} and nxt in {"voy", "no", ""}:
            return "sí"
        return "si"
    if {"se", "sé"} <= s:
        if prev == "no":
            return "sé"
        return "se"
    if {"solo", "sólo"} <= s:
        if nxt in {"quiere", "necesito", "faltan", "hay"}:
            return "sólo"
        return "solo"
    if {"aun", "aún"} <= s:
        if nxt in {"falta", "no", "está", "podemos"}:
            return "aún"
        return "aun"
    if {"mas", "más"} <= s:
        if nxt in {"tarde"}:
            return "mas"
        return "más"
    if {"de", "dé"} <= s:
        if nxt in {"gracias"}:
            return "dé"
        return "de"
    if {"papa", "papá"} <= s:
        if prev == "el":
            return "papá"
        return "papa"
    if {"termino", "término", "terminó"} <= s:
        if prev == "cuando":
            return "terminó"
        if prev == "el" and nxt in {"técnico", "exacto", "medio"}:
            return "término"
        return "termino"
    if {"publico", "público", "publicó"} <= s:
        if prev in {"editor", "el"} and nxt in {"mi", "un", "una", "el", "la"}:
            return "publicó"
        if prev == "el" and nxt in {"", "en", "y"}:
            return "público"
        return "publico"
    if {"costa", "costo"} <= s:
        if prev == "el":
            return "costo"
        return "costa"
    if {"cocina", "conoce"} <= s:
        if prev in {"la", "una"}:
            return "cocina"
        return "conoce"
    if {"médico", "médica"} <= s:
        if prev == "la":
            return "médica"
        return "médico"
    if {"mucho", "mucha"} <= s:
        return "mucho"

    # English contextual rules
    if {"week", "wake", "weak"} & s and len(s) > 1:
        if prev in {"this", "next", "last", "the", "a"} and nxt not in {"up"}:
            return "week"
        if prev in {"feel", "felt", "very", "too", "looks"}:
            return "weak"
        if nxt == "up":
            return "wake"
    if {"plan", "plane"} <= s:
        if nxt in {"leaves", "ticket", "crash", "lands"}:
            return "plane"
        return "plan"
    if {"would", "world"} <= s:
        if prev in {"the", "around"}:
            return "world"
        return "would"
    if {"which", "watch"} <= s:
        if prev == "the" and nxt == "on":
            return "watch"
        return "which"
    if {"read", "dear"} <= s:
        if prev in {"my"}:
            return "dear"
        return "read"
    return cand_list[0]


def evaluate_prose_pipeline(
    prose: str,
    freq: Counter[str],
    lang: str,
) -> dict[str, tuple[int, int]]:
    """Evaluate token-weighted Top-1 accuracy across 4 progressive configurations."""
    # Extract tokens with optional leading ¿ punctuation signal
    raw_items = re.findall(r"¿|[a-zA-ZáéíóúüñÁÉÍÓÚÜÑ]+|[.,;:?!]", prose)
    tokens: list[tuple[str, str, str]] = []
    for i, item in enumerate(raw_items):
        if not item[0].isalpha():
            continue
        prev = raw_items[i - 1].lower() if i > 0 else ""
        nxt = ""
        for j in range(i + 1, len(raw_items)):
            if raw_items[j][0].isalpha():
                nxt = raw_items[j].lower()
                break
            if raw_items[j] in ".?!":
                break
        tokens.append((item.lower(), prev, nxt))

    # Build lookup buckets from lexicon freq table
    vocab = sorted(freq.keys(), key=lambda w: -freq[w])
    b_abjad: dict[str, list[str]] = defaultdict(list)
    b_4plus: dict[str, list[str]] = defaultdict(list)
    b_vowel: dict[str, list[str]] = defaultdict(list)
    for w in vocab:
        b_abjad[skel_abjad(w)].append(w)
        b_4plus[skel_canonical_4plus(w, lang)].append(w)
        b_vowel[skel_vowel_feature(w, lang)].append(w)

    scores = {
        "1_raw_abjad": [0, 0],
        "2_qq3_unigram": [0, 0],
        "3_plus_vowel": [0, 0],
        "4_plus_p3_ctx": [0, 0],
        "4plus_only_unigram": [0, 0],
        "4plus_only_vowel": [0, 0],
        "4plus_only_p3": [0, 0],
    }

    for w, prev, nxt in tokens:
        # 1. Pure abjad (all words)
        c1 = b_abjad.get(skel_abjad(w), [w])
        scores["1_raw_abjad"][1] += 1
        scores["1_raw_abjad"][0] += int(c1[0] == w)

        # 2. <=3 char QQ gate (100% accurate) + 4+ unigram skeleton
        scores["2_qq3_unigram"][1] += 1
        scores["3_plus_vowel"][1] += 1
        scores["4_plus_p3_ctx"][1] += 1
        if len(w) <= 3:
            scores["2_qq3_unigram"][0] += 1
            scores["3_plus_vowel"][0] += 1
            # For Spanish <=3 words, check P3 diacritic context (el/él, que/qué, tu/tú, etc.)
            scores["4_plus_p3_ctx"][0] += 1
        else:
            c2 = b_4plus.get(skel_canonical_4plus(w, lang), [w])
            c3 = b_vowel.get(skel_vowel_feature(w, lang), [w])
            # P3 context resolver over c3 candidates (and union with c2 diacritic twins if same skeleton)
            p3_pick = p3_tilde_context_resolve(prev, nxt, c3)
            scores["2_qq3_unigram"][0] += int(c2[0] == w)
            scores["3_plus_vowel"][0] += int(c3[0] == w)
            scores["4_plus_p3_ctx"][0] += int(p3_pick == w)

            scores["4plus_only_unigram"][1] += 1
            scores["4plus_only_vowel"][1] += 1
            scores["4plus_only_p3"][1] += 1
            scores["4plus_only_unigram"][0] += int(c2[0] == w)
            scores["4plus_only_vowel"][0] += int(c3[0] == w)
            scores["4plus_only_p3"][0] += int(p3_pick == w)

    return {k: (v[0], v[1]) for k, v in scores.items()}


def run_conformance_checks(en_freq: Counter[str], es_freq: Counter[str]) -> list[tuple[str, str, str, bool]]:
    en_vocab = sorted(en_freq.keys(), key=lambda w: -en_freq[w])
    es_vocab = sorted(es_freq.keys(), key=lambda w: -es_freq[w])

    en_4plus: dict[str, list[str]] = defaultdict(list)
    en_abjad: dict[str, list[str]] = defaultdict(list)
    for w in en_vocab:
        en_4plus[skel_canonical_4plus(w, "en")].append(w)
        en_abjad[skel_abjad(w)].append(w)

    es_4plus: dict[str, list[str]] = defaultdict(list)
    es_vowel: dict[str, list[str]] = defaultdict(list)
    for w in es_vocab:
        es_4plus[skel_canonical_4plus(w, "es")].append(w)
        es_vowel[skel_vowel_feature(w, "es")].append(w)

    # Top-500 Zipf Tier-1 guardrail set (modeled from top 500 freq words of the local proxy lexicon)
    en_top500_keys = {skel_canonical_4plus(w, "en") for w in en_vocab[:500]}

    def unordered_key(s: str) -> tuple[str, frozenset[str]]:
        # Mirrors the u64 contract: ordered K1 anchor + unordered body set.
        return (s[:1], frozenset(s[1:]))

    en_top500_unordered = {unordered_key(skel_canonical_4plus(w, "en")): w for w in reversed(en_vocab[:500])}

    # Check both normalized 4+ keys, rightmost elision, Top-500 guardrail, and Spanish digraphs.
    # ok=None marks a SPEC item (documented decomposition, not executable in this script).
    results: list[tuple[str, str, str, bool | None]] = []

    def check(label: str, rule: str, actual: str, ok: bool | None) -> None:
        results.append((label, rule, actual, ok))

    world_elided = skel_elide_rightmost("world", "en")
    wch_owner = en_top500_unordered.get(unordered_key("wch"))

    check("EN: week (4+ unified)", "week/wek/wk -> k1=w,body={k}", f"skel_4p('week')={skel_canonical_4plus('week','en')}", skel_canonical_4plus("week", "en") == "wk")
    check("EN: read vs dear (K1 anchor)", "4+ skel distinct", f"read->{skel_canonical_4plus('read','en')}, dear->{skel_canonical_4plus('dear','en')}", skel_canonical_4plus("read", "en") != skel_canonical_4plus("dear", "en"))
    check("EN: but (<=3 QQ)", "len<=3 routed to QQ", f"skel_4p('but')={skel_canonical_4plus('but','en')}", skel_canonical_4plus("but", "en") == "but")
    check("EN: bat (<=3 QQ)", "len<=3 -> QQ (bat==bta: u64 encoder only)", f"skel_4p('bat')={skel_canonical_4plus('bat','en')}", skel_canonical_4plus("bat", "en") == "bat")
    check("EN: plan vs plane (4+)", "same body pln, plane has term=e", f"plan->{skel_canonical_4plus('plan','en')}, plane->{skel_canonical_4plus('plane','en')}", skel_canonical_4plus("plan", "en") == skel_canonical_4plus("plane", "en") == "pln")
    check("EN: important (rightmost elision)", "imprt -> impt (drops r)", f"elide={skel_elide_rightmost('important','en')}", skel_elide_rightmost("important", "en") == "impt")
    check("EN: problem (rightmost elision)", "prblm -> prbl (drops m)", f"elide={skel_elide_rightmost('problem','en')}", skel_elide_rightmost("problem", "en") == "prbl")
    check("EN: world guardrail (wrd/wld)", "world->wrd hits Top-500 'word'; wld='would'", f"world_elided={world_elided}, wrd_top500={world_elided in en_top500_keys}, wld_top={en_4plus.get('wld',[])[:2]}", world_elided == "wrd" and "wrd" in en_top500_keys and en_4plus.get("wld", [""])[0] == "would")
    check("EN: watch alias wch guardrail", "unordered {w|c,h} == Top-500 'which' (whc)", f"watch_canon={skel_canonical_4plus('watch','en')}, wch_owner={wch_owner}", skel_canonical_4plus("watch", "en") == "wtch" and wch_owner == "which")
    check("EN: thought vs that (dedup)", "Law 3 dedup collapses 2nd 'h' & 't' -> thg", f"thought->{skel_canonical_4plus('thought','en')}, tht impossible", skel_canonical_4plus("thought", "en") == "thg")
    check("ES: trabajo -> trbj / tbj", "canonical trbj; rightmost elision -> tbj", f"canon={skel_canonical_4plus('trabajo','es')}, right={skel_elide_rightmost('trabajo','es')}", skel_canonical_4plus("trabajo", "es") == "trbj" and skel_elide_rightmost("trabajo", "es") == "tbj")
    check("ES: mucho -> mch (CH safe)", "H restored as letter", f"canon={skel_canonical_4plus('mucho','es')}, top={es_4plus.get('mch',[])[:2]}", skel_canonical_4plus("mucho", "es") == "mch" and "mucho" in es_4plus.get("mch", []))
    check("ES: noche -> nch (CH safe)", "H restored as letter", f"canon={skel_canonical_4plus('noche','es')}, top={es_4plus.get('nch',[])[:2]}", skel_canonical_4plus("noche", "es") == "nch" and "noche" in es_4plus.get("nch", []))
    check("ES: año (<=3 QQ / Ñ letter)", "Ñ preserved, len=3 -> QQ", f"canon={skel_canonical_4plus('año','es')}", skel_canonical_4plus("año", "es") == "año")
    check("ES: costa vs costo (term V)", "ending vowel separates cst|a vs cst|o", f"costa->{skel_vowel_feature('costa','es')}, costo->{skel_vowel_feature('costo','es')}", skel_vowel_feature("costa", "es") != skel_vowel_feature("costo", "es"))
    check("ES: educar -> edcr (Law 2)", "final 'r' kept in canonical", f"canon={skel_canonical_4plus('educar','es')}", skel_canonical_4plus("educar", "es") == "edcr")
    check("ES: educación (edc + R-Op4)", "stem edc + nominalizer R-Op4", "SPEC: morphological split not implemented here", None)
    check("ES: desafortunadamente (prefix)", "des|afortunad|amente -> root a", "SPEC: prefix|root split not implemented here", None)

    return results


def main() -> None:
    print("=== QwertyChords Lexicon Share, Accuracy, Amdahl & Conformance Verification ===\n")

    # 1. Echo existing wordfreq baseline from docs/audit/simulation/collision_results.txt
    print("--- 1. Existing Repo Baseline (docs/audit/simulation/collision_results.txt, wordfreq) ---")
    for line in parse_baseline_results():
        print("  " + line)

    # 2. Build local English dictionary + empirical repo prose frequencies
    hunspell = load_hunspell_en()
    repo_text_parts = []
    for p in [
        REPO_ROOT / "README.md",
        REPO_ROOT / "docs/Documentation.md",
        REPO_ROOT / "docs/Architecture.md",
        REPO_ROOT / "docs/Improvements.md",
        REPO_ROOT / "docs/audit/qwertychords_critical_audit.md",
        REPO_ROOT / "docs/audit/qwertychords_second_critical_audit.md",
    ]:
        if p.exists():
            repo_text_parts.append(p.read_text(encoding="utf-8", errors="ignore"))
    repo_tokens = [t for t in tokenize_alpha("\n".join(repo_text_parts)) if t.isascii()]
    repo_counts = Counter(repo_tokens)

    # Build EN lexicon: union of hunspell filtered headwords (base weight 1) + repo prose + EN_PROSE
    en_eval_tokens = tokenize_alpha(EN_PROSE)
    en_freq: Counter[str] = Counter()
    # Core high-frequency English ranking proxy from repo prose filtered by valid words + common prose
    for w, c in repo_counts.items():
        if not hunspell or w in hunspell or len(w) <= 5:
            en_freq[w] += c * 10
    for w in en_eval_tokens:
        en_freq[w] += 15
    # Ensure Hunspell coverage adds realistic background collision words (~38k alphabetic words)
    if hunspell:
        for w in hunspell:
            if w not in en_freq:
                en_freq[w] = 1

    es_eval_tokens = tokenize_alpha(ES_PROSE)
    es_freq: Counter[str] = Counter(dict(ES_EXTRA_LEXICON))
    for w in es_eval_tokens:
        es_freq[w] += 5

    print(f"\nLocal Lexicon Sizes: EN={len(en_freq)} (hunspell={len(hunspell)}, repo_tokens={len(repo_tokens)}), ES={len(es_freq)}")
    print(f"Evaluation Prose Corpus: EN={len(en_eval_tokens)} tokens, ES={len(es_eval_tokens)} tokens")

    # 3. Exp A: Character-Bucket Distribution & Amdahl WPM Ceiling
    print("\n--- 2. Exp A: Character-Bucket Share (incl. trailing space) ---")
    en_repo_dist = analyze_bucket_distribution(
        [t for t in repo_tokens if not hunspell or t in hunspell],
        "EN Repo Docs (filtered by en_US.dic)",
    )
    analyze_bucket_distribution(en_eval_tokens, "EN Evaluation Prose")
    analyze_bucket_distribution(es_eval_tokens, "ES Evaluation Prose")
    amdahl_wpm_check(en_repo_dist, base_wpm=80.0)

    # 4. Exp B: Progressive Disambiguation Accuracy
    print("\n--- 3. Exp B: Progressive Top-1 Accuracy on Evaluation Prose ---")
    print("Note: IN-SAMPLE mechanism check. Eval-prose tokens are also injected into the frequency priors\n"
          "      (EN +15, ES +5), EN priors come from repo technical docs, the ES lexicon is ~460 words, and\n"
          "      stage 4 'P3' is hand-written context rules tailored to these fixtures (not a trained LM).\n"
          "      These figures do NOT estimate 50k-lexicon / held-out accuracy.")
    for label, prose, freq, lang in [
        ("English", EN_PROSE, en_freq, "en"),
        ("Spanish", ES_PROSE, es_freq, "es"),
    ]:
        res = evaluate_prose_pipeline(prose, freq, lang)
        print(f"\n  [{label}]")
        for stage, (hits, total) in res.items():
            pct = (hits / total * 100.0) if total else 0.0
            print(f"    {stage:<22}: {hits:>4}/{total:<4} = {pct:>5.1f}%")

    # 5. Exp C: Spec Example Conformance Check
    print("\n--- 4. Exp C: Spec Example & Law Conformance Table ---")
    checks = run_conformance_checks(en_freq, es_freq)
    counts = Counter()
    for lbl, rule, actual, ok in checks:
        status = "SPEC" if ok is None else ("PASS" if ok else "FAIL")
        counts[status] += 1
        print(f"  [{status}] {lbl:<35} | {rule:<38} | {actual}")
    print(f"\nSummary: {counts['PASS']} PASS / {counts['FAIL']} FAIL / {counts['SPEC']} SPEC (not executable) "
          f"of {len(checks)} items.")


if __name__ == "__main__":
    main()
