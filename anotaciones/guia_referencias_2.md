# Guía de referencias de XL-Sum, versión 2.0 (D12a, D12m, CM02)

**Versión:** 2.0 candidata (2026-12-03). Sustituye a la 1.0 (`guia_referencias.md`), que se conserva sin cambios porque forma parte de la congelación de E03 (`E03-protocolo-f0cab43fce73`). Esta versión se prueba con un piloto en val y se congela con su hash antes de muestrear test (MASTER_PLAN §3.4.6). Qué cuenta como valoración y qué nunca se edita (§3, T2 de §4 y §8) es igual que en la 1.0. Lo que cambia es quién hace cada tarea, las tareas y las limitaciones (CM02).

**Qué archivo tienes delante.** Cada «libro» es un archivo de Excel. «T1», «T2» y «T4» son nombres cortos de preguntas sí/no: T1 = ¿hay hechos?, T2 = ¿hay valoración del autor?, T4 = ¿basta con borrar? (columna `borrado_vale`).

| Libro | Archivo | Hojas que respondes | Cuándo | Qué hacer, columna por columna |
|---|---|---|---|---|
| Libro 1 | `test_libro1.xlsx` | `T1_hechos`, `T2_valoracion`, `C_control` | Solo en test, antes de ver ninguna propuesta | §4 |
| Libro 2 | `piloto_val_validacion.xlsx` (piloto) o `test_validacion.xlsx` (test) | `V1_marcas`, `V2_libre` | Cuando el agente ya propuso | §6 |
| Ronda 2 | `test_ronda2.xlsx` | `R2_libre` | Solo si rechazaste alguna versión libre | §6 |

**En el piloto solo hay Libro 2.** T1 y T2 ya los respondiste en la calibración (las 7 oraciones tienen T1 = si y T2 = si), así que en ese Excel no aparecen. Lee solo §6.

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
| 1. Libro 1 (T1, T2 y control) | Investigador | X | Nada del agente |
| 2. Propuestas | Subagente de Claude con contexto nuevo (`claude-opus-5-5`) | §1, §3, T2 de §4, §5 y §8 de esta guía, y las X con T1 = si y T2 = si | Salidas de A, B y C; B1; prompts de B y C; marcas del control |
| 3. Libro 2 (validación) | Investigador | X, propuestas y vista previa | Salidas de A, B y C; B1 |
| 4. Corrección | Agente; en la segunda ronda, el investigador | Notas del Libro 2 | Lo mismo que en 2 |

1. T1 y T2 se responden sin LLM, traductor ni corrector, y antes de ver cualquier propuesta.
2. El agente nunca es el Qwen de B y C. Lee solo su prompt (un archivo con hash) y no usa otras herramientas ni archivos.
3. Nadie mira salidas de A, B o C ni la predicción de B1. En test, las salidas todavía no existen.
4. Se juzga la oración sola, sin el resto del artículo.
5. Orden en test: congelar (§3.4.6) → muestrear → Libro 1 → propuestas (con hash) → Libro 2 → correcciones → referencias congeladas (con hash) → generar salidas. Nada se modifica después.
6. Una sola persona decide y valida (limitación, §10).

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

## 4. Libro 1 · Investigador, a ciegas

Haz cada hoja completa antes de pasar a la siguiente. Los sí/no se eligen de la lista desplegable.

| Hoja | Columna | Qué haces |
|---|---|---|
| todas | `orden`, `sample_id`, `x` | Nada; están bloqueadas. `x` es la oración. |
| `T1_hechos` | `hay_hechos` | T1, en todas las filas: si / no (ver abajo). |
| `T2_valoracion` | `hay_valoracion_autor` | T2, en todas las filas: si / no (ver abajo). |
| `C_control` | `control` | Nada; se calcula sola con T1 y T2. Solo trabajas en las filas con `control` = si (las demás salen en gris). |
| `C_control` | `hay_marcas` | Solo en filas de control: ¿marcarías alguna palabra valorativa fuera de comillas? si / no. |
| `C_control` | `marcas_control` | Solo si `hay_marcas` = si: copia de `x`, literal, cada palabra o grupo, separados por `\|`. |
| `C_control` | `vista_previa` | Nada; es `x` sin tus marcas. Sirve para ver que copiaste literal (si una marca no desaparece, no está copiada igual). |
| todas | `notas` | Opcional: dudas y casos límite. |
| `0_instrucciones` | B3–B5 y B7 | Minutos que tardaste en cada hoja. B7 debe decir OK (prueba de fórmulas). |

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

### Control · Marcas a ciegas (solo en las filas marcadas `control`)

La mitad de las filas con T1 = si y T2 = si (la 1.ª, 3.ª, 5.ª…), hasta 10, se activan solas como filas de control en la hoja `C_control`. En ellas respondes `hay_marcas` y, si es si, copias las palabras valorativas igual que el agente (§5: literal, separadas por `|`). Estas marcas solo sirven para medir cuánto se parece la referencia final a lo que habrías marcado por tu cuenta (§9). Nunca entran en la referencia.

El notebook valida estas marcas al leer el Libro 1, antes de pedir las propuestas. Si hay algún ERROR, lo corriges todavía a ciegas.

## 5. Propuestas del agente

Solo en las filas con T1 = si y T2 = si.

**Marcas.** Copia de X **literalmente** cada palabra o grupo de palabras valorativas: mismas mayúsculas, tildes, comillas y puntuación.
- Una marca tiene normalmente de 1 a 3 palabras. Si una marca abarca una cláusula entera, es contenido (hechos, contexto, quién hizo qué), no valoración, y no se marca.
- Pregúntate por cada marca: «si la quito, ¿se pierde algún hecho?». Si sí, no la marques. Si la palabra juzga y además dice un hecho («despilfarró»), márcala: la versión libre la sustituirá.
- Incluye la puntuación que deba irse con ella, como las comas de un inciso (`, por fortuna,`).
- **Nunca** marques nada de §3 ni lo que T2 de §4 dice que no es valoración.
- **Cero marcas es una respuesta válida.** Una persona ya decidió que hay valoración, pero eso no obliga a marcar. Si, aplicando esta guía, la valoración está solo entre comillas o hay duda, no marques nada.

**Versión libre (`ref_libre`).** Escríbela en todas las filas con marcas. Es la versión que valdría si borrar no bastara, y solo se usa si el investigador decide que la vista previa no vale (T4 = no).
- Parte de X y cambia lo mínimo: sustituye lo valorativo que no se puede borrar sin perder un hecho («despilfarró» → «gastó») y quita el resto de lo marcado.
- Repara solo lo que la edición rompa: una coma, la concordancia, la mayúscula inicial.
- Nunca resumas, reordenes ni quites hechos secundarios. Nunca toques lo de §3.
- Si con borrar basta, escribe X sin lo marcado, con esas reparaciones mínimas.

Sin explicaciones. Antes de que el investigador las vea, las propuestas pasan el validador (§7) sin ningún ERROR. Si hay alguno, el agente las corrige con el mensaje del validador. Se guardan con su hash antes de la validación.

## 6. Libro 2 · Investigador, validación (sí/no)

Ninguna respuesta viene prellenada. Una celda vacía queda PENDIENTE. **Ante la duda, no.** Las celdas grises están bloqueadas o no aplican: sáltalas. Los si/no se eligen de la lista desplegable.

**Orden de trabajo:**
1. En `0_instrucciones`, comprueba que B6 dice OK. Si no, avisa antes de seguir.
2. Haz `V1_marcas` fila por fila, de izquierda a derecha.
3. Haz `V2_libre`; solo tienen trabajo las filas con T4 = no.
4. Anota los minutos en B3 (V1) y B4 (V2) de `0_instrucciones`.
5. Guarda como .xlsx (nunca CSV) con el mismo nombre y súbelo a `anotaciones/cm02/`.

### Hoja `V1_marcas`: qué haces en cada columna

| Columna | Qué haces |
|---|---|
| `orden`, `sample_id`, `x` | Nada; están bloqueadas. `x` es la oración. |
| `marca_1`, `marca_2`, `marca_3` | Nada; están bloqueadas. Son las palabras que el agente propone quitar. Vacías si no propuso nada. |
| `ok_1`, `ok_2`, `ok_3` | Una respuesta por cada marca que exista: **si** = es valoración del autor y se quita; **no** = se queda en la oración. Si la marca está vacía, la casilla sale gris: no respondas. |
| `falta` | **En todas las filas:** ¿queda alguna otra palabra valorativa fuera de comillas que habría que quitar? si / no. |
| `palabras_añadidas` | Solo si `falta` = si: copia de `x`, literal, cada palabra o grupo que falta, separados por `\|`. Es lo único que escribes a mano. |
| `marcas_finales` | Nada; se calcula: las marcas con ok = si más las añadidas. |
| `vista_previa` | Nada; se calcula: `x` sin las marcas finales. Léela para responder `borrado_vale`. |
| `aplica_t4` | Nada; dice si tienes que responder `borrado_vale` (si = quedó alguna marca; «no aplica» = no hay nada que quitar). |
| `borrado_vale` (T4) | Solo si `aplica_t4` = si: ¿la vista previa es neutral, gramatical y conserva todos los hechos? **si** = la referencia es la vista previa. **no** = queda rota («La ministra firmar el decreto») o pierde un hecho («El alcalde 500 millones»); la fila pasa a `V2_libre`. |
| `notas` | Opcional: dudas, o por qué rechazas una marca. |

### Hoja `V2_libre`: qué haces en cada columna

| Columna | Qué haces |
|---|---|
| `orden`, `sample_id`, `x` | Nada; están bloqueadas. |
| `vista_previa`, `borrado_vale_t4`, `aplica` | Nada; copian lo de `V1_marcas`. Solo tienen trabajo las filas con `aplica` = si (T4 = no); las demás salen en gris. |
| `ref_libre_propuesta` | Nada; es la versión libre que propone el agente (sustituye en vez de solo borrar). |
| `libre_vale` | Solo si `aplica` = si: ¿es una sustitución mínima que conserva los hechos y no toca nada de §3? si / no. Si la fila no trae `ref_libre_propuesta`, la casilla está bloqueada y la fila pasa directamente a la ronda 2. |
| `notas` | Si `libre_vale` = no: qué falla. El agente lo usa para reescribirla. |

### Ronda de corrección (archivo `test_ronda2.xlsx`, hoja `R2_libre`)

Si una `ref_libre` se rechaza, o no la había, el agente la reescribe con tu nota.

| Columna | Qué haces |
|---|---|
| `orden`, `sample_id`, `x`, `marcas_finales`, `vista_previa`, `nota_ronda_1`, `ref_libre_ronda_2` | Nada; están bloqueadas. `ref_libre_ronda_2` es la versión nueva del agente. |
| `libre_vale` | La misma pregunta de `V2_libre`: si / no. |
| `ref_libre_investigador` | Solo si `libre_vale` = no: viene con una copia de `x`; edítala tú, quitando o sustituyendo lo mínimo. El validador la comprueba. |
| `notas` | Opcional. |

Hay dos rondas como máximo.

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
- **Control de anclaje** (filas `control`):
  - F1 de unidades marcadas: control frente a la referencia final, y control frente a la propuesta del agente;
  - porcentaje de unidades de X borradas: control frente a la referencia final.

  Las marcas del control ya pasaron el validador en el Libro 1 (§4). El F1 es micro, sobre las filas de control: el control hace de referencia. Si la referencia final borra claramente más que el control, se declara como sesgo hacia la propuesta.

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

## 11. De la 1.0 a la 2.0

La calibración de la 1.0, con 20 oraciones de val en dos pasadas, está en `guia_referencias.md` §8. Lo que motivó CM02:
- T1 salió estable: 20 de 20 con si en ambas pasadas.
- T2 = no salió estable: las 10 oraciones sin intervención de la primera pasada siguieron igual.
- Los errores se concentraron en las marcas y en `ref_libre`: cláusulas enteras, texto citado, cifras y versiones que resumían.
- T2 = si fue la parte inestable: 3 de 10 pasaron a no en la segunda pasada.
- De las 7 que quedaron con T2 = si, en 4 la valoración estaba, según las listas de esta guía, solo entre comillas o en palabras que no son valoración. Por eso existe el caso «T2 = si sin marcas válidas» y el agente puede devolver cero marcas.

**Piloto de la 2.0 en val** (pendiente): las 7 oraciones de la calibración con T1 = si y T2 = si, usando las respuestas de T1 y T2 de la segunda pasada. El agente propone y el investigador valida con el Libro 2. El piloto prueba el formato y el flujo; no es un control de anclaje, porque esas oraciones ya se anotaron dos veces.

## 12. Lo que esta guía no es

No es una evaluación ciega de las salidas de A, B o C (descartada, D14) ni verifica la veracidad de los hechos.
