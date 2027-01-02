# Investigación: Estudios y autores mencionados en QwertyChords

Se encontraron **8 fuentes** correspondientes a los estudios, autores, corpus lingüísticos, principios biomecánicos y leyes matemáticas citados en la documentación de *QwertyChords* (`Improvements.md`, `Documentation.md`, `qwertychords_critical_audit.md` y `qwertychords_second_critical_audit.md`).

---

## 📄 Investigación académica: Entrada de texto abreviada y predicción (4)

| # | Título | Fuente / Autores | Año |
|---|--------|------------------|-----|
| 1 | [Abbreviated Text Input Using Language Modeling](https://www.eecs.harvard.edu/~shieber/Biblio/Papers/abbrev-nle-submit.pdf) | Stuart M. Shieber & Rani Nelken (*Natural Language Engineering*, Harvard) | 2007 |
| 2 | [Effect of a Word Prediction Feature on User Performance](https://kpronline.com/files/KOESTER-LEVINE-Effect-of-a-word-prediction-feature-on-user-performance.pdf) | Heidi Horstmann Koester & Simon P. Levine (*Augmentative and Alternative Communication*) | 1996 |
| 3 | [Assessing the Usefulness of Google Books' Word Frequencies (incluye SUBTLEX-US y SUBTLEX-ESP)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3111095/) | Marc Brysbaert & Boris New (2009); Fernando Cuetos et al. (2011) / PMC | 2011 |
| 4 | [NASA-Task Load Index (NASA-TLX); 20 Years Later](https://www.nasa.gov/wp-content/uploads/2026/01/hfes-2006-paper.pdf?emrc=6a0d42f3d931e) | Sandra G. Hart (sobre Hart & Staveland, 1988) / NASA Ames | 2006 |

**(1)** Shieber y Nelken proponen un método de entrada de texto comprimido basado en omitir vocales no iniciales y consonantes repetidas (reduciendo un 26.4% los caracteres) y decodificarlo mediante modelos estadísticos de lenguaje (*n*-gramas y transductores de estados finitos), evitando la carga cognitiva de seleccionar predicciones en tiempo real.
**(2)** Koester y Levine (mencionados en `Improvements.md` como "Loester & Levine") demuestran que, aunque la predicción de palabras ahorra pulsaciones (mediana del 38%), la carga perceptual y cognitiva de revisar listas suele anular la ganancia en velocidad neta (mediana de mejora de apenas 4%), un hallazgo clave detrás de los límites de velocidad de ciclo cerrado discutidos en las auditorías.
**(3)** Los corpus SUBTLEX-US (Brysbaert & New, 2009) y SUBTLEX-ESP (Cuetos et al., 2011), extraídos de subtítulos de cine y televisión, proporcionan frecuencias léxicas más fieles al lenguaje conversacional que los textos enciclopédicos.
**(4)** El índice NASA-TLX (desarrollado originalmente por Sandra G. Hart y Lowell E. Staveland en 1988) mide la carga de trabajo mental, física y temporal en estudios de interacción persona-computadora.

---

## 🎹 Biomecánica y técnica pianística (2)

| # | Título | Fuente / Autores | Año |
|---|--------|------------------|-----|
| 5 | [The Taubman Approach: Basic Principles](https://www.ednagolandsky.com/the-taubman-approach-basic-principles/) | Dorothy Taubman / Edna Golandsky | — |
| 6 | [Translating Taubman: The biomechanics of "curling the fingers" in piano technique](https://ruor.uottawa.ca/bitstreams/e8c34702-b092-4a46-80d8-76f72c32eff3/download) | University of Ottawa (uOResearch) | — |

**(5)** Resume los principios fundamentales de Dorothy Taubman sobre movimiento coordinado entre dedos, mano y antebrazo (alineación, rotación del antebrazo y movimientos de entrada/salida) para evitar tensión, tendinitis y síndrome del túnel carpiano.
**(6)** Estudio cualitativo y biomecánico que traduce la terminología pedagógica del enfoque Taubman al lenguaje anatómico y científico, explicando cómo evitar el aislamiento y la flexión forzada de los dedos reduce la co-contracción muscular.

---

## 📊 Leyes estadísticas y rendimiento computacional (2)

| # | Título | Fuente / Autores | Año |
|---|--------|------------------|-----|
| 7 | [Zipf's Law — Wikipedia](https://en.wikipedia.org/wiki/Zipf%27s_law) | George Kingsley Zipf (1935, 1949) | — |
| 8 | [Validity of the Single Processor Approach to Achieving Large Scale Computing Capabilities](https://www3.cs.stonybrook.edu/~rezaul/Spring-2012/CSE613/reading/Amdahl-1967.pdf) | Gene M. Amdahl (AFIPS Conference Proceedings) | 1967 |

**(7)** Documenta la ley empírica formulada por el lingüista George Kingsley Zipf (*The Psycho-Biology of Language*, 1935; *Human Behavior and the Principle of Least Effort*, 1949), según la cual la frecuencia de una palabra es inversamente proporcional a su rango en la tabla de frecuencias.
**(8)** Artículo original de Gene M. Amdahl que fundamenta la Ley de Amdahl sobre los límites teóricos de aceleración de un sistema cuando una fracción del proceso permanece secuencial (aplicada en `Improvements.md` al techo de velocidad de las palabras no comprimidas en QWERTY).

---

## Temas clave transversales

- **Dualidad compresión-predicción vs. sobrecarga cognitiva**: El trabajo de Shieber & Nelken (compresión mediante esqueleto consonántico) y el de Koester & Levine (costo cognitivo de las listas de predicción) explican tanto el diseño base de *QwertyChords* como las críticas sobre el carrusel visual.
- **Ergonomía aplicada del piano al teclado**: La técnica Taubman aporta el marco de alineación mano-antebrazo, aunque la auditoría cuestiona su traslado directo a la geometría asimétrica del teclado QWERTY.
- **Modelado estadístico y límites matemáticos**: La Ley de Zipf, los corpus SUBTLEX y la Ley de Amdahl sustentan el ranking léxico y las proyecciones de velocidad (WPM) del sistema.

---

*Investigación realizada el 1 de enero de 2027.*
