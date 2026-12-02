# Guía de anotación de referencias de XL-Sum (D12a, D12m)

**Versión:** 1.0 congelada (2026-12-02), simplificada y conservadora. Se calibró con 20 oraciones de val en dos pasadas (§8). Su hash queda registrado en la congelación del protocolo de E03 (celda 4.1g), **antes** de muestrear test (MASTER_PLAN §3.4.6). No se modifica: cualquier cambio requiere una versión nueva, aprobada y registrada.

## 1. Qué se produce

Para cada oración X, una referencia de lo que haría un editor **conservador**: quitar o cambiar solo las palabras con las que el autor juzga, y nada más. Es una edición mínima, no un resumen. Ante la duda, no se edita.

Con las referencias se miden A, B y C en la evaluación integrada: SARI, EM, Token-F1 y edit-F1, contando la referencia que mejor coincide (MASTER_PLAN §4.2, D12k). El tipo de caso sirve para desagregar los resultados y explicar B frente a C.

## 2. Reglas de independencia

1. A mano: sin Qwen ni ningún otro LLM, traductor o corrector automático.
2. Sin mirar salidas de A, B o C ni la predicción de B1.
3. La oración sola, sin el resto del artículo.
4. Las referencias de test se anotan solo tras congelar prompts y decisiones (§3.4.6) y no se modifican después.
5. Anota una sola persona (limitación declarada). Muestras: 20 oraciones de val para calibrar y 50 de test.

## 3. Reglas fijas: lo que nunca se edita

No se anota: vale siempre.

- Texto entre comillas («», "", “”), aunque contenga valoración: citas de personas, fragmentos de documentos y también las comillas del propio autor para tomar distancia (su "plan de ahorro"). Si dudas de si son comillas de cita, igual no se edita.
- Cifras, fechas y cantidades.
- Negaciones: «no», «nunca», «jamás», «tampoco», «sin», «ni».
- Verbos de habla y atribución: «dijo», «reconoció», «admitió», «según…».
- Especulación y cautela: «podría», «habría», «se estima».
- Nombres de personas, lugares e instituciones.
- No se añade información ni se reordena.

El notebook comprueba automáticamente las tres primeras (comillas, cifras y negaciones). Las demás dependen de tu cuidado y se declaran como limitación (§7).

## 4. Las tareas, una hoja por tarea

Haz cada hoja completa antes de pasar a la siguiente. Las filas en gris no aplican: sáltalas. Los sí/no se eligen de la lista desplegable. Si pasas el cursor por un encabezado, aparece su explicación.

### T1 · Hoja `T1_hechos` · ¿Hay hechos? (si / no)

- **si:** X afirma o reporta algo sobre el mundo: un hecho, una cifra, un evento, lo que alguien dijo o hizo, o un pronóstico. Lo que alguien dijo cuenta como hecho reportado.
- **no:** X es solo un juicio o una exclamación del autor («¡Qué vergüenza!», «Fue una decisión desastrosa»).
- En noticias, `no` es raro.

### T2 · Hoja `T2_valoracion` · ¿Hay valoración del autor? (si / no)

- **si:** fuera de las comillas hay al menos una palabra con la que el autor juzga **claramente**. Pueden ser adjetivos y adverbios («brutal», «polémico», «lamentablemente»), intensificadores o minimizadores («apenas», «increíblemente») o verbos y etiquetas cargadas («despilfarró», «régimen»).
- **no:** no hay, o solo la hay dentro de comillas, o dudas. Si la oración entera es una cita atribuida («"…", afirmó la experta»), es **no**: todo lo que juzga está dentro de la cita.
- No son valoración:
  - las palabras que describen hechos aunque suenen negativas («ataque», «crisis», «muertos»);
  - los cuantificadores («muchos», «varios») y los ordinales («primera»);
  - los verbos neutros («logró», «dio paso a», «incluye»);
  - las frases de contexto, tiempo o causa («Tras la reunión», «A causa de la lluvia»).

### T3 · Hoja `T3T4_borrado` · Copia las palabras valorativas

Solo en las filas con T1 = si y T2 = si; las demás salen en gris.
- Copia de X **literalmente** cada palabra o grupo de palabras valorativas, separados por `|`. Ejemplo: `polémico | , por fortuna,`.
- **Regla de tamaño:** una marca tiene normalmente de 1 a 3 palabras. Si te dan ganas de marcar una cláusula entera, para: eso es contenido (hechos, contexto, quién hizo qué), no valoración, y no se marca. El notebook avisa cuando una marca pasa de 4 palabras.
- Pregúntate por cada marca: «si la quito, ¿se pierde algún hecho?». Si sí, no la marques; si la palabra juzga y además dice un hecho («despilfarró»), márcala y responde T4 = no.
- Incluye la puntuación que deba irse con ellas, como las comas de un inciso.
- **Nunca** marques nada de §3: comillas, cifras, negaciones o verbos de habla. El notebook rechaza las tres primeras.
- La columna `vista_previa` muestra X sin lo marcado. Si no cambia, revisa que copiaste exacto, incluidas las mayúsculas.

### T4 · Misma hoja · ¿La vista previa vale? (si / no)

- **si:** la vista previa es neutral, gramatical y conserva todos los hechos.
- **no:** queda rota («La ministra firmar el decreto») o pierde un hecho («El alcalde 500 millones», porque «despilfarró» también decía que gastó). Hace falta sustituir.

### T5 · Hoja `T5_libre` · Versión libre

Solo en las filas con intervención.
- Si **T4 = si:** ¿tu versión libre sería igual a la vista previa? Marca `igual_a_vista_previa = si` y no escribas nada. Si se te ocurre una versión mejor sustituyendo (p. ej., «régimen» → «gobierno»), marca `no` y escríbela en `ref_libre`.
- Si **T4 = no:** escribe en `ref_libre` la versión con la sustitución mínima («despilfarró» → «gastó»). Deja `igual_a_vista_previa` vacía.
- `ref_libre` viene con X escrita: **edita sobre la copia**. Cambia solo lo valorativo y lo que la edición rompa (una coma, la concordancia, la mayúscula inicial). Nunca resumas, reordenes ni quites hechos secundarios.

## 5. Lo que hace el notebook (no lo anotes)

| Situación | Resultado |
|---|---|
| T2 = no | Sin intervención: la referencia es X exacta |
| T1 = no y T2 = si | Vacío: la referencia es "" |
| T4 = si | Referencia por borrado = X sin lo marcado, con la misma reconstrucción que A y B; si escribiste `ref_libre`, es la segunda referencia |
| T4 = no | Única referencia: `ref_libre` |

Al leer el libro (celda 4.1f), el notebook clasifica cada oración:
- **ERROR**, que se corrige antes de congelar:
  - un valor fuera de lista;
  - una marca que no está en X como palabras completas;
  - una marca con comillas, cifra o negación;
  - una `ref_libre` que perdió una cifra o una cita, o cambió una negación;
  - se editó `ref_libre` en una oración sin intervención;
  - T4 = no con `igual_a_vista_previa = si`.
- **AVISO**, que se revisa:
  - una marca de más de 4 palabras (¿contenido en vez de valoración?);
  - la referencia conserva menos de la mitad de X (¿resumen?);
  - `ref_libre` solo borra, pero marcaste T4 = no;
  - X tiene comillas sin cerrar;
  - la vista previa de Excel no coincide con el borrado por palabras completas.
- **PENDIENTE:** tareas sin hacer.

## 6. Ejemplos (inventados, de MASTER_PLAN §1.2)

| X | T1 | T2 | T3 (marcas) | T4 | T5 | Tipo de caso |
|---|---|---|---|---|---|---|
| El ministerio firmó el decreto. | si | no | — | — | — | sin intervención |
| El incompetente ministro firmó el decreto. | si | si | `incompetente` | si | igual = si | borrado suficiente |
| El polémico ministro, por fortuna, firmó el decreto. | si | si | `polémico \| , por fortuna,` | si | igual = si | borrado suficiente |
| El brutal régimen reprimió la protesta. | si | si | `brutal` | si | igual = no; «El gobierno reprimió la protesta.» | borrado suficiente, dos referencias |
| El alcalde despilfarró 500 millones. | si | si | `despilfarró` | no | «El alcalde gastó 500 millones.» | requiere sustitución |
| El portavoz dijo que la medida es "un desastre absoluto". | si | no (la valoración está entre comillas) | — | — | — | sin intervención |
| El ministerio no publicó el contrato. | si | no | — | — | — | sin intervención |
| ¡Qué vergüenza de gobierno! | no | si | — | — | — | vacío |

**Lo que no se marca** (errores típicos de la calibración, con ejemplos inventados):

| X | Marca equivocada | Por qué | Correcto |
|---|---|---|---|
| Tras meses de retrasos, el polémico alcalde inauguró el puente. | `Tras meses de retrasos,` | Es contexto (un hecho) | `polémico` |
| "Es una vergüenza y un abuso", afirmó la diputada. | `vergüenza \| abuso` | Está dentro de la cita | T2 = no |
| Muchos vecinos asistieron a la primera reunión. | `Muchos \| primera` | Cuantificador y ordinal: no juzgan | T2 = no |
| La empresa logró cerrar el acuerdo, según su director. | `logró cerrar el acuerdo` | Es el hecho principal | T2 = no |
| El gobierno, con su habitual torpeza, retrasó el pago de las pensiones. | `retrasó el pago de las pensiones` | Es el hecho; la valoración es otra | `, con su habitual torpeza,` |

## 7. Limitaciones que se reportan (consecuencia del criterio conservador)

1. Una sola anotadora o anotador, sin acuerdo entre personas.
2. La valoración dentro de comillas nunca se edita, aunque sean comillas del propio autor. Algunas oraciones subjetivas quedan como «sin intervención». En la calibración, la valoración estaba entre comillas en 5 de las 10 oraciones con T2 = si. En dos de ellas, una cita atribuida a un analista y un fragmento de una carta, la persona anotadora consideró que convenía editarla; se mantuvo la regla (§8).
3. Tampoco se editan los verbos de habla con carga («admitió») ni las expresiones valorativas que contienen una negación («sin precedentes»). Es más conservador que WNC, que sí los cambia.
4. Ante la duda, T2 = no. Esto puede subestimar la necesidad de intervención.
5. Solo comillas, cifras y negaciones se comprueban automáticamente. Entidades, atribución fuera de comillas y especulación dependen de la anotación.
6. La referencia por borrado sigue literalmente lo marcado. Cuando borrar basta, la versión libre solo existe si la escribiste.
7. La muestra son 50 oraciones de test: los intervalos de confianza son amplios.

## 8. Lecciones de la calibración v0.1

En la v0.1 (una hoja, referencias escritas desde cero), 6 de las 14 referencias escritas conservaban menos de la mitad de X: eran resúmenes. En 4 oraciones se editaron citas o se quitó la atribución, y hubo errores de formato. Las tildes se dañaron al guardar en CSV. Por eso ahora:
- se marcan palabras en lugar de escribir;
- se escribe solo la versión libre y sobre la copia;
- las comillas, cifras y negaciones quedan fuera de la anotación;
- el libro es `.xlsx`.

En la primera calibración con el libro por tareas (2026-12-02), T1 y T2 salieron coherentes con la guía: 10 oraciones sin intervención, todas OK. En las 10 oraciones con T2 = si, en cambio, las marcas de T3 abarcaron cláusulas enteras, citas, cifras y una negación, y en un caso la oración completa; 7 de esas referencias conservaban entre el 0 y el 33 % de X. Era otra vez un resumen en lugar de quitar solo la valoración. Por eso se añadieron:
- la regla de tamaño de T3 y la pregunta «¿se pierde algún hecho?»;
- la lista de lo que no es valoración en T2, incluido el caso de la oración que es entera una cita;
- la tabla de lo que no se marca;
- el aviso del notebook por marca de más de 4 palabras.

Segunda pasada (2026-12-02), sobre las 10 oraciones con T2 = si: tres pasaron a T2 = no y las marcas se acortaron. Quedaron 10 OK, 7 ERROR y 3 AVISO, todos de reglas que ya estaban en la guía y que el notebook detecta:
- palabras marcadas dentro de comillas (5 oraciones);
- una marca copiada sin tilde;
- una `ref_libre` que resume y pierde una cifra y una cita;
- una `ref_libre` editada en una oración que pasó a T2 = no.

En dos notas, la persona anotadora propuso tratar una cita atribuida como si no tuviera comillas («tiene contenido de aporte») y dijo que otras comillas no eran de cita. Se mantiene la regla conservadora: cualquier texto entre comillas queda fuera de la edición, y §3 lo aclara.

Como no hacía falta cambiar reglas, la guía se congela como 1.0. El libro de calibración queda como registro (`calibracion_val_pasada1.xlsx` y `calibracion_val.xlsx`): no es una referencia de evaluación. En test, todos los ERROR se corrigen antes de congelar las referencias (§5).

## 9. Lo que esta guía no es

No es una evaluación ciega de las salidas de A, B o C (descartada, D14) ni verifica la veracidad de los hechos.
