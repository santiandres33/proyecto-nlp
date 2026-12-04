# Guion del video: Detección de subjetividad y rescate por edición mínima en noticias

**Duración objetivo:** unos 13 min (máximo 15), en 15 diapositivas.

**Cómo usar este guion**
- **En pantalla:** lo que va en la diapositiva (título, texto corto y figura).
- **Decir:** el texto para leer o parafrasear.
- **Señalar:** adónde llevar la atención con el puntero o el cursor.
- **Tiempos:** calculados a 135 palabras por minuto más 3 s de transición por diapositiva. Si hablas más despacio, mira «Ajustes de tiempo» al final.
- **Cifras:** salen de `informe/consolidado/informe_consolidado.md`, que a su vez sale de las tablas congeladas de E10. En la diapositiva van con su IC; en voz se dicen sin IC, salvo cuando importa para la conclusión.
- **Nombres:** Detector, Editores A, B y C, y Auditor. No usar códigos internos (B1, B5, D##) en voz.

**Antes de grabar**
- Las figuras del notebook llevan títulos con nombres internos (F3, B1, y_raw, D07, D26, D29). Recortar el título de la imagen y usar el de la diapositiva.
- El diagrama de flujo del autor (figura 4) dice B1 y B5: poner encima los rótulos «Detector» y «Auditor».
- Las figuras están en `informe/consolidado/figuras/`.

---

## 1. Portada · 0:00–0:25 (~25 s)

**En pantalla**
- Título: *Detección de subjetividad y rescate por edición mínima en noticias*
- Subtítulo: *Tres estrategias y su transferencia al español*
- Santiago Andrés Sarmiento Bernal · Universidad de los Andes · [curso y fecha]

**Decir**
> Hola. Soy Santiago Sarmiento y voy a presentar mi proyecto: cómo detectar las oraciones subjetivas de una noticia y rescatar lo que reportan con una edición mínima, comparando tres estrategias y probando su transferencia al español. Voy a contar los objetivos, la metodología, los resultados principales y las conclusiones.

---

## 2. El problema · 0:25–1:26 (~61 s)

**En pantalla**
- Título: *La desinformación también llega como ruido*
- El ejemplo de los dos medios, con colores:
  - Medio 1: «El gobierno, **por fin**, aprobó la **esperada** reforma tributaria, **que sin duda reactivará la economía**.» → «El gobierno aprobó la reforma tributaria.» *(basta borrar)*
  - Medio 2: «El gobierno **impuso a la fuerza** una reforma tributaria **impopular** **que hundirá a la clase media**.» → «El gobierno aprobó una reforma tributaria.» *(hay que sustituir)*
  - Un color para la valoración del autor y otro para el pronóstico sin fuente.
- Abajo: *Clasificar la oración entera no sirve: descartarla pierde el hecho; conservarla arrastra la opinión.*

**Señalar:** primero las palabras resaltadas; luego, las dos versiones rescatadas, que dicen lo mismo.

**Decir**
> La desinformación no llega solo como noticias falsas: también llega como ruido. Muchas noticias mezclan lo que pasó con la opinión de quien lo cuenta. En este ejemplo construido, dos medios cuentan el mismo hecho. Uno dice que el gobierno, «por fin», aprobó la «esperada» reforma, que «sin duda» reactivará la economía. El otro, que la «impuso a la fuerza» y que «hundirá» a la clase media.
>
> Si descarto la oración entera por subjetiva, pierdo el hecho: se aprobó una reforma tributaria. Si la conservo, arrastro la opinión. La idea es rescatarla: quitar la valoración y quedarse con lo que se reporta. Y fíjense: en el primer caso basta con borrar; en el segundo hay que sustituir «impuso a la fuerza» por «aprobó». Esa diferencia ordena las estrategias que comparo.

---

## 3. Objetivo y preguntas · 1:26–2:21 (~56 s)

**En pantalla**
- Título: *Objetivo*
- *Recuperar, oración por oración, lo que la noticia reporta, sin la carga valorativa del autor.*
- *El sistema no decide si un hecho es verdadero.*
- Esquema pequeño: **Detector** → **Editor** (A / B / C) → **Auditor**
- Preguntas:
  1. ¿Qué tan bien detecta la subjetividad un único modelo multilingüe, y cómo transfiere al español?
  2. **A frente a B:** con la misma garantía de solo borrar, ¿etiquetador entrenado o LLM restringido?
  3. **B frente a C:** ¿qué se gana y qué se pierde al dejar que el LLM sustituya?
  4. **A frente a C:** eficacia, invasividad y cómputo.
  5. En el sistema completo en español, ¿cuánto pesa el error del Detector?

**Decir**
> El objetivo es aportar claridad: recuperar, oración por oración, lo que se reporta, para comparar medios, resumir y apoyar la verificación. El sistema no decide si un hecho es verdadero.
>
> Propongo tres pasos: un Detector que decide si la oración es objetiva o subjetiva, un editor que rescata las subjetivas y un Auditor que revisa cada edición. Comparo tres editores, y de ahí salen cinco preguntas: qué tan bien detecta el Detector y si transfiere al español; A frente a B, con la misma garantía de solo borrar; B frente a C, qué cambia si el LLM puede sustituir; A frente a C, las dos estrategias más distintas; y cuánto pesa el error del Detector en el sistema completo.

---

## 4. Alcance · 2:21–2:52 (~30 s)

**En pantalla**
- Título: *Del objetivo inicial al alcance ejecutado*
- Dos ejes:
  - **Eje 1, valoración del autor** (opiniones, lenguaje cargado) → *lo que mide y edita el sistema*
  - **Eje 2, modalidad** (lo ocurrido frente a lo hipotético o proyectado) → *fuera: no hay datos en español*
- *Fuera de alcance: veracidad y sesgo de cobertura.*
- *Reducción del alcance para evitar el scope creep:* filtro de modalidad, destilación con dos LLM, traducción de datos, cascada híbrida y contexto de párrafo → trabajo futuro.

**Decir**
> El objetivo inicial era más amplio: quitar también los pronósticos y las especulaciones del medio. Pero no había datos en español para eso. Antes de implementar, acoté el alcance al núcleo, la valoración del autor, para evitar que el proyecto creciera sin control. La modalidad, la traducción de datos y otras extensiones quedaron como trabajo futuro, y la veracidad queda fuera.

---

## 5. Datos · 2:52–3:56 (~64 s)

**En pantalla**
- Título: *Datos: ningún conjunto en español sirve para entrenar*

| Conjunto | Idioma | Para qué | Tamaño |
|---|---|---|---|
| CheckThat! 2025 | 5 idiomas en train y 9 en test, sin español | Entrenar y evaluar el Detector | 6.418 train · 3.120 test |
| WNC | inglés (Wikipedia) | Entrenar A; ejemplos para B y C; evaluar | 53.803 train · 1.000 test |
| MBBMD | español (prensa de España) | Solo evaluación | 1.760 oraciones |
| XL-Sum | español (BBC Mundo) | Sistema completo | 127.125 oraciones → muestra de 50 |

- Nota pequeña: *13 conjuntos evaluados; se usan 4.*
- Opcional, a un lado: `figura_01_checkthat_clases.png` (la clase subjetiva es minoritaria y cambia entre desarrollo y test).

**Decir**
> Aquí está el reto principal: no hay datos de entrenamiento en español para estas tareas. De trece conjuntos evaluados, usé cuatro. CheckThat! 2025, de subjetividad por oración en noticias, tiene cinco idiomas para entrenar y nueve en test, pero no español: con él entreno y evalúo el Detector. WNC trae oraciones de Wikipedia en inglés antes y después de neutralizarlas: con él entreno el Editor A y saco los ejemplos del LLM. Y hay dos conjuntos en español solo para evaluar: MBBMD, con el sesgo marcado en prensa española, y XL-Sum, con noticias de BBC Mundo, para el sistema completo. La analítica descriptiva mostró que la clase subjetiva es minoritaria; por eso uso macro-F1. La estrategia, entonces, es la transferencia: el Detector aprende en cinco idiomas, los editores en inglés, y todo se evalúa en español.

---

## 6. Flujo del sistema · 3:56–4:42 (~46 s)

**En pantalla:** `figura_04_flujo_general.jpg`, con los rótulos «Detector» sobre B1 y «Auditor» sobre B5.

**Señalar:** el Detector → las ramas OBJ y SUBJ → A, B y C en paralelo → el Auditor → los cuatro tipos de salida.

**Decir**
> Este es el flujo. Cada oración entra al Detector, un mDeBERTa multilingüe ajustado con CheckThat!. Si es objetiva, se copia tal cual; si es subjetiva, pasa a un editor. A, B y C no van en serie: son alternativas que reciben exactamente la misma entrada, para que la comparación sea justa. Luego, el Auditor revisa solo las ediciones. Cada editor devuelve una copia, una edición, una oración vacía o un fallo, y los cuento por separado. En inglés y en MBBMD evalúo los editores solos, sin el Detector; solo en XL-Sum se recorre el flujo completo.

---

## 7. Los tres editores · 4:42–5:39 (~57 s)

**En pantalla:** las tres figuras `figura_05a_editor_a.png`, `figura_05b_editor_b.png` y `figura_05c_editor_c.png` en columnas, o esta tabla:

| | Editor A | Editor B | Editor C |
|---|---|---|---|
| Modelo | mDeBERTa-v3-base ajustado | Qwen2.5-7B-Instruct, sin ajuste | el mismo Qwen |
| Aprende con | 28.043 pares de WNC (~11 min) | 8 ejemplos | 16 ejemplos |
| Salida | conservar o borrar cada palabra (τ = 0,59) | conservar o borrar, con decodificación restringida | reescritura libre |
| Garantía | solo borra | solo borra | puede sustituir |

- Ejemplo de máscara: «nighy · is · **well** · known · for …» → K · K · **D** · K · K …

**Decir**
> El Editor A es un etiquetador: el mismo mDeBERTa, ajustado con unos 28 mil pares de WNC en unos 11 minutos, que decide palabra por palabra si conservar o borrar. El Editor B es un LLM de 7 mil millones de parámetros, Qwen 2.5, sin ajuste y con 8 ejemplos, pero con decodificación restringida: en cada paso solo puede elegir K, conservar, o D, borrar. A y B comparten la reconstrucción, así que su salida siempre es una subsecuencia de la entrada, sin palabras nuevas. El Editor C es el mismo Qwen, con 16 ejemplos y libertad para reescribir. El número de ejemplos y el umbral de A se eligieron en desarrollo, y una salida con formato inválido cuenta como fallo.

---

## 8. Auditor y evaluación · 5:39–6:43 (~64 s)

**En pantalla**
- Título: *Auditor y cómo se evalúa*
- **Auditor:** estructura → negación → NLI (original = premisa; editada = hipótesis). Dos salidas: sin auditar (la principal) y auditada.
- **Métricas:**
  - Detector: macro-F1 con el evaluador oficial.
  - Editores: **SARI** (qué se conserva, se añade y se borra frente a una referencia) y **edit-F1** (¿editó en el lugar correcto?).
  - MBBMD: cobertura de marcas y edición fuera de marcas.
- **Referencias *silver* en XL-Sum (50):** decisión humana a ciegas → propuesta de un LLM distinto (Claude) → validación una por una → control de anclaje.
- *IC del 95 % por bootstrap pareado (10.000 réplicas). Test ejecutado una sola vez, con todo congelado.*

**Decir**
> El Auditor revisa cada edición en tres pasos: comprueba la estructura, rechaza si el único cambio es quitar una negación y aplica inferencia en lenguaje natural. Si la original implica la editada, acepta; si la contradice, rechaza. No reescribe nada, y la salida principal es la que no pasa por él, para no ocultar errores.
>
> Para los editores uso SARI, que compara qué se conserva, qué se añade y qué se borra frente a una referencia, y edit-F1, que mide si se tocaron las palabras correctas. XL-Sum no trae referencias, así que construí 50: decidí a ciegas, un LLM distinto de Qwen propuso ediciones y yo las validé una por una, con un control de anclaje. Las cifras llevan intervalos de confianza del 95 % por bootstrap pareado, y el test se corrió una sola vez.

---

## 9. Resultado 1: el Detector · 6:43–7:44 (~61 s)

**En pantalla:** `figura_06_detector_checkthat.png`, más un recuadro:
- *Multilingüe: macro-F1 **0,699** [0,678; 0,721] · TF-IDF 0,510 · baseline oficial 0,639 · mediana de los equipos 0,669 · primer lugar 0,755*
- *Supera al baseline oficial y a la mediana de los equipos en 8 de 9 archivos (excepción: ucraniano).*
- *En español (MBBMD): F1 0,128; con un objetivo más amplio, 0,332.*

**Señalar:** el punto negro del archivo multilingüe; luego, bajo la línea punteada, rumano y polaco (idiomas no vistos).

**Decir**
> Primer resultado: el Detector. En el archivo multilingüe del test oficial logra un macro-F1 de 0,699, frente a 0,51 de TF-IDF y 0,639 del baseline oficial. Supera al baseline y a la mediana de los equipos en 8 de 9 archivos; la excepción es el ucraniano. Y funciona en idiomas que no vio, bajo la línea punteada: 0,75 en rumano y 0,62 en polaco. La comparación con los equipos es solo de contexto, porque no participé en la competencia.
>
> En español, en MBBMD, el F1 cae a 0,128: el Detector marca muchas oraciones que MBBMD no anota. Pero no es solo el idioma, porque las tareas no definen lo mismo. Con solo ampliar qué cuenta como marca, el F1 sube a 0,33.

---

## 10. Resultado 2: los editores en inglés · 7:44–8:47 (~63 s)

**En pantalla:** `figura_07_editores_wnc.png`, más:
- *SARI: A **67,1** · C 47,5 · B 42,5 · copia 31,8*
- *edit-F1: A **0,640** · C 0,317 · B 0,089*
- *Todas las diferencias son claras: A − B = +24,6; A − C = +19,6; C − B = +4,9 puntos de SARI.*
- *B deja intacto el 75 % de las oraciones.*

**Señalar:** los puntos azules de A, muy a la derecha; después, los puntos huecos de A (92,8) frente a los de B (48,7).

**Decir**
> Segundo resultado: los editores en inglés. A gana con claridad: un SARI de 67,1, frente a 47,5 de C y 42,5 de B; la copia sin cambios da 31,8. Todas las diferencias tienen intervalos que excluyen el cero. Un etiquetador pequeño, entrenado en once minutos, supera a un LLM de 7 mil millones de parámetros.
>
> Lo más revelador es A frente a B, con la misma garantía de solo borrar. En los pares que se resuelven borrando, los puntos huecos, A llega a 92,8 y B se queda en 48,7. Además, B deja intacto el 75 % de las oraciones. C, que puede sustituir, mejora a B en casi 5 puntos. La lección: en una tarea local y bien definida, la supervisión pesa más que el tamaño del modelo.

---

## 11. ¿Por qué falla B? · 8:47–9:33 (~46 s)

**En pantalla:** `figura_10_posicion_borrados.png`, más el ejemplo real:
- Original: «nighy is **well** known for his support of total gender equality.»
- La referencia borra «well». B: «nighy is well for his support…» (borra «known», la palabra siguiente).
- *A borra la palabra exacta el 92 % de las veces; B, el 20 %.*

**Señalar:** la fila «misma unidad» (azul a la derecha, naranja cerca de 20); luego, la fila «otra» (naranja cerca de 57).

**Decir**
> ¿Por qué falla B? Esta figura muestra dónde cae cada borrado respecto del de la referencia. A borra la palabra exacta el 92 % de las veces; B, solo el 20 %. Un 22 % cae en la palabra siguiente, como aquí: la referencia quita «well» y B quita «known». El resto cae en otra posición, así que no es un desfase fijo. Mi hipótesis, que no probé, es que el LLM pierde la correspondencia entre la lista numerada de palabras y sus acciones. La lección: la decodificación restringida garantiza la forma de la salida, no que sea la correcta.

---

## 12. Resultado 3: español · 9:33–10:42 (~69 s)

**En pantalla:** `figura_08_espanol.png`, más:
- *MBBMD: cobertura de marcas A 0,264 · C 0,170 · B 0,019; edición fuera de marcas C 4,7 % · A y B 1,3 %*
- *XL-Sum, ruta SUBJ (n = 25): SARI A 56,8 · C 44,8 · B 43,6 · copia 25,3 → no concluyente*
- Destacado grande: ***El 32 % de lo que el Detector manda a copia necesitaba edición.***
- *En la ruta SUBJ, la referencia edita el 76 % de las oraciones; los editores, entre el 32 % y el 48 %.*

**Señalar:** el panel izquierdo (A arriba), el central (C a la derecha) y el derecho (los IC solapados); terminar en el destacado.

**Decir**
> Tercer resultado: el español. En MBBMD, el Editor A, entrenado solo en inglés, toca el 26 % de las palabras marcadas como sesgo, más que C y mucho más que B, y casi no toca las no marcadas. C toca 3,6 veces más palabras no marcadas. Aun así, incluso con A, tres de cada cuatro marcas quedan sin tocar.
>
> En XL-Sum, el sistema completo, se repite el orden del inglés: A 56,8, C 44,8 y B 43,6. Pero con 25 oraciones por ruta no es concluyente.
>
> El hallazgo clave está antes del editor: el 32 % de lo que el Detector manda a copia necesitaba edición, y ningún editor puede recuperarlo. Allí caen unas dos de cada tres oraciones que necesitan edición. Y en la ruta subjetiva los editores editan de menos: la referencia edita el 76 %, y ellos, entre el 32 y el 48 %.

---

## 13. Auditor y cómputo · 10:42–11:23 (~41 s)

**En pantalla:** `figura_09_auditor.png` en pequeño, más:
- *Auditor: en WNC y MBBMD no acepta como máximo el 5,7 % de las ediciones; atrapa sobre todo negaciones borradas.*
- *Acepta «el **supuesto** fraude» → «el fraude»: una sospecha pasa a ser un hecho.*
- *Cómputo por oración: A ~10¹⁰ FLOPs · B y C ~10¹³ → A, unas 1.000 veces más barato.*
- *Total del proyecto: ~10¹⁷ FLOPs (más del 95 % es inferencia de Qwen) y ~4,4 h de GPU.*

**Decir**
> Dos resultados breves. En inglés y en MBBMD, el Auditor deja sin aceptar como mucho el 5,7 % de las ediciones, sobre todo por negaciones borradas. Pero acepta cambios de sentido: borrar «supuesto» en «el supuesto fraude» convierte una sospecha en un hecho. Es una red de seguridad, no un certificado de calidad.
>
> Y el cómputo, estimado en FLOPs: por oración, A cuesta unos diez a la diez y los LLM, unos diez a la trece. A es unas mil veces más barato y, además, mejor.

---

## 14. Conclusiones · 11:23–12:25 (~62 s)

**En pantalla**
- Título: *Conclusiones*
  1. **Detector:** competitivo (0,699; mejor que la mediana en 8 de 9) y transfiere a idiomas no vistos; no a la definición de sesgo de MBBMD.
  2. **A > B:** con la misma garantía, SARI de 67,1 frente a 42,5; acierta la palabra el 92 % frente al 20 %.
  3. **B → C:** sustituir mejora (+4,9 SARI), pero toca 3,6 veces más palabras no marcadas.
  4. **A frente a C:** A gana en inglés y queda igual o arriba en español, con ~1.000 veces menos cómputo.
  5. **Sistema completo:** la mayor pérdida está en el filtro (32 % de la ruta de copia).
- Frase final, destacada: ***La transferencia multilingüe resuelve el modelo, no los datos.***

**Decir**
> Respondo las preguntas. Uno: el Detector es competitivo y transfiere a idiomas no vistos, pero no a una definición distinta de sesgo. Dos: con la misma garantía de solo borrar, el etiquetador le gana con claridad al LLM restringido. Tres: dejar que el LLM sustituya mejora la eficacia, pero lo vuelve más invasivo. Cuatro: A le gana a C en inglés, queda igual o por encima en español y usa unas mil veces menos cómputo. Cinco: la mayor pérdida está en el filtro, no en el editor.
>
> En lo metodológico, la modularidad y las restricciones explícitas dan control y permiten diagnosticar errores, pero no garantizan que se preserve el sentido. Y el enfoque multilingüe fue la vía ante la falta de datos en español: la transferencia resuelve el modelo, no los datos.

---

## 15. Limitaciones, trabajo futuro y cierre · 12:25–13:10 (~45 s)

**En pantalla**
- **Limitaciones:** muestra pequeña en español (25 por ruta); referencias *silver* de un solo investigador; MBBMD es un proxy; una semilla por modelo; FLOPs estimados.
- **Trabajo futuro:**
  1. Dividir la oración en proposiciones y descontextualizarlas antes de editar.
  2. Datos en español que distingan la modalidad; evaluación humana con noticias colombianas.
  3. Cascada A → C con auditoría; comparar con traducir los datos.
- **Reproducibilidad:** notebook único con semillas fijas. Desde un clon limpio, con los datos (zip) y los pesos públicos de Hugging Face, las tablas y figuras salen idénticas byte a byte. Instrucciones en el README.
- *Gracias.*

**Decir**
> Las limitaciones principales son la muestra pequeña en español, las referencias *silver* de un solo investigador, que MBBMD es un proxy y que hubo una sola semilla por modelo. Como trabajo futuro: dividir la oración en proposiciones simples antes de editar, construir datos en español que distingan la modalidad y evaluar con noticias colombianas, y probar una cascada, con A por defecto y C cuando borrar no baste. Todo se reproduce desde un notebook único: desde un clon limpio, con los datos y los pesos públicos de Hugging Face, las tablas y figuras salen idénticas. Muchas gracias.

---

## Ajustes de tiempo

Ensaya una vez con cronómetro. Los tiempos de arriba suponen un ritmo de presentación ágil (135 palabras por minuto); a un ritmo pausado (120) el video dura unos 14,7 min.

**Si te pasas de 14 min**, recorta en este orden:
1. Diapositiva 4 (alcance): quítala y di una frase en la 3: «Acoté el alcance a la valoración del autor; la modalidad quedó como trabajo futuro». Ahorra unos 20 s.
2. Diapositiva 13: deja solo el cómputo. Ahorra unos 20 s.
3. Diapositiva 5: no leas la tabla entera; di solo para qué sirve cada conjunto. Ahorra unos 20 s.

**Si te sobra tiempo**, añade en la diapositiva 9 el caso griego: el test tiene 2 oraciones con la etiqueta «Uncertain», que un detector binario nunca predice. Sin ellas, el macro-F1 pasa de 0,516 a 0,780.
