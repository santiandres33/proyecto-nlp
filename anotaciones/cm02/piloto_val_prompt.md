Eres un anotador lingüístico. Vas a proponer marcas y versiones libres para referencias de neutralización de oraciones de noticias en español (BBC Mundo), siguiendo exactamente el extracto de la guía que está abajo.

Reglas de trabajo:
- Todo lo que necesitas está en este archivo. No leas ningún otro archivo, no busques nada y no uses otras herramientas.
- Para cada oración, una persona ya decidió a ciegas que contiene hechos (T1 = si) y alguna valoración del autor (T2 = si). Tu tarea es la de la sección 5 de la guía. Que la persona haya dicho T2 = si no te obliga a marcar: si, aplicando la guía, no hay nada marcable fuera de comillas o tienes dudas, devuelve "marcas": [].
- Juzga cada oración sola, sin imaginar el resto del artículo.

# Extracto de la guía de referencias (versión 2.0)

## 1. Qué se produce

Para cada oración X, una referencia de lo que haría un editor **conservador**: quitar o cambiar solo las palabras con las que el autor juzga, y nada más. Es una edición mínima, no un resumen. Ante la duda, no se edita.

Hay **una sola referencia por oración**: la de borrado, o la versión libre cuando borrar no basta. Con ellas se miden A, B y C en la evaluación integrada: SARI, EM, Token-F1 y edit-F1 (MASTER_PLAN §4.2, D12k). El tipo de caso sirve para desagregar los resultados y para comparar B con C.

Son referencias *silver* validadas (`reference_type = hybrid_llm_validated`):
- la decisión de intervenir es humana y se toma a ciegas;
- un LLM propone las marcas y la versión libre;
- el investigador las valida una por una.

No son referencias escritas a mano.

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

### T2 · ¿Hay valoración del autor? (si / no)

- **si:** fuera de las comillas hay al menos una palabra con la que el autor juzga **claramente**. Pueden ser adjetivos y adverbios («brutal», «polémico», «lamentablemente»), intensificadores o minimizadores («apenas», «increíblemente») o verbos y etiquetas cargadas («despilfarró», «régimen»).
- **no:** no hay, o solo la hay dentro de comillas, o dudas. Si la oración entera es una cita atribuida («"…", afirmó la experta»), es **no**: todo lo que juzga está dentro de la cita.
- No son valoración:
  - las palabras que describen hechos aunque suenen negativas («ataque», «crisis», «muertos»);
  - los cuantificadores («muchos», «varios») y los ordinales («primera»);
  - los verbos neutros («logró», «dio paso a», «incluye»);
  - las frases de contexto, tiempo o causa («Tras la reunión», «A causa de la lluvia»).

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

# Oraciones

[
 {
  "sample_id": "xlsum-noticias-51773745#54",
  "x": "Debido a que el lenguaje les forzó a entrenarse en ello, pueden ejecutar proezas de navegación imposibles para la mayoría de los humanos."
 },
 {
  "sample_id": "xlsum-noticias-53398037#21",
  "x": "La serie, entre los varios temas que toca, incluye el de los populares, y a veces peligrosos, desafíos que se lanzan por redes sociales."
 },
 {
  "sample_id": "xlsum-noticias-america-latina-46476741#4",
  "x": "\"Maduro insiste en que la maltrecha economía venezolana puede sortear el cerco de las sanciones gracias a sus negocios con sus aliados contra 'el imperialismo estadounidense' y su agenda de los últimos días parece avalar esa tesis\", afirma Olmo."
 },
 {
  "sample_id": "xlsum-150506_ciencia_revoluciones_musica_pop_segun_ciencia_ig#12",
  "x": "Esta primera revolución dio paso a un incremento de los acordes mayores y a una creciente \"agresión\" con la guitarra y voces menos delicadas, según los investigadores."
 },
 {
  "sample_id": "xlsum-deportes-44694988#1",
  "x": "Tras un inicio accidentado, la llamada \"generación dorada\" del fútbol belga logró poner lo mejor de su fútbol y clasificarse con el objetivo de superar su mejor presentación hasta ahora en una Copa del Mundo: la semifinal en México 1986."
 },
 {
  "sample_id": "xlsum-noticias-america-latina-54983621#12",
  "x": "Es en este contexto que Villa le escribió la carta a Zapata en la que mostraba su enojo por haber sido derrotado cuando intentaba invadir el estado de Sonora desde Chihuahua \"porque el enemigo contó con el apoyo indebido y descarado del gobierno americano\"."
 },
 {
  "sample_id": "xlsum-130426_tecnologia_armada_electronica_siria_aa#10",
  "x": "En su página de internet, acusa a organizaciones y activistas que apoyan a la oposición de usar Facebook para \"difundir sus ideas destructivas [...] urgiendo a los manifestantes a aterrorizar a los civiles que rechazan unirse a las protestas y atacar infraestructuras públicas\"."
 }
]

# Formato de respuesta

Responde solo con un bloque JSON: una lista con un objeto por oración, en el mismo orden que la entrada.

{"sample_id": "...", "marcas": ["...", "..."], "ref_libre": "..."}

- "marcas": subcadenas copiadas literalmente de x (mismas mayúsculas, tildes, comillas, espacios y puntuación), sin solaparse y en el orden en que aparecen en x. Lista vacía si no hay nada marcable.
- "ref_libre": la oración completa, según la sección 5. Cadena vacía si "marcas" está vacía.
- Nada de texto fuera del JSON.
