# MASTER_PLAN — Proyecto NLP · Fase 1

**Versión:** 1.0 — handoff operativo (30 de noviembre de 2026). Arquitectura aprobada; las propuestas y decisiones pendientes conservan su estado. La ejecución de cada etapa requiere autorización expresa.
**Estado:** arquitectura conceptual A/B/C aprobada en conversación; implementación no iniciada.
**Entorno:** VS Code (Remote-SSH) + Jupyter Notebook único en pods de RunPod; repo Git en el volumen persistente con respaldo en GitHub privado (D09 rev., 2026-12-01). Hasta esa fecha: extensión oficial Google Colab y Git local.
**Etapa inicial:** E00 (verificación operativa breve; no reabrir la arquitectura).

## 0. Cómo usar este archivo

Este archivo es la fuente de verdad **operativa** que se entrega al agente para iniciar E00. No sustituye las instrucciones académicas originales. El agente debe leerlo antes de cada sesión y antes de cambiar una etapa. Las decisiones aprobadas no se reinterpretan por iniciativa del agente. El estado, evidencias y pendientes se actualizan durante el trabajo; el alcance, método, hipótesis, criterios, modelos, datos y protocolo experimental solo cambian con aprobación explícita. Toda incertidumbre se identifica, no se rellena por inferencia.

Estados de decisiones: **APROBADA** (decisión expresa del investigador), **PROPUESTA** (diseño recomendado que requiere autorización), **PENDIENTE** (evidencia o decisión necesaria), **FUERA** (no ejecutar). Estados de etapas: `PENDIENTE`, `EN_CURSO`, `BLOQUEADA`, `LISTA_PARA_REVISION`, `APROBADA`. Ninguna etapa inicial se declara ejecutada. Los parámetros sugeridos aquí no son resultados ni valores optimizados.

### 0.1 Fuentes y resolución de conflictos

| Fuente | Función |
|---|---|
| `references/Entrega_1.pdf` (secciones 2, 3, 4, 5 y 6) | Propuesta académica original, problema, antecedentes, metodología y limitaciones. Histórica respecto al alcance revisado. |
| `references/Pre_implementacion.md` (instrucciones iniciales, feedback y checkpoint) | Instrucciones del profesor, comentarios sobre Entrega 1, antecedentes de diseño. |
| `references/check_2.md` (feedback y checkpoint congelado) | Antecedentes de arquitectura y justificación de bloques. Su checkpoint NO es el vigente: fue sustituido por decisiones posteriores. |
| Este `MASTER_PLAN.md`, tras aprobación | Especificación de implementación, acuerdos actualizados y seguimiento. |

**Nota E00 (2026-12-01):** las referencias realmente disponibles difieren de esta tabla; ver D15. `check_22.md` reúne instrucciones del profesor, feedback de Entrega 1 y el checkpoint antiguo (marcado como viejo, no vigente).

Las secciones marcadas viejas, borrador o referencia no son instrucciones. Los checkpoints originales conservan B4, atribución, variantes de Fase 2 y garantías sobrestimadas; no deben reactivarse. Si aparece una contradicción que no esté resuelta expresamente, citar las fuentes y fragmentos, explicar impacto, priorizar opciones, recomendar una y esperar autorización antes de ejecutar la parte afectada. No establecer una jerarquía rígida para resolver contradicciones por cuenta propia. Las licencias de los datasets del diseño vigente fueron revisadas y autorizadas por el investigador; registrar procedencia y licencia sin reabrir su evaluación legal salvo evidencia nueva.

### 0.2 Protocolo del agente (obligatorio)

1. Leer este archivo, estado actual, registro de decisiones, pendientes y diff local. Consultar referencias originales solo cuando sea necesario comprobar una instrucción o justificación.
2. Antes de una etapa autorizada, indicar objetivo, tareas, dependencias, celdas, criterios de aceptación y coste/riesgos. No implementar una etapa distinta. Si falta una decisión metodológica, presentar opciones y esperar aprobación.
3. Implementar en el notebook único, en celdas numeradas y modulares. Ejecutar en orden, observar salidas, corregir errores de código dentro del diseño aprobado. No inventar resultados, tiempos, versiones, tamaños de datasets o ejecución.
4. Mostrar evidencia proporcional a la tarea (tests, tablas, métricas, salidas intermedias, artefactos). Si el agente no tiene acceso al kernel, pedir al investigador ejecutar celdas específicas y entregar sus salidas; no simular ejecución ni marcar como validado.
5. Detenerse ante contradicciones, cambios de método/alcance, operaciones costosas no autorizadas, errores que comprometan validez o riesgos de pérdida de datos. Puede proponer, no modificar unilateralmente. Evitar nuevas técnicas/modelos/experimentos con beneficio marginal.
6. Al terminar: revisar contra requisitos aprobados y fuentes originales relevantes; listar desviaciones, pruebas y limitaciones; actualizar evidencia/estado a `LISTA_PARA_REVISION`; detenerse para aprobación expresa. Tras aprobación, marcar `APROBADA`, guardar artefactos durables, hacer commit Git local y registrar el identificador del commit (puede anotarse en el siguiente commit para evitar autorreferencia). No hacer push sin instrucción. No sobrescribir cambios ajenos ni resetear trabajo. No avanzar automáticamente a otra etapa sin autorización.
7. En cada respuesta sustancial: detalle primero, **resumen ejecutivo al final** con estado/progreso, resultados, riesgos/bloqueos, recomendaciones priorizadas (P0 bloqueante, P1 metodológica, P2 optimización), cambios propuestos y preguntas, siguiente paso y estado del commit si aplica. Omitir apartados vacíos. Preguntas breves y concretas, agrupadas solo cuando sean independientes.

## 1. Alcance y glosario vigente

### 1.1 Objetivo científico

Implementar y comparar tres estrategias de rescate mediante clasificación de subjetividad y edición textual a nivel de oración, orientadas a conservar contenido factual reportado reduciendo contenido subjetivo. La motivación de largo plazo es extracción de aserciones factuales verificables, pero **la Fase 1 mide una aproximación mediante subjetividad y neutralización**: no demuestra detección exhaustiva de modalidad, verificabilidad ni factualidad. Una oración objetiva según B1 no necesariamente describe un evento ocurrido ni un hecho verdadero. Una oración subjetiva puede contener hechos que deben preservarse.

La pregunta experimental principal es cómo varían eficacia de edición, fidelidad, fluidez, restricciones estructurales y coste entre A, B y C. Se comparan sistemas completos con diferente supervisión, no se identifica causalmente el efecto aislado del tipo de arquitectura neuronal. B/C también difieren en la representación de salida, además de su restricción de edición. No presuponer que algún flujo es superior.

| Concepto | Definición y límite |
|---|---|
| Subjetividad (`OBJ`/`SUBJ`) | Etiquetas operativas del benchmark CheckThat! Task 1; no equivalen a veracidad, sesgo general, realis/irrealis o presencia/ausencia de hechos. |
| Contenido factual reportado | Información que el texto presenta como afirmación sobre el mundo o acto declarativo; conservar su alcance, negación, atribución e incertidumbre originales cuando corresponda. No verificarla externamente. |
| Verificabilidad | Posibilidad de contrastar una afirmación con evidencia. Motivación, no una capacidad medida directamente por B1. |
| Veracidad | Correspondencia con la realidad externa. Fuera de alcance. |
| Realis/irrealis | Modalidad lingüística de eventos ocurridos/existentes frente a hipotéticos/proyectados; no se implementa un clasificador de modalidad ni se promete su filtrado sistemático. |
| Neutralización | Reducción del lenguaje subjetivo/evaluativo por edición local. WNC usa NPOV de Wikipedia; MBBMD mide manifestaciones de sesgo en prensa, no exactamente la misma tarea. |
| Rescate | Edición con el objetivo de preservar el contenido factual reportado; puede resultar en copia, edición, vacío o fallo. B5 no certifica verdad ni neutralidad. |
| Borrado estricto | Y es subsecuencia ordenada de unidades léxicas completas de X; no adición, sustitución, reordenamiento ni duplicación. No garantiza significado. |

**APROBADA:** no se incorpora una evaluación humana ciega adicional de las salidas de A/B/C. Se mantiene la propuesta previa de una pequeña muestra integrada con referencias revisadas antes de generar las salidas, pendiente de concretar en E03; no confundir ambas actividades. Si el investigador decide no revisar referencias tampoco, solicitar aprobación del uso de proxies únicamente y limitar las conclusiones. No introducir nuevos protocolos de evaluación humana por iniciativa propia.

**APROBADA:** se conserva el enfoque experimental B1 → rescate A/B/C → B5; el sistema trabaja con oraciones individuales, sin procesamiento de noticias completas ni condensación final de artículos. Se utiliza Colab para cómputo y un notebook en VS Code. Se elimina B4, regla 1A/filtro de atribución, destilación B0, traducción automática, flujo D, resolución de correferencia, ablación contextual y análisis de sesgo de cobertura/agenda. No añadir clasificadores de factualidad/veracidad ni usar FACT IberLEF/TAGFACT/ClaimBuster como benchmarks obligatorios. No crear corpus masivos ni entrenar LLM. Mantener los ejemplos de negaciones, pronósticos y atribución como análisis cualitativo de limitaciones, no como un módulo encubierto.

### 1.2 Casos de comportamiento y límites (ejemplos, no predicciones)

| Entrada X | Conducta esperada / riesgo |
|---|---|
| El ministerio firmó el decreto. | Si B1 predice OBJ, Y=X en todos los flujos. |
| El incompetente ministro firmó el decreto. | Si SUBJ, A/B/C intentan conservar el hecho eliminando valoración; éxito se mide, no se presupone. |
| El alcalde despilfarró 500 millones. | A/B no pueden sustituir «despilfarró» por «gastó»; conservar X puede ser más fiel que borrar el verbo. C puede sustituir si se preserva el hecho reportado. Una copia fiel no equivale a neutralización exitosa. |
| El ministerio no publicó el contrato. | No eliminar «no». Un borrado estructuralmente válido puede invertir el sentido. |
| El Banco Central proyectó una inflación del 4 %. | No convertir un pronóstico atribuido en un hecho consumado. |
| Según testigos, el vehículo circulaba en contravía. | No descartar por anonimato ni borrar la atribución para volverla afirmación directa. |
| El ministerio firmará el decreto. | Puede pasar por B1 como OBJ; limitación conocida al no existir B4. |
| El ministro firmó el decreto, lo que agravará el déficit. | No se garantiza poda irrealis; no entrenar ni prometer una capacidad no medida. |

## 2. Arquitectura y contratos

```text
                            Oración X
                                |
                 B1: mDeBERTa sequence classifier
                     OBJ / SUBJ + scores
                       /                 \
              OBJ -> Y = X             SUBJ
                       |                 |
                       |      compuerta única; mismo X
                       |      /           |          \
                       | A: B2-Tag   B: B2-LLM    C: B3
                       | mDeBERTa    Qwen 7B      mismo Qwen
                       | KEEP/DELETE máscara      texto editado
                       |      \        /              |
                       | reconstrucción Python        |
                       |          |                   |
                       +----------+-------------------+
                                  |
                    B5: auditoría independiente
                                  |
                  Resultados separados para A, B, C
                intactas / editadas / vacías / fallidas
                                  |
                   Comparación unitaria e integrada
```

No hay cascada ni fallback entre flujos. B1 se calcula una vez y el enrutamiento se comparte. Para cada oración original se conserva un resultado por flujo, con identificador, estado y ruta; no concatenar ni elegir el mejor Y. Evaluación aislada de A/B/C omite B1 deliberadamente y registra `routing=direct`; evaluación integrada usa B1. Las salidas OBJ se copian literalmente; no ejecutar los rescatadores para ellas. B5 se aplica a resultados no vacíos, incluidos los intactos, reportando estos por separado; vacíos y fallos no se ocultan.

| ID | Modelo | Entrada y salida | Técnica |
|---|---|---|---|
| B1 | `microsoft/mdeberta-v3-base` | X → OBJ/SUBJ, logits y scores | Fine-tuning supervisado, sequence classification, CheckThat! 2025 Task 1. |
| B2-Tag / A | `microsoft/mdeberta-v3-base` (checkpoint distinto de B1) | X + unidades léxicas → máscara K/D de N posiciones → Y | Fine-tuning supervisado, token classification, WNC compatible con borrado. |
| B2-LLM / B | `Qwen/Qwen2.5-7B-Instruct` congelado | X + unidades léxicas indexadas → máscara K/D de N posiciones → Y | Few-shot + `LogitsProcessor` de acciones restringidas; reconstrucción determinista compartida con A. |
| B3 / C | mismo checkpoint Qwen que B | X → texto mínimamente editado o vacío explícito | Few-shot, greedy, sin fine-tuning; sustitución/reparación local permitida sin añadir hechos. |
| B5 | NLI multilingüe congelado (candidato `MoritzLaurer/mDeBERTa-v3-base-mnli-xnli`) | X,Y → auditoría y métricas | Controles deterministas y NLI; BERTScore y PPPL MarIA-large complementarios. |

Las revisiones exactas de modelos/tokenizadores y paquetes se verifican y fijan en E01/E04 antes de ejecutar. B1 y A pueden compartir arquitectura base, no pesos fine-tuned ni datasets. XLM-R no se entrena por defecto (reducción propuesta aceptada conceptualmente en el esquema más reciente); si fuera necesario como baseline académico, proponer cambio. No generar clases `REALIS`, `MIXTA` ni usar B1 como sustituto directo de B4.

### 2.1 Contrato de tokenización compartida A/B

**PROPUESTA a congelar en E02:** tokenización léxica única, no los subtokens del modelo como unidades de edición. Unidades con texto, posición y offsets en X; política explícita y reproducible para puntuación, espacios, guiones, apóstrofes, cifras, tildes y Unicode. Alinear subtokens mediante `word_ids()` o mecanismo equivalente verificado. Usar una decisión por unidad completa; ignorar tokens especiales, padding y subtokens no supervisados según política fija. No borrar partes de palabras. No truncar silenciosamente: registrar casos demasiado largos y decidir tratamiento con evidencia de longitudes. Reconstruir en código con una única función para A/B; no introducir palabras, no reordenar ni duplicar; declarar normalización de espacios/puntuación y comprobarla contra el contrato. Para `OBJ`, devolver X sin normalizar. Con máscara todo K, preferir copia exacta de X. Las decisiones de puntuación no pueden ocultar ediciones nuevas. Tests unitarios verifican índices originales, máscara y texto final.

### 2.2 B2-LLM: especificación del LogitsProcessor aprobado

No generar directamente la oración restringida. El modelo genera una secuencia de N acciones K/D, una por unidad de X; la función compartida reconstruye Y. Se debe comprobar en el tokenizer real que los dos símbolos/IDs elegidos son distintos, no especiales y utilizables sin ambigüedad en el contexto del prompt. Mostrar el texto segmentado e indexado en el prompt y ejemplos con la misma representación; no permitir explicaciones ni razonamiento textual como salida.

**PROPUESTA técnica:** en cada paso contar únicamente los tokens generados después del prefijo de entrada (no inferir longitud por caracteres ni por tokens del prompt). Mientras k<N, enmascarar todo el vocabulario excepto los dos IDs de acción, incluido EOS; al llegar a N, permitir exclusivamente EOS. `max_new_tokens=N+1`; generación greedy (`do_sample=False`, `num_beams=1`), inicialmente batch 1. Gestionar EOS/pad y cualquier procesador de generación incompatible sin alterar la restricción. Verificar exactamente N acciones válidas + EOS y reconstruir por índices. No «reparar» máscaras incompletas ni convertir fallos en salidas vacías. Si N=0, tratar explícitamente antes de generación. Si todos los logits válidos no son finitos o la generación falla, registrar fallo. Registrar checkpoint, configuración y hash del prompt. Validar integración real con Qwen cuantizado, no solo un mock.

**Pruebas obligatorias:** una unidad, palabras repetidas, subtokens, tildes/Unicode, signos, números, conservación total, eliminación total, eliminación de posiciones intermedias/contiguas, prohibición de EOS prematuro, tokens ajenos, longitud incorrecta, entrada larga y fallo simulado. A/B deben tener 100% de cumplimiento estructural en salidas válidas; cualquier violación es fallo técnico, no resultado semántico. La tasa de fallos se reporta sobre todas las entradas. No afirmar ausencia de alucinaciones semánticas por esta garantía.

### 2.3 B3: contrato de edición mínima

Mismo objetivo semántico y casos few-shot de desarrollo que B (adaptados al formato). Misma revisión, cuantización, tokenizer y estrategia greedy. Permitir borrado, sustitución léxica o reparación gramatical mínima; no alterar hechos, entidades, cifras, negaciones, grado de certeza ni atribución. No inventar datos. Definir protocolo explícito y comprobable de salida vacía y formato de respuesta en desarrollo; texto extra, truncamiento o salida inválida son fallos, no vacíos. No imponer límite de distancia de edición arbitrario. No ajustar prompts con test. Registrar los prompts y ejemplos exactos en celdas/configuración, congelarlos antes de test.

### 2.4 B5: auditoría, no juez de verdad

| Control | Rol |
|---|---|
| Máscara/subsecuencia (A/B), identidad (OBJ) | Obligatorio y determinista; incumplimiento = fallo estructural. |
| Distancia de edición normalizada | Mide intensidad de edición; no mide fidelidad. Denominador y unidad fijos antes de test. |
| NLI (premisa X, hipótesis Y) | Puntajes de entailment/neutral/contradiction de checkpoint independiente; verificar `id2label`. No comprueba que todos los hechos se mantengan ni que la subjetividad desaparezca. |
| BERTScore | Complementario; elegir encoder adecuado a idioma y registrar versión. X–Y como similitud/fidelidad aproximada; Y–R si hay referencia y se reporta como métrica distinta. |
| PPPL | MarIA-large (`PlanTL-GOB-ES/roberta-large-bne`, candidato) congelado solo en ES; cálculo masked-LM con política de subtokens/normalización documentada. No usar este checkpoint para inglés. No equivale a corrección gramatical. |

**PROPUESTA:** B5 conserva salidas y marca advertencias probabilísticas; inicialmente no rechaza automáticamente por NLI/BERTScore/PPPL. Si se propone un umbral, calibrar con desarrollo independiente, justificar y aprobar antes del test, con aplicación uniforme. No usar B1 para medir exclusivamente el éxito de sus propias intervenciones ni realimentar/corregir A/B/C a partir de B5. No métricas compuestas opacas ni NER adicional por defecto. Separar métricas sobre todas las entradas, editadas, intactas, vacías y fallidas; NLI/PPPL para vacío o fallo = no aplicable, con denominadores explícitos. No transformar baja confianza en descarte automático. B5 puede detectar contradicción probable, no fidelidad exhaustiva o veracidad externa.

## 3. Datos: contrato, procedencia, particiones

El uso derivado significa reutilizar anotaciones y capacidades existentes con transformaciones transparentes, no inventar nuevas etiquetas semánticas ni generar corpus masivos. Nunca mezclar train/dev/test. Conservar dato original, ID de origen, idioma, split, grupo/artículo si existe, texto exacto y etiquetas nativas. Distinguir anotación original, máscara derivada, referencia humana, referencia derivada y predicción. Registrar versiones, fuentes, checksums o revisiones, esquema real, recuentos y exclusiones. Los tamaños siguientes son reportados por documentos/fuentes, NO conteos observados del pipeline.

| Dataset | Función vigente | Límites y verificaciones |
|---|---|---|
| CheckThat! 2025 Task 1 | Train/dev/test oficiales de B1; ~14.025 oraciones en 9 idiomas según Entrega 1; sin español | Verificar archivos, labels, idiomas y particiones. No entrenar con idiomas reservados para test. Comparar con resultados publicados solo bajo protocolo comparable. |
| WNC (Wiki Neutrality Corpus) | A: entrenamiento y dev solo con pares compatibles con borrado; A/B/C: evaluación en el mismo test | Corpus inglés de Wikipedia, no prensa. Subconjunto de una palabra reportado 53.803/700/1.000 train/dev/test; universo exacto a aprobar tras auditoría. Referencias humanas de edición NPOV, no garantía de contenido factual. |
| MBBMD v2 | Evaluación ES zero-shot de los rescatadores y transferencia indirecta de B1 | 100 artículos, 2.348 oraciones reportadas (1.231 train, 529 test, 588 control). No entrenar ni ajustar prompts/umbrales con test. Usar marcas de lenguaje cargado/adjetivos subjetivos verificadas en archivos. No equiparar ausencia de esas marcas a OBJ de CheckThat! ni tomar borrado de spans como neutralización humana. |
| XL-Sum ES | Muestra pequeña para evaluación integrada (~100 oraciones, objetivo de planificación) | No tiene etiquetas propias del proyecto. Selección reproducible, referencias revisadas por investigador, evitar ajuste sobre test. Preparar oraciones de muestra, no implementar pipeline de noticias. |
| BABE | Opcional, solo si una hipótesis no queda cubierta | No se implementa como obligatorio. Verificar esquema si se autoriza; no asumir categorías o referencias inexistentes. |

No traducir. MBBMD y XL-Sum se usan en español nativo; entrenamiento B1 y A no utiliza español de esos corpus. Las licencias de los datasets vigentes fueron confirmadas por el investigador. Registrar fuentes exactas y condiciones de redistribución, sin volver a decidir licencias por cuenta del agente.

### 3.1 WNC: preparación de supervisión

1. Inspeccionar archivos crudos y sus splits originales; verificar alineación entre X y referencia R. Conservar texto original y normalizado (si aplica) sin sobrescribir.
2. Aplicar la misma tokenización a X y R. Comprobar si R es subsecuencia ordenada de X. Aceptar pares compatibles para entrenar A y derivar máscara posicional. No convertir sustituciones o adiciones en simples borrados. Distinguir pares identidad de ediciones; definir tratamiento de identidad y negativos tras E02 para evitar colapso a KEEP.
3. Detectar alineaciones ambiguas con palabras repetidas; fijar desempate determinista y registrar tasa/efecto o excluir casos ambiguos según política aprobada. Conservar máscara, índices y razón de exclusión. Verificar reconstrucción de R bajo normalización aprobada.
4. Auditar duplicados o solapamiento entre splits; no reorganizar particiones oficiales sin propuesta aprobada. Calcular retención por split, balance KEEP/DELETE, longitud y distribución de ediciones, proporción identidad, casos ambiguos. No inventar porcentajes. El 38% citado en Entrega 1 es un resultado empírico de una estrategia de borrado de una palabra, no techo matemático ni tasa real de pares filtrados. No excluir sesgo demográfico/ruido por registro si no hay etiqueta verificable (porcentajes de tipos de sesgo proceden de muestra de 500 pares en la Entrega 1).
5. Test A/B/C sobre mismo universo WNC congelado **antes** del entrenamiento final y selección de prompts; reportar universo total elegido, subconjuntos compatibles e incompatibles con borrado. Si se usa solo el subconjunto oficial de una palabra, decirlo: «test completo» significa completo de ese universo, no todo WNC. No ajustar con test ni excluir ejemplos después de observar desempeño.

### 3.2 MBBMD y muestra integrada

MBBMD: localizar las anotaciones reales de `Word_choice/labelling` y `Subjective_qualifying_adjectives` (nombres a verificar); mapear spans/expresiones a offsets y unidades léxicas con reglas explícitas; auditar coincidencias múltiples, solapamientos, ausentes o ambiguas. No inferir localizaciones sin evidencia; reportar exclusiones y denominadores. En C, alinear X con Y de manera determinista y documentar cómo contar sustituciones como intervención; distinguir eliminación literal de edición de una marca. Token-F1 de borrado/intervención frente a marcas es proxy, no métrica de fidelidad ni referencia de frase reescrita. No presentar SARI/EM contra una frase derivada como métrica gold. B1 sobre MBBMD: únicamente transferencia indirecta de detección de manifestaciones seleccionadas, con mapeo y nombre explícitos; no afirmar evaluación equivalente a CheckThat!.

XL-Sum: definir antes de test muestreo, tamaño real, IDs, textos, grupos de artículo y guía humana. Separar ejemplos de desarrollo de test por artículo cuando sea posible. Si se usa un LLM para borrador de referencias, el investigador revisa y corrige las referencias antes de generar salidas A/B/C; no usar el mismo juez como evidencia única. No se solicita una revisión humana ciega adicional de las salidas reales, expresamente descartada. La revisión previa de referencias es una propuesta pendiente de confirmar en E03; si se descarta, el agente debe proponer una evaluación integrada descriptiva basada en proxies, sin atribuirle evidencia humana de eficacia. Anotar si hay contenido factual, necesidad de intervención, referencia(s) razonables o vacío, preservación de hechos/negación/atribución/cautela y fluidez; criterios mínimos, no corpus masivo. Congelar referencia y criterios antes de evaluar. Una muestra de conveniencia o de un solo anotador tiene limitaciones; no alegar consenso ni representatividad nacional. XL-Sum de BBC Mundo no sustituye una muestra de prensa colombiana; esta sugerencia del profesor no se incorpora por defecto. Si no se aprueban referencias revisadas, declarar que la evaluación integrada queda limitada a proxies y registrar esa decisión antes del test. No bloquear el proyecto por una evaluación humana ciega que ha sido descartada.

## 4. Protocolo experimental

### 4.1 Preguntas de investigación

- B1: desempeño de detección de subjetividad en el benchmark nativo y comportamiento de transferencia indirecta a ES.
- A vs B: dos maneras de decidir K/D (encoder supervisado y LLM few-shot con decodificación restringida), con contrato de salida/reconstrucción igual; diferente modelo y supervisión.
- B vs C: mismo LLM y condiciones comparables; contraste de máscara/borrado estricto frente a texto de edición mínima. No atribuir toda diferencia exclusivamente a la restricción (también cambia representación).
- A vs C: comparación de estrategias de extremo a extremo, no ablation causal.
- Integrado: efectos del enrutamiento B1 y preservación/edición en ES.

### 4.2 Métricas y baselines

| Evaluación | Principales | Complementarias / límites |
|---|---|---|
| B1 CheckThat! | Macro-F1, precisión/recall/F1 por clase, matriz de confusión, resultados por idioma | Accuracy, PR-AUC y ROC-AUC si hay scores, Brier/ECE si se afirma calibración; reportar protocolo. Baselines: mayoría y TF-IDF + regresión logística, mismos splits y sin ajuste con test. Comparar literatura ganadora solo si splits y escenario son equivalentes. |
| A/B/C WNC | SARI, Exact Match, edit-level F1 y Token-F1 cuando la definición es aplicable | Identidad Y=X como baseline; evaluar todos los mismos IDs y subconjuntos compatibles/no compatibles. Registrar normalización y variante de SARI con una referencia; no confundir EM con equivalencia semántica. |
| A/B/C MBBMD | F1 de intervención/DELETE sobre marcas léxicas verificadas; cobertura de marcas | Reportar por fenómeno, tasa de intervención fuera de marcas y alineación ambigua. Referencias parciales, no gold de frase. |
| Integrada ES | Éxito de edición frente a referencias revisadas si se aprueban; proxies de fidelidad y tasas de intactas/editadas/vacías/fallidas | Desagregar por ruta OBJ/SUBJ y tipo de caso; NLI/BERTScore/PPPL complementarios. No usar B1 como juez único. |
| Todas | Cumplimiento estructural A/B; coste de entrenamiento e inferencia; cobertura y fallos | Tiempo, GPU/RAM, precisión/quantización, longitud/batch, número de ejemplos y versiones; no mezclar tiempos bajo distinto hardware sin advertir. |

Definiciones a congelar en E03: qué cuenta como intervención, tokenización de métricas, cálculo de edit-F1 (posicional; adiciones/sustituciones de C no se confunden con borrado puro), umbrales de B1, manejo de divisiones por cero y política de vacíos/fallos. En comparaciones pareadas conservar mismos IDs/inputs, no eliminar casos fallidos; reportar métricas no definidas con denominador y cobertura. Informar métricas sobre todos los casos cuando proceda y sobre subconjuntos editados. Para vacío, no asignar un NLI artificialmente alto; para fallo técnico, no usar como neutralización correcta. No optimizar por métricas de similitud aisladas. No crear métrica compuesta sin hipótesis/justificación aprobada.

**PROPUESTA:** IC bootstrap pareado al 95% (por artículo si hay grupos; por ejemplo si son independientes) para diferencias de métricas primarias, semilla fija y número de réplicas aprobado antes de test. En una muestra pequeña, reportar amplitud de IC y limitaciones. Si se usa muestreo WNC/XL-Sum por presupuesto, congelar IDs y semillas antes de inferencia; reportar tamaño real y no elegir subset según resultados. No extrapolar a todo el corpus sin diseño de muestreo justificable.

### 4.3 Configuración y entrenamiento

B1: partir de 2–4 épocas, LR 2e-5, batch efectivo 16–32 y max_length inicial 256 como **candidatos**, ajustados a longitudes, GPU y piloto; AdamW, validación y early stopping por métrica de desarrollo. No lanzar grid search grande por defecto. Para A: token classification, supervisión por unidad completa, pérdida en posiciones autorizadas, medir clase DELETE y KEEP, no accuracy sola; si desbalance excesivo, evaluar ponderación o sampling solo en dev con autorización. A y B deben conservar el mismo preprocesamiento de unidades; no imponer 256 tokens si rompe ejemplos sin política. Fine-tuning supervisado completo si cabe o ajuste parcial/PEFT como cambio propuesto si recursos lo requieren; no entrenar Qwen. No reutilizar pesos fine-tuned de B1 como A sin aprobación.

No prometer tiempos ni VRAM sin piloto. Qwen B/C: candidato 4-bit para Colab, mismo checkpoint/revisión, quantización y runtime; validar bitsandbytes y precisión real. Greedy y semillas ayudan, pero no garantizan reproducibilidad bit a bit en GPU. Registrar configuración y tolerancias. Seleccionar modelos/umbrales/prompts por dev, fijar hashes y no reoptimizar con resultados de test. Resultados exploratorios post-test se marcan como tales.

## 5. VS Code + Colab + notebook único

**Nota (D09 rev., 2026-12-01):** el runtime remoto pasó de Colab a RunPod: pods efímeros + volumen persistente `/workspace`, VS Code por Remote-SSH y control con `infra/pod.ps1`. Las menciones a Colab en §5.2–§5.4 se leen como «runtime remoto»; sus principios (rutas relativas, persistencia verificada, no inventar acceso, separar lo efímero de lo durable) no cambian. El flujo vigente está en D09 y en el README.

### 5.1 Estructura del repo local

```text
MASTER_PLAN.md
proyecto_nlp.ipynb
README.md
requirements.txt
.gitignore
infra/pod.ps1 # control del pod de RunPod (se ejecuta en el PC; D09 rev.)
references/   # originales, solo lectura
data/raw/     # archivos originales (no Git)
data/processed/
artifacts/models/
artifacts/predictions/
artifacts/metrics/
```

El profesor exige secciones Markdown (carga, preprocesamiento, modelado, evaluación y análisis), semillas, requirements/environment, README con estructura, instalación, ejecución, hardware y tiempo, rutas relativas y compartir pesos si el entrenamiento es costoso. No generar documentación paralela de gestión. README y requirements se completan con evidencia al cierre; los requisitos de revisión bibliográfica (mínimo siete artículos, ganadores CheckThat!, LaserTagger/Felix u otros pertinentes) se registran como pendiente académico, sin implementar esos modelos por obligación ni redactar un informe adicional aquí.

### 5.2 Separar local y remoto

El `.ipynb`, `MASTER_PLAN.md` y Git viven en el workspace local. La extensión oficial Google Colab permite seleccionar un runtime remoto como kernel del notebook local; el Python que corre allí no comparte automáticamente el filesystem local. No asumir que editar `requirements.txt` local lo instala en el kernel ni que guardar un archivo en `/content` lo persiste localmente. La sesión remota es temporal; el agente local no tiene necesariamente acceso al kernel o al filesystem remoto.

E01 debe probar conexión, ejecución de una celda, lectura/escritura local/remota explícita, transferencia y restauración de un artefacto; escoger un almacenamiento duradero autorizado (p.ej., Drive montado mediante extensión o descarga explícita), registrar su raíz y comprobar recuperación tras desconectar/reiniciar. Usar rutas relativas a un `PROJECT_ROOT`/`ARTIFACT_ROOT` configurado para cada runtime; no hardcodear rutas personales. Elegir una estrategia, no mantener clones divergentes. La extensión ofrece transferencia explícita y montaje de Drive; comprobar versión y permisos instalados. No instalar CLI/automatización adicional salvo necesidad comprobada. Si el agente no ejecuta celdas remotas, el investigador ejecuta las celdas costosas desde VS Code; el agente prepara y verifica las salidas proporcionadas. No inventar acceso.

Fuentes técnicas de referencia: [anuncio oficial Colab para VS Code](https://developers.googleblog.com/en/google-colab-is-coming-to-vs-code/), [repositorio/extensión oficial](https://github.com/googlecolab/colab-vscode), [guía de Colab y límites de runtime](https://colab.research.google.com/notebooks/pro.ipynb).

### 5.3 Diseño de celdas y ejecución progresiva

Secciones numeradas E01–E10 que mapean al plan. Cada bloque funcional con Markdown breve (propósito, dependencias, entradas/salidas y qué comprobar), seguido de celdas de definición de funciones, ejecución y resultados visibles. Una responsabilidad por celda, funciones cortas/reutilizables con parámetros explícitos, docstrings cuando ayuden; evitar clases/frameworks sin necesidad. Imports y configuración centralizados, funciones definidas antes de uso, sin variables mágicas ni reuso accidental de modelos/checkpoints. Dependencias explícitas; no ejecutar celdas posteriores a una etapa aún no aprobada. Tests pequeños visibles junto a la función. Para resultados extensos mostrar resumen y ejemplos, guardar tablas completas en archivos. Mantener outputs significativos sin volcar miles de líneas ni secretos.

**Ejecución:** desarrollo con CPU o GPU según necesidad; piloto pequeño antes de entrenamiento/inferencia extensa. Usar Colab GPU para entrenamiento, ejecutar modelos secuencialmente y liberar memoria al cambiar de etapa (evitar mantener B1, A, Qwen y B5 cargados a la vez). Qwen se carga una vez para B/C cuando sea práctico. Mostrar recuentos y tiempos reales. Tras cada etapa, probar dependencias desde kernel limpio usando artefactos aprobados y recálculo de operaciones ligeras; no reentrenar todo para validar cada etapa. Al final, comprobar ejecución de arriba a abajo en modo reanudación y una prueba de recomputación pequeña, sin estado oculto; si no puede ejecutarse todo, declarar exactamente qué no se ejecutó.

### 5.4 Persistencia híbrida

- Operaciones ligeras: recalcular cuando se necesiten. Costosas (descarga, procesamiento grande, entrenamiento, inferencia y métricas intensivas): persistir datos preparados, pesos/tokenizador, predicciones completas y resultados con metadatos; checkpoint periódico durante entrenamiento si procede.
- Parámetro central `force_recompute` por etapa/bloque, por defecto reutilizar solo artefactos completos y compatibles. La clave de compatibilidad incluye versión/hash de datos y split, preprocesamiento, configuración/semilla, modelo/revisión, versión de código pertinente y prompt si aplica; no usar únicamente existencia o fecha de archivo. Cambios invalidan dependientes. No mezclar runs incompatibles ni sobrescribir evidencia aprobada; usar ID de ejecución.
- Persistir en formato sencillo (Parquet/JSON, safetensors y archivos estándar HF) con manifiesto pequeño de ejecución. Escribir de forma segura, comprobar integridad y completar el manifiesto al final; evitar cache parcial presentada como completa. Registrar tiempo de cómputo real y distinguir cache hit de tiempo de ejecución. No subir grandes pesos/datasets a Git; registrar su ubicación durable y cómo recuperar. Proteger credenciales y claves.

### 5.5 Esquema común de resultados (propuesta)

Por entrada y flujo: `sample_id`, `dataset`, `split`, `language`, `group_id` si existe, `run_id`, `x`, `reference`/`reference_type` si existe, `b1_label`, `b1_scores`, `routing` (direct/OBJ/SUBJ), `flow`, `mask` (A/B cuando corresponda), `y`, `status` (intact/edited/empty/failed), `structural_ok`, `audit_scores`, `warning_codes`, `error_code`, `latency`, `model_revision`, `config_id`. Separar vacío intencional (`y=""`) de fallo (`y=null`); N/A distinto de cero. Preservar referencia original y metadatos aunque el resultado sea vacío/fallo. Esquema real y formato se congelan en E03, sin introducir dependencias innecesarias. Una fila por input/flujo/run, IDs únicos; asegurar joins 1:1 y mismo universo comparativo. B1 se guarda una sola vez y se enlaza con las tres salidas.

## 6. Hoja de ruta (etapas internas de la Fase 1)

Orden por riesgo, no por orden del diagrama. Cada etapa debe tener aprobación explícita, revisión de consistencia y commit local después de cierre. Los criterios de aceptación son verificables y proporcionales; no confundir funcionamiento técnico con éxito científico. Un resultado bajo es un resultado válido si protocolo se cumple.

| ID | Etapa | Dependencias | Estado inicial |
|---|---|---|---|
| E00 | Congelación operativa y decisiones iniciales | Ninguna | APROBADA (2026-12-01) |
| E01 | Entorno, Git y persistencia Colab | E00 | APROBADA (2026-12-01) |
| E02 | Auditoría y preparación de datos | E01 | PENDIENTE |
| E03 | Protocolo experimental, métricas y referencias | E02 | PENDIENTE |
| E04 | PoC de LogitsProcessor | E01–E03 | PENDIENTE |
| E05 | B1: baselines y entrenamiento | E01–E04 | PENDIENTE |
| E06 | A: entrenamiento y evaluación dev | E02–E05 | PENDIENTE |
| E07 | B/C: prompts y ejecución dev | E04–E06 | PENDIENTE |
| E08 | B5: auditoría y validación | E03–E07 | PENDIENTE |
| E09 | Integración y ejecución de test | E02–E08 | PENDIENTE |
| E10 | Análisis y reproducibilidad | E09 | PENDIENTE |

**E00 — Congelación.** Revisar el MASTER_PLAN contra acuerdos, definir IDs y alcance. Aprobar decisiones abiertas necesarias para iniciar E01 (almacenamiento, autonomía y etapas). No resolver parámetros que dependen de datos por especulación. Criterio: investigador aprueba plan inicial y se registran incertidumbres. Evidencia: decisiones fechadas y versión inicial Git. No escribir código de modelos.

**E01 — Entorno.** Crear esqueleto del repo, notebook único y secciones, Git/.gitignore, configuración y seeds (random, NumPy, torch CPU/CUDA), versiones iniciales, GPU/RAM/disco y disponibilidad real, rutas y persistencia. Verificar extensión Colab y lectura/escritura de artefactos. Criterio: celda de prueba ejecutada con evidencia, entorno identificable, archivo de prueba restaurado desde almacenamiento durable, estado reproducible tras reconexión. No entrenar. Mostrar tabla de versiones/hardware.

**E02 — Datos.** Descargar/inspeccionar CheckThat!, WNC, MBBMD y XL-Sum necesarios, registrar procedencia/splits/esquema e IDs; preparar WNC con tokenización/alineación compartida y verificar MBBMD spans. EDA propia: tamaños reales, clases/idioma/split, distribución de longitudes, frecuencias/n-gramas útiles, tasas de compatibilidad y exclusión; mostrar ejemplos de entrada/salida/máscara. Preparar muestra integrada sin consultar salidas de test. En E02 permitir solo inspección estructural, integridad, recuentos, distribuciones y compatibilidad determinista del test con reglas definidas sin sus ejemplos; no usar ejemplos ni etiquetas de test para diseñar reglas, prompts o seleccionar modelos. Mostrar ejemplos únicamente de train/dev. Si se necesita inspección específica de test para resolver un defecto de datos, documentar y consultar antes. Criterio: datos accesibles y versionados, no fugas detectadas sin resolver, recuentos y exclusiones auditables, tests de reconstrucción WNC sin violaciones; suficiente volumen de pares según evidencia y piloto propuesto (no umbral inventado). Si volumen insuficiente, detener y presentar opciones sin reactivar destilación.

**E03 — Protocolo.** Congelar universo de WNC/test, criterios de muestra humana, métricas y fórmulas, normalización, baselines, splits, IDs, comparabilidad, presupuesto de piloto, tratamiento de vacíos/fallos y semilla/IC. Preparar ejemplos few-shot exclusivamente de dev. Confirmar si se conserva la revisión previa de referencias integradas (no evaluación ciega de salidas); si se aprueba, congelar referencias antes del test; si no, congelar el protocolo descriptivo basado en proxies y sus límites. No añadir revisión humana de salidas A/B/C. Probar métricas con ejemplos mínimos (identidad, borrado, reemplazo, negación, vacío, fallo). Criterio: protocolo aprobado antes de test, resultados de pruebas manualmente comprobables, sin métricas que confundan gold y proxy.

**E04 — PoC crítico B.** Implementar tokenización/reconstrucción común y LogitsProcessor restringido de máscaras, tests de sección 2.2, cargar Qwen real con GPU y generar muestra dev pequeña. Criterio: 100% de salidas válidas cumplen N acciones y subsecuencia, errores diferenciados de vacíos, EOS correcto, evidencia de ejecución real y coste piloto. Si falla, no pasar a entrenamiento costoso; proponer solución o cambio explícito, no sustituir por generación textual libre.

**E05 — B1.** Baseline mayoría y TF-IDF/logreg; entrenar mDeBERTa sequence classification en CheckThat! train/dev, piloto y luego configuración aprobada, guardar checkpoint+tokenizer+config, dev macro-F1/por clase/idioma, umbral si procede calibrado solo en dev. Criterio: modelo restaura y produce scores/labels válidos; baselines comparables; resultados dev reales y errores visibles. Test queda reservado para E09. No exigir mejora arbitraria sobre baseline; si falla el objetivo metodológico, discutir.

**E06 — A.** Entrenar mDeBERTa token classification sobre WNC train compatible; verificar alineación de subtokens, pérdida y métricas por KEEP/DELETE, piloto y entrenamiento aprobado. Criterio: checkpoint recuperable, una acción por unidad, reconstrucción idéntica al contrato, métricas dev y análisis de casos de copia/borrado excesivo. No usar test para seleccionar configuración.

**E07 — B/C.** Establecer prompts con ejemplos dev pareados, B usa PoC aprobado, C usa edición mínima, ambos mismo Qwen/quantización/greedy; validar formatos, contabilizar fallos y tiempo. Criterio: prompts y parámetros congelados, salidas A/B/C dev con mismo ID y objetivo, evidencia de limitaciones. No entrenar Qwen ni elegir prompts usando test.

**E08 — B5.** Implementar controles deterministas, NLI y distancia; BERTScore/PPPL complementarios según presupuesto aprobado, idioma adecuado. Probar casos negación, omisión de cantidad, atribución, copia, vacío, edición válida; comprobar labels del NLI. Criterio: resultados interpretables, casos ilustrativos con predicciones reales, N/A y fallos preservados, controles estructurales funcionales, no circularidad. Sin umbral de rechazo probabilístico no aprobado.

**E09 — Integración/test.** Ejecutar B1 test oficial, A/B/C directos en WNC y MBBMD según protocolo, integrado XL-Sum con B1 y B5. Persistir filas completas por flujo; compartir enrutamiento; medir todos los inputs, intactas/editadas/vacías/fallidas. Criterio: mismos IDs y splits; checks 1:1, sin resultados perdidos, métricas reproducibles, recursos y tiempos registrados, ningún ajuste con test. Si surge error de código, conservar versión/resultados previos y justificar corrección antes de rerun; no escoger mejor corrida post hoc.

**E10 — Evaluación y reproducibilidad.** Comparación pareada A/B/C, tablas por subconjunto/idioma/ruta, costes y IC según protocolo, análisis de errores reales y limitaciones; comparar con literatura de CheckThat! solo si protocolo comparable. Verificar recuperación de checkpoints, reanudar desde kernel limpio y correr prueba pequeña de recomputación; documentar entorno/ejecución/hardware/tiempos en README/requirements. Criterio: notebook único legible y ejecutable con resultados, evidencias y rutas de recuperación; todas las etapas aprobadas o bloqueos declarados; no afirmar neutralidad, modalidad o veracidad no medida. Registrar requisitos académicos pendientes sin ampliar código.

## 7. Riesgos priorizados y controles

| ID | Riesgo | Prioridad | Control / etapa |
|---|---|---|---|
| R01 | WNC efectivo insuficiente o máscaras ambiguas | P0 | Medir retención y balance, prueba de reconstrucción, detener si inviable (E02). |
| R02 | LogitsProcessor incumple longitud/acciones | P0 | PoC real y tests antes de entrenar (E04). |
| R03 | Test ES no mide objetivo completo | P0 | MBBMD como proxy, referencias humanas separadas, no claims excesivos (E03/E09). |
| R04 | Fuga train/dev/test o ajuste post-test | P0 | Splits/IDs congelados, hashes y separación por grupo (E02/E03). |
| R05 | B5 premia identidad o pierde hechos implicados | P1 | Métricas desagregadas y evaluación de éxito independiente (E08/E10). |
| R06 | Transferencia idioma y dominio WNC/CheckThat!→ES | P1 | Reportar métricas separadas, no extrapolar (E09). |
| R07 | Runtime Colab temporal y agente sin acceso al kernel | P0 operativo | Probar transferencia/restauración, checkpoints durables, intervención humana si necesario (E01). |
| R08 | Sesgo a KEEP, vacíos o fallos confundidos | P1 | Dev por clase, identidad baseline, tasas y denominadores (E06/E09). |
| R09 | A/B y B/C diferencias múltiples | P1 | Interpretar comparación como estrategias completas, no causalidad aislada (E03/E10). |
| R10 | Irrealis puro o valoración residual puede pasar B1 | P1, limitación aceptada | Documentar casos, no reintroducir B4 (E10). |
| R11 | Presupuesto GPU insuficiente | P1 | Piloto, ajuste batch/config aprobado, carga secuencial y persistencia (E01/E04–E08). |
| R12 | Volumen RunPod como única copia de trabajo; costo por pods olvidados; saldo en $0 puede llevar a perder el volumen | P1 operativo | Push a GitHub al cerrar cada etapa; `pod stop` termina y verifica, `pod status`; saldo positivo; respaldo de pesos a decidir en E05 (D09 rev.). |

## 8. Decisiones y pendientes

| ID | Decisión | Estado |
|---|---|---|
| D01 | Solo Fase 1 A/B/C, sin B4, atribución, B0, traducción, D ni artículos completos. | APROBADA |
| D02 | B1 mDeBERTa + CheckThat!, A mDeBERTa + WNC, B/C mismo Qwen 7B sin fine-tuning; B usa máscara restringida + reconstrucción Python. | APROBADA |
| D03 | B5 independiente y evaluación individual/integrada; no usar clasificador como juez único. | APROBADA |
| D04 | Notebook único VS Code + Colab, modularidad, persistencia híbrida, aprobación por etapa y Git. Runtime: RunPod desde 2026-12-01 (ver D09). | APROBADA |
| D05 | Prioridad solidez metodológica y bajo esfuerzo si beneficio conceptual bajo; contradicciones y cambios requieren aprobación. | APROBADA |
| D06 | Licencias de datasets vigentes confirmadas por investigador; no traducciones. | APROBADA |
| D07 | Baselines mayoría/TF-IDF; un único transformer B1 por defecto; BABE opcional. | PROPUESTA; confirmación diferida a E03 (investigador, 2026-12-01) |
| D08 | B5 sin rechazo automático probabilístico inicial; BERTScore/PPPL complementarios; sin métrica compuesta obligatoria. | PROPUESTA para confirmar E03/E08 |
| D09 | **Rev. 2026-12-01** (sustituye la versión inicial del mismo día —Colab Pro + almacenamiento durable en el disco local + transferencia con la extensión Colab— porque Colab quedó sin GPU por una falla global): todo el trabajo vive en RunPod. Repo, notebook, datos y artefactos en el network volume `proyecto-nlp` (`ajy8bmcxxk`, EU-RO-1, 50 GB, STANDARD; montado en `/workspace`; proyecto en `/workspace/proyecto`). Pods efímeros Secure Cloud con imagen fija `runpod/pytorch:2.2.0-cu1281-torch2130-ubuntu2404`; GPU: la primera disponible en orden de precio entre RTX A4500, RTX 4000 Ada, RTX PRO 4000, L4, RTX PRO 4500 y RTX 4090 (≥ 20 GB, bf16 nativo, 0,25–0,89 USD/h). La GPU real se registra en cada run; la GPU de las etapas comparativas (B/C y test) se fija en E04/E07 para no mezclar hardware. VS Code y Claude Code trabajan dentro del pod por Remote-SSH; `infra/pod.ps1` (en el PC) crea y termina pods y mantiene el alias SSH `runpod`. Respaldo fuera de RunPod: repo privado de GitHub `santiandres33/proyecto-nlp` (código, notebook con salidas y MASTER_PLAN) con push al cerrar cada etapa o cuando el investigador lo indique; datos re-descargables con procedencia y checksums; respaldo de pesos a decidir en E05. Roles sin cambio: el investigador ejecuta las celdas con modelos y guarda el notebook; el agente edita, usa Git, hace solo comprobaciones ligeras sin modelos (nunca evidencia oficial) y lee las salidas del `.ipynb` guardado. Las etapas con GPU no se mezclan con otros runtimes. Persistencia y restauración se prueban en E01 (pod 1 → pod 2). | APROBADA (2026-12-01; rev. el mismo día) |
| D10 | Universo WNC exacto, política de identidad/ambigüedad, recuento efectivo, esquema MBBMD y sus exclusiones. | PENDIENTE E02 |
| D11 | Tokenización léxica, puntuación, normalización, formato/IDs K/D y EOS, revisión exacta de modelos. | PENDIENTE E02/E04 |
| D12 | Protocolo de métricas, muestra XL-Sum y decisión sobre revisión previa de referencias, IC bootstrap, presupuesto, selección de hiperparámetros. | PENDIENTE E03–E07 |
| D13 | Qué hacer ante copia/vacío y límites de intervención en casos sin núcleo factual; criterios de referencia si se aprueban y formato de C. | PENDIENTE E03/E07 (registrar, no introducir otro clasificador) |
| D14 | Excluir evaluación humana ciega adicional de las salidas reales A/B/C. No confundirla con revisión previa de referencias XL-Sum, pendiente E03. | APROBADA |
| D15 | Convenciones operativas: referencias = `Entrega_1.docx` + `check_22.md` (no se incorporan `Pre_implementacion.md` ni `check_2.md`); en E01 renombrar `referencias/` → `references/` y reemplazar `inicio.ipynb` (vacío) por `proyecto_nlp.ipynb`; IDs: E00–E10, Dxx, Rxx, `CMxx` para cambios metodológicos, `RUN_ID = <etapa>-<AAAAMMDD-HHMMSS>`; IDs de muestra derivados de IDs de origen (E02/E03). | APROBADA (2026-12-01) |

## 9. Registro de ejecución y cambios (actualizar sin burocracia)

**Última etapa aprobada:** E01 (2026-12-01). **Etapa activa:** ninguna; E02 `PENDIENTE` de autorización. **Último commit:** cierre de E01 (su identificador se anota en el siguiente commit; el anterior es `9ae8638`, cierre E00). **Artefactos:** `artifacts/e01_pruebas/E01-20261201-191148` (prueba de persistencia, en el volumen; no se versiona en Git). **Bloqueos:** ninguno. No se ha inspeccionado el archivo crudo de datasets, entrenado modelos ni ejecutado PoC.

Registro por etapa (una entrada breve, no documentos adicionales):

```text
Fecha / Etapa / Estado:
Tareas y celdas:
Evidencia y artefactos (ruta/run_id; resultados observados):
Criterios cumplidos / pendientes:
Contradicciones, riesgos o cambios propuestos:
Aprobación del investigador (si existe):
Commit / siguiente paso:
```

```text
Fecha / Etapa / Estado: 2026-12-01 / E00 / APROBADA
Tareas y celdas: lectura completa de MASTER_PLAN v1.0, Entrega_1.docx y check_22.md; inspección de workspace, Git, Python local y extensiones VS Code. Sin código ni celdas.
Evidencia y artefactos: Git 2.49.0 con identidad configurada; Python local 3.12.7 (Anaconda; no es el kernel del proyecto); extensión google.colab 0.9.7 (snippet de montaje de Drive, subida/descarga, terminal experimental, montaje del servidor experimental y desactivado) + Jupyter 2025.9.1; ~494 GB libres en disco local. El agente no tiene acceso al kernel Colab ni a /content.
Criterios cumplidos / pendientes: plan inicial aprobado; incertidumbres registradas. D09 y D15 resueltas; D07 diferida a E03. Pendientes empíricos de E01: transferencia de archivos grandes, persistencia de salidas en el .ipynb, GPU real asignada.
Contradicciones, riesgos o cambios propuestos: discrepancias de workspace resueltas por D09/D15 (raíz, referencias, nombre del notebook, Git, árbol local vs remoto). Nota para E04, sin efecto ahora: la sección histórica de check_22.md propone forzar prefijos de índice «i:» en la salida del LogitsProcessor contra el corrimiento posicional; §2.2 propone N acciones sin prefijo; se decidirá con evidencia en E04. Nota para E10: con almacenamiento local, compartir pesos (instrucción del profesor) requerirá un medio a decidir entonces.
Aprobación del investigador: 2026-12-01; recomendaciones aceptadas salvo D07 (a E03), almacenamiento local en lugar de Drive, Colab Pro y una sola referencia adicional (check_22.md).
Commit / siguiente paso: línea base 5ef22c5; cierre E00 en el commit siguiente. Siguiente: E01, pendiente de autorización.
```

```text
Fecha / Etapa / Estado: 2026-12-01 / E01 / EN_CURSO
Tareas y celdas: renombres de D15 (referencias/ → references/; inicio.ipynb vacío eliminado); .gitignore, README.md y requirements.txt (esqueletos); proyecto_nlp.ipynb con secciones 0–5 del profesor (1–5 solo títulos) y sección 0 = E01: 0.1 configuración (SEED=38 por decisión del investigador, RUN_ID, rutas, FORCE_RECOMPUTE), 0.2 semillas + prueba, 0.3 entorno, 0.4 persistencia + pruebas, 0.5 prueba de persistencia/transferencia (200 MiB), 0.6 restauración en servidor nuevo.
Evidencia y artefactos: notebook válido (nbformat) y sintaxis comprobada; prueba local no oficial con torch simulado: flujo positivo OK y byte alterado detectado. Pendiente la evidencia oficial en Colab. Código de la extensión 0.9.7: la descarga es archivo por archivo (con diálogo para guardar); la subida acepta carpetas y las deja en /content/<carpeta>.
Criterios cumplidos / pendientes: pendientes todos los criterios empíricos (celdas ejecutadas en Colab, tabla de entorno, restauración por checksum, salidas legibles desde el .ipynb guardado, tiempos de transferencia reportados por el investigador).
Contradicciones, riesgos o cambios propuestos: como la descarga es archivo por archivo, los artefactos de varios archivos (checkpoints) probablemente convenga empaquetarlos antes de descargarlos; se propondrá en E05/E06 con la evidencia de esta prueba.
Aprobación del investigador: autorización de E01 el 2026-12-01 (incluye la prueba de 200 MiB y SEED=38).
Commit / siguiente paso: cierre E00 = 9ae8638. Siguiente: ejecución del investigador según el protocolo de la sección 0.
Intento 1 (2026-12-01, run E01-20261201-050953, servidor 39795abf69f2), leído del .ipynb guardado: runtime SIN GPU (Auto Connect), 2 núcleos, 12,7 GiB RAM, 225,7 GiB de disco libre; Python 3.13.18, torch 2.14.1+cpu, transformers 5.22.1, datasets 4.8.5, accelerate 1.15.0, numpy 2.4.6, pandas 2.2.3, scikit-learn 1.6.1, bitsandbytes no instalado. Semillas OK; pruebas de persistencia OK; 200 MiB escritos + checksums en 1,5 s. Las 12 celdas se ejecutaron seguidas en el mismo servidor (contadores 1–12): sin descarga al PC (no existe artifacts/ local), sin servidor 2, 0.6c = FALLA (servidor_distinto=False). No es un error de código: el control detectó correctamente que no hubo cambio de servidor. Acción: repetir el protocolo completo con servidor 1 GPU (las versiones de un runtime GPU pueden diferir, p. ej. torch +cpu aquí) y aclarar en el notebook cómo elegir GPU y no usar "Run All".
Riesgo registrado para E04/E05: el runtime trae transformers 5.x y Python 3.13; las API de generación/LogitsProcessor, Trainer y cuantización se verifican contra el runtime real antes de usarlas.
Intento 2 (2026-12-01, run E01-20261201-142005, servidor eecc1f5b57ae, Colab con GPU), leído del .ipynb guardado: Tesla T4, 14,6 GiB VRAM, CUDA de torch 13.0, bf16_soportado=True (probablemente por emulación: la T4 no tiene bf16 nativo), Python 3.13.16, torch 2.14.1+cu130, transformers 5.22.1, datasets 4.8.5, accelerate 1.15.0, numpy 2.4.6, pandas 2.2.3, scikit-learn 1.6.1, bitsandbytes no instalado; 2 núcleos, 12,7 GiB RAM, 235,6 GiB de disco. Semillas OK (mismos números que el intento 1), utilidades de persistencia OK, 200 MiB + checksums en 1,1 s. Se ejecutaron 0.1–0.5b (contadores 1–9); los archivos no se descargaron al PC y 0.6 no se ejecutó. Después, Colab quedó sin GPU por una falla global (solo CPU).
Hallazgo: artifacts/e01_pruebas/E01-20261201-052144 en el PC tiene host «Z9» (el PC del investigador), no Colab; no es evidencia y no se migra. La 0.6 antigua aceptaba cualquier manifiesto de E01 y la habría dado por buena; la nueva 0.6b verifica solo el RUN_ID anotado por 0.5b.
Cambio de entorno (2026-12-01, D09 rev., decidido por el investigador): Colab → RunPod con todo en la nube y respaldo en GitHub. Evidencia previa (API RunPod v2, solo lectura): volumen j0tiwm549m «proyecto-nlp», 70 GB, tipo HIGH_PERFORMANCE, US-CA-2; precios Secure Cloud del catálogo: A5000 0,27, 3090 0,50, A40 0,59, L4 0,69, 4090 0,89 USD/h; la imagen runpod/pytorch más reciente trae torch 2.13.0 (no existe con 2.14). Implementado (Paso 0): infra/pod.ps1 (start/stop/status/migrate; API v2; alias SSH `runpod` con known_hosts propio; preparación del pod: variables de entorno, VS Code Server y Claude Code en el volumen, deploy key de GitHub, ficha /workspace/.home/pod.json), copia en el PC y comando `pod` en los perfiles de PowerShell; sección 0 del notebook para RunPod (0.0 paquetes; 0.1 rutas, caché HF en el volumen, ficha del pod y E01_POINTER; 0.3 CPU/RAM asignadas por cgroup y bf16 nativo por capacidad de cómputo; 0.5–0.6 prueba pod 1 → pod 2 con ULTIMA_PRUEBA.txt); requirements con versiones iniciales = las de Colab salvo torch 2.13.0 (imagen); README; .gitignore (.cache/). Salidas antiguas del notebook borradas (la evidencia de Colab queda en este registro).
Comprobaciones locales no oficiales: pod.ps1 sin errores de sintaxis en PowerShell 7 y 5.1; actualización del alias SSH probada sobre texto (vacío, con otros hosts, reemplazo); scripts bash del pod con `bash -n` OK; `pod status` real OK (sin pods); notebook válido (nbformat) y sin salidas; simulación de 0.1–0.6b con torch simulado: pod distinto → OK, mismo pod → FALLA, byte alterado → FALLA.
Criterios E01 en RunPod: tabla de entorno del pod 1; prueba escrita en el volumen y verificada por checksum desde un pod 2 distinto; semillas reproducidas; instalación de requirements sin conflictos (torch de la imagen intacto); push del cierre de E01 a GitHub y verificación del remoto.
Riesgos abiertos: compatibilidad transformers 5.22.1 / torch 2.13.0 sin verificar (se ve en 0.0); persistencia del login de Claude Code entre pods (best effort: enlace en el volumen + CLAUDE_CONFIG_DIR); precio del volumen HIGH_PERFORMANCE mayor que el estándar.
Clave SSH (2026-12-01): el investigador no recuerda la contraseña de ~/.ssh/id_ed25519, que no se toca porque puede usarse en otros servicios. Se creó la clave dedicada ~/.ssh/runpod_ed25519, sin contraseña (verificado: cifrado «none»; un primer intento desde PowerShell quedó cifrado con la contraseña literal "" y se corrigió desde Git Bash). En la cuenta de RunPod se reemplazó la clave antigua por esta (PUT /v2/account/ssh-keys; verificado con GET). pod.ps1 usa la clave nueva, detecta si una clave tiene contraseña leyendo el archivo y registra la clave en RunPod si falta. Ya no se necesita el ssh-agent.
Datacenter (2026-12-01): el primer `pod start` falló sin crear pods (HTTP 400 «no instances available» para A5000, 3090, A40 y L4). Causa: US-CA-2 solo ofrece A100 SXM, H100 y B200. Muestreo de la API (10 consultas en unos 5 minutos, alrededor de las 17:20 UTC, Secure Cloud, GPUs de hasta 2 USD/h): CA-MTL-1 tuvo A5000 en 5 de 10 consultas y A40 en 8 de 10; EU-RO-1 fue el de más variedad (volumen STANDARD, Europa); en EE. UU. la oferta económica fue escasa. Decisión del investigador: mover a CA-MTL-1. Se creó el volumen 47m3ivsm4h (50 GB, HIGH_PERFORMANCE, el único tipo disponible allí; verificado con GET) y se borró el volumen vacío j0tiwm549m de US-CA-2 (DELETE 204; GET posterior 404). pod.ps1 queda con candidatas A5000 → A40. Precio por GB del volumen HIGH_PERFORMANCE: no publicado en la documentación (visible en la consola).
Segundo `pod start` (CA-MTL-1) también recibió HTTP 400 por falta de capacidad, sin crear pods. Diagnóstico con el catálogo de la API (include=AVAILABILITY, minCudaVersion): la exigencia de CUDA 12.8 no es la causa (en tres rondas seguidas la A40 de CA-MTL-1 aparece disponible con y sin el filtro); la disponibilidad es LOW, cambia de un minuto a otro y el catálogo va por detrás de la capacidad real. El intento del agente de crear un pod de prueba fue bloqueado por el sistema de permisos (crear pods genera cobro: lo hace el investigador). Corrección: pod.ps1 reintenta todas las candidatas cada 15 s hasta 15 min (`-WaitMin`), distingue falta de capacidad (reintenta) de error de solicitud (se detiene) y saldo insuficiente; probado con API simulada (4 casos). Plan B si persiste: mover el volumen vacío a EU-RO-1 (más variedad de GPUs, volumen STANDARD).
Decisión del investigador (2026-12-01): mover a EU-RO-1. Se creó el volumen ajy8bmcxxk (50 GB, STANDARD; verificado con GET) y se borró el volumen vacío 47m3ivsm4h de CA-MTL-1 (DELETE 204; GET posterior 404). Disponibles en EU-RO-1 en ese momento: RTX A4500, RTX PRO 4000 y L4. pod.ps1 queda con 6 candidatas en orden de precio (A4500 → 4000 Ada → PRO 4000 → L4 → PRO 4500 → 4090); se excluye la RTX 2000 Ada (16 GB) por poco margen para Qwen 7B. Nota: la latencia de VS Code desde Colombia será mayor que con Norteamérica.
Primer pod (2026-12-01, creado 18:05 UTC por `pod start` del investigador): 483bni2c3n9r73, EU-RO-1, NVIDIA RTX PRO 4000 Blackwell 24 GB (24467 MiB), driver 595.112.07, 0,57 USD/h; Python 3.12.3 en /usr/local/bin/python; torch 2.13.0+cu129 (la etiqueta de la imagen dice cu1281). La IP pública con SSH tardó unos minutos (descarga de la imagen). Preparación OK: alias `runpod`, /workspace/.cache y /workspace/.home creados, deploy key generada (pendiente de agregar en GitHub). Corrección menor: la salida remota se mostraba con acentos mal decodificados en la consola de Windows; pod.ps1 ahora la lee como UTF-8.
Siguiente: el investigador ejecuta `pod start`, agrega la deploy key en GitHub, `pod migrate` desde la carpeta del proyecto, renombra la copia local y sigue el protocolo de la sección 0 en RunPod.
Migración (2026-12-01, 18:37 UTC, `pod migrate`): proyecto en /workspace/proyecto; SHA-256 de MASTER_PLAN.md, proyecto_nlp.ipynb e infra/pod.ps1 idénticos en PC y pod; mismo `git status`; commits 9ae8638 y 5ef22c5; remoto origin e identidad Git configurados. La copia del PC quedó renombrada como `proyecto_respaldo_2026-12-01`: es un respaldo congelado y no se edita.
Deploy key (2026-12-01, ~18:50 UTC): el investigador la agregó en GitHub, pero GitHub respondía «Permission denied». Causa: el volumen de red (MooseFS/FUSE) no respeta chmod. Los archivos quedan 0666 y `chmod 600` no cambia nada, así que ssh rechaza la clave privada por «bad permissions». Los bits de ejecución sí se conservan (755 → 777), así que VS Code Server y Claude Code en el volumen no se ven afectados. Corrección en pod.ps1: la clave durable sigue en el volumen y el bootstrap instala una copia 600 en /root/.ssh (disco del contenedor) en cada pod; aplicada también al pod actual. Verificado: `ssh -T git@github.com` autentica como santiandres33/proyecto-nlp; `git ls-remote origin` OK (el repositorio de GitHub aún está vacío); `git push --dry-run origin main` OK (permiso de escritura, sin subir nada); bootstrap con `bash -n` OK y su paso 3 ejecutado en el pod OK; pod.ps1 sin errores de sintaxis en PowerShell 7 y 5.1; copia del PC ($HOME\runpod\pod.ps1) actualizada.
Siguiente: el investigador abre VS Code por Remote-SSH (`runpod` → /workspace/proyecto), inicia Claude Code dentro del pod y ejecuta la sección 0 (0.0–0.5b en el pod 1); guarda, `pod stop`, `pod start` (pod 2) y 0.6b.
Ejecución RunPod (2026-12-01), leída del .ipynb guardado. Pod 1 = 483bni2c3n9r73 (hostname d7981dbc0f44), RTX PRO 4000 Blackwell 24 GB (23,4 GiB; capacidad 12.0; bf16 nativo), 0,57 USD/h, EU-RO-1; Python 3.12.3; torch 2.13.0+cu129 (de la imagen, intacto), transformers 5.22.1, datasets 4.8.5, accelerate 1.15.0, numpy 2.4.6, pandas 2.2.3, scikit-learn 1.6.1, psutil 7.2.2, bitsandbytes no instalado; 10,2 CPU y 28,9 GiB RAM asignadas (máquina: 48 núcleos, 125,7 GiB); 29,3 GiB libres en el disco del contenedor. Semilla 38 OK: [0.6394736947203203, 0.38477311951674376, 0.5019169449806213]; utilidades de persistencia OK; prueba E01-20261201-191148 (200 MiB + prueba.json) escrita con checksums en 1,1 s y anotada en ULTIMA_PRUEBA.txt. Pod 2 = 65bh9r50cjfnxw (hostname 5ab703323eb7), RTX A4500; celdas 0.0 → 0.1 → 0.2a → 0.4a → 0.6a → 0.6b (contadores 1–6): checksums_ok, pod_distinto (pod_id y hostname distintos) y semillas_reproducidas = True → «E01 restauración: OK». La salida de 0.0 del pod 1 quedó reemplazada por la del pod 2 (sin errores de pip); comprobación ligera del agente en el pod 2 (no oficial): `pip check` sin conflictos y mismas versiones.
Hallazgo y corrección (pod.ps1): en el pod 2 no se reescribió /workspace/.home/pod.json (sigue la ficha del pod 1, 18:35) y faltó el resumen. Causa: el bootstrap llega a bash por stdin, y `ssh -T git@github.com`, una vez autenticado, consumió el resto del script; bash terminó con código 0 y sin aviso (en el pod 1 no pasó porque GitHub aún rechazaba la clave). Efecto en E01: ninguno sobre la evidencia (la 0.1 descartó la ficha porque el hostname no coincidía, SERVER_ID = hostname y 0.6b comparó pod_id y hostname). Corregido con `</dev/null`; reproducido y verificado con una simulación en bash; bootstrap con `bash -n` OK. Pendiente del investigador: copiar infra/pod.ps1 a $HOME\runpod\pod.ps1 en el PC (aquí no hay PowerShell para la comprobación de sintaxis).
requirements.txt: versiones confirmadas con la evidencia y psutil fijado en 7.2.2.
Observación (P2, sin cambio): `disco_volumen_libre_gib` (618 941,8) es el espacio libre del clúster MooseFS de RunPod, no la cuota del volumen (50 GB; uso actual ≈ 5,6 GB según `du`). Se propone corregir la etiqueta o el cálculo en 0.3a cuando se toque la sección 0; no se reejecuta 0.3b.
Criterios E01: cumplidos la tabla de entorno, la persistencia pod 1 → pod 2 por checksum, la reproducción de semillas y la instalación sin conflictos con el torch de la imagen intacto. Pendientes tras la aprobación: commit y push a GitHub con verificación del remoto.
Aprobación del investigador: cierre de E01 aprobado el 2026-12-01, incluido el primer push a GitHub. Estado: APROBADA.
Commit / siguiente paso: commit de cierre de E01 y push a origin/main (identificador en el siguiente commit). Siguiente: E02, pendiente de autorización.
```

Registro de cambio metodológico (solo si aplica): ID, fecha, texto anterior, propuesta, motivo/evidencia, impacto en datos/modelos/métricas/etapas/cache, alternativas priorizadas, decisión explícita del investigador, fecha de aplicación. No alterar el registro histórico ni implementar una propuesta pendiente.

## 10. Contexto inicial para una nueva sesión del agente

Leer este archivo completo antes de actuar. No tratar referencias históricas como requisitos vigentes. Identificar etapa y decisiones pendientes. Informar estado, contradicciones y recomendación; ejecutar únicamente la etapa autorizada. No inventar evidencia. Cerrar con resumen ejecutivo y detenerse para aprobación. Para la primera sesión, ejecutar únicamente la revisión E00 cuando el investigador la autorice; no reabrir decisiones aprobadas ni comenzar entrenamiento.


## 11. Handoff: acciones del investigador y prompt de arranque

1. Crear/abrir un directorio local de proyecto en VS Code. Copiar este archivo como `MASTER_PLAN.md` en la raíz. Copiar los tres documentos originales a `references/` con los nombres de §0.1. No adjuntar el historial del chat.
2. Abrir el agente de código con acceso al workspace y entregarle el prompt de arranque de abajo. El agente identifica la etapa E00 y los pendientes; no requiere volver a reconstruir el contexto conceptual.
3. En E01, instalar/activar la extensión oficial de Google Colab si aún no está instalada, autenticar la cuenta, elegir un runtime GPU cuando haga falta y autorizar almacenamiento persistente. Si el agente no puede ejecutar el kernel, ejecutar las celdas indicadas y devolver los outputs. Mantener credenciales fuera de archivos y commits.
4. En cada etapa, revisar el resumen ejecutivo y la evidencia, responder solo las decisiones necesarias, autorizar pilotos/operaciones costosas cuando corresponda y aprobar el cierre. El agente actualiza el estado y realiza el commit local después de aprobación; luego el investigador autoriza la siguiente etapa. No es necesario supervisar cada celda.
5. En nuevas sesiones, pedir al agente leer `MASTER_PLAN.md`, revisar el estado y Git, recuperar artefactos y reanudar solo la etapa autorizada.

### Prompt de arranque (copiar al agente)

```text
Lee completamente MASTER_PLAN.md en la raíz del workspace. Es la fuente de verdad operativa de la Fase 1 y contiene la arquitectura aprobada, contratos, metodología, datos, riesgos, hoja de ruta y protocolo de ejecución. Las referencias originales son históricas o académicas; no reintroduzcas decisiones descartadas.
Trabaja en un único Jupyter Notebook de VS Code con kernel remoto de Colab. Respeta el alcance, las pruebas progresivas, la persistencia, el aislamiento de test, los criterios de aceptación y el control de cambios. No inventes ejecuciones ni resultados. Prioriza solidez metodológica y simplicidad. No hagas evaluación humana ciega adicional de salidas A/B/C.
Autorizo exclusivamente E00: verifica el estado del workspace, identifica los pendientes necesarios para comenzar E01 y presenta las contradicciones significativas con alternativas priorizadas y recomendación. No reabras decisiones aprobadas ni entrenes modelos.
Finaliza con el resumen ejecutivo definido en el plan y espera mi aprobación antes de cerrar E00 o avanzar.
```

### Prompts de continuación

- `Reanuda la sesión: lee MASTER_PLAN.md, revisa Git y los artefactos. Identifica la etapa activa y sus pendientes. No avances sin autorización.`
- `Autorizo E[XX] según MASTER_PLAN.md. Ejecuta progresivamente, muestra evidencia y detente para mi aprobación.`
- `Apruebo el cierre de E[XX]. Registra evidencia y estado, realiza el commit local y no comiences otra etapa.`

### Registro de actualización para handoff

30-11-2026: versión 1.0 de handoff. Se registra la exclusión expresa de evaluación humana ciega adicional de las salidas y se distingue de la propuesta anterior de referencias XL-Sum. Se precisa aislamiento del test en E02 y se añade el protocolo de arranque/continuación. No se declaran aprobados hiperparámetros, umbrales, datos procesados, almacenamiento ni otros aspectos pendientes. No se ha ejecutado ninguna etapa de implementación.
