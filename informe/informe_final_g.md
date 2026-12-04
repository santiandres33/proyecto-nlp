# Detección de subjetividad y rescate por edición mínima a nivel de oración: comparación de tres estrategias con evaluación en español

## Resumen

La cobertura periodística contemporánea suele entrelazar hechos reportados con juicios de valor del autor dentro de una misma oración, dificultando la separación entre contenido informativo y encuadre editorial. Este artículo formula y evalúa un sistema modular a nivel de oración compuesto por un detector de subjetividad ($B1$), una compuerta de rescate que compara tres paradigmas de intervención con distinta supervisión y grado de libertad —un etiquetador supervisado por token ($A$), un modelo de lenguaje grande (*LLM*) de 7.000 millones de parámetros restringido estrictamente a borrado mediante decodificación guiada ($B$) y el mismo *LLM* con edición mínima libre ($C$)— y un auditor independiente no circular ($B5$) basado en verificación estructural, léxico de negación e inferencia de lenguaje natural (*NLI*). El sistema se evalúa bajo disciplina estricta de aislamiento del conjunto de prueba, comparaciones pareadas e intervalos de confianza al 95 % por *bootstrap* (10.000 réplicas) sobre el *benchmark* oficial multilingüe de CheckThat! 2025 Task 1, el *Wiki Neutrality Corpus* (WNC) en inglés y dos pruebas en español por transferencia: MBBMD v2 y una muestra estratificada de noticias de BBC Mundo (XL-Sum) con referencias *silver* validadas mediante un protocolo con control de anclaje. En detección, $B1$ alcanza un macro-F1 de $0{,}699$ $[0{,}678;\; 0{,}721]$ en el conjunto multilingüe oficial, superando al *baseline* oficial y a la mediana de los equipos participantes en 8 de 9 archivos. En rescate sobre WNC ($n = 1.000$), el etiquetador especializado $A$ supera de manera contundente tanto a $C$ como a $B$ (SARI de $67{,}1$ frente a $47{,}5$ y $42{,}5$; edit-F1 de $0{,}640$ frente a $0{,}317$ y $0{,}089$), operando con latencia inferior a $0{,}01\;\text{s}$ por oración y un costo total de cómputo de $4{,}39\;\text{h}$ de GPU ($\approx 2{,}50\;\text{USD}$). El análisis de errores revela que el borrado restringido con *LLM* ($B$) padece un desfase sistemático de posición $+1$ en el $22{,}0\,\%$ de sus eliminaciones, que $C$ interviene $3{,}6$ veces más fuera de marcas que $A$ en español ($4{,}68\,\%$ frente a $1{,}31\,\%$) y que el principal cuello de botella del sistema integrado en español es el enrutamiento de $B1$, que clasifica como objetivas el $32{,}0\,\%$ $[16{,}0;\; 52{,}0]$ de las oraciones que requerían intervención. En español, la tendencia favorece a $A$, aunque sin diferencias estadísticamente concluyentes en XL-Sum debido al tamaño muestral ($n = 25$ por estrato).

**Palabras clave:** detección de subjetividad, neutralización de texto, edición por borrado, decodificación restringida, transferencia multilingüe, procesamiento de lenguaje natural en español.

---

## 1. Introducción

### 1.1 Problema y motivación

Una fracción sustancial de las oraciones periodísticas no es puramente factual ni puramente opinativa, sino híbrida: combina una afirmación sobre hechos o actos declarativos con adjetivos, adverbios o encuadres valorativos introducidos por quien redacta (por ejemplo, *«El incompetente ministro firmó el decreto»*). En contextos de consumo informativo masivo y análisis de medios, descartar por completo una oración mixta destruye información relevante, mientras que conservarla intacta arrastra la valoración editorial hacia etapas posteriores de lectura, resumen o verificación.

A partir de esta observación, el presente trabajo aborda de manera conjunta dos problemas acoplados a nivel de oración: (1) **detectar** qué oraciones expresan subjetividad o postura personal del autor ($B1$), y (2) **rescatar** el contenido factual reportado de las oraciones subjetivas mediante una edición mínima que remueva la carga valorativa sin alterar los hechos ni introducir información no respaldada por el texto original. El desafío resulta especialmente agudo en español, donde no existen conjuntos de entrenamiento masivos con pares paralelos de neutralización periodística ni anotaciones oficiales de subjetividad en el *benchmark* de referencia, lo que obliga a evaluar estrategias de transferencia desde otros idiomas.

El diseño compara tres paradigmas de rescate que difieren en supervisión, garantía estructural y libertad generativa:

* **Estrategia $A$ (etiquetado supervisado `KEEP/DELETE`):** un codificador multilingüe compacto entrenado en pares de borrado para decidir, token a token, qué unidades léxicas conservar o eliminar.
* **Estrategia $B$ (*LLM* con decodificación restringida a borrado):** un modelo de lenguaje de 7B congelado (*few-shot*) forzado mediante un `LogitsProcessor` a emitir únicamente decisiones de borrado, garantizando por construcción que la salida sea una subsecuencia ordenada de la entrada.
* **Estrategia $C$ (*LLM* con edición mínima libre):** el mismo modelo de 7B bajo las mismas condiciones, pero con libertad para sustituir palabras cuando el borrado puro resulte insuficiente.



Las ediciones producidas por las tres estrategias son inspeccionadas por un módulo auditor independiente ($B5$) desacoplado de $B1$, diseñado para evitar la circularidad de utilizar el propio clasificador como juez de la preservación semántica.

### 1.2 Preguntas de investigación y delimitación conceptual

El estudio responde cinco preguntas de investigación sobre estrategias completas —sin pretender aislar causalmente un único factor arquitectónico ni una sola restricción (decisión R09)—:

1. ¿Cuál es el desempeño del detector $B1$ en el *benchmark* multilingüe nativo y cómo transfiere al español?
2. ¿Cómo se compara un etiquetador supervisado por token ($A$) frente a un *LLM* restringido a borrado ($B$) bajo la misma garantía de subsecuencia?
3. Con el mismo *LLM* de 7B, ¿qué compensación existe entre el borrado estricto ($B$) y la edición mínima libre ($C$)?
4. ¿Cómo se ordenan las estrategias de extremo a extremo ($A$ frente a $C$) en eficacia, invasividad y costo computacional?
5. ¿Qué impacto ejerce el enrutamiento de $B1$ sobre el rendimiento global del sistema integrado en noticias reales en español?



Para evitar ambigüedades frecuentes en la literatura entre subjetividad, sesgo y veracidad, la Tabla 1 fija el vocabulario operativo del estudio.

**Tabla 1.** Vocabulario operativo y límites conceptuales del sistema.

| Término | Definición operativa en este trabajo | Exclusiones explícitas |
| --- | --- | --- |
| Subjetividad (`OBJ`/`SUBJ`) | Etiqueta operativa de CheckThat! Task 1: presencia de opinión, valoración o postura personal del autor en la oración. | No equivale a veracidad, sesgo de cobertura ni presencia/ausencia de hechos. |
| Contenido factual reportado | Afirmaciones sobre eventos o actos declarativos presentados por el texto, conservando su alcance, negación, atribución e incertidumbre. | No implica verificación externa de hechos ni comprobación de verdad. |
| Veracidad y verificabilidad | La veracidad es correspondencia con la realidad; la verificabilidad es la posibilidad de contrastación empírica. | La veracidad está fuera de alcance; la verificabilidad motiva el problema, pero $B1$ no la mide. |
| Modalidad *realis/irrealis* | Distinción entre hechos ocurridos y eventos hipotéticos o proyectados (p. ej., *«El ministerio firmará el decreto»*). | No se implementa filtro de modalidad ($B4$ descartado); pronósticos en tono neutro pueden clasificarse como `OBJ`. |
| Neutralización | Reducción local del lenguaje valorativo mediante edición mínima. | WNC sigue el criterio enciclopédico NPOV y MBBMD anota manifestaciones de sesgo en prensa; no son constructos idénticos. |
| Rescate | Intervención orientada a preservar lo factual reportado; admite cuatro estados: copia (`INTACT`), edición (`EDITED`), vacío (`EMPTY`) o fallo (`FAILED`). | La aprobación de $B5$ no certifica neutralidad editorial ni veracidad. |
| Borrado estricto ($Y \subseteq X$) | La salida $Y$ es una subsecuencia ordenada de unidades léxicas completas de $X$. | No impide errores semánticos; borrar un operador de negación (*«no»*) cumple $Y \subseteq X$ pero invierte el sentido. |

Tres casos límite ilustran las fronteras operativas de estas definiciones: (i) en verbos léxicamente cargados (*«El alcalde despilfarró 500 millones»*), $A$ y $B$ no pueden sustituir *«despilfarró»* por *«gastó»*, por lo que copiar puede resultar más fiel que mutilar el predicado; (ii) en negaciones factuales (*«El ministerio no publicó el contrato»*), eliminar *«no»* produce una subsecuencia estructuralmente válida pero semánticamente contradictoria; y (iii) en proyecciones neutras (*«El ministerio firmará el decreto»*), la ausencia de filtro de modalidad permite su paso como `OBJ`.

### 1.3 Evolución del alcance y respuesta a la retroalimentación técnica

La formulación inicial del proyecto proponía extraer oraciones objetivas, rescatar oraciones mixtas únicamente mediante borrado y evaluar solo el clasificador sin ningún tipo de anotación manual. La revisión académica destacó como fortalezas la exploración crítica de datos (13 conjuntos candidatos analizados con criterios explícitos de descarte) y la originalidad de plantear el rescate factual por borrado con transferencia al español, pero señaló mejoras concretas: ampliar la revisión bibliográfica (mínimo 7 artículos incluyendo sistemas ganadores de CheckThat! y edición por etiquetado como LaserTagger y FELIX), generar analítica descriptiva propia, definir la evaluación del rescate con Exact Match, SARI y F1 de tokens sobre WNC y MBBMD, explicitar *baselines*, modelos y particiones, confirmar licencias y comparar un etiquetador por token frente a un *LLM* con decodificación restringida a borrado.

Una iteración intermedia exploró ampliar la arquitectura con un filtro de modalidad *realis/irrealis* ($B4$), una regla de atribución explícita, destilación mediante dos *LLM* ($B0$), traducción automática (*translate-train/translate-test*), una cascada híbrida ($D$), resolución de correferencia y ablaciones de contexto. Antes de la fase experimental se aplicó un criterio estricto de parsimonia y solidez metodológica (decisiones D01 y D05): se recortaron todos los componentes que carecían de *benchmarks* adecuados en español o introducían artefactos no controlables, consolidando el núcleo $B1 \rightarrow A/B/C \rightarrow B5$ a nivel de oración e incorporando dos cambios metodológicos registrados durante la ejecución: la doble pista de auditoría en $B5$ (CM01) y la construcción de referencias *silver* validadas en español (CM02). La Tabla 2 resume la trazabilidad entre el alcance planeado y el ejecutado.

**Tabla 2.** Trazabilidad del alcance: planeado frente a ejecutado.

| Dimensión planeada | Implementación ejecutada | Justificación metodológica | Decisión |
| --- | --- | --- | --- |
| Rescate solo por borrado | Comparación de tres estrategias: $A$ (etiquetador), $B$ (*LLM* borrado estricto) y $C$ (*LLM* edición mínima) | Responde a la sugerencia de comparar etiquetado vs. *LLM* restringido; $C$ acota el techo del borrado puro. | D01, D02 |
| Evaluación solo del clasificador | Evaluación conjunta de clasificación y rescate (SARI, edit-F1, EM, Token-F1, proxy MBBMD) | Cierra la observación principal de evaluación de la Entrega 1. | D12c, D12k |
| Sin anotación manual | 50 oraciones de XL-Sum con referencias *silver* validadas con control de anclaje | Indispensable para evaluar el sistema integrado en noticias en español sin circularidad. | D12a, CM02 |
| $B4$ (modalidad) y atribución explícita | Eliminados del núcleo | Ausencia de *benchmark* de entrenamiento en español (TAGFACT cuenta con 11 noticias); alto costo frente a bajo aporte comparable. | D01, §1.1 |
| Destilación ($B0$) y traducción (*translate-train/test*) | Eliminados | Costo de cómputo y riesgo de artefactos lingüísticos que contaminan la evaluación por borrado. | D01, D06 |
| Cascada híbrida, correferencia y ablación de contexto | Eliminados; operación por oración aislada | Dependían de $B4$ o de contexto documental y rompían la comparabilidad token a token. | D01, §1.1 |
| Segundo *transformer* (XLM-R) y BABE en $B1$ | Un único *transformer* (`mDeBERTa-v3-base`) + 2 *baselines* simples | Mantener un único $B1$ comparable para las rutas $A/B/C$; BABE mide sesgo en inglés y difería del constructo CheckThat!. | D07 |
| Evaluación humana ciega y noticias colombianas | Diferidas a trabajo futuro | Fuera del alcance operativo aprobado; sustituido parcialmente por la muestra *silver* validada. | D14 |

### 1.4 Contribuciones

Este trabajo aporta tres contribuciones principales:

1. **Diseño e implementación de un mecanismo de rescate por borrado estricto sobre un *LLM* ($B$):** un `LogitsProcessor` basado en plantilla de pasos que restringe cada acción a las decisiones binarias conservar/borrar y garantiza por construcción la propiedad de subsecuencia ordenada ($Y \subseteq X$), acompañado de validación token a token sin reparación silenciosa y diagnóstico empírico de su modo de fallo estructural (desfase $+1$, D26).
2. **Evaluación experimental pareada y reproducible de tres paradigmas de rescate ($A/B/C$):** comparación bajo los mismos remuestreos *bootstrap* (10.000 réplicas, con remuestreo por clúster en prensa en español) en inglés (WNC) y en español por transferencia (MBBMD v2 y XL-Sum), cuantificando eficacia, invasividad fuera de marcas, fidelidad auditada y costo computacional.
3. **Protocolo auditado de referencias *silver* y hallazgos metodológicos sobre evaluación y reproducibilidad:** diseño de un flujo híbrido con decisión humana a ciegas y control de anclaje para noticias en español (CM02), junto con soluciones documentadas a fallos sutiles de evaluación (inestabilidad de `bf16` dependiente del lote en $B1$, bimodalidad de *bootstrap* en griego por la clase minoritaria «Uncertain», asimetría del SARI combinado en muestras estratificadas y preservación de huellas criptográficas frente a cambios de *docstrings* en Python 3.12).



---

## 2. Trabajo relacionado

### 2.1 Detección de subjetividad y lenguaje evaluativo en noticias

El estudio computacional de la subjetividad se fundamenta en la identificación de estados privados —opiniones, evaluaciones y emociones— expresados en el discurso (Wiebe et al., 2004), un problema estrechamente vinculado al fenómeno más amplio del desorden informativo y el encuadre mediático (Wardle y Derakhshan, 2017). En el dominio periodístico reciente, Antici et al. (2024) formalizaron la detección de subjetividad a nivel de oración en noticias mediante NewsSD-ENG, evidenciando el acuerdo moderado inherente entre anotadores humanos ante fronteras difusas entre interpretación y reporte.

El estándar evaluativo vigente para esta tarea en múltiples idiomas es la Tarea 1 de CLEF 2025 CheckThat! Lab (Ruggeri et al., 2025), que evalúa clasificación binaria `OBJ`/`SUBJ` sobre oraciones de noticias en idiomas vistos durante el entrenamiento (árabe, búlgaro, alemán, inglés e italiano) e idiomas no vistos evaluados en modo *zero-shot* (griego, polaco, rumano y ucraniano). Los sistemas ganadores del laboratorio combinan ajuste fino de codificadores multilingües, ensamblajes, aumento de datos o *LLM*: destacan TIFIN INDIA en la pista multilingüe ($0{,}7550$), CEA-LIST en árabe ($0{,}6884$) y polaco ($0{,}6922$), XplaiNLP en italiano ($0{,}8104$), SmolLab_SEU en alemán ($0{,}8520$), QU-NLP en inglés ($0{,}8052$) y rumano ($0{,}8126$), CSECU-Learners en ucraniano ($0{,}6424$) y AI Wizards en griego ($0{,}5067$). En la presente investigación, el clasificador $B1$ adopta `mDeBERTa-v3-base` (He et al., 2023) por su eficiencia en transferencia multilingüe frente a alternativas como XLM-R (Conneau et al., 2020), y utiliza la tabla oficial del laboratorio como referencia externa directa bajo el mismo evaluador.

### 2.2 Neutralización automática y sesgo léxico en prensa

La neutralización de sesgo de punto de vista fue formalizada a gran escala por Pryzant et al. (2020) con la introducción del *Wiki Neutrality Corpus* (WNC), derivado de revisiones de Wikipedia guiadas por la política de punto de vista neutral (NPOV), distinguiendo principalmente sesgo de encuadre valorativo y epistemológico. Aunque WNC ofrece la referencia paralela más amplia para evaluar edición neutralizadora, proviene de prosa enciclopédica en inglés y no de noticias periodísticas.

En el dominio de medios escritos, Spinde et al. (2021) presentaron BABE, un conjunto de noticias en inglés con anotaciones de sesgo tanto a nivel de oración como de palabra. Para el español, Rodrigo-Ginés et al. (2024, 2026a, 2026b) desarrollaron MBBMD y su segunda versión (MBBMD v2), que anotan seis manifestaciones de sesgo mediático en prensa española a nivel de documento, oración y expresiones exactas, permitiendo evaluar la transferencia *cross-lingual* al español como *proxy* de localización léxica sin disponer de oraciones reescritas de referencia.

### 2.3 Edición de texto como etiquetado de secuencias

Frente a los modelos secuencia a secuencia autorregresivos —propensos a parafrasear innecesariamente o introducir alucinaciones—, Malmi et al. (2019) propusieron **LaserTagger**, formulando la edición de texto como una tarea de etiquetado a nivel de token (`KEEP`, `DELETE` y un vocabulario cerrado de frases insertables) sobre un codificador tipo BERT. Posteriormente, Mallinson et al. (2020) extendieron este paradigma con **FELIX**, una arquitectura no autorregresiva en dos etapas que combina un apuntador de borrado/reordenamiento con un modelo enmascarado de inserción. La estrategia $A$ de este trabajo retoma el núcleo minimalista de LaserTagger —etiquetado binario `KEEP`/`DELETE` por unidad léxica— eliminando cualquier inserción para garantizar por construcción que $Y \subseteq X$ y simplificar el entrenamiento sobre pares de borrado de WNC.

### 2.4 Decodificación restringida en modelos de lenguaje grandes

Los *LLM* modernos permiten resolver tareas de edición con pocos ejemplos (*few-shot*), pero en modo libre carecen de garantías estructurales sobre el vocabulario o el formato de salida. Para imponer restricciones deterministas durante la generación autorregresiva sin reentrenar los pesos, la literatura ha desarrollado técnicas de enmascaramiento dinámico de *logits* guiadas por gramáticas formales o autómatas finitos —como la decodificación incremental restringida (Scholak et al., 2021), la generación guiada por gramáticas libres de contexto (Geng et al., 2023) y los procesadores de *logits* sobre máquinas de estados (Willard y Louf, 2023)—. La estrategia $B$ aplica este principio mediante un `LogitsProcessor` determinista que fuerza una plantilla de acciones binarias sobre las unidades léxicas numeradas de $X$, permitiendo comparar un etiquetador especializado ($A$) con un *LLM* sujeto a la misma restricción estructural ($B$) y con el mismo *LLM* sin restricción ($C$).

### 2.5 Evaluación de edición, inferencia estadística y auditoría automática

En simplificación y neutralización de texto, **SARI** (Xu et al., 2016) constituye la métrica estándar al promediar la calidad de las operaciones de adición, conservación y eliminación de $n$-gramas respecto a la entrada y la referencia; su implementación reproducible está estandarizada en **EASSE** (Alva-Manchego et al., 2019). Para cuantificar incertidumbre y significancia en comparaciones pareadas de sistemas de PLN sin supuestos paramétricos, el remuestreo *bootstrap* pareado es la práctica recomendada (Efron y Tibshirani, 1993; Koehn, 2004; Berg-Kirkpatrick et al., 2012; Dror et al., 2018), requiriendo remuestreo por clúster cuando las oraciones se agrupan dentro de documentos correlacionados (Field y Welsh, 2007).

Finalmente, para auditar fidelidad y fluidez sin depender de referencias humanas ni incurrir en circularidad con el clasificador $B1$, el auditor $B5$ combina modelos independientes de inferencia de lenguaje natural multilingüe (`mDeBERTa-v3-base-mnli-xnli`), similitud semántica contextual mediante **BERTScore** (Zhang et al., 2020) y verosimilitud gramatical por **pseudo-perplejidad** (PPPL) en modelos enmascarados (Salazar et al., 2020), considerando el refinamiento para palabras divididas en múltiples subtokens propuesto por Kauf e Ivanova (2023).

---

## 3. Datos

### 3.1 Selección de conjuntos y consolidación del inventario

A partir de una exploración inicial crítica de 13 conjuntos candidatos documentada en la primera fase del proyecto —donde se descartaron recursos sin anotación compatible, con dominios ajenos a la prensa o de escala insuficiente para entrenamiento, como TAGFACT (11 noticias en español) o ClaimBuster (debates políticos orales en inglés)— se seleccionaron cuatro conjuntos complementarios que cubren detección multilingüe, entrenamiento y evaluación de rescate en inglés, evaluación *proxy* en prensa española y evaluación integrada en español internacional. La Tabla 3 consolida las particiones, roles y trazabilidad de cada recurso.

**Tabla 3.** Conjuntos de datos utilizados, particiones y rol en el sistema.

| Conjunto | Idioma y dominio | Particiones usadas y tamaño efectivo | Rol en el sistema | Licencia / Fuente |
| --- | --- | --- | --- | --- |
| **CheckThat! 2025 Task 1** | 9 idiomas (5 en desarrollo: `ar`, `bg`, `de`, `en`, `it`; 4 solo en test: `gr`, `pol`, `ro`, `ukr`). Noticias. | `train`: 6.418; `dev`: 2.401; `dev_test`: 2.332 (2.319 sin 13 solapes); `test` oficial: 3.120 en 9 archivos (3.118 binarias + 2 «Uncertain» en griego). | Entrenamiento, calibración y evaluación oficial de $B1$ y *baselines*. | `[Completar licencia confirmada desde T1_datos.md]` |
| **WNC (subconjunto 1 palabra)** | Inglés. Wikipedia (criterio NPOV). | `train`: 53.803 (28.043 compatibles con borrado tras filtrar ambiguos y solapes); `dev`: 700; `test`: 1.000 (503 compatibles con borrado en comparaciones pareadas). | Entrenamiento de $A$; ejemplos *few-shot* (`dev`) de $B$ y $C$; evaluación con referencia de $A/B/C$. | `[Completar licencia confirmada desde T1_datos.md]` |
| **MBBMD v2** | Español (prensa de España). | Universo `train + test`: 1.760 oraciones en 67 artículos (subconjunto de control excluido, D10). 49 marcas principales en 41 oraciones. | Evaluación *zero-shot* de $B1$ y evaluación *proxy* de rescate ($A/B/C$) en español. | `[Completar licencia confirmada desde T1_datos.md]` |
| **XL-Sum (español)** | Español internacional (BBC Mundo). | `train` (analítica): 38.110 artículos. `test` segmentado con SaT: 127.125 oraciones candidatas ($N_{\text{OBJ}}=106.002$; $N_{\text{SUBJ}}=21.123$). Muestra evaluada: 50 oraciones (25 por estrato). | Evaluación integrada extremo a extremo en español con referencias *silver* validadas (CM02). | `[Completar licencia confirmada desde T1_datos.md]` |

### 3.2 Analítica descriptiva propia y hallazgos de preprocesamiento

Con el fin de fundamentar empíricamente las decisiones de modelado sin contaminar los conjuntos de evaluación, toda la analítica exploratoria de longitudes se ejecutó exclusivamente sobre las particiones que no corresponden a `test`.

**Desbalance de clases y desplazamiento entre particiones en CheckThat! 2025.** Como ilustra la Figura 1 (`F1_datos_checkthat.png`), el conjunto de desarrollo agrupa $11.151$ oraciones en cinco idiomas con proporciones heterogéneas de subjetividad (desde $25\,\%$ en italiano hasta $44\,\%$ en búlgaro y $43\,\%$ en árabe), mientras que el test oficial contiene $3.118$ oraciones binarias `OBJ`/`SUBJ` más $2$ oraciones etiquetadas como «Uncertain» en griego ($3.120$ en total). Se observa un marcado desplazamiento en la prevalencia de la clase `SUBJ` entre desarrollo y prueba: cae de $43\,\%$ a $30\,\%$ en árabe y de $37\,\%$ a $28\,\%$ en inglés, sube de $25\,\%$ a $36\,\%$ en italiano, y alcanza extremos opuestos en idiomas no vistos ($16\,\%$ en griego frente a $46\,\%$ en polaco). Esta inestabilidad confirma que la exactitud (*accuracy*) sería engañosa y justifica el uso de **macro-F1** como métrica principal y la cautela frente a umbrales agresivos.

**Distribución de longitudes por clase e idioma.** La Figura 2 (`F1b_longitud_checkthat.png`) muestra la densidad de longitud de oración (palabras separadas por espacios) en `train + dev` para los cinco idiomas de CheckThat!: en todos ellos las distribuciones de `OBJ` y `SUBJ` se solapan casi por completo, demostrando que la extensión de la oración no constituye una señal discriminativa de subjetividad. En contraste, sí existen diferencias interlingüísticas claras, con medianas en `train` de $15\text{–}16$ palabras en búlgaro y alemán frente a $26$ palabras en árabe.

**Brecha de longitud entre entrenamiento y transferencia en rescate.** Al comparar las distribuciones de longitud entre el conjunto de entrenamiento de rescate y la prensa española (Figura 3, `F1c_longitud_wnc_mbbmd.png`), las oraciones de MBBMD v2 (`train`, $n = 1.231$) resultan sistemáticamente más largas que las de WNC (`train`, $n = 53.803$): la mediana sube de $24$ a $30$ palabras, y el percentil 95 pasa de $53$ a $60$ palabras. Esto anticipa un mayor desafío de generalización para los rescatadores en español, al tener que localizar menos marcas valorativas dentro de oraciones más extensas.

**Estructura documental de XL-Sum y necesidad de segmentación.** La Figura 4 (`F1d_longitud_xlsum.png`) evidencia que los artículos de XL-Sum en español (`train`, $n = 38.110$) presentan una mediana de $771$ palabras (con el $95\,\%$ por debajo de $1.910$) y una distribución bimodal con un pico pronunciado de notas breves inferiores a $200$ palabras. Dado que la arquitectura opera a nivel de oración, los artículos de `test` fueron sometidos a limpieza y segmentación automática mediante SaT (decisiones D16 y D17), obteniendo $127.125$ oraciones candidatas.

### 3.3 Preprocesamiento, depuración de solapes y aislamiento del test

El preprocesamiento aplicó tres salvaguardas metodológicas estrictas:

1. **Eliminación de fugas entre particiones:** en CheckThat! 2025 se suprimieron $13$ oraciones solapadas en `dev_test` (quedando $2.319$); en WNC se excluyeron del entrenamiento de $A$ todos los pares que no admitían reconstrucción por borrado puro, los casos ambiguos y cualquier solape con `dev` o `test`, reduciendo el entrenamiento a $28.043$ pares limpios (D10).


2. **Mapeo léxico de MBBMD v2:** se utilizó el universo `train + test` ($1.760$ oraciones; control excluido) exclusivamente para evaluación *zero-shot*, mapeando las marcas principales de lenguaje cargado y adjetivos subjetivos ($49$ marcas en $41$ oraciones) a las unidades léxicas del sistema (D29).


3. **Aislamiento del conjunto de prueba:** sobre todos los conjuntos de `test` únicamente se inspeccionaron recuentos agregados antes de la ejecución oficial; hiperparámetros, umbrales, número de ejemplos *few-shot* y reglas de evaluación quedaron congelados usando exclusivamente `train` y `dev`.



---

## 4. Metodología

### 4.1 Arquitectura general, representación léxica y regla de reconstrucción

La arquitectura del sistema (`F2_flujo.png`, Figura 5) encadena tres etapas secuenciales sobre cada oración de entrada $X$: clasificación y enrutamiento ($B1$), rescate comparativo mediante tres estrategias paralelas ($A$, $B$ y $C$) sobre exactamente las mismas oraciones enrutadas como `SUBJ`, y auditoría independiente ($B5$). En el diagrama general de flujo, la ruta `OBJ` (`Copia INTACT`, $Y = X$) converge hacia el módulo de consolidación de salida sin ser modificada ni penalizada por controles de edición, mientras que las reglas de verificación de $B5$ actúan estrictamente sobre las oraciones efectivamente editadas (`EDITED`) por $A$, $B$ y $C$, produciendo dos pistas de evaluación: `y_raw` (salida directa, pista principal) e `y_audited` (salidas aceptadas tras el bloqueo de $B5$).

Para garantizar comparabilidad exacta entre estrategias, todo el sistema adopta una única definición determinista de **unidad léxica** con desplazamientos (*offsets*) sobre el texto original (D11). Las estrategias restringidas a borrado ($A$ y $B$) producen una máscara binaria de longitud $N$ con una acción (`K` conservar o `D` borrar) por unidad léxica, y la oración $Y$ se reconstruye en Python mediante la **regla R1**: cada unidad marcada `K` conserva el espacio en blanco que la precedía en $X$. Esta regla garantiza matemáticamente que $Y$ es una subsecuencia ordenada de $X$; si la eliminación de un signo de puntuación llegara a fusionar dos palabras adyacentes sin espacio, el caso se clasifica automáticamente como `FAILED` (D25).

### 4.2 Modelos y configuración experimental

La Tabla 4 sintetiza la configuración de cada componente del sistema.

**Tabla 4.** Resumen de modelos, entrenamiento y configuración congelada.

| Bloque | Modelo base | Entrenamiento / Selección | Hiperparámetros y política congelada |
| --- | --- | --- | --- |
| **Baselines $B1$** | Clase mayoritaria; TF-IDF de caracteres + Regresión Logística | Solo `train` de CheckThat! 2025 | Referencia léxica mínima sin transferencia contextual (D07). |
| **$B1$ (Detector)** | `mDeBERTa-v3-base` (clasificación de secuencias) | Ajuste completo sobre `train` (5 idiomas), 8 épocas (mejor: época 3 por macro-F1 en `dev`, D12h) | Umbral de decisión $= 0{,}50$ (óptimo en `dev`; sin mejora en `dev_test`, D12e). Inferencia oficial en `fp32` (E05). |
| **Estrategia $A$** | `mDeBERTa-v3-base` (clasificación de tokens) | Ajuste sobre $28.043$ pares de borrado de WNC (inglés), 5 épocas (mejor: época 4, $\approx 11\;\text{min}$) | Etiqueta en primer subtoken; desbalance manejado por umbral $\tau = 0{,}59$ sobre $P(\text{DELETE})$ sin ponderar pérdida (D18). Reconstrucción R1. |
| **Estrategia $B$** | `Qwen2.5-7B-Instruct` congelado (`bf16`, *greedy*, lote 1) | *Few-shot* sobre `dev` de WNC; selección de $k \in \{4, 8, 16\}$ por SARI en `dev` | $k = 8$ elegido (SARI `dev`: $42{,}9$). `LogitsProcessor` con plantilla de pasos (` K`/` D` únicamente en pasos de acción + `EOS` tras $N$ acciones). Validación estricta token a token; reconstrucción R1. |
| **Estrategia $C$** | Mismo `Qwen2.5-7B-Instruct` (`bf16`, *greedy*, lote 1) | *Few-shot* sobre `dev` de WNC; selección de $k \in \{4, 8, 16\}$ por SARI en `dev` | $k = 16$ elegido (SARI `dev`: $48{,}3$). Generación libre con prefijo forzado `Rewritten:`, vacío exacto `[EMPTY]` y regla de idioma de entrada (D13b, D19). |
| **$B5$ (Auditor)** | Reglas deterministas + `mDeBERTa-v3-base-mnli-xnli` + BERTScore + BETO (PPPL) | Sin entrenamiento (congelado) | Bloqueo por estructura, negación aislada y `argmax` NLI (`PASS`/`REJECT`/`UNCERTAIN`). BERTScore y PPPL (BETO, D24) solo como diagnóstico. |

Dos decisiones técnicas de ingeniería merecen destacarse explícitamente:

* **Estabilidad numérica de $B1$ en `fp32` (E05):** durante el desarrollo se descubrió que la inferencia de `mDeBERTa-v3-base` en `bf16` producía variaciones en los puntajes según el tamaño del lote (*batch size*). Para eliminar esa fuente de no determinismo, toda la inferencia oficial de $B1$ se ejecutó en precisión `fp32`, logrando un macro-F1 de $0{,}748$ en `dev` y $0{,}717$ en `dev_test`.


* **Prueba de concepto y validación estricta de $B$ (E04):** antes de cualquier evaluación en `test`, se ejecutó una prueba de concepto con $170$ generaciones que verificó $100\,\%$ de validez estructural, $0$ fallos en la reconstrucción R1 y reproducibilidad exacta en pasadas repetidas. La comparación de formatos mostró que la plantilla compacta sin repetición de índice (F1) resultó $3{,}4$ veces más rápida que el formato indexado (F2) y más cercana a las referencias en `dev` (D11). Durante la inferencia oficial, cada generación de $B$ se verifica token a token contra la plantilla (logits finitos, ausencia de fin prematuro, tokens permitidos y longitud exacta $N$); toda violación se registra como `FAILED` con código explícito, sin reparación ni regeneración silenciosa.


* **Sustitución de `MarIA-large` por `BETO` en PPPL (D24):** el plan original contemplaba `MarIA-large` para estimar pseudo-perplejidad en español, pero su repositorio oficial resultó deprecado y sin pesos descargables, por lo que fue sustituido por `BETO` manteniendo el rol estrictamente diagnóstico de la métrica.



### 4.3 Protocolo de auditoría independiente ($B5$)

Para evitar que una edición que invierte el sentido factual pase desapercibida sin introducir umbrales continuos arbitrarios sin conjunto de calibración en español, $B5$ aplica sobre cada salida editada tres verificaciones en cascada (D08, CM01):

1. **Control estructural:** en $A$ y $B$, verifica que $Y$ sea subsecuencia ordenada de $X$ sin colisiones de tokens.
2. **Control de negación:** mediante un léxico cerrado de negación, si la única alteración entre $X$ e $Y$ consiste en eliminar o modificar un operador negativo, la salida se marca como `REJECT`.
3. **Inferencia de lenguaje natural (NLI):** evalúa direccionalmente $X \models Y$ por *argmax* sobre tres clases: implicación (`PASS`), contradicción (`REJECT`) y neutral (`UNCERTAIN`).



$B5$ nunca reescribe ni repara salidas; registra sus veredictos y reporta dos pistas complementarias (`y_raw` como resultado principal para no ocultar errores en el denominador, e `y_audited` reteniendo solo salidas `PASS`), junto con BERTScore y PPPL como indicadores diagnósticos.

### 4.4 Protocolo de evaluación, muestreo estratificado y referencias *silver* (CM02)

La disciplina experimental congeló todos los hiperparámetros en `dev` (umbral $0{,}50$ en $B1$; $\tau = 0{,}59$ en $A$ con edit-F1 de $0{,}663$ en `dev`; $k = 8$ para $B$ con SARI $36{,}2 / 42{,}9 / 41{,}8$ para $k=4, 8, 16$; $k = 16$ para $C$ con SARI $46{,}1 / 47{,}9 / 48{,}3$, rompiendo empates hacia menor $k$) y ejecutó una única pasada sobre los conjuntos de prueba (E09).

Las métricas se organizan por tarea:

* **Detección ($B1$):** macro-F1 calculado con el evaluador oficial de CheckThat! (que promedia las clases presentes en oro o predicción), complementado con P/R/F1 por clase y P/R/F1 de detección de manifestaciones en MBBMD (D12f).


* **Rescate con referencia (WNC y XL-Sum):** **SARI** (implementación EASSE con *commit* congelado, promediando F1 de `ADD`, F1 de `KEEP` y precisión de `DELETE`), **edit-F1** (F1 entre unidades intervenidas por el sistema y la referencia), **Exact Match (EM)** y **Token-F1**, todos calculados sobre unidades normalizadas (D12c: unificación de contracciones separadas y guiones en WNC para evitar penalizar asimétricamente a $C$).


* **Rescate *proxy* en español (MBBMD v2, D29):** cobertura de marcas (proporción de unidades marcadas intervenidas), precisión *proxy*, intervención fuera de marcas (% de unidades no marcadas alteradas) y porcentaje de oraciones intervenidas.


* **Estados y emparejamiento:** contabilidad explícita de `INTACT`, `EDITED`, `EMPTY` y `FAILED` (D13a); las diferencias pareadas entre sistemas se calculan exclusivamente sobre los identificadores con salida válida en ambos sistemas comparados (D13c).



**Construcción de la muestra estratificada y referencias *silver* en XL-Sum (D12b, CM02).** Un muestreo aleatorio simple de $50$ oraciones en XL-Sum habría producido apenas unas $7$ oraciones `SUBJ`. Por ello se sorteó con semilla fija una muestra estratificada por la ruta de $B1$ con $n_h = 25$ oraciones en `OBJ` ($N_{\text{OBJ}} = 106.002$; $W_{\text{OBJ}} = 0{,}834$) y $n_h = 25$ en `SUBJ` ($N_{\text{SUBJ}} = 21.123$; $W_{\text{SUBJ}} = 0{,}166$), restringida a un máximo de una oración por artículo y grupo de noticia. Para cada oración se construyó una referencia etiquetada honestamente como *silver* validada (`hybrid_llm_validated`) mediante un protocolo de cuatro pasos:

1. **Decisión humana a ciegas:** antes de ver cualquier sugerencia, el investigador decidió si la oración contenía hechos reportados ($T1$) y si presentaba valoración del autor ($T2$).
2. **Propuesta independiente de un agente externo:** un subagente de Claude (nunca el modelo Qwen empleado en $B$ y $C$) propuso marcas valorativas y una reescritura libre con *prompt* congelado sin conocer $T1/T2$; su acuerdo inicial en $T2$ con el investigador fue del $55{,}8\,\%$.
3. **Validación exhaustiva ítem a ítem:** de $8$ marcas propuestas por el agente, el investigador aceptó $7$, rechazó $1$ y añadió $28$ marcas propias. Al juzgar si el borrado puro bastaba ($T4$), respondió afirmativamente en $13$ casos y negativamente en $7$ (eligiendo $5$ versiones con sustitución de una segunda ronda y redactando $2$ por sí mismo). El resultado final se distribuyó en $23$ oraciones sin intervención, $13$ resolubles solo por borrado, $7$ que requieren sustitución y $7$ vacías (validador estructural: $44$ OK, $6$ AVISO, $0$ ERROR).
4. **Control de anclaje:** sobre un subconjunto de $10$ filas marcadas completamente a ciegas por el investigador antes de ver sugerencias, el F1 entre el control ciego y la referencia final alcanzó $0{,}730$, frente a $0{,}211$ entre el control y la propuesta del agente, con una tasa de borrado prácticamente idéntica ($10{,}7\,\%$ en control frente a $10{,}4\,\%$ en final). Esto demuestra que las referencias finales reflejan predominantemente el criterio del investigador y no un arrastre hacia el estilo del *LLM*.



**Inferencia estadística (D12d).** Toda métrica y diferencia pareada incorpora intervalos de confianza del $95\,\%$ mediante *bootstrap* percentil pareado ($10.000$ réplicas, semilla $38$), respetando la estructura de dependencia de cada conjunto: remuestreo por ejemplo en WNC, por artículo (`dep_cluster_id`) en MBBMD, por oración en CheckThat! (al carecer de identificador de artículo) y por grupo de noticia dentro de cada estrato en XL-Sum. En griego, las $2$ oraciones «Uncertain» se fijan en todas las réplicas para evitar mezclar métricas de dos y tres clases (§5.1).

---

## 5. Resultados

### 5.1 Desempeño del detector de subjetividad ($B1$)

La Tabla 5 y la Figura 6 (`F3_b1_checkthat.png`) presentan el rendimiento de $B1$ frente al *baseline* léxico (`TF-IDF` de caracteres + regresión logística) y frente a los resultados publicados en el tablero oficial de CheckThat! 2025 Task 1 bajo el mismo conjunto de prueba y evaluador.

**Tabla 5.** Macro-F1 oficial de $B1$ en el conjunto de prueba de CheckThat! 2025 Task 1 frente a *baselines* y equipos del laboratorio (IC 95 % por *bootstrap*).

| Archivo / Idioma | Tipo | $B1$ (mDeBERTa-v3) | TF-IDF + LogReg | $\Delta(B1 - \text{TF-IDF})$ | Baseline oficial | Mediana equipos | 1.º del lab (equipo) | Posición hipotética |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Multilingüe** | Mixto | **$0{,}699$** $[0{,}678;\; 0{,}721]$ | $0{,}510$ $[0{,}488;\; 0{,}532]$ | $+0{,}190$ $[0{,}160;\; 0{,}219]$ | $0{,}6390$ | $0{,}6692$ | $0{,}7550$ (TIFIN INDIA) | 7 / 14 |
| Árabe (`ar`) | Visto | **$0{,}643$** $[0{,}611;\; 0{,}673]$ | $0{,}525$ $[0{,}494;\; 0{,}557]$ | $+0{,}118$ $[0{,}076;\; 0{,}159]$ | $0{,}5133$ | $0{,}5416$ | $0{,}6884$ (CEA-LIST) | 2 / 13 |
| Alemán (`de`) | Visto | **$0{,}775$** $[0{,}726;\; 0{,}820]$ | $0{,}557$ $[0{,}500;\; 0{,}612]$ | $+0{,}219$ $[0{,}154;\; 0{,}285]$ | $0{,}6960$ | $0{,}7366$ | $0{,}8520$ (SmolLab_SEU) | 4 / 15 |
| Inglés (`en`) | Visto | **$0{,}726$** $[0{,}672;\; 0{,}778]$ | $0{,}460$ $[0{,}414;\; 0{,}511]$ | $+0{,}267$ $[0{,}194;\; 0{,}336]$ | $0{,}5370$ | $0{,}7178$ | $0{,}8052$ (QU-NLP) | 10 / 23 |
| Italiano (`it`) | Visto | **$0{,}762$** $[0{,}712;\; 0{,}809]$ | $0{,}426$ $[0{,}388;\; 0{,}469]$ | $+0{,}336$ $[0{,}270;\; 0{,}399]$ | $0{,}6941$ | $0{,}7139$ | $0{,}8104$ (XplaiNLP) | 5 / 14 |
| Griego (`gr`)* | *Zero-shot* | **$0{,}516$** $[0{,}475;\; 0{,}554]$ | $0{,}286$ $[0{,}268;\; 0{,}310]$ | $+0{,}230$ $[0{,}182;\; 0{,}274]$ | $0{,}4159$ | $0{,}4492$ | $0{,}5067$ (AI Wizards) | 1 / 14 |
| Polaco (`pol`) | *Zero-shot* | **$0{,}623$** $[0{,}570;\; 0{,}676]$ | $0{,}358$ $[0{,}334;\; 0{,}384]$ | $+0{,}265$ $[0{,}210;\; 0{,}316]$ | $0{,}5719$ | $0{,}5763$ | $0{,}6922$ (CEA-LIST) | 6 / 14 |
| Rumano (`ro`) | *Zero-shot* | **$0{,}753$** $[0{,}687;\; 0{,}815]$ | $0{,}426$ $[0{,}406;\; 0{,}445]$ | $+0{,}327$ $[0{,}250;\; 0{,}398]$ | $0{,}6461$ | $0{,}7507$ | $0{,}8126$ (QU-NLP) | 7 / 14 |
| Ucraniano (`ukr`) | *Zero-shot* | **$0{,}584$** $[0{,}525;\; 0{,}642]$ | $0{,}505$ $[0{,}448;\; 0{,}565]$ | $+0{,}079$ $[-0{,}001;\; 0{,}157]$ | $0{,}6296$ | $0{,}6168$ | $0{,}6424$ (CSECU-Learners) | 10 / 14 |

*En griego, el evaluador oficial promedia tres clases por la presencia de 2 oraciones «Uncertain» en el oro; excluyendo esas 2 instancias (2 clases), $B1$ alcanza $0{,}780$ $[0{,}717;\; 0{,}837]$ frente a $0{,}6238$ del baseline oficial reproducido.

$B1$ supera al *baseline* `TF-IDF` en los nueve archivos —en ocho de ellos con intervalos de confianza ampliamente separados de cero y rozando el cero únicamente en ucraniano ($+0{,}079$ $[-0{,}001;\; 0{,}157]$)— y rebasa tanto al *baseline* oficial como a la mediana de los equipos participantes en $8$ de $9$ archivos. Resulta particularmente relevante la transferencia *zero-shot* al rumano ($0{,}753$, lengua romance no vista), que constituye el referente lingüístico más cercano al español dentro del *benchmark*. La posición hipotética (1.º de 14 en griego, 2.º de 13 en árabe y 7.º de 14 en el multilingüe) debe leerse únicamente como referencia contextual, pues los equipos participantes pudieron emplear datos externos, traducción o *LLM*.

**Efecto metodológico de las 2 oraciones «Uncertain» en griego.** Dado que el conjunto de prueba griego incluye dos instancias con etiqueta «Uncertain» que un clasificador binario nunca predice ($F1 = 0$ en la tercera clase), un *bootstrap* estándar sin restricción genera réplicas en las que ambas oraciones quedan excluidas, haciendo saltar abruptamente la métrica de tres a dos clases y produciendo un intervalo artificialmente bimodal ($[0{,}474;\; 0{,}806]$). Mantener fijas ambas instancias en cada réplica elimina la mezcla de escalas y restituye el intervalo verdadero ($[0{,}475;\; 0{,}554]$).

**Transferencia *zero-shot* de $B1$ a MBBMD v2 (español).** Al proyectar $B1$ sobre la detección de manifestaciones de sesgo en prensa española (D12f), el rendimiento desciende de forma acusada: en el universo `train + test` obtiene un F1 de $0{,}128$ $[0{,}076;\; 0{,}173]$ sobre las marcas principales (precisión $0{,}073$ $[0{,}043;\; 0{,}102]$, *recall* $0{,}512$ $[0{,}333;\; 0{,}674]$) y un F1 de $0{,}332$ $[0{,}231;\; 0{,}404]$ sobre el objetivo complementario de cinco categorías (precisión $0{,}229$, *recall* $0{,}600$). Sobre el subconjunto `test` oficial aislado se observa el mismo patrón (F1 principal $0{,}153$ $[0{,}065;\; 0{,}206]$ con *recall* $0{,}647$; F1 complementario $0{,}360$ $[0{,}178;\; 0{,}478]$ con *recall* $0{,}689$). Esta asimetría entre *recall* moderado y precisión muy baja evidencia que $B1$ señala múltiples marcas de subjetividad en el sentido de CheckThat! que MBBMD no anota como manifestaciones de sesgo.

### 5.2 Rescate en inglés (WNC)

La Tabla 6 y la Figura 7 (`F4_wnc.png`) muestran el desempeño de las tres estrategias de rescate frente al *baseline* de identidad ($Y = X$) sobre el conjunto de prueba de WNC ($n = 1.000$), desagregando los pares compatibles con borrado puro ($n = 503$ en comparaciones pareadas) de aquellos en los que la referencia exige sustitución léxica.

**Tabla 6.** Resultados de rescate en WNC `test` ($n = 1.000$; pista principal `y_raw`, IC 95 % por *bootstrap*).

| Estrategia | SARI todos | edit-F1 todos | EM todos | SARI compatibles | edit-F1 comp. | SARI no comp. | SARI `y_audited` | Tasa `EDITED` (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Identidad ($Y=X$) | $31{,}8$ $[31{,}8;\; 31{,}9]$ | $0{,}000$ | — | $31{,}9$ $[31{,}8;\; 31{,}9]$ | $0{,}000$ | $31{,}8$ $[31{,}7;\; 31{,}9]$ | — | $0{,}0$ |
| **$A$ (`B2-Tag`)** | **$67{,}1$** $[65{,}4;\; 68{,}8]$ | **$0{,}640$** $[0{,}610;\; 0{,}670]$ | **$0{,}439$** $[0{,}408;\; 0{,}471]$ | **$92{,}8$** $[89{,}4;\; 95{,}5]$ | **$0{,}899$** $[0{,}873;\; 0{,}924]$ | **$47{,}4$** $[45{,}6;\; 49{,}2]$ | $67{,}1$ $[65{,}4;\; 68{,}8]$ | $81{,}0$ $[78{,}5;\; 83{,}4]$ |
| **$B$ (*LLM* borrado)** | $42{,}5$ $[40{,}9;\; 44{,}3]$ | $0{,}089$ $[0{,}069;\; 0{,}110]$ | $0{,}029$ $[0{,}019;\; 0{,}040]$ | $48{,}7$ $[44{,}0;\; 53{,}6]$ | $0{,}116$ $[0{,}084;\; 0{,}151]$ | $39{,}1$ $[37{,}5;\; 41{,}1]$ | $43{,}1$ $[41{,}4;\; 45{,}0]$ | $24{,}4$ $[21{,}7;\; 27{,}1]$ |
| **$C$ (*LLM* libre)** | $47{,}5$ $[45{,}9;\; 49{,}1]$ | $0{,}317$ $[0{,}289;\; 0{,}345]$ | $0{,}170$ $[0{,}147;\; 0{,}194]$ | $55{,}2$ $[52{,}7;\; 57{,}8]$ | $0{,}434$ $[0{,}391;\; 0{,}479]$ | $39{,}4$ $[37{,}9;\; 41{,}0]$ | $47{,}4$ $[45{,}9;\; 49{,}0]$ | $72{,}6$ $[69{,}9;\; 75{,}3]$ |

Todas las diferencias pareadas de SARI en WNC resultan estadísticamente concluyentes: $A - B = +24{,}6$ $[22{,}3;\; 26{,}8]$, $A - C = +19{,}6$ $[17{,}7;\; 21{,}5]$ y $B - C = -4{,}9$ $[-7{,}1;\; -2{,}8]$ (y en edit-F1: $A - B = +0{,}551$, $A - C = +0{,}322$, $B - C = -0{,}228$). Destacan tres resultados: (1) entrenado durante apenas $11$ minutos sobre pares de borrado, $A$ roza la perfección en los casos compatibles con borrado (SARI $92{,}8$, edit-F1 $0{,}899$) y supera a $C$ incluso en los pares no compatibles ($47{,}4$ frente a $39{,}4$) al localizar con mayor precisión la palabra sesgada; (2) $B$ se comporta de manera excesivamente conservadora, dejando intacto el $75{,}3\,\%$ $[72{,}6;\; 78{,}0]$ de las oraciones y acertando en exact match solo el $2{,}9\,\%$; y (3) la pista `y_audited` apenas altera los puntajes debido a la alta tasa de aprobación de $B5$ ($98{,}4\,\%$ a $99{,}1\,\%$ de cobertura).

### 5.3 Evaluación en español: MBBMD v2 y sistema integrado en XL-Sum

La Tabla 7 y la Figura 8 (`F5_espanol.png`) resumen la transferencia del rescate al español tanto en el *proxy* de prensa española (MBBMD v2) como en el sistema completo `B1 → A/B/C → B5` sobre la muestra estratificada de noticias de BBC Mundo (XL-Sum).

**Tabla 7.** Evaluación en español: MBBMD v2 (*proxy* D29, IC por artículo) y XL-Sum integrado (referencias *silver* CM02, IC por noticia dentro del estrato).

| Estrategia | MBBMD: cobertura de marcas | MBBMD: fuera de marcas (%) | MBBMD: intervenidas (%) | XL-Sum `SUBJ` ($n=25$): SARI | XL-Sum `SUBJ`: edit-F1 | XL-Sum total combinado: SARI | XL-Sum media estratos ($W_h$): SARI |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Identidad | — | — | $0{,}0$ | $25{,}3$ $[20{,}8;\; 28{,}7]$ | $0{,}000$ | $31{,}7$ $[31{,}0;\; 32{,}3]$ | $31{,}3$ $[30{,}4;\; 32{,}0]$ |
| **$A$ (`B2-Tag`)** | **$0{,}264$** $[0{,}148;\; 0{,}404]$ | **$1{,}31$** $[1{,}19;\; 1{,}42]$ | $42{,}8$ $[40{,}2;\; 45{,}6]$ | **$56{,}8$** $[44{,}5;\; 65{,}7]$ | $0{,}092$ $[0{,}032;\; 0{,}188]$ | **$61{,}7$** $[51{,}1;\; 67{,}5]$ | **$36{,}5$** $[34{,}4;\; 38{,}1]$ |
| **$B$ (*LLM* borrado)** | $0{,}019$ $[0{,}000;\; 0{,}056]$ | **$1{,}31$** $[0{,}87;\; 1{,}80]$ | $12{,}8$ $[10{,}8;\; 14{,}9]$ | $43{,}6$ $[33{,}6;\; 55{,}5]$ | $0{,}056$ $[0{,}016;\; 0{,}117]$ | $50{,}2$ $[41{,}0;\; 61{,}3]$ | $34{,}4$ $[32{,}6;\; 36{,}4]$ |
| **$C$ (*LLM* libre)** | $0{,}170$ $[0{,}054;\; 0{,}308]$ | $4{,}68$ $[3{,}90;\; 5{,}56]$ | $50{,}1$ $[47{,}0;\; 53{,}3]$ | $44{,}8$ $[31{,}8;\; 58{,}7]$ | **$0{,}144$** $[0{,}047;\; 0{,}280]$ | $50{,}2$ $[39{,}1;\; 62{,}5]$ | $34{,}6$ $[32{,}4;\; 36{,}9]$ |

En **MBBMD v2**, las diferencias pareadas muestran dos hallazgos firmes: (i) en cobertura de marcas, $A$ y $C$ superan con claridad a $B$ ($A - B = +0{,}245$ $[0{,}107;\; 0{,}400]$; $B - C = -0{,}151$ $[-0{,}303;\; -0{,}021]$), mientras que la ventaja de $A$ sobre $C$ ($+0{,}094$ $[-0{,}054;\; 0{,}263]$) no es estadísticamente concluyente; y (ii) en invasividad fuera de marcas, $C$ altera **$3{,}6$ veces más unidades no marcadas** que $A$ y $B$ ($A - C = -3{,}38$ $[-4{,}30;\; -2{,}58]$; $B - C = -3{,}37$ $[-4{,}26;\; -2{,}46]$).

En **XL-Sum integrado**, las tres estrategias superan holgadamente al *baseline* de identidad en el estrato `SUBJ` ($25{,}3$) y mantienen el mismo orden puntual en SARI ($A = 56{,}8 > C = 44{,}8 > B = 43{,}6$), aunque con $n = 25$ por estrato ninguna diferencia pareada alcanza significancia estadística ($A - B = +13{,}1$ $[-2{,}1;\; 26{,}0]$; $A - C = +11{,}9$ $[-2{,}1;\; 26{,}4]$; $B - C = -1{,}2$ $[-18{,}3;\; 16{,}4]$). En el estrato `OBJ` todos los sistemas copian la entrada (SARI $32{,}5$ $[31{,}9;\; 33{,}0]$, edit-F1 $0{,}000$), y en exact match total ponderado $A$ empata con identidad ($0{,}607$) ligeramente por encima de $B$ y $C$ ($0{,}594$).

**Paradoja metodológica de agregación en SARI estratificado (D30).** Reportar el SARI total de una muestra estratificada mediante estadísticas suficientes ponderadas (estimador combinado) produce un valor superior al de ambos estratos por separado (en $A$: $61{,}7 > 56{,}8$ en `SUBJ` y $> 32{,}5$ en `OBJ`). Esto no es un error de cálculo, sino una propiedad algebraica de SARI: como las copias de `OBJ` no realizan borrados, el componente `DELETE` combinado hereda casi íntegramente el desempeño de `SUBJ`, mientras que el componente `KEEP` queda dominado por las copias exactas de `OBJ`, que representan el $83{,}4\,\%$ de la población. En contraste, el edit-F1 combinado ($0{,}055$ en $A$) cae por debajo del estrato `SUBJ` ($0{,}092$) porque las oraciones `OBJ` que sí requerían intervención cuentan como omisiones. Por rigor estadístico, los resultados principales se presentan por estrato y el total se acompaña siempre de ambas agregaciones (combinado y media ponderada por $W_h$).

### 5.4 Resultados de la auditoría independiente ($B5$) y costo computacional

La auditoría $B5$ rechaza o marca como incierta menos del $6\,\%$ de las salidas editadas en todos los conjuntos:

* **WNC `test`:** de las salidas editadas, $B5$ marca como `REJECT` / `UNCERTAIN` a $4$ / $11$ de $810$ en $A$ ($1{,}9\,\%$), $12$ / $2$ de $244$ en $B$ ($5{,}7\,\%$) y $3$ / $6$ de $726$ en $C$ ($1{,}2\,\%$). Cinco de los $12$ rechazos de $B$ corresponden exclusivamente a eliminación de negación.


* **MBBMD v2:** se registran $13$ `REJECT` / $1$ `UNCERTAIN` de $753$ ediciones en $A$, $12$ / $0$ de $212$ en $B$ ($5{,}7\,\%$) y $4$ / $2$ de $882$ en $C$. Destaca que casi todos los rechazos en prensa española se disparan por la regla determinista de **negación aislada**: $12$ de $13$ en $A$, $5$ de $12$ en $B$ y $4$ de $4$ en $C$, confirmando empíricamente el riesgo planteado en el diseño (§1.2).


* **XL-Sum `SUBJ`:** sobre $8$, $11$ y $12$ ediciones de $A$, $B$ y $C$, se producen respectivamente $0$, $1$ y $1$ rechazos.



En términos de **costo computacional**, todo el cómputo pesado del proyecto (entrenamiento de $B1$ y $A$, selección en `dev`, inferencias oficiales en `test` y auditoría $B5$) sumó **$4{,}39\;\text{h}$** en una GPU RTX PRO 4000 Blackwell, equivalentes a unos **$2{,}50\;\text{USD}$** a tarifa de $0{,}57\;\text{USD/h}$ (sin incluir tiempo de servidor inactivo). En inferencia sobre `test`, la brecha operativa es de dos órdenes de magnitud: $A$ procesa cada oración en menos de $0{,}01\;\text{s}$, frente a aproximadamente $1{,}1\;\text{s}$ en $B$ y $1{,}4\;\text{s}$ en $C$ *(latencias sujetas a verificación final contra celda 5.5a antes de la maquetación)*.

---

## 6. Discusión

*(Nota de iteración: esta sección recoge el análisis empírico de errores, hallazgos metodológicos, limitaciones y consideraciones éticas derivados de los artefactos congelados; las reflexiones adicionales del autor se integrarán directamente en esta estructura en la siguiente iteración).*

### 6.1 Análisis cuantitativo y cualitativo de errores

El muestreo aleatorizado con semilla dentro de categorías predefinidas permitió diagnosticar seis mecanismos concretos de fallo que explican los resultados numéricos de la Sección 5:

**1. Desfase sistemático $+1$ en la estrategia $B$ (D26).** El hallazgo más revelador del contraste $A$ frente a $B$ reside en la localización exacta de las eliminaciones sobre los pares compatibles de WNC `test` (Tabla 8). Mientras $A$ borra la unidad léxica exacta de la referencia en el $92{,}3\,\%$ $[89{,}9;\; 94{,}7]$ de sus $483$ eliminaciones (y nunca cae en posición $+1$), $B$ acierta la unidad exacta únicamente en el $19{,}9\,\%$ $[13{,}7;\; 27{,}8]$ de sus $186$ borrados, desplazando **$22{,}0\,\%$ $[15{,}2;\; 30{,}6]$ hacia la palabra inmediatamente posterior** y $57{,}0\,\%$ hacia otras posiciones. Un ejemplo ilustrativo es *«nighy is well known for…»*, donde la referencia elimina *«well»* pero $B$ elimina *«known»*. Este comportamiento ya se había manifestado en `dev` (E07: $38$ de $114$ borrados en posición $+1$ frente a solo $15$ exactos) y se declaró formalmente antes de abrir `test`. Aunque no se realizó una intervención causal para confirmar su mecanismo interno, la hipótesis principal es un desalineamiento de un paso entre la representación numerada del *prompt* y la secuencia de acciones en la plantilla compacta F1 (sin índice repetido en la salida).

**Tabla 8.** Distribución posicional de las acciones `DELETE` respecto a la referencia en pares compatibles de WNC `test` (D26, IC 95 %).

| Estrategia ($n$ de `D`) | Posición exacta (%) | Desfase $+1$ (%) | Desfase $-1$ (%) | Otra posición (%) |
| --- | --- | --- | --- | --- |
| **$A$ (`B2-Tag`, $n = 483$)** | **$92{,}3$** $[89{,}9;\; 94{,}7]$ ($446$) | $0{,}0$ $[0{,}0;\; 0{,}0]$ ($0$) | $1{,}0$ $[0{,}2;\; 2{,}0]$ ($5$) | $6{,}6$ $[4{,}5;\; 8{,}9]$ ($32$) |
| **$B$ (*LLM* borrado, $n = 186$)** | $19{,}9$ $[13{,}7;\; 27{,}8]$ ($37$) | **$22{,}0$** $[15{,}2;\; 30{,}6]$ ($41$) | $1{,}1$ $[0{,}0;\; 2{,}4]$ ($2$) | $57{,}0$ $[44{,}9;\; 67{,}1]$ ($106$) |

**2. Sobre-intervención, cambios de mayúsculas e inserciones en $C$ (D19).** La libertad generativa de $C$ introduce modificaciones espurias que penalizan su precisión fuera de marcas. En MBBMD v2, $143$ de las $882$ oraciones editadas por $C$ solo alteran mayúsculas ($423$ unidades), y $C$ inserta en total $1.286$ unidades nuevas no presentes en el original (en WNC: $4$ oraciones solo de mayúsculas y $351$ unidades insertadas; en XL-Sum `SUBJ`: $14$ unidades insertadas). Además, en el estrato `SUBJ` de XL-Sum, $C$ modifica $3$ de las $6$ oraciones en las que la referencia no requería intervención. Contabilizar estos cambios aparte evita confundir normalización superficial con neutralización real.

**3. Cuello de botella en el enrutamiento de $B1$ en español.** En el sistema integrado sobre XL-Sum, el principal techo de rendimiento no reside en el rescatador sino en el clasificador de entrada: el **$32{,}0\,\%$ $[16{,}0;\; 52{,}0]$** de las oraciones enviadas por $B1$ a la ruta `OBJ` ($8$ de $25$: $7$ resolubles por borrado y $1$ por sustitución, como *«La tradicional danza…»*, donde la referencia suprime *«tradicional»*) requería intervención. Como las copias `OBJ` no ingresan a rescate, ningún editor posterior puede recuperar esa pérdida (en la población ponderada, $39{,}3\,\%$ $[24{,}6;\; 55{,}3]$ de las oraciones candidatas requiere intervención). Paralelamente, en el estrato `SUBJ`, la referencia interviene el $76{,}0\,\%$ $[60{,}0;\; 92{,}0]$ de las oraciones, mientras que los rescatadores solo editan entre el $32\,\%$ y el $48\,\%$, reflejando una sub-edición sistémica al transferir desde el inglés.

**4. Límites de la auditoría $B5$ y fragilidad sintáctica del borrado en español.** Aunque la regla de negación de $B5$ interceptó eficazmente inversiones de polaridad, la implicación direccional $X \models Y$ detecta contradicciones o información fabricada, pero no omisiones ni degradación morfosintáctica local. En español, $A$ suprime adecuadamente adjetivos valorativos (*«perfecta»*, *«indignantes»*), pero también produjo cortes agramaticales —como reducir la locución *«por supuesto»* a *«por»*— que superaron la auditoría NLI. Esto corrobora que $B5$ funciona como red de seguridad contra contradicciones, no como certificador de fluidez ni de neutralidad.

**5. Artefacto de $ADD > 0$ en estrategias de borrado puro (D12k).** Aunque $A$ y $B$ tienen prohibido insertar tokens por construcción, su subcomponente `ADD` de SARI no es nulo (en WNC `test`, $29{,}92$ para $A$ y $2{,}89$ para $B$; en XL-Sum `SUBJ`, $6{,}18$ para $A$). La causa es estructural: al suprimir una palabra intermedia, sus vecinas izquierda y derecha quedan adyacentes y conforman nuevos bigramas y trigramas ausentes en $X$, que SARI contabiliza como adiciones correctas cuando coinciden con la referencia. Documentar este fenómeno evita interpretaciones erróneas sobre la integridad de la garantía $Y \subseteq X$.

### 6.2 Síntesis estratégica: qué paradigma elegir

Los resultados empíricos convergen hacia una conclusión práctica clara: en tareas locales y bien acotadas de edición mínima, **un codificador especializado pequeño ($A$, 280M parámetros, $11$ minutos de ajuste fino) supera de manera amplia a un *LLM* generalista de 7B en *few-shot* ($B$ y $C$)** en eficacia, precisión posicional, baja invasividad y eficiencia operativa ($> 100\times$ más rápido). Por el contrario, imponer borrado estricto sobre un *LLM* mediante decodificación guiada por plantilla sin índice explícito en la salida ($B$) resulta desaconsejable en su configuración actual por su conservadurismo extremo y su desfase posicional $+1$, mientras que liberar al *LLM* ($C$) aumenta el alcance en sustitución léxica a costa de multiplicar la invasividad fuera de objetivo. En consecuencia, el mayor retorno de inversión para un despliegue en español no está en reemplazar $A$ por un editor más complejo, sino en mejorar la sensibilidad de $B1$ en español y ampliar los datos de entrenamiento/evaluación en dicho idioma.

### 6.3 Limitaciones

Las conclusiones de este estudio están acotadas por cinco grupos de limitaciones explícitas:

* **Tamaño y naturaleza de la evaluación en español:** la muestra integrada de XL-Sum consta de $25$ oraciones por estrato (intervalos amplios sin diferencias concluyentes entre $A/B/C$) y emplea referencias *silver* validadas por un único investigador (CM02), lo que podría introducir afinidad estilística hacia los *LLM* pese al resultado favorable del control de anclaje ($F1 = 0{,}730$ frente a $0{,}211$). A su vez, MBBMD v2 es un *proxy* léxico no exhaustivo sin oraciones reescritas de referencia.


* **Transferencia lingüística y comparación de estrategias completas:** $A$ fue entrenado exclusivamente en inglés (WNC) y $B/C$ utilizan ejemplos en inglés aplicados a prensa española (R06). Asimismo, $A$, $B$ y $C$ difieren simultáneamente en arquitectura, supervisión y formato de salida, por lo que las diferencias medidas corresponden a estrategias completas y no al efecto aislado de la restricción (R09).


* **Cobertura del constructo y unidad de análisis:** al operar sobre oraciones aisladas sin filtro de modalidad ($B4$), contexto de párrafo ni resolución de correferencia, el sistema no descarta pronósticos redactados en tono neutro, no evalúa sesgo de cobertura o selección entre noticias y no mide veracidad externa.


* **Alcance estadístico y de comparación externa:** los intervalos *bootstrap* no aplican corrección por comparaciones múltiples; en CheckThat! el remuestreo por oración puede subestimar la varianza ante correlación intra-artículo; y las posiciones frente a equipos de CheckThat! 2025 son hipotéticas.


* **Reproducibilidad por semilla única:** cada modelo supervisado se entrenó una sola vez con semilla $38$ sin reentrenamiento completo de confirmación (D31), y la ejecución en distintas GPU no es determinista bit a bit (la segmentación SaT varió en $1\text{–}2$ oraciones por partición al cambiar de GPU).



### 6.4 Consideraciones éticas

Un sistema orientado a remover lenguaje subjetivo en noticias conlleva tres riesgos éticos específicos que deben gestionarse antes de cualquier uso frente a lectores finales:

1. **Ilusión de objetividad o verdad verificada:** presentar una condensación «rescatada» puede inducir al usuario a creer que las oraciones supervivientes son hechos comprobados o completamente neutrales. Como se formalizó en la Tabla 1, una afirmación falsa redactada sin adjetivos valorativos pasará como `OBJ`, y la selección misma de qué hechos publicar puede responder a sesgo editorial de agenda. Toda interfaz derivada debe declarar explícitamente que el sistema solo atenúa carga valorativa local y **no verifica veracidad**.


2. **Distorsión silenciosa del sentido:** eliminar marcadores de negación o atenuadores legales (p. ej., *«presuntamente»*) puede transformar una imputación en una acusación falsa o invertir un desmentido oficial. Aunque $B5$ mitiga la eliminación aislada de negaciones, su cobertura sobre omisiones sutiles es incompleta, lo que hace inadecuado un uso autónomo sin supervisión editorial o trazabilidad visible de los tokens suprimidos.


3. **Asimetrías de transferencia lingüística y editorial:** entrenar clasificadores y editores con normas de neutralidad enciclopédica en inglés (Wikipedia) y prensa de regiones específicas (prensa española en MBBMD, inglés/árabe/europeo en CheckThat!) puede trasladar sesgos culturales y estilísticos al evaluar prensa latinoamericana, penalizando modismos o giros locales válidos.



---

## 7. Conclusiones, reproducibilidad y trabajo futuro

### 7.1 Conclusiones

Respondiendo directamente a las cinco preguntas de investigación planteadas:

1. **Detección ($B1$):** el ajuste fino multilingüe de `mDeBERTa-v3-base` sobre CheckThat! 2025 alcanza un desempeño competitivo ($0{,}699$ en el test multilingüe, superando al *baseline* oficial y a la mediana de los equipos en $8$ de $9$ archivos, con transferencia destacada al rumano $0{,}753$), pero muestra una transferencia débil hacia las marcas de sesgo de MBBMD v2 ($F1 = 0{,}128$) debido a la divergencia de constructos y a la no exhaustividad de las marcas.


2. **Estrategia $A$ frente a $B$:** bajo la misma garantía matemática de borrado estricto ($Y \subseteq X$), el etiquetador supervisado $A$ supera abrumadoramente al *LLM* restringido $B$ tanto en inglés (SARI $67{,}1$ frente a $42{,}5$; acierto posicional $92{,}3\,\%$ frente a $19{,}9\,\%$) como en cobertura de marcas en español ($0{,}264$ frente a $0{,}019$), debido al conservadurismo y al desfase $+1$ de $B$.


3. **Estrategia $B$ frente a $C$:** con el mismo *LLM* de 7B, permitir edición libre ($C$) mejora la eficacia frente al borrado restringido ($B$) en WNC ($+4{,}9$ puntos SARI) y en cobertura en MBBMD ($+0{,}151$), pero a costa de multiplicar la intervención fuera de marcas ($4{,}68\,\%$ frente a $1{,}31\,\%$) e introducir inserciones y cambios innecesarios de mayúsculas.


4. **Estrategia $A$ frente a $C$:** en inglés, $A$ supera claramente a $C$ incluso en los pares que exigen sustitución ($+19{,}6$ puntos SARI global); en español, $A$ iguala o supera puntualmente a $C$ siendo $3{,}6$ veces menos invasivo y más de cien veces más rápido, aunque las diferencias en XL-Sum no alcanzan significancia estadística con $n = 25$.


5. **Efecto del sistema integrado en español:** el enrutamiento de $B1$ constituye el cuello de botella dominante, al dejar pasar sin intervención el $32{,}0\,\%$ de las oraciones clasificadas como `OBJ` que requerían edición según las referencias *silver*, limitando el techo alcanzable por cualquier rescatador posterior.



### 7.2 Reproducibilidad y gestión de artefactos

El proyecto se ejecutó mediante un cuaderno único organizado en etapas secuenciales (`E01–E10`) con reinicio de *kernel* entre fases y registro completo en manifiestos con verificación criptográfica (`sha256`) de datos, código y configuración. La reproducibilidad está respaldada por tres evidencias verificadas: (i) la recuperación de los pesos públicos de $B1$ y $A$ desde Hugging Face (revisiones `6836d6de` y `28f6f1b9`) reproduce exactamente archivos y puntajes; (ii) la etapa `E10` recalcula todas las métricas desde las predicciones congeladas coincidiendo con `E09`; y (iii) las tablas y figuras se regeneran idénticas byte a byte en ejecuciones independientes.

Como aportación práctica de ingeniería de reproducibilidad (decisión D34), al comprobar que la huella del código en Python 3.12 incluye los *docstrings* y que documentar las funciones tras la ejecución habría invalidado las claves de caché obligando a reentrenar, se implementó un mecanismo de huella canónica basado en el *bytecode* resuelto sin *docstrings*, verificado mediante un *script* independiente (`infra/verificar_d34.py`) que certifica que la limpieza documental no alteró la lógica ejecutada.

### 7.3 Trabajo futuro

Las líneas de continuación más prometedoras retoman los módulos recortados del alcance inicial y atacan directamente los cuellos de botella identificados:

* **Fortalecimiento del español y del enrutamiento ($B1$):** construir un conjunto de prueba en español de mayor tamaño (incluyendo prensa colombiana y evaluación humana ciega de preservación de significado) y evaluar sistemáticamente estrategias *translate-train* y *translate-test* frente a la transferencia *zero-shot*.


* **Corrección del desfase en borrado con *LLM* y cascada híbrida:** diagnosticar y corregir el desfase $+1$ de $B$ (probando formatos con anclaje explícito de índice en la generación o ajuste fino ligero tipo LoRA), e investigar una cascada híbrida que aplique $A$ por defecto y escale a sustitución controlada ($C$) solo cuando el auditor detecte verbos cargados o ruptura sintáctica.


* **Ampliación del alcance lingüístico:** incorporar un filtro de modalidad *realis/irrealis* ($B4$) cuando existan *benchmarks* suficientes en español, evaluar ventanas de contexto de párrafo para $B1$ y el rescate, añadir contraste con arquitecturas adicionales (XLM-R) y multi-semilla (D31), y explorar la descontextualización por correferencia en entornos orientados a usuario final.



---

## 8. Referencias

*(Listado base estructurado para portar a `references.bib` en la iteración de LaTeX; los campos editoriales pendientes de publicación reciente quedan señalados para verificación en Overleaf).*

* Alva-Manchego, F., Martin, L., Scarton, C., y Specia, L. (2019). EASSE: Easier Automatic Sentence Simplification Evaluation. En *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP): System Demonstrations*, pp. 49–54.
* Antici, F., Galassi, A., Ruggeri, F., Korre, K., y Torroni, P. (2024). NewsSD-ENG: A Corpus for Subjectivity Detection in News Articles. *[Completar datos editoriales exactos en `.bib`]*.
* Berg-Kirkpatrick, T., Burkett, D., y Klein, D. (2012). An Empirical Investigation of Statistical Significance in NLP. En *Proceedings of the 2012 Joint Conference on Empirical Methods in Natural Language Processing and Computational Natural Language Learning (EMNLP-CoNLL)*, pp. 995–1005.
* Conneau, A., Khandelwal, K., Goyal, N., Chaudhary, V., Wenzek, G., Guzmán, F., Grave, E., Ott, M., Zettlemoyer, L., y Stoyanov, V. (2020). Unsupervised Cross-lingual Representation Learning at Scale. En *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL)*, pp. 8440–8451.
* Dror, R., Baumer, G., Shlomov, S., y Reichart, R. (2018). The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing. En *Proceedings of the 56th Annual Meeting of the Association for Computational Linguistics (ACL)*, pp. 1383–1392.
* Efron, B., y Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall/CRC.
* Field, C. A., y Welsh, A. H. (2007). Bootstrapping Clustered Data. *Journal of the Royal Statistical Society: Series B (Statistical Methodology)*, 69(3), 369–390.
* Geng, S., Josifoski, M., Peyrard, M., y West, R. (2023). Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning. En *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 10932–10952.
* Guo, C., Pleiss, G., Sun, Y., y Weinberger, K. Q. (2017). On Calibration of Modern Neural Networks. En *Proceedings of the 34th International Conference on Machine Learning (ICML)*, pp. 1321–1330.
* He, P., Gao, J., y Chen, W. (2023). DeBERTaV3: Improving DeBERTa using ELECTRA-Style Pre-Training with Gradient-Disentangled Embedding Sharing. En *International Conference on Learning Representations (ICLR)*.
* Kauf, C., y Ivanova, A. A. (2023). A Better Way to Evaluate Masked Language Models: Pseudo-Log-Likelihood Scoring Revisited. En *Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (ACL)*, pp. 925–935.
* Koehn, P. (2004). Statistical Significance Tests for Machine Translation Evaluation. En *Proceedings of the 2004 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 388–395.
* Mallinson, J., Severyn, A., Malmi, E., y Garrido, G. (2020). FELIX: Flexible Text Editing Through Tagging and Insertion. En *Findings of the Association for Computational Linguistics: EMNLP 2020*, pp. 1244–1255.
* Malmi, E., Krause, S., Rothe, S., Mirylenka, D., y Severyn, A. (2019). Encode, Tag, Realize: High-Precision Text Editing. En *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)*, pp. 5054–5065.
* Mosbach, M., Andriushchenko, M., y Klakow, D. (2021). On the Stability of Fine-tuning BERT: Misconceptions, Explanations, and Strong Baselines. En *International Conference on Learning Representations (ICLR)*.
* Pryzant, R., Diehl Martinez, R., Dass, N., Kurohashi, S., Jurafsky, D., y Yang, D. (2020). Automatically Neutralizing Subjective Bias in Text. En *Proceedings of the AAAI Conference on Artificial Intelligence*, 34(01), 480–489.
* Rodrigo-Ginés, F. J., Carrillo-de-Albornoz, J., y Plaza, L. (2024; 2026a; 2026b). *[Completar títulos exactos de la serie MBBMD / MBBMD v2 en `.bib`]*.
* Ruggeri, F., et al. (2025). Overview of the CLEF-2025 CheckThat! Lab Task 1 on Subjectivity in News Articles. *CEUR Workshop Proceedings*, Vol-4038, paper 51 *(junto con los reportes de equipos ganadores citados en la Tabla 5: CEA-LIST, TIFIN INDIA, QU-NLP, SmolLab_SEU, XplaiNLP, AI Wizards y CSECU-Learners)*.
* Salazar, J., Liang, D., Nguyen, T. Q., y Kirchhoff, K. (2020). Masked Language Model Scoring. En *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL)*, pp. 2699–2712.
* Scholak, T., Schucher, N., y Bahdanau, D. (2021). PICARD: Parsing Incrementally for Constrained Auto-Regressive Decoding from Language Models. En *Proceedings of the 2021 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 9895–9901.
* Spinde, T., Plank, M., Krieger, J.-D., Ruas, T., Gipp, B., y Aizawa, A. (2021). Neural Media Bias Detection Using Distant Supervision With BABE - Bias Annotations By Experts. En *Findings of the Association for Computational Linguistics: EMNLP 2021*, pp. 1166–1177.
* Wardle, C., y Derakhshan, H. (2017). *Information Disorder: Toward an Interdisciplinary Framework for Research and Policy Making*. Council of Europe Report DGI(2017)09.
* Wiebe, J., Wilson, T., Bruce, R., Bell, M., y Martin, M. (2004). Learning Subjective Language. *Computational Linguistics*, 30(3), 277–308.
* Willard, B. T., y Louf, R. (2023). Efficient Guided Generation for Large Language Models. *arXiv preprint arXiv:2307.09702*.
* Xu, W., Napoles, C., Pavlick, E., Chen, Q., y Callison-Burch, C. (2016). Optimizing Statistical Machine Translation for Text Simplification. *Transactions of the Association for Computational Linguistics (TACL)*, 4, 401–415.
* Zhang, T., Kishore, V., Wu, F., Weinberger, K. Q., y Artzi, Y. (2020). BERTScore: Evaluating Text Generation with BERT. En *International Conference on Learning Representations (ICLR)*.



---

## Anexo. Síntesis comparativa de trazabilidad (decisiones y resultados clave)

Con el propósito de preservar transparencia total sin duplicar tablas extensas, la Tabla A1 concentra únicamente los contrastes comparativos y parámetros congelados críticos para auditar las conclusiones del artículo.

**Tabla A1.** Contraste pareado resumido (IC 95 %) y trazabilidad de artefactos congelados.

| Dimensión / Contraste | Métrica | $A - B$ | $A - C$ | $B - C$ | Fuente congelada |
| --- | --- | --- | --- | --- | --- |
| **WNC todos ($n=999\text{–}1000$)** | SARI | $+24{,}6$ $[22{,}3;\; 26{,}8]$ | $+19{,}6$ $[17{,}7;\; 21{,}5]$ | $-4{,}9$ $[-7{,}1;\; -2{,}8]$ | `E10 wnc_pares.csv` |
| **WNC todos** | edit-F1 | $+0{,}551$ $[0{,}517;\; 0{,}584]$ | $+0{,}322$ $[0{,}288;\; 0{,}355]$ | $-0{,}228$ $[-0{,}261;\; -0{,}194]$ | `E10 wnc_pares.csv` |
| **WNC compatibles ($n=503$)** | SARI | $+44{,}1$ $[38{,}5;\; 49{,}7]$ | $+37{,}6$ $[33{,}4;\; 41{,}2]$ | $-6{,}5$ $[-11{,}8;\; -1{,}3]$ | `E10 wnc_pares.csv` |
| **MBBMD v2 (`train+test`)** | Cobertura marcas | $+0{,}245$ $[0{,}107;\; 0{,}400]$ | $+0{,}094$ $[-0{,}054;\; 0{,}263]$ | $-0{,}151$ $[-0{,}303;\; -0{,}021]$ | `E10 mbbmd_pares.csv` |
| **MBBMD v2 (`train+test`)** | Fuera marcas (%) | $-0{,}01$ $[-0{,}53;\; 0{,}45]$ | $-3{,}38$ $[-4{,}30;\; -2{,}58]$ | $-3{,}37$ $[-4{,}26;\; -2{,}46]$ | `E10 mbbmd_pares.csv` |
| **XL-Sum `SUBJ` ($n=25$)** | SARI | $+13{,}1$ $[-2{,}1;\; 26{,}0]$ | $+11{,}9$ $[-2{,}1;\; 26{,}4]$ | $-1{,}2$ $[-18{,}3;\; 16{,}4]$ | `E10 xlsum_pares.csv` |
| **XL-Sum `SUBJ` ($n=25$)** | edit-F1 | $+0{,}036$ $[-0{,}031;\; 0{,}129]$ | $-0{,}052$ $[-0{,}131;\; 0{,}034]$ | $-0{,}088$ $[-0{,}224;\; 0{,}025]$ | `E10 xlsum_pares.csv` |

---

Cuando revises este borrador, compárteme tus ideas preliminares para la **Sección 6 (Discusión)** (y si tienes a mano las licencias de `T1_datos.md` y la latencia verificada de la celda `5.5a`) para integrarlas con precisión antes de pasar a la maquetación final en LaTeX (`acmart`).
