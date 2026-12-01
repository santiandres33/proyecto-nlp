# Proyecto NLP

```python
INTRUCCIONES
Organicen el notebook en secciones con encabezados en Markdown: carga de datos, preprocesamiento, modelado, evaluación y análisis de resultados.
Fijen las semillas aleatorias (random, numpy, torch, etc.) para que los resultados se puedan reproducir.

Incluyan un archivo requirements.txt (o environment.yml) con las versiones de las librerías.
Incluyan un README.md con:

    la estructura de carpetas,
    los pasos para instalar y ejecutar el proyecto,
    el orden en que se ejecutan los notebooks,
    el hardware usado (por ejemplo, la GPU) y el tiempo aproximado de ejecución.

Usen rutas relativas, no rutas absolutas de su computador.
Si entrenar el modelo toma mucho tiempo, compartan también los pesos del modelo entrenado.
```

### Feedback del prefesor

FORTALEZAS:

- La exploración de datos es amplia y crítica (13 candidatos, con razones de descarte).
- La formulación es original, rescatar la parte factual solo borrando, con transferencia al español.
- La sección de limitaciones es honesta, y la redacción es muy clara.

ASPECTOS A MEJORAR:

- La revisión tiene solo 5 artículos (el mínimo era 7), y uno es una revisión sistemática sin modelo. Agregar los sistemas ganadores de CheckThat! y trabajos con LLMs o edición por borrado (LaserTagger, Felix).
- La analítica proviene de los papers y las figuras están 'por completar': generar análisis propio (longitudes, clases, n-gramas o nubes por clase).
- Definir la evaluación del rescate en WNC/MBBMD (exact match, SARI, F1 de tokens); hoy solo se evalúa el clasificador. **Evaluar la clasificaion y el rescate**
- Explicitar los baselines, los modelos concretos (XLM-R, mDeBERTa, LLM) y los splits.
- Resolver las licencias 'por confirmar'.

SUGERENCIAS PARA ENRIQUECER EL PROYECTO Y HACERLO MÁS DESAFIANTE:

- Comparar el rescate como etiquetado de secuencias a nivel de token frente a un LLM con decodificación restringida a borrado.
- Evaluar en español con zero-shot cross-lingual, translate-train y translate-test, con IC bootstrap.
- Anotar 100–200 oraciones de noticias colombianas para medir el cambio de dominio, y hacer una evaluación humana mínima de la preservación del significado.

### Metricas aplicables

VIEJO Y DESACTUALIZADO (SOLO POR REFERENCIA)

#### Rescate

| **Prioridad / Origen** | **Métrica** | **Qué evalúa** | **Certeza y rol en tu pipeline** |
| --- | --- | --- | --- |
| **1. Estándar CheckThat!** | **Macro-F1** | Promedio no ponderado del F1 de ambas clases (objetiva y subjetiva). | **Muy alta.** Es la métrica oficial en la tarea de subjetividad de CheckThat!; evita que el desbalance de clases enmascare errores sobre la clase minoritaria. |
| **2. Base actual (Feedback)** | **Precision, Recall y F1 (clase Subjetiva)** | Exactitud y cobertura específicamente sobre las oraciones subjetivas. | **Muy alta.** En un pipeline secuencial, el *Recall* define cuántas oraciones subjetivas logran entrar a rescate, mientras que la *Precision* evita sobre-editar oraciones que ya eran objetivas. |
| **3. Alta aplicabilidad** | **PR-AUC / ROC-AUC** | Capacidad discriminativa del modelo a través de distintos umbrales de probabilidad. | **Alta.** Permite calibrar un umbral conservador (alta precisión) para enviar a edición solo casos con subjetividad clara sin mutilar texto objetivo. |
| **4. Relevante adicional** | **ECE (*Expected Calibration Error*) / Brier Score** | Concordancia entre la probabilidad predicha $P(\text{subj})$ y la frecuencia real de error. | **Media-Alta.** Crítica si vas a usar la caída de probabilidad $\Delta P_{\text{subj}}$ como métrica de éxito del rescate; un clasificador sobreconfiado distorsiona esa medición. |

#### Clasificacion

| **Prioridad / Origen** | **Métrica** | **Requiere ref. (R)** | **Qué evalúa y riesgo que mitiga** |
| --- | --- | --- | --- |
| **1. Feedback explícito** | **SARI** | Sí ($X, Y, R$) | Promedia n-gramas añadidos, conservados y eliminados. Es el estándar en WNC; mitiga el sesgo de premiar sistemas que devuelven $X$ sin cambios. |
| **2. Feedback explícito** | **F1 de tokens (global y *edit-level*)** | Sí ($Y, R$) | Solapamiento léxico con la referencia. Conviene reportar la variante *edit-level* (solo tokens modificados respecto a $X$) para evitar puntajes artificialmente altos por las palabras intactas. |
| **3. Feedback explícito** | **Exact Match (EM)** | Sí ($Y, R$) | Proporción de salidas idénticas a la referencia. Mide precisión quirúrgica, pero penaliza injustamente paráfrasis objetivas válidas. |
| **4. Muy alta aplicabilidad** | **BERTScore ($X$ vs. $Y$)** | No | Similitud coseno contextual token a token entre entrada y salida. Detecta pérdida de hechos o modificadores clave sin necesitar referencia humana (viable en español). |
| **5. Muy alta aplicabilidad** | **Éxito de transferencia (*Flip Rate* y $\Delta P_{\text{subj}}$)** | No | Proporción de salidas $Y$ que el clasificador de Etapa 1 reclasifica como objetivas y reducción media de probabilidad subjetiva. Indispensable porque la similitud con $X$ no garantiza que el tono subjetivo haya desaparecido. |
| **6. Alta aplicabilidad** | **Similitud coseno SBERT ($X$ vs. $Y$)** | No | Similitud en el espacio vectorial de oración completa. Funciona como restricción de fidelidad semántica global, pero nunca debe leerse de forma aislada ($Y = X$ da $1.0$). |
| **7. Alta aplicabilidad** | **Métrica compuesta ($G\text{-mean}$ / media armónica)** | No | Combina en un solo valor **objetividad ganada + preservación semántica + fluidez**. Estándar en *Text Style Transfer* para descartar modelos degenerados (copia exacta o borrado total). |
| **8. Relevante adicional** | **Fluidez / Pseudo-perplejidad (MLM/LM)** | No | Verosimilitud gramatical de $Y$ medida con un modelo de lenguaje congelado (ej. BETO/RoBERTa). Clave en español, donde borrar adjetivos o adverbios puede romper concordancia de género, número o régimen preposicional. |
| **9. Relevante adicional** | **Distancia de edición normalizada (Levenshtein / WER)** | No | Proporción de palabras o caracteres alterados respecto a $X$. Verifica que el rescate opere mediante ediciones mínimas y no reescriba libremente la oración. |
| **10. Relevante adicional** | **Preservación de entidades (NER-F1 entre $X$ e $Y$)** | No | Compara las entidades nombradas, fechas y cifras extraídas en $X$ y en $Y$. Audita que no haya alucinaciones ni pérdida de datos verificables. |

### Corpus aplicables

(viejo, esta aca por referencia)

**DatasetIdioma y dominioQué etiqueta realmente (granularidad)Tamaño y particionesFortaleza principalLimitación crítica frente a tu objetivoDónde encaja en el pipelineCheckThat! 2025 (Task 1)**9 idiomas (5 train/test: AR, BG, EN, DE, IT; 4 solo test: EL, PL, RO, UK). **Sin español.** Noticias reales.**Subjetividad binaria (`OBJ` / `SUBJ`)** a nivel de oración aislada (sin contexto de artículo).14.025 oraciones (35,4 % subjetivas). Particiones oficiales.Benchmark estándar del campo; alineado con tu definición de subjetividad en noticias; permite compararte contra sistemas ganadores.No incluye español; no distingue oraciones mixtas de opiniones puras; acuerdo humano moderado ($\alpha$/$\kappa$ de 0,30 a 0,55).
**Etapa 1 (Clasificación):** `Train` multilingüe principal + `Test` oficial contra sistemas ganadores.   **MBBMD v2Español (España).** 10 medios de prensa en temas políticos y sociales.**Sesgo mediático** a nivel de documento, oración y **palabras exactas** (6 manifestaciones; predominan lenguaje cargado y adjetivos subjetivos).100 artículos; 2.348 oraciones (`1.231` train / `529` test / `588` control).Único corpus abierto de noticias reales en español con artículos completos y marcas a nivel de palabra; permite medir contexto y Token-F1 sin anotar.Modela *sesgo mediático*, no solo subjetividad; tamaño pequeño (49 artículos de `train`); sesgo hacia prensa española y temas políticos.
**Etapa 1:** `Test` *zero-shot* en ES + ablación de contexto con `MarIA`.
**Etapa 2 (Rescate):** `Test` en ES (Token-F1 / EM sobre palabras marcadas).   **WNC (*Wiki Neutrality Corpus*)Inglés.** Artículos enciclopédicos de Wikipedia.Pares paralelos `(sesgada → neutral)` según política NPOV (57,7 % encuadre valorativo, 25 % epistemológico, 11,7 % demográfico).181.496 pares totales; subconjunto 1 palabra: 55.503 (`53.803` train / `700` dev / `1.000` test).Único recurso masivo con referencia humana neutralizada; permite entrenar y calcular SARI, Exact Match y Edit-F1.Prosa enciclopédica en inglés, no periodismo; conserva atenuadores (*«posiblemente»*); en 1-palabra, solo el 38 % se resuelve borrando sin sustituir.
**Etapa 2 (Rescate):** `Train` y `Test` controlado en inglés (métricas con referencia).   **BABEInglés.** Medios de comunicación de EE. UU.Etiquetas por oración en **3 clases (`factual`, `mixta`, `opinativa`)** + etiquetas de sesgo a nivel de palabra.3.700 oraciones anotadas por expertos.Único corpus de noticias reales que separa explícitamente **oraciones mixtas** de opinativas y marca las palabras subjetivas.Solo inglés y dominio político estadounidense; volumen intermedio; sin columna de oración reescrita (solo palabras marcadas).
**Etapa 1 / Análisis:** Validar si el pipeline distingue bien `mixtas` (rescatables) de `opinativas` (descartables).
**Etapa 2:** `Test` (o `Train` complementario) de etiquetado por palabra.

**TAGFACT** (factualidad de predicados en español, descartado por tener solo ~160 oraciones) y **ClaimBuster** (afirmaciones factuales verificables, descartado por ser de debates en inglés)

#### Premisas acordadas y decisiones cerradas

VIEJO Y DESACTUALIZADO (SOLO POR REFERENCIA)

- **Propósito:** Reducir el ruido informativo y promover rendición de cuentas mediática (*media accountability*) entregando una **condensación extractiva ordenada de aserciones *realis* no evaluativas** (sin verificar veracidad).
- **Regla del predicado matriz:** Se conservan los actos institucionales o declarativos ocurridos junto con su cautela legal o epistémica en complementos argumentales (*«La Fiscalía imputó al funcionario por presuntamente desviar fondos»*; *«El juez ordenó investigar si hubo fraude»*; *«El Banco Central proyecta una inflación del 4 %»*). Se poda o descarta únicamente la carga evaluativa y la especulación *irrealis* añadida desde la voz editorial (como adjuntos o apositivas predictivas: *«El ministerio firmó el decreto, medida que agravará el déficit»* → *«El ministerio firmó el decreto»*).
- **Componentes descartados definitivamente:** Arquitectura `Felix (3D)`, pipeline masivo de destilación (`B0`) con doble LLM y traducción automática (`translate-train` / `translate-test`)

#### Ruta de ejecución (Núcleo vs. Extensiones)

VIEJO Y DESACTUALIZADO (SOLO POR REFERENCIA)

#### Fase 1 — Núcleo obligatorio

- `B1`: Entrenar `mDeBERTa-v3-base` y `xlm-roberta-base` en `CheckThat! 2025` junto con los *baselines* (clase mayoritaria, TF-IDF + Regresión Logística y tabla de ganadores de CheckThat! 2025); evaluar *zero-shot* en `MBBMD v2` y `BABE`.
- `B4`: Implementar el clasificador de 3 estados en el LLM 7B *few-shot* y correr el PoC derivado sobre `TAGFACT` (agregación por predicado raíz con `spaCy`).
- Rescate base (`3A` y `3C`): Entrenar `B2-Tag` (`mDeBERTa-v3-base`) en pares de borrado de `WNC` y correr `B3` (LLM 7B edición mínima); evaluar en `WNC` (SARI, Exact Match, Edit-F1) y `MBBMD v2` (Token-F1).
- `B5` y evaluación integrada: Ejecutar auditoría no circular (NLI, BERTScore, NER-F1, pseudo-perplejidad con `MarIA`), curar *human-in-the-loop* las ~100 oraciones de `XL-Sum` y calcular la métrica compuesta (media armónica/geométrica de preservación NLI, filtrado *irrealis*, reducción evaluativa y fluidez) con IC *bootstrap*.

#### Fase 2 — Extensiones de costo medio:

- `B2-LLM` (`3B`): Implementar el `LogitsProcessor` para borrado estricto en el LLM 7B (controlando tokens repetidos mediante seguimiento de índices de palabra o ventana acotada).
- Ablación de contexto en español: Ajustar `MarIA` (`roberta-base-bne`) en `MBBMD v2 train` comparando oración aislada vs. ventana local (`prev + X + next`) sobre `MBBMD v2 test`.
- Flujo `F5`: Conectar la regla de disparo desde `B5` hacia el *fallback* condicional `B3`.
- *Baseline* de `B4`: Ajustar `mDeBERTa-v3-base` en `ClaimBuster` para contrastar contra el 7B *few-shot* en `TAGFACT`.

#### Checkpoint FINAL

viejo y desactulizado, por referncia esta aca

#### Bloques

| ID | Bloque / Capacidad | Entrada → Proceso → Salida | Modelos y Baselines | Datasets aplicables (Estándar y Derivado) | Auditoría honesta: qué SÍ y qué NO puedes extraer de cada dataset |
| --- | --- | --- | --- | --- | --- |
| `B4` | **Filtro de Modalidad *Realis / Irrealis* (Eje 2)** | **In:** Oración \(X\) (+ contexto de párrafo/noticia en 7B). **Proc:** Evalúa modalidad del predicado matriz, verifica atribución a **entidad explícita identificable** (Regla 1A; descarta atribuciones anónimas como *«según testigos»*), respeta negaciones *realis* (`negación factual ≠ irrealis`) y detecta adjuntos *irrealis* editoriales. **Out:** `REALIS_PURO` (→ `B1`), `REALIS_CON_IRREALIS` (→ Rescate) o `IRREALIS_PURO` (→ `∅`). | **Titular (Fase 1):** LLM 7B (`Qwen2.5-7B-Instruct` o `Llama-3.1-8B-Instruct`) *few-shot* estructurado (3 estados). **Baseline comparativo (Fase 2):** `mDeBERTa-v3-base` ajustado en `ClaimBuster` (*zero-shot* a ES) + regla léxica de futuros/condicionales. | **Derivado PoC (Test ES):** `TAGFACT` (11 noticias, ~160 oraciones, 633 predicados; agregación por predicado raíz con `spaCy`). **Derivado (Train/Test EN, fusión 3→2, Fase 2):** `ClaimBuster` (23.533 oraciones; `factual sin importancia ∪ factual verificable` vs. `sin afirmación factual`). **Test integrado ES:** Muestra curada *human-in-the-loop* `XL-Sum` (~100 oraciones BBC Mundo). | `TAGFACT`**:** **SÍ** valida detección de ancla `REALIS` vs. `IRREALIS_PURO` en prensa real en español sin anotar; **NO** sirve para entrenar (muy pequeño), no mide carga evaluativa ni evalúa poda de adjuntos `REALIS_CON_IRREALIS`. `ClaimBuster`**:** **SÍ** aproxima aserción factual verificable vs. opinión/cháchara descartable; **NO** es prensa escrita (son debates presidenciales hablados de EE. UU.). |
| `B1` | **Clasificador de Carga Evaluativa / Subjetividad Editorial (Eje 1)** | **In:** Oraciones `REALIS_PURO` provenientes de `B4`. **Proc:** Detecta juicios de valor, lenguaje cargado y postura personal del autor. **Out:** `SIN_CARGA` (sale intacta a `B5`) o `CON_CARGA` (→ Rescate) + \(P(\text{carga})\) calibrada. | **Modelos (Fase 1):** `mDeBERTa-v3-base`, `xlm-roberta-base` (multilingüe). **Baselines:** Clase mayoritaria, **TF-IDF + Regresión Logística** (control léxico) y **sistemas ganadores de CheckThat! 2025**. | **Estándar (Train/Test multilingüe):** `CheckThat! 2025 Task 1` (14.025 oraciones, 9 idiomas sin ES). **Derivado (Test *zero-shot* ES):** `MBBMD v2 test` (529 oraciones; sin entrenar en sus 49 artículos). **Derivado (Test EN 3→2):** `BABE` (3.700 oraciones; `factual` vs. `mixta ∪ opinativa`). | `CheckThat! 2025`**:** **SÍ** mide postura personal del autor en prensa y habilita comparación directa con sistemas ganadores; **NO** incluye español, es binario (no separa mixtas de opinativas) y no filtra pronósticos neutros (acuerdo humano 0,30–0,55). `MBBMD v2`**:** **SÍ** aporta prensa en español como prueba *zero-shot* y marcas de lenguaje cargado/adjetivos subjetivos; **NO** modela modalidad *irrealis* y mide sesgo mediático. `BABE`**:** **SÍ** separa `factual` / `mixta` / `opinativa` en noticias; **NO** está en español y se restringe a política estadounidense. |
| `B2` | **Rescate por Borrado Puro (**\(Y \subseteq X\)**)** | **In:** Oraciones `CON_CARGA` (de `B1`) y `REALIS_CON_IRREALIS` (de `B4`). **Proc:** Elimina tokens de carga evaluativa o secuencias contiguas de adjuntos *irrealis* sin insertar palabras nuevas. **Out:** Subsecuencia estricta \(Y \subseteq X\) (cero alucinaciones) o `∅` si no queda predicado válido. | `B2-Tag` **(**`Flujo A`**):** `mDeBERTa-v3-base` (`KEEP`/`DELETE` a nivel token). `B2-LLM` **(**`Flujo B`**):** LLM 7B (`Qwen2.5-7B` o `Llama-3.1-8B`) con `LogitsProcessor` (fija en \(-\infty\) todo el vocabulario excepto tokens posteriores en \(X\) y `EOS`). **Baseline:** Identidad (\(Y = X\)). | **Estándar (Train/Test EN):** `WNC` (subconjunto 1-palabra: `53.803` train / `700` dev / `1.000` test; filtrado a pares de borrado excluyendo sesgo demográfico y ruido). **Derivado (Test ES):** `MBBMD v2 test` (palabras marcadas → máscara `DELETE`). **Derivado (Test EN):** `BABE` (palabras marcadas + control de 3 clases). | `WNC`**:** **SÍ** permite entrenar/evaluar borrado de encuadre valorativo (57,7 %) y epistemológico (25 %) con SARI, Exact Match y Token-F1; **NO** es periodismo (neutralidad NPOV de Wikipedia en inglés), conserva atenuadores, mezcla edición estilística (5,6 % ruido) y en 1-palabra solo el 38 % se resuelve sin sustituir. `MBBMD v2` **/** `BABE` **(nivel palabra):** **SÍ** permiten medir Token-F1 y Exact Match de borrado léxico en prensa real; **NO** incluyen referencia reescrita completa ni anotan poda de subordinadas *irrealis*. |
| `B3` | **Rescate por Edición Mínima Controlada** | **In:** Oración donde el borrado puro falla o destruye el predicado (p. ej., verbo cargado *«despilfarró»*). **Proc:** Sustitución léxica mínima preservando entidades explícitas, modalidad del predicado matriz y hechos. **Out:** Oración neutralizada \(Y'\) (admite reemplazos mínimos) o `∅`. | `B3` **(**`Flujo C` **y *fallback* de** `Flujo D`**):** LLM 7B (`Qwen2.5-7B` o `Llama-3.1-8B`) sin candado `LogitsProcessor`, instruido para edición léxica mínima. **Baseline:** Identidad (\(Y = X\)). | **Estándar (Test EN):** `WNC` completo (incluye el 62 % de 1-palabra que exige sustitución). **Test integrado ES:** Muestra curada *human-in-the-loop* `XL-Sum` (~100 oraciones). | `WNC` **completo:** **SÍ** cuantifica cuánto supera la sustitución léxica el techo del 38 % del borrado puro en neutralidad NPOV; **NO** evalúa reglas periodísticas en español ni poda *irrealis*. **Muestra curada** `XL-Sum`**:** **SÍ** evalúa la unión exacta de ambos ejes en español internacional sin circularidad de LLM; **NO** es un benchmark masivo (requiere IC *bootstrap*). |
| `B5` | **Re-verificación Automática No Circular y Condensación** | **In:** Pares \((X_i, Y_i)\) supervivientes del artículo. **Proc:** Audita de forma independiente: (1) NLI (\(X_i \models Y_i\), detecta hechos fabricados o atenuadores legales borrados), (2) BERTScore (\(X_i, Y_i\)) y NER-F1, (3) pseudo-perplejidad gramatical (**PPPL / PLL**, Salazar et al., 2020) con `MarIA-large` **(**`PlanTL-GOB-ES/roberta-large-bne`**) congelado**, (4) re-chequeo de carga evaluativa residual. **Out:** Condensación extractiva ordenada de aserciones *realis* no evaluativas + señal de rechazo o escalado (`Flujo D`). | `mDeBERTa-v3-base-xnli` (NLI), BERTScore, extractor NER, `MarIA-large` **(**`roberta-large-bne`**) congelado** (PPPL). | Aplicable sin referencia sobre las salidas de cualquier conjunto de prueba (`WNC`, `MBBMD v2`, `BABE`, `TAGFACT`, `XL-Sum`). | **Auditoría sin referencia:** **SÍ** detecta pérdida de sentido (NLI), pérdida de entidades explícitas (NER-F1) y concordancias rotas en español (PPPL) que SARI/BERTScore ocultan; **NO** verifica veracidad externa ni sustituye la muestra curada *human-in-the-loop* para validar la definición completa. |

#### MApa flujos

| Dimensión / Fase | Flujo A: Borrado supervisado (Sequence Tagger) | Flujo B: Borrado con LLM 7B restringido (LogitsProcessor) | Flujo C: Edición mínima con LLM 7B (Contraste) | Flujo D: Cascada Híbrida Adaptativa |
| --- | --- | --- | --- | --- |
| **Prioridad en Esquema 1** | **Núcleo obligatorio (Fase 1)** — cumple *feedback* base de etiquetado por token. | **Núcleo obligatorio (Fase 1)** — cumple contraste pedido por el profesor bajo borrado estricto en ES. | **Núcleo obligatorio (Fase 1)** — cuantifica el techo del borrado puro frente a sustitución mínima. | **Extensión condicional (Fase 2)** — ensamble final si alcanza el tiempo tras cerrar `A`, `B` y `C`. |
| **Secuencia exacta de bloques** | `B4` → `B1` → `B2-Tag` → `B5` | `B4` → `B1` → `B2-LLM` → `B5` | `B4` → `B1` → `B3` → `B5` | `B4` → `B1` → `B2` (`LLM` o `Tag`) → `B5` → *fallback* condicional a `B3` → `B5` |
| **Mecanismo de rescate** | `B2-Tag`**:** `mDeBERTa-v3-base` clasifica cada token como `KEEP` / `DELETE` (entrenado en pares de borrado de `WNC`). | `B2-LLM`**:** LLM 7B (`Qwen2.5-7B` o `Llama-3.1-8B`) con `LogitsProcessor` que garantiza matemáticamente \(Y \subseteq X\) o `∅` (con contexto de párrafo/noticia). | `B3`**:** LLM 7B sin máscara de borrado, instruido para sustitución léxica mínima o `∅`. | Ejecuta primero `B2` (borrado estricto); solo si `B5` detecta agramaticalidad (alta PPPL en `MarIA-large`) o carga evaluativa residual en el predicado, escala esa oración a `B3` y la re-valida por NLI en `B5`. |
| **Garantía anti-alucinación** | **Absoluta por construcción** (\(Y \subseteq X\)). | **Absoluta por construcción** (\(Y \subseteq X\)). | **Parcial / *post-hoc*** (auditada vía NLI y NER-F1 en `B5`). | **Alta y acotada:** borrado estricto por defecto; edición mínima solo bajo disparo y validación NLI. |
| **Caso 1 (**`REALIS_CON_IRREALIS`**):** *«El ministerio firmó el decreto, medida que agravará el déficit.»* | Limitación esperada y medible: `B2-Tag` (entrenado en ediciones cortas de `WNC`) suele fallar al podar la subordinada *irrealis* larga. | Poda la secuencia contigua *«, medida que agravará el déficit»* manteniendo cero alucinaciones. | Poda limpia con ajuste de puntuación si hace falta. | Resuelto en primera pasada por `B2-LLM` sin activar `B3`. |
| **Caso 2 (verbo cargado):** *«El alcalde despilfarró 500 millones en publicidad.»* | Falla: conserva *«despilfarró»* o mutila la oración dejándola sin verbo. | Falla o descarta (`∅`) perdiendo el hecho verificable del gasto. | Neutraliza el verbo (*«despilfarró»* → *«gastó»*), pero expone toda la noticia a generación libre. | **Resuelto con riesgo acotado:** `B2` falla en `B5` → `B3` neutraliza el verbo → `B5` verifica \(X \models Y\) por NLI. |
| **Evaluación unitaria e integrada** | `B4`: Macro-F1 en `TAGFACT` (y `ClaimBuster` en Fase 2). `B1`: Macro-F1, Precision/Recall, PR-AUC, ECE en `CheckThat! 2025`, `MBBMD v2 test`, `BABE`. `B2`: SARI, EM, Edit-F1 en `WNC` borrado; Token-F1 en `MBBMD v2 test` y `BABE`. Integrado: `XL-Sum` curado + métrica compuesta + IC *bootstrap*. | Exactamente las mismas métricas y particiones que **Flujo A** (contraste 1-a-1 `Flujo A vs. Flujo B`). | Mismos conjuntos + `WNC` completo (cuantifica ganancia frente al techo del 38 % de borrado puro vs. tasa de fallos NLI). | Mismos conjuntos + reporte explícito de **% resuelto en** `B2` **vs. % escalado a** `B3` y tasa de rechazo en `B5`. |

#### Glosario desambiguador

- **Veracidad (*truthfulness*):** Correspondencia de un enunciado con la realidad externa comprobada. **Fuera de alcance.**
- **Aserción *realis* no evaluativa (objetivo del sistema):** Enunciado cuyo predicado matriz afirma un hecho consumado o un acto institucional/declarativo efectivamente ocurrido (lo que el medio reporta que pasó, sea verdadero o falso), libre de carga evaluativa del autor.
- **Aserción *irrealis* no atribuida:** Pronóstico, predicción, hipótesis, suposición o especulación emitida desde la voz editorial sin anclaje en un acto institucional/declarativo ocurrido. **Debe descartarse (`∅`).**
- **Modalidad *realis / irrealis* del predicado matriz (Eje 2):** Distinción entre hechos o actos declarativos ocurridos (*realis*) y eventos no ocurridos, hipotéticos o proyectados desde la voz del autor (*irrealis*).
- **Carga evaluativa / Subjetividad editorial (Eje 1):** Juicios de valor, opiniones, lenguaje cargado y postura personal del autor (fenómeno anotado en CheckThat! Task 1).
- **Neutralidad NPOV:** Criterio enciclopédico de punto de vista neutral (WNC); remueve lenguaje cargado pero conserva atenuadores y descripciones neutras de pronósticos o posturas atribuidas.
- **Sesgo mediático intra-oracional:** Manifestaciones lingüísticas de parcialidad marcables dentro de una oración (MBBMD v2 y BABE).
- **Sesgo de cobertura, selección o agenda (*coverage / selection / agenda-setting bias*):** Asimetría temática entre múltiples noticias de un medio aunque cada noticia individual sea neutra. **Fuera de alcance**.

| Oración | Clasificación esperada | Justificación |
| --- | --- | --- |
| El ministro firmó el decreto. | Realis puro | Acontecimiento reportado. |
| El ministro no firmó el decreto. | Realis puro | Negación factual. |
| El ministro firmará el decreto. | Irrealis puro | Acontecimiento futuro. |
| El ministro podría firmar el decreto. | Irrealis puro | Posibilidad. |
| El ministro firmó el decreto, lo que agravará el déficit. | Mixta | Acontecimiento y predicción separables. |
| El ministro anunció que firmará el decreto. | Realis puro | Acto declarativo realizado. |
| La Fiscalía investiga si hubo fraude. | Realis puro | Actividad de investigación existente. |
| Según testigos, el vehículo circulaba en contravía. | Realis puro | Aserción reportada; no se aplica filtro de atribución. |
| El alcalde despilfarró 500 millones. | Realis puro | La carga evaluativa corresponde a B1. |
| Afortunadamente, el ministro firmó el decreto. | Realis puro | La modalidad es independiente de la valoración. |

┌─────────────────────────┐
│   Oración original X    │
└────────────┬────────────┘
│
▼
┌─────────────────────────────────────────────────────┐
│           B4 · Clasificador de modalidad            │
│           LLM 7B · Few-shot estructurado            │
│        3 estados · Regla del predicado matriz       │
└───────┬──────────────────┬──────────────────┬───────┘
│                  │                  │
[Irrealis puro]        [Mixta]         [Realis puro]
│                  │                  │
▼                  │                  ▼
┌───────────────────┐        │      ┌───────────────────────┐
│    Descarte ∅     │        │      │ B1 · Eval. subjetiva  │
│   (registrado)    │        │      │ mDeBERTa-v3 / XLM-R   │
└─────────┬─────────┘        │      └─────┬─────────────┬───┘
│                  │            │             │
│                  │       [Con carga]   [Sin carga]
│                  │            │             │
│                  ▼            ▼             ▼
│     ┌──────────────────────────────────┐  ┌───────────────┐
│     │  Rescate de contenido realis     │  │   Conservar   │
│     │ (Carga evaluativa + irrealis)    │  │     Y = X     │
│     │ ┌──────────┬──────────┬────────┐ │  └───────┬───────┘
│     │ │ Flujo A  │ Flujo B  │Flujo C │ │          │
│     │ │ B2-Tag   │ B2-LLM   │  B3    │ │          │
│     │ │mDeBERTa  │ LLM 7B   │ LLM 7B │ │          │
│     │ │KEEP/DEL  │ Y ⊆ X    │Ed. mín.│ │          │
│     │ │(WNC)     │LogitsProc│Few-shot│ │          │
│     │ └────┬─────┴────┬─────┴───┬────┘ │          │
│     └──────┼──────────┼─────────┼──────┘          │
│            └──────────┼─────────┘                 │
│                       ▼                           │
│     ┌──────────────────────────────────┐          │
│     │    B5 · Auditoría independiente  │          │
│     │  NLI (X⊨Y) + BERTScore + PPPL    │          │
│     │     (MarIA-large congelado)      │          │
│     └─────────────────┬────────────────┘          │
│                       │                           │
└───────────────────────┼───────────────────────────┘
▼
┌───────────────────────────────────┐
│  Resultados individuales A / B / C│
│ Intactas, rescatadas y descartadas│
└─────────────────┬─────────────────┘
│
▼
┌───────────────────────────────────┐
│ Comparación experimental A / B / C│
│    Eficacia, fidelidad y costo    │
└───────────────────────────────────┘

**Tokenización léxica con *offsets* de caracteres (`(token, start_char, end_char)`):** Al reconstruir $Y$ en Python a partir de `[K, K, D, K, K]`, conservar los índices originales en $X$ permite reensamblar la cadena sin dañar mayúsculas, comillas ni puntuación adyacente. Además, al derivar las etiquetas en `WNC`, asegura que el comparador verifique subsecuencia ordenada sobre tokens normalizados (minúsculas) pero guarde la máscara sobre los tokens originales.**Anclaje de índice en el `LogitsProcessor` de `Flujo B` (evitar desfase *off-by-one*):** Si `Qwen 7B` genera una secuencia plana de $N$ letras (`K K D K...`), en oraciones largas (>25 palabras) puede perder la cuenta y correr una etiqueta por una posición, borrando la palabra equivocada aunque la longitud total siga siendo $N$. Formatea $X$ en el *prompt* como `0:palabra_0 1:palabra_1 ...` y haz que el `LogitsProcessor` fuerce determinísticamente el prefijo `i:` en cada paso $i \in \{0, \dots, N-1\}$ antes de restringir el siguiente token únicamente a `{K, D}` (y `EOS` al terminar $N-1$). Así eliminas por construcción cualquier corrimiento de índice.