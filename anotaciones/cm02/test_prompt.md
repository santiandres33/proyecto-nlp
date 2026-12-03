Eres un anotador lingüístico. Vas a proponer marcas, candidatas y versiones libres para referencias de neutralización de oraciones de noticias en español (BBC Mundo), siguiendo exactamente el extracto de la guía que está abajo.

Reglas de trabajo:
- Todo lo que necesitas está en este archivo. No leas ningún otro archivo, no busques nada y no uses otras herramientas.
- No sabes qué decidió la persona sobre cada oración: decide tú, aplicando la guía, si hay algo marcable. Muchas oraciones no tienen valoración del autor; entonces devuelve "marcas": [].
- Tu tarea es la de la sección 5 de la guía, incluidas las candidatas.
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
  "sample_id": "xlsum-noticias-internacional-36895719#15",
  "x": "La intervención de Jordan fue celebrada por jugadores como Carmelo Anthony -uno de los más activos en la discusión sobre el tema de la violencia policial- quien dijo que \"ya era hora\" que la antigua estrella se pronunciara sobre las muertes de jóvenes negros a manos de la policía."
 },
 {
  "sample_id": "xlsum-noticias-45355426#54",
  "x": "La magnitud de sus objetivos implica que es probable que las batallas regulatorias continúen en el futuro inmediato, a medida que más ciudades intentan dar forma y controlar su impacto."
 },
 {
  "sample_id": "xlsum-deportes-43896766#26",
  "x": "Pero nunca había pensado eso en mi vida, ni siquiera de niño."
 },
 {
  "sample_id": "xlsum-noticias-internacional-49662580#47",
  "x": "El secretario de Estado de Estados Unidos, Mike Pompeo, describió el reporte de CNN como \"sustancialmente inexacto\"."
 },
 {
  "sample_id": "xlsum-noticias-internacional-38080702#1",
  "x": "\"Justo cuando los coreanos pensaron que el escándalo ya había pasado el límite de lo surreal, la oficina de la presidenta ha dicho que adquirió un paquete de tabletas de Viagra el pasado diciembre\", informó el corresponsal de la BBC en Corea del Sur Stephen Evans."
 },
 {
  "sample_id": "xlsum-130124_tecnologia_etiqueta_smartphone_aa#31",
  "x": "Pero si no queremos perder puntos con nuestros compañeros y superiores, Rachel Wagner, experta en etiqueta y protocolo, lleva desde 2010 difundiendo seis normas esenciales de conducta con smartphones en el lugar de trabajo."
 },
 {
  "sample_id": "xlsum-noticias-36691109#4",
  "x": "El pasado 16 de marzo, autoridades federales anunciaron que Ryan Collins, de 36 años y originario de Pensilvania, aceptó declararse culpable por hackear las cuentas de 100 personas, incluyendo algunos famosos, y de bajar videos y fotografías de desnudos."
 },
 {
  "sample_id": "xlsum-160224_emmanuel_lubezki_perfil_oscar_cine_an#37",
  "x": "Y para eso se toma su tiempo."
 },
 {
  "sample_id": "xlsum-noticias-america-latina-36523612#29",
  "x": "\"Él es mi mayor ejemplo porque es el menor y es quien realmente aquí ha logrado todo\", dijo entre lágrimas."
 },
 {
  "sample_id": "xlsum-130225_paro_colombia_cafe_uribistas_izquierda_msd#4",
  "x": "La situación tuvo el lunes su paroxismo."
 },
 {
  "sample_id": "xlsum-130527_ultnot_libano_siria_ataque_men#2",
  "x": "No se sabe quién pudo haber disparado el cohete."
 },
 {
  "sample_id": "xlsum-130903_siria_analisis_armas_quimicas_en#2",
  "x": "El estudio será realizado por la Organización para la Prohibición de Armas Químicas (OPAQ) bajo los auspicios de Naciones Unidas."
 },
 {
  "sample_id": "xlsum-140917_economia_mejores_universidades_finde_yv#28",
  "x": "\"Siempre será un instrumento poco refinado\", apunta, para añadir que esta característica constituye la fortaleza y la debilidad de tales listas."
 },
 {
  "sample_id": "xlsum-131207_sorteo_mundial_brasil_2014_entrenadores_mr#23",
  "x": "A partir de ahora hay que empezar a trabajar en función de eso."
 },
 {
  "sample_id": "xlsum-noticias-37312137#41",
  "x": "Ella influye en cualquiera en un radio de 15 kilómetros."
 },
 {
  "sample_id": "xlsum-130828_salud_sueno_dormir_bien_gtg#8",
  "x": "Pero todavía deja pasar los ruidos que nos pueden despertar."
 },
 {
  "sample_id": "xlsum-noticias-41352041#8",
  "x": "Así que no hay razón para preocuparse todavía."
 },
 {
  "sample_id": "xlsum-noticias-55327254#63",
  "x": "Y no hay que olvidarse de disminuir los gastos."
 },
 {
  "sample_id": "xlsum-noticias-45303762#27",
  "x": "En una de las sesiones de entrenamiento de KSI en Manchester antes de la pelea, el fanático británico Shaf Miah, de 25 años, dijo que este tipo de duelo es \"el próximo nivel de las peleas en internet\"."
 },
 {
  "sample_id": "xlsum-150804_japon_negacionistas_crimenes_sexuales_segunda_guerra_mundial_ac#20",
  "x": "Es cuando le pregunto sobre el tema de las \"mujeres de confort coreanas\" que son las más indignantes negaciones de Tamogami."
 },
 {
  "sample_id": "xlsum-150827_economia_beneficios_inmigracion_lf#1",
  "x": "No importa el continente o el país, es un tema que atiza la controversia como pocos."
 },
 {
  "sample_id": "xlsum-150611_vert_cap_hecho_en_china_marcas_lujo_calidad_finde_yv#60",
  "x": "La clase media china aprendió a beber vino."
 },
 {
  "sample_id": "xlsum-especial-50898646#44",
  "x": "\"La gente quiere ser creativa y sorprender al destinatario\", dice Dunn, \"pero el mejor regalo será lo que diga que quiere\"."
 },
 {
  "sample_id": "xlsum-151030_deportes_cinco_equipos_dominantes_all_blacks_brasil_amv#29",
  "x": "Nunca el poder de la Unión Soviética fue tan absoluto en alguna superficie como en el hielo."
 },
 {
  "sample_id": "xlsum-151216_economia_venezuela_brasil_mexico_flujo_financiero_ilicito_il#15",
  "x": "Con la excepción de 2009, cuando se registra plenamente el impacto del estallido financiero, los flujos ilícitos crecieron en todo el mundo gracias al incremento de los tres pilares del actual modelo global: el comercio interno entre multinacionales, la desregulación financiera y los paraísos fiscales."
 },
 {
  "sample_id": "xlsum-121211_cigarrillos_inventor_james_buchanan_duke_np#45",
  "x": "El aumento del tabaquismo entre las mujeres y los niños alimentaba la preocupación sobre la decadencia moral de la sociedad."
 },
 {
  "sample_id": "xlsum-noticias-51082095#31",
  "x": "Pero será una experiencia mucho más lujosa que la de los astronautas profesionales."
 },
 {
  "sample_id": "xlsum-150630_deportes_copa_america_messi_argentina_reaccion_amv#39",
  "x": "La noche de Messi frente a Paraguay fue perfecta: tres asistencias que cambiaron el partido."
 },
 {
  "sample_id": "xlsum-noticias-39127792#47",
  "x": "La tradicional danza del hombre con la espada también tiene su emoticono."
 },
 {
  "sample_id": "xlsum-noticias-america-latina-36601475#10",
  "x": "Otro elemento clave es el hecho del gran respaldo internacional con que cuenta el acuerdo, y que en el jueves se podrá constatar con la presencia del secretario general de Naciones Unidas en La Habana, Ban Ki-moon y de representantes de EE.UU., la Unión Europea y Noruega, así como los mandatarios de Cuba, Venezuela y Chile, entre otros."
 },
 {
  "sample_id": "xlsum-150812_richard_blanco_cuba_eeuu_poeta_izamiento_ao#28",
  "x": "Blanco reconoce que el mensaje del poema también es político."
 },
 {
  "sample_id": "xlsum-130620_brasil_protesta_simbolos#16",
  "x": "Con la Primavera Árabe, parecía que había algo diferente."
 },
 {
  "sample_id": "xlsum-noticias-44924284#31",
  "x": "Eso sin mencionar todo lo que pagué por arreglar este desastre."
 },
 {
  "sample_id": "xlsum-140711_ciencia_cousteau_un_mes_bajo_el_mar_np#9",
  "x": "El laboratorio submarino está ubicado a 20 metros bajo el mar en los Cayos de Florida y está gestionado por la Universidad Internacional de Florida (FIU, por sus siglas en inglés)."
 },
 {
  "sample_id": "xlsum-150320_tecnologia_ejercito_troles_kremlin_finde_kv#34",
  "x": "\"El objetivo primordial de los troles en internet no es tanto la efectividad, es la modificación de la postura política de la audiencia\", le dijo al periódico Moy Rayon."
 },
 {
  "sample_id": "xlsum-noticias-internacional-39514618#1",
  "x": "En América Latina puede parecer extraño que los padres sean penalizados por las ausencias escolares de sus hijos."
 },
 {
  "sample_id": "xlsum-noticias-43226407#11",
  "x": "Tiene un campo de visión de 180 grados, 10 metros de alcance, visión nocturna, y una batería recargable que dura un año."
 },
 {
  "sample_id": "xlsum-140908_vert_cul_arquitectura_edificios_brutalismo_yv#36",
  "x": "Los arquitectos que hicieron un mejor uso del béton brut y de nuevas formas valientes en climas húmedos y grises fueron los que vieron nuevas oportunidades para crear horizontes novedosos y emocionantes con nuevos materiales."
 },
 {
  "sample_id": "xlsum-noticias-america-latina-56847851#86",
  "x": "No entiendo a la gente que organiza fiestas clandestinas o se saltan el toque de queda."
 },
 {
  "sample_id": "xlsum-noticias-36947387#36",
  "x": "El tejido cerebral es un recurso vital de investigación."
 },
 {
  "sample_id": "xlsum-140313_ciencia_verde_alternativas_cremacion_promesion_resomacion_np#5",
  "x": "Por su parte, Sandy Sullivan, desarrollador escocés de la resomación, afirma que su método utiliza la octava parte de la energía que se emplea para la cremación y reduce las emisiones de carbono en un 35%."
 },
 {
  "sample_id": "xlsum-noticias-41859361#27",
  "x": "Y defiende que hay \"muchas otras cosas\" por las que deberíamos preocuparnos en estos momentos y que conciernen a las áreas en las que debe mejorar la inteligencia artificial."
 },
 {
  "sample_id": "xlsum-noticias-america-latina-37426532#45",
  "x": "Su tardía y cuestionada reacción, la controvertida investigación judicial y la decisión de no extender el mandato del grupo de expertos de la Comisión Interamericana de Derechos Humanos lo dejaron mal parado a ojos de una opinión pública que mira con recelo cada paso que su gobierno da en el caso."
 },
 {
  "sample_id": "xlsum-noticias-america-latina-36669700#48",
  "x": "Pero lo encontró el Ejército."
 },
 {
  "sample_id": "xlsum-noticias-50365695#28",
  "x": "Hasta niños en zonas de conflicto o campos de refugiados pueden ver versiones de Plaza Sésmo."
 },
 {
  "sample_id": "xlsum-noticias-48841848#26",
  "x": "El hecho de que los propios jefes consideren legítima la atribución de tareas adicionales, dada de la presunción de que a sus empleados les gusta lo que hacen, lleva en muchos casos a peores condiciones de trabajo."
 },
 {
  "sample_id": "xlsum-noticias-53902951#16",
  "x": "Su principal problema no es que su mundo sea en blanco y negro, sino que la luz brillante les causa tremendas molestias y pueden quedar cegadas por la luz del sol."
 },
 {
  "sample_id": "xlsum-noticias-internacional-38463901#8",
  "x": "En el diario Times of Israel, el periodista Avi Issacharoff, afirmó que Kerry tan solo estableció principios que \"cualquier persona razonable sabe que serían la base para una futura negociación entre las partes\"."
 },
 {
  "sample_id": "xlsum-noticias-internacional-55653386#18",
  "x": "La resolución aprobada este miércoles contiene un único artículo de impeachment contra Trump, que lo acusa de incitar a la insurrección contra el gobierno, una imputación que encajaría en el apartado de \"altos crímenes y delitos\" que contempla el artículo constitucional."
 },
 {
  "sample_id": "xlsum-noticias-50525974#33",
  "x": "Las zarigüeyas pueden quemarse, sí, pero también pueden esconderse en los agujeros de los árboles."
 }
]

# Formato de respuesta

Responde solo con un bloque JSON: una lista con un objeto por oración, en el mismo orden que la entrada.

{"sample_id": "...", "marcas": ["...", "..."], "candidatas": ["...", "..."], "ref_libre": "..."}

- "marcas": lo que quitarías. Subcadenas copiadas literalmente de x (mismas mayúsculas, tildes, comillas, espacios y puntuación), sin solaparse y en el orden en que aparecen en x. Lista vacía si no hay nada marcable.
- "candidatas": otras palabras o grupos dudosos que no quitarías (sección 5). Mismas reglas de copia literal; sin solaparse entre sí ni con las marcas; en el orden en que aparecen en x. Entre marcas y candidatas, como máximo 6 por oración. Lista vacía si no hay.
- "ref_libre": la oración completa, según la sección 5, para tus marcas. Cadena vacía si "marcas" está vacía.
- Nada de texto fuera del JSON.
