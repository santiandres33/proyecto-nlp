# Detección de subjetividad y rescate por edición mínima a nivel de oración: comparación de tres estrategias con evaluación en español

**Borrador preliminar (2026-12-03), para seguir trabajándolo en Claude Desktop.**

Convenciones del borrador:
- Cada cifra lleva su IC 95 % y, entre corchetes, su fuente. `E10 x.csv` es `artifacts/metrics/E10-analisis-58d757cae68d/x.csv`; `E09 …` remite a `artifacts/metrics/E09-*`; también se citan celdas del notebook (p. ej., [celda 5.1c]).
- `[VERIFICAR]` marca lo que no sale de una tabla congelada.
- `[REF: …]` marca una referencia bibliográfica pendiente.
- Las figuras y tablas están en `artifacts/figures/E10/`, salvo F1b–F1d (longitudes de los textos, celda 1.4b), que están en `artifacts/figures/E02/`.

*[Resumen: escribir al final, unas 150 palabras.]*

---

## 1. Introducción

Muchas oraciones de noticias mezclan lo que ocurrió con la valoración de quien lo cuenta («El incompetente ministro firmó el decreto»). Este trabajo aborda dos tareas a nivel de oración:
- **Detectar** las oraciones subjetivas (B1).
- **Rescatarlas:** editar lo mínimo para quitar la carga valorativa del autor sin tocar el contenido factual reportado.

Se comparan tres estrategias de rescate con distinta supervisión y distinta libertad de edición:
- **A:** un etiquetador supervisado que decide qué palabras borrar.
- **B:** un LLM obligado a solo borrar, mediante decodificación restringida.
- **C:** el mismo LLM con edición mínima libre.

Un auditor independiente (B5) revisa cada edición. La evaluación incluye el español por transferencia, porque no hay datos de entrenamiento en español para ninguna de las dos tareas.

**Preguntas** (MASTER_PLAN §4.1):
1. ¿Cómo rinde B1 en el benchmark nativo y cómo transfiere al español?
2. A frente a B: dos formas de decidir qué borrar.
3. B frente a C: mismo LLM, borrado estricto o edición libre.
4. A frente a C: estrategias de extremo a extremo.
5. ¿Qué efecto tiene el enrutamiento de B1 en un sistema integrado en español?

La comparación es entre **estrategias completas**: no se identifica el efecto causal aislado de la arquitectura ni de la restricción (R09).

**Contribuciones:**
1. Un rescate por borrado estricto con un LLM: la decodificación restringida garantiza que la salida es una subsecuencia de la entrada.
2. Una comparación pareada A/B/C con IC por bootstrap en inglés (WNC) y en español (MBBMD y noticias de XL-Sum).
3. Un protocolo de referencias *silver* validadas por el investigador para evaluar el sistema integrado en español.

### 1.1 Vocabulario (qué se mide y qué no)

Definiciones del proyecto, MASTER_PLAN §1.1:

| Término | Significado en este trabajo | Lo que NO es |
|---|---|---|
| Subjetividad (OBJ/SUBJ) | Etiqueta operativa de CheckThat! Task 1: la oración expresa la opinión, valoración o postura del autor | Veracidad, sesgo general ni presencia o ausencia de hechos |
| Contenido factual reportado | Lo que el texto presenta como afirmación sobre el mundo o como acto declarativo, con su alcance, negación, atribución e incertidumbre | Hechos verificados: no se contrastan con evidencia externa |
| Veracidad | Correspondencia con la realidad | Fuera de alcance |
| Verificabilidad | Posibilidad de contrastar una afirmación | Motivación del proyecto; B1 no la mide |
| Realis/irrealis | Modalidad: eventos ocurridos frente a hipotéticos o proyectados | No se implementa un clasificador de modalidad (B4 se eliminó) |
| Neutralización | Reducir el lenguaje valorativo por edición local | WNC usa el criterio NPOV de Wikipedia; MBBMD marca manifestaciones de sesgo en prensa: no son exactamente la misma tarea |
| Rescate | Editar para conservar lo factual; el resultado puede ser copia, edición, vacío o fallo | B5 no certifica verdad ni neutralidad |
| Borrado estricto | La salida Y es una subsecuencia ordenada de unidades léxicas completas de X | No garantiza que se conserve el significado (puede borrar un «no») |

Ejemplos de los límites, MASTER_PLAN §1.2:
- «El alcalde despilfarró 500 millones»: A y B no pueden sustituir «despilfarró» por «gastó». Copiar puede ser más fiel que borrar el verbo.
- «El ministerio no publicó el contrato»: un borrado estructuralmente válido que quite «no» invierte el sentido.
- «El ministerio firmará el decreto»: puede pasar como OBJ, porque no se filtra la modalidad.

### 1.2 Del plan inicial al sistema evaluado

La Entrega 1 proponía:
- extraer las oraciones objetivas de una noticia;
- rescatar la parte factual de las mixtas solo borrando palabras;
- evaluar únicamente el clasificador, sin anotación manual.

El profesor pidió [references/check_22.md]:
- definir la evaluación del rescate (EM, SARI, F1 de tokens);
- explicitar baselines, modelos y particiones;
- comparar un etiquetador por token con un LLM restringido a borrar (LaserTagger, FELIX).

Un plan intermedio amplió el sistema con un filtro de modalidad (B4), atribución explícita, destilación, traducción, una cascada híbrida y ablaciones de contexto. Antes de implementar, el alcance se redujo al núcleo comparable con datos disponibles: B1 → A/B/C → B5, por oración (D01, D05: priorizar la solidez metodológica cuando el beneficio conceptual es bajo). Durante la ejecución, los cambios metodológicos se registraron con su decisión:
- **CM01:** B5 bloquea las salidas rechazadas en una segunda pista.
- **CM02:** referencias *silver* validadas en lugar de escritas a mano.

**Tabla 1.2. Alcance: planeado frente a ejecutado**

| Planeado | Ejecutado | Motivo | Decisión |
|---|---|---|---|
| Rescate solo por borrado (Entrega 1) | Tres estrategias: A (etiquetador), B (LLM restringido a borrar), C (LLM con edición mínima) | Comparación sugerida por el profesor; C mide el techo del borrado | D01, D02 |
| Evaluar solo el clasificador | Evaluar clasificación y rescate (SARI, edit-F1, EM, Token-F1) | Feedback de la Entrega 1 | D12c, D12k |
| Sin anotación manual | 50 oraciones de XL-Sum con referencias *silver* validadas | Hacía falta una evaluación integrada en noticias en español | D12a, CM02 |
| B4 (modalidad realis/irrealis) y regla 1A (atribución explícita) | Eliminados | No hay benchmark adecuado en español (TAGFACT: 11 noticias); su beneficio conceptual no justificaba el costo [VERIFICAR motivo exacto] | D01, §1.1 |
| B0 (destilación con dos LLM) y traducción (translate-train/test) | Eliminados | Costo y riesgo de artefactos de traducción [VERIFICAR motivo exacto] | D01, D06 |
| Flujo D (cascada híbrida), correferencia y ablación de contexto | Eliminados; el sistema trabaja con oraciones aisladas | Complejidad; dependían de B4 o de contexto de documento | D01, §1.1 |
| Análisis de sesgo de cobertura o agenda | Fuera de alcance | No es un fenómeno intraoracional | §1.1 |
| XLM-R y BABE para B1 | Un solo transformer (mDeBERTa-v3) | Un único B1 comparable; BABE sin licencia confirmada [VERIFICAR] | D07 |
| Evaluación humana ciega de las salidas; anotar noticias colombianas | No se hizo | Fuera del esfuerzo aprobado; se mantiene solo la muestra *silver* | D14 |
| Recomputación completa; ejecución única de arriba abajo | Omitidas | Opcionales: la reproducibilidad se comprueba con la evidencia de §10 | D31, D36 |

---

## 2. Trabajo relacionado

*[Marcadores por tema; las referencias se completan en Claude Desktop. El profesor pidió al menos 7 artículos.]*

- **Subjetividad por oración en noticias:**
  - CheckThat! 2025 Task 1: overview [REF: Ruggeri et al., 2025, CEUR-WS Vol-4038, paper 51].
  - Sistemas ganadores por idioma [REF: CEA-LIST; TIFIN INDIA; QU-NLP; SmolLab_SEU; XplaiNLP; AI Wizards].
  - NewsSD-ENG [REF: Antici et al., 2024].
- **Neutralización y WNC:**
  - Wiki Neutrality Corpus y neutralización automática [REF: Pryzant et al., 2020].
  - Sesgo por palabra en noticias [REF: BABE, Spinde et al., 2021].
  - Sesgo mediático en español y MBBMD [REF: Rodrigo-Ginés et al., 2024; 2026a; 2026b].
- **Edición como etiquetado:**
  - LaserTagger [REF: Malmi et al., 2019].
  - FELIX [REF: Mallinson et al., 2020].
  - Relación con A: etiquetar cada token como conservar o borrar.
- **LLM con decodificación restringida:**
  - Generación con restricciones o gramáticas: logits processors y decodificación guiada por plantilla [REF: por buscar].
  - Relación con B: la restricción garantiza el borrado estricto.
- **Métricas de edición:**
  - SARI [REF: Xu et al., 2016] y su implementación en EASSE [REF: Alva-Manchego et al., 2019].
  - Bootstrap para IC [REF: Efron y Tibshirani, 1993; Koehn, 2004].
- **Auditoría:**
  - NLI multilingüe [REF: mDeBERTa-v3-base-mnli-xnli].
  - BERTScore [REF: Zhang et al., 2020].
  - Pseudo-perplejidad [REF: Salazar et al., 2020].
- **Contexto general:**
  - Desorden informativo [REF: Wardle y Derakhshan, 2017].
  - Lenguaje subjetivo [REF: Wiebe et al., 2004].

---

## 3. Datos

> **T1** (conjuntos, uso, tamaño, fuente y licencia): `artifacts/figures/E10/T1_datos.md`
> **F1** (CheckThat!: oraciones por idioma y clase, desarrollo frente a test): `artifacts/figures/E10/F1_datos_checkthat.png`
> **F1b** (CheckThat!: longitud de las oraciones por clase e idioma, train + dev): `artifacts/figures/E02/F1b_longitud_checkthat.png`
> **F1c** (WNC y MBBMD: longitud de las oraciones, train): `artifacts/figures/E02/F1c_longitud_wnc_mbbmd.png`
> **F1d** (XL-Sum: longitud de los artículos, train): `artifacts/figures/E02/F1d_longitud_xlsum.png`

- **CheckThat! 2025 Task 1.**
  - Contenido: oraciones de noticias etiquetadas OBJ/SUBJ.
  - Particiones: train 6.418, dev 2.401, dev_test 2.332 (2.319 tras quitar 13 solapadas) y test oficial 3.120 en 9 archivos [T1].
  - Idiomas: se entrena con árabe, búlgaro, alemán, inglés e italiano. Griego, polaco, rumano y ucraniano solo aparecen en test.
  - Distribución de clases: la proporción de SUBJ cambia entre desarrollo y test (árabe: 43 % frente a 30 %; griego: 16 %) [F1]. Por eso la métrica es macro-F1.
  - El test griego tiene 2 oraciones «Uncertain» (§6.1).
- **WNC (Wiki Neutrality Corpus), subconjunto oficial de una palabra.**
  - Particiones: train 53.803, dev 700 y test 1.000 pares [T1].
  - A se entrena con los 28.043 pares de train compatibles con borrado: la versión neutral solo borra palabras. Se excluyen los pares ambiguos y los que solapan con dev o test (D10) [T1].
  - El test se usa completo y se reporta también por subconjunto: compatibles con borrado (503 IDs en las comparaciones pareadas), no compatibles y sin solape con train [E10 wnc.csv; E10 wnc_pares.csv].
- **MBBMD v2 (español), solo evaluación.**
  - Universo: train + test, 1.760 oraciones. El subconjunto de control queda fuera (D10).
  - Las marcas principales (lenguaje cargado y adjetivos subjetivos: 49 marcas en 41 oraciones) se mapean a unidades léxicas (D29).
  - Es un **proxy**: marca palabras con carga, pero no trae la oración corregida.
- **XL-Sum (español), noticias de BBC Mundo.**
  - Preparación: limpieza, segmentación SaT y selección de 127.125 oraciones candidatas de test (D16, D17) [T1].
  - Muestra integrada (D12b): 25 oraciones por estrato según la ruta de B1 (OBJ y SUBJ), sorteadas con semilla, con pesos N_h/n_h. Las poblaciones son N_OBJ 106.002 y N_SUBJ 21.123 [E09-muestra-xlsum congelacion_muestra.json]. Como máximo hay una oración por artículo y por grupo de noticia.
  - Referencias: una referencia *silver* por oración (§5.3).
- **Longitud de los textos** (palabras separadas por espacios; solo splits que no son de test) [celda 1.4b]:
  - F1b: en los cinco idiomas, las longitudes de OBJ y SUBJ se solapan casi por completo, así que la longitud no separa las clases; entre idiomas sí cambia (mediana en train: 15–16 palabras en búlgaro y alemán, 26 en árabe).
  - F1c: las oraciones de MBBMD (español) son algo más largas que las de WNC (inglés), con el que se entrena A: mediana de 30 frente a 24 palabras; el 95 % tiene como mucho 60 y 53.
  - F1d: los artículos de XL-Sum son largos (mediana de 771 palabras; el 95 % por debajo de 1.910), con un pico de artículos muy cortos (menos de 200 palabras); por eso se segmentan en oraciones antes de B1 (D16, D17).
- **Aislamiento del test:** de los conjuntos de test solo se inspeccionaron recuentos. Todas las reglas se fijaron con train y dev (§3.4 del plan).

---

## 4. Método

> **F2** (flujo del sistema): `artifacts/figures/E10/F2_flujo.png`
> **T2** (modelos y configuración): `artifacts/figures/E10/T2_modelos.md`

**Unidades y reconstrucción (D11).** Todo el proyecto usa una sola definición de unidad léxica, con offsets sobre el texto original. Los sistemas que solo borran (A y B) producen una máscara K/D, una acción por unidad, y la salida se reconstruye con la regla R1: cada unidad conservada lleva el espacio que la precedía en X. Así Y es siempre una subsecuencia de X. Si borrar un signo dejara pegadas dos palabras, la salida cuenta como fallo (D25).

**B1, detección.**
- **Modelo:** mDeBERTa-v3-base para clasificación de secuencias, ajuste completo durante 8 épocas; la mejor por macro-F1 de dev fue la 3.ª (D12h).
- **Umbral:** se fija en dev (D12e). El óptimo de dev fue 0,50, sin ganancia en dev_test.
- **Resultados en desarrollo:** macro-F1 0,748 en dev y 0,717 en dev_test [E05-b1-55502714e5ae resumen.json → umbral].
- **Precisión numérica:** la inferencia final se hace en fp32, porque en bf16 los scores dependían del tamaño del lote (hallazgo de E05).
- **Baselines (D07):** clase mayoritaria y TF-IDF de caracteres + regresión logística, entrenados solo con train.

**A, etiquetador K/D.**
- **Modelo:** mDeBERTa-v3-base para clasificación de tokens, con la etiqueta en el primer subtoken de cada unidad y 5 épocas.
- **Desbalance:** se maneja con un umbral τ sobre P(DELETE), sin ponderar la pérdida (D18). τ = 0,59 se eligió en dev (edit-F1 de dev 0,663) [E06-a-84c08f9fba0c resumen.json → tau].
- **Idioma:** A se entrenó solo en inglés y se aplica también al español.

**B, LLM con decodificación restringida a borrar.**
- **Modelo:** Qwen2.5-7B-Instruct (revisión fijada, bf16, greedy, lote 1).
- **Prompt:** recibe la oración dividida en unidades numeradas.
- **Restricción:** un `LogitsProcessor` impone una plantilla de pasos. En cada paso de acción solo se permiten los tokens « K» y « D»; los demás tokens de la plantilla son forzados; tras N acciones solo se permite el fin de secuencia. La máscara se reconstruye en Python con R1, así que la salida no puede añadir, sustituir ni reordenar palabras (D02, D11).
- **Prueba de concepto (E04)**, antes de cualquier evaluación [MASTER_PLAN §9, E04]:
  - 170 generaciones con estructura válida al 100 % y 0 fallos de reconstrucción;
  - la misma pasada repetida da salidas idénticas;
  - el formato F1, sin índice, fue 3,4 veces más rápido que F2 y más cercano a la referencia humana en dev (D11).
- **Validación estricta:** cada generación se valida token a token frente a la plantilla: logits no finitos, fin prematuro, token ajeno en un paso de acción, token forzado distinto o longitud incorrecta. Cualquier violación da FAILED con su código, sin reparar ni regenerar (D08, D13a).
- **Ejemplos:** k = 8, elegido en dev por SARI (§5.1).

**C, LLM con edición mínima.**
- **Modelo:** el mismo Qwen y las mismas condiciones, pero C escribe la oración libremente, con instrucciones de edición mínima (§2.3).
- **Formato (D13b):** la respuesta empieza forzada en «Rewritten:» y termina en el fin de turno. La oración vacía se marca exactamente con «[EMPTY]»; cualquier otra forma es FAILED.
- **Ejemplos:** k = 16, elegido en dev. Están en inglés (WNC dev), con la instrucción de responder en el idioma de la oración (D19).

**B5, auditoría independiente (D08, CM01).** Aplica a cada salida editada, en orden:
1. Estructura (en A y B, la salida debe ser una subsecuencia).
2. Negación: con un léxico cerrado, un cambio que solo toca una negación es REJECT.
3. NLI de X hacia Y por argmax: implicación es PASS, contradicción REJECT y neutral UNCERTAIN.

BERTScore y pseudo-perplejidad son solo diagnóstico (D24, D27, D28). B5 nunca modifica la salida. Hay dos pistas:
- **`y_raw`:** la salida tal cual; es la pista principal.
- **`y_audited`:** solo las salidas aceptadas.

**Sistema integrado (E09, XL-Sum).** B1 decide una vez la ruta de cada oración, y esa ruta es la misma para A, B y C. En la ruta OBJ se copia la oración; en la ruta SUBJ actúa el rescatador.

---

## 5. Evaluación

### 5.1 Disciplina con el test
- **Todo lo ajustable se eligió en dev:**
  - el umbral de B1 (0,50);
  - τ de A (0,59);
  - k de B y de C. El SARI de dev para B fue 36,2, 42,9 y 41,8 con k = 4, 8 y 16; para C, 46,1, 47,9 y 48,3 [E07 congelacion.json]. Los empates iban al menor k.
- **Una sola pasada de test (E09).** El protocolo de métricas (E03) y la guía de referencias (CM02) se congelaron antes de sortear la muestra de test. Los resultados de test no se usaron para ajustar nada.

### 5.2 Métricas
- **B1:** macro-F1 con el evaluador oficial de CheckThat!, que promedia las clases presentes en gold o predicción. También P/R/F1 por clase.
- **Rescate frente a la referencia** (D12c, D12i, D12k):
  - **SARI:** EASSE con commit fijado; promedia ADD (F1), KEEP (F1) y DELETE (precisión).
  - **edit-F1:** F1 entre las unidades intervenidas por el sistema y por la referencia.
  - **EM y Token-F1.**
  - Todo sobre unidades normalizadas.
- **MBBMD (D29, proxy):**
  - cobertura de marcas: unidades marcadas que el sistema interviene;
  - precisión proxy;
  - intervención fuera de marcas: % de unidades no marcadas que el sistema toca;
  - % de oraciones intervenidas.
- **Transferencia de B1 a MBBMD (D12f):** P/R/F1 de detectar oraciones con alguna marca del objetivo.
- **Estados y tasas (D13a):** INTACT, EDITED, EMPTY y FAILED sobre todas las entradas.
- **Comparaciones pareadas** solo sobre los IDs con salida en ambos sistemas (D13c).

### 5.3 Referencias *silver* de XL-Sum (CM02)

No había referencias en español para noticias. Para cada una de las 50 oraciones de la muestra se construyó una referencia así [E09 metricas_xlsum.json → cm02]:
1. **Decisión humana a ciegas.** El investigador respondió T1 (¿hay hechos?) y T2 (¿hay valoración del autor?) antes de ver cualquier propuesta.
2. **Propuestas de un LLM.**
   - Un subagente de Claude, nunca el Qwen de B/C, propuso marcas de palabras valorativas y una versión libre, con prompt congelado y hash.
   - Lo hizo sin conocer T1/T2. Su coincidencia en T2 con el investigador fue del 55,8 %.
3. **Validación una por una**, con sí o no.
   - De 8 marcas propuestas, el investigador aceptó 7 y rechazó 1; además añadió 28 propias.
   - Juzgó si la oración solo borrando era válida (T4): 13 sí y 7 no.
   - Cuando T4 fue no, eligió o corrigió una versión con reemplazo: 5 de la segunda ronda del agente y 2 escritas por él.
4. **Control de anclaje.** En 10 filas, el investigador marcó a ciegas antes de ver propuestas.
   - El F1 de unidades marcadas entre ese control y la referencia final fue 0,73; entre el control y la propuesta del agente, 0,211.
   - El % de unidades borradas fue 10,7 en el control y 10,4 en la final.
   - Lectura: las referencias finales siguen el juicio del investigador más que la propuesta del LLM.
5. **Casos resultantes:**
   - 23 sin intervención;
   - 13 en las que borrar basta;
   - 7 que requieren sustitución;
   - 7 vacías, sin contenido factual que rescatar.

   El validador terminó con 44 OK, 6 AVISO y 0 ERROR [E09 metricas_xlsum.json; VERIFICAR la lectura de los AVISO].

Etiqueta honesta: `hybrid_llm_validated`, referencias *silver* validadas, nunca «escritas a mano».

### 5.4 Intervalos de confianza (D12d)
- **Método:** bootstrap percentil al 95 %, con 10.000 réplicas y semilla 38. Es pareado: A, B y C usan los mismos remuestreos.
- **Unidad de remuestreo:**
  - ejemplo, en WNC;
  - artículo (`dep_cluster_id`), en MBBMD;
  - oración, en CheckThat!, porque no hay ID de artículo;
  - grupo de noticia dentro de cada estrato, en XL-Sum.
- **Griego:** las 2 oraciones «Uncertain» se mantienen en todas las réplicas (§6.1).

---

## 6. Resultados

> **T3** (resumen por sistema): `artifacts/figures/E10/T3_resumen.md`
> **T4** (diferencias pareadas): `artifacts/figures/E10/T4_pares.md`

### 6.1 B1: detección de subjetividad

> **F3** (B1 por archivo frente a los baselines y la tabla oficial): `artifacts/figures/E10/F3_b1_checkthat.png`

- **Test multilingüe:** macro-F1 0,699 [0,678; 0,721], frente a 0,510 [0,488; 0,532] de TF-IDF. La diferencia es 0,190 [0,160; 0,219] [E10 checkthat.csv].
- **Frente a TF-IDF:** B1 lo supera en los 9 archivos. En ucraniano, la diferencia es 0,079 [−0,001; 0,157]: el IC roza el 0 [E10 checkthat.csv].
- **Idiomas no vistos en el entrenamiento:**
  - polaco 0,623 [0,570; 0,676];
  - rumano 0,753 [0,687; 0,815];
  - ucraniano 0,584 [0,525; 0,642];
  - griego 0,516 [0,475; 0,554] [E10 checkthat.csv].
- **Griego y las 2 «Uncertain».**
  - El gold tiene 2 oraciones «Uncertain», así que el macro-F1 oficial promedia 3 clases. B1 nunca predice esa clase, por lo que su F1 en ella es 0.
  - La tabla oficial está en la misma base: el baseline oficial reproducido da 0,4159 sobre 3 clases [celda 5.3a; MASTER_PLAN §9, E10].
  - Sin «Uncertain», B1 tendría 0,780 [0,717; 0,837].
  - El IC exige mantener esas 2 oraciones en todas las réplicas. Si no, las réplicas sin ellas pasan a 2 clases y el IC mezcla dos escalas: daba [0,474; 0,806] en lugar de [0,475; 0,554] [MASTER_PLAN §9, E10].
- **Frente a la tabla oficial de CheckThat! 2025** (mismo test y mismo evaluador; D32) [E10 checkthat_literatura.csv]:
  - supera al baseline oficial en 8 de 9 archivos, todos menos el ucraniano (0,5838 frente a 0,6296);
  - queda por encima de la mediana de los equipos en 8 de 9;
  - su posición hipotética sería 1.ª de 14 en griego, 2.ª de 13 en árabe y 7.ª de 14 en el multilingüe.

  Es hipotética porque B1 no participó y los equipos pudieron usar otros datos, traducción o LLM.
- **Transferencia al español (MBBMD, D12f)** [E10 b1_mbbmd.csv]:
  - frente a las marcas principales: F1 0,128 [0,076; 0,173], con precisión 0,073 [0,043; 0,102] y recall 0,512 [0,333; 0,674];
  - frente al objetivo complementario: F1 0,332 [0,231; 0,404].

  B1 marca como subjetivas muchas oraciones que MBBMD no anota: las dos tareas no definen lo mismo (§7.4).

### 6.2 Rescate en WNC (inglés)

> **F4** (SARI y edit-F1 por sistema): `artifacts/figures/E10/F4_wnc.png`

- **Todos los pares (n = 1.000)** [E10 wnc.csv]:

  | Sistema | SARI | edit-F1 |
  |---|---|---|
  | identidad | 31,8 [31,8; 31,9] | 0,000 |
  | A | 67,1 [65,4; 68,8] | 0,640 [0,610; 0,670] |
  | B | 42,5 [40,9; 44,3] | 0,089 [0,069; 0,110] |
  | C | 47,5 [45,9; 49,1] | 0,317 [0,289; 0,345] |

- **Diferencias pareadas de SARI:** todas claras [E10 wnc_pares.csv; T4]:
  - A − B: +24,6 [22,3; 26,8];
  - A − C: +19,6 [17,7; 21,5];
  - B − C: −4,9 [−7,1; −2,8].
- **Pares compatibles con borrado:** A llega a 92,8 [89,4; 95,5], frente a C 55,2 [52,7; 57,8] y B 48,7 [44,0; 53,6].
- **Pares no compatibles**, donde la referencia sustituye palabras: A 47,4 [45,6; 49,2], B 39,1 [37,5; 41,1] y C 39,4 [37,9; 41,0] [E10 wnc.csv].
- **Tasa de edición:**
  - A edita el 81,0 % [78,5; 83,4] de las oraciones;
  - B, el 24,4 % [21,7; 27,1];
  - C, el 72,6 % [69,9; 75,3] [E10 wnc_tasas.csv].
- **Pista `y_audited`:** casi no cambia el SARI (A 67,1; B 43,1; C 47,4) [E10 wnc.csv].

### 6.3 Español: MBBMD y XL-Sum integrado

> **F5** (MBBMD, proxy D29, y XL-Sum por estrato): `artifacts/figures/E10/F5_espanol.png`

- **MBBMD, train + test (proxy)** [E10 mbbmd.csv]:
  - Cobertura de marcas: A 0,264 [0,148; 0,404], C 0,170 [0,054; 0,308], B 0,019 [0,000; 0,056].
  - Edición fuera de marcas: C 4,68 % [3,90; 5,56] de las unidades no marcadas; A 1,31 % [1,19; 1,42]; B 1,31 % [0,87; 1,80].
  - Diferencias claras [E10 mbbmd_pares.csv]:
    - en cobertura, A − B 0,245 [0,107; 0,400] y B − C −0,151 [−0,303; −0,021];
    - fuera de marcas, A − C −3,38 [−4,30; −2,58] y B − C −3,37 [−4,26; −2,46].
  - A − C en cobertura no es concluyente: 0,094 [−0,054; 0,263].
- **XL-Sum, estrato SUBJ (n = 25)** [E10 xlsum.csv; E10 xlsum_pares.csv]:
  - SARI: A 56,8 [44,5; 65,7], C 44,8 [31,8; 58,7], B 43,6 [33,6; 55,5]; identidad 25,3 [20,8; 28,7].
  - Ninguna diferencia es concluyente. Por ejemplo, A − B da +13,1 [−2,1; 26,0].
- **XL-Sum, estrato OBJ:** todos copian la oración y coinciden (SARI 32,5 [31,9; 33,0]).
- **D30, cómo agregar SARI y edit-F1 en el total.** Las cifras principales son por estrato. En el total ponderado (pesos N_h/n_h) solo se reportan medias como EM y Token-F1, más las tasas. El SARI y el edit-F1 totales se dan con dos agregaciones [E10 xlsum.csv]:
  - **Estimador combinado** (estadísticas suficientes ponderadas): A 61,7 [51,1; 67,5], B 50,2 [41,0; 61,3], C 50,2 [39,1; 62,5].
  - **Media de los estratos con W_h = N_h/N** (W_OBJ = 0,834): A 36,5 [34,4; 38,1], B 34,4 [32,6; 36,4], C 34,6 [32,4; 36,9].
  - **Por qué el combinado supera a ambos estratos** (61,7 > 56,8 y > 32,5 en A):
    - SARI mide DELETE por precisión, y las copias de OBJ no borran nada. Así, el DELETE combinado es esencialmente el de SUBJ.
    - En cambio, el KEEP combinado lo dominan las copias de OBJ, que conservan casi todo y pesan el 83 %.
    - El total hereda lo mejor de cada estrato. No es un error, pero tampoco describe ningún estrato; por eso D30 reporta ambas cifras.
  - **Edit-F1:** el combinado queda por debajo de SUBJ. Las oraciones OBJ que necesitaban intervención y se copiaron cuentan como omisiones.

### 6.4 Auditoría B5

> **F6** (salidas editadas aceptadas, inciertas y rechazadas): `artifacts/figures/E10/F6_b5.png`

- **Tasas de rechazo:** B5 rechaza o deja inciertas menos del 6 % de las ediciones [E09 metricas_test.json → b5; E09 metricas_xlsum.json → b5].
  - En WNC: A 15 de 810, B 14 de 244 y C 9 de 726.
  - B es el más afectado en proporción: 5,7 % en WNC y en MBBMD.
- **Rechazos por cambiar solo una negación:**
  - En WNC, 5 de los 12 rechazos de B.
  - En MBBMD, 12 de los 13 de A, 5 de los 12 de B y 4 de los 4 de C [E09 metricas_test.json → b5, `neg_sola`].
  - El caso típico es borrar un «no» o un «nunca» que tenía carga en la oración original, lo que invierte el sentido. Es justo el riesgo del ejemplo de §1.1.
- **Consecuencia:** como B5 acepta casi todo, `y_raw` e `y_audited` casi coinciden (§6.2).

### 6.5 Costo

> **T5** (costo de cómputo): `artifacts/figures/E10/T5_costes.md`

- **Total:** el cómputo pesado del proyecto suma 4,39 h de GPU (RTX PRO 4000 Blackwell), unos 2,50 USD a 0,57 USD/h [E10 costes.csv]. No incluye el tiempo de servidor encendido sin cómputo.
- **Por oración en test:** A < 0,01 s, B ≈ 1,1 s y C ≈ 1,4 s [celda 5.5a; VERIFICAR la fuente de las latencias por oración].

---

## 7. Análisis de errores

> **T6** (un ejemplo real por categoría; contiene textos de test, así que va en el notebook, celda 5.7g, y no en un archivo)
> **F7** (D26, posición de los borrados): `artifacts/figures/E10/F7_d26.png`

Los ejemplos se sortearon con semilla dentro de reglas fijas; no se eligieron a mano [celda 5.4a]. Las categorías tienen 8, 8, 3, 41, 40 y 16 casos [E10 errores_ejemplos.csv].

### 7.1 Desfase +1 de B (D26)
- **El hallazgo:** en las salidas editadas compatibles de WNC test, solo el 19,9 % [13,7; 27,8] de los borrados de B coincide con la palabra que borra la referencia. El 22,0 % [15,2; 30,6] cae en la palabra **siguiente** y el 57,0 % [44,9; 67,1] en otra parte.
- **Comparación:** A acierta la misma unidad en el 92,3 % [89,9; 94,7] de sus borrados [E10 d26.csv].
- **Origen:** el desfase se detectó en dev (E07: 38 de 114 borrados en la unidad siguiente) y se declaró como limitación medida antes del test (D26).
- **Ejemplo:** en «nighy is well known for…», la referencia borra «well» y B borra «known» [celda 5.4a].
- **Hipótesis:** desfase de un paso entre la unidad numerada y la acción en la plantilla del prompt [VERIFICAR: no se diagnosticó la causa].

### 7.2 Cambios solo de mayúsculas e inserciones de C (D19)
- **Cuánto pasa:** C cambia a veces solo mayúsculas o inserta palabras. En MBBMD, 143 oraciones editadas por C solo cambian mayúsculas (423 unidades) y C inserta 1.286 unidades nuevas. En WNC son 4 oraciones (34 unidades) y 351 unidades insertadas [E10 d19.csv].
- **Tratamiento:** se cuentan aparte para no confundirlos con neutralización. Explican parte de su intervención fuera de marcas en MBBMD.

### 7.3 El ADD de A no es 0 (D12k)
- **La aparente contradicción:** A y B solo borran, pero su componente ADD de SARI no es 0: A 29,92 en WNC y 6,18 en XL-Sum SUBJ [E10 d12k_add.csv].
- **La explicación:** al borrar una palabra, sus vecinas quedan juntas y forman n-gramas que no estaban en X. SARI los cuenta como añadidos correctos si la referencia borra lo mismo.
- **Consecuencia:** no hay inserción real. Las salidas de A y B son subsecuencias de X por construcción.

### 7.4 B1 en español: enrutamiento y transferencia
- **Fallos de enrutamiento.** El 32 % [16; 52] de las oraciones que B1 manda a OBJ necesitaba intervención según la referencia: 8 de 25, de ellas 7 en las que borrar basta y 1 que requiere sustitución [E10 xlsum_tasas.csv; E09 metricas_xlsum.json → enrutamiento].
  - En el total ponderado, el 39,3 % [24,6; 55,3] de las candidatas requiere intervención.
  - Ningún rescatador recupera esas pérdidas, porque la copia OBJ no se edita.
  - Ejemplo: «La tradicional danza…», donde la referencia quita «tradicional» [celda 5.4a].
- **Transferencia débil a MBBMD (proxy D29):** F1 de 0,128 frente a las marcas principales (§6.1), con precisión muy baja (0,073).
  - B1 detecta subjetividad en el sentido de CheckThat!, que es más amplio que las marcas de sesgo de MBBMD.
  - Las marcas de MBBMD no son exhaustivas.
- **En el estrato SUBJ,** la referencia interviene en el 76 % [60; 92] de las oraciones y los sistemas editan entre el 32 % y el 48 % [E10 xlsum_tasas.csv].

### 7.5 Otras categorías
- **A en español:** A borra adjetivos o adverbios valorativos («perfecta», «indignantes») con resultados a veces agramaticales [T6; celda 5.4a].
- **C sin necesidad:** C edita en 3 de las 6 oraciones SUBJ sin intervención de la referencia [E10 errores_ejemplos.csv; E09 metricas_xlsum.json → enrutamiento].
- **A fuera de marcas en MBBMD:** en 16 oraciones con marcas, A edita sin tocar ninguna unidad marcada.

---

## 8. Limitaciones

- **Evaluación en español pequeña y *silver*:**
  - XL-Sum tiene 25 oraciones por estrato, así que los IC son amplios.
  - Las referencias las propuso un LLM y el investigador las validó (CM02). Pueden favorecer el estilo de un LLM, sobre todo frente a C, aunque el control de anclaje sugiere poca dependencia de las propuestas (§5.3).
- **MBBMD es un proxy (D29):** cubrir una marca no prueba un rescate correcto, y las marcas no son exhaustivas.
- **Transferencia (R06):** A se entrenó solo con inglés, y B y C usan ejemplos en inglés. Todos se aplican a prensa en español.
- **Comparaciones entre estrategias completas (R09):** A y B difieren en modelo y supervisión; B y C también en la representación de la salida. Ninguna diferencia se atribuye solo a la restricción.
- **Enrutamiento:**
  - los errores de B1 se propagan;
  - no hay filtro de modalidad, así que lo irrealis o la valoración residual pasan como OBJ (R10).
- **B5 no es juez de verdad (§2.4):**
  - el NLI de X hacia Y detecta contradicción o información añadida, pero no omisiones;
  - la negación se detecta con un léxico cerrado;
  - la fluidez (PPPL) y la similitud (BERTScore) son solo diagnóstico.
- **Alcance (§1.1):** no se mide neutralidad, veracidad, verificabilidad ni modalidad. Que una oración sea OBJ no la convierte en un hecho, y que B5 la acepte no la vuelve neutral.
- **Estadística:**
  - los IC no se corrigen por comparaciones múltiples;
  - en CheckThat! el remuestreo es por oración y puede subestimar la varianza si las oraciones de un mismo artículo están correlacionadas.
- **Literatura:** la posición frente a los equipos de CheckThat! es hipotética.
- **Reproducibilidad:** cada modelo se entrenó una vez, con semilla 38, y no se reentrenó todo (D31). La GPU no es determinista bit a bit (§10).
- **Unidad de análisis:** se trabaja con oraciones aisladas, sin contexto de noticia ni correferencia.

---

## 9. Conclusiones

- **B1:** detecta subjetividad con solidez en el benchmark nativo (0,699 en el multilingüe; por encima del baseline oficial en 8 de 9 archivos). Transfiere mal a las marcas de sesgo de MBBMD, y como filtro deja pasar oraciones que necesitaban corrección: el 32 % de las que envía a OBJ.
- **A frente a B:** el etiquetador supervisado A es claramente superior en inglés y cubre más marcas en español. El LLM restringido a borrar (B) edita poco y desplaza sus borrados una palabra (D26).
- **B frente a C:** con el mismo LLM, la edición libre (C) mejora la eficacia sobre el borrado estricto (WNC; cobertura de MBBMD), pero toca mucho más texto fuera de las marcas y añade palabras.
- **A frente a C:**
  - En inglés, A gana incluso donde la referencia sustituye palabras.
  - En español, C edita más fuera de las marcas; no hay diferencias concluyentes en cobertura ni en el SARI de XL-Sum.
- **Respuesta a la pregunta principal:**
  - A logra la mejor eficacia con el menor costo y poca edición fuera de lugar.
  - B es el más conservador.
  - C gana alcance a costa de intervenir más.
  - En español, las ventajas no son estadísticamente concluyentes con la muestra disponible.

**Trabajo futuro**, que retoma lo recortado (§1.2):
- un filtro de modalidad realis/irrealis (B4) con un benchmark en español;
- comparar translate-train y translate-test con zero-shot;
- una cascada híbrida: borrar por defecto y sustituir solo bajo auditoría;
- contexto de párrafo para B1 y para el rescate;
- una evaluación humana ciega de las salidas y un test en español más grande, incluidas noticias colombianas;
- varias semillas o un reentrenamiento completo (D31);
- XLM-R y BABE.

---

## 10. Reproducibilidad

- **Código y artefactos:**
  - el notebook único se ejecutó por etapas (E01–E10), cada una con kernel limpio y orden documentado (D36);
  - las salidas guardadas son las de esas ejecuciones oficiales, sin errores;
  - README, requirements y el registro completo están en `MASTER_PLAN.md` §9.
- **Evidencia** [notebook, 5.9]:
  - los pesos de B1 y A se recuperan desde Hugging Face con archivos idénticos y scores iguales;
  - E10 recalcula cada cifra del test desde las predicciones congeladas y coincide con E09;
  - tablas y figuras salen idénticas byte a byte en dos ejecuciones.
- **Claves y manifiestos:**
  - cada artefacto se reutiliza solo si su clave (código, datos y configuración) y su sha256 coinciden;
  - el test y las referencias se congelaron antes de usarlos.
- **D34, documentación sin invalidar resultados.**
  - Las claves incluyen una huella del código, y en Python 3.12 esa huella incluye la docstring. Añadir docstrings después habría cambiado todas las claves y obligado a reentrenar.
  - Solución: se congeló la huella original de cada función, indexada por su código canónico (instrucciones con argumentos resueltos, sin docstrings). `code_digest` devuelve la huella original mientras ese código no cambie.
  - Un script verifica que la limpieza solo tocó docstrings y que todas las claves coinciden (`infra/verificar_d34.py`).
- **Datos y pesos:**
  - zip de datos (D35) en Hugging Face, con fuentes, licencias y manifiesto de sha256;
  - pesos de B1 y A en Hugging Face (D22, D32), públicos al entregar.
- **Límites:** la GPU no es determinista bit a bit (la segmentación SaT cambió 1–2 oraciones por split en otra GPU). Por eso los resultados oficiales son los congelados.

---

## Anexo A. Decisiones y hallazgos destacables

**Decisiones clave:**
- **D01–D03:** núcleo B1 → A/B/C → B5 por oración, con B5 independiente: un auditor separado evita usar el clasificador como juez.
- **D07:** baselines de B1 simples y entrenados solo con train; un único transformer.
- **D08 y CM01:** B5 con doble contabilidad. REJECT y UNCERTAIN bloquean `y_audited` sin tocar `y_raw`, para no ocultar errores ni premiar la copia.
- **D10:** el WNC de una palabra, separado en compatible e incompatible con borrado, para medir el techo del borrado.
- **D11 y D25:** una sola tokenización y la reconstrucción R1, que garantizan la subsecuencia en A y B.
- **D12b:** muestra estratificada por la ruta de B1 (25 + 25), porque al azar habría unas 7 SUBJ de 50.
- **D12d:** bootstrap pareado por clúster.
- **D12e, D18 y la selección de k:** todo se fijó en dev.
- **D13b:** formato estricto de C, con marca de vacío y FAILED explícito.
- **D19:** ejemplos en inglés para B y C. Los cambios solo de mayúsculas de C se cuentan aparte.
- **D26:** el desfase de B se declaró antes del test y se midió después.
- **D29:** fórmulas de MBBMD fijadas antes de generar salidas.
- **D30:** dos agregaciones del SARI total.
- **D32:** comparación con la tabla oficial, solo porque el protocolo es comparable.
- **D34:** docstrings sin cambiar claves.
- **CM02:** referencias *silver* con decisión humana a ciegas y control de anclaje.

**Descartado, y por qué:**
- **B4, regla 1A, B0, traducción, flujo D, correferencia, ablación de contexto y análisis de cobertura:** recorte al núcleo medible (D01, D05; §1.2).
- **XLM-R y BABE:** un solo B1 comparable (D07).
- **MarIA-large para la PPPL:** el modelo está deprecado y su repositorio quedó sin pesos; se sustituyó por BETO (D24).
- **Evaluación humana ciega:** D14.
- **Recomputación completa y ejecución única:** D31 y D36.

**Hallazgos inesperados:**
- el desfase +1 de B (D26);
- la dependencia del lote de B1 en bf16, por lo que la inferencia final es en fp32 (E05);
- la necesidad de mantener «Uncertain» en las réplicas del IC del griego;
- que el SARI combinado supere a ambos estratos (D30);
- que la docstring forme parte de la huella del código (D34).

---

## Anexo B. Hoja de cifras (reducir esto a solo lo relvenate comparativamnte hbalando conlos datos de nuetsro proyecti, ser trasnparetne y se ahag no es tan biueno pero importante incluirlo)

**B.1 Cifras de las tablas congeladas.** Generadas automáticamente de `artifacts/metrics/E10-analisis-58d757cae68d/`; contienen todas las del texto que salen de E10.

| ID | Cifra | Valor [IC 95 %] | Fuente |
|---|---|---|---|
| WNC-todos-identidad-sari | WNC test todos, identidad, sari (y_raw) | 31,8 [31,8; 31,9] | E10 wnc.csv |
| WNC-todos-identidad-edit_f1 | WNC test todos, identidad, edit_f1 (y_raw) | 0,000 [0,000; 0,000] | E10 wnc.csv |
| WNC-todos-A-sari | WNC test todos, A, sari (y_raw) | 67,1 [65,4; 68,8] | E10 wnc.csv |
| WNC-todos-A-edit_f1 | WNC test todos, A, edit_f1 (y_raw) | 0,640 [0,610; 0,670] | E10 wnc.csv |
| WNC-todos-B-sari | WNC test todos, B, sari (y_raw) | 42,5 [40,9; 44,3] | E10 wnc.csv |
| WNC-todos-B-edit_f1 | WNC test todos, B, edit_f1 (y_raw) | 0,089 [0,069; 0,110] | E10 wnc.csv |
| WNC-todos-C-sari | WNC test todos, C, sari (y_raw) | 47,5 [45,9; 49,1] | E10 wnc.csv |
| WNC-todos-C-edit_f1 | WNC test todos, C, edit_f1 (y_raw) | 0,317 [0,289; 0,345] | E10 wnc.csv |
| WNC-compatibles-identidad-sari | WNC test compatibles, identidad, sari (y_raw) | 31,9 [31,8; 31,9] | E10 wnc.csv |
| WNC-compatibles-identidad-edit_f1 | WNC test compatibles, identidad, edit_f1 (y_raw) | 0,000 [0,000; 0,000] | E10 wnc.csv |
| WNC-compatibles-A-sari | WNC test compatibles, A, sari (y_raw) | 92,8 [89,4; 95,5] | E10 wnc.csv |
| WNC-compatibles-A-edit_f1 | WNC test compatibles, A, edit_f1 (y_raw) | 0,899 [0,873; 0,924] | E10 wnc.csv |
| WNC-compatibles-B-sari | WNC test compatibles, B, sari (y_raw) | 48,7 [44,0; 53,6] | E10 wnc.csv |
| WNC-compatibles-B-edit_f1 | WNC test compatibles, B, edit_f1 (y_raw) | 0,116 [0,084; 0,151] | E10 wnc.csv |
| WNC-compatibles-C-sari | WNC test compatibles, C, sari (y_raw) | 55,2 [52,7; 57,8] | E10 wnc.csv |
| WNC-compatibles-C-edit_f1 | WNC test compatibles, C, edit_f1 (y_raw) | 0,434 [0,391; 0,479] | E10 wnc.csv |
| WNC-no_compatibles-identidad-sari | WNC test no_compatibles, identidad, sari (y_raw) | 31,8 [31,7; 31,9] | E10 wnc.csv |
| WNC-no_compatibles-identidad-edit_f1 | WNC test no_compatibles, identidad, edit_f1 (y_raw) | 0,000 [0,000; 0,000] | E10 wnc.csv |
| WNC-no_compatibles-A-sari | WNC test no_compatibles, A, sari (y_raw) | 47,4 [45,6; 49,2] | E10 wnc.csv |
| WNC-no_compatibles-A-edit_f1 | WNC test no_compatibles, A, edit_f1 (y_raw) | 0,334 [0,290; 0,378] | E10 wnc.csv |
| WNC-no_compatibles-B-sari | WNC test no_compatibles, B, sari (y_raw) | 39,1 [37,5; 41,1] | E10 wnc.csv |
| WNC-no_compatibles-B-edit_f1 | WNC test no_compatibles, B, edit_f1 (y_raw) | 0,062 [0,038; 0,086] | E10 wnc.csv |
| WNC-no_compatibles-C-sari | WNC test no_compatibles, C, sari (y_raw) | 39,4 [37,9; 41,0] | E10 wnc.csv |
| WNC-no_compatibles-C-edit_f1 | WNC test no_compatibles, C, edit_f1 (y_raw) | 0,176 [0,144; 0,209] | E10 wnc.csv |
| WNC-aud-A | WNC test, A, SARI (y_audited) | 67,1 [65,4; 68,8] | E10 wnc.csv |
| WNC-aud-B | WNC test, B, SARI (y_audited) | 43,1 [41,4; 45,0] | E10 wnc.csv |
| WNC-aud-C | WNC test, C, SARI (y_audited) | 47,4 [45,9; 49,0] | E10 wnc.csv |
| WNC-em-A | WNC test, A, EM | 0,439 [0,408; 0,471] | E10 wnc.csv |
| WNC-em-B | WNC test, B, EM | 0,029 [0,019; 0,040] | E10 wnc.csv |
| WNC-em-C | WNC test, C, EM | 0,170 [0,147; 0,194] | E10 wnc.csv |
| WNC-par-todos-A−B-sari | WNC todos, A−B, sari (n = 999) | 24,6 [22,3; 26,8] | E10 wnc_pares.csv |
| WNC-par-todos-A−B-edit_f1 | WNC todos, A−B, edit_f1 (n = 999) | 0,551 [0,517; 0,584] | E10 wnc_pares.csv |
| WNC-par-todos-A−C-sari | WNC todos, A−C, sari (n = 999) | 19,6 [17,7; 21,5] | E10 wnc_pares.csv |
| WNC-par-todos-A−C-edit_f1 | WNC todos, A−C, edit_f1 (n = 999) | 0,322 [0,288; 0,355] | E10 wnc_pares.csv |
| WNC-par-todos-B−C-sari | WNC todos, B−C, sari (n = 1000) | -4,9 [-7,1; -2,8] | E10 wnc_pares.csv |
| WNC-par-todos-B−C-edit_f1 | WNC todos, B−C, edit_f1 (n = 1000) | -0,228 [-0,261; -0,194] | E10 wnc_pares.csv |
| WNC-par-compatibles-A−B-sari | WNC compatibles, A−B, sari (n = 503) | 44,1 [38,5; 49,7] | E10 wnc_pares.csv |
| WNC-par-compatibles-A−B-edit_f1 | WNC compatibles, A−B, edit_f1 (n = 503) | 0,783 [0,742; 0,823] | E10 wnc_pares.csv |
| WNC-par-compatibles-A−C-sari | WNC compatibles, A−C, sari (n = 503) | 37,6 [33,4; 41,2] | E10 wnc_pares.csv |
| WNC-par-compatibles-A−C-edit_f1 | WNC compatibles, A−C, edit_f1 (n = 503) | 0,465 [0,420; 0,510] | E10 wnc_pares.csv |
| WNC-par-compatibles-B−C-sari | WNC compatibles, B−C, sari (n = 503) | -6,5 [-11,8; -1,3] | E10 wnc_pares.csv |
| WNC-par-compatibles-B−C-edit_f1 | WNC compatibles, B−C, edit_f1 (n = 503) | -0,318 [-0,371; -0,264] | E10 wnc_pares.csv |
| WNC-tasa-A-prop_INTACT | WNC test, A, prop_INTACT (%) | 18,9 [16,5; 21,4] | E10 wnc_tasas.csv |
| WNC-tasa-A-prop_EDITED | WNC test, A, prop_EDITED (%) | 81,0 [78,5; 83,4] | E10 wnc_tasas.csv |
| WNC-tasa-A-prop_EMPTY | WNC test, A, prop_EMPTY (%) | 0,0 [0,0; 0,0] | E10 wnc_tasas.csv |
| WNC-tasa-A-prop_FAILED | WNC test, A, prop_FAILED (%) | 0,1 [0,0; 0,3] | E10 wnc_tasas.csv |
| WNC-tasa-A-prop_REJECT | WNC test, A, prop_REJECT (%) | 0,4 [0,1; 0,8] | E10 wnc_tasas.csv |
| WNC-tasa-A-prop_UNCERTAIN | WNC test, A, prop_UNCERTAIN (%) | 1,1 [0,5; 1,8] | E10 wnc_tasas.csv |
| WNC-tasa-A-prop_cobertura_y_audited | WNC test, A, prop_cobertura_y_audited (%) | 98,4 [97,6; 99,1] | E10 wnc_tasas.csv |
| WNC-tasa-B-prop_INTACT | WNC test, B, prop_INTACT (%) | 75,3 [72,6; 78,0] | E10 wnc_tasas.csv |
| WNC-tasa-B-prop_EDITED | WNC test, B, prop_EDITED (%) | 24,4 [21,7; 27,1] | E10 wnc_tasas.csv |
| WNC-tasa-B-prop_EMPTY | WNC test, B, prop_EMPTY (%) | 0,3 [0,0; 0,7] | E10 wnc_tasas.csv |
| WNC-tasa-B-prop_FAILED | WNC test, B, prop_FAILED (%) | 0,0 [0,0; 0,0] | E10 wnc_tasas.csv |
| WNC-tasa-B-prop_REJECT | WNC test, B, prop_REJECT (%) | 1,2 [0,6; 1,9] | E10 wnc_tasas.csv |
| WNC-tasa-B-prop_UNCERTAIN | WNC test, B, prop_UNCERTAIN (%) | 0,2 [0,0; 0,5] | E10 wnc_tasas.csv |
| WNC-tasa-B-prop_cobertura_y_audited | WNC test, B, prop_cobertura_y_audited (%) | 98,6 [97,8; 99,3] | E10 wnc_tasas.csv |
| WNC-tasa-C-prop_INTACT | WNC test, C, prop_INTACT (%) | 27,4 [24,7; 30,1] | E10 wnc_tasas.csv |
| WNC-tasa-C-prop_EDITED | WNC test, C, prop_EDITED (%) | 72,6 [69,9; 75,3] | E10 wnc_tasas.csv |
| WNC-tasa-C-prop_EMPTY | WNC test, C, prop_EMPTY (%) | 0,0 [0,0; 0,0] | E10 wnc_tasas.csv |
| WNC-tasa-C-prop_FAILED | WNC test, C, prop_FAILED (%) | 0,0 [0,0; 0,0] | E10 wnc_tasas.csv |
| WNC-tasa-C-prop_REJECT | WNC test, C, prop_REJECT (%) | 0,3 [0,0; 0,7] | E10 wnc_tasas.csv |
| WNC-tasa-C-prop_UNCERTAIN | WNC test, C, prop_UNCERTAIN (%) | 0,6 [0,2; 1,1] | E10 wnc_tasas.csv |
| WNC-tasa-C-prop_cobertura_y_audited | WNC test, C, prop_cobertura_y_audited (%) | 99,1 [98,5; 99,6] | E10 wnc_tasas.csv |
| MB-A-cobertura_marcas | MBBMD train+test, A, cobertura_marcas | 0,264 [0,148; 0,404] | E10 mbbmd.csv |
| MB-A-precision_proxy | MBBMD train+test, A, precision_proxy | 0,019 [0,009; 0,030] | E10 mbbmd.csv |
| MB-A-fuera_de_marcas_pct_unidades | MBBMD train+test, A, fuera_de_marcas_pct_unidades | 1,31 [1,19; 1,42] | E10 mbbmd.csv |
| MB-A-pct_intervenidas | MBBMD train+test, A, pct_intervenidas | 42,8 [40,2; 45,6] | E10 mbbmd.csv |
| MB-B-cobertura_marcas | MBBMD train+test, B, cobertura_marcas | 0,019 [0,000; 0,056] | E10 mbbmd.csv |
| MB-B-precision_proxy | MBBMD train+test, B, precision_proxy | 0,001 [0,000; 0,005] | E10 mbbmd.csv |
| MB-B-fuera_de_marcas_pct_unidades | MBBMD train+test, B, fuera_de_marcas_pct_unidades | 1,31 [0,87; 1,80] | E10 mbbmd.csv |
| MB-B-pct_intervenidas | MBBMD train+test, B, pct_intervenidas | 12,8 [10,8; 14,9] | E10 mbbmd.csv |
| MB-C-cobertura_marcas | MBBMD train+test, C, cobertura_marcas | 0,170 [0,054; 0,308] | E10 mbbmd.csv |
| MB-C-precision_proxy | MBBMD train+test, C, precision_proxy | 0,003 [0,001; 0,006] | E10 mbbmd.csv |
| MB-C-fuera_de_marcas_pct_unidades | MBBMD train+test, C, fuera_de_marcas_pct_unidades | 4,68 [3,90; 5,56] | E10 mbbmd.csv |
| MB-C-pct_intervenidas | MBBMD train+test, C, pct_intervenidas | 50,1 [47,0; 53,3] | E10 mbbmd.csv |
| MB-par-A−B-cobertura_marcas | MBBMD train+test, A−B, cobertura_marcas | 0,245 [0,107; 0,400] | E10 mbbmd_pares.csv |
| MB-par-A−B-fuera_de_marcas_pct_unidades | MBBMD train+test, A−B, fuera_de_marcas_pct_unidades | -0,01 [-0,53; 0,45] | E10 mbbmd_pares.csv |
| MB-par-A−C-cobertura_marcas | MBBMD train+test, A−C, cobertura_marcas | 0,094 [-0,054; 0,263] | E10 mbbmd_pares.csv |
| MB-par-A−C-fuera_de_marcas_pct_unidades | MBBMD train+test, A−C, fuera_de_marcas_pct_unidades | -3,38 [-4,30; -2,58] | E10 mbbmd_pares.csv |
| MB-par-B−C-cobertura_marcas | MBBMD train+test, B−C, cobertura_marcas | -0,151 [-0,303; -0,021] | E10 mbbmd_pares.csv |
| MB-par-B−C-fuera_de_marcas_pct_unidades | MBBMD train+test, B−C, fuera_de_marcas_pct_unidades | -3,37 [-4,26; -2,46] | E10 mbbmd_pares.csv |
| XS-SUBJ-identidad-sari | XL-Sum SUBJ, identidad, sari | 25,3 [20,8; 28,7] | E10 xlsum.csv |
| XS-SUBJ-identidad-edit_f1 | XL-Sum SUBJ, identidad, edit_f1 | 0,000 [0,000; 0,000] | E10 xlsum.csv |
| XS-SUBJ-A-sari | XL-Sum SUBJ, A, sari | 56,8 [44,5; 65,7] | E10 xlsum.csv |
| XS-SUBJ-A-edit_f1 | XL-Sum SUBJ, A, edit_f1 | 0,092 [0,032; 0,188] | E10 xlsum.csv |
| XS-SUBJ-B-sari | XL-Sum SUBJ, B, sari | 43,6 [33,6; 55,5] | E10 xlsum.csv |
| XS-SUBJ-B-edit_f1 | XL-Sum SUBJ, B, edit_f1 | 0,056 [0,016; 0,117] | E10 xlsum.csv |
| XS-SUBJ-C-sari | XL-Sum SUBJ, C, sari | 44,8 [31,8; 58,7] | E10 xlsum.csv |
| XS-SUBJ-C-edit_f1 | XL-Sum SUBJ, C, edit_f1 | 0,144 [0,047; 0,280] | E10 xlsum.csv |
| XS-OBJ-identidad-sari | XL-Sum OBJ, identidad, sari | 32,5 [31,9; 33,0] | E10 xlsum.csv |
| XS-OBJ-identidad-edit_f1 | XL-Sum OBJ, identidad, edit_f1 | 0,000 [0,000; 0,000] | E10 xlsum.csv |
| XS-OBJ-A-sari | XL-Sum OBJ, A, sari | 32,5 [31,9; 33,0] | E10 xlsum.csv |
| XS-OBJ-A-edit_f1 | XL-Sum OBJ, A, edit_f1 | 0,000 [0,000; 0,000] | E10 xlsum.csv |
| XS-OBJ-B-sari | XL-Sum OBJ, B, sari | 32,5 [31,9; 33,0] | E10 xlsum.csv |
| XS-OBJ-B-edit_f1 | XL-Sum OBJ, B, edit_f1 | 0,000 [0,000; 0,000] | E10 xlsum.csv |
| XS-OBJ-C-sari | XL-Sum OBJ, C, sari | 32,5 [31,9; 33,0] | E10 xlsum.csv |
| XS-OBJ-C-edit_f1 | XL-Sum OBJ, C, edit_f1 | 0,000 [0,000; 0,000] | E10 xlsum.csv |
| XS-total_combinado-identidad-sari | XL-Sum total_combinado, identidad, sari | 31,7 [31,0; 32,3] | E10 xlsum.csv |
| XS-total_combinado-identidad-edit_f1 | XL-Sum total_combinado, identidad, edit_f1 | 0,000 [0,000; 0,000] | E10 xlsum.csv |
| XS-total_combinado-A-sari | XL-Sum total_combinado, A, sari | 61,7 [51,1; 67,5] | E10 xlsum.csv |
| XS-total_combinado-A-edit_f1 | XL-Sum total_combinado, A, edit_f1 | 0,055 [0,020; 0,112] | E10 xlsum.csv |
| XS-total_combinado-B-sari | XL-Sum total_combinado, B, sari | 50,2 [41,0; 61,3] | E10 xlsum.csv |
| XS-total_combinado-B-edit_f1 | XL-Sum total_combinado, B, edit_f1 | 0,034 [0,009; 0,070] | E10 xlsum.csv |
| XS-total_combinado-C-sari | XL-Sum total_combinado, C, sari | 50,2 [39,1; 62,5] | E10 xlsum.csv |
| XS-total_combinado-C-edit_f1 | XL-Sum total_combinado, C, edit_f1 | 0,090 [0,028; 0,179] | E10 xlsum.csv |
| XS-total_media_estratos-identidad-sari | XL-Sum total_media_estratos, identidad, sari | 31,3 [30,4; 32,0] | E10 xlsum.csv |
| XS-total_media_estratos-identidad-edit_f1 | XL-Sum total_media_estratos, identidad, edit_f1 | 0,000 [0,000; 0,000] | E10 xlsum.csv |
| XS-total_media_estratos-A-sari | XL-Sum total_media_estratos, A, sari | 36,5 [34,4; 38,1] | E10 xlsum.csv |
| XS-total_media_estratos-A-edit_f1 | XL-Sum total_media_estratos, A, edit_f1 | 0,015 [0,005; 0,031] | E10 xlsum.csv |
| XS-total_media_estratos-B-sari | XL-Sum total_media_estratos, B, sari | 34,4 [32,6; 36,4] | E10 xlsum.csv |
| XS-total_media_estratos-B-edit_f1 | XL-Sum total_media_estratos, B, edit_f1 | 0,009 [0,003; 0,019] | E10 xlsum.csv |
| XS-total_media_estratos-C-sari | XL-Sum total_media_estratos, C, sari | 34,6 [32,4; 36,9] | E10 xlsum.csv |
| XS-total_media_estratos-C-edit_f1 | XL-Sum total_media_estratos, C, edit_f1 | 0,024 [0,008; 0,047] | E10 xlsum.csv |
| XS-tot-identidad-em | XL-Sum total ponderado, identidad, EM | 0,607 [0,447; 0,754] | E10 xlsum.csv |
| XS-tot-A-em | XL-Sum total ponderado, A, EM | 0,607 [0,447; 0,754] | E10 xlsum.csv |
| XS-tot-B-em | XL-Sum total ponderado, B, EM | 0,594 [0,433; 0,747] | E10 xlsum.csv |
| XS-tot-C-em | XL-Sum total ponderado, C, EM | 0,594 [0,433; 0,740] | E10 xlsum.csv |
| XS-par-A−B-sari | XL-Sum SUBJ, A−B, sari | 13,1 [-2,1; 26,0] | E10 xlsum_pares.csv |
| XS-par-A−B-edit_f1 | XL-Sum SUBJ, A−B, edit_f1 | 0,036 [-0,031; 0,129] | E10 xlsum_pares.csv |
| XS-par-A−C-sari | XL-Sum SUBJ, A−C, sari | 11,9 [-2,1; 26,4] | E10 xlsum_pares.csv |
| XS-par-A−C-edit_f1 | XL-Sum SUBJ, A−C, edit_f1 | -0,052 [-0,131; 0,034] | E10 xlsum_pares.csv |
| XS-par-B−C-sari | XL-Sum SUBJ, B−C, sari | -1,2 [-18,3; 16,4] | E10 xlsum_pares.csv |
| XS-par-B−C-edit_f1 | XL-Sum SUBJ, B−C, edit_f1 | -0,088 [-0,224; 0,025] | E10 xlsum_pares.csv |
| XS-req-SUBJ | XL-Sum, requiere intervención, SUBJ (%) | 76,0 [60,0; 92,0] | E10 xlsum_tasas.csv |
| XS-req-OBJ | XL-Sum, requiere intervención, OBJ (%) | 32,0 [16,0; 52,0] | E10 xlsum_tasas.csv |
| XS-req-total_ponderado | XL-Sum, requiere intervención, total_ponderado (%) | 39,3 [24,6; 55,3] | E10 xlsum_tasas.csv |
| CT-ar-B1 | CheckThat! ar, B1 macro-F1 | 0,643 [0,611; 0,673] | E10 checkthat.csv |
| CT-ar-tfidf | CheckThat! ar, TF-IDF macro-F1 | 0,525 [0,494; 0,557] | E10 checkthat.csv |
| CT-ar-dif | CheckThat! ar, B1 − TF-IDF | 0,118 [0,076; 0,159] | E10 checkthat.csv |
| CT-en-B1 | CheckThat! en, B1 macro-F1 | 0,726 [0,672; 0,778] | E10 checkthat.csv |
| CT-en-tfidf | CheckThat! en, TF-IDF macro-F1 | 0,460 [0,414; 0,511] | E10 checkthat.csv |
| CT-en-dif | CheckThat! en, B1 − TF-IDF | 0,267 [0,194; 0,336] | E10 checkthat.csv |
| CT-de-B1 | CheckThat! de, B1 macro-F1 | 0,775 [0,726; 0,820] | E10 checkthat.csv |
| CT-de-tfidf | CheckThat! de, TF-IDF macro-F1 | 0,557 [0,500; 0,612] | E10 checkthat.csv |
| CT-de-dif | CheckThat! de, B1 − TF-IDF | 0,219 [0,154; 0,285] | E10 checkthat.csv |
| CT-gr-B1 | CheckThat! gr, B1 macro-F1 | 0,516 [0,475; 0,554] | E10 checkthat.csv |
| CT-gr-tfidf | CheckThat! gr, TF-IDF macro-F1 | 0,286 [0,268; 0,310] | E10 checkthat.csv |
| CT-gr-dif | CheckThat! gr, B1 − TF-IDF | 0,230 [0,182; 0,274] | E10 checkthat.csv |
| CT-gr-sinU | CheckThat! gr, B1 sin «Uncertain» | 0,780 [0,717; 0,837] | E10 checkthat.csv |
| CT-it-B1 | CheckThat! it, B1 macro-F1 | 0,762 [0,712; 0,809] | E10 checkthat.csv |
| CT-it-tfidf | CheckThat! it, TF-IDF macro-F1 | 0,426 [0,388; 0,469] | E10 checkthat.csv |
| CT-it-dif | CheckThat! it, B1 − TF-IDF | 0,336 [0,270; 0,399] | E10 checkthat.csv |
| CT-multilingual-B1 | CheckThat! multilingual, B1 macro-F1 | 0,699 [0,678; 0,721] | E10 checkthat.csv |
| CT-multilingual-tfidf | CheckThat! multilingual, TF-IDF macro-F1 | 0,510 [0,488; 0,532] | E10 checkthat.csv |
| CT-multilingual-dif | CheckThat! multilingual, B1 − TF-IDF | 0,190 [0,160; 0,219] | E10 checkthat.csv |
| CT-pol-B1 | CheckThat! pol, B1 macro-F1 | 0,623 [0,570; 0,676] | E10 checkthat.csv |
| CT-pol-tfidf | CheckThat! pol, TF-IDF macro-F1 | 0,358 [0,334; 0,384] | E10 checkthat.csv |
| CT-pol-dif | CheckThat! pol, B1 − TF-IDF | 0,265 [0,210; 0,316] | E10 checkthat.csv |
| CT-ro-B1 | CheckThat! ro, B1 macro-F1 | 0,753 [0,687; 0,815] | E10 checkthat.csv |
| CT-ro-tfidf | CheckThat! ro, TF-IDF macro-F1 | 0,426 [0,406; 0,445] | E10 checkthat.csv |
| CT-ro-dif | CheckThat! ro, B1 − TF-IDF | 0,327 [0,250; 0,398] | E10 checkthat.csv |
| CT-ukr-B1 | CheckThat! ukr, B1 macro-F1 | 0,584 [0,525; 0,642] | E10 checkthat.csv |
| CT-ukr-tfidf | CheckThat! ukr, TF-IDF macro-F1 | 0,505 [0,448; 0,565] | E10 checkthat.csv |
| CT-ukr-dif | CheckThat! ukr, B1 − TF-IDF | 0,079 [-0,001; 0,157] | E10 checkthat.csv |
| LIT-ar | CheckThat! ar: baseline oficial / 1.º / mediana / posición de B1 | 0,5133 / CEA-LIST 0,6884 / 0,5416 / 2 de 13 | E10 checkthat_literatura.csv |
| LIT-it | CheckThat! it: baseline oficial / 1.º / mediana / posición de B1 | 0,6941 / XplaiNLP 0,8104 / 0,7139 / 5 de 14 | E10 checkthat_literatura.csv |
| LIT-de | CheckThat! de: baseline oficial / 1.º / mediana / posición de B1 | 0,6960 / SmolLab_SEU 0,8520 / 0,7366 / 4 de 15 | E10 checkthat_literatura.csv |
| LIT-en | CheckThat! en: baseline oficial / 1.º / mediana / posición de B1 | 0,5370 / QU-NLP 0,8052 / 0,7178 / 10 de 23 | E10 checkthat_literatura.csv |
| LIT-multilingual | CheckThat! multilingual: baseline oficial / 1.º / mediana / posición de B1 | 0,6390 / TIFIN INDIA 0,7550 / 0,6692 / 7 de 14 | E10 checkthat_literatura.csv |
| LIT-pol | CheckThat! pol: baseline oficial / 1.º / mediana / posición de B1 | 0,5719 / CEA-LIST 0,6922 / 0,5763 / 6 de 14 | E10 checkthat_literatura.csv |
| LIT-ukr | CheckThat! ukr: baseline oficial / 1.º / mediana / posición de B1 | 0,6296 / CSECU-Learners 0,6424 / 0,6168 / 10 de 14 | E10 checkthat_literatura.csv |
| LIT-ro | CheckThat! ro: baseline oficial / 1.º / mediana / posición de B1 | 0,6461 / QU-NLP 0,8126 / 0,7507 / 7 de 14 | E10 checkthat_literatura.csv |
| LIT-gr | CheckThat! gr: baseline oficial / 1.º / mediana / posición de B1 | 0,4159 / AI Wizards 0,5067 / 0,4492 / 1 de 14 | E10 checkthat_literatura.csv |
| B1MB-train+test-principal-precision | B1 en MBBMD train+test, objetivo principal, precision | 0,073 [0,043; 0,102] | E10 b1_mbbmd.csv |
| B1MB-train+test-principal-recall | B1 en MBBMD train+test, objetivo principal, recall | 0,512 [0,333; 0,674] | E10 b1_mbbmd.csv |
| B1MB-train+test-principal-f1 | B1 en MBBMD train+test, objetivo principal, f1 | 0,128 [0,076; 0,173] | E10 b1_mbbmd.csv |
| B1MB-train+test-complementaria-precision | B1 en MBBMD train+test, objetivo complementaria, precision | 0,229 [0,153; 0,290] | E10 b1_mbbmd.csv |
| B1MB-train+test-complementaria-recall | B1 en MBBMD train+test, objetivo complementaria, recall | 0,600 [0,450; 0,709] | E10 b1_mbbmd.csv |
| B1MB-train+test-complementaria-f1 | B1 en MBBMD train+test, objetivo complementaria, f1 | 0,332 [0,231; 0,404] | E10 b1_mbbmd.csv |
| B1MB-test-principal-precision | B1 en MBBMD test, objetivo principal, precision | 0,087 [0,037; 0,119] | E10 b1_mbbmd.csv |
| B1MB-test-principal-recall | B1 en MBBMD test, objetivo principal, recall | 0,647 [0,300; 0,857] | E10 b1_mbbmd.csv |
| B1MB-test-principal-f1 | B1 en MBBMD test, objetivo principal, f1 | 0,153 [0,065; 0,206] | E10 b1_mbbmd.csv |
| B1MB-test-complementaria-precision | B1 en MBBMD test, objetivo complementaria, precision | 0,244 [0,115; 0,342] | E10 b1_mbbmd.csv |
| B1MB-test-complementaria-recall | B1 en MBBMD test, objetivo complementaria, recall | 0,689 [0,391; 0,846] | E10 b1_mbbmd.csv |
| B1MB-test-complementaria-f1 | B1 en MBBMD test, objetivo complementaria, f1 | 0,360 [0,178; 0,478] | E10 b1_mbbmd.csv |
| D26-A-exacta | D26, A, posición exacta (% de 483 D; n = 446) | 92,3 [89,9; 94,7] | E10 d26.csv |
| D26-A-+1 | D26, A, posición +1 (% de 483 D; n = 0) | 0,0 [0,0; 0,0] | E10 d26.csv |
| D26-A-−1 | D26, A, posición −1 (% de 483 D; n = 5) | 1,0 [0,2; 2,0] | E10 d26.csv |
| D26-A-otra | D26, A, posición otra (% de 483 D; n = 32) | 6,6 [4,5; 8,9] | E10 d26.csv |
| D26-B-exacta | D26, B, posición exacta (% de 186 D; n = 37) | 19,9 [13,7; 27,8] | E10 d26.csv |
| D26-B-+1 | D26, B, posición +1 (% de 186 D; n = 41) | 22,0 [15,2; 30,6] | E10 d26.csv |
| D26-B-−1 | D26, B, posición −1 (% de 186 D; n = 2) | 1,1 [0,0; 2,4] | E10 d26.csv |
| D26-B-otra | D26, B, posición otra (% de 186 D; n = 106) | 57,0 [44,9; 67,1] | E10 d26.csv |
| D19-WNC test-A | D19, WNC test, A: EDITED / solo mayúsculas (oraciones, unidades) / insertadas | 810 / 0, 0 / 0 | E10 d19.csv |
| D19-WNC test-B | D19, WNC test, B: EDITED / solo mayúsculas (oraciones, unidades) / insertadas | 244 / 0, 0 / 0 | E10 d19.csv |
| D19-WNC test-C | D19, WNC test, C: EDITED / solo mayúsculas (oraciones, unidades) / insertadas | 726 / 4, 34 / 351 | E10 d19.csv |
| D19-MBBMD-A | D19, MBBMD, A: EDITED / solo mayúsculas (oraciones, unidades) / insertadas | 753 / 0, 0 / 0 | E10 d19.csv |
| D19-MBBMD-B | D19, MBBMD, B: EDITED / solo mayúsculas (oraciones, unidades) / insertadas | 212 / 0, 0 / 0 | E10 d19.csv |
| D19-MBBMD-C | D19, MBBMD, C: EDITED / solo mayúsculas (oraciones, unidades) / insertadas | 882 / 143, 423 / 1286 | E10 d19.csv |
| D19-XL-Sum SUBJ-A | D19, XL-Sum SUBJ, A: EDITED / solo mayúsculas (oraciones, unidades) / insertadas | 8 / 0, 0 / 0 | E10 d19.csv |
| D19-XL-Sum SUBJ-B | D19, XL-Sum SUBJ, B: EDITED / solo mayúsculas (oraciones, unidades) / insertadas | 11 / 0, 0 / 0 | E10 d19.csv |
| D19-XL-Sum SUBJ-C | D19, XL-Sum SUBJ, C: EDITED / solo mayúsculas (oraciones, unidades) / insertadas | 12 / 0, 1 / 14 | E10 d19.csv |
| D12k-WNC test-identidad | D12k, ADD de SARI, WNC test, identidad | 0,00 | E10 d12k_add.csv |
| D12k-WNC test-A | D12k, ADD de SARI, WNC test, A | 29,92 | E10 d12k_add.csv |
| D12k-WNC test-B | D12k, ADD de SARI, WNC test, B | 2,89 | E10 d12k_add.csv |
| D12k-WNC test-C | D12k, ADD de SARI, WNC test, C | 14,35 | E10 d12k_add.csv |
| D12k-XL-Sum SUBJ-identidad | D12k, ADD de SARI, XL-Sum SUBJ, identidad | 0,00 | E10 d12k_add.csv |
| D12k-XL-Sum SUBJ-A | D12k, ADD de SARI, XL-Sum SUBJ, A | 6,18 | E10 d12k_add.csv |
| D12k-XL-Sum SUBJ-B | D12k, ADD de SARI, XL-Sum SUBJ, B | 0,00 | E10 d12k_add.csv |
| D12k-XL-Sum SUBJ-C | D12k, ADD de SARI, XL-Sum SUBJ, C | 10,21 | E10 d12k_add.csv |
| COSTE-total | Cómputo pesado total (h; USD a 0,57 USD/h) | 4,39 h; 2,50 USD | E10 costes.csv |

**B.2 Cifras de otras fuentes congeladas o del registro.**

| Cifra | Valor | Fuente |
|---|---|---|
| Umbral de B1; macro-F1 en dev y dev_test | 0,50; 0,748 y 0,717 | E05-b1-55502714e5ae resumen.json → umbral |
| Mejor época de B1 (de 8) | 3 | E05 resumen.json → entrenamiento |
| τ de A; edit-F1 de dev | 0,59; 0,663 | E06-a-84c08f9fba0c resumen.json → tau |
| Mejor época de A (de 5) | 4 | E06 resumen.json → entrenamiento |
| SARI de dev de B con k = 4, 8 y 16 | 36,2; 42,9; 41,8 (k elegido: 8) | E07-dev-14dcf456f9c0 congelacion.json → seleccion_k |
| SARI de dev de C con k = 4, 8 y 16 | 46,1; 47,9; 48,3 (k elegido: 16) | E07 congelacion.json → seleccion_k |
| PoC de E04: generaciones; estructura válida; fallos de R1; F1 frente a F2 | 170; 100 %; 0; 3,4× más rápido | MASTER_PLAN §9 (E04), D11; E04-poc-b75d601762fe |
| D26 en dev (E07): D en la unidad siguiente / total | 38 de 114 (15 exactas) | MASTER_PLAN §8.1, D26 |
| Muestra de XL-Sum: N_OBJ, N_SUBJ; n por estrato | 106.002; 21.123; 25 | E09-muestra-xlsum congelacion_muestra.json |
| Candidatas de XL-Sum test | 127.125 | E02-xlsum resumen.json |
| CM02: marcas propuestas, aceptadas, rechazadas, añadidas | 8; 7; 1; 28 | E09 metricas_xlsum.json → cm02.tasas |
| CM02: T4 sí / no; versión libre ronda 2 / del investigador | 13 / 7; 5 / 2 | E09 metricas_xlsum.json → cm02.tasas |
| CM02: coincidencia en T2 entre agente e investigador | 55,8 % | E09 metricas_xlsum.json → cm02.agente |
| CM02: control de anclaje (10 filas): F1 control–final; control–propuesta; % borrado control / final | 0,73; 0,211; 10,7 / 10,4 | E09 metricas_xlsum.json → cm02.control |
| CM02: casos | 23 sin intervención; 13 borrado suficiente; 7 sustitución; 7 vacío | E09 metricas_xlsum.json → cm02.tasas.casos |
| Ruta × caso (OBJ / SUBJ) | OBJ: 17 / 7 / 1 / 0; SUBJ: 6 / 6 / 6 / 7 (sin int. / borrado / sustitución / vacío) | E09 metricas_xlsum.json → enrutamiento |
| B5 en WNC test: EDITED, REJECT, UNCERTAIN, solo negación (A / B / C) | 810, 4, 11, 0 / 244, 12, 2, 5 / 726, 3, 6, 0 | E09-test metricas_test.json → b5 |
| B5 en MBBMD: EDITED, REJECT, UNCERTAIN, solo negación (A / B / C) | 753, 13, 1, 12 / 212, 12, 0, 5 / 882, 4, 2, 4 | E09-test metricas_test.json → b5 |
| B5 en XL-Sum SUBJ: EDITED, REJECT (A / B / C) | 8, 0 / 11, 1 / 12, 1 | E09-xlsum metricas_xlsum.json → b5 |
| IC del griego sin forzar «Uncertain» (bimodal) | [0,474; 0,806] | MASTER_PLAN §9 (E10) |
| Baseline oficial griego reproducido, 3 y 2 clases | 0,4159; 0,6238 | MASTER_PLAN §9 (E10), celda 5.3a |
| Pesos de B1 y A en HF: revisiones | 6836d6de; 28f6f1b9 | E05 y E06 respaldo_hf.json |
| Latencia por oración en test (A / B / C) | < 0,01 s; ≈ 1,1 s; ≈ 1,4 s [VERIFICAR] | celda 5.5a |

