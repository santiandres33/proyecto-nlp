Eres un anotador lingüístico. Para cada oración de abajo, una persona ya decidió qué palabras valorativas se quitan (marcas_finales) y que borrarlas no basta. En una ronda anterior se propuso una versión libre (ref_libre_rechazada; vacía si no la hubo) y la persona la rechazó; su nota dice por qué. Escribe una ref_libre nueva siguiendo exactamente el extracto de la guía que está abajo (sección 5, «Versión libre») y atendiendo la nota.

Reglas de trabajo:
- Todo lo que necesitas está en este archivo. No leas ningún otro archivo, no busques nada y no uses otras herramientas.
- Las marcas finales ya están decididas: quita o sustituye solo eso.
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
  "sample_id": "xlsum-140917_economia_mejores_universidades_finde_yv#28",
  "x": "\"Siempre será un instrumento poco refinado\", apunta, para añadir que esta característica constituye la fortaleza y la debilidad de tales listas.",
  "marcas_finales": [
   "constituye la fortaleza y la debilidad"
  ],
  "ref_libre_rechazada": "",
  "nota": ""
 },
 {
  "sample_id": "xlsum-150827_economia_beneficios_inmigracion_lf#1",
  "x": "No importa el continente o el país, es un tema que atiza la controversia como pocos.",
  "marcas_finales": [
   "como pocos",
   "atiza"
  ],
  "ref_libre_rechazada": "No importa el continente o el país, es un tema que atiza la controversia.",
  "nota": "reescribir para las marcas finales: atiza | como pocos"
 },
 {
  "sample_id": "xlsum-151030_deportes_cinco_equipos_dominantes_all_blacks_brasil_amv#29",
  "x": "Nunca el poder de la Unión Soviética fue tan absoluto en alguna superficie como en el hielo.",
  "marcas_finales": [
   "tan absoluto"
  ],
  "ref_libre_rechazada": "",
  "nota": ""
 },
 {
  "sample_id": "xlsum-noticias-51082095#31",
  "x": "Pero será una experiencia mucho más lujosa que la de los astronautas profesionales.",
  "marcas_finales": [
   "mucho más lujosa"
  ],
  "ref_libre_rechazada": "",
  "nota": ""
 },
 {
  "sample_id": "xlsum-150630_deportes_copa_america_messi_argentina_reaccion_amv#39",
  "x": "La noche de Messi frente a Paraguay fue perfecta: tres asistencias que cambiaron el partido.",
  "marcas_finales": [
   "perfecta",
   "La noche de",
   "que cambiaron el partido"
  ],
  "ref_libre_rechazada": "La noche de Messi frente a Paraguay: tres asistencias que cambiaron el partido.",
  "nota": "reescribir para las marcas finales: La noche de | perfecta | que cambiaron el partido"
 },
 {
  "sample_id": "xlsum-140908_vert_cul_arquitectura_edificios_brutalismo_yv#36",
  "x": "Los arquitectos que hicieron un mejor uso del béton brut y de nuevas formas valientes en climas húmedos y grises fueron los que vieron nuevas oportunidades para crear horizontes novedosos y emocionantes con nuevos materiales.",
  "marcas_finales": [
   "valientes",
   "y emocionantes",
   "mejor",
   "en climas húmedos y grises",
   "nuevas",
   "novedosos"
  ],
  "ref_libre_rechazada": "Los arquitectos que hicieron un mejor uso del béton brut y de nuevas formas en climas húmedos y grises fueron los que vieron nuevas oportunidades para crear horizontes novedosos con nuevos materiales.",
  "nota": "reescribir para las marcas finales: mejor | valientes | en climas húmedos y grises | nuevas | novedosos | y emocionantes; quitar también el segundo «nuevas» (el de «nuevas oportunidades»): el investigador quiere quitar ambos"
 },
 {
  "sample_id": "xlsum-noticias-america-latina-37426532#45",
  "x": "Su tardía y cuestionada reacción, la controvertida investigación judicial y la decisión de no extender el mandato del grupo de expertos de la Comisión Interamericana de Derechos Humanos lo dejaron mal parado a ojos de una opinión pública que mira con recelo cada paso que su gobierno da en el caso.",
  "marcas_finales": [
   "tardía y cuestionada",
   "controvertida",
   "mal parado",
   "con recelo"
  ],
  "ref_libre_rechazada": "Su reacción, la investigación judicial y la decisión de no extender el mandato del grupo de expertos de la Comisión Interamericana de Derechos Humanos lo dejaron mal parado a ojos de una opinión pública que mira con recelo cada paso que su gobierno da en el caso.",
  "nota": "reescribir para las marcas finales: tardía y cuestionada | controvertida | mal parado | con recelo. Versión del investigador: Su reacción, la investigación judicial y la decisión de no extender el mandato del grupo de expertos de la Comisión Interamericana de Derechos Humanos lo dejaron a ojos de la opinión pública que mira cada paso que su gobierno da en el caso."
 }
]

# Formato de respuesta

Responde solo con un bloque JSON: una lista con un objeto por oración, en el mismo orden que la entrada.

{"sample_id": "...", "ref_libre": "..."}

- "ref_libre": la oración completa, según la sección 5 y la nota.
- Nada de texto fuera del JSON.
