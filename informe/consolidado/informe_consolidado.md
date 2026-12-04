# Detección de subjetividad y rescate por edición mínima en noticias: tres estrategias y su transferencia al español

Santiago Andrés Sarmiento Bernal · Universidad de los Andes

> Versión consolidada de contenido; sigue `../marco_consolidacion.md`.
> - **Cifras:** salen de las tablas congeladas del análisis final y llevan su intervalo de confianza (IC) del 95 %.
> - **Citas:** van como [Autor año]; en LaTeX pasan al formato numérico de ACM.
> - **Figuras:** van como marcadores `[FIGURA n: archivo]` y están en `figuras/`, numeradas como en el texto. Son copias de `artifacts/figures/` (generadas por el notebook) y de los diagramas del autor.
> - **Nombres dentro de las imágenes:** las copias del notebook van sin su título, porque lo da la leyenda. Quedan algunos nombres internos: B1 es el Detector, B5 el Auditor, R1 la reconstrucción, y_raw la salida sin auditar y D07 la decisión que fijó las líneas base. En el pie de la Figura 4, B4 es el filtro de modalidad y «flujo D» la cascada híbrida, ambos fuera del alcance (sección 2.2).

## Resumen

Separar lo que una noticia reporta de cómo lo valora ayuda a leer con claridad, comparar medios y verificar. Muchas oraciones mezclan ambas cosas: descartarlas pierde el hecho, y conservarlas arrastra la opinión. Este trabajo detecta las oraciones subjetivas y compara tres formas de rescatarlas con una edición mínima: un etiquetador que decide qué palabras borrar (A), un LLM de 7B obligado a solo borrar (B) y el mismo LLM con libertad para reescribir (C). Un auditor revisa cada edición. El detector, un único modelo multilingüe, obtiene un macro-F1 de 0,699 [0,678; 0,721] en el test oficial de CheckThat! 2025 y supera a la mediana de los equipos en 8 de 9 archivos. En inglés (WNC), A supera con claridad a C y a B (SARI de 67,1, 47,5 y 42,5), con unas mil veces menos cómputo por oración. Obligar al LLM a solo borrar garantiza la forma de la salida, pero no que borre la palabra correcta. En español la tendencia se repite, sin diferencias concluyentes. La mayor pérdida ocurre antes del editor: el 32 % de las oraciones que el detector deja sin editar necesitaba corrección.

**Palabras clave:** desinformación, detección de subjetividad, edición mínima, decodificación restringida, transferencia multilingüe, neutralización.

---

## 1. Introducción

### 1.1 Propósito

La desinformación [Wardle 2017] no llega solo como noticias falsas; también llega como ruido. Muchas noticias mezclan lo que pasó con la opinión de quien lo cuenta, y cada medio le da su propio encuadre. Separar el hecho del juicio exige un esfuerzo que el lector rara vez puede hacer, y comparar medios o resumir lo ocurrido se vuelve difícil.

Este trabajo busca aportar claridad: recuperar, oración por oración, lo que la noticia reporta, sin la carga valorativa del autor. Ese núcleo sirve para comparar medios, sintetizar noticias y alimentar la verificación de hechos. El sistema no decide si un hecho es verdadero.

Un ejemplo construido: dos medios cuentan el mismo hecho.

| | Oración | Rescate |
|---|---|---|
| Medio 1 | «El gobierno, por fin, aprobó la esperada reforma tributaria, que sin duda reactivará la economía.» | «El gobierno aprobó la reforma tributaria.» Basta borrar. |
| Medio 2 | «El gobierno impuso a la fuerza una reforma tributaria impopular que hundirá a la clase media.» | «El gobierno aprobó una reforma tributaria.» Hay que borrar y, además, sustituir «impuso a la fuerza» por «aprobó». |

- **Valoración del autor:** «por fin», «esperada», «a la fuerza», «impopular».
- **Pronóstico del propio medio, sin fuente:** «que sin duda reactivará la economía», «que hundirá a la clase media».

Clasificar la oración entera no sirve: descartarla pierde el hecho, y conservarla arrastra la opinión. Rescatada, cada versión dice lo mismo, y se ve qué añadió cada medio. El ejemplo también muestra que a veces basta borrar y a veces hay que sustituir. Esa diferencia ordena las tres estrategias que compara este trabajo.

### 1.2 Qué propone este trabajo

Un sistema que trabaja oración por oración, en tres pasos:
- un **Detector** decide si la oración es objetiva (OBJ) o subjetiva (SUBJ); las objetivas se copian sin cambios;
- un **editor** rescata las subjetivas con una edición mínima. Se comparan tres:
  - **Editor A**, un etiquetador entrenado que decide, palabra por palabra, conservar o borrar;
  - **Editor B**, un LLM de 7B forzado a elegir solo entre conservar y borrar;
  - **Editor C**, el mismo LLM con libertad para sustituir palabras;
- un **Auditor** revisa cada edición y marca las que pueden cambiar el sentido.

No hay datos de entrenamiento en español para estas tareas. El Detector aprende en cinco idiomas, los editores en inglés, y el sistema se evalúa en español por transferencia.

**Preguntas:**
1. ¿Qué tan bien identifica el Detector la subjetividad en el benchmark multilingüe, y cómo transfiere al español?
2. **A frente a B:** con la misma garantía de solo borrar, ¿qué funciona mejor, un etiquetador entrenado o un LLM restringido?
3. **B frente a C:** con el mismo LLM, ¿qué se gana y qué se pierde al permitir sustituir palabras?
4. **A frente a C:** ¿cómo se comparan las dos estrategias más distintas en eficacia, invasividad y cómputo?
5. En el sistema completo en español, ¿cuánto pesa el error del Detector?

Se comparan estrategias completas. A y B difieren en arquitectura y en supervisión; B y C, en el formato de salida y el número de ejemplos. Por eso ninguna diferencia se atribuye a una sola causa.

### 1.3 Contribuciones

1. Un rescate por borrado estricto con un LLM: la decodificación restringida garantiza que la salida es una subsecuencia de la entrada, y se mide qué tan bien elige qué borrar.
2. Una comparación pareada de tres estrategias de edición, con intervalos de confianza, en inglés (WNC) y en español (MBBMD y noticias de XL-Sum).
3. Un protocolo de referencias *silver* para español: decisión humana a ciegas, propuesta de un LLM, validación una por una y control de anclaje.

---

## 2. Antecedentes

### 2.1 Léxico desambiguador

El problema mezcla términos que suelen confundirse. La Tabla 1 los ordena en dos ejes, la valoración del autor (eje 1) y la modalidad del hecho (eje 2), y dice qué cubre el sistema final.

**Tabla 1.** Léxico del trabajo.

| Término | Qué es | En este trabajo |
|---|---|---|
| Aserción realis no evaluativa | Afirma un hecho o un acto declarativo ocurrido —lo que el medio reporta que pasó, sea verdadero o falso— sin valoración del autor | Objetivo inicial; el sistema final lo aproxima por el eje 1 |
| Carga evaluativa o subjetividad editorial (eje 1) | Juicios de valor, opiniones, lenguaje cargado y postura del autor | Lo que mide y edita el sistema (etiqueta de CheckThat!) |
| Modalidad realis/irrealis (eje 2) | Lo ocurrido frente a lo hipotético o proyectado | Fuera del sistema final: no había datos en español |
| Aserción irrealis no atribuida | Pronóstico, hipótesis o especulación del propio medio, sin un acto o una fuente que la respalde | El objetivo inicial la descartaba; hoy solo sale si el editor la trata como opinión |
| Neutralidad NPOV | Criterio de Wikipedia: quita el lenguaje cargado y conserva atenuadores y posturas atribuidas | Referencia de edición en inglés (WNC) |
| Sesgo mediático intraoracional | Marcas de parcialidad dentro de una oración | Proxy en español (MBBMD); BABE se descartó |
| Veracidad | Correspondencia con la realidad comprobada | Fuera de alcance |
| Sesgo de cobertura, selección o agenda | Qué noticias se publican y cuáles no, aunque cada una sea neutra | Fuera de alcance: no ocurre dentro de la oración |

Tres casos límite:
- **«El alcalde despilfarró 500 millones»:** la valoración está en el verbo. Borrar no basta; hay que sustituir.
- **«El ministerio no publicó el contrato»:** borrar «no» cumple la regla de solo borrar, pero invierte el hecho.
- **«El ministerio firmará el decreto»:** un pronóstico en tono neutro pasa como objetivo, porque no hay filtro de modalidad.

### 2.2 Del objetivo inicial al alcance ejecutado

El objetivo inicial era más amplio: quedarse con las aserciones realis no evaluativas de una noticia. Es decir, descartar tanto la valoración del autor (eje 1) como sus pronósticos y especulaciones (eje 2). No había datos en español para entrenar ninguno de los dos ejes, ni siquiera para la primera idea: un encoder monolingüe en español. Por eso el plan fue encadenar modelos maduros en un flujo modular y sacar señales implícitas de conjuntos creados para otros fines:
- subjetividad (CheckThat!);
- neutralización en Wikipedia (WNC);
- sesgo en prensa española (MBBMD);
- resúmenes de noticias (XL-Sum).

Antes de implementar, el alcance se acotó a propósito para evitar que creciera sin control (*scope creep*). El proyecto se concentró en el eje 1, que era el núcleo del objetivo inicial. Conservó lo esencial del diseño: módulos separados, un flujo de punta a punta y la comparación de estrategias. Quedaron fuera, como trabajo futuro, las extensiones con poco beneficio relativo o sin datos para evaluarlas:
- el filtro de modalidad y la regla de atribución (en español solo había TAGFACT, con 11 noticias);
- la destilación con dos LLM;
- la traducción de datos;
- la cascada híbrida;
- el contexto de párrafo.

La Tabla 2 resume cómo se atendió la retroalimentación de la Entrega 1.

**Tabla 2.** Retroalimentación de la Entrega 1.

| Observación | Qué se hizo | Estado |
|---|---|---|
| Al menos 7 trabajos, incluidos los ganadores de CheckThat! y la edición por etiquetado | Sección 3 | Hecho |
| Analítica descriptiva propia | Sección 4 (Figuras 1–3) | Hecho |
| Definir la evaluación del rescate | SARI y edit-F1 en WNC; cobertura de marcas y edición fuera de ellas en MBBMD | Hecho |
| Explicitar baselines, modelos y particiones | Tablas 3 y 4 | Hecho |
| Confirmar licencias | Tabla 3 | Hecho |
| Comparar un etiquetador por token con un LLM restringido a borrar | Editor A frente a Editor B, más el Editor C | Hecho |
| Transferencia directa frente a traducción; IC por bootstrap | Transferencia directa e IC, sí; traducción, no | Parcial |
| Noticias colombianas y evaluación humana de la preservación del sentido | Sustituidas en parte por referencias *silver* validadas | Parcial: trabajo futuro |

---

## 3. Trabajo relacionado

### 3.1 Detección de subjetividad en noticias

- **Wiebe et al. [Wiebe 2004]** describen el lenguaje subjetivo: opiniones, evaluaciones y especulaciones.
- **Antici et al. [Antici 2024]** proponen pautas para anotar la subjetividad por oración en noticias sin depender de pistas propias de un idioma. Encuentran que entrenar con varios idiomas a la vez rinde mejor.
- **CheckThat! 2025 [Ruggeri 2025]** lleva la tarea a nueve idiomas, cuatro de ellos solo en test. No incluye español, y el acuerdo entre anotadores es moderado: la frontera entre lo objetivo y lo subjetivo es difusa incluso para las personas.

En CheckThat! 2025, los primeros lugares se repartieron entre siete equipos:

| Equipo | Mejor resultado en |
|---|---|
| CEA-LIST [Elbouanani 2025] | árabe y polaco |
| TIFIN [Gurumurthy 2025] | archivo multilingüe |
| QU-NLP [Al-Smadi 2025] | inglés y rumano |
| SmolLab_SEU [Rahman 2025] | alemán |
| XplaiNLP [Sahitaj 2025] | italiano |
| CSECU-Learners [Ahmad y Chy 2025] | ucraniano |
| AI Wizards [Fasulo 2025] | griego |

Ninguna configuración gana en todos. Este trabajo no busca superar esos sistemas. Usa un único detector para que los tres editores reciban exactamente las mismas oraciones.

### 3.2 Neutralización y sesgo mediático

- **WNC [Pryzant 2020].** Pryzant et al. plantean la neutralización del sesgo subjetivo como una tarea de edición. Publican WNC: pares de oraciones de Wikipedia, antes y después de neutralizarlas.
  - Es el mayor recurso paralelo del tema.
  - Su registro es enciclopédico, no periodístico.
  - Parte de sus ediciones sustituyen palabras en lugar de borrarlas.
- **BABE [Spinde 2021].** Anota sesgo por palabra en noticias en inglés. Se consideró, pero no trae oraciones corregidas.
- **Rodrigo-Ginés et al. [Rodrigo-Ginés 2024].** Ordenan las formas del sesgo mediático y muestran que muchas no se resuelven dentro de la oración: borrar un adjetivo no recupera una fuente omitida.
- **MBBMD [Rodrigo-Ginés 2026a; Rodrigo-Ginés 2026b].** Su corpus marca manifestaciones de sesgo en prensa española. Aquí sirve para medir en español, no como referencia de reescritura.

### 3.3 Edición por etiquetado y decodificación restringida

**Edición por etiquetado:**
- La compresión de oraciones por borrado ya se planteó como etiquetado: decidir, palabra por palabra, conservar o borrar [Filippova 2015].
- LaserTagger [Malmi 2019] y FELIX [Mallinson 2020] llevan esa idea a la edición de texto en general, con inserciones y reordenamientos.
- El Editor A retoma la versión más simple: solo conservar o borrar, para que la salida nunca incluya palabras nuevas.

**Decodificación restringida:**
- Otra línea controla la generación de un modelo de lenguaje durante la inferencia: PICARD [Scholak 2021], la decodificación guiada por gramáticas [Geng 2023] y la generación guiada por máquinas de estados [Willard y Louf 2023].
- Todas separan dos cosas: que la salida tenga la forma permitida y que sea la correcta.
- El Editor B aplica ese principio a la edición: el LLM solo puede elegir conservar o borrar cada palabra.
- El Editor C conserva la libertad del LLM y sirve de contraste.

### 3.4 Evaluación

- **SARI [Xu 2016].** Mide una edición por operaciones —qué se conserva, qué se añade y qué se borra— frente a una referencia. Se calcula con EASSE [Alva-Manchego 2019].
- **Bootstrap.** Para comparar sistemas sobre los mismos datos se usa el bootstrap pareado [Koehn 2004; Berg-Kirkpatrick 2012]. Si las oraciones vienen agrupadas por artículo, el bootstrap se hace por grupos [Field y Welsh 2007].
- **NLI.** La inferencia en lenguaje natural compara la oración original con la editada; aquí se usa un modelo NLI multilingüe [Laurer 2024].
- **Diagnósticos.** BERTScore [Zhang 2020] y la pseudo-perplejidad [Salazar 2020] dan señales de similitud y de fluidez.

**Brecha.**
- Los trabajos de subjetividad clasifican oraciones enteras: una oración mixta se conserva o se pierde completa.
- Los de neutralización trabajan sobre todo con Wikipedia y en inglés.
- No se encontró un trabajo que combine ambas cosas para noticias en español, ni datos para entrenarlo. Por eso este trabajo evalúa por transferencia.

---

## 4. Datos

### 4.1 Conjuntos usados

**Tabla 3.** Conjuntos de datos (archivo T1_datos).

| Conjunto | Idioma | Función en el sistema | Tamaño | Licencia |
|---|---|---|---|---|
| CheckThat! 2025, tarea 1 [Ruggeri 2025] | árabe, búlgaro, alemán, inglés e italiano; griego, polaco, rumano y ucraniano solo en test | Entrenar el Detector, fijar su umbral (dev) y evaluarlo (test oficial) | train 6.418 · dev 2.401 · dev_test 2.319 · test 3.120 en 9 archivos | CC BY-NC-SA 4.0 |
| WNC, subconjunto de una palabra [Pryzant 2020] | inglés | Entrenar A; dar los ejemplos de B y C (dev); evaluar A, B y C (test) | train 53.803 · dev 700 · test 1.000 pares | MIT (repositorio) |
| MBBMD v2 [Rodrigo-Ginés 2026a] | español (España) | Solo evaluación: Detector y editores | 1.760 oraciones de train + test (67 grupos de artículo) | CC BY 4.0 |
| XL-Sum, español [Hasan 2021] | español (BBC Mundo) | Evaluar el sistema completo | 4.763 artículos de test → 127.125 oraciones candidatas | CC BY-NC-SA 4.0 |

**Candidatos.** La Entrega 1 evaluó 13 conjuntos y se usan 4. XL-Sum se había descartado por no tener etiquetas de subjetividad. Volvió para probar el sistema completo, con referencias construidas para este trabajo. Los demás no encajaban con la tarea:
- BABE no trae oraciones corregidas;
- ClaimBuster es de debates, no de noticias;
- SemEval-2023 clasifica género y persuasión;
- TAGFACT tiene 11 noticias;
- CheckThat! 2025 tarea 2 normaliza afirmaciones de redes;
- NeuS necesita grupos de noticias;
- FActScore y WiCE trabajan con hechos atómicos;
- FakeDeS etiqueta veracidad.

**Licencias.** Los textos se usan con fines académicos y conservan la licencia de su fuente. La licencia MIT de WNC es la del repositorio, pero los textos vienen de Wikipedia.

### 4.2 Analítica propia

La Figura 1 muestra el balance de clases de CheckThat!; la Figura 2, la longitud de sus oraciones, y la Figura 3, la de WNC, MBBMD y XL-Sum.

`[FIGURA 1: figuras/figura_01_checkthat_clases.png]`

**Figura 1.** Oraciones de CheckThat! por idioma y clase. Desarrollo (train + dev + dev_test, 11.151 registros) a la izquierda; test oficial (3.118 oraciones OBJ o SUBJ) a la derecha.

- La clase SUBJ es minoritaria en todos los idiomas, entre el 16 % y el 46 %.
- Su proporción cambia entre desarrollo y test: en árabe baja del 43 % al 30 %, y en italiano sube del 25 % al 36 %.
- Cuatro idiomas solo aparecen en test.
- Por eso se usa macro-F1, que da el mismo peso a las dos clases, y el umbral se fija en desarrollo.
- El test griego tiene además 2 oraciones con la etiqueta «Uncertain» (sección 6.1).

`[FIGURA 2: figuras/figura_02_longitud_checkthat.png]`

**Figura 2.** Longitud de las oraciones OBJ y SUBJ en los cinco idiomas de entrenamiento.
- Las dos clases se solapan casi por completo: la longitud no distingue lo subjetivo.
- Sí cambia entre idiomas: la mediana en train va de 15–16 palabras en búlgaro y alemán a 26 en árabe.

`[FIGURA 3: figuras/figura_03a_longitud_wnc_mbbmd.png | figuras/figura_03b_longitud_xlsum.png]`

**Figura 3.** (a) Longitud de las oraciones de WNC y MBBMD. (b) Longitud de los artículos de XL-Sum.
- Las oraciones de MBBMD son más largas que las de WNC: mediana de 30 palabras frente a 24, y percentil 95 de 60 frente a 53. El Editor A, entrenado con WNC, enfrenta en español oraciones más largas.
- Los artículos de XL-Sum tienen una mediana de 771 palabras (el 95 % tiene menos de 1.910), más un pico de notas muy cortas. Por eso se segmentan en oraciones con SaT [Frohmann 2024] antes del Detector.

### 4.3 Particiones y aislamiento del test

- **CheckThat!:** se quitaron 13 oraciones de dev_test que se repetían en otras particiones.
- **WNC:** A se entrena con los 28.043 pares de train cuya referencia se obtiene solo borrando, tras quitar los casos ambiguos y los que se solapan con dev o test.
- **MBBMD:** se evalúa la unión de train y test (1.760 oraciones); la partición de control queda fuera. El objetivo principal son 49 marcas de lenguaje cargado y adjetivos subjetivos, en 41 oraciones.
- **XL-Sum:** la muestra tiene 25 oraciones que el Detector manda a copia (OBJ) y 25 que manda a edición (SUBJ).
  - Se sortearon con semilla, con un máximo de una oración por artículo y por grupo de noticia.
  - En la población, el 83,4 % de las 127.125 candidatas va a OBJ y el 16,6 % a SUBJ. Una muestra simple de 50 habría dado unas 8 oraciones SUBJ, muy pocas para comparar editores.
  - Las cifras totales se ponderan por el tamaño real de cada ruta.
- **Test:** antes de la corrida oficial, de los conjuntos de test solo se miraron recuentos.

---

## 5. Método

### 5.1 Flujo del sistema

La Figura 4 muestra el flujo completo.

`[FIGURA 4: figuras/figura_04_flujo_general.png]`

**Figura 4.** Flujo del sistema.
- El Detector envía cada oración a copia (OBJ) o a un editor (SUBJ).
- A, B y C son alternativas que reciben la misma entrada; no van en serie.
- El Auditor revisa solo las ediciones y deja dos salidas: sin auditar (la principal) y auditada.
- En WNC y MBBMD los editores se evalúan sin el Detector; solo XL-Sum recorre el flujo completo.

- **Unidades.** Cada oración se parte en unidades léxicas (palabras y signos), cada una con su posición en el texto original.
- **Máscara y reconstrucción.**
  - A y B producen una máscara: una acción por unidad, conservar (K) o borrar (D).
  - La salida se arma con las unidades conservadas y el espacio que tenían en el original.
  - Así, toda salida válida es una subsecuencia ordenada de la entrada: sin palabras nuevas y sin cambios de orden.
  - Si borrar un signo pega dos palabras, se registra un fallo en lugar de repararlo.
- **Salidas.** Cada editor devuelve copia (sin cambios), edición, oración vacía (no hay nada que rescatar) o fallo. Se cuentan por separado para no confundir una abstención con un error.
- **Evaluación por partes.** En WNC y MBBMD los editores se evalúan solos, sin el Detector, para medir su desempeño propio. En XL-Sum se evalúa el flujo completo.

### 5.2 Componentes

La Tabla 4 resume los modelos y su configuración, y la Figura 5 muestra el interior de cada editor.

**Tabla 4.** Modelos y configuración (archivo T2_modelos).

| Componente | Modelo | Configuración | Datos |
|---|---|---|---|
| Detector | mDeBERTa-v3-base [He 2023] | Clasificación de oraciones; tasa de aprendizaje 2·10⁻⁵, lote 16, hasta 8 épocas (mejor: 3); umbral 0,50 | CheckThat! train; umbral con dev |
| Editor A | mDeBERTa-v3-base | Una etiqueta por palabra (conservar o borrar); 2·10⁻⁵, lote 32, 5 épocas (mejor: 4); umbral τ = 0,59 | 28.043 pares de WNC train; τ con WNC dev |
| Editor B | Qwen2.5-7B-Instruct [Qwen 2024], bf16, sin ajuste | Decodificación restringida a conservar o borrar; decodificación voraz, lote 1; 8 ejemplos | Ejemplos de WNC dev |
| Editor C | Qwen2.5-7B-Instruct, bf16, sin ajuste | Reescritura mínima libre; decodificación voraz, lote 1; 16 ejemplos | Ejemplos de WNC dev |
| Auditor | mDeBERTa-v3-base-mnli-xnli [Laurer 2024], sin ajuste | Estructura → negación → NLI; BERTScore y pseudo-perplejidad (BETO) solo como diagnóstico | — |

`[FIGURA 5: figuras/figura_05a_editor_a.png | figuras/figura_05b_editor_b.png | figuras/figura_05c_editor_c.png]`

**Figura 5.** Interior de cada editor.
- **A** etiqueta cada palabra como conservar o borrar, con un umbral de 0,59, y reconstruye la oración.
- **B** produce la misma máscara con un LLM que, en cada paso, solo puede elegir conservar o borrar.
- **C** reescribe con libertad y responde «Rewritten: …» o «[EMPTY]».
- A y B comparten la reconstrucción, que garantiza que la salida solo borra palabras; C puede sustituirlas.
- Una salida que no cumple el formato cuenta como fallo y no se repara.

**Detector.** mDeBERTa-v3-base ajustado con el train de CheckThat! en cinco idiomas.
- Se eligió la época 3 por su macro-F1 en dev (0,748).
- Optimizar el umbral no mejoró el 0,50 en dev_test (0,717).
- La inferencia final se hizo en fp32, porque en bf16 el puntaje cambiaba con el tamaño del lote.
- Líneas base: la clase mayoritaria y una regresión logística sobre TF-IDF de caracteres, entrenadas solo con train.

**Editor A.** El mismo modelo base, con una etiqueta por palabra, puesta en su primer subtoken.
- Borra una palabra si su probabilidad de borrado es al menos 0,59. Ese umbral se eligió en dev (edit-F1 de 0,663).
- Se entrenó con los 28.043 pares en unos 11 minutos (5 épocas; la mejor fue la 4).
- En español se usa el mismo modelo, sin reentrenar.

**Editor B.** Qwen2.5-7B-Instruct, sin ajuste, con 8 ejemplos de WNC dev.
- El prompt lista las palabras numeradas y pide una acción por palabra.
- Un procesador de logits solo deja elegir « K» o « D» en cada paso y termina tras la última palabra.
- Si algo no cuadra (longitud, tokens o valores no finitos), la salida es un fallo, sin regenerar ni reparar.
- La máscara pasa por la misma reconstrucción que la de A.
- **Prueba de concepto:** 170 generaciones salieron con estructura válida y fueron idénticas al repetirlas. La plantilla sin índices en la salida fue 3,4 veces más rápida que la que los repetía.

**Editor C.** El mismo Qwen, sin ajuste, con 16 ejemplos.
- Reescribe con edición mínima y responde «Rewritten: …» o «[EMPTY]».
- Puede sustituir o insertar palabras.
- Un formato inválido cuenta como fallo.

### 5.3 Auditor

El Auditor revisa solo las ediciones, en tres pasos:
1. **Estructura:** en A y B, comprueba que la salida sea subsecuencia de la entrada.
2. **Negación:** con un léxico cerrado, rechaza la edición si el único cambio es quitar o cambiar una negación.
3. **NLI:** la oración original es la premisa y la editada, la hipótesis. Si hay implicación, acepta; si hay contradicción, rechaza; si es neutral, la marca como incierta.

- **No reescribe ni repara.** BERTScore y la pseudo-perplejidad se registran solo como diagnóstico.
- **Deja dos salidas:**
  - sin auditar, la principal, para no ocultar errores;
  - auditada, sin las ediciones rechazadas ni las inciertas; no se reemplazan por copias.
- **Límite:** si la original dice «p y q» y la editada solo «p», la edición puede pasar aunque se perdió «q». Que una edición se acepte no certifica que conserve el sentido.

### 5.4 Evaluación

**Métricas.**

| Qué se evalúa | Métrica |
|---|---|
| Detector | Macro-F1 con el evaluador oficial de CheckThat!; en MBBMD, F1 de detectar las oraciones con marcas |
| Editores con referencia (WNC y XL-Sum) | SARI (EASSE, con precisión para el borrado, como en el original) y edit-F1 |
| Editores en MBBMD | Cobertura de marcas y edición fuera de marcas |
| Sistema completo (XL-Sum) | SARI por ruta y % de oraciones que necesitaban edición |
| Auditor | % de ediciones no aceptadas |

- **edit-F1:** compara las palabras que tocó el editor con las que tocó la referencia. Mide si se editó en el lugar correcto.
- **Cobertura de marcas:** la parte de las palabras marcadas en MBBMD que el editor tocó.
- **Edición fuera de marcas:** el porcentaje de palabras no marcadas que tocó.
- MBBMD no trae la oración corregida: estas medidas indican coincidencia con las marcas, no una neutralización correcta.
- **Objetivos de MBBMD para el Detector:**
  - principal: lenguaje cargado y adjetivos subjetivos (41 oraciones);
  - complementario: además, sensacionalismo, opiniones presentadas como hechos y atribución de intenciones (110 oraciones).

**Referencias *silver* en XL-Sum.** XL-Sum no trae ediciones de referencia. Se construyeron 50, una por oración, en cuatro pasos:
1. **Decisión humana a ciegas.** Antes de ver propuestas, el investigador decidió si la oración reporta hechos y si tiene valoración del autor.
2. **Propuesta de un LLM.** Un modelo distinto de Qwen (Claude) propuso marcas y una versión libre, con un prompt fijo y sin conocer esas decisiones. Coincidió con el investigador en el 55,8 % de las decisiones sobre valoración.
3. **Validación una por una.**
   - De las 8 marcas propuestas, el investigador aceptó 7, rechazó 1 y añadió 28 propias.
   - Decidió si borrar bastaba: sí en 13 casos y no en 7.
   - En esos 7 casos, eligió una sustitución propuesta (5) o la escribió él (2).
4. **Control de anclaje.** En 10 oraciones, el investigador marcó todo antes de ver propuestas.
   - Su marcado coincidió más con la referencia final (F1 de 0,73) que con la propuesta del LLM (0,211).
   - La proporción de palabras borradas fue casi igual: 10,7 % y 10,4 %.

El resultado: 23 oraciones sin intervención, 13 en las que basta borrar, 7 que requieren sustituir y 7 vacías. Son referencias *silver* de un solo investigador, no un gold, y pueden favorecer el estilo de un LLM, sobre todo frente a C.

**Intervalos de confianza.** Bootstrap percentil del 95 %, con 10.000 réplicas y semilla 38 [Koehn 2004]. Es pareado: A, B y C se remuestrean igual. La unidad de remuestreo sigue la dependencia de cada conjunto [Field y Welsh 2007]:
- WNC: el ejemplo;
- MBBMD: el grupo de artículo;
- CheckThat!: la oración, porque no hay identificador de artículo;
- XL-Sum: el grupo de noticia, dentro de cada ruta.

Una diferencia es clara si su IC no incluye el 0. No se corrige por comparaciones múltiples.

### 5.5 Disciplina experimental

- **Ajustes en dev.** Todo lo ajustable se eligió con dev: el umbral del Detector, el τ de A y el número de ejemplos de B y C.
- **Número de ejemplos.** Se probaron 4, 8 y 16 ejemplos, comparando el SARI en dev:
  - B: 36,2, 42,9 y 41,8, así que k = 8;
  - C: 46,1, 47,9 y 48,3, así que k = 16.
- **Test.** Se ejecutó una sola vez, con todo congelado, y sus resultados no se usaron para ajustar nada.
- **Variación entre entrenamientos.** No se mide: hay una sola configuración y una semilla por modelo.

---

## 6. Resultados

### 6.1 Detector

La Figura 6 y la Tabla 5 comparan el Detector con las líneas base y con los equipos de la competencia.

`[FIGURA 6: figuras/figura_06_detector_checkthat.png]`

**Figura 6.** Macro-F1 del Detector por archivo.
- Punto negro con IC: el Detector. Círculo: TF-IDF. Cuadrado: baseline oficial. Barra: mediana de los equipos. Triángulo: primer lugar.
- Bajo la línea punteada están los idiomas no vistos en el entrenamiento.

**Tabla 5.** Detector en el test oficial de CheckThat! 2025 (macro-F1).

| Archivo | Detector [IC 95 %] | TF-IDF [IC 95 %] | Baseline oficial | Mediana de los equipos | Primer lugar | Posición hipotética |
|---|---|---|---|---|---|---|
| Multilingüe | 0,699 [0,678; 0,721] | 0,510 [0,488; 0,532] | 0,639 | 0,669 | 0,755 (TIFIN) | 7 de 14 |
| Árabe | 0,643 [0,611; 0,673] | 0,525 [0,494; 0,557] | 0,513 | 0,542 | 0,688 (CEA-LIST) | 2 de 13 |
| Alemán | 0,775 [0,726; 0,820] | 0,557 [0,500; 0,612] | 0,696 | 0,737 | 0,852 (SmolLab_SEU) | 4 de 15 |
| Inglés | 0,726 [0,672; 0,778] | 0,460 [0,414; 0,511] | 0,537 | 0,718 | 0,805 (QU-NLP) | 10 de 23 |
| Italiano | 0,762 [0,712; 0,809] | 0,426 [0,388; 0,469] | 0,694 | 0,714 | 0,810 (XplaiNLP) | 5 de 14 |
| Griego* | 0,516 [0,475; 0,554] | 0,286 [0,268; 0,310] | 0,416 | 0,449 | 0,507 (AI Wizards) | 1 de 14 |
| Polaco* | 0,623 [0,570; 0,676] | 0,358 [0,334; 0,384] | 0,572 | 0,576 | 0,692 (CEA-LIST) | 6 de 14 |
| Rumano* | 0,753 [0,687; 0,815] | 0,426 [0,406; 0,445] | 0,646 | 0,751 | 0,813 (QU-NLP) | 7 de 14 |
| Ucraniano* | 0,584 [0,525; 0,642] | 0,505 [0,448; 0,565] | 0,630 | 0,617 | 0,642 (CSECU-Learners) | 10 de 14 |

\* Idioma no visto en el entrenamiento. La posición es hipotética: el Detector no participó en la competencia, y los equipos pudieron usar otros datos, traducción o LLM.

- **Cifra.**
  - Macro-F1 de 0,699 [0,678; 0,721] en el archivo multilingüe, frente a 0,510 de TF-IDF; la diferencia es de 0,190 [0,160; 0,219].
  - Supera al baseline oficial y a la mediana de los equipos en 8 de 9 archivos. La excepción es el ucraniano: 0,584 frente a 0,630 del baseline oficial.
  - Supera a TF-IDF en los 9 archivos, aunque en ucraniano el IC de la diferencia toca el 0: 0,079 [−0,001; 0,157].
- **Qué significa.** Un solo modelo multilingüe, sin datos externos, se ubica en el rango de los equipos y funciona en idiomas que no vio: rumano 0,753 y polaco 0,623. Griego y ucraniano son los más difíciles, como en la competencia.
- **Qué implica.** Sirve como filtro de entrada. La comparación con los equipos es solo de contexto: sin sus predicciones no hay prueba pareada.

**El caso griego.** El test griego tiene 2 oraciones con la etiqueta «Uncertain».
- El Detector es binario y nunca predice esa etiqueta. Por eso el macro-F1 oficial promedia tres clases, una de ellas con F1 de 0.
- Sin esas 2 oraciones, el Detector llega a 0,780 [0,717; 0,837], y el baseline oficial reproducido pasa de 0,416 a 0,624.
- Para que el IC no mezcle réplicas de dos y de tres clases, las 2 oraciones se mantienen en todas las réplicas. Sin esa precaución, el intervalo salía [0,474; 0,806].

**Transferencia al español (MBBMD).**
- **Cifra.** Frente a las marcas principales, el F1 es 0,128 [0,076; 0,173], con precisión de 0,073 y recall de 0,512. Con el objetivo complementario sube a 0,332 [0,231; 0,404].
- **Qué significa.** El Detector marca como subjetivas muchas oraciones que MBBMD no anota. Las dos tareas no definen lo mismo: una mide la subjetividad del autor y la otra, manifestaciones concretas de sesgo. Además, la clase positiva es rara: el 2,3 % de las oraciones.
- **Qué implica.** El F1 bajo no es solo un problema de idioma: con solo cambiar qué cuenta como marca, el F1 se multiplica por 2,6.

### 6.2 Editores en inglés (WNC)

La Figura 7 y la Tabla 6 resumen los tres editores en el test de WNC.

`[FIGURA 7: figuras/figura_07_editores_wnc.png]`

**Figura 7.** SARI y edit-F1 en el test de WNC. Punto lleno: todos los pares (1.000). Punto hueco: los pares que se resuelven solo borrando.

**Tabla 6.** Editores en WNC test.

| Sistema | SARI [IC 95 %] | edit-F1 [IC 95 %] | SARI, pares que se resuelven borrando | Oraciones editadas |
|---|---|---|---|---|
| Copia | 31,8 [31,8; 31,9] | 0,000 | 31,9 [31,8; 31,9] | 0 % |
| A | 67,1 [65,4; 68,8] | 0,640 [0,610; 0,670] | 92,8 [89,4; 95,5] | 81,0 % |
| B | 42,5 [40,9; 44,3] | 0,089 [0,069; 0,110] | 48,7 [44,0; 53,6] | 24,4 % |
| C | 47,5 [45,9; 49,1] | 0,317 [0,289; 0,345] | 55,2 [52,7; 57,8] | 72,6 % |

- **Cifra.** Todas las diferencias son claras.
  - En SARI, A supera a B por 24,6 puntos [22,3; 26,8] y a C por 19,6 [17,7; 21,5].
  - C supera a B por 4,9 [2,8; 7,1].
- **Qué significa.**
  - El etiquetador, entrenado en unos 11 minutos, supera al LLM de 7B con ejemplos.
  - Obligar al LLM a solo borrar no ayuda: B deja intacto el 75,3 % de las oraciones y, cuando borra, acierta la palabra el 20 % de las veces (sección 7.1).
  - En los pares que se resuelven solo borrando, A llega a 92,8 y B se queda en 48,7: con la misma restricción, resultados muy distintos.
  - En los pares que piden sustituir, A sigue arriba (47,4 frente a 39,1 de B y 39,4 de C) aunque no puede sustituir: SARI premia las coincidencias parciales.
  - La pista auditada casi no cambia el SARI: A 67,1, B 43,1 y C 47,4.
- **Qué implica.** La garantía de solo borrar no asegura elegir bien qué borrar. En una tarea local y bien definida, la supervisión pesa más que el tamaño del modelo.

### 6.3 Español: MBBMD y el sistema completo en XL-Sum

La Figura 8 reúne los resultados en español.

`[FIGURA 8: figuras/figura_08_espanol.png]`

**Figura 8.** Resultados en español. A la izquierda, cobertura de las marcas de MBBMD; en el centro, edición fuera de marcas; a la derecha, SARI de XL-Sum por ruta.

**MBBMD.**
- **Cifra.**
  - Cobertura de marcas: A 0,264 [0,148; 0,404], C 0,170 [0,054; 0,308] y B 0,019 [0,000; 0,056].
  - Edición fuera de marcas: C 4,68 % [3,90; 5,56]; A 1,31 % [1,19; 1,42]; B 1,31 % [0,87; 1,80].
  - A cubre más marcas que B (diferencia de 0,245 [0,107; 0,400]). Entre A y C, la diferencia no es concluyente (0,094 [−0,054; 0,263]).
  - C toca 3,4 puntos porcentuales más de palabras no marcadas que A y que B, con IC que excluyen el 0.
- **Qué significa.** A, entrenado solo en inglés, lleva al español parte de lo aprendido sin tocar de más. C toca 3,6 veces más palabras no marcadas, y B casi no edita.
- **Qué implica.** La transferencia del editor funciona solo en parte: incluso con A, tres de cada cuatro marcas quedan sin tocar.

**XL-Sum: el sistema completo.**
- **Cifra.**
  - En la ruta SUBJ, el SARI es: A 56,8 [44,5; 65,7], C 44,8 [31,8; 58,7] y B 43,6 [33,6; 55,5]; la copia da 25,3 [20,8; 28,7].
  - Con 25 oraciones, ninguna diferencia entre editores es concluyente; por ejemplo, A supera a B por 13,1 [−2,1; 26,0].
  - En la ruta OBJ, todos copian y obtienen lo mismo: 32,5 [31,9; 33,0].

La Tabla 7 cruza la ruta del Detector con lo que pide la referencia.

**Tabla 7.** Ruta del Detector frente a lo que pide la referencia (XL-Sum, 50 oraciones).

| Ruta del Detector | Sin intervención | Basta borrar | Hay que sustituir | Vacía | Total |
|---|---|---|---|---|---|
| OBJ (copia) | 17 | 7 | 1 | 0 | 25 |
| SUBJ (edición) | 6 | 6 | 6 | 7 | 25 |
| Total, sin ponderar | 23 | 13 | 7 | 7 | 50 |

- **Pérdida en la ruta de copia.** El 32 % [16; 52] de lo que el Detector manda a copia necesitaba edición, y ningún editor puede recuperarlo.
- **Edición de menos en SUBJ.** En la ruta SUBJ, la referencia edita el 76 % [60; 92] de las oraciones, y los editores, entre el 32 % y el 48 %.
- **En la población.** El 39,3 % [24,6; 55,3] de las candidatas necesita edición, y unas 2 de cada 3 de ellas caen en la ruta de copia. Es un cálculo derivado de las dos rutas, sin IC.
- **Qué significa.** El orden visto en inglés se repite, pero la muestra no alcanza para confirmarlo. La mayor pérdida ocurre antes del editor, y además los editores editan menos de lo necesario.
- **Qué implica.** En español conviene mejorar primero el filtro y la muestra de evaluación, antes que el editor.

### 6.4 Auditor

La Figura 9 muestra qué hizo el Auditor con las ediciones de cada sistema.

`[FIGURA 9: figuras/figura_09_auditor.png]`

**Figura 9.** Ediciones aceptadas, inciertas y rechazadas por el Auditor. Cada barra suma las ediciones del sistema, no el total de oraciones.

- **Cifra.**
  - En WNC no acepta el 1,9 % de las ediciones de A (15 de 810), el 5,7 % de las de B (14 de 244) y el 1,2 % de las de C (9 de 726).
  - En MBBMD no acepta el 1,9 % de A (14 de 753), el 5,7 % de B (12 de 212) y el 0,7 % de C (6 de 882).
  - En XL-Sum rechaza una edición de B (de 11) y una de C (de 12).
  - La regla de negación explica 5 de los 12 rechazos de B en WNC y 12 de los 13 de A en MBBMD.
- **Qué significa.**
  - Detecta contradicciones, sobre todo negaciones borradas.
  - B tiene la mayor proporción de rechazos, aunque es el que menos edita: editar poco no es editar bien.
  - No detecta otros cambios de sentido ni de gramática (sección 7.1).
- **Qué implica.** Es una red de seguridad, no un certificado de calidad. Por eso el resultado principal es la salida sin auditar.

### 6.5 Cómputo

El cómputo no se midió de forma directa: se estima en FLOPs, que no dependen del hardware y permiten comparar los tres editores.
- **Fórmulas:** 6·N·T para entrenar y 2·N·T para inferir.
- **N:** los parámetros sin embeddings. mDeBERTa-v3 tiene unos 86 millones y Qwen2.5-7B, unos 7·10⁹.
- **T:** los tokens procesados.
- **Supuestos:**
  - unos 40 tokens por oración;
  - prompts de unos 1.500 tokens con 8 o 16 ejemplos;
  - sin relleno;
  - se ignora el costo extra de la atención, que es menos del 5 % con estas longitudes.

La Tabla 8 resume la estimación por etapa.

**Tabla 8.** Cómputo estimado.

| Etapa | FLOPs (orden) |
|---|---|
| Entrenamiento del Detector (8 épocas) | ~10¹⁵ |
| Entrenamiento de A (5 épocas) | ~10¹⁵ |
| Elección del número de ejemplos en dev (B y C, k = 4, 8 y 16) | ~10¹⁷ |
| Test de A, B y C (WNC, MBBMD y XL-Sum) | ~10¹⁷, casi todo en B y C |
| Detector sobre las 127.125 candidatas de XL-Sum | ~10¹⁵ |
| Auditor (NLI, BERTScore y pseudo-perplejidad) | ≤ 10¹⁵ |
| **Total** | **~10¹⁷**; más del 95 % es inferencia de Qwen |
| **Por oración** | **A ~10¹⁰; B y C ~10¹³** |

- **Qué implica.** Por oración, A es unas mil veces más barato que B y C, y además es mejor. Casi todo el cómputo del proyecto se fue en el LLM.

---

## 7. Discusión

### 7.1 Resultados y reflexiones metodológicas

1. **Especialización frente a capacidad general.**
   - Un modelo pequeño ajustado para la tarea superó al LLM de 7B con ejemplos: SARI de 67,1 frente a 47,5 y 42,5, con unas mil veces menos cómputo por oración.
   - El tamaño del modelo no garantiza el desempeño en una tarea concreta.
   - La comparación no aísla el tamaño: A tuvo 28.043 pares de entrenamiento, y B y C, entre 8 y 16 ejemplos.
2. **Modularidad, control y auditabilidad.**
   - Encadenar modelos especializados y reglas deterministas deja ver y ajustar cada etapa: los umbrales fijados en dev, las máscaras, los tipos de salida y los veredictos del Auditor.
   - Es un camino complementario al control implícito en los pesos (ajuste fino supervisado, LoRA o DPO), con menos costo y menos dependencia tecnológica.
   - Esa comparación no se hizo aquí; queda como trabajo futuro.
3. **Garantías estructurales frente a semánticas.**
   - La decodificación restringida asegura que B solo borre, no que borre lo correcto: acierta la palabra el 20 % de las veces (Figura 10).
   - Su error no es un desfase fijo, así que restar una posición no lo corregiría.
   - Una hipótesis, no probada: B pierde la correspondencia entre la lista numerada de palabras y la secuencia de acciones.
   - Lo mismo ocurre con el Auditor: detecta negaciones borradas, pero acepta cambios de sentido y errores de gramática (Tabla 9).

`[FIGURA 10: figuras/figura_10_posicion_borrados.png]`

**Figura 10.** Dónde cae cada borrado respecto del de la referencia, en los pares de WNC que se resuelven borrando.
- **A** (483 borrados): borra la palabra exacta el 92,3 % [89,9; 94,7] de las veces.
- **B** (186 borrados): acierta el 19,9 % [13,7; 27,8]; el 22,0 % [15,2; 30,6] cae en la palabra siguiente y el 57,0 % [44,9; 67,1] en otra posición.

**Tabla 9.** Ejemplos reales de los conjuntos de test.

| Sistema y conjunto | Original | Salida | Qué muestra |
|---|---|---|---|
| B, WNC | «nighy is **well** known for his support of total gender equality.» | «nighy is well for his support of total gender equality.» | La referencia borra «well»; B borra la palabra siguiente |
| B, WNC | «cumberland sausages are a **delicious** type of traditional sausage…» | «cumberland sausages are a delicious of traditional sausage…» | Borra la palabra siguiente y rompe la gramática; el Auditor la acepta |
| A, MBBMD | «…fue insistente en el **supuesto** fraude de cara a la elección…» | «…fue insistente en el fraude de cara a la elección…» | Una sospecha pasa a ser un hecho; el Auditor la acepta |
| A, XL-Sum | «…que son las más **indignantes** negaciones de Tamogami.» | «…que son las más negaciones de Tamogami.» | Quita la valoración, pero rompe la gramática; el Auditor la acepta |
| Detector, XL-Sum | «La **tradicional** danza del hombre con la espada también tiene su emoticono.» | Copia (ruta OBJ) | La referencia borra «tradicional»; el error del filtro no tiene vuelta atrás |
| C y A, XL-Sum | «El tejido cerebral es un recurso vital de investigación.» | C: «…un recurso vital para la investigación.» A: «…un recurso de investigación.» | La referencia no pedía cambios; ambos editan de más |

4. **Transferencia entre idiomas, dominios y tareas.**
   - Los datos de entrenamiento miden fenómenos parecidos, pero no iguales, y eso deja dudas sobre qué se transfiere.
   - En MBBMD, el Detector marca muchas oraciones que el corpus no anota: F1 de 0,128, con recall de 0,512.
5. **Granularidad y propagación de errores.**
   - La oración no siempre es una unidad homogénea.
   - Una decisión binaria temprana no tiene vuelta atrás: el 32 % de lo que va a copia necesitaba edición.
6. **Anotación híbrida humano–IA.**
   - Juicio humano a ciegas, propuesta de un LLM y adjudicación humana, con control de anclaje: una vía para construir referencias con pocos recursos.
   - Son referencias *silver* de un solo investigador, no un gold.
7. **Priorización experimental.**
   - Se privilegió validar la arquitectura sobre optimizar hiperparámetros: una configuración y una semilla.
   - Se reutilizaron capacidades maduras, como la segmentación de oraciones (SBD) con SaT.

### 7.2 Aprendizajes del proceso

Son observaciones del investigador, no hallazgos medidos.

1. **Definición del problema.**
   - Se separaron conceptos que al inicio se solapaban: objetividad, subjetividad, factualidad, veracidad, verificabilidad, neutralidad y sesgo (Tabla 1).
   - El objetivo de largo plazo quedó en extraer aserciones factuales verificables y analizar cómo se formulan.
2. **Datos y reformulación.**
   - La primera idea fue un encoder monolingüe en español.
   - Faltaban datos en español: para la subjetividad, y aún más para la factualidad y la modalidad. Eso llevó a un encoder multilingüe y a la transferencia.
3. **Complejidad lingüística.**
   - Fue difícil distinguir lo valorativo, lo calificativo, lo especulativo y lo dubitativo, sobre todo en español.
   - El investigador y el LLM coincidieron solo en el 55,8 % de las decisiones sobre valoración.
4. **Anotar enseña la tarea.**
   - El criterio cambió durante la anotación.
   - Los pilotos y la revisión de las primeras decisiones fueron necesarios antes de fijar el protocolo.
5. **Complementariedad humano–IA.**
   - El LLM aportó propuestas, y el investigador conservó el juicio: aceptó 7 de las 8 marcas propuestas y añadió 28 propias.
6. **La desinformación es interdisciplinaria.**
   - El encuadre, el lenguaje polarizante y la manipulación narrativa piden PLN, lingüística, periodismo y ciberseguridad.

### 7.3 Limitaciones

- **De diseño** (ya señaladas en la Entrega 1):
  - el sistema no recupera lo que la noticia omite;
  - el orden, la selección y las cifras pueden encuadrar sin opinar;
  - una oración falsa bien redactada sale como objetiva;
  - borrar puede cambiar el sentido (Tabla 9);
  - al trabajar con oraciones aisladas se pierde el contexto, por ejemplo el referente de un pronombre.
- **De la evaluación:**
  - en español la muestra es pequeña (25 oraciones por ruta) y los IC son amplios;
  - las referencias son *silver* y de un solo investigador;
  - MBBMD es un proxy: trae marcas, no oraciones corregidas;
  - hay una configuración y una semilla por modelo;
  - los IC no se corrigen por comparaciones múltiples;
  - en CheckThat! se remuestrean oraciones, lo que puede subestimar la incertidumbre;
  - la posición frente a los equipos es hipotética;
  - A y los LLM aprendieron con volúmenes de supervisión muy distintos;
  - los FLOPs son estimados, no medidos.
- **De la transferencia:**
  - los editores aprendieron en inglés y con Wikipedia;
  - los datos en español vienen de prensa de España y de BBC Mundo, no de medios colombianos;
  - no se comparó con traducir los datos.

### 7.4 Ética

1. **Ilusión de objetividad.** Un texto rescatado puede parecer verificado o neutral, pero una oración falsa sin adjetivos pasa como objetiva. Cualquier uso debe decir que el sistema no verifica hechos.
2. **Cambios de sentido silenciosos.** Borrar «supuesto» convierte una sospecha en un hecho (Tabla 9), y borrar «no» invierte lo que se afirma. El Auditor detecta solo una parte de esos casos. Hay que conservar siempre el original y mostrar qué se borró.
3. **Sesgos de transferencia.** Entrenar con normas de Wikipedia en inglés y con prensa de otras regiones puede penalizar giros válidos de la prensa latinoamericana.

Además, la subjetividad no es mala en sí misma: una opinión atribuida a su fuente o una advertencia de riesgo pueden ser información necesaria.

---

## 8. Conclusiones y trabajo futuro

### 8.1 Conclusiones metodológicas y de resultados

**Respuesta a las preguntas.**
1. **Detector.** Es competitivo: macro-F1 de 0,699, y supera al baseline oficial y a la mediana de los equipos en 8 de 9 archivos. Transfiere a idiomas no vistos dentro de la misma tarea, pero no a la definición de sesgo de MBBMD (F1 de 0,128).
2. **A frente a B.** Con la misma garantía de solo borrar, el etiquetador gana con claridad: SARI de 67,1 frente a 42,5, y acierta la palabra el 92 % de las veces frente al 20 %.
3. **B frente a C.** Permitir sustituir mejora la eficacia (4,9 puntos más de SARI en WNC y más cobertura en MBBMD), pero C toca 3,6 veces más palabras no marcadas.
4. **A frente a C.**
   - En inglés gana A, por 19,6 puntos de SARI.
   - En español, A queda igual o por encima de C, sin diferencias concluyentes, y toca menos palabras.
   - En ambos idiomas, A usa unas mil veces menos cómputo por oración.
5. **Sistema completo.** La mayor pérdida está en el filtro: el 32 % de lo que va a copia necesitaba edición, y unas 2 de cada 3 oraciones que necesitan edición van a copia. Además, los editores editan de menos.

**En lo metodológico.**
- **Arquitectura:** la modularidad y las restricciones explícitas dan control, trazabilidad y diagnóstico de errores, pero no garantizan que se preserve el significado.
- **Método:** la correspondencia entre tarea, datos y métricas decide la validez. Cambiar qué cuenta como marca lleva el F1 del Detector de 0,128 a 0,332.
- **Concepto:** una clasificación binaria de subjetividad no basta para extraer contenido factual. Faltan la modalidad, la atribución y una unidad menor que la oración.

**Por qué multilingüe y transferencia.**
- **El problema de datos.** El proyecto apunta a noticias en español. La primera idea fue un encoder monolingüe en español, pero no hay datos de entrenamiento en español para ninguna de las dos tareas:
  - CheckThat! 2025 no incluye español;
  - no existe un corpus de noticias en español con oraciones neutralizadas;
  - anotar uno estaba fuera del alcance.
- **La solución: transferencia.** El Detector se entrena en cinco idiomas a la vez, porque entrenar con varios idiomas transfiere mejor [Antici 2024; Ruggeri 2025]. Los editores aprenden en inglés, con WNC.
- **Dónde funciona.**
  - El Detector transfiere bien a idiomas que no vio, dentro de la misma tarea: rumano 0,753 y polaco 0,623.
  - El Editor A lleva al español parte de su precisión: una cobertura de 0,264 con un 1,31 % de edición fuera de marcas.
- **Dónde falla.**
  - Cuando cambia la definición de la tarea: en MBBMD, F1 de 0,128.
  - Cuando el error del filtro no tiene vuelta atrás: el 32 % de lo que va a copia necesitaba edición.
- **La lección.** La transferencia multilingüe resuelve el modelo, no los datos. El paso siguiente es una evaluación propia en español, con noticias colombianas, y compararla con traducir los datos.

### 8.2 Aprendizajes del desarrollo

- Definir la tarea es parte del resultado.
- Anotar con apoyo de un LLM, sin ceder el juicio, es viable y enseña la tarea.
- Con modelos abiertos y pocos recursos (unos 10¹⁷ FLOPs y unas 4,4 h de GPU) se puede construir un sistema auditable.
- El PLN cubre una parte acotada del problema de la desinformación: la que ocurre dentro de la oración.

### 8.3 Trabajo futuro

Por orden de prioridad:
1. **Nueva granularidad**, aplicada de forma recursiva:
   1. dividir cada oración en proposiciones simples, con *split-and-rephrase* [Narayan 2017] o hechos atómicos [Min 2023];
   2. descontextualizarlas: resolver correferencia, anáfora y elipsis para que cada una se entienda sola [Choi 2021];
   3. borrar o neutralizar la valoración;
   4. condensar, con compresión de oraciones [Filippova 2015] o resumen extractivo.
2. **Datos en español** que distingan factualidad, modalidad, incertidumbre y carga valorativa. Con ellos se podrían hacer el filtro de modalidad realis/irrealis y una evaluación humana ciega con noticias colombianas.
3. **Cerrar las brechas del sistema:**
   - corregir dónde borra B;
   - probar una cascada con auditoría: A por defecto, y C cuando borrar no baste;
   - comparar con traducir los datos (*translate-train* y *translate-test*).
4. **Validar la anotación híbrida** con anotadores independientes y medir su acuerdo.
5. **Comparar paradigmas:** modular frente a monolítico y frente a adaptación (ajuste fino supervisado, LoRA, DPO), en eficacia, costo y auditabilidad.
6. **Aplicaciones:** análisis retórico, detección de narrativas y evaluación de las prácticas discursivas de los medios.

---

## 9. Reproducibilidad

- **Notebook y artefactos.**
  - Un notebook único, por etapas, va de la carga de datos al análisis, con semillas fijas.
  - Cada artefacto tiene un manifiesto con sha256 y una clave que depende de la configuración, el código y los datos.
  - El código se documentó después sin cambiar esas claves, y un script lo comprueba.
- **Evidencia.**
  - Los pesos del Detector y de A, recuperados desde Hugging Face, dan archivos y puntajes idénticos.
  - El análisis final recalcula cada cifra del test desde las predicciones congeladas, y coincide.
  - Las tablas y figuras salen idénticas en dos ejecuciones.
  - Desde un clon limpio del repositorio, con los datos y los pesos públicos descargados sin credenciales, las tablas y figuras salen idénticas byte a byte.
- **Disponibilidad:**
  - código y notebook: https://github.com/santiandres33/proyecto-nlp
  - instalación, orden de ejecución, hardware y tiempos: `README.md` del repositorio
  - pesos del Detector: https://huggingface.co/santiandres33/proyecto-nlp-b1
  - pesos del Editor A: https://huggingface.co/santiandres33/proyecto-nlp-a
  - datos en un zip (`proyecto_nlp_datos.zip`, 260 MB): originales, procesados, predicciones y anotaciones, con sus fuentes y licencias: https://huggingface.co/datasets/santiandres33/proyecto-nlp-datos
- **Hardware.** GPU en la nube (RTX PRO 4000 Blackwell, 24 GB) y estación de trabajo local (64 GB de RAM, RTX A2000 de 12 GB). El tiempo de GPU registrado es de unas 4,4 h, y el cómputo estimado, de unos 10¹⁷ FLOPs (sección 6.5).
- **Límite.** Esto prueba que el análisis se repite sobre los artefactos guardados, no que se pueda reentrenar desde cero con el mismo resultado: hubo una sola semilla, y las cifras oficiales se atan a las salidas congeladas.

---

## Referencias

Formato provisional; en LaTeX se pasan a BibTeX con el estilo de ACM.

- Ahmad, M. y Chy, A. N. (2025). CSECU-Learners at CheckThat! 2025: Multilingual Transformer-based Approach for Subjectivity Detection in News Articles Across Multilingual and Zero-shot Settings. *CLEF 2025 Working Notes*, CEUR-WS Vol-4038, 754–762. https://ceur-ws.org/Vol-4038/paper_57.pdf
- Al-Smadi, M. (2025). QU-NLP at CheckThat! 2025: Multilingual Subjectivity in News Articles Detection Using Feature-Augmented Transformer Models with Sequential Cross-Lingual Fine-Tuning. *CLEF 2025 Working Notes*, CEUR-WS Vol-4038, 763–774. https://ceur-ws.org/Vol-4038/paper_58.pdf
- Alva-Manchego, F., Martin, L., Scarton, C. y Specia, L. (2019). EASSE: Easier Automatic Sentence Simplification Evaluation. *EMNLP-IJCNLP 2019: System Demonstrations*, 49–54. https://aclanthology.org/D19-3009/
- Antici, F., Ruggeri, F., Galassi, A., Korre, K., Muti, A., Bardi, A., Fedotova, A. y Barrón-Cedeño, A. (2024). A Corpus for Sentence-Level Subjectivity Detection on English News Articles. *LREC-COLING 2024*, 273–285. https://aclanthology.org/2024.lrec-main.25/
- Berg-Kirkpatrick, T., Burkett, D. y Klein, D. (2012). An Empirical Investigation of Statistical Significance in NLP. *EMNLP-CoNLL 2012*, 995–1005. https://aclanthology.org/D12-1091/
- Choi, E., Palomaki, J., Lamm, M., Kwiatkowski, T., Das, D. y Collins, M. (2021). Decontextualization: Making Sentences Stand-Alone. *TACL*, 9, 447–461. https://aclanthology.org/2021.tacl-1.27
- Elbouanani, A., Dufraisse, E., Tuo, A. y Popescu, A. (2025). CEA-LIST at CheckThat! 2025: Evaluating LLMs as Detectors of Bias and Opinion in Text. *CLEF 2025 Working Notes*, CEUR-WS Vol-4038, 896–911. https://ceur-ws.org/Vol-4038/paper_69.pdf
- Fasulo, M., Babboni, L. y Tedeschini, L. (2025). AI Wizards at CheckThat! 2025: Enhancing Transformer-Based Embeddings with Sentiment for Subjectivity Detection in News Articles. *CLEF 2025 Working Notes*, CEUR-WS Vol-4038, 912–925. https://ceur-ws.org/Vol-4038/paper_70.pdf
- Field, C. A. y Welsh, A. H. (2007). Bootstrapping Clustered Data. *Journal of the Royal Statistical Society: Series B*, 69(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x
- Filippova, K., Alfonseca, E., Colmenares, C. A., Kaiser, L. y Vinyals, O. (2015). Sentence Compression by Deletion with LSTMs. *EMNLP 2015*, 360–368. https://aclanthology.org/D15-1042/
- Frohmann, M., Sterner, I., Vulić, I., Minixhofer, B. y Schedl, M. (2024). Segment Any Text: A Universal Approach for Robust, Efficient and Adaptable Sentence Segmentation. *EMNLP 2024*, 11908–11941. https://aclanthology.org/2024.emnlp-main.665/
- Geng, S., Josifoski, M., Peyrard, M. y West, R. (2023). Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning. *EMNLP 2023*, 10932–10952. https://aclanthology.org/2023.emnlp-main.674/
- Gurumurthy, K., et al. (2025). TIFIN at CheckThat! 2025: Cross-Lingual Subjectivity Classification in News through Monolingual, Multilingual, and Zero-Shot Learning. *CLEF 2025 Working Notes*, CEUR-WS Vol-4038, 935–952. https://ceur-ws.org/Vol-4038/paper_72.pdf
- Hasan, T., Bhattacharjee, A., Islam, M. S., Mubasshir, K., Li, Y.-F., Kang, Y.-B., Rahman, M. S. y Shahriyar, R. (2021). XL-Sum: Large-Scale Multilingual Abstractive Summarization for 44 Languages. *Findings of ACL-IJCNLP 2021*, 4693–4703. https://aclanthology.org/2021.findings-acl.413/
- He, P., Gao, J. y Chen, W. (2023). DeBERTaV3: Improving DeBERTa using ELECTRA-Style Pre-Training with Gradient-Disentangled Embedding Sharing. *ICLR 2023*. https://arxiv.org/abs/2111.09543
- Koehn, P. (2004). Statistical Significance Tests for Machine Translation Evaluation. *EMNLP 2004*, 388–395. https://aclanthology.org/W04-3250/
- Laurer, M., van Atteveldt, W., Casas, A. y Welbers, K. (2024). Less Annotating, More Classifying: Addressing the Data Scarcity Issue of Supervised Machine Learning with Deep Transfer Learning and BERT-NLI. *Political Analysis*, 32(1), 84–100. https://doi.org/10.1017/pan.2023.20 (modelo: MoritzLaurer/mDeBERTa-v3-base-mnli-xnli, revisión 8adb042).
- Malmi, E., Krause, S., Rothe, S., Mirylenka, D. y Severyn, A. (2019). Encode, Tag, Realize: High-Precision Text Editing. *EMNLP-IJCNLP 2019*, 5054–5065. https://aclanthology.org/D19-1510/
- Mallinson, J., Severyn, A., Malmi, E. y Garrido, G. (2020). FELIX: Flexible Text Editing Through Tagging and Insertion. *Findings of EMNLP 2020*, 1244–1255. https://aclanthology.org/2020.findings-emnlp.111/
- Min, S., Krishna, K., Lyu, X., Lewis, M., Yih, W., Koh, P. W., Iyyer, M., Zettlemoyer, L. y Hajishirzi, H. (2023). FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation. *EMNLP 2023*, 12076–12100. https://aclanthology.org/2023.emnlp-main.741
- Narayan, S., Gardent, C., Cohen, S. B. y Shimorina, A. (2017). Split and Rephrase. *EMNLP 2017*, 606–616. https://aclanthology.org/D17-1064/
- Pryzant, R., Diehl Martinez, R., Dass, N., Kurohashi, S., Jurafsky, D. y Yang, D. (2020). Automatically Neutralizing Subjective Bias in Text. *AAAI 2020*, 34(01), 480–489. https://doi.org/10.1609/aaai.v34i01.5385
- Qwen Team (2024). Qwen2.5 Technical Report. arXiv:2412.15115. https://arxiv.org/abs/2412.15115
- Rahman, M. A., Al Amin, M., Dewan, M. S., Hasan, M. J. y Rahman, M. A. (2025). SmolLab_SEU at CheckThat! 2025: How Well Do Multilingual Transformers Transfer Across News Domains for Cross-lingual Subjectivity Detection? *CLEF 2025 Working Notes*, CEUR-WS Vol-4038, 1107–1120. https://ceur-ws.org/Vol-4038/paper_86.pdf
- Rodrigo-Ginés, F.-J., Carrillo-de-Albornoz, J. y Plaza, L. (2024). A systematic review on media bias detection: What is media bias, how it is expressed, and how to detect it. *Expert Systems with Applications*, 237, 121641. https://doi.org/10.1016/j.eswa.2023.121641
- Rodrigo-Ginés, F.-J., Carrillo-de-Albornoz, J. y Plaza, L. (2026a). MBBMD: Media Bias Bias-Mitigated Dataset (v2.0.0) [conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.19160881
- Rodrigo-Ginés, F.-J., Carrillo-de-Albornoz, J. y Plaza, L. (2026b). Media Bias Bias-Mitigated Dataset (MBBMD): A Hierarchical, Perspectivist, and Counterfactually-Augmented Corpus for Bias Detection in Spanish News. *Procesamiento del Lenguaje Natural*, 76, 53–64. https://doi.org/10.26342/2026-76-4
- Ruggeri, F., et al. (2025). Overview of the CLEF-2025 CheckThat! Lab Task 1 on Subjectivity in News Articles. *CLEF 2025 Working Notes*, CEUR-WS Vol-4038, 681–694. https://ceur-ws.org/Vol-4038/paper_51.pdf
- Sahitaj, A., et al. (2025). XplaiNLP at CheckThat! 2025: Multilingual Subjectivity Detection with Finetuned Transformers and Prompt-Based Inference with Large Language Models. *CLEF 2025 Working Notes*, CEUR-WS Vol-4038, 1156–1166. https://ceur-ws.org/Vol-4038/paper_90.pdf
- Salazar, J., Liang, D., Nguyen, T. Q. y Kirchhoff, K. (2020). Masked Language Model Scoring. *ACL 2020*, 2699–2712. https://aclanthology.org/2020.acl-main.240/
- Scholak, T., Schucher, N. y Bahdanau, D. (2021). PICARD: Parsing Incrementally for Constrained Auto-Regressive Decoding from Language Models. *EMNLP 2021*, 9895–9901. https://aclanthology.org/2021.emnlp-main.779/
- Spinde, T., Plank, M., Krieger, J.-D., Ruas, T., Gipp, B. y Aizawa, A. (2021). Neural Media Bias Detection Using Distant Supervision With BABE — Bias Annotations By Experts. *Findings of EMNLP 2021*, 1166–1177. https://aclanthology.org/2021.findings-emnlp.101/
- Wardle, C. y Derakhshan, H. (2017). *Information Disorder: Toward an Interdisciplinary Framework for Research and Policy Making*. Council of Europe, DGI(2017)09. https://rm.coe.int/information-disorder-toward-an-interdisciplinary-framework-for-researc/168076277c
- Wiebe, J., Wilson, T., Bruce, R., Bell, M. y Martin, M. (2004). Learning Subjective Language. *Computational Linguistics*, 30(3), 277–308. https://aclanthology.org/J04-3002/
- Willard, B. T. y Louf, R. (2023). Efficient Guided Generation for Large Language Models. arXiv:2307.09702. https://arxiv.org/abs/2307.09702
- Xu, W., Napoles, C., Pavlick, E., Chen, Q. y Callison-Burch, C. (2016). Optimizing Statistical Machine Translation for Text Simplification. *TACL*, 4, 401–415. https://aclanthology.org/Q16-1029/
- Zhang, T., Kishore, V., Wu, F., Weinberger, K. Q. y Artzi, Y. (2020). BERTScore: Evaluating Text Generation with BERT. *ICLR 2020*. https://arxiv.org/abs/1904.09675

---

## Anexo A. Comparaciones pareadas

Diferencias con IC del 95 % por bootstrap pareado, sin corrección por comparaciones múltiples. Las marcadas con ✓ tienen un IC que no incluye el 0.

| Conjunto | Comparación | SARI | edit-F1 |
|---|---|---|---|
| WNC, todos los pares | A − B | +24,6 [22,3; 26,8] ✓ | +0,551 [0,517; 0,584] ✓ |
| | A − C | +19,6 [17,7; 21,5] ✓ | +0,322 [0,288; 0,355] ✓ |
| | B − C | −4,9 [−7,1; −2,8] ✓ | −0,228 [−0,261; −0,194] ✓ |
| WNC, pares que se resuelven borrando | A − B | +44,1 [38,5; 49,7] ✓ | +0,783 [0,742; 0,823] ✓ |
| | A − C | +37,6 [33,4; 41,2] ✓ | +0,465 [0,420; 0,510] ✓ |
| | B − C | −6,5 [−11,8; −1,3] ✓ | −0,318 [−0,371; −0,264] ✓ |
| XL-Sum, ruta SUBJ | A − B | +13,1 [−2,1; 26,0] | +0,036 [−0,031; 0,129] |
| | A − C | +11,9 [−2,1; 26,4] | −0,052 [−0,131; 0,034] |
| | B − C | −1,2 [−18,3; 16,4] | −0,088 [−0,224; 0,025] |

| MBBMD (train + test) | Cobertura de marcas | Edición fuera de marcas (puntos) |
|---|---|---|
| A − B | +0,245 [0,107; 0,400] ✓ | −0,01 [−0,53; 0,45] |
| A − C | +0,094 [−0,054; 0,263] | −3,38 [−4,30; −2,58] ✓ |
| B − C | −0,151 [−0,303; −0,021] ✓ | −3,37 [−4,26; −2,46] ✓ |

## Anexo B. Trazabilidad con el notebook

Las decisiones están en `MASTER_PLAN.md` (§8.1) y el registro de cada ejecución, en §9.

| Tema del informe | Decisión | Etapa (sección del notebook) |
|---|---|---|
| Reducción del alcance | D01, D05 | — |
| Líneas base del Detector; un solo transformer | D07 | E05 (3.2) |
| Umbral del Detector | D12e | E05 (3.2) |
| Formato de B sin índices; Qwen en bf16 | D11, D20 | E04 (3.1) |
| Elección del número de ejemplos; desfase de B | D26 | E07 (3.4) |
| Auditor y sus dos pistas | D08 | E08 (3.5) |
| Pseudo-perplejidad con BETO | D24 | E08 (3.5) |
| Métricas; SARI con precisión para el borrado | D12c, D12i, D12k | E03 (4.1) |
| Intervalos de confianza | D12d, D12j | 4.1 y E10 (5.1) |
| MBBMD: Detector y editores | D12f, D29 | E09 (4.2) |
| Muestra de XL-Sum y referencias *silver* | D12a, D12b, D12m, CM02 | E08–E09 (4.1 y 4.2) |
| Agregación del SARI en XL-Sum | D30 | E10 (5.1) |
| Comparación con la tabla de CheckThat!; pesos en Hugging Face | D22, D32 | E10 |
| Datos de la entrega | D35 | E10 |
| Claves al documentar el código | D34 | 2.1a; `infra/verificar_d34.py` |

## Anexo C. Cifras clave

Solo las métricas del cuerpo del informe, incluidas las desfavorables.

| Componente | Cifra | Lectura |
|---|---|---|
| Detector, CheckThat! multilingüe | macro-F1 0,699 [0,678; 0,721] | Por encima del baseline oficial (0,639) y de la mediana de los equipos (0,669) |
| Detector, ucraniano | 0,584 [0,525; 0,642] | Por debajo del baseline oficial (0,630) |
| Detector, MBBMD (principal) | F1 0,128 [0,076; 0,173]; precisión 0,073; recall 0,512 | No mide lo mismo que MBBMD |
| WNC, SARI | A 67,1; C 47,5; B 42,5 | Todas las diferencias son claras |
| WNC, edit-F1 | A 0,640; C 0,317; B 0,089 | B casi no acierta dónde editar |
| WNC, oraciones intactas de B | 75,3 % [72,6; 78,0] | B edita poco |
| B, borrados en la palabra exacta | 19,9 % [13,7; 27,8] (A: 92,3 %) | Cumplir la restricción no es acertar |
| MBBMD, cobertura de marcas | A 0,264; C 0,170; B 0,019 | Incluso con A, tres de cada cuatro marcas quedan sin tocar |
| MBBMD, edición fuera de marcas | C 4,68 %; A y B 1,31 % | C toca de más |
| XL-Sum SUBJ, SARI | A 56,8; C 44,8; B 43,6 (copia 25,3) | Sin diferencias concluyentes (n = 25) |
| XL-Sum, ruta de copia que necesitaba edición | 32 % [16; 52] | El filtro pierde casos sin vuelta atrás |
| XL-Sum SUBJ, necesita edición frente a editado | 76 % frente a 32–48 % | Los editores editan de menos |
| Auditor, ediciones no aceptadas | ≤ 5,7 % (WNC y MBBMD) | Red de seguridad, no certificado |
| Cómputo por oración | A ~10¹⁰ FLOPs; B y C ~10¹³ | A es unas mil veces más barato |

**Nota sobre XL-Sum.** El SARI total depende de cómo se agregue. Con las estadísticas combinadas, A da 61,7, más que en cualquiera de las dos rutas; con la media de las rutas ponderada por su tamaño, da 36,5. Por eso el informe lo reporta por ruta.
