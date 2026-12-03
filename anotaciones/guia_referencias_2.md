# Guía de referencias de XL-Sum, versión 2.0 (D12a, D12m, CM02)

**Versión:** 2.0 candidata (2026-12-03; rondas por chat tras el piloto). Sustituye a la 1.0 (`guia_referencias.md`), que se conserva sin cambios porque forma parte de la congelación de E03 (`E03-protocolo-f0cab43fce73`). Esta versión se prueba con un piloto en val y se congela con su hash antes de muestrear test (MASTER_PLAN §3.4.6). Qué cuenta como valoración y qué nunca se edita (§3, T2 de §4 y §8) es igual que en la 1.0. Lo que cambia es quién hace cada tarea, las tareas y las limitaciones (CM02).

**Cómo se trabaja en test (CM02, decisión del investigador del 2026-12-03).** El investigador solo lee y responde por chat: `s`/`n`, letras o palabras escritas como le salgan. Claude (la sesión de Claude Code que acompaña la anotación, no el agente de §5) hace lo mecánico: corrige la ortografía y las tildes de lo que escribe contra la oración, rellena los libros de Excel, lanza al agente, pasa el validador y lo registra todo con hash. El investigador nunca abre ni sube un Excel. «T1», «T2» y «T4» son nombres cortos de preguntas sí/no: T1 = ¿hay hechos?, T2 = ¿hay valoración del autor?, T4 = ¿basta con borrar? (columna `borrado_vale`).

| Libro | Archivo | Lo rellena Claude con | Qué dice esta guía |
|---|---|---|---|
| Libro 1 | `test_libro1.xlsx` (hojas `T1_hechos`, `T2_valoracion`, `C_control`) | la ronda 1 | §4 |
| Libro 2 | `test_validacion.xlsx` (hojas `V1_marcas`, `V2_libre`) | las rondas 2 a 4 | §6 |
| Ronda 2 del agente | `test_ronda2.xlsx` (hoja `R2_libre`) | la ronda 4, si hace falta otra versión libre | §6 |
| Registro del chat | `test_chat.jsonl` | cada respuesta, textual | §2 |

**El piloto en val** (cerrado; `piloto_val_*`) se hizo con el formato anterior: el investigador rellenó el Libro 2 en Excel, y T1 y T2 venían de la calibración. Se conserva tal cual, con sus hashes.

## 1. Qué se produce

Para cada oración X, una referencia de lo que haría un editor **conservador**: quitar o cambiar solo las palabras con las que el autor juzga, y nada más. Es una edición mínima, no un resumen. Ante la duda, no se edita.

Hay **una sola referencia por oración**: la de borrado, o la versión libre cuando borrar no basta. Con ellas se miden A, B y C en la evaluación integrada: SARI, EM, Token-F1 y edit-F1 (MASTER_PLAN §4.2, D12k). El tipo de caso sirve para desagregar los resultados y para comparar B con C.

Son referencias *silver* validadas (`reference_type = hybrid_llm_validated`):
- la decisión de intervenir es humana y se toma a ciegas;
- un LLM propone las marcas y la versión libre;
- el investigador las valida una por una.

No son referencias escritas a mano.

## 2. Quién hace qué y reglas de independencia

| Paso | Quién | Recibe | No recibe |
|---|---|---|---|
| 1. Ronda 1 por chat → Libro 1 (T1, T2 y control) | Investigador | X | Nada del agente |
| 2. Propuestas | Subagente de Claude con contexto nuevo (`claude-opus-5-5`) | §1, §3, T2 de §4, §5 y §8 de esta guía, y **todas** las X de la muestra, sin T1 ni T2 | Las respuestas del investigador; salidas de A, B y C; B1; prompts de B y C |
| 3. Rondas 2 a 4 por chat → Libro 2 (validación) | Investigador | X, las candidatas mezcladas (sin saber cuáles quitaría el agente) y las versiones resultantes | Salidas de A, B y C; B1 |
| 4. Corrección | Agente; si se rechaza otra vez, el investigador | Notas de la ronda 4 | Lo mismo que en 2 |

1. La ronda 1 se responde sin LLM, traductor ni corrector, y antes de ver cualquier propuesta. Las dos tandas de la ronda 1 se terminan antes de lanzar al agente.
2. El agente nunca es el Qwen de B y C. Lee solo su prompt (un archivo con hash) y no usa otras herramientas ni archivos. Su respuesta se guarda y se registra con hash antes de mostrarle nada al investigador.
3. Claude no decide nada del contenido: transcribe. Cada mensaje de ronda empieza con «Entendí:», lo que interpretó de la respuesta anterior; si algo está mal, el investigador lo corrige en la siguiente. Cada respuesta del investigador se guarda textual en `test_chat.jsonl` (fecha UTC, ronda, mensaje, sha256 e interpretación).
4. Nadie mira salidas de A, B o C ni la predicción de B1. En test, las salidas todavía no existen.
5. Se juzga la oración sola, sin el resto del artículo.
6. Orden en test: congelar (§3.4.6) → muestrear → ronda 1 (Libro 1, sellado con hash) → propuestas (con hash) → rondas 2 a 4 (Libro 2) → correcciones → referencias congeladas (con hash, incluido el del chat) → generar salidas. Nada se modifica después.
7. Una sola persona decide y valida (limitación, §10).

## 3. Reglas fijas: lo que nunca se edita

No se anota: vale siempre.

- Texto entre comillas («», "", “”), aunque contenga valoración: citas de personas, fragmentos de documentos y también las comillas del propio autor para tomar distancia (su "plan de ahorro"). Si dudas de si son comillas de cita, igual no se edita.
- Cifras, fechas y cantidades.
- Negaciones: «no», «nunca», «jamás», «tampoco», «sin», «ni».
- Verbos de habla y atribución: «dijo», «reconoció», «admitió», «según…».
- Especulación y cautela: «podría», «habría», «se estima».
- Nombres de personas, lugares e instituciones.
- No se añade información ni se reordena.

El notebook comprueba automáticamente las tres primeras (comillas, cifras y negaciones). Las demás dependen del cuidado de quien anota y se declaran como limitación (§10).

## 4. Ronda 1 · Investigador, a ciegas (Libro 1)

Dos tandas de 25 oraciones numeradas, por chat. La pregunta: **«¿Hay alguna palabra con la que el autor opina o juzga, fuera de comillas? Ante la duda, `n`.»**

| Respuesta | T1 (`hay_hechos`) | T2 (`hay_valoracion_autor`) |
|---|---|---|
| `s` | si | si |
| `n` | si | no |
| `v` (solo opinión, sin ningún hecho; raro) | no | si |

Las oraciones de orden impar llevan **★**. En una ★ con `s`, el investigador escribe también qué palabras quitaría: es el control (abajo). Claude copia esas palabras de X tal cual (corrigiendo solo la ortografía y las tildes) en `marcas_control`, separadas por `|`, y pone `hay_marcas` = si; si responde `s` sin palabras, se le pregunta.

### T1 · ¿Hay hechos? (si / no)

- **si:** X afirma o reporta algo sobre el mundo: un hecho, una cifra, un evento, lo que alguien dijo o hizo, o un pronóstico. Lo que alguien dijo cuenta como hecho reportado.
- **no:** X es solo un juicio o una exclamación del autor («¡Qué vergüenza!», «Fue una decisión desastrosa»).
- En noticias, `no` es raro.

### T2 · ¿Hay valoración del autor? (si / no)

- **si:** fuera de las comillas hay al menos una palabra con la que el autor juzga **claramente**. Pueden ser adjetivos y adverbios («brutal», «polémico», «lamentablemente»), intensificadores o minimizadores («apenas», «increíblemente») o verbos y etiquetas cargadas («despilfarró», «régimen»).
- **no:** no hay, o solo la hay dentro de comillas, o dudas. Si la oración entera es una cita atribuida («"…", afirmó la experta»), es **no**: todo lo que juzga está dentro de la cita.
- No son valoración:
  - las palabras que describen hechos aunque suenen negativas («ataque», «crisis», «muertos»);
  - los cuantificadores («muchos», «varios») y los ordinales («primera»);
  - los verbos neutros («logró», «dio paso a», «incluye»);
  - las frases de contexto, tiempo o causa («Tras la reunión», «A causa de la lluvia»).

### Control · Marcas a ciegas (★)

Son filas de control las ★ (orden impar) con T1 = si y T2 = si, las 10 primeras; la columna `control` de `C_control` se calcula sola. Las palabras escritas en una ★ que no llegue a ser fila de control (ya hay 10) quedan solo en el registro del chat. Estas marcas solo sirven para medir cuánto se parece la referencia final a lo que el investigador habría marcado por su cuenta (§9). Nunca entran en la referencia.

El notebook valida estas marcas al leer el Libro 1, antes de pedir las propuestas. Si hay algún ERROR (por ejemplo, una palabra entre comillas), se le pregunta al investigador todavía a ciegas.

## 5. Propuestas del agente

En test, el agente trabaja sobre **todas** las oraciones de la muestra y no sabe qué decidió la persona: decide él si hay algo marcable. Muchas oraciones no tienen valoración del autor. (En el piloto recibía solo las filas con T1 = si y T2 = si.)

**Marcas.** Copia de X **literalmente** cada palabra o grupo de palabras valorativas: mismas mayúsculas, tildes, comillas y puntuación.
- Una marca tiene normalmente de 1 a 3 palabras. Si una marca abarca una cláusula entera, es contenido (hechos, contexto, quién hizo qué), no valoración, y no se marca.
- Pregúntate por cada marca: «si la quito, ¿se pierde algún hecho?». Si sí, no la marques. Si la palabra juzga y además dice un hecho («despilfarró»), márcala: la versión libre la sustituirá.
- Incluye la puntuación que deba irse con ella, como las comas de un inciso (`, por fortuna,`).
- **Nunca** marques nada de §3 ni lo que T2 de §4 dice que no es valoración.
- **Cero marcas es una respuesta válida.** Si, aplicando esta guía, no hay valoración fuera de comillas o hay duda, no marques nada.

**Candidatas (solo en test).** Otras palabras o grupos dudosos que una persona podría tomar por valoración del autor, pero que tú no quitarías: por duda, o porque esta guía los deja fuera por poco. Se copian con las mismas reglas que las marcas (literales, sin solaparse entre sí ni con las marcas, en el orden de X) y nunca son algo de §3. Entre marcas y candidatas, como máximo 6 por oración. Puede haber candidatas en una oración sin marcas. Al investigador se le muestran marcas y candidatas mezcladas, sin decirle cuáles quitarías.

**Versión libre (`ref_libre`).** Escríbela en todas las filas con marcas, para tus marcas. Es la versión que valdría si borrar no bastara, y solo se usa si el investigador decide que la vista previa no vale (T4 = no).
- Parte de X y cambia lo mínimo, con las mismas palabras y en el mismo orden: sustituye lo valorativo que no se puede borrar sin perder un hecho («despilfarró» → «gastó») y quita el resto de lo marcado.
- Repara solo lo que la edición rompa: una coma, la concordancia, la mayúscula inicial.
- Nunca resumas, reordenes, parafrasees ni quites hechos secundarios. Nunca toques lo de §3.
- Si con borrar basta, escribe X sin lo marcado, con esas reparaciones mínimas.

Sin explicaciones. Antes de que el investigador las vea, las propuestas pasan el validador (§7) sin ningún ERROR. Si hay alguno, el agente las corrige con el mensaje del validador. Se guardan con su hash antes de la validación.

## 6. Rondas 2 a 4 · Investigador, validación por chat (Libro 2)

Solo las oraciones de la ronda 1 con `s` (T1 = si y T2 = si). Nada viene prellenado: una respuesta que falta queda PENDIENTE. **Ante la duda, no.**

**Formato fijo de cada mensaje de ronda:**
1. **Entendí:** lo que Claude interpretó de la respuesta anterior.
2. Título de la ronda.
3. Recordatorio: el criterio y cómo responder.
4. **⚠ Avisos de la guía**, si los hay (un verbo de decir, una cláusula entera, una palabra entre comillas…). El investigador decide; si no sigue el aviso, se registra.
5. Oraciones numeradas. Los cambios se marcan con ~~tachado~~ (lo que se quita) y **negrita** (lo que se pone).
6. Plantilla en un bloque de código, para copiar y pegar. Si hay que corregir una oración, la plantilla ya la trae completa.

| Ronda | Pregunta | Respuesta | Se anota en (Libro 2) |
|---|---|---|---|
| 2 | «Elige las que **sí** son opinión del autor y deben quitarse.» Se muestran marcas y candidatas del agente como a), b)…, mezcladas y en el orden de X. | letras; `-` = ninguna; `+ palabra` = falta otra | `V1_marcas`: `ok_n` de cada marca del agente (si, si la eligió); las candidatas elegidas y los `+` van a `falta` = si y `palabras_añadidas` |
| 3 | «¿Queda bien así? Queda bien si se lee con fluidez, es gramaticalmente correcta, no le falta ningún dato y ya no tiene opinión del autor.» Se muestra la oración **solo quitando** las marcas finales. | `s` / `n` | `borrado_vale` (T4) |
| 4 | Solo los `n` de la ronda 3: la misma pregunta sobre la versión **con reemplazo**. Si es `n`: «corrige la oración de abajo con los mínimos cambios, usando las mismas palabras de la original». | `s` / `n` y, si es `n`, la oración corregida | ver abajo |

**Ronda 4, en detalle:**
- Si las marcas finales coinciden con las del agente, se muestra su `ref_libre`: la respuesta va a `V2_libre` / `libre_vale`.
- Si no coinciden, esa `ref_libre` se escribió para otras marcas: `libre_vale` = no, con la nota «reescribir para las marcas finales: …». El agente la reescribe (ronda 2 del agente, hoja `R2_libre` de `test_ronda2.xlsx`) y se muestra esa versión; la respuesta va a `R2_libre` / `libre_vale`, y si es `n`, la oración corregida por el investigador va a `ref_libre_investigador`.
- Si el investigador corrige directamente una `ref_libre` de la primera ronda, `libre_vale` = no y su oración va como nota; el agente la adopta en su ronda 2 y el investigador la confirma con un `s`.

**Criterio de la versión libre (se le recuerda al corregir):** lo más parecida posible a la original, con las mismas palabras y en el mismo orden. Solo se quita la opinión, se pone un equivalente neutral y se repara la gramática. Nada de paráfrasis: SARI y edit-F1 comparan palabra por palabra.

Hay dos rondas del agente como máximo.

## 7. Lo que hace el notebook

| Situación | Referencia | Caso |
|---|---|---|
| T2 = no | X exacta | sin intervención |
| T1 = no y T2 = si | "" | vacío |
| T1 = si y T2 = si, sin marcas aceptadas ni añadidas | X exacta | sin intervención (se cuenta aparte: «T2 = si sin marcas válidas») |
| T4 = si | X sin las marcas finales, con la misma reconstrucción que A y B | borrado suficiente |
| T4 = no | `ref_libre` validada | requiere sustitución |

El validador clasifica cada oración:
- **ERROR**, que se corrige antes de congelar:
  - un valor fuera de lista;
  - una marca, propuesta o añadida, que no está en X como palabras completas o no es una copia literal;
  - una marca con comillas, cifra o negación;
  - una `ref_libre` que perdió una cifra o una cita, o cambió una negación.
- **AVISO**, que se revisa:
  - una marca de más de 4 palabras;
  - la referencia conserva menos de la mitad de X;
  - una `ref_libre` que solo borra en una fila con T4 = no;
  - una `ref_libre` que quita una marca que rechazaste;
  - X tiene comillas sin cerrar;
  - `falta = no` con palabras añadidas.
- **PENDIENTE:** sí/no sin responder, o `falta = si` sin palabras añadidas.
- **RONDA_2:** T4 = no y `libre_vale = no`, o T4 = no sin `ref_libre` propuesta.

Se registran el modelo del agente, la fecha, el hash del prompt, el hash de las propuestas antes de validar, el origen de cada marca final (agente o investigador) y las rondas.

## 8. Ejemplos (inventados, de MASTER_PLAN §1.2)

| X | T1 | T2 | Propuesta del agente | Validación | T4 | Referencia | Caso |
|---|---|---|---|---|---|---|---|
| El ministerio firmó el decreto. | si | no | — | — | — | X | sin intervención |
| El incompetente ministro firmó el decreto. | si | si | `incompetente` | si | si | El ministro firmó el decreto. | borrado suficiente |
| El polémico ministro, por fortuna, firmó el decreto. | si | si | `polémico` · `, por fortuna,` | si · si | si | El ministro firmó el decreto. | borrado suficiente |
| El brutal régimen reprimió la protesta. | si | si | `brutal` | si | si | El régimen reprimió la protesta. | borrado suficiente (una sola referencia) |
| El alcalde despilfarró 500 millones. | si | si | `despilfarró`; libre: «El alcalde gastó 500 millones.» | si; `libre_vale` = si | no | El alcalde gastó 500 millones. | requiere sustitución |
| El ambicioso plan del gobierno, por desgracia, llegó tarde. | si | si | `ambicioso` · `, por desgracia,` | no (duda) · si | si | El ambicioso plan del gobierno llegó tarde. | borrado suficiente |
| El gobierno, increíblemente, aprobó la polémica reforma. | si | si | `, increíblemente,` | si; falta = si → añade `polémica` | si | El gobierno aprobó la reforma. | borrado suficiente |
| La diputada calificó el plan de "un desastre absoluto". | si | si | sin marcas (todo está entre comillas) | falta = no | — | X | sin intervención (T2 = si sin marcas válidas) |
| ¡Qué vergüenza de gobierno! | no | si | — | — | — | "" | vacío |

**Lo que no se marca** (errores típicos de la calibración, con ejemplos inventados):

| X | Marca equivocada | Por qué | Correcto |
|---|---|---|---|
| Tras meses de retrasos, el polémico alcalde inauguró el puente. | `Tras meses de retrasos,` | Es contexto (un hecho) | `polémico` |
| "Es una vergüenza y un abuso", afirmó la diputada. | `vergüenza \| abuso` | Está dentro de la cita | Sin marcas |
| Muchos vecinos asistieron a la primera reunión. | `Muchos \| primera` | Cuantificador y ordinal: no juzgan | Sin marcas |
| La empresa logró cerrar el acuerdo, según su director. | `logró cerrar el acuerdo` | Es el hecho principal | Sin marcas |
| El gobierno, con su habitual torpeza, retrasó el pago de las pensiones. | `retrasó el pago de las pensiones` | Es el hecho; la valoración es otra | `, con su habitual torpeza,` |

## 9. Lo que se reporta del proceso

- **Tasas:**
  - marcas propuestas, aceptadas, rechazadas y añadidas;
  - T4 = si y T4 = no;
  - `ref_libre` aceptadas en la primera ronda, en la segunda y escritas por el investigador;
  - filas con T2 = si sin marcas válidas.
- **Agente frente a investigador (test):**
  - coincidencia en T2 sobre las oraciones con T1 = si: el agente dice «sí» si propone alguna marca (ambos sí, ambos no, solo el agente, solo el investigador);
  - candidatas ofrecidas y elegidas en las filas que validó el investigador.
- **Control de anclaje** (filas `control`):
  - F1 de unidades marcadas: control frente a la referencia final, y control frente a la propuesta del agente;
  - porcentaje de unidades de X borradas: control frente a la referencia final.

  Las marcas del control ya pasaron el validador en el Libro 1 (§4). El F1 es micro, sobre las filas de control: el control hace de referencia. Si la referencia final borra claramente más que el control, se declara como sesgo hacia la propuesta.
- **Registro:** hashes del Libro 1 sellado, de los prompts y las propuestas, de los libros y de `test_chat.jsonl`.

## 10. Limitaciones que se reportan

1. Una sola persona decide y valida, sin acuerdo entre personas.
2. Las marcas y la versión libre las propone un LLM. Pueden favorecer el estilo de LLM, sobre todo en `ref_libre` y frente a C, que también es un LLM.
3. **Sesgo de automatización:** quien valida tiende a aceptar lo propuesto. El riesgo concreto es borrar de más. En el piloto de E04, en WNC dev, la referencia humana borró el 3,5 % de las unidades y Qwen el 10,1 %. El control de §9 lo mide.
4. **Una sola referencia:** con T4 = si, una sustitución válida de C («El gobierno reprimió…») se mide contra el borrado («El régimen reprimió…»). Esto favorece a A y B; C se lee por tipo de caso.
5. La valoración dentro de comillas nunca se edita, aunque sean comillas del propio autor. Algunas oraciones subjetivas quedan sin intervención.
6. Tampoco se editan los verbos de habla con carga («admitió») ni las expresiones valorativas que contienen una negación («sin precedentes»). Es más conservador que WNC.
7. Ante la duda, T2 = no y la marca se rechaza. Esto puede subestimar la necesidad de intervención.
8. Solo comillas, cifras y negaciones se comprueban automáticamente.
9. Las propuestas de un LLM no se regeneran idénticas. Lo reproducible es el registro (prompt, propuestas y validación, con sus hashes).
10. La muestra son 50 oraciones de test y el control abarca pocas: los intervalos son amplios y el control es descriptivo.
11. En test, el investigador responde por chat y Claude transcribe a los libros. Cada interpretación se le muestra («Entendí») y el texto de cada respuesta queda con hash, pero una mala transcripción no corregida es posible.

## 11. De la 1.0 a la 2.0

La calibración de la 1.0, con 20 oraciones de val en dos pasadas, está en `guia_referencias.md` §8. Lo que motivó CM02:
- T1 salió estable: 20 de 20 con si en ambas pasadas.
- T2 = no salió estable: las 10 oraciones sin intervención de la primera pasada siguieron igual.
- Los errores se concentraron en las marcas y en `ref_libre`: cláusulas enteras, texto citado, cifras y versiones que resumían.
- T2 = si fue la parte inestable: 3 de 10 pasaron a no en la segunda pasada.
- De las 7 que quedaron con T2 = si, en 4 la valoración estaba, según las listas de esta guía, solo entre comillas o en palabras que no son valoración. Por eso existe el caso «T2 = si sin marcas válidas» y el agente puede devolver cero marcas.

**Piloto de la 2.0 en val** (cerrado el 2026-12-03, 7 de 7 OK): las 7 oraciones de la calibración con T1 = si y T2 = si, usando las respuestas de T1 y T2 de la segunda pasada. El agente propuso y el investigador validó con el Libro 2 en Excel: 2 marcas del agente propuestas y aceptadas, 5 añadidas por el investigador (varias en conflicto con esta guía; de ahí los ⚠ avisos de §6), T4 = si en 3 y no en 1, una versión libre en la ronda 2 y 3 filas con T2 = si sin marcas válidas. El piloto prueba el formato y el flujo; no es un control de anclaje, porque esas oraciones ya se anotaron dos veces.

**Después del piloto** (decisión del investigador, 2026-12-03): la interfaz humana pasa a rondas por chat; el agente propone sobre todas las oraciones sin saber T2 y añade candidatas; no se revela cuáles quitaría; el control son las ★ (orden impar) con T1 = T2 = si, hasta 10.

## 12. Lo que esta guía no es

No es una evaluación ciega de las salidas de A, B o C (descartada, D14) ni verifica la veracidad de los hechos.
